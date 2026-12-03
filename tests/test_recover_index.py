import copy
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from automation import content
from automation.recover_index import recover_index


class RecoverIndexTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.runner = SimpleNamespace(root=self.root)
        self.digest = 'a'*64
        self.job = self.root/'state/logs/new'/self.digest
        self.job.mkdir(parents=True)
        content.dump(self.root/'wiki/registry.json', {'entities': []})
        self.pages = [{'page': 1, 'text': 'Title\nWe use 2 items.'}]
        evidence = {'page': 1, 'section': 'Method', 'quote': 'We use 2 items.'}
        fact = {'text': '使用2项。', 'evidence': [evidence]}
        self.valid = {'metadata': {k: {'value': '', 'evidence': []} for k in
                                  ['title','title_zh','authors','year','venue','doi','arxiv','code']},
                      'field': 'Test', 'introduced_methods': [], 'lead': [fact],
                      'background': [], 'method': [fact], 'contributions': [fact]*3,
                      'datasets': [], 'results': [], 'limitations': [], 'concepts': [],
                      'cites_existing': [], 'review': [], 'publishable': True,
                      'checklist': [{'item': i, 'status': 'pass', 'reason': 'Index only'} for i in range(1,13)]}
        self.valid['metadata']['title'] = {'value': 'Title', 'evidence': [dict(evidence, quote='Title')]}

    def cache(self, value, digest=None):
        target = self.root/'state/logs/old'/(digest or self.digest)/'extraction.json'
        content.dump(target, value)
        return target

    def test_valid_cache_is_revalidated_and_provenance_saved(self):
        source = self.cache(self.valid)
        pipeline = SimpleNamespace(stage=Mock())
        actual = recover_index(self.runner, self.pages, self.job, pipeline)
        self.assertEqual(actual, self.valid)
        pipeline.stage.assert_not_called()
        trace = json.loads((self.job/'index-recovery.json').read_text())
        self.assertEqual(trace['cache']['path'], source.relative_to(self.root/'state/logs').as_posix())
        self.assertEqual(len(trace['cache']['sha256']), 64)
        self.assertEqual(trace['status'], 'validated')

    def test_invalid_cache_cannot_bypass_validation(self):
        invalid = copy.deepcopy(self.valid)
        invalid['method'][0]['text'] = '使用100项。'
        self.cache(invalid)
        pipeline = SimpleNamespace(stage=Mock(side_effect=[invalid, invalid]))
        with self.assertRaisesRegex(ValueError, '两次修复后仍未通过'):
            recover_index(self.runner, self.pages, self.job, pipeline)
        self.assertEqual(pipeline.stage.call_count, 2)
        self.assertEqual([c.args[0] for c in pipeline.stage.call_args_list],
                         ['index-repair-1', 'index-repair-2'])
        self.assertIn('数字未出现在就近证据', pipeline.stage.call_args.args[3]['validation_error'])
        self.assertFalse((self.job/'extraction.json').exists())

    def test_repaired_index_is_validated_before_acceptance(self):
        invalid = copy.deepcopy(self.valid)
        invalid['metadata']['title']['evidence'][0]['quote'] = 'Missing title'
        self.cache(invalid)
        pipeline = SimpleNamespace(stage=Mock(return_value=self.valid))
        self.assertEqual(recover_index(self.runner, self.pages, self.job, pipeline), self.valid)
        self.assertEqual(pipeline.stage.call_args.args[0], 'index-repair-1')

    def test_code_metadata_requires_explicit_original_https_url(self):
        for address in ['http://example.org/code', 'example.org/code', 'https://']:
            with self.subTest(address=address):
                data = copy.deepcopy(self.valid)
                data['metadata']['code'] = {'value': address, 'evidence': [
                    {'page': 1, 'section': 'Code', 'quote': address}]}
                pages = [{'page': 1, 'text': self.pages[0]['text']+'\n'+address}]
                with self.assertRaisesRegex(ValueError, '完整HTTPS网址'):
                    content.validate(data, pages)
        data = copy.deepcopy(self.valid)
        address = 'https://example.org/code'
        data['metadata']['code'] = {'value': address, 'evidence': [
            {'page': 1, 'section': 'Code', 'quote': address}]}
        pages = [{'page': 1, 'text': self.pages[0]['text']+'\n'+address}]
        content.validate(data, pages)
        data['metadata']['code'] = {'value': '', 'evidence': []}
        content.validate(data, self.pages)

    def test_other_pdf_cache_is_not_reused(self):
        self.cache(self.valid, 'b'*64)
        pipeline = SimpleNamespace(stage=Mock(return_value=self.valid))
        recover_index(self.runner, self.pages, self.job, pipeline)
        self.assertEqual(pipeline.stage.call_args.args[0], 'index-extraction')

    def test_malformed_cache_requires_valid_repair(self):
        target = self.cache(self.valid)
        target.write_text('{invalid')
        pipeline = SimpleNamespace(stage=Mock(return_value=self.valid))
        recover_index(self.runner, self.pages, self.job, pipeline)
        self.assertEqual(pipeline.stage.call_args.args[0], 'index-repair-1')

    def test_nonexistent_concept_cannot_pass_cached_index(self):
        invalid = copy.deepcopy(self.valid)
        invalid['concepts'] = [{'original_term': 'items', 'canonical_name': '物项',
                                'existing_id': 'Cmissing', 'aliases': [], 'stable': True,
                                'prerequisite': True, 'definition': {'text': '', 'evidence': []},
                                'application': self.valid['method'][0]}]
        self.cache(invalid)
        pipeline = SimpleNamespace(stage=Mock(return_value=self.valid))
        recover_index(self.runner, self.pages, self.job, pipeline)
        self.assertIn('必须精确匹配', pipeline.stage.call_args.args[3]['validation_error'])

    def test_new_concept_is_left_to_generate_inclusion_gates(self):
        data = copy.deepcopy(self.valid)
        data['concepts'] = [{'original_term': 'items', 'canonical_name': '物项',
                             'existing_id': '', 'aliases': [], 'stable': True,
                             'prerequisite': True, 'definition': self.valid['method'][0],
                             'application': self.valid['method'][0]}]
        self.cache(data)
        pipeline = SimpleNamespace(stage=Mock())
        self.assertEqual(recover_index(self.runner, self.pages, self.job, pipeline), data)
        pipeline.stage.assert_not_called()


if __name__ == '__main__':
    unittest.main()
