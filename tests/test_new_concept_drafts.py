"""Only new, single-paper, byte-recorded concept proposals may skip authoring."""
import copy,hashlib,json,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from automation import content
from automation.depth import digest,Pipeline
from automation.new_concept_drafts import concept_navigation,load_new_concept
from automation.primary_drafts import compose_primary
from tests import test_primary_drafts as fixtures


class NewConceptDraftTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        self.root=Path(temp.name).resolve();self.h='a'*64;self.cid='C0123456789ab'
        self.paper={'id':'Pparent','type':'论文','source_sha256':self.h,
                    'markdown_path':'papers/Pparent.md','canonical_name':'Parent','aliases':[]}
        self.entity={'id':self.cid,'type':'概念','source_sha256':self.h,
            'markdown_path':'concepts/'+self.cid+'.md','canonical_name':'New concept','aliases':['New alias'],
            'appears_in_papers':['Pparent'],'field':'ML','evidence':[{'page':1,'quote':'original'}]}
        self.others=[{'id':'Cold'+str(i),'type':'概念','markdown_path':'concepts/Cold'+str(i)+'.md',
                     'canonical_name':'Known '+str(i),'aliases':[]} for i in range(3)]
        self.baseline={'entities':self.others}
        content.dump(self.root/'wiki/registry.json',self.baseline)
        self.payload={'pages':[{'page':1,'text':'original'}],'notes':{'questions':[{'id':1,'question':'fixed'}]},
            'extraction_index':{'index':'original'},'registry':{'entities':[self.paper,self.entity]+self.others},
            'candidates':{self.entity['markdown_path']:'scaffold'}}
        self.pipeline=SimpleNamespace(runner=SimpleNamespace(root=self.root),primary_paper=self.paper,feedback=None)
        self.draft={'pages':[{'path':self.entity['markdown_path'],
            'body':'Definition and [[Known 0]].\n\n## 在本站论文中的应用\n\n[[Parent]] module.\n\n## 参见\n\n- [[Known 0]]\n- [[Known 1]]\n- [[Known 2]]\n\n## 参考文献\n\nSource.'}],
            'sources':[{'url':'https://example.org/original','title':'Original','locator':'Method',
                        'quote':'literal','supports':'definition','kind':'primary'}],'review':[]}
        self.stage=self.root/'state/new-concept-drafts'/self.h/self.cid/'runs/one/depth-writing'
        self.stage.mkdir(parents=True);self.manifest=self.stage.parents[2]/'artifact.json'
        self.save()

    def save(self,events=None):
        content.dump(self.stage/'output.json',self.draft)
        if events is None:events=[{'type':'item.completed','item':{'type':'web_search','action':{'type':'open_page'}}},
            {'type':'item.completed','item':{'type':'agent_message','text':json.dumps(self.draft)}},{'type':'turn.completed'}]
        (self.stage/'worker.log').write_text('\n'.join(json.dumps(e) for e in events))
        rel=lambda p:p.relative_to(self.root).as_posix()
        self.artifact=dict(paper_id=self.paper['id'],concept_id=self.cid,concept_path=self.entity['markdown_path'],
            canonical_name=self.entity['canonical_name'],aliases=self.entity['aliases'],
            concept_identity_sha256=digest(self.entity),source_pages_sha256=digest(self.payload['pages']),
            questions_sha256=digest(self.payload['notes']['questions']),index_sha256=digest(self.payload['extraction_index']),
            output_path=rel(self.stage/'output.json'),output_sha256=hashlib.sha256((self.stage/'output.json').read_bytes()).hexdigest(),
            worker_log_path=rel(self.stage/'worker.log'),worker_log_sha256=hashlib.sha256((self.stage/'worker.log').read_bytes()).hexdigest(),role_stage_path=rel(self.stage))
        content.dump(self.manifest,self.artifact)

    def loaded(self):return load_new_concept(self.pipeline,self.payload,self.entity['markdown_path'])

    def test_new_proposal_is_accepted_but_feedback_never_reuses_it(self):
        self.assertIsNotNone(self.loaded())
        self.pipeline.feedback={'failure':'revise'}
        self.assertIsNone(self.loaded())

    def test_public_id_path_or_normalized_name_and_alias_reject_proposal(self):
        for old in [self.entity,dict(self.others[0],id=self.cid),
                    dict(self.others[0],markdown_path=self.entity['markdown_path']),
                    dict(self.others[0],canonical_name=' New CONCEPT '),
                    dict(self.others[0],aliases=['New alias'])]:
            with self.subTest(old=old):
                content.dump(self.root/'wiki/registry.json',{'entities':[old]})
                self.assertIsNone(self.loaded())

    def test_existing_history_wrong_source_or_identity_mismatch_falls_back(self):
        for key,value in [('appears_in_papers',['Pparent','Polder']),('source_sha256','b'*64),
                          ('type','论文'),('aliases',['Changed']),('canonical_name','Changed')]:
            old=copy.deepcopy(self.entity);self.entity[key]=value
            self.assertIsNone(self.loaded());self.entity.clear();self.entity.update(old)
        for key in ['paper_id','concept_id','concept_path','concept_identity_sha256',
                    'source_pages_sha256','questions_sha256','index_sha256']:
            content.dump(self.manifest,dict(self.artifact,**{key:'changed'}));self.assertIsNone(self.loaded())

    def test_raw_hashes_actual_web_record_and_single_path_are_required(self):
        (self.stage/'output.json').write_text((self.stage/'output.json').read_text()+' ')
        self.assertIsNone(self.loaded());self.save()
        self.save(events=[{'type':'item.completed','item':{'type':'web_search','action':{'type':'search'}}},
            {'type':'item.completed','item':{'type':'agent_message','text':json.dumps(self.draft)}},{'type':'turn.completed'}])
        self.assertIsNone(self.loaded());self.save()
        self.draft['pages'].append(copy.deepcopy(self.draft['pages'][0]));self.save();self.assertIsNone(self.loaded())

    def test_parent_registry_identity_and_duplicate_concept_id_cannot_be_spoofed(self):
        self.pipeline.primary_paper=copy.deepcopy(self.paper)
        self.paper['source_sha256']='b'*64
        self.assertIsNone(self.loaded());self.paper['source_sha256']=self.h
        duplicate=dict(self.entity,markdown_path='concepts/elsewhere.md')
        self.payload['registry']['entities'].append(duplicate)
        self.assertIsNone(self.loaded())

    def test_escape_symlinks_and_forbidden_tools_are_rejected(self):
        content.dump(self.manifest,dict(self.artifact,output_path='../outside.json'));self.assertIsNone(self.loaded())
        self.save();outside=self.root/'outside.json';outside.write_bytes((self.stage/'output.json').read_bytes())
        (self.stage/'output.json').unlink();(self.stage/'output.json').symlink_to(outside);self.assertIsNone(self.loaded())
        (self.stage/'output.json').unlink();self.save(events=[{'type':'item.started','item':{'type':'command_execution'}},
            {'type':'item.completed','item':{'type':'web_search','action':{'type':'open_page'}}},
            {'type':'item.completed','item':{'type':'agent_message','text':json.dumps(self.draft)}},{'type':'turn.completed'}])
        self.assertIsNone(self.loaded())

    def test_see_also_requires_actual_distinct_registered_nonself_links(self):
        original=self.draft['pages'][0]['body']
        failures=['## 参见\n\nKnown 0\nKnown 1\nKnown 2',
                  '## 参见\n\n`[[Known 0]]`\n`[[Known 1]]`\n`[[Known 2]]`',
                  '```\n## 参见\n[[Known 0]]\n[[Known 1]]\n[[Known 2]]\n```',
                  '## 参见\n\n[[Known 0]] [[Known 0]] [[New alias]]',
                  '## 参见\n\n[[Known 0]] [[Known 1]] [[Unknown]]',
                  '## 参见\n\n<code></a>[[Known 0]] [[Known 1]] [[Known 2]]</code>',
                  '```\n## 参见\n```\n\n<h2>参见</h2>\n[[Known 0]] [[Known 1]] [[Known 2]]',
                  '## 参见\n\n[ [[Known 0]] ](https://a.org)\n[ [[Known 1]] ](https://b.org)\n[ [[Known 2]] ](https://c.org)']
        for body in failures:
            self.draft['pages'][0]['body']=body;self.save()
            with self.subTest(body=body):self.assertIsNone(self.loaded())
        self.draft['pages'][0]['body']=original;self.save();self.assertIsNotNone(self.loaded())
        self.draft['pages'][0]['body']='```\n## 参见\n```\n\n'+original
        self.save();self.assertIsNotNone(self.loaded())
        self.draft['pages'][0]['body']='#\tHidden H1\n\n'+original
        self.save();self.assertIsNone(self.loaded())
        self.draft['pages'][0]['body']=original.replace('## 参考文献','- [[New alias]]\n\n## 参考文献')
        self.save();self.assertIsNone(self.loaded())
        for i in range(3,7):
            self.payload['registry']['entities'].append({'id':'Extra'+str(i),'canonical_name':'Known '+str(i),'aliases':[]})
        self.draft['pages'][0]['body']='## 参见\n\n'+'\n'.join('- [[Known '+str(i)+']]' for i in range(7))
        self.save();self.assertIsNone(self.loaded())

    def test_composition_reuses_new_proposal_honestly_and_still_fresh_for_old_page(self):
        fixture=fixtures.PrimaryDraftTests();fixture.setUp();self.addCleanup(fixture.doCleanups)
        fixture.pipeline.job=self.root/'composed-job';fixture.pipeline.job.mkdir()
        fixture.pipeline.runner.root=self.root
        # Primary comes from a genuine pre-existing fixture; isolate that lookup only.
        fixture.payload['candidates']=dict(fixture.payload['candidates'],**{self.entity['markdown_path']:'scaffold'})
        old_path=fixture.concept['markdown_path'];calls=[]
        class Author:
            def __init__(inner,*args,**kwargs):pass
            def stage(inner,name,schema,instruction,payload,web):
                calls.append(set(payload['candidates']))
                return dict(self.draft,pages=[{'path':old_path,'body':'Fresh old application'}])
        with patch('automation.primary_drafts.load_primary',return_value=(fixture.primary,{'paper_path':fixture.paper['markdown_path']})),\
             patch('automation.new_concept_drafts.load_new_concept',side_effect=lambda pipeline,payload,path:(self.draft,{'scope':'new_single_paper_concept_proposal_only'}) if path==self.entity['markdown_path'] else None),\
             patch('automation.primary_drafts.Pipeline',Author):
            result=compose_primary(fixture.pipeline,'write',fixture.payload)
        self.assertEqual(calls,[{old_path}]);self.assertEqual(len(result['pages']),3)
        slot=fixture.pipeline.job/'primary-composition'/self.cid/'depth-writing'
        self.assertTrue((slot/'reused-new-concept.json').exists());self.assertFalse((slot/'worker.log').exists())
        composition=json.loads((fixture.pipeline.job/'depth-writing/composition.json').read_text())
        self.assertEqual(composition['new_concept_proposals'],[{'scope':'new_single_paper_concept_proposal_only'}])


if __name__=='__main__':unittest.main()
