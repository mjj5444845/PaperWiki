"""Independent pacing probes using only temporary roots and mocked providers."""
import copy
import json
import os
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

from automation import content
from automation.inbox import Runner, sha
from automation.reprocess import RecoveryRunner
from automation import reprocess


class ExamGateIndependentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='exam-gate-independent-', dir=None)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.config = json.loads((Path(__file__).resolve().parents[1] / 'automation/config.json').read_text())
        self.config.update(settle_seconds=1, max_run_seconds=3600, cleanup_hours=0)
        self.assertEqual(self.config['paced_collections'], ['comprehensive-exam'])
        content.dump(self.root / 'wiki/collections.json', {
            'comprehensive-exam': {'title': 'Comprehensive Exam',
                                   'description': 'Fixture collection',
                                   'inbox_directory': 'comprehensive-exam',
                                   'retain_source': True}})
        self.runner = Runner(self.root, copy.deepcopy(self.config))

    def pdf(self, relative, raw=None):
        path = self.runner.inbox / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw if raw is not None else relative.encode())
        os.utime(path, (time.time() - 1200,) * 2)
        return path

    def seed(self, relative, status='pending', raw=None, **extra):
        path = self.pdf(relative, raw)
        digest = sha(path)
        self.runner.scan()
        row = self.runner.data['papers'][digest]
        row.update(status=status, attempts=2, error='prior-state', needs_review=False,
                   title='Fixture paper', commit_sha=None)
        row.update(extra)
        self.runner.save()
        return digest, path

    def run_spies(self, runner=None, **kwargs):
        runner = runner or self.runner
        with patch.object(runner, 'process') as process, \
             patch.object(runner, 'cleanup') as cleanup, \
             patch.object(runner, 'report'):
            result = runner.run(**kwargs)
        return result, process, cleanup

    def test_mixed_scan_holds_every_exam_status_but_processes_normal_documents(self):
        normal, _ = self.seed('ordinary.pdf')
        held = []
        protected = {}
        for status in ['pending', 'failed', 'processing', 'published', 'cleaned']:
            digest, _ = self.seed('comprehensive-exam/' + status + '.pdf', status,
                                  commit_sha='c' * 40 if status == 'processing' else None,
                                  needs_review=status == 'failed')
            held.append(digest)
            protected[digest] = {key: self.runner.data['papers'][digest].get(key) for key in
                                 ['status', 'attempts', 'error', 'needs_review', 'commit_sha',
                                  'published_collections']}
        result, process, cleanup = self.run_spies(cleanup_hours=0)
        self.assertEqual(result, 0)
        self.assertEqual([call.args[0] for call in process.call_args_list], [normal])
        cleanup.assert_called_once_with(0)
        for digest in held:
            self.assertEqual({key: self.runner.data['papers'][digest].get(key) for key in
                              protected[digest]}, protected[digest])

    def test_already_online_ordinary_paper_new_exam_copy_never_syncs_a_tag(self):
        digest, ordinary = self.seed('old-ordinary.pdf', 'published', b'same retained source',
                                     commit_sha='a' * 40, published_collections=[])
        self.assertNotIn('comprehensive-exam', self.runner.data['papers'][digest].get('collections', []))
        exam = self.pdf('comprehensive-exam/new-copy.pdf', ordinary.read_bytes())
        with patch.object(self.runner, 'process', wraps=self.runner.process) as process, \
             patch.object(self.runner, 'sync_collections') as sync, \
             patch.object(self.runner, 'cleanup') as cleanup, \
             patch.object(self.runner, 'report'):
            self.assertEqual(self.runner.run(), 0)
        process.assert_not_called()
        sync.assert_not_called()
        cleanup.assert_called_once()
        row = self.runner.data['papers'][digest]
        self.assertEqual(row['status'], 'published')
        self.assertEqual(row['published_collections'], [])
        self.assertEqual(row['collections'], ['comprehensive-exam'])
        self.assertTrue(exam.exists())

    def test_same_sha_normal_copy_cannot_bypass_exam_path_gate(self):
        ordinary = self.pdf('ordinary.pdf', b'one exact paper')
        exam = self.pdf('comprehensive-exam/subfolder/exam.pdf', ordinary.read_bytes())
        _, process, cleanup = self.run_spies()
        process.assert_not_called()
        cleanup.assert_called_once()
        self.assertEqual(len(self.runner.data['papers']), 1)
        row = self.runner.data['papers'][sha(exam)]
        self.assertEqual(row['collections'], ['comprehensive-exam'])
        self.assertEqual(len(row['files']), 2)

    def test_similarly_named_folders_and_plain_normal_documents_are_unpaced(self):
        paths = [self.pdf(relative) for relative in ['plain.pdf',
                 'comprehensive-examination/similar.pdf', 'comprehensive-exam-old/other.pdf']]
        _, process, cleanup = self.run_spies()
        self.assertEqual({call.args[0] for call in process.call_args_list}, {sha(p) for p in paths})
        cleanup.assert_called_once()

    def test_ledger_membership_historical_files_and_legacy_filename_cannot_bypass(self):
        cases = [({'collections': ['comprehensive-exam']}, 'ledger'),
                 ({'files': ['current.pdf', 'comprehensive-exam/removed-source.pdf']}, 'history'),
                 ({'filename': 'comprehensive-exam/legacy-source.pdf', 'files': ['current.pdf']}, 'filename')]
        for fields, name in cases:
            with self.subTest(source=name):
                digest, _ = self.seed('current.pdf', raw=name.encode())
                row = self.runner.data['papers'][digest]
                row.update(fields)
                self.runner.save()
                self.assertEqual(self.runner.paced_collections_for(digest, ['current.pdf']),
                                 ['comprehensive-exam'])
                _, process, cleanup = self.run_spies()
                self.assertNotIn(digest, [call.args[0] for call in process.call_args_list])
                cleanup.assert_called_once()

    def test_actual_cleanup_still_moves_only_normal_copy_and_preserves_exam_pdf(self):
        digest, ordinary = self.seed('ordinary-copy.pdf', 'published', b'one published paper',
                                     commit_sha='a' * 40)
        exam = self.pdf('comprehensive-exam/retained.pdf', ordinary.read_bytes())
        with patch.object(self.runner, 'process') as process, \
             patch.object(self.runner, 'remote_has', return_value=True), \
             patch.object(self.runner, 'deployed', return_value='synthetic verified deployment'), \
             patch.object(self.runner, 'report'):
            self.assertEqual(self.runner.run(cleanup_hours=0), 0)
        process.assert_not_called()
        self.assertFalse(ordinary.exists())
        self.assertTrue(exam.exists())
        row = self.runner.data['papers'][digest]
        self.assertEqual(len(row['trash']), 1)
        self.assertEqual(row['trash'][0]['source'], 'ordinary-copy.pdf')
        self.assertTrue((self.runner.inbox / row['trash'][0]['path']).exists())

    def test_cleanup_only_still_runs_cleanup_without_scan_or_process(self):
        self.pdf('comprehensive-exam/not-yet-scanned.pdf')
        with patch.object(self.runner, 'scan') as scan, \
             patch.object(self.runner, 'process') as process, \
             patch.object(self.runner, 'cleanup') as cleanup, \
             patch.object(self.runner, 'report'):
            self.assertEqual(self.runner.run(cleanup_hours=0, cleanup_only=True), 0)
        scan.assert_not_called()
        process.assert_not_called()
        cleanup.assert_called_once_with(0)

    def test_absent_or_empty_config_retains_legacy_processing_behavior(self):
        normal = self.pdf('ordinary.pdf')
        exam = self.pdf('comprehensive-exam/exam.pdf')
        for mode in ['absent', 'empty']:
            with self.subTest(mode=mode):
                config = copy.deepcopy(self.config)
                if mode == 'absent': config.pop('paced_collections')
                else: config['paced_collections'] = []
                runner = Runner(self.root, config)
                _, process, cleanup = self.run_spies(runner)
                self.assertEqual({call.args[0] for call in process.call_args_list}, {sha(normal), sha(exam)})
                cleanup.assert_called_once()

    def test_direct_controlled_process_is_unchanged_for_published_exam_duplicate(self):
        digest, _ = self.seed('comprehensive-exam/published.pdf', 'published')
        with patch.object(self.runner, 'sync_collections') as sync:
            self.runner.process(digest, ['comprehensive-exam/published.pdf'])
        sync.assert_called_once_with(self.runner.data['papers'][digest])

    def test_unknown_duplicate_or_nonlist_paced_configuration_rejected(self):
        for value in [['unknown-collection'], ['comprehensive-exam', 'comprehensive-exam'],
                      'comprehensive-exam', [None]]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                Runner(self.root, dict(self.config, paced_collections=value))

    def run_reprocess(self, arguments):
        runner = RecoveryRunner(self.root, copy.deepcopy(self.config))
        prepared, processed = [], []
        def prepare(digest, files): prepared.append(digest)
        def process(digest, files):
            processed.append(digest)
            runner.data['papers'][digest]['status'] = 'published'
        with patch.object(reprocess, 'RecoveryRunner', return_value=runner), \
             patch('sys.argv', ['reprocess'] + arguments), \
             patch.object(runner, 'clean_git'), \
             patch.object(runner, 'prepare_job', side_effect=prepare), \
             patch.object(runner, 'process', side_effect=process), \
             patch.object(runner, 'cleanup') as cleanup, \
             patch.object(runner, 'report'):
            self.assertEqual(reprocess.main(), 0)
        return runner, prepared, processed, cleanup

    def test_default_reprocess_filters_before_exam_reset_and_preparation(self):
        normal, _ = self.seed('ordinary.pdf', 'failed', needs_review=True)
        exam, _ = self.seed('comprehensive-exam/held.pdf', 'failed', needs_review=True)
        prior = copy.deepcopy(self.runner.data['papers'][exam])
        runner, prepared, processed, cleanup = self.run_reprocess([])
        self.assertEqual(prepared, [normal])
        self.assertEqual(processed, [normal])
        after = runner.data['papers'][exam]
        for key in ['status', 'attempts', 'error', 'needs_review', 'recovery_history']:
            self.assertEqual(after.get(key), prior.get(key), key)
        cleanup.assert_called_once_with(0, only=None)

    def test_explicit_sha_and_cohort_recovery_still_process_exact_exam_selection(self):
        normal, _ = self.seed('ordinary.pdf', 'failed', needs_review=True)
        exam, _ = self.seed('comprehensive-exam/controlled.pdf', 'failed', needs_review=True)
        initial = copy.deepcopy(self.runner.data)
        cohort = self.root / 'explicit-cohort.json'
        content.dump(cohort, [exam])
        for args in [['--sha', exam], ['--cohort', str(cohort)]]:
            with self.subTest(arguments=args):
                self.runner.data = copy.deepcopy(initial)
                self.runner.save()
                runner, prepared, processed, cleanup = self.run_reprocess(args)
                self.assertEqual(prepared, [exam])
                self.assertEqual(processed, [exam])
                self.assertEqual(runner.data['papers'][normal]['status'], 'failed')
                self.assertEqual(runner.data['papers'][normal]['attempts'], 2)
                self.assertEqual(runner.data['papers'][normal]['error'], 'prior-state')
                cleanup.assert_called_once_with(0, only={exam})


if __name__ == '__main__':
    unittest.main()
