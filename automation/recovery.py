"""Resume source preparation without reusing article-dependent acceptance results."""
import copy
import hashlib
import json
from pathlib import Path

import jsonschema

from . import content
from .depth import GRADES, PREPARE, QUESTION, NeedsReview, Pipeline, digest, exact_ids
from .schema import array, obj


def sanitize_pdf_pages(pages, raw_path=None):
    """Keep undecodable PDF symbols unknown; retain the original escaped extraction."""
    cleaned = copy.deepcopy(pages)
    changed = False
    for page in cleaned:
        count = 0
        for key in ('text', 'pdf_text', 'ocr_text'):
            text = page.get(key)
            if not isinstance(text, str):
                continue
            safe = text.encode('utf-16-le', 'surrogatepass').decode('utf-16-le', 'replace')
            count += max(0, safe.count('\ufffd') - text.count('\ufffd'))
            changed |= safe != text
            page[key] = safe
        if count:
            page['unicode_replacement_count'] = count
            page['extraction_warning'] = (
                'Invalid Unicode symbols were replaced with U+FFFD, not reconstructed. '
                'Verify mathematical symbols and their meanings against the PDF page image.')
    if changed and raw_path is not None:
        path = Path(raw_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(pages, ensure_ascii=True, indent=2) + '\n', encoding='ascii')
    return cleaned


def safe_pdf_pages(runner, path, job):
    """Extract a PDF safely without guessing illegible mathematical glyphs."""
    from pypdf import PdfReader
    from .ocr import supplement_pdf
    path, job = Path(path), Path(job)
    reader = PdfReader(path, strict=True)
    if reader.is_encrypted and not reader.decrypt(''):
        raise ValueError('PDF 已加密，无法读取')
    pages = [{'page': index + 1, 'text': page.extract_text() or ''}
             for index, page in enumerate(reader.pages)]
    pages = sanitize_pdf_pages(pages, job / 'source-original-escaped.json')
    if not pages or sum(len(page['text'].strip()) for page in pages) < 100:
        raise ValueError('PDF 无足够可提取文字（扫描件需先 OCR）')
    if any(page.get('unicode_replacement_count') for page in pages):
        runner.review.append(path.name + '：PDF抽取有无法解码的符号，已保留原始转义文本；数学符号须依据页图核验')
    if any(len(page['text'].strip()) < 20 for page in pages):
        runner.review.append(path.name + '：存在文字很少的页面，图表或扫描内容需复核')
    pages = supplement_pdf(path, pages, job)
    content.dump(job / 'source.json', pages)
    return pages


def validate_prepared(result, pages):
    """A historical or revised draft must meet the same source coverage gates."""
    jsonschema.validate(result, PREPARE)
    if not exact_ids(result['questions'], 'id', range(1, 11)):
        raise NeedsReview('恢复草案未包含恰好10个唯一问题')
    covered = {note['page'] for note in result['notes']}
    if not {page['page'] for page in pages if page['text'].strip()}.issubset(covered):
        raise NeedsReview('恢复草案未覆盖全文全部有文字页面')
    for note in result['notes']:
        content.validate_evidence([dict(page=note['page'], section=note['section'], quote=note['quote'])], pages)
    for question in result['questions']:
        if not question['question'].strip() or not question['expected'].strip():
            raise NeedsReview('恢复草案包含空题目或答案')
        content.validate_evidence(question['evidence'], pages)


def audit_passed(audit):
    jsonschema.validate(audit, GRADES)
    return exact_ids(audit['grades'], 'id', range(1, 11)) and all(
        grade['correct'] and grade['reason'].strip() for grade in audit['grades'])


def _recorded_source_role(directory, output):
    """A cache needs the original completed source-only role record as well as JSON."""
    events = []
    for line in (directory / 'worker.log').read_text().splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    items = [event.get('item', {}) for event in events if event.get('type') == 'item.completed']
    if any(item.get('type') in {'command_execution', 'mcp_tool_call', 'file_change', 'web_search'} for item in items):
        return False
    if not any(event.get('type') == 'turn.completed' for event in events):
        return False
    for item in items:
        if item.get('type') == 'agent_message':
            try:
                if json.loads(item.get('text', '')) == output:
                    return True
            except (ValueError, TypeError):
                pass
    return False


