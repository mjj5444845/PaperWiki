# -*- coding: utf-8 -*-
"""Folder-driven collection and source-retention regression tests."""
import datetime
import json
import os
from pathlib import Path
import shutil
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from automation import content
from automation.inbox import Runner, sha


class CollectionInboxTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        content.dump(self.root / 'wiki/collections.json', {
            'comprehensive-exam': {
                'title': 'Comprehensive Exam',
                'description': '用于综合考试准备的论文与阅读材料。',
                'inbox_directory': 'comprehensive-exam',
                'retain_source': True,
            },
        })
        config_path = Path(__file__).resolve().parents[1] / 'automation/config.json'
        self.config = json.loads(config_path.read_text(encoding='utf-8'))
        self.runner = Runner(self.root, self.config)

    def pdf(self, relative, payload=b'example PDF content'):
        path = self.runner.inbox / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
        os.utime(path, (time.time() - 1200,) * 2)
        return path

    def publish(self, path):
        found = self.runner.scan()
        digest = sha(path)
        record = self.runner.data['papers'][digest]
        record.update(
            title='Example paper', status='published', attempts=1,
            commit_sha='a' * 40,
            page_url=self.config['base_url'] + 'papers/Pexample.html',
        )
        self.assertIn(digest, found)
        return digest, record

    def old_trash_date(self):
        return (datetime.datetime.now(datetime.timezone.utc)
                - datetime.timedelta(days=self.config['trash_days'] + 1)).isoformat()

    def registry_fixture(self, digest, legacy=False):
        paper = {
            'id': 'Pexample', 'type': '论文', 'canonical_name': 'Example paper',
            'aliases': [], 'field': '研究方法',
            'markdown_path': 'papers/Pexample.md',
            'html_path': 'papers/Pexample.html',
        }
        if not legacy:
            paper['source_sha256'] = digest
        content.dump(self.root / 'wiki/registry.json', {'entities': [paper], 'counts': {'papers': 1}})
        content.write(self.root / 'wiki/papers/Pexample.md', '---\ntitle: Example paper\n---\n原有正文及引文。')
        return paper

    def minimal_work(self, job):
        work = job / 'work'
        shutil.copytree(self.root / 'wiki', work / 'wiki')
        return work

    def tag_record(self, digest):
        return dict(
            sha256=digest, title='Example paper', filename='comprehensive-exam/paper.pdf',
            files=['comprehensive-exam/paper.pdf'], collections=['comprehensive-exam'],
            page_path='wiki/papers/Pexample.md',
        )

    def test_collection_matches_exact_folder_and_nested_subfolders(self):
        for relative in ['comprehensive-exam/paper.pdf',
                         'comprehensive-exam/methods/paper.pdf']:
            with self.subTest(relative=relative):
                self.assertEqual(self.runner.collections_for([relative]), ['comprehensive-exam'])
                self.assertTrue(self.runner.retains_source(relative))
        for relative in ['paper.pdf', 'comprehensive-exam-backup/paper.pdf',
                         'other/comprehensive-exam/paper.pdf']:
            with self.subTest(relative=relative):
                self.assertEqual(self.runner.collections_for([relative]), [])
                self.assertFalse(self.runner.retains_source(relative))

    def test_scan_deduplicates_exam_and_regular_copy_and_keeps_membership(self):
        ordinary = self.pdf('paper.pdf')
        exam = self.pdf('comprehensive-exam/methods/copy.pdf')
        digest = sha(ordinary)
        found = self.runner.scan()
        self.assertEqual(set(found), {digest})
        record = self.runner.data['papers'][digest]
        self.assertEqual(record['collections'], ['comprehensive-exam'])
        self.assertCountEqual(record['files'], ['paper.pdf', 'comprehensive-exam/methods/copy.pdf'])
        self.assertEqual(record['status'], 'pending')
        self.runner.scan()
        self.assertEqual(len(self.runner.data['papers']), 1)
        self.assertEqual(self.runner.summary['new'], 1)
        self.assertEqual(record['collections'], ['comprehensive-exam'])
        self.assertTrue(exam.exists())

    def test_exam_only_published_source_survives_repeated_cleanup(self):
        exam = self.pdf('comprehensive-exam/paper.pdf')
        digest, record = self.publish(exam)
        with patch.object(self.runner, 'remote_has', return_value=True), \
                patch.object(self.runner, 'deployed', return_value='deployment'):
            self.runner.cleanup(0)
            self.runner.cleanup(0)
        self.assertTrue(exam.exists())
        self.assertEqual(sha(exam), digest)
        self.assertFalse(record.get('trash', []))
        self.assertEqual(self.runner.summary['trashed'], [])
        self.assertEqual(self.runner.summary['purged'], [])

    def test_cleanup_removes_regular_duplicate_but_retains_exam_source(self):
        ordinary = self.pdf('paper.pdf')
        exam = self.pdf('comprehensive-exam/paper.pdf')
        digest, record = self.publish(ordinary)
        with patch.object(self.runner, 'remote_has', return_value=True), \
                patch.object(self.runner, 'deployed', return_value='deployment'):
            self.runner.cleanup(0)
        self.assertFalse(ordinary.exists())
        self.assertTrue(exam.exists())
        self.assertEqual(sha(exam), digest)
        self.assertEqual(len(record['trash']), 1)
        self.assertEqual(record['trash'][0]['source'], 'paper.pdf')
        trash_path = self.runner.inbox / record['trash'][0]['path']
        self.assertTrue(trash_path.exists())
        record['trash'][0]['trashed_at'] = self.old_trash_date()
        self.runner.cleanup(0)
        self.assertFalse(trash_path.exists())
        self.assertTrue(exam.exists())
        self.assertEqual(sha(exam), digest)

    def test_cleaned_paper_added_to_exam_folder_is_reclassified_without_new_record(self):
        ordinary = self.pdf('paper.pdf')
        digest, record = self.publish(ordinary)
        with patch.object(self.runner, 'remote_has', return_value=True), \
                patch.object(self.runner, 'deployed', return_value='deployment'):
            self.runner.cleanup(0)
        self.assertEqual(record['status'], 'cleaned')
        exam = self.pdf('comprehensive-exam/paper.pdf')
        self.runner.scan()
        self.assertEqual(len(self.runner.data['papers']), 1)
        self.assertEqual(record['collections'], ['comprehensive-exam'])
        self.assertIn('comprehensive-exam/paper.pdf', record['files'])
        self.assertEqual(record['attempts'], 1)
        self.runner.cleanup(0)
        self.assertTrue(exam.exists())

    def test_legacy_exam_trash_entry_is_not_purged(self):
        exam = self.pdf('comprehensive-exam/paper.pdf')
        digest, record = self.publish(exam)
        destination = self.runner.inbox / '.trash' / digest / 'paper.pdf'
        destination.parent.mkdir(parents=True, exist_ok=True)
        exam.rename(destination)
        record.update(status='cleaned', trash=[{
            'path': destination.relative_to(self.runner.inbox).as_posix(),
            'source': 'comprehensive-exam/paper.pdf',
            'trashed_at': self.old_trash_date(),
            'purged_at': None,
        }])
        self.runner.cleanup(0)
        self.assertTrue(destination.exists())
        self.assertIsNone(record['trash'][0]['purged_at'])

    def test_tag_paper_only_adds_registry_membership_and_supports_legacy_page_path(self):
        for legacy in [False, True]:
            with self.subTest(legacy=legacy):
                digest = 'd' * 64
                paper = self.registry_fixture(digest, legacy=legacy)
                record = self.tag_record(digest)
                original_article = (self.root / 'wiki/papers/Pexample.md').read_bytes()
                job = Path(tempfile.mkdtemp(dir=self.root))
                work = self.minimal_work(job)
                self.assertTrue(self.runner.tag_paper(work, record))
                expected = {'entities': [dict(paper, collections=['comprehensive-exam'])], 'counts': {'papers': 1}}
                self.assertEqual(json.loads(content.read(work / 'wiki/registry.json')), expected)
                self.assertEqual((work / 'wiki/papers/Pexample.md').read_bytes(), original_article)
                self.runner.verify_collection_update(work, record)
                self.assertFalse(self.runner.tag_paper(work, record))

    def test_collection_update_rejects_prose_and_other_registry_changes(self):
        digest = 'd' * 64
        self.registry_fixture(digest)
        record = self.tag_record(digest)
        for mutation in ['prose', 'registry-metadata', 'other-metadata', 'nested-registry', 'deleted-article']:
            with self.subTest(mutation=mutation):
                work = self.minimal_work(Path(tempfile.mkdtemp(dir=self.root)))
                self.runner.tag_paper(work, record)
                if mutation == 'prose':
                    content.write(work / 'wiki/papers/Pexample.md', '未经复核的新正文。')
                elif mutation == 'registry-metadata':
                    registry = json.loads(content.read(work / 'wiki/registry.json'))
                    registry['entities'][0]['field'] = '其他领域'
                    content.dump(work / 'wiki/registry.json', registry)
                elif mutation == 'other-metadata':
                    content.dump(work / 'wiki/other.json', {'unreviewed': True})
                elif mutation == 'nested-registry':
                    content.dump(work / 'wiki/nested/registry.json', {'unreviewed': True})
                else:
                    (work / 'wiki/papers/Pexample.md').unlink()
                with self.assertRaises(ValueError):
                    self.runner.verify_collection_update(work, record)

    def test_published_and_cleaned_duplicates_sync_without_content_reprocessing(self):
        for status in ['published', 'cleaned']:
            with self.subTest(status=status):
                self.runner = Runner(self.root, self.config)
                exam = self.pdf('comprehensive-exam/paper.pdf')
                digest, record = self.publish(exam)
                record.update(status=status, page_path='wiki/papers/Pexample.md')
                record.pop('published_collections', None)
                record.pop('collection_commit_sha', None)
                self.registry_fixture(digest)
                attempts = record['attempts']

                def publish_collection(work, current, baseline, message, commit_key):
                    self.assertEqual(commit_key, 'collection_commit_sha')
                    self.assertEqual(baseline, 'b' * 40)
                    shutil.copy2(work / 'wiki/registry.json', self.root / 'wiki/registry.json')
                    current[commit_key] = 'c' * 40

                with patch.object(self.runner, 'clean_git'), \
                        patch('automation.inbox.git', return_value='b' * 40), \
                        patch.object(self.runner, 'make_work', side_effect=self.minimal_work), \
                        patch.object(self.runner, 'check'), \
                        patch.object(self.runner, 'publish_changes', side_effect=publish_collection) as publish, \
                        patch.object(self.runner, 'worker') as worker, \
                        patch.object(self.runner, 'extract_pdf') as extract, \
                        patch.object(self.runner, 'verify_depth') as depth, \
                        patch('automation.inbox.Pipeline') as pipeline:
                    self.runner.process(digest, ['comprehensive-exam/paper.pdf'])
                publish.assert_called_once()
                worker.assert_not_called()
                extract.assert_not_called()
                depth.assert_not_called()
                pipeline.assert_not_called()
                self.assertEqual(record['attempts'], attempts)
                self.assertEqual(record['status'], status)
                self.assertEqual(record['published_collections'], ['comprehensive-exam'])
                registry = json.loads(content.read(self.root / 'wiki/registry.json'))
                self.assertEqual(registry['entities'][0]['collections'], ['comprehensive-exam'])

    def test_failed_collection_push_retries_commit_without_regenerating_article(self):
        exam = self.pdf('comprehensive-exam/paper.pdf')
        digest, record = self.publish(exam)
        record['page_path'] = 'wiki/papers/Pexample.md'
        self.registry_fixture(digest)

        def interrupted_publish(work, current, baseline, message, commit_key):
            shutil.copy2(work / 'wiki/registry.json', self.root / 'wiki/registry.json')
            current[commit_key] = 'c' * 40
            raise RuntimeError('simulated push interruption')

        with patch.object(self.runner, 'clean_git'), \
                patch('automation.inbox.git', return_value='b' * 40), \
                patch.object(self.runner, 'make_work', side_effect=self.minimal_work), \
                patch.object(self.runner, 'check'), \
                patch.object(self.runner, 'publish_changes', side_effect=interrupted_publish):
            self.runner.process(digest, ['comprehensive-exam/paper.pdf'])
        self.assertEqual(record['collection_commit_sha'], 'c' * 40)
        self.assertIn('collection_error', record)
        self.assertNotIn('published_collections', record)
        self.assertEqual(record['status'], 'published')

        # A fresh scheduler run reloads the persisted commit and local registry.
        self.runner = Runner(self.root, self.config)
        record = self.runner.data['papers'][digest]
        with patch.object(self.runner, 'clean_git'), \
                patch('automation.inbox.git', return_value='b' * 40) as git, \
                patch.object(self.runner, 'make_work', side_effect=self.minimal_work), \
                patch.object(self.runner, 'remote_has', side_effect=[False, True]), \
                patch('automation.inbox.subprocess.run', return_value=SimpleNamespace(returncode=0)), \
                patch.object(self.runner, 'publish_changes') as publish, \
                patch.object(self.runner, 'worker') as worker, \
                patch('automation.inbox.Pipeline') as pipeline:
            self.runner.process(digest, ['comprehensive-exam/paper.pdf'])
        self.assertTrue(any(call.args[:2] == ('pull', '--rebase') for call in git.call_args_list))
        self.assertTrue(any(call.args[:1] == ('push',) for call in git.call_args_list))
        publish.assert_not_called()
        worker.assert_not_called()
        pipeline.assert_not_called()
        self.assertEqual(record['published_collections'], ['comprehensive-exam'])
        self.assertNotIn('collection_error', record)
        self.assertEqual(record['attempts'], 1)

    def test_unrecorded_collection_commit_verifies_and_pushes_local_head(self):
        exam = self.pdf('comprehensive-exam/paper.pdf')
        digest, record = self.publish(exam)
        record['page_path'] = 'wiki/papers/Pexample.md'
        self.registry_fixture(digest)
        self.runner.tag_paper(self.root, record)
        self.assertNotIn('collection_commit_sha', record)
        with patch.object(self.runner, 'clean_git'), \
                patch('automation.inbox.git', return_value='b' * 40) as git, \
                patch.object(self.runner, 'make_work', side_effect=self.minimal_work), \
                patch.object(self.runner, 'remote_has', side_effect=[False, True]) as remote_has, \
                patch('automation.inbox.subprocess.run', return_value=SimpleNamespace(returncode=0)), \
                patch.object(self.runner, 'publish_changes') as publish:
            self.runner.process(digest, ['comprehensive-exam/paper.pdf'])
        self.assertEqual([call.args for call in remote_has.call_args_list], [('b' * 40,), ('b' * 40,)])
        self.assertTrue(any(call.args[:1] == ('push',) for call in git.call_args_list))
        publish.assert_not_called()
        self.assertEqual(record['collection_commit_sha'], 'b' * 40)
        self.assertEqual(record['published_collections'], ['comprehensive-exam'])

    def test_new_paper_is_tagged_before_independent_depth_review(self):
        exam = self.pdf('comprehensive-exam/paper.pdf')
        digest = sha(exam)
        self.runner.scan()
        content.dump(self.root / 'wiki/registry.json', {'entities': [], 'counts': {'papers': 0}})
        content.write(self.root / 'wiki/index.md', content.front({'title': '论文百科'}, '论文阅读库。'))
        paper = dict(id='Pexample', type='论文', canonical_name='Example paper', aliases=[],
                     markdown_path='papers/Pexample.md', html_path='papers/Pexample.html',
                     source_sha256=digest)
        extraction = {'metadata': {'title': {'value': 'Example paper'}}, 'review': []}

        def generate(work, *args):
            content.dump(work / 'wiki/registry.json', {'entities': [paper], 'counts': {'papers': 1}})
            content.write(work / 'wiki/papers/Pexample.md', '论文正文。')
            return paper, [], []

        def review(work, *args):
            registry = json.loads(content.read(work / 'wiki/registry.json'))
            self.assertEqual(registry['entities'][0]['collections'], ['comprehensive-exam'])
            # The tag is still isolated in the candidate while review runs.
            self.assertEqual(json.loads(content.read(self.root / 'wiki/registry.json'))['entities'], [])
            return {'score': 9}

        def publish(work, record, baseline):
            shutil.copytree(work / 'wiki', self.root / 'wiki', dirs_exist_ok=True)
            record['commit_sha'] = 'c' * 40

        with patch.object(self.runner, 'clean_git'), \
                patch('automation.inbox.git', return_value='b' * 40), \
                patch.object(self.runner, 'extract_pdf', return_value=[{'page': 1, 'text': 'Source text'}]), \
                patch.object(self.runner, 'render_source_pages', return_value=[]), \
                patch.object(self.runner, 'worker', return_value=extraction) as worker, \
                patch.object(self.runner, 'make_work', side_effect=self.minimal_work), \
                patch('automation.inbox.content.generate', side_effect=generate), \
                patch('automation.inbox.Pipeline') as pipeline, \
                patch.object(self.runner, 'check') as check, \
                patch.object(self.runner, 'publish', side_effect=publish) as publication, \
                patch.object(self.runner, 'remote_has', return_value=True), \
                patch.object(self.runner, 'wait_deployed', return_value='deployment'):
            pipeline.return_value.prepare.return_value = {'notes': [], 'questions': []}
            pipeline.return_value.run.side_effect = review
            self.runner.process(digest, ['comprehensive-exam/paper.pdf'])
        pipeline.return_value.prepare.assert_called_once()
        pipeline.return_value.run.assert_called_once()
        worker.assert_called_once()
        check.assert_called_once()
        publication.assert_called_once()
        record = self.runner.data['papers'][digest]
        self.assertEqual(record['status'], 'published')
        self.assertEqual(record['quiz_score'], 9)
        self.assertEqual(record['published_collections'], ['comprehensive-exam'])
        self.assertTrue(exam.exists())


if __name__ == '__main__':
    unittest.main()
