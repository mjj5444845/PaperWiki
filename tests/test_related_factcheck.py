import base64
import hashlib
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from automation import content
from automation.depth import Pipeline, NeedsReview


class RelatedFactcheckTests(unittest.TestCase):
    def test_related_images_are_labelled_and_scoped_only_to_factcheck(self):
        for fail,own_page in ((False,False),(True,False),(False,True),(True,True)):
            with self.subTest(fail=fail,own_page=own_page),tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp).resolve();job=root/'audit';job.mkdir()
                h='a'*64;pages=[{'page':1,'text':'Original figure values'}]
                cache=root/'state/logs/original'/h
                image=cache/'page-images/page-001.png';image.parent.mkdir(parents=True)
                image.write_bytes(base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII='))
                content.dump(cache/'source.json',pages)
                content.dump(root/'extract/sources/Pold.json',{'sha256':h,'pages':[dict(p,pdf_page=p['page']) for p in pages]})
                content.dump(root/'extract/sources/Pnew.json',{'sha256':'b'*64,'pages':[{'page':1,'text':'Current source must not be duplicated'}]})
                content.dump(root/'wiki/registry.json',{'entities':[
                    {'id':'Pnew','type':'论文','canonical_name':'New','aliases':[]},
                    {'id':'Pold','type':'论文','canonical_name':'Old','aliases':[], 'markdown_path':'papers/Pold.md'}]})
                pipeline=object.__new__(Pipeline);pipeline.runner=SimpleNamespace(root=root)
                pipeline.job=job;pipeline.rules='rules';pipeline.images=['primary-page.png']
                def stage(name,schema,instruction,payload,web=False):
                    self.assertEqual(name,'independent-factcheck');self.assertTrue(web)
                    self.assertNotIn('Pnew',payload['related_original_papers'])
                    self.assertEqual(pipeline.images,['primary-page.png',str(image)])
                    manifest=payload['related_image_manifest']
                    self.assertEqual(len(manifest),1)
                    self.assertEqual((manifest[0]['paper_id'],manifest[0]['physical_page'],manifest[0]['attachment_index']),('Pold',1,2))
                    self.assertEqual(manifest[0]['image_sha256'],hashlib.sha256(image.read_bytes()).hexdigest())
                    if fail:raise NeedsReview('auditor could not finish')
                    return {'audited':True}
                pipeline.stage=stage
                final={'papers/Pold.md':'Old paper with no self-link'} if own_page else {'papers/Pnew.md':'[[Old]]'}
                args=(root,{'id':'Pnew'},[{'page':1,'text':'new'}],final,[])
                if fail:
                    with self.assertRaises(NeedsReview):pipeline.factcheck(*args)
                else:self.assertEqual(pipeline.factcheck(*args),{'audited':True})
                self.assertEqual(pipeline.images,['primary-page.png'])
                self.assertTrue((job/'related-image-manifest.json').exists())


if __name__=='__main__':unittest.main()
