import unittest
import test_author_typography as author_tests
from automation import content


class AuthorCedillaTests(unittest.TestCase):
    data = author_tests.AuthorTypographyTests.data

    def test_spacing_cedilla_preserves_correct_name_and_dotless_i(self):
        for source in ['Barı¸ s Alparslan','Barı¸s Alparslan','Barı¸\u00a0s Alparslan']:
            with self.subTest(source=source):
                data,pages=self.data('Barış Alparslan',source)
                content.validate(data,pages)
                self.assertEqual(data['metadata']['authors']['value'],'Barış Alparslan')
                self.assertEqual(data['metadata']['authors']['evidence'][0]['quote'],source)

    def test_different_i_accent_or_letters_remain_different(self):
        for name in ['Bariş Alparslan','Baris Alparslan','Barıs Alparslan','Barıš Alparslan','Barış Alperslan']:
            with self.subTest(name=name):
                data,pages=self.data(name,'Barı¸ s Alparslan')
                with self.assertRaisesRegex(ValueError,'作者姓名不在所引证据中'):
                    content.validate(data,pages)

    def test_cedilla_does_not_relax_other_metadata(self):
        data,pages=self.data('Barış Alparslan','Barı¸ s Alparslan')
        data['metadata']['title']={'value':'Barış','evidence':[{'page':1,'section':'Title','quote':'Barı¸ s'}]}
        with self.assertRaisesRegex(ValueError,'元数据值不在所引证据中：title'):
            content.validate(data,pages)

    def test_cedilla_does_not_rewrite_evidence(self):
        data,pages=self.data('Barış Alparslan','Barı¸ s Alparslan')
        data['metadata']['authors']['evidence'][0]['quote']='Barış Alparslan'
        with self.assertRaisesRegex(ValueError,'引文不能在指定 PDF 页定位'):
            content.validate(data,pages)


if __name__=='__main__':
    unittest.main()
