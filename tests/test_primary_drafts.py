"""Primary author reuse never reuses publication assessor verdicts."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from automation import content
from automation.depth import ARTICLE, NeedsReview, Pipeline, digest
from automation.primary_drafts import compose_primary, load_primary
from automation.reprocess import ArticleRevisionPipeline


class PrimaryDraftTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.paper = {'id': 'Pabc', 'type': '论文', 'source_sha256': 'a'*64,
                      'markdown_path': 'papers/Pabc.md', 'canonical_name': 'Primary', 'aliases': []}
        self.concept = {'id': 'Cabc', 'type': '概念', 'markdown_path': 'concepts/Cabc.md',
                        'canonical_name': 'Mechanism', 'aliases': []}
        self.payload = {'skill': 'rules', 'pages': [{'page': 1, 'text': 'original'}],
                        'notes': {'questions': [{'id': 1, 'question': 'fixed', 'expected': 'original'}]},
                        'extraction_index': {'source': 'index'},
                        'registry': {'entities': [self.paper, self.concept]},
                        'candidates': {self.paper['markdown_path']: 'scaffold',
                                       self.concept['markdown_path']: 'existing concept'}}
        self.primary = {'pages': [{'path': self.paper['markdown_path'], 'body': '## Method\nFull body'}],
                        'sources': [{'url': 'https://example.org/paper', 'title': 'Original',
                                     'locator': 'Section 1', 'quote': 'literal', 'supports': 'background',
                                     'kind': 'primary'}], 'review': []}
        self.stage = self.root/'state/primary-drafts'/('a'*64)/'primary-writing/depth-writing'
        self.stage.mkdir(parents=True)
        self.manifest = self.stage.parent.parent/'artifact.json'
        self.pipeline = object.__new__(ArticleRevisionPipeline)
        self.pipeline.runner = SimpleNamespace(root=self.root, review=[])
        self.pipeline.primary_paper = self.paper
        self.pipeline.feedback = None
        self.pipeline.job = self.root/'job'
        self.pipeline.job.mkdir()
        self.pipeline.images = ['unchanged-primary-image.png']
        self.pipeline.rules = 'rules'
        self.events = [{'type': 'item.completed', 'item': {'type': 'web_search',
                        'action': {'type': 'open_page'}}},
                       {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': json.dumps(self.primary)}},
                       {'type': 'turn.completed'}]
        self.save_artifact()

    def save_artifact(self, draft=None, events=None):
        content.dump(self.stage/'output.json', self.primary if draft is None else draft)
        (self.stage/'worker.log').write_text('\n'.join(json.dumps(event) for event in (
            self.events if events is None else events)))
        relative = lambda path: path.relative_to(self.root).as_posix()
        self.artifact = {'paper_id': self.paper['id'], 'paper_path': self.paper['markdown_path'],
                         'source_pages_sha256': digest(self.payload['pages']),
                         'questions_sha256': digest(self.payload['notes']['questions']),
                         'index_sha256': digest(self.payload['extraction_index']),
                         'output_path': relative(self.stage/'output.json'),
                         'output_sha256': hashlib.sha256((self.stage/'output.json').read_bytes()).hexdigest(),
                         'worker_log_path': relative(self.stage/'worker.log'),
                         'worker_log_sha256': hashlib.sha256((self.stage/'worker.log').read_bytes()).hexdigest(),
                         'role_stage_path': relative(self.stage)}
        content.dump(self.manifest, self.artifact)

    def test_source_quiz_index_and_target_must_match_current_payload(self):
        self.assertIsNotNone(load_primary(self.pipeline, self.payload))
        for key in ('source_pages_sha256', 'questions_sha256', 'index_sha256', 'paper_id', 'paper_path'):
            with self.subTest(key=key):
                content.dump(self.manifest, dict(self.artifact, **{key: 'changed'}))
                self.assertIsNone(load_primary(self.pipeline, self.payload))
        content.dump(self.manifest, self.artifact)
        payload = copy.deepcopy(self.payload)
        payload['registry']['entities'][0]['source_sha256'] = 'b'*64
        self.assertIsNone(load_primary(self.pipeline, payload))

    def test_incomplete_failed_or_tool_violating_logs_are_never_accepted(self):
        cases = [self.events[:-1], self.events[1:], self.events[:1] + self.events[2:],
                 self.events + [{'type': 'turn.failed'}], self.events + [{'type': 'error'}],
                 [self.events[0], {'type': 'item.completed', 'item': {
                     'type': 'agent_message', 'text': '{}'}}, self.events[-1]]]
        for forbidden in ('command_execution', 'mcp_tool_call', 'file_change'):
            cases.append(self.events + [{'type': 'item.started', 'item': {'type': forbidden}}])
        search_only = copy.deepcopy(self.events)
        search_only[0]['item']['action']['type'] = 'search'
        cases.append(search_only)
        for events in cases:
            with self.subTest(events=events):
                self.save_artifact(events=events)
                self.assertIsNone(load_primary(self.pipeline, self.payload))

    def test_primary_links_must_resolve_against_current_candidate_registry(self):
        self.concept['aliases'] = ['Earlier name']
        self.primary['pages'][0]['body'] = '[[ mechanism#details|label]] and [[Earlier name]] and [[Primary]]'
        self.events[1]['item']['text'] = json.dumps(self.primary)
        self.save_artifact()
        self.assertIsNotNone(load_primary(self.pipeline, self.payload))
        self.primary['pages'][0]['body'] = '[[Private concept name]]'
        self.events[1]['item']['text'] = json.dumps(self.primary)
        self.save_artifact()
        snapshot = {path: path.read_bytes() for path in (self.manifest, self.stage/'output.json', self.stage/'worker.log')}
        self.assertIsNone(load_primary(self.pipeline, self.payload))
        self.assertEqual({path: path.read_bytes() for path in snapshot}, snapshot)
        self.concept['aliases'].append('Private concept name')
        self.assertIsNotNone(load_primary(self.pipeline, self.payload))

    def test_raw_output_and_log_tampering_and_invalid_article_are_rejected(self):
        for filename in ('output.json', 'worker.log'):
            self.save_artifact()
            with (self.stage/filename).open('a') as stream: stream.write(' ')
            self.assertIsNone(load_primary(self.pipeline, self.payload))
        invalid = copy.deepcopy(self.primary)
        invalid['pages'].append(invalid['pages'][0])
        self.save_artifact(draft=invalid)
        self.assertIsNone(load_primary(self.pipeline, self.payload))
        invalid = copy.deepcopy(self.primary)
        invalid['sources'][0]['url'] = 'http://example.org/insecure'
        self.save_artifact(draft=invalid)
        self.assertIsNone(load_primary(self.pipeline, self.payload))

    def test_path_escapes_and_symlinks_are_rejected(self):
        for path in ('/private/tmp/output.json', 'state/primary-drafts/../output.json',
                     'state/primary-drafts/' + 'b'*64 + '/output.json'):
            content.dump(self.manifest, dict(self.artifact, output_path=path))
            self.assertIsNone(load_primary(self.pipeline, self.payload))
        self.save_artifact()
        outside = self.root/'outside.json'
        outside.write_bytes((self.stage/'output.json').read_bytes())
        (self.stage/'output.json').unlink()
        (self.stage/'output.json').symlink_to(outside)
        self.assertIsNone(load_primary(self.pipeline, self.payload))

    def test_remaining_pages_get_a_fresh_author_and_real_provenance(self):
        calls = []
        others = dict(self.primary, pages=[{'path': self.concept['markdown_path'], 'body': 'Expanded mechanism'}])
        class Author:
            def __init__(inner, runner, job, images):
                calls.append((job, images))
            def stage(inner, name, schema, instruction, payload, web):
                self.assertEqual(name, 'depth-writing')
                self.assertTrue(web)
                self.assertEqual(set(payload['candidates']), {self.concept['markdown_path']})
                self.assertEqual(payload['primary_draft'], self.primary)
                for key in ('pages', 'notes', 'registry', 'extraction_index'):
                    self.assertEqual(payload[key], self.payload[key])
                return others
        original = copy.deepcopy(self.payload)
        with patch('automation.primary_drafts.Pipeline', Author):
            result = compose_primary(self.pipeline, 'write all candidates', self.payload)
        self.assertEqual(len(calls), 1)
        self.assertEqual(result['pages'], self.primary['pages'] + others['pages'])
        self.assertEqual(self.payload, original)
        composed = self.pipeline.job/'depth-writing'
        self.assertFalse((composed/'worker.log').exists())
        provenance = json.loads((composed/'composition.json').read_text())
        self.assertEqual(provenance['worker_log_sha256'], self.artifact['worker_log_sha256'])
        self.assertEqual(provenance['composed_output_sha256'], hashlib.sha256((composed/'output.json').read_bytes()).hexdigest())

    def test_remaining_author_path_errors_stop_for_normal_revision(self):
        class Author:
            def __init__(self, *args, **kwargs): pass
            def stage(inner, *args, **kwargs): return self.primary
        with patch('automation.primary_drafts.Pipeline', Author), self.assertRaises(NeedsReview):
            compose_primary(self.pipeline, 'write', self.payload)
        self.assertFalse((self.pipeline.job/'depth-writing/output.json').exists())

    def test_primary_only_candidate_needs_no_extra_author_or_fabricated_log(self):
        payload = dict(self.payload, candidates={self.paper['markdown_path']: 'scaffold'})
        with patch('automation.primary_drafts.Pipeline') as author:
            self.assertEqual(compose_primary(self.pipeline, 'write', payload), self.primary)
            author.assert_not_called()
        self.assertFalse((self.pipeline.job/'depth-writing/worker.log').exists())
        provenance = json.loads((self.pipeline.job/'depth-writing/composition.json').read_text())
        self.assertIsNone(provenance['remaining_stage'])

    def test_invalid_cache_or_revision_feedback_uses_normal_full_author(self):
        for feedback in (None, {'failure': 'fix unsupported fact'}):
            self.pipeline.feedback = feedback
            if feedback is None: self.manifest.unlink()
            with patch.object(Pipeline, 'stage', return_value='normal author') as author:
                self.assertEqual(self.pipeline.stage('depth-writing', ARTICLE, 'write', self.payload, True), 'normal author')
                author.assert_called_once()
                actual_payload = author.call_args.args[3]
                if feedback: self.assertEqual(actual_payload['independent_correction_requests'], feedback)
                self.assertEqual(set(actual_payload['candidates']), set(self.payload['candidates']))

    def test_composite_still_gets_fresh_blind_reader_grader_and_factcheck(self):
        work = self.root/'work'
        content.dump(work/'wiki/registry.json', self.payload['registry'])
        for entity in self.payload['registry']['entities']:
            content.write(work/'wiki'/entity['markdown_path'], content.front(
                {'id': entity['id'], 'title': entity['canonical_name']}, 'scaffold'))
        roles = []
        def fresh_stage(inner, name, schema, instruction, payload, web=False):
            roles.append(name)
            if name == 'depth-writing':
                self.assertTrue(web)
                return dict(self.primary, pages=[{'path': self.concept['markdown_path'], 'body': 'Mechanism body'}])
            if name == 'blind-reading':
                self.assertNotIn('expected', json.dumps(payload))
                self.assertIn('Full body', payload['page'])
                return {'answers': [{'id': i, 'answer': 'Read the current composite page'} for i in range(1, 11)]}
            if name == 'independent-grading':
                return {'grades': [{'id': i, 'correct': True, 'reason': 'Read against original'} for i in range(1, 11)]}
            raise AssertionError(name)
        def factcheck(work, paper, pages, final, sources):
            roles.append('independent-factcheck')
            return {'style': [{'item': i, 'pass': True, 'reason': 'checked'} for i in range(1, 13)],
                    'antipatterns': [{'item': i, 'pass': True, 'reason': 'checked'} for i in range(1, 8)],
                    'coverage': [{'path': p, 'sections': ['Method'], 'unverified': []} for p in final],
                    'findings': [{'path': p, 'claim': 'fact', 'source': 'original', 'reason': 'checked',
                                  'verdict': 'supported'} for p in final], 'review': []}
        self.pipeline.factcheck = factcheck
        self.pipeline.runner.config = {'skill_path': str(Path('skills/wiki-style-writer').resolve())}
        prepared = dict(self.payload['notes'], review=[])
        # Pipeline.__init__ only reads actual style rules; all model stages are mocked.
        with patch.object(Pipeline, 'stage', fresh_stage):
            packet = self.pipeline.run(work, self.paper, self.payload['pages'], prepared,
                                       self.payload['extraction_index'], {})
        self.assertEqual(roles[0], 'depth-writing')
        self.assertCountEqual(roles[1:], ['blind-reading', 'independent-grading', 'independent-factcheck'])
        self.assertLess(roles.index('blind-reading'), roles.index('independent-grading'))
        self.assertEqual(packet['score'], 10)
        self.assertEqual(set(packet['page_hashes']), set(self.payload['candidates']))
        self.assertTrue((self.pipeline.job/'depth-writing/composition.json').exists())


if __name__ == '__main__':
    unittest.main()
