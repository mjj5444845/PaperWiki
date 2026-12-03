import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from automation import content
from automation.role_inputs import compact_source_payload


class InputStabilityTests(unittest.TestCase):
    def test_visual_language_compound_is_not_linked_to_general_language_model(self):
        entity={'id':'Clm','canonical_name':'语言模型','aliases':[]}
        body=content.relink('视觉语言模型使用图像；语言模型预测文本。',[entity],'Pnew')
        self.assertTrue(body.startswith('视觉语言模型使用图像；'))
        self.assertIn('[[语言模型|语言模型]]预测文本',body)

    def test_projection_removes_only_exact_duplicate_fields_without_mutation(self):
        pages=[{'page':1,'text':'PDF text\n[Machine OCR; verify against image]\nOCR text',
                'pdf_text':'PDF text','ocr_text':'OCR text','raw_unknown':'\\ud835'},
               {'page':2,'text':'body','pdf_text':'different raw text','ocr_text':'unique OCR'},
               {'page':3,'text':'whole unmodified page'}]
        payload={'pages':pages,'source_pages':copy.deepcopy(pages),
                 'related_original_papers':{'Pold':copy.deepcopy(pages)},'notes':{'text':'private source-derived notes'}}
        before=copy.deepcopy(payload)
        view,proof=compact_source_payload(payload)
        self.assertEqual(payload,before)
        for field in ('pages','source_pages'):
            self.assertEqual([p['text'] for p in view[field]],[p['text'] for p in pages])
            self.assertEqual([p['page'] for p in view[field]],[1,2,3])
            self.assertNotIn('pdf_text',view[field][0]);self.assertNotIn('ocr_text',view[field][0])
            self.assertEqual(view[field][1],pages[1]);self.assertEqual(view[field][0]['raw_unknown'],pages[0]['raw_unknown'])
        self.assertEqual(len(proof['removed_duplicate_fields']),6)
        for row in proof['removed_duplicate_fields']:
            value=pages[row['index']][row['field']];start,end=row['duplicate_of_text_range']
            self.assertEqual(pages[row['index']]['text'][start:end],value)
            self.assertEqual(row['sha256'],hashlib.sha256(value.encode()).hexdigest())

    def test_generation_preserves_audited_ligature_index_and_adds_missing_application_slot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);entities=[]
            for i,name in enumerate(('模型可解释性','试验概念乙','试验概念丙')):
                eid='C'+str(i);path='concepts/'+eid+'.md'
                entities.append({'id':eid,'canonical_name':name,'aliases':[], 'type':'概念',
                    'appears_in_papers':[],'markdown_path':path,'html_path':path.replace('.md','.html')})
                body='原有机制与来源保留。\n\n'
                if i:body+='## 在本站论文中的应用\n\n旧应用保留。\n\n'
                body+='## 参见\n\n- [[试验概念乙]]\n\n## 参考文献\n\n旧参考文献保留。'
                content.write(root/'wiki'/path,content.front({'id':eid,'title':name},body))
            content.dump(root/'wiki/registry.json',{'entities':entities,'counts':{}})
            content.dump(root/'wiki/redirects.json',{})
            evidence=[{'page':1,'section':'Method','quote':'literal'}]
            fact={'text':'有证据的新应用机制。','evidence':evidence}
            data={'metadata':{key:{'value':'','evidence':[]} for key in
                ('title','title_zh','authors','year','venue','doi','arxiv','code')},
                'field':'Test','introduced_methods':[],'lead':[fact],'cites_existing':[],
                'concepts':[{'original_term':e['canonical_name'],'canonical_name':e['canonical_name'],
                    'aliases':[],'existing_id':e['id'],'stable':True,'prerequisite':True,
                    'definition':fact,'application':fact} for e in entities]}
            for key in ('background','method','contributions','datasets','results','limitations'):data[key]=[]
            data['metadata']['title']={'value':'Models Reﬂect','evidence':evidence}
            original=copy.deepcopy(data);review=[]
            paper,_,changed=content.generate(root,data,[{'page':1,'text':'literal'}],'a'*64,review)
            self.assertEqual(data,original)
            self.assertEqual(paper['canonical_name'],'Models Reflect')
            body=content.read(root/'wiki/concepts/C0.md')
            self.assertIn('原有机制与来源保留。',body);self.assertIn('旧参考文献保留。',body)
            self.assertEqual(body.count('## 在本站论文中的应用'),1)
            self.assertIn('有证据的新应用机制。',body)
            self.assertIn('concepts/C0.md',changed)
            self.assertTrue(any('仍需独立审校' in item for item in review))

if __name__=='__main__':unittest.main()