class ResumablePipeline(Pipeline):
    """Reuse only source preparation, then freeze after independent source verification.

    Question revisions happen before any article is written. Article writing,
    blind reading, grading and fact-checking always run fresh through Pipeline.
    """
    max_question_revisions = 2

    def _historical(self, pages):
        source_hash = self.job.parent.name
        if len(source_hash) != 64 or any(c not in '0123456789abcdef' for c in source_hash):
            return None
        histories = sorted((self.runner.root / 'state/logs').glob('*/' + source_hash), reverse=True)
        fallback = None
        for historical in histories:
            if historical.resolve() == self.job.parent.resolve():
                continue
            used = [historical / 'source.json', historical / 'depth/full-reading/output.json',
                    historical / 'depth/full-reading/worker.log']
            try:
                if json.loads(content.read(used[0])) != pages:
                    continue
                raw = json.loads(content.read(used[1]))
                if not _recorded_source_role(used[1].parent, raw):
                    continue
                prepared = copy.deepcopy(raw)
                # Older full-reading/output.json precedes the narrowly scoped locator repair.
                choices_path = historical / 'depth/locator-choices.json'
                output_path = historical / 'depth/evidence-locators/output.json'
                if choices_path.exists() or output_path.exists():
                    choices, selected = json.loads(content.read(choices_path)), json.loads(content.read(output_path))
                    if not _recorded_source_role(output_path.parent, selected):
                        continue
                    anchors = list(prepared['notes'])
                    anchors.extend(e for q in prepared['questions'] for e in q['evidence'])
                    for locator in choices:
                        index = selected['anchor_' + str(locator['index'])]
                        if index < 0:
                            raise NeedsReview('旧定位片段未核实')
                        anchor = anchors[locator['index']]
                        if anchor['page'] != locator['page']:
                            raise NeedsReview('旧定位修复页码不一致')
                        anchor['quote'] = locator['choices'][index]
                    used.extend([choices_path, output_path, output_path.parent / 'worker.log'])
                validate_prepared(prepared, pages)
                audit = None
                audit_path = historical / 'depth/question-key-audit/output.json'
                if audit_path.exists():
                    old_audit = json.loads(content.read(audit_path))
                    if _recorded_source_role(audit_path.parent, old_audit):
                        # The old source-only audit receives exactly these post-locator questions.
                        jsonschema.validate(old_audit, GRADES)
                        audit = old_audit
                        used.extend([audit_path, audit_path.parent / 'worker.log'])
                cached = dict(prepared=prepared, audit=audit, files=used)
                if audit is not None and audit_passed(audit):
                    return cached
                if fallback is None:
                    fallback = cached
            except (OSError, ValueError, KeyError, IndexError, TypeError, jsonschema.ValidationError):
                continue
        return fallback

    def _save_reused(self, name, schema, result):
        directory = self.job / name
        directory.mkdir()
        content.dump(directory / 'schema.json', schema)
        content.dump(directory / 'output.json', result)
        content.dump(directory / 'reused-source.json', self._provenance)
        return copy.deepcopy(result)

    def stage(self, name, schema, instruction, payload, web=False):
        # This is deliberately not a generic stage cache. In particular no
        # author, reader, grader or final fact-check output can be reused.
        if getattr(self, '_preparing', False):
            if name == 'full-reading' and self._cached is not None:
                result = self._save_reused(name, schema, self._cached['prepared'])
            elif (name == 'question-key-audit' and self._cached is not None
                  and self._cached['audit'] is not None
                  and payload['questions'] == self._cached['prepared']['questions']
                  and audit_passed(self._cached['audit'])):
                result = self._save_reused(name, schema, self._cached['audit'])
            else:
                result = super().stage(name, schema, instruction, payload, web)
            if name == 'full-reading':
                self._draft = result
            elif name == 'question-key-audit':
                self._audit = result
            return result
        return super().stage(name, schema, instruction, payload, web)

    def _freeze(self, prepared, pages):
        validate_prepared(prepared, pages)
        if not audit_passed(self._audit):
            raise NeedsReview('题目源文审核未全部通过，不得冻结或写作')
        content.dump(self.job / 'prepared.json', prepared)
        content.dump(self.job / 'question-freeze.json', {
            'questions_sha256': digest(prepared['questions']), 'source_pages_sha256': digest(pages),
            'audit': self._audit, 'reused_sources': self._provenance})
        return prepared

    def prepare(self, pages):
        self._cached = self._historical(pages)
        self._provenance = [dict(path=str(path.relative_to(self.runner.root)),
                                 sha256=hashlib.sha256(path.read_bytes()).hexdigest())
                            for path in self._cached['files']] if self._cached else []
        self._draft = self._audit = None
        self._preparing = True
        try:
            try:
                prepared = super().prepare(pages)
                return self._freeze(prepared, pages)
            except NeedsReview:
                # Locator failures or incomplete coverage are not permission to
                # rewrite a test; only a fully sourced pre-writing draft qualifies.
                if self._draft is None or self._audit is None:
                    raise
                validate_prepared(self._draft, pages)
                if not exact_ids(self._audit['grades'], 'id', range(1, 11)):
                    raise
                prepared = self._draft
            content.dump(self.job / 'question-draft-before-revision.json', prepared)
            for revision in range(1, self.max_question_revisions + 1):
                branch = Pipeline(self.runner, self.job / ('question-revision-' + str(revision)), images=self.images)
                revised = branch.stage('full-reading', obj({'questions': array(QUESTION)}),
                    '这是写作前的问题草案修订阶段，还没有文章，也没有盲读答案。'
                    '只对照原论文及页图修正源文核对指出的题目/expected错误。'
                    '保留十题的原有学习目标及覆盖深度，不通过删除难题或缩小核心范围绕过审核。'
                    '答案只包含题目明确询问的要点；若重要细节是原有核心目标则把问题问清楚。'
                    '重算数字，原文报告与重算不同须明确归属；不把未报告等同没有进行。'
                    '所有evidence须逐字来自对应物理页。不参考任何文章或读者表现。',
                    {'pages': pages, 'draft_questions': prepared['questions'], 'source_audit': self._audit})
                prepared = dict(prepared, questions=revised['questions'])
                validate_prepared(prepared, pages)
                self._audit = branch.stage('question-key-audit', GRADES,
                    '你是新的独立源文审核者，没有看文章。仅对照完整论文及页图审核全部10题和答案。'
                    '逐题核对数字、表格重算、方向、条件、题目范围、方法完整性及实际原文引文。'
                    'expected超出题目所问、来源不足或数字错误一律correct=false并说明物理页。'
                    '每题必须有实质审核理由，不因为这是修订轮次而降低要求；不要修改题目或答案。',
                    {'pages': pages, 'questions': prepared['questions']})
                if audit_passed(self._audit):
                    return self._freeze(prepared, pages)
            raise NeedsReview('问题草案修订2轮后仍未通过独立源文审核，不进入写作')
        finally:
            self._preparing = False
