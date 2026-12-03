import copy
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from automation import content
from automation.depth import NeedsReview, Pipeline, digest
from automation.recovery import ResumablePipeline, sanitize_pdf_pages, validate_prepared, repair_question_locators


def draft():
    return {'notes': [{'page': 1, 'section': 'Method', 'note': 'mechanism', 'quote': '25 categories'}],
            'questions': [{'id': i, 'question': 'How many categories?', 'expected': '25',
                           'evidence': [{'page': 1, 'section': 'Method', 'quote': '25 categories'}]}
                          for i in range(1, 11)], 'omitted_sections': [], 'review': []}


def grades(correct=True):
    return {'grades': [{'id': i, 'correct': correct, 'reason': 'Verified against PDF p1'}
                       for i in range(1, 11)]}


class RecoveryTests(unittest.TestCase):
    def pipeline(self, root):
        skill = root / 'skills/wiki-style-writer'
        (skill / 'references').mkdir(parents=True)
        (skill / 'SKILL.md').write_text('source verification')
        (skill / 'references/depth-standard.md').write_text('independent source verification')
        runner = SimpleNamespace(root=root, config={}, review=[])
        pipeline = ResumablePipeline(runner, root / 'state/logs/new' / ('a' * 64) / 'depth')
        content.dump(pipeline.job.parent / 'source.json', [{'page': 1, 'text': '25 categories'}])
        return pipeline

    def recorded(self, directory, result):
        directory.mkdir(parents=True, exist_ok=True)
        content.dump(directory / 'output.json', result)
        events = [{'type': 'item.completed', 'item': {'type': 'agent_message', 'text': json.dumps(result)}},
                  {'type': 'turn.completed'}]
        (directory / 'worker.log').write_text('\n'.join(json.dumps(event) for event in events))

    def history(self, root, prepared=None, audit=None, pages=None):
        job = root / 'state/logs/old' / ('a' * 64)
        job.mkdir(parents=True)
        content.dump(job / 'source.json', pages or [{'page': 1, 'text': '25 categories'}])
        self.recorded(job / 'depth/full-reading', prepared or draft())
        if audit is not None:
            self.recorded(job / 'depth/question-key-audit', audit)
        return job

    def test_invalid_symbols_are_unknown_and_raw_extraction_is_retained(self):
        with TemporaryDirectory() as temporary:
            path = Path(temporary) / 'source-original-escaped.json'
            original = [{'page': 1, 'text': 'N=60, \ud835 = 3.73; literal \ufffd'}]
            safe = sanitize_pdf_pages(original, path)
            self.assertEqual(safe[0]['text'], 'N=60, \ufffd = 3.73; literal \ufffd')
            self.assertEqual(safe[0]['unicode_replacement_count'], 1)
            self.assertEqual(json.loads(path.read_text()), original)
            self.assertIn('not reconstructed', safe[0]['extraction_warning'])
            self.assertIn('\ud835', original[0]['text'])
            # A complete UTF-16 pair is decoded faithfully, rather than discarded.
            self.assertEqual(sanitize_pdf_pages([{'page': 1, 'text': '\ud835\udc41'}])[0]['text'], '𝑁')

    def test_coverage_and_evidence_are_required_for_recovery(self):
        prepared = draft()
        with self.assertRaisesRegex(NeedsReview, '全部有文字页面'):
            validate_prepared(prepared, [{'page': 1, 'text': '25 categories'}, {'page': 2, 'text': 'appendix'}])
        prepared['questions'][0]['evidence'][0]['quote'] = '26 categories'
        with self.assertRaisesRegex(ValueError, '定位'):
            validate_prepared(prepared, [{'page': 1, 'text': '25 categories'}])

    def test_matching_verified_preparation_reused_with_hash_provenance(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            pipeline = self.pipeline(root)
            old = self.history(root, audit=grades())
            with patch.object(Pipeline, 'stage', side_effect=AssertionError('No new source role needed')):
                result = pipeline.prepare([{'page': 1, 'text': '25 categories'}])
            self.assertEqual(result, draft())
            freeze = json.loads((pipeline.job / 'question-freeze.json').read_text())
            self.assertTrue((pipeline.job / 'prepared.json').exists())
            source_record = next(row for row in freeze['reused_sources'] if row['path'].endswith('/source.json'))
            self.assertEqual(source_record['sha256'], hashlib.sha256((old / 'source.json').read_bytes()).hexdigest())
            # Even after a successful prepare, article-dependent stages are always fresh.
            with patch.object(Pipeline, 'stage', return_value={'fresh': True}) as fresh:
                self.assertEqual(pipeline.stage('blind-reading', {}, '', {}), {'fresh': True})
                fresh.assert_called_once()

    def test_changed_source_or_unrecorded_output_is_not_reused(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            pipeline = self.pipeline(root)
            old = self.history(root, audit=grades())
            self.assertIsNone(pipeline._historical([{'page': 1, 'text': '26 categories'}]))
            content.dump(old / 'depth/full-reading/output.json', dict(draft(), review=['modified after role']))
            self.assertIsNone(pipeline._historical([{'page': 1, 'text': '25 categories'}]))

    def test_old_locator_repair_is_revalidated_before_reuse(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            pipeline = self.pipeline(root)
            prepared = draft()
            prepared['questions'][0]['evidence'][0]['quote'] = 'twenty five categories'
            old = self.history(root, prepared=prepared, audit=grades())
            content.dump(old / 'depth/locator-choices.json', [dict(index=1, page=1, requested_quote='twenty five categories', choices=['25 categories'])])
            self.recorded(old / 'depth/evidence-locators', {'anchor_1': 0})
            with patch.object(Pipeline, 'stage', side_effect=AssertionError('Should reuse verified source roles')):
                result = pipeline.prepare([{'page': 1, 'text': '25 categories'}])
            self.assertEqual(result, draft())

    def test_failed_key_can_be_revised_before_writing_and_must_pass_fresh_audit(self):
        with TemporaryDirectory() as temporary:
            pipeline = self.pipeline(Path(temporary))
            original = draft()
            original['questions'][0]['expected'] = '26'
            calls = []
            def stage(role, schema, instruction, payload, web=False):
                calls.append((role, payload))
                if role == 'full-reading':
                    return copy.deepcopy(original) if 'draft_questions' not in payload else {'questions': draft()['questions']}
                self.assertEqual(role, 'question-key-audit')
                self.assertEqual(set(payload), {'pages', 'questions'})
                return grades(payload['questions'][0]['expected'] == '25')
            with patch.object(Pipeline, 'stage', side_effect=stage):
                result = pipeline.prepare([{'page': 1, 'text': '25 categories'}])
            self.assertEqual(result['questions'][0]['expected'], '25')
            self.assertEqual(json.loads((pipeline.job / 'question-draft-before-revision.json').read_text())['questions'][0]['expected'], '26')
            self.assertEqual([role for role, payload in calls],
                             ['full-reading', 'question-key-audit', 'full-reading', 'question-key-audit'])
            self.assertTrue((pipeline.job / 'question-freeze.json').exists())

    def test_two_failed_revisions_never_freeze_or_start_writing(self):
        with TemporaryDirectory() as temporary:
            pipeline = self.pipeline(Path(temporary))
            calls = []
            def stage(role, schema, instruction, payload, web=False):
                calls.append(role)
                if role == 'full-reading':
                    return draft() if 'draft_questions' not in payload else {'questions': draft()['questions']}
                self.assertEqual(role, 'question-key-audit')
                return grades(False)
            with patch.object(Pipeline, 'stage', side_effect=stage):
                with self.assertRaisesRegex(NeedsReview, '修订2轮'):
                    pipeline.prepare([{'page': 1, 'text': '25 categories'}])
            self.assertEqual(calls.count('question-key-audit'), 3)
            self.assertFalse((pipeline.job / 'prepared.json').exists())
            self.assertFalse((pipeline.job / 'question-freeze.json').exists())

    def test_revised_locator_changes_only_quote_and_is_followed_by_fresh_full_audit(self):
        with TemporaryDirectory() as temporary:
            pipeline = self.pipeline(Path(temporary))
            revised = draft()
            revised['questions'][0]['evidence'][0]['quote'] = 'twenty five categories'
            original = draft()
            original['questions'][0]['expected'] = '26'
            roles = []
            def stage(role, schema, instruction, payload, web=False):
                roles.append(role)
                if role == 'full-reading':
                    return copy.deepcopy(original) if 'draft_questions' not in payload else {'questions': copy.deepcopy(revised['questions'])}
                if role == 'question-evidence-locators':
                    self.assertEqual(payload['invalid'][0]['page'], 1)
                    return {'anchor_0': 0}
                self.assertEqual(role, 'question-key-audit')
                if len(roles) > 2:
                    self.assertEqual(payload['questions'][0], draft()['questions'][0])
                return grades(payload['questions'][0]['expected'] == '25')
            with patch.object(Pipeline, 'stage', side_effect=stage):
                result = pipeline.prepare([{'page': 1, 'text': '25 categories'}])
            self.assertEqual(result, draft())
            self.assertEqual(roles, ['full-reading', 'question-key-audit', 'full-reading',
                                     'question-evidence-locators', 'question-key-audit'])
            self.assertEqual(revised['questions'][0]['evidence'][0]['quote'], 'twenty five categories')

    def test_unresolved_revised_quote_never_changes_page_question_or_answer(self):
        with TemporaryDirectory() as temporary:
            pipeline = self.pipeline(Path(temporary))
            prepared = draft()
            prepared['questions'][0]['evidence'][0]['quote'] = 'unsupported paraphrase'
            before = copy.deepcopy(prepared)
            with patch.object(Pipeline, 'stage', return_value={'anchor_0': -1}):
                with self.assertRaisesRegex(NeedsReview, '仍无法确认'):
                    repair_question_locators(pipeline, prepared, [{'page': 1, 'text': '25 categories'}])
            self.assertEqual(prepared, before)

    def frozen_revision(self, root):
        original = draft()
        original['questions'][0]['expected'] = '26'
        old = self.history(root, prepared=original, audit=grades(False))
        branch = old / 'depth/question-revision-1'
        revised = draft()
        revised['questions'][0]['evidence'][0]['quote'] = 'twenty five categories'
        self.recorded(branch / 'full-reading', {'questions': revised['questions']})
        content.dump(branch / 'question-locator-choices.json', [dict(index=0, page=1,
            requested_quote='twenty five categories', choices=['25 categories'])])
        self.recorded(branch / 'question-evidence-locators', {'anchor_0': 0})
        self.recorded(branch / 'question-key-audit', grades())
        content.dump(old / 'depth/prepared.json', draft())
        # Simulate a successful freeze produced by the currently running version.
        content.dump(old / 'depth/question-freeze.json', {
            'questions_sha256': digest(draft()['questions']),
            'source_pages_sha256': digest([{'page': 1, 'text': '25 categories'}]),
            'audit': grades(), 'reused_sources': []})
        return old

    def test_final_frozen_revision_is_recovered_without_repeating_models(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            pipeline = self.pipeline(root)
            self.frozen_revision(root)
            with patch.object(Pipeline, 'stage', side_effect=AssertionError('Final verified freeze must be reused')):
                result = pipeline.prepare([{'page': 1, 'text': '25 categories'}])
            self.assertEqual(result, draft())
            freeze = json.loads((pipeline.job / 'question-freeze.json').read_text())
            self.assertEqual(freeze['prepared_sha256'], digest(result))
            # Reuse this reused freeze again; its recorded proof chain must survive.
            next_pipeline = ResumablePipeline(pipeline.runner, root / 'state/logs/zznext' / ('a' * 64) / 'depth')
            with patch.object(Pipeline, 'stage', side_effect=AssertionError('Hash-checked freeze chain must be reused')):
                self.assertEqual(next_pipeline.prepare([{'page': 1, 'text': '25 categories'}]), result)

    def test_frozen_prepared_questions_must_match_the_actual_recorded_audit_input(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            pipeline = self.pipeline(root)
            old = self.frozen_revision(root)
            tampered = draft()
            tampered['questions'][0]['expected'] = '27'
            content.dump(old / 'depth/prepared.json', tampered)
            freeze = json.loads((old / 'depth/question-freeze.json').read_text())
            freeze['questions_sha256'] = digest(tampered['questions'])
            content.dump(old / 'depth/question-freeze.json', freeze)
            with self.assertRaisesRegex(NeedsReview, '实际通过'):
                pipeline._frozen_candidate(old, [{'page': 1, 'text': '25 categories'}])

    def test_reused_freeze_requires_all_provenance_hashes_to_remain_unchanged(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            pipeline = self.pipeline(root)
            old = self.frozen_revision(root)
            with patch.object(Pipeline, 'stage', side_effect=AssertionError('Should reuse')):
                pipeline.prepare([{'page': 1, 'text': '25 categories'}])
            (old / 'depth/question-revision-1/full-reading/output.json').write_text('{}')
            next_pipeline = ResumablePipeline(pipeline.runner, root / 'state/logs/zznext' / ('a' * 64) / 'depth')
            with self.assertRaisesRegex(NeedsReview, '哈希变化'):
                next_pipeline._frozen_candidate(pipeline.job.parent, [{'page': 1, 'text': '25 categories'}])

    def test_transparent_manual_correction_requires_hash_bound_actual_source_audit_input(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            pipeline = self.pipeline(root)
            original = draft()
            original['questions'][0]['expected'] = '26'
            old = self.history(root, prepared=original, audit=grades(False))
            branch = old / 'depth/question-revision-2-manual-source-scope'
            self.recorded(branch / 'question-key-audit', grades())
            snapshot = branch / 'source-audit-input.json'
            content.dump(snapshot, {'pages': [{'page': 1, 'text': '25 categories'}],
                                    'questions': draft()['questions']})
            content.dump(old / 'depth/prepared.json', draft())
            frozen = {'questions_sha256': digest(draft()['questions']),
                      'source_pages_sha256': digest([{'page': 1, 'text': '25 categories'}]),
                      'audit': grades(), 'reused_sources': [
                          {'path': str(snapshot.relative_to(root)),
                           'sha256': hashlib.sha256(snapshot.read_bytes()).hexdigest()}]}
            content.dump(old / 'depth/question-freeze.json', frozen)
            with patch.object(Pipeline, 'stage', side_effect=AssertionError('Fresh recorded audit is sufficient')):
                result = pipeline.prepare([{'page': 1, 'text': '25 categories'}])
            self.assertEqual(result, draft())
            # Merely adding an unbound JSON snapshot cannot prove audit inputs.
            frozen['reused_sources'] = []
            content.dump(old / 'depth/question-freeze.json', frozen)
            with self.assertRaisesRegex(NeedsReview, '实际通过'):
                pipeline._frozen_candidate(old, [{'page': 1, 'text': '25 categories'}])

    def test_original_draft_manual_quote_repair_preserves_real_role_records(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            pipeline = self.pipeline(root)
            raw = draft()
            raw['notes'][0]['quote'] = 'twenty five categories'
            old = self.history(root, prepared=raw)
            content.dump(old / 'depth/locator-choices.json', [dict(index=0, page=1,
                requested_quote='twenty five categories', choices=['25 categories'])])
            self.recorded(old / 'depth/evidence-locators', {'anchor_0': -1})
            manual = {'repairs': [dict(index=0, page=1, before='twenty five categories', after='25 categories')]}
            content.dump(old / 'depth/manual-source-locator-repairs.json', manual)
            cached = pipeline._historical([{'page': 1, 'text': '25 categories'}])
            self.assertEqual(cached['prepared'], draft())
            self.assertIn(old / 'depth/manual-source-locator-repairs.json', cached['files'])
            self.assertEqual(json.loads((old / 'depth/full-reading/output.json').read_text()), raw)
            self.assertEqual(json.loads((old / 'depth/evidence-locators/output.json').read_text()), {'anchor_0': -1})
            # Wrong-page or unsupported manual replacements cannot rescue a cache.
            manual['repairs'][0]['after'] = '26 categories'
            content.dump(old / 'depth/manual-source-locator-repairs.json', manual)
            self.assertIsNone(pipeline._historical([{'page': 1, 'text': '25 categories'}]))

    def test_cached_draft_with_first_successful_fresh_audit_is_restorable(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            pipeline = self.pipeline(root)
            self.history(root)
            def stage(role, schema, instruction, payload, web=False):
                self.assertEqual(role, 'question-key-audit')
                self.assertEqual(payload['questions'], draft()['questions'])
                self.recorded(pipeline.job / role, grades())
                return grades()
            with patch.object(Pipeline, 'stage', side_effect=stage):
                result = pipeline.prepare([{'page': 1, 'text': '25 categories'}])
            later = ResumablePipeline(pipeline.runner, root / 'state/logs/zznext' / ('a' * 64) / 'depth')
            cached = later._historical([{'page': 1, 'text': '25 categories'}])
            self.assertEqual(cached['prepared'], result)
            self.assertTrue(all(row['correct'] for row in cached['audit']['grades']))

    def test_invalid_positive_locator_window_can_be_transparently_repaired(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            pipeline = self.pipeline(root)
            pages = [{'page': 1, 'text': '25 cate-\ngories'}]
            raw = draft()
            raw['notes'][0]['quote'] = 'twenty five categories'
            old = self.history(root, prepared=raw, pages=pages)
            content.dump(old / 'depth/locator-choices.json', [dict(index=0, page=1,
                requested_quote='twenty five categories', choices=['25 cate-'])])
            self.recorded(old / 'depth/evidence-locators', {'anchor_0': 0})
            content.dump(old / 'depth/manual-source-locator-repairs.json', {'repairs': [
                dict(index=0, page=1, before='twenty five categories', after='25 cate-\ngories')]})
            cached = pipeline._historical(pages)
            self.assertEqual(cached['prepared']['notes'][0]['quote'], '25 cate-\ngories')
            self.assertEqual(cached['prepared']['questions'], draft()['questions'])


if __name__ == '__main__':
    unittest.main()
