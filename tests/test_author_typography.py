import unittest
from automation import content


class AuthorTypographyTests(unittest.TestCase):
    def data(self, name, source_name):
        fact={'text':'使用2项。','evidence':[{'page':1,'section':'Method','quote':'We use 2 items.'}]}
        data={'metadata':{k:{'value':'','evidence':[]} for k in ['title','title_zh','authors','year','venue','doi','arxiv','code']},
              'field':'Test','introduced_methods':[],'lead':[fact],'background':[],'method':[fact],
              'contributions':[fact,fact,fact],'datasets':[],'results':[],'limitations':[],
              'concepts':[],'cites_existing':[],'review':[],
              'checklist':[{'item':i,'status':'pass','reason':'Index only'} for i in range(1,13)],'publishable':True}
        data['metadata']['title']={'value':'Title','evidence':[{'page':1,'section':'Title','quote':'Title'}]}
        data['metadata']['authors']={'value':name,'evidence':[{'page':1,'section':'Authors','quote':source_name}]}
        pages=[{'page':1,'text':'Title\n'+source_name+'\nWe use 2 items.'}]
        return data,pages

    def test_spacing_accents_match_correct_author_spelling(self):
        for name,source in [('Tanja Käser','Tanja K¨aser'),('Karolina Stańczak','Karolina Sta ´nczak'),
                            ('Tanja Käser','Tanja Käser'),('Tanja Käser','Tanja Ka\u0308ser')]:
            with self.subTest(name=name,source=source):
                data,pages=self.data(name,source)
                content.validate(data,pages)
                self.assertEqual(data['metadata']['authors']['value'],name)
                self.assertEqual(data['metadata']['authors']['evidence'][0]['quote'],source)

    def test_different_letters_or_accents_are_not_equivalent(self):
        for name,source in [('Tanja Käsor','Tanja K¨aser'),('Tanja Káser','Tanja K¨aser'),
                            ('Tanja Kaser','Tanja K¨aser'),('Karolina Stańczek','Karolina Sta ´nczak'),
                            ('Karolina Staňczak','Karolina Sta ´nczak'),
                            ('Karolina Stan\u0308czak','Karolina Sta ´nczak'),
                            ('Karolina Stanczak','Karolina Sta ´nczak')]:
            with self.subTest(name=name):
                data,pages=self.data(name,source)
                with self.assertRaisesRegex(ValueError,'作者姓名不在所引证据中'):
                    content.validate(data,pages)

    def test_other_metadata_does_not_gain_typography_equivalence(self):
        data,pages=self.data('Tanja Käser','Tanja K¨aser')
        data['metadata']['title']={'value':'Käser','evidence':[{'page':1,'section':'Title','quote':'K¨aser'}]}
        with self.assertRaisesRegex(ValueError,'元数据值不在所引证据中：title'):
            content.validate(data,pages)

    def test_evidence_still_requires_verbatim_pdf_quote(self):
        data,pages=self.data('Tanja Käser','Tanja K¨aser')
        data['metadata']['authors']['evidence'][0]['quote']='Tanja Käser'
        with self.assertRaisesRegex(ValueError,'引文不能在指定 PDF 页定位'):
            content.validate(data,pages)


if __name__=='__main__':
    unittest.main()
