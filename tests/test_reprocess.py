import json
from pathlib import Path
import tempfile
import os
import time
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from automation import content
from automation.depth import NeedsReview, digest
from automation.reprocess import PreparedPipeline, RecoveryRunner, scan_requested


class ReprocessTests(unittest.TestCase):
    def test_explicit_cohort_cleanup_preserves_unrequested_published_sources(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            config=json.loads(Path('automation/config.json').read_text())
            config['paced_collections']=[]
            runner=RecoveryRunner(root,config)
            hashes={}
            for name in ('original.pdf','later.pdf'):
                path=runner.inbox/name;path.write_bytes(name.encode())
                os.utime(path,(time.time()-1200,)*2)
                h=hashlib.sha256(path.read_bytes()).hexdigest();hashes[name]=h
                runner.data['papers'][h]={'sha256':h,'filename':name,'files':[name],
                    'status':'published','commit_sha':'verified-public-commit'}
            with patch.object(runner,'remote_has',return_value=True),patch.object(runner,'deployed',return_value='verified'):
                runner.cleanup(0,only={hashes['original.pdf']})
            self.assertFalse((runner.inbox/'original.pdf').exists())
            self.assertTrue((runner.inbox/'later.pdf').exists())
            self.assertEqual(runner.data['papers'][hashes['later.pdf']]['status'],'published')
            self.assertFalse((runner.state/'last_cleanup.txt').exists())

    def test_recovery_cohort_does_not_scan_or_register_new_exam_sources(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            config=json.loads(Path('automation/config.json').read_text())
            config['paced_collections']=[]
            runner=RecoveryRunner(root,config)
            source=runner.inbox/'original.pdf';source.write_bytes(b'original')
            exam=runner.inbox/'comprehensive-exam/new.pdf';exam.parent.mkdir();exam.write_bytes(b'exam')
            for path in (source,exam):os.utime(path,(time.time()-1200,)*2)
            h=hashlib.sha256(source.read_bytes()).hexdigest()
            runner.data['papers'][h]={'sha256':h,'filename':'original.pdf','files':['original.pdf'],'status':'pending'}
            found=scan_requested(runner,{h})
            self.assertEqual(set(found),{h})
            self.assertEqual(set(runner.data['papers']),{h})
            self.assertTrue(exam.exists())
            with self.assertRaisesRegex(ValueError,'未登记'):
                scan_requested(runner,{'f'*64})

    def test_frozen_source_must_match_current_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            job=Path(tmp)/'depth';job.mkdir()
            prepared={'notes':[{'page':1,'section':'Method','note':'mechanism','quote':'source'}],
                      'questions':[{'id':i,'question':'How?','expected':'source',
                                    'evidence':[{'page':1,'section':'Method','quote':'source'}]} for i in range(1,11)],
                      'omitted_sections':[], 'review':[]}
            pages=[{'page':1,'text':'source'}]
            content.dump(job.parent/'prepared.json',prepared)
            content.dump(job/'prepared.json',prepared)
            freeze={'source_pages_sha256':digest(pages),'questions_sha256':digest(prepared['questions']),
                    'audit':{'grades':[{'id':i,'correct':True,'reason':'checked against source'} for i in range(1,11)]}}
            content.dump(job/'question-freeze.json',freeze)
            pipeline=object.__new__(PreparedPipeline);pipeline.job=job
            self.assertEqual(pipeline.prepare(pages),prepared)
            with self.assertRaisesRegex(NeedsReview,'哈希变化'):
                pipeline.prepare([{'page':1,'text':'changed source'}])
            freeze['audit']['grades'][0]['correct']=False
            content.dump(job/'question-freeze.json',freeze)
            with self.assertRaisesRegex(NeedsReview,'独立源文审核'):
                pipeline.prepare(pages)

    def test_failed_articles_receive_new_independent_passes_without_changing_quiz(self):
        with tempfile.TemporaryDirectory() as tmp:
            pipeline=object.__new__(PreparedPipeline)
            pipeline.job=Path(tmp);pipeline.images=[]
            pipeline.runner=SimpleNamespace(note=lambda _:None)
            prepared={'questions':[{'id':1,'question':'fixed','expected':'fixed'}]}
            snapshot=json.dumps(prepared)
            instances=[]
            class FailedPass:
                def __init__(self,runner,job,images):
                    self.job=job;self.job.mkdir();instances.append(self)
                def run(self,*args):
                    raise NeedsReview('source does not support claim')
            with patch('automation.reprocess.ArticleRevisionPipeline',FailedPass):
                with self.assertRaises(NeedsReview):
                    pipeline.run(None,{'canonical_name':'Paper'},[],prepared,{}, {})
            self.assertEqual(len(instances),3)
            self.assertIsNone(instances[0].feedback)
            self.assertIn('source does not support claim',instances[1].feedback['failure'])
            self.assertEqual(json.dumps(prepared),snapshot)
            self.assertFalse((pipeline.job/'depth-qa.json').exists())


if __name__=='__main__':
    unittest.main()
