"""Resume source preparation without reusing article-dependent acceptance results."""
import copy
import difflib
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


def _apply_locators(prepared, directory, revised_questions=False, pages=None):
    """Replay a recorded quote selection without touching test content or page numbers."""
    choices_path = directory / ('question-locator-choices.json' if revised_questions else 'locator-choices.json')
    output_path = directory / ('question-evidence-locators' if revised_questions else 'evidence-locators') / 'output.json'
    if not choices_path.exists() and not output_path.exists():
        return []
    choices, selected = json.loads(content.read(choices_path)), json.loads(content.read(output_path))
    if not _recorded_source_role(output_path.parent, selected):
        raise NeedsReview('旧定位修复缺少独立阶段记录')
    manual_path = directory / 'manual-source-locator-repairs.json'
    manual = json.loads(content.read(manual_path))['repairs'] if manual_path.exists() else []
    manual_by_index = {row['index']: row for row in manual}
    if len(manual_by_index) != len(manual):
        raise NeedsReview('人工定位记录索引重复')
    anchors = [] if revised_questions else list(prepared['notes'])
    anchors.extend(e for q in prepared['questions'] for e in q['evidence'])
    for locator in choices:
        index = selected['anchor_' + str(locator['index'])]
        anchor = anchors[locator['index']]
        if anchor['page'] != locator['page'] or anchor['quote'] != locator['requested_quote']:
            raise NeedsReview('旧定位修复对象或页码不一致')
        repair = manual_by_index.get(locator['index'])
        needs_manual = index < 0
        if not needs_manual and repair is not None and pages is not None:
            try:
                content.validate_evidence([dict(page=anchor['page'], section='', quote=locator['choices'][index])], pages)
            except ValueError:
                # A copied five-line window may end halfway through a PDF
                # hyphenated word and fail the same evidence normalizer.
                needs_manual = True
        if needs_manual:
            if (pages is None or repair is None or repair['page'] != anchor['page']
                    or repair['before'] != anchor['quote']):
                raise NeedsReview('旧定位片段未核实')
            anchor['quote'] = repair['after']
            content.validate_evidence([dict(page=anchor['page'], section='', quote=anchor['quote'])], pages)
        else:
            anchor['quote'] = locator['choices'][index]
    files = [choices_path, output_path, output_path.parent / 'worker.log']
    if manual_path.exists():
        files.append(manual_path)
    return files


def repair_question_locators(pipeline, prepared, pages):
    """Repair only revised quote anchors; the full independent audit still follows."""
    anchors = [e for q in prepared['questions'] for e in q['evidence']]
    invalid = []
    schema = {}
    for index, anchor in enumerate(anchors):
        try:
            content.validate_evidence([anchor], pages)
        except ValueError:
            page = anchor['page']
            if not 1 <= page <= len(pages):
                raise NeedsReview('修订题目引文页码越界')
            lines = [line.strip() for line in pages[page-1]['text'].splitlines() if line.strip()]
            choices = list(dict.fromkeys(lines + ['\n'.join(lines[i:i+5]) for i in range(0, len(lines), 3)]))
            choices = sorted(choices, key=lambda text: difflib.SequenceMatcher(
                None, content.norm(anchor['quote']), content.norm(text)).ratio(), reverse=True)[:12]
            invalid.append(dict(index=index, page=page, requested_quote=anchor['quote'], choices=choices))
            schema['anchor_' + str(index)] = {'type': 'integer', 'enum': list(range(-1, len(choices)))}
    if not invalid:
        return prepared
    content.dump(pipeline.job / 'question-locator-choices.json', invalid)
    selected = pipeline.stage('question-evidence-locators', obj(schema),
        '只修复修订题目的原文逐字定位。每项从同一物理页choices中选择支持requested_quote语义的片段，'
        '输出从0计的序号；无法确认就选-1。不得改题目、expected答案、页码或候选片段。'
        '后面还有新的独立全文审核，本步骤不代表题目或答案已通过审核。', {'invalid': invalid})
    for locator in invalid:
        index = selected['anchor_' + str(locator['index'])]
        if index < 0:
            raise NeedsReview('修订题目逐字定位仍无法确认，需复核')
        anchor = anchors[locator['index']]
        anchor['quote'] = locator['choices'][index]
        content.validate_evidence([anchor], pages)
    return prepared


