"""Real CLI structured views count as opens; search text and forged prose do not."""
import unittest

from automation.primary_drafts import load_primary, recorded_web_open
from tests import test_primary_drafts as fixtures


class RecordedWebOpenTests(unittest.TestCase):
    def batch(self):
        return {'type': 'web_search', 'action': {'type': 'other'}, 'results': [
            {'type': 'text_result', 'url': 'https://aclanthology.org/2023.emnlp-main.799.pdf',
             'ref_id': 'turn2view4', 'snippet': 'Total lines: 1440'}]}

    def test_individual_and_real_batched_opens_are_accepted(self):
        self.assertTrue(recorded_web_open([{'type': 'web_search', 'action': {'type': 'open_page'}}]))
        self.assertTrue(recorded_web_open([self.batch()]))
        item = self.batch()
        item['results'][0]['snippet'] = ' \nTotal lines:  1440\t '
        self.assertTrue(recorded_web_open([item]))

    def test_searches_query_prose_and_non_view_results_do_not_prove_an_open(self):
        item = self.batch()
        item['action']['type'] = 'search'
        self.assertFalse(recorded_web_open([item]))
        self.assertFalse(recorded_web_open([{'type': 'web_search', 'action': {'type': 'other'},
            'query': 'https://example.org turn2view4 Total lines: 1440'}]))
        for field, value in [('ref_id', 'turn2search4'), ('ref_id', 'prefixturn2view4'),
                             ('snippet', 'The document says Total lines: 1440'),
                             ('snippet', 'Total lines: 1440 extra text'), ('snippet', 'Total lines: 0'),
                             ('snippet', 'Total lines: -1'), ('snippet', 'Total lines: 1.5'),
                             ('url', 'http://example.org/paper'), ('url', 'https://'),
                             ('url', 'https://['),
                             ('url', 'https://example.org/with space')]:
            with self.subTest(field=field, value=value):
                changed = self.batch()
                changed['results'][0][field] = value
                self.assertFalse(recorded_web_open([changed]))

    def test_non_web_items_and_absent_structured_fields_are_rejected(self):
        for changed in (dict(self.batch(), type='agent_message'),
                        dict(self.batch(), action=None),
                        dict(self.batch(), results=[]), dict(self.batch(), results='Total lines: 1440')):
            self.assertFalse(recorded_web_open([changed]))
        for field in ('url', 'ref_id', 'snippet'):
            changed = self.batch()
            del changed['results'][0][field]
            self.assertFalse(recorded_web_open([changed]))

    def test_cache_accepts_original_batch_log_without_rewriting_evidence(self):
        fixture = fixtures.PrimaryDraftTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.events[0]['item'] = self.batch()
        fixture.save_artifact()
        files = [fixture.manifest, fixture.stage/'worker.log', fixture.stage/'output.json']
        before = {path: path.read_bytes() for path in files}
        self.assertIsNotNone(load_primary(fixture.pipeline, fixture.payload))
        self.assertEqual(before, {path: path.read_bytes() for path in files})


if __name__ == '__main__':
    unittest.main()
