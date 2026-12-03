import copy
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from automation import content
from automation.depth import Pipeline, NeedsReview, evaluate


class ParallelFactcheckTests(unittest.TestCase):
    def test_separate_inputs_concurrent_roles_and_failed_verdict_retained(self):
        for failing in (False, True):
            with self.subTest(failing=failing), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                runner = SimpleNamespace(root=root, config={'skill_path': str(Path('skills/wiki-style-writer').resolve())})
                pipeline = Pipeline(runner, root/'review', images=['current-source.png'])
                barrier = threading.Barrier(2)
                paths = {'papers/Pnew.md': 'Primary facts https://example.org/primary',
                         'concepts/Cx.md': 'Mechanism facts https://example.org/mechanism'}
                sources = [{'url':'https://example.org/'+name} for name in ('primary','mechanism','unbound')]
                jobs = []
                def check(child, work, paper, pages, final, sources):
                    jobs.append(child.job)
                    self.assertEqual(child.images, [str(Path('current-source.png').resolve())])
                    self.assertEqual(len(final), 1)
                    path = next(iter(final))
                    expected='primary' if path.startswith('papers') else 'mechanism'
                    self.assertEqual({s['url'] for s in sources},
                                     {'https://example.org/'+expected,'https://example.org/unbound'})
                    barrier.wait(timeout=5)
                    child.images.append(path+'-scoped.png')
                    return {'findings': [{'path': path, 'claim': final[path], 'source': 'PDF p2',
                                'verdict': 'error' if failing and path.startswith('concepts') else 'supported',
                                'reason': 'actual independent finding'}],
                            'coverage': [{'path': path, 'sections': ['all sections'], 'unverified': []}],
                            'style': [{'item': i, 'pass': True, 'reason': path+' checked'} for i in range(1,13)],
                            'antipatterns': [{'item': i, 'pass': True, 'reason': path+' checked'} for i in range(1,8)],
                            'review': [path+' source scope recorded']}
                original_images = list(pipeline.images)
                with patch.object(Pipeline, '_factcheck_page', check):
                    audit = pipeline.factcheck(root, {'id': 'Pnew'}, [], paths, sources)
                self.assertEqual(pipeline.images, original_images)
                self.assertEqual(len(set(jobs)), 2)
                self.assertEqual({x['path'] for x in audit['coverage']}, set(paths))
                self.assertEqual(len(audit['findings']), 2)
                self.assertTrue(all(all(p in row['reason'] for p in paths) for row in audit['style']))
                a={'answers':[{'id':i,'answer':'page-derived answer'} for i in range(1,11)]}
                g={'grades':[{'id':i,'correct':True,'reason':'source checked'} for i in range(1,11)]}
                if failing:
                    with self.assertRaises(NeedsReview): evaluate(a,g,audit,paths)
                else: self.assertEqual(evaluate(a,g,audit,paths),10)
                self.assertTrue((pipeline.job/'independent-factcheck/composition.json').is_file())

    def test_missing_per_page_coverage_cannot_be_hidden_by_merge(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            runner=SimpleNamespace(root=root, config={'skill_path': str(Path('skills/wiki-style-writer').resolve())})
            pipeline=Pipeline(runner,root/'review')
            def check(child,*args): return {'coverage': []}
            with patch.object(Pipeline,'_factcheck_page',check), self.assertRaises(NeedsReview):
                pipeline.factcheck(root,{'id':'Pnew'},[],{'papers/Pnew.md':'a','concepts/Cx.md':'b'},[])

if __name__=='__main__':unittest.main()
