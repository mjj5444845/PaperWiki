import importlib.util,json,os,pathlib,tempfile,unittest
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('builder',ROOT/'build.py');builder=importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)
class BuildTests(unittest.TestCase):
    def collection_fixture(self, root, marked=True, with_definition=True):
        (root/'wiki').mkdir()
        (root/'templates').symlink_to(ROOT/'templates',target_is_directory=True)
        (root/'assets').symlink_to(ROOT/'assets',target_is_directory=True)
        (root/'wiki/index.md').write_text('论文阅读库。',encoding='utf-8')
        if with_definition:
            (root/'wiki/collections.json').write_text((ROOT/'wiki/collections.json').read_text(),encoding='utf-8')
        entities=[]
        for pid,kind,member in [('P1','论文',marked),('P2','论文',False),('C1','概念',True)]:
            folder='papers' if kind=='论文' else 'concepts'
            path=root/'wiki'/folder/(pid+'.md')
            path.parent.mkdir(exist_ok=True)
            # Frontmatter is deliberately unmarked: registry membership is authoritative.
            path.write_text('---\ntitle: '+pid+'\n---\n'+pid+'简介。',encoding='utf-8')
            entities.append(dict(id=pid,type=kind,canonical_name=pid,aliases=[],field='原有领域',
                markdown_path=folder+'/'+pid+'.md',html_path=folder+'/'+pid+'.html',
                collections=['comprehensive-exam'] if member else []))
        (root/'wiki/registry.json').write_text(json.dumps({'entities':entities}),encoding='utf-8')

    def test_collection_membership_preserves_regular_lists_and_paths(self):
        for base in ['/','/PaperWiki/','/renamed-repo/']:
            with self.subTest(base=base),tempfile.TemporaryDirectory() as tmp:
                root=pathlib.Path(tmp)
                self.collection_fixture(root)
                with patch.dict(os.environ,{'BASE_URL':base}),patch.object(builder,'R',root),patch.object(builder,'OUT',root/'site'):
                    pages=builder.build()
                site=root/'site'
                collection=(site/'comprehensive-exam.html').read_text()
                article=collection.split('<article class="prose">',1)[1].split('</article>',1)[0]
                self.assertIn('共 1 篇论文',article)
                self.assertIn('href="'+base+'papers/P1.html"',article)
                self.assertNotIn('P2',article)
                self.assertNotIn('C1',article)
                self.assertIn('href="'+base+'comprehensive-exam.html"',(site/'index.html').read_text().split('<article class="prose">',1)[1])
                for pid in ['P1','P2','C1']:
                    page=(site/pages[pid]['path']).read_text()
                    self.assertIn('href="'+base+'comprehensive-exam.html"',page.split('</nav>',1)[0])
                    categories=page.split('<div class="categories">',1)[1].split('</div>',1)[0]
                    self.assertEqual('Comprehensive Exam' in categories,pid=='P1')
                    self.assertEqual(pages[pid]['field'],'原有领域')
                for filename in ['all.html','papers.html']:
                    regular=(site/filename).read_text().split('<article class="prose">',1)[1]
                    self.assertIn('data-page="P1"',regular)
                    self.assertIn('data-page="P2"',regular)
                self.assertEqual(json.loads((site/'link-report.json').read_text())['errors'],[])

    def test_stance_generic_terms_do_not_require_automatic_links(self):
        spec=importlib.util.spec_from_file_location('stance_checker',ROOT/'check.py')
        checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
        generic='女性主义立场理论与研究者立场有各自语境。 The author explains a political stance.'
        for prose in [generic,generic+' NLP使用[[立场|stance]]表示文本对议题的态度。']:
            with self.subTest(prose=prose),tempfile.TemporaryDirectory() as tmp:
                root=pathlib.Path(tmp);(root/'wiki').mkdir()
                for name in ['templates','assets']:(root/name).symlink_to(ROOT/name,target_is_directory=True)
                (root/'wiki/index.md').write_text('测试页面。',encoding='utf-8')
                entities=[]
                for eid,name,kind,aliases in [('Ptest','测试论文','论文',[]),('Cstance','立场','概念',['stance']),
                                               ('Caux1','概念甲','概念',[]),('Caux2','概念乙','概念',[])]:
                    folder='papers' if kind=='论文' else 'concepts'
                    entities.append(dict(id=eid,canonical_name=name,type=kind,aliases=aliases,field='测试',
                        markdown_path=folder+'/'+eid+'.md',html_path=folder+'/'+eid+'.html'))
                for e in entities:
                    p=root/'wiki'/e['markdown_path'];p.parent.mkdir(exist_ok=True)
                    see='\n'.join('- [['+other['canonical_name']+']]' for other in entities if other['id']!=e['id'])
                    body=prose if e['id']=='Ptest' else '概念说明。'
                    p.write_text('---\ntitle: '+e['canonical_name']+'\n---\n'+body+'\n\n## 参见\n\n'+see+'\n',encoding='utf-8')
                (root/'wiki/registry.json').write_text(json.dumps({'entities':entities},ensure_ascii=False),encoding='utf-8')
                with patch.dict(os.environ,{'BASE_URL':'/'}),patch.object(builder,'R',root),patch.object(builder,'OUT',root/'site'),patch.object(checker,'ROOT',root):
                    builder.build();self.assertFalse(checker.run())
                report=json.loads((root/'qa/structure.json').read_text())
                self.assertEqual(report['unlinked'],[])
                self.assertEqual(report['repeats'],[])
                if '[[' in prose:self.assertIn('data-page="Cstance"',(root/'site/papers/Ptest.html').read_text())

    def test_checker_distinguishes_dpo_compound_from_preference_family(self):
        spec=importlib.util.spec_from_file_location('dpo_checker',ROOT/'check.py')
        checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
        compounds='直接偏好优化（DPO）是具体算法；Direct Preference Optimization也指该算法。'
        for prose,missing in [(compounds,False),('偏好优化包括多种方法。',True),
                              (compounds+' 方法族见[[偏好优化]]。',False)]:
            with self.subTest(prose=prose),tempfile.TemporaryDirectory() as tmp:
                root=pathlib.Path(tmp);(root/'wiki').mkdir()
                for name in ['templates','assets']:(root/name).symlink_to(ROOT/name,target_is_directory=True)
                (root/'wiki/index.md').write_text('测试页面。',encoding='utf-8')
                entities=[]
                for eid,name,kind,aliases in [('Ptest','测试论文','论文',[]),('Cpref','偏好优化','概念',['preference optimization']),
                                               ('Caux1','概念甲','概念',[]),('Caux2','概念乙','概念',[])]:
                    folder='papers' if kind=='论文' else 'concepts'
                    entities.append(dict(id=eid,canonical_name=name,type=kind,aliases=aliases,field='测试',
                        markdown_path=folder+'/'+eid+'.md',html_path=folder+'/'+eid+'.html'))
                for e in entities:
                    p=root/'wiki'/e['markdown_path'];p.parent.mkdir(exist_ok=True)
                    see='\n'.join('- [['+other['canonical_name']+']]' for other in entities if other['id']!=e['id'])
                    body=prose if e['id']=='Ptest' else '概念说明。'
                    p.write_text('---\ntitle: '+e['canonical_name']+'\n---\n'+body+'\n\n## 参见\n\n'+see+'\n',encoding='utf-8')
                (root/'wiki/registry.json').write_text(json.dumps({'entities':entities},ensure_ascii=False),encoding='utf-8')
                with patch.dict(os.environ,{'BASE_URL':'/'}),patch.object(builder,'R',root),patch.object(builder,'OUT',root/'site'),patch.object(checker,'ROOT',root):
                    builder.build();self.assertFalse(checker.run())
                report=json.loads((root/'qa/structure.json').read_text())
                self.assertEqual(report['unlinked'],[{'page':'Ptest','entity':'Cpref','matches':['偏好优化']}] if missing else [])
                self.assertEqual(report['repeats'],[])
                if '[[' in prose:self.assertIn('data-page="Cpref"',(root/'site/papers/Ptest.html').read_text())

    def test_collection_empty_state_and_legacy_fixtures(self):
        for with_definition in [True,False]:
            with self.subTest(with_definition=with_definition),tempfile.TemporaryDirectory() as tmp:
                root=pathlib.Path(tmp)
                self.collection_fixture(root,marked=False,with_definition=with_definition)
                with patch.dict(os.environ,{'BASE_URL':'/'}),patch.object(builder,'R',root),patch.object(builder,'OUT',root/'site'):
                    builder.build()
                collection=root/'site/comprehensive-exam.html'
                self.assertEqual(collection.exists(),with_definition)
                if with_definition:
                    text=collection.read_text()
                    self.assertIn('共 0 篇论文',text)
                    self.assertIn('尚未收录标记为此专题的论文',text)

    def test_footnote_reuse_is_valid_but_conflicting_definitions_fail(self):
        builder.validate_footnotes('A[^source] B[^source]\n\n[^source]: A source')
        with self.assertRaisesRegex(ValueError, 'Duplicate footnote'):
            builder.validate_footnotes('A[^source]\n\n[^source]: First\n[^source]: Other')

    def test_inline_math_preserves_prices_and_code(self):
        import build
        self.assertEqual(build.inline_math('$R^2$ and $p<0.01$'),r'\(R^2\) and \(p<0.01\)')
        self.assertEqual(build.inline_math('$N(i)$ $0.01$ $κ$'),r'\(N(i)\) \(0.01\) \(κ\)')
        self.assertEqual(build.inline_math('费用$15 and $30，代码`$x$`'),'费用$15 and $30，代码`$x$`')
    def test_project_and_local_paths(self):
        for base in ['/','/PaperWiki/','/renamed-repo/']:
            with self.subTest(base=base),tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'BASE_URL':base}),patch.object(builder,'OUT',pathlib.Path(tmp)/'site'):
                pages=builder.build();report=json.loads((builder.OUT/'link-report.json').read_text())
                self.assertEqual(report['errors'],[])
                p16=(builder.OUT/'papers/P16.html').read_text()
                self.assertIn('id="fnref:',p16)
                self.assertIn('class="footnote-backref"',p16)
                self.assertIn('data-page="C080"',p16)
                cf=(builder.OUT/'concepts/C021.html').read_text()
                self.assertIn('katex',cf)
                registry={e['id']:e for e in json.loads((ROOT/'wiki/registry.json').read_text())['entities']}
                self.assertEqual(len(pages),len(registry))
                self.assertTrue(all(p['backlinks'] for p in pages.values()))
                self.assertIn(base+'assets/style.css',(builder.OUT/'index.html').read_text())
                home=(builder.OUT/'index.html').read_text()
                self.assertNotIn('最近新增',home)
                self.assertNotIn('[[',home)
                self.assertIn('论文百科是一个收录人机交互及相关领域论文介绍的个人阅读库',home)
                featured=home.split('<h2>本批新增论文</h2>',1)[1].split('</ul>',1)[0]
                latest=builder.read_page(ROOT/'wiki/index.md')[0]['latest_papers']
                self.assertIn('class="page-list"',featured)
                for pid in latest:
                    self.assertIn('href="'+base+pages[pid]['path']+'"',featured)
                    self.assertIn('<p>',featured)
                    self.assertEqual(pages[pid]['field'],registry[pid]['field'])
                # These established classifications are independent of the rotating featured batch.
                for pid in ['Pab8f6542f0a6','P617c2275d969','P91ccf274c9d8','P99c2ec9e9c0e','P305e0b7caac9']:
                    self.assertEqual(pages[pid]['field'],'人类与机器人交互')
                self.assertEqual(pages['Pab7b29056453']['field'],'设计研究与方法')
                redirects=json.loads((builder.OUT/'redirects.json').read_text());self.assertEqual(redirects['MTurk']['target'],'C001')
    def test_home_batch_rotates_only_on_new_publication(self):
        from automation.content import update_home_batch, split
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp)
            (root/'wiki').mkdir()
            path=root/'wiki/index.md'
            path.write_text("---\nlatest_batch: old\nlatest_papers: [P01]\n---\n首页介绍\n")
            update_home_batch(root,'P02','run-a')
            update_home_batch(root,'P03','run-a')
            update_home_batch(root,'P02','run-a')
            self.assertEqual(split(path.read_text())[0]['latest_papers'],['P02','P03'])
            update_home_batch(root,'P04','run-b')
            meta,body=split(path.read_text())
            self.assertEqual(meta['latest_papers'],['P04'])
            self.assertEqual(body.strip(),'首页介绍')

    def test_repo_inference(self):
        with patch.dict(os.environ,{'GITHUB_REPOSITORY':'someone/AnotherWiki'},clear=True):self.assertEqual(builder.base_url(),'/AnotherWiki/')
    def test_linker_does_not_corrupt_code_or_anchors(self):
        p={'id':'A','title':'Alpha','path':'papers/A.html','outlinks':set(),'redlinks':set()};q={'id':'B','title':'测试','path':'concepts/B.html'}
        linker=builder.Linker({'A':p,'B':q},{'测试':'B','alpha':'A'},'/Repo/')
        result=linker.render('<code>[[测试]]</code><a href="x">[[测试]]</a> [[测试|显示]] [[未建页]] [[Alpha]]',p)
        self.assertIn('<code>[[测试]]</code>',result);self.assertIn('<a href="x">[[测试]]</a>',result)
        self.assertIn('/Repo/concepts/B.html',result);self.assertIn('页面尚未创建',result);self.assertEqual(p['outlinks'],{'B'})
    def test_base_path_rejects_protocol_relative(self):
        with patch.dict(os.environ,{'BASE_URL':'//other.example/'}):
            with self.assertRaises(ValueError):builder.base_url()
if __name__=='__main__':unittest.main()
