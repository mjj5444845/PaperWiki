import hashlib
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
from unittest.mock import patch
import unittest

from automation import content
from automation.depth import Pipeline


class LinkScopeIntegrationTests(unittest.TestCase):
    def test_old_prose_is_not_reauthored_and_link_rollback_is_hash_bound(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve();work=root/'work'
            def entity(eid,kind,title,path):
                return {'id':eid,'type':kind,'canonical_name':title,'aliases':[], 'markdown_path':path}
            old=entity('Pold','论文','Old paper','papers/Pold.md')
            primary=entity('Pnew','论文','New paper','papers/Pnew.md')
            target=entity('Ccal','概念','群体校准','concepts/Ccal.md')
            oldtext=content.front({'id':'Pold','title':'Old paper'},'旧研究讨论群体校准。')
            linked=content.front({'id':'Pold','title':'Old paper'},'旧研究讨论[[群体校准]]。')
            content.dump(root/'wiki/registry.json',{'entities':[old]})
            content.dump(work/'wiki/registry.json',{'entities':[old,primary,target]})
            content.write(work/'wiki'/old['markdown_path'],linked)
            for e in (primary,target):
                content.write(work/'wiki'/e['markdown_path'],content.front({'id':e['id'],'title':e['canonical_name']},'scaffold'))
            runner=SimpleNamespace(root=root,review=[],config={'skill_path':str(Path('skills/wiki-style-writer').resolve())})
            pipeline=Pipeline(runner,root/'job')
            prepared={'questions':[{'id':i,'question':'Question','expected':'Source'} for i in range(1,11)],'review':[]}
            authored={primary['markdown_path']:'Primary final body',target['markdown_path']:'Final target definition'}
            def stage(name,schema,instruction,payload,web=False):
                if name=='depth-writing':
                    self.assertEqual(set(payload['candidates']),set(authored))
                    return {'pages':[{'path':p,'body':v} for p,v in authored.items()],
                        'sources':[{'url':'https://example.org/public','title':'Public paper','locator':'p2','quote':'text','supports':'mechanism','kind':'primary'}],'review':[]}
                if name=='blind-reading':
                    self.assertNotIn('expected',json.dumps(payload));self.assertIn('Primary final body',payload['page'])
                    return {'answers':[{'id':i,'answer':'page answer'} for i in range(1,11)]}
                if name=='independent-grading':return {'grades':[{'id':i,'correct':True,'reason':'source checked'} for i in range(1,11)]}
                self.fail(name)
            pipeline.stage=stage
            def factcheck(work,paper,pages,final,sources):
                self.assertEqual(set(final),set(authored))
                return {'findings':[{'path':p,'claim':'new facts','source':'public original p2','reason':'checked','verdict':'supported'} for p in final],
                    'coverage':[{'path':p,'sections':['full article'],'unverified':[]} for p in final],
                    'style':[{'item':i,'pass':True,'reason':'checked'} for i in range(1,13)],
                    'antipatterns':[{'item':i,'pass':True,'reason':'checked'} for i in range(1,8)],'review':[]}
            pipeline.factcheck=factcheck
            def linkreview(classification,final,registry,stage):
                self.assertEqual(set(classification['link_pages']),{old['markdown_path']})
                self.assertIn('Final target definition',final[target['markdown_path']])
                return {'link_pages':{old['markdown_path']:oldtext},'proofs':classification['proofs'],
                    'link_report':{'raw_verdict':'error','rollback':'removed only new wrapper'},
                    'audit':{'findings':[{'path':old['markdown_path'],'claim':'visible prose unchanged','source':'before/after exact comparison','verdict':'supported','reason':'failed binding removed; no old scientific claim rechecked'}],
                             'coverage':[{'path':old['markdown_path'],'sections':['link change only'],'unverified':[]}],
                             'review':['Old scientific facts were not revalidated.']}}
            with patch('automation.link_reviews.review_link_only_changes',linkreview):
                packet=pipeline.run(work,primary,[],prepared,{}, {old['markdown_path']:oldtext})
            self.assertEqual(packet['page_hashes'][old['markdown_path']],hashlib.sha256(oldtext.encode()).hexdigest())
            self.assertEqual(packet['review_scopes'][old['markdown_path']],'unchanged_prose_and_independent_link_semantics')
            self.assertEqual(packet['review_scopes'][primary['markdown_path']],'full_article')
            self.assertEqual(content.read(work/'wiki'/old['markdown_path']),oldtext)
            self.assertEqual(packet['link_change_review']['link_report']['raw_verdict'],'error')
            self.assertEqual(len(packet['audit']['coverage']),3)

if __name__=='__main__':unittest.main()
