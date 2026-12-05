"""Explicit batch recovery: parallel source checks, serial reviewed publication."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import re
from pathlib import Path

from . import content
from .depth import Pipeline, NeedsReview, digest
from .inbox import Runner, Lock, atomic, sha, stamp


class RecoveryRunner(Runner):
    def extract_pdf(self, path, job):
        from .recovery import safe_pdf_pages
        import fitz
        with fitz.open(path) as pdf:
            page_count = len(pdf)
        def complete(pages):
            return (isinstance(pages,list) and len(pages)==page_count
                    and all(p.get('page')==i and isinstance(p.get('text'),str)
                            for i,p in enumerate(pages,1)))
        digest = sha(path)
        target = job/'source.json'
        if target.exists():
            current = json.loads(content.read(target))
            if complete(current):
                return current
        # Source caches belong to the same content-addressed PDF, never a filename.
        cached = sorted((self.state/'logs').glob('*/'+digest+'/source.json'),
                        key=lambda p: p.stat().st_mtime, reverse=True)
        for candidate in cached:
            if candidate == target:
                continue
            try:
                pages = json.loads(content.read(candidate))
                if not complete(pages):
                    continue
                json.dumps(pages, ensure_ascii=False).encode('utf-8')
                content.dump(target, pages)
                content.dump(job/'source-reuse.json', {
                    'path': str(candidate.relative_to(self.root)),
                    'sha256': sha(candidate), 'pdf_sha256': digest})
                return pages
            except (ValueError, UnicodeError, OSError):
                continue
        return safe_pdf_pages(self, path, job)

    def render_source_pages(self, path, job):
        import fitz, shutil
        directory = job/'page-images'
        if directory.exists():
            with fitz.open(path) as pdf:
                expected = ['page-%03d.png' % (i+1) for i in range(len(pdf))]
            images = sorted(directory.glob('page-*.png'))
            if [p.name for p in images] == expected and all(p.stat().st_size for p in images):
                return images
            shutil.rmtree(directory)
        return super().render_source_pages(path, job)

    def make_pipeline(self, job, images):
        return PreparedPipeline(self, job, images=images)

    def worker(self, pages, job):
        data = json.loads(content.read(job/'extraction.json'))
        content.validate(data, pages)
        return data

    def prepare_job(self, digest, files):
        from .recovery import ResumablePipeline
        from .recover_index import recover_index
        job = self.state/'logs'/self.run_id/digest
        job.mkdir(parents=True, exist_ok=True)
        source = self.source(files[0])
        self.note('开始源文恢复：'+files[0])
        pages = self.extract_pdf(source, job)
        images = self.render_source_pages(source, job)
        pipeline = ResumablePipeline(self, job/'depth', images=images)
        prepared = pipeline.prepare(pages)
        content.dump(job/'prepared.json', prepared)
        data = recover_index(self, pages, job, pipeline)
        content.validate(data, pages)
        content.dump(job/'extraction.json', data)
        if sha(source) != digest:
            raise NeedsReview('准备期间 PDF 内容发生变化')
        self.note('源文和索引已就绪：'+files[0])
        return job


class PreparedPipeline(Pipeline):
    def prepare(self, pages):
        from .recovery import audit_passed, validate_prepared
        prepared = json.loads(content.read(self.job.parent/'prepared.json'))
        frozen = json.loads(content.read(self.job/'prepared.json'))
        freeze = json.loads(content.read(self.job/'question-freeze.json'))
        if (freeze['source_pages_sha256'] != digest(pages)
                or freeze['questions_sha256'] != digest(prepared['questions'])):
            raise NeedsReview('原文或冻结题目哈希变化')
        validate_prepared(prepared, pages)
        if not audit_passed(freeze['audit']):
            raise NeedsReview('冻结题目未通过独立源文审核')
        if prepared != frozen:
            raise NeedsReview('冻结题目与准备记录不一致')
        return prepared

    def run(self, work, paper, pages, prepared, data, before):
        feedback = None
        for attempt in range(1, 4):
            pipeline = ArticleRevisionPipeline(
                self.runner, self.job/('article-pass-'+str(attempt)), images=self.images)
            pipeline.feedback = feedback
            try:
                packet = pipeline.run(work, paper, pages, prepared, data, before)
                content.dump(self.job/'depth-qa.json', packet)
                return packet
            except NeedsReview as exc:
                feedback = {'failure': str(exc)}
                for stage in ('independent-factcheck','independent-grading'):
                    output = pipeline.job/stage/'output.json'
                    if output.exists():
                        feedback[stage] = json.loads(content.read(output))
                content.dump(pipeline.job/'revision-request.json', feedback)
                if attempt == 3:
                    raise
                self.runner.note('依据独立审核修订条目：'+paper['canonical_name'])


class ArticleRevisionPipeline(Pipeline):
    def run(self, work, paper, pages, prepared, data, before):
        self.primary_paper = paper
        return super().run(work, paper, pages, prepared, data, before)

    def stage(self, name, schema, instruction, payload, web=False):
        if name == 'depth-writing' and getattr(self, 'feedback', None) is None:
            from .primary_drafts import compose_primary
            composed = compose_primary(self, instruction, payload)
            if composed is not None:
                return composed
        if name == 'depth-writing' and self.feedback:
            payload = dict(payload, independent_correction_requests=self.feedback)
            instruction += (' 上一版没有通过独立验收。逐项回原文/可靠来源修正反馈，'
                            '不得修改冻结问题或答案，不得把审核意见写成论文事实；'
                            '仍须输出全部候选页面完整正文并实际查阅外部来源。')
        return super().stage(name, schema, instruction, payload, web)


def scan_requested(runner, requested):
    """Limit recovery to recorded source paths before scanning or modifying the ledger."""
    if not requested:
        return runner.scan()
    missing = set(requested)-runner.data['papers'].keys()
    if missing:
        raise ValueError('未登记的恢复哈希：'+','.join(sorted(missing)))
    paths = {runner.source(rel) for h in requested
             for rel in runner.data['papers'][h].get('files',[runner.data['papers'][h]['filename']])}
    return runner.scan(paths=[p for p in paths if p.is_file()])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=3, choices=range(1,5))
    parser.add_argument('--sha', action='append', help='仅重处理指定的完整SHA-256，可重复')
    parser.add_argument('--cohort', type=Path, help='仅处理JSON列表记载的已知PDF哈希，不扫描其他材料')
    parser.add_argument('--batch-id', help='继续同一首页批次，同时为日志使用新的运行ID')
    args = parser.parse_args()
    runner = RecoveryRunner()
    # This explicit user-triggered batch may need longer than a scheduled scan.
    runner.config = dict(runner.config, max_run_seconds=86400)
    runner.batch_id = args.batch_id or runner.run_id
    requested = set(args.sha or [])
    if args.cohort:
        cohort = json.loads(content.read(args.cohort))
        if not isinstance(cohort,list) or not cohort:
            raise ValueError('cohort必须是完整SHA-256列表')
        requested.update(cohort)
    if any(not isinstance(h,str) or not re.fullmatch('[0-9a-f]{64}',h) for h in requested):
        raise ValueError('必须提供完整SHA-256')
    runner.clean_git()
    with Lock(runner.state/'run.lock', runner.config['lock_seconds']):
        runner.data = json.loads(content.read(runner.ledger))
        atomic(runner.state/('manifest-before-'+runner.run_id+'.json'), runner.data)
        found = scan_requested(runner, requested)
        selected = {h:f for h,f in found.items()
                    if (not requested or h in requested)
                    and runner.data['papers'][h]['status'] not in ('published','cleaned')
                    and (bool(requested) or not runner.paced_collections_for(h,f))}
        for digest in selected:
            r = runner.data['papers'][digest]
            r.setdefault('recovery_history', []).append({
                'at': stamp(), 'status': r['status'], 'attempts': r['attempts'],
                'error': r.get('error'), 'needs_review': r.get('needs_review', False)})
            r.update(status='pending', attempts=0, error=None, needs_review=False)
        runner.save()
        try:
            with ThreadPoolExecutor(max_workers=args.workers) as pool:
                jobs = {h:pool.submit(runner.prepare_job,h,f) for h,f in selected.items()}
                for digest, future in jobs.items():
                    try:
                        future.result()
                        runner.process(digest, selected[digest])
                    except Exception as exc:
                        r = runner.data['papers'][digest]
                        r.update(status='failed', needs_review=True,
                                 error=str(exc), attempts=r['attempts']+1)
                        runner.summary['failed'].append(r['filename']+'：'+str(exc))
                        runner.note('准备失败：'+r['filename']+'：'+str(exc))
                        runner.save()
            runner.cleanup(0,only=requested or None)
        finally:
            runner.save()
            runner.report()
    return 1 if runner.summary['failed'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
