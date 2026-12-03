"""Detail attachments must be exact renderings of the registered source PDF."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import fitz
from automation import content
from automation.source_images import cached_detail_images


class DetailImageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.pdf_path = self.root/'inbox/source.pdf'
        self.pdf_path.parent.mkdir()
        with fitz.open() as document:
            for text in ('First page', 'Different second page'):
                page = document.new_page(width=300, height=300)
                page.insert_text((20, 40), text, fontsize=14)
            document.save(self.pdf_path)
        self.sha = hashlib.sha256(self.pdf_path.read_bytes()).hexdigest()
        self.paper = {'id': 'Pexample', 'source_sha256': self.sha}
        self.base = self.root/'state/primary-drafts'/self.sha
        self.base.mkdir(parents=True)
        self.manifest = self.base/'page-detail-manifest.json'
        self.image = self.base/'page-details/first.png'
        self.image.parent.mkdir()
        with fitz.open(self.pdf_path) as document:
            document[0].get_pixmap(matrix=fitz.Matrix(2, 2), clip=fitz.Rect(0, 0, 200, 100),
                                  alpha=False).save(self.image)
        self.row = {'physical_page': 1, 'region': 'table-1', 'pdf_clip_points': [0, 0, 200, 100],
                    'render_matrix': [2, 2], 'alpha': False,
                    'source_pdf_path': self.pdf_path.relative_to(self.root).as_posix(),
                    'source_pdf_sha256': self.sha,
                    'path': self.image.relative_to(self.root).as_posix(),
                    'sha256': hashlib.sha256(self.image.read_bytes()).hexdigest()}
        content.dump(self.manifest, [self.row])

    def assert_rejected(self):
        paths, descriptors, missing = cached_detail_images(self.root, self.paper)
        self.assertEqual(paths, [])
        self.assertEqual(descriptors, [])
        self.assertIn(self.paper['id'], missing)
        self.assertNotIn(str(self.root), json.dumps(missing))
        self.assertNotIn('source.pdf', json.dumps(missing))

    def test_absent_or_empty_optional_manifest_is_not_missing(self):
        self.manifest.unlink()
        self.assertEqual(cached_detail_images(self.root, self.paper), ([], [], {}))
        content.dump(self.manifest, [])
        self.assertEqual(cached_detail_images(self.root, self.paper), ([], [], {}))

    def test_exact_render_returns_only_redacted_location_and_image_hash(self):
        paths, descriptors, missing = cached_detail_images(self.root, self.paper)
        self.assertEqual(paths, [self.image])
        self.assertFalse(missing)
        self.assertEqual(descriptors, [{'paper_id': self.paper['id'], 'physical_page': 1,
            'region': 'table-1', 'clip': [0, 0, 200, 100], 'image_sha256': self.row['sha256']}])
        self.assertNotIn('source_pdf_path', json.dumps(descriptors))
        self.assertNotIn(str(self.root), json.dumps(descriptors))

    def test_changed_source_or_claimed_source_identity_is_rejected(self):
        with self.pdf_path.open('ab') as stream: stream.write(b'changed')
        self.assert_rejected()
        self.pdf_path.write_bytes(self.pdf_path.read_bytes()[:-7])
        content.dump(self.manifest, [dict(self.row, source_pdf_sha256='0'*64)])
        self.assert_rejected()

    def test_valid_png_with_matching_hash_but_different_pdf_page_is_rejected(self):
        with fitz.open(self.pdf_path) as document:
            document[1].get_pixmap(matrix=fitz.Matrix(2, 2), clip=fitz.Rect(0, 0, 200, 100),
                                  alpha=False).save(self.image)
        row = dict(self.row, sha256=hashlib.sha256(self.image.read_bytes()).hexdigest())
        content.dump(self.manifest, [row])
        self.assert_rejected()

    def test_truncated_png_or_hash_tampering_is_rejected(self):
        self.image.write_bytes(self.image.read_bytes()[:-12])
        content.dump(self.manifest, [dict(self.row, sha256=hashlib.sha256(self.image.read_bytes()).hexdigest())])
        self.assert_rejected()

    def test_outside_geometry_and_unbounded_rendering_parameters_are_rejected(self):
        changes = [dict(pdf_clip_points=[-1, 0, 200, 100]),
                   dict(pdf_clip_points=[0, 0, 301, 100]), dict(pdf_clip_points=[100, 0, 0, 100]),
                   dict(pdf_clip_points=[0, 0, 1e300, 100]), dict(pdf_clip_points=[0, 0, float('nan'), 100]),
                   dict(render_matrix=[0, 2]), dict(render_matrix=[5, 2]), dict(render_matrix=[2, float('inf')]),
                   dict(render_matrix=[True, 2]), dict(alpha=0), dict(physical_page=True), dict(physical_page=3)]
        for change in changes:
            with self.subTest(change=change):
                content.dump(self.manifest, [dict(self.row, **change)])
                self.assert_rejected()

    def test_paths_cannot_escape_the_fixed_source_directory_or_use_symlinks(self):
        for change in [dict(path='../outside.png'), dict(path=str(self.image)),
                       dict(path='state/primary-drafts/'+'a'*64+'/outside.png'),
                       dict(source_pdf_path='../source.pdf'), dict(source_pdf_path=str(self.pdf_path))]:
            content.dump(self.manifest, [dict(self.row, **change)])
            self.assert_rejected()
        content.dump(self.manifest, [self.row])
        outside = self.root/'outside.png'
        outside.write_bytes(self.image.read_bytes())
        self.image.unlink()
        self.image.symlink_to(outside)
        self.assert_rejected()

    def test_source_and_manifest_symlinks_are_rejected(self):
        outside = self.root/'source-copy.pdf'
        outside.write_bytes(self.pdf_path.read_bytes())
        self.pdf_path.unlink()
        self.pdf_path.symlink_to(outside)
        self.assert_rejected()
        self.pdf_path.unlink()
        self.pdf_path.write_bytes(outside.read_bytes())
        copy_path = self.root/'manifest-copy.json'
        copy_path.write_bytes(self.manifest.read_bytes())
        self.manifest.unlink()
        self.manifest.symlink_to(copy_path)
        self.assert_rejected()

    def test_excessive_count_duplicate_path_or_one_invalid_member_rejects_whole_set(self):
        for rows in ([self.row]*13, [self.row]*2,
                     [self.row, dict(self.row, path=self.row['path']+'.missing')]):
            content.dump(self.manifest, rows)
            self.assert_rejected()


if __name__ == '__main__':
    unittest.main()