def _source_draft(historical, pages):
    """Read an original source-role draft, before any article-dependent stage."""
    used = [historical / 'source.json', historical / 'depth/full-reading/output.json',
            historical / 'depth/full-reading/worker.log']
    if json.loads(content.read(used[0])) != pages:
        raise NeedsReview('历史源文内容变化')
    raw = json.loads(content.read(used[1]))
    if not _recorded_source_role(used[1].parent, raw):
        raise NeedsReview('历史精读缺少真实独立角色记录')
    prepared = copy.deepcopy(raw)
    used.extend(_apply_locators(prepared, historical / 'depth', pages=pages))
    validate_prepared(prepared, pages)
    audit = None
    audit_path = historical / 'depth/question-key-audit/output.json'
    if audit_path.exists():
        old_audit = json.loads(content.read(audit_path))
        if _recorded_source_role(audit_path.parent, old_audit):
            jsonschema.validate(old_audit, GRADES)
            audit = old_audit
            used.extend([audit_path, audit_path.parent / 'worker.log'])
    return dict(prepared=prepared, audit=audit, files=used)


class ResumablePipeline(Pipeline):
    """Reuse only source preparation, then freeze after independent source verification.

    Question revisions happen before any article is written. Article writing,
    blind reading, grading and fact-checking always run fresh through Pipeline.
    """
    max_question_revisions = 2

    def _frozen_candidate(self, historical, pages, visited=None):
        """Recover the final successful draft, proving the exact audited questions.

        Older freezes lack a prepared hash, so their source-role lineage is
        reconstructed from recorded outputs, quote selections and reused-file hashes.
        Article writing and article acceptance records are never considered here.
        """
        visited = set(visited or ())
        if historical.resolve() in visited:
            raise NeedsReview('冻结恢复证据链形成循环')
        visited.add(historical.resolve())
        prepared_path = historical / 'depth/prepared.json'
        freeze_path = historical / 'depth/question-freeze.json'
        prepared, freeze = json.loads(content.read(prepared_path)), json.loads(content.read(freeze_path))
        if json.loads(content.read(historical / 'source.json')) != pages:
            raise NeedsReview('冻结历史源文不一致')
        if (freeze['source_pages_sha256'] != digest(pages)
                or freeze['questions_sha256'] != digest(prepared['questions'])
                or freeze.get('prepared_sha256', digest(prepared)) != digest(prepared)
                or freeze.get('audit_questions_sha256', digest(prepared['questions'])) != digest(prepared['questions'])
                or freeze.get('audit_source_pages_sha256', digest(pages)) != digest(pages)
                or not audit_passed(freeze['audit'])):
            raise NeedsReview('历史冻结题目或源文哈希变化')
        validate_prepared(prepared, pages)
        used = [historical / 'source.json', prepared_path, freeze_path]
        origins = [historical]
        logs = (self.runner.root / 'state/logs').resolve()
        for record in freeze.get('reused_sources', []):
            path = (self.runner.root / record['path']).resolve()
            if (not path.is_relative_to(logs) or not path.is_file()
                    or hashlib.sha256(path.read_bytes()).hexdigest() != record['sha256']):
                raise NeedsReview('冻结草案复用证据文件哈希变化')
            used.append(path)
            if path.name == 'source.json' and path.parent.name == historical.name:
                origins.append(path.parent)
        # A later run may itself have reused a final successful freeze. Follow
        # its hash-checked proof chain instead of requiring another model call.
        for origin in origins[1:]:
            try:
                cached = self._frozen_candidate(origin, pages, visited)
                if cached['prepared'] == prepared and cached['audit'] == freeze['audit']:
                    used.extend(cached['files'])
                    return dict(prepared=prepared, audit=freeze['audit'], files=list(dict.fromkeys(used)))
            except (OSError, ValueError, KeyError, IndexError, TypeError, jsonschema.ValidationError):
                continue
        base = None
        for origin in origins:
            try:
                candidate = _source_draft(origin, pages)
                if all(prepared[key] == candidate['prepared'][key]
                       for key in ('notes', 'omitted_sections', 'review')):
                    base = candidate
                    break
            except (OSError, ValueError, KeyError, IndexError, TypeError, jsonschema.ValidationError):
                continue
        if base is None:
            raise NeedsReview('冻结笔记无法追溯到源文精读记录')
        used.extend(base['files'])
        if prepared['questions'] == base['prepared']['questions'] and freeze['audit'] == base['audit']:
            return dict(prepared=prepared, audit=freeze['audit'], files=list(dict.fromkeys(used)))
        # A cached draft can receive its first successful audit in this run,
        # without any question revision or a new full-reading role.
        root_audit = historical / 'depth/question-key-audit/output.json'
        if prepared['questions'] == base['prepared']['questions'] and root_audit.exists():
            audit = json.loads(content.read(root_audit))
            if audit == freeze['audit'] and _recorded_source_role(root_audit.parent, audit):
                used.extend([root_audit, root_audit.parent / 'worker.log'])
                return dict(prepared=prepared, audit=audit, files=list(dict.fromkeys(used)))
        for branch in sorted((historical / 'depth').glob('question-revision-*'), reverse=True):
            output_path = branch / 'full-reading/output.json'
            audit_path = branch / 'question-key-audit/output.json'
            try:
                audit = json.loads(content.read(audit_path))
                if (not _recorded_source_role(audit_path.parent, audit)
                        or audit != freeze['audit'] or not audit_passed(audit)):
                    continue
                # Explicitly saved audit inputs also cover transparent manual
                # pre-writing corrections. Their hash must already be in the
                # freeze proof chain; no author/locator model log is invented.
                input_path = branch / 'source-audit-input.json'
                if input_path.exists() and input_path.resolve() in {path.resolve() for path in used}:
                    audited = json.loads(content.read(input_path))
                    if audited.get('pages') == pages and audited.get('questions') == prepared['questions']:
                        used.extend([input_path, audit_path, audit_path.parent / 'worker.log'])
                        return dict(prepared=prepared, audit=audit, files=list(dict.fromkeys(used)))
                revised = json.loads(content.read(output_path))
                jsonschema.validate(revised, obj({'questions': array(QUESTION)}))
                if not _recorded_source_role(output_path.parent, revised):
                    continue
                candidate = dict(base['prepared'], questions=copy.deepcopy(revised['questions']))
                locator_files = _apply_locators(candidate, branch, revised_questions=True, pages=pages)
                validate_prepared(candidate, pages)
                if candidate != prepared:
                    continue
                used.extend([output_path, output_path.parent / 'worker.log', audit_path, audit_path.parent / 'worker.log'])
                used.extend(locator_files)
                return dict(prepared=prepared, audit=audit, files=list(dict.fromkeys(used)))
            except (OSError, ValueError, KeyError, IndexError, TypeError, jsonschema.ValidationError):
                continue
        raise NeedsReview('冻结题目无法匹配实际通过的独立源文审核')

    def _historical(self, pages):
        source_hash = self.job.parent.name
        if len(source_hash) != 64 or any(c not in '0123456789abcdef' for c in source_hash):
            return None
        histories = sorted((self.runner.root / 'state/logs').glob('*/' + source_hash), reverse=True)
        fallback = None
        for historical in histories:
            if historical.resolve() == self.job.parent.resolve():
                continue
            try:
                return self._frozen_candidate(historical, pages)
            except (OSError, ValueError, KeyError, IndexError, TypeError, jsonschema.ValidationError):
                pass
            try:
                cached = _source_draft(historical, pages)
                if cached['audit'] is not None and audit_passed(cached['audit']):
                    return cached
                if fallback is None:
                    fallback = cached
            except (OSError, ValueError, KeyError, IndexError, TypeError, jsonschema.ValidationError):
                pass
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
            'prepared_sha256': digest(prepared),
            'audit_questions_sha256': digest(prepared['questions']), 'audit_source_pages_sha256': digest(pages),
            'audit': self._audit, 'reused_sources': self._provenance})
        return prepared

    def prepare(self, pages):
        self._cached = self._historical(pages)
        self._provenance = [dict(path=str(path.resolve().relative_to(self.runner.root.resolve())),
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
                prepared = repair_question_locators(branch, prepared, pages)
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
