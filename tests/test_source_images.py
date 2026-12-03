import base64
import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path

from automation.source_images import cached_related_images


PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=')


class SourceImageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.sha = 'a'*64
        self.pages = [{'page': 1, 'text': 'First'}, {'page': 2, 'text': 'Second', 'ocr_text': 'Figure label'}]
        self.record = {'sha256': self.sha, 'pages': [dict(p, pdf_page=p['page']) for p in self.pages]}
        (self.root/'state/logs').mkdir(parents=True)

    def cache(self, run='run', pages=None, count=2):
        directory = self.root/'state/logs'/run/self.sha
        images = directory/'page-images'
        images.mkdir(parents=True)
        source = directory/'source.json'
        source.write_text(json.dumps(self.pages if pages is None else pages))
        for number in range(1, count+1):
            (images/('page-%03d.png' % number)).write_bytes(PNG)
        return directory

    def get(self, records=None):
        return cached_related_images(self.root, 'Pprimary', records or {'Prelated': self.record})

    def test_complete_exact_source_match_has_page_and_hash_manifest(self):
        directory = self.cache()
        paths, manifest, missing = self.get()
        self.assertEqual(paths, [directory/'page-images/page-001.png', directory/'page-images/page-002.png'])
        self.assertEqual(missing, {})
        self.assertEqual([row['physical_page'] for row in manifest], [1, 2])
        self.assertEqual(manifest[0]['paper_id'], 'Prelated')
        self.assertEqual(manifest[0]['pdf_sha256'], self.sha)
        self.assertEqual(manifest[0]['image_sha256'], hashlib.sha256(PNG).hexdigest())
        self.assertEqual(manifest[0]['source_json_sha256'], hashlib.sha256((directory/'source.json').read_bytes()).hexdigest())
        self.assertEqual(manifest[0]['path'], paths[0].relative_to(self.root).as_posix())
        self.assertIn('pdf_page', self.record['pages'][0])

    def test_wrong_source_is_not_attached(self):
        self.cache(pages=[dict(self.pages[0], text='Different paper'), self.pages[1]])
        paths, manifest, missing = self.get()
        self.assertEqual((paths, manifest), ([], []))
        self.assertIn('differ', missing['Prelated'])

    def test_incomplete_or_extra_image_set_never_attaches_partial_paper(self):
        for count in (1, 3):
            with self.subTest(count=count):
                self.cache(run='run'+str(count), count=count)
                paths, manifest, missing = self.get()
                self.assertEqual((paths, manifest), ([], []))
                self.assertIn('page-image set', missing['Prelated'])

    def test_primary_is_excluded_even_when_its_record_is_invalid(self):
        self.cache()
        paths, manifest, missing = self.get({'Pprimary': {'sha256': 'bad'}, 'Prelated': self.record})
        self.assertEqual(len(paths), 2)
        self.assertEqual({r['paper_id'] for r in manifest}, {'Prelated'})
        self.assertNotIn('Pprimary', missing)

    def test_image_symlink_and_symlink_parent_are_rejected(self):
        directory = self.cache()
        image = directory/'page-images/page-002.png'
        image.unlink()
        image.symlink_to(directory/'page-images/page-001.png')
        paths, manifest, missing = self.get()
        self.assertEqual((paths, manifest), ([], []))
        self.assertIn('symlink', missing['Prelated'])
        image.unlink()
        image.write_bytes(PNG)
        outside = self.root/'outside'
        (self.root/'state/logs/run').rename(outside)
        (self.root/'state/logs/run').symlink_to(outside, target_is_directory=True)
        self.assertEqual(self.get()[0], [])

    def test_invalid_sha_and_noncontinuous_page_numbers_are_missing(self):
        self.cache()
        invalid = dict(self.record, sha256='../escape')
        self.assertIn('SHA-256', self.get({'Prelated': invalid})[2]['Prelated'])
        invalid = dict(self.record, pages=[{'page': 2, 'pdf_page': 2, 'text': 'First'}])
        self.assertIn('physical page numbers', self.get({'Prelated': invalid})[2]['Prelated'])

    def test_older_complete_matching_cache_can_replace_bad_newer_cache(self):
        good = self.cache('old')
        bad = self.cache('new', count=1)
        os.utime(good/'source.json', ns=(1, 1))
        paths, _, missing = self.get()
        self.assertFalse(missing)
        self.assertTrue(all(good in p.parents for p in paths))
        self.assertTrue((bad/'source.json').exists())

    def test_truncated_png_is_not_counted_as_attached(self):
        directory = self.cache()
        (directory/'page-images/page-002.png').write_bytes(PNG[:-12])
        paths, manifest, missing = self.get()
        self.assertEqual((paths, manifest), ([], []))
        self.assertIn('incomplete PNG', missing['Prelated'])

    def test_legacy_archive_coordinates_match_canonical_source_without_mutation(self):
        self.cache()
        legacy = dict(self.record, pages=[{k: v for k, v in p.items() if k != 'page'}
                                          for p in self.record['pages']])
        paths, manifest, missing = self.get({'Prelated': legacy})
        self.assertEqual(len(paths), 2)
        self.assertFalse(missing)
        self.assertEqual([row['physical_page'] for row in manifest], [1, 2])
        self.assertNotIn('page', legacy['pages'][0])

    def test_explicit_legacy_cache_coordinates_are_also_supported(self):
        legacy = [dict({k: v for k, v in p.items() if k != 'page'}, pdf_page=p['page'])
                  for p in self.pages]
        self.cache(pages=legacy)
        self.assertEqual(len(self.get()[0]), 2)
        self.assertFalse(self.get()[2])

    def test_conflicting_page_aliases_in_archive_or_cache_are_rejected(self):
        directory = self.cache()
        conflict = [dict(self.pages[0], pdf_page=2), self.pages[1]]
        record = dict(self.record, pages=conflict)
        self.assertIn('disagree', self.get({'Prelated': record})[2]['Prelated'])
        (directory/'source.json').write_text(json.dumps(conflict))
        self.assertIn('disagree', self.get()[2]['Prelated'])

    def test_unlabelled_page_order_is_not_guessed(self):
        self.cache(pages=[{'text': 'First'}, {'text': 'Second', 'ocr_text': 'Figure label'}])
        self.assertEqual(self.get()[0], [])
        self.assertIn('physical page numbers', self.get()[2]['Prelated'])


if __name__ == '__main__':
    unittest.main()
