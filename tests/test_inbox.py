# -*- coding: utf-8 -*-
import datetime,json,os,tempfile,time,unittest
from pathlib import Path
from unittest.mock import patch
from automation.inbox import Runner,Lock,Busy,sha,stamp,atomic
from automation import content

class InboxTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.config=json.loads(Path('automation/config.json').read_text());self.config['paced_collections']=[];self.r=Runner(self.root,self.config)
    def pdf(self,name,payload=b'fake PDF for hash tests'):
        p=self.r.inbox/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(payload);os.utime(p,(time.time()-1200,)*2);return p
    def published(self,path):
        digest=sha(path);self.r.data['papers'][digest]=dict(sha256=digest,filename=path.name,files=[path.name],title='Title',status='published',attempts=1,commit_sha='a'*40,page_url=self.config['base_url']+'papers/Ptest.html')
        return digest,self.r.data['papers'][digest]
    def test_existing_redlinks_are_page_scoped_and_ignore_code(self):
        (self.root/'wiki').mkdir()
        entities=[dict(id='P1',canonical_name='First',aliases=[],markdown_path='first.md',html_path='first.html')]
        content.dump(self.root/'wiki/registry.json',{'entities':entities})
        content.write(self.root/'wiki/first.md','[[Missing]] `[[CodeExample]]`')
        self.assertEqual(self.r.existing_redlinks(),{('P1','Missing')})
        # Adding an entity turns the same name into a real link without a whitelist.
        entities.append(dict(id='P2',canonical_name='Missing',aliases=[],markdown_path='second.md',html_path='second.html'))
        content.dump(self.root/'wiki/registry.json',{'entities':entities})
        content.write(self.root/'wiki/second.md','Second')
        self.assertEqual(self.r.existing_redlinks(),set())

    def test_baseline_redlink_cannot_leak_to_new_page(self):
        work=self.root/'candidate';(work/'site').mkdir(parents=True);(work/'qa').mkdir()
        content.dump(work/'qa/structure.json',{k:[] for k in ['errors','orphans','unlinked','repeats','see_also_errors']})
        content.dump(work/'site/link-report.json',{'pages':[{'id':'P1','redlinks':['Missing']}]})
        with patch('automation.inbox.command'),patch.object(self.r,'existing_redlinks',return_value={('P1','Missing')}):
            self.r.check(work)
            content.dump(work/'site/link-report.json',{'pages':[{'id':'P1','redlinks':['Missing']},{'id':'P2','redlinks':['Missing']}]})
            with self.assertRaisesRegex(ValueError,'新的未创建'):self.r.check(work)

    def test_numeric_evidence_accepts_equivalent_not_invented_values(self):
        def check(text,quote):
            e={'page':1,'section':'Results','quote':quote};fact={'text':text,'evidence':[e]}
            data={'metadata':{k:{'value':'','evidence':[]} for k in ['title','title_zh','authors','year','venue','doi','arxiv','code']},
                  'field':'Test','introduced_methods':[],'lead':[fact],'background':[],'method':[fact],
                  'contributions':[fact,fact,fact],'datasets':[],'results':[],'limitations':[],
                  'concepts':[],'cites_existing':[],'review':[],
                  'checklist':[{'item':i,'status':'pass','reason':'index evidence only'} for i in range(1,13)],'publishable':True}
            data['metadata']['title']={'value':'Title','evidence':[dict(e,quote='Title')]}
            content.validate(data,[{'page':1,'text':'Title\n'+quote}])
        for text,quote in [('纳入3项研究','Three studies were included.'),('日期2025年7月29日','July 29, 2025'),('截至2022年5月','May 2022'),('P<.01','P<.01'),('P=0.84','P=.84'),('P=.84','P=0.84'),('21项','twenty-one studies'),
                           ('参数分别为5、2和15、5','Parameters are (5,2) and (15,5).'),
                           ('纳入1000项','Included 1,000 items.'),('纳入1,000项','Included 1000 items.'),
                           ('数值为1,000.5','Value: 1000.5.'),
                           ('第6高频喻体','the sixth most frequent vehicle'),
                           ('第2高值','the second highest value'),('第20低频','the twentieth lowest frequency'),
                           ('第1少见模式','the first least frequent pattern'),('第2高值','the second-highest value')]:
            with self.subTest(text=text):check(text,quote)
        for text,quote in [('2项','Three studies were included.'),('3项','thirty studies'),('5项','This may improve results.'),('1项','one hundred studies'),('20项','twenty-one studies'),
                           ('参数52','Parameters are (5,2).'),('参数155','Parameters are (15,5).'),
                           ('纳入1项','Included 1,000 items.'),('纳入000项','Included 1,000 items.'),
                           ('超过100%','Result: 101.2%.'),('数值为1000','Value: 1,000.5.'),
                           ('第5高频喻体','the sixth most frequent vehicle'),
                           ('2项','one second elapsed'),('6项','one sixth of the participants'),
                           ('第6高频','the twenty sixth most frequent vehicle'),
                           ('第6高频','the one hundred and sixth most frequent vehicle'),
                           ('第2高值','one second highest value'),('第6项','the sixth vehicle')]:
            with self.subTest(text=text):
                with self.assertRaisesRegex(ValueError,'数字未出现'):check(text,quote)

    def test_duplicate_article_title_removed_before_independent_review(self):
        meta={'title':'Original Title','aliases':['中文译名']}
        self.assertEqual(content.remove_duplicate_title(meta,'# 中文译名\n\n导言'),'导言')
        self.assertEqual(content.remove_duplicate_title(meta,'## 背景\n正文'),'## 背景\n正文')
        with self.assertRaisesRegex(ValueError,'不匹配'):content.remove_duplicate_title(meta,'# Other topic\n正文')

    def test_bitmap_ocr_keeps_original_text_and_labels_machine_output(self):
        from automation.ocr import supplement_pdf
        import fitz,base64
        from types import SimpleNamespace
        source=self.root/'figure.pdf'
        with fitz.open() as doc:
            page=doc.new_page()
            page.insert_image(fitz.Rect(20,20,80,80),stream=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII='))
            doc.save(str(source))
        pages=[{'page':1,'text':'PDF body without bitmap labels'}]
        quote={'page':1,'quote':'Articles included N=19','section':'Figure 1'}
        with self.assertRaises(ValueError):content.validate_evidence([quote],pages)
        def machine(args,**kwargs):
            return SimpleNamespace(returncode=0,stdout=json.dumps({args[-1]:[{'text':'Articles included N=19','confidence':0.99}]}))
        with patch('automation.ocr.platform.system',return_value='Darwin'),patch('automation.ocr.shutil.which',return_value='/usr/bin/swift'),patch('automation.ocr.subprocess.run',side_effect=machine):
            result=supplement_pdf(source,pages,self.root)
        self.assertEqual(result[0]['pdf_text'],'PDF body without bitmap labels')
        self.assertIn('Machine OCR',result[0]['text'])
        content.validate_evidence([quote],result)

    def test_original_text_survives_pdf_cleanup_for_later_review(self):
        p=self.pdf('source.pdf');digest=sha(p)
        self.r.archive_source(digest,{'id':'Pnew'},[{'page':1,'text':'Original evidence 42'}],p)
        p.rename(self.r.inbox/'.trash/source.pdf')
        cached=json.loads(content.read(self.root/'extract/sources/Pnew.json'))
        self.assertEqual(cached['sha256'],digest)
        content.validate_evidence([{'page':1,'quote':'Original evidence 42','section':'Results'}],cached['pages'])
        with self.assertRaisesRegex(ValueError,'哈希冲突'):
            self.r.archive_source('different',{'id':'Pnew'},[{'page':1,'text':'Other'}],p)

    def test_hash_duplicates_and_partial_files(self):
        a=self.pdf('a.pdf');b=self.pdf('renamed.pdf');self.pdf('different.pdf',b'different');fresh=self.r.inbox/'fresh.pdf';fresh.write_bytes(b'fresh');self.pdf('~$temp.pdf');self.pdf('incomplete.pdf.part')
        found=self.r.scan();self.assertEqual(len(found),2);self.assertEqual(len(found[sha(a)]),2)
        self.r.data['papers'][sha(a)]['status']='cleaned';self.pdf('third-name.pdf');self.r.scan();self.assertEqual(len(self.r.data['papers']),2);self.assertTrue(self.r.summary['duplicates'])
    def test_failure_isolation_and_retry_ceiling(self):
        bad=self.pdf('broken.pdf');good=self.pdf('other.pdf',b'other');found=self.r.scan();digest=sha(bad)
        with patch.object(self.r,'clean_git',side_effect=ValueError('simulated failure')):
            for _ in range(5):self.r.process(digest,found[digest])
        self.assertEqual(self.r.data['papers'][digest]['attempts'],3);self.assertEqual(self.r.data['papers'][sha(good)]['status'],'pending');self.assertTrue(bad.exists())
    def test_cleanup_requires_every_gate(self):
        p=self.pdf('a.pdf');digest,r=self.published(p)
        with patch.object(self.r,'remote_has',return_value=False),patch.object(self.r,'deployed') as deployment:
            self.r.cleanup(0);deployment.assert_not_called();self.assertTrue(p.exists())
        with patch.object(self.r,'remote_has',return_value=True),patch.object(self.r,'deployed',side_effect=ValueError('deployment failed')):
            self.r.cleanup(0);self.assertTrue(p.exists())
        p.write_bytes(b'replaced under same name');os.utime(p,(time.time()-1200,)*2)
        with patch.object(self.r,'remote_has',return_value=True),patch.object(self.r,'deployed',return_value='ok'):
            self.r.cleanup(0);self.assertTrue(p.exists());self.assertEqual(r['status'],'published')
    def test_trash_retention_and_failed_file_preserved(self):
        p=self.pdf('a.pdf');digest,r=self.published(p);bad=self.pdf('bad.pdf',b'corrupt');self.r.scan();self.r.data['papers'][sha(bad)]['status']='failed'
        with patch.object(self.r,'remote_has',return_value=True),patch.object(self.r,'deployed',return_value='ok'):
            self.r.cleanup(0)
        self.assertFalse(p.exists());self.assertEqual(r['status'],'cleaned');trash=self.r.inbox/r['trash'][0]['path'];self.assertTrue(trash.exists());self.assertTrue(bad.exists())
        self.r.cleanup(0);self.assertTrue(trash.exists())
        r['trash'][0]['trashed_at']=(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(days=15)).isoformat();self.r.cleanup(0);self.assertFalse(trash.exists());self.assertTrue(bad.exists())
    def test_lock_and_stale_recovery(self):
        p=self.r.state/'run.lock'
        with Lock(p,21600):
            with self.assertRaises(Busy):
                with Lock(p,21600):pass
        self.assertFalse(p.exists());p.write_text('{}');os.utime(p,(time.time()-22000,)*2)
        with Lock(p,21600) as lock:self.assertTrue(lock.stale)
    def test_reject_symlinks_and_outside_paths(self):
        outside=self.root/'outside.pdf';outside.write_bytes(b'outside');(self.r.inbox/'linked.pdf').symlink_to(outside)
        self.assertEqual(self.r.scan(),{})
        with self.assertRaises(ValueError):self.r.source('../outside.pdf')
    def test_evidence_must_match_physical_page(self):
        with self.assertRaises(ValueError):content.validate_evidence([{'page':2,'quote':'42','section':'Results'}],[{'text':'42'}])
        content.validate_evidence([{'page':1,'quote':'4 2','section':'Results'}],[{'text':'42'}])
    def test_alignment_alias_requires_explicit_disambiguation(self):
        entities=[dict(id='Calign',canonical_name='模型对齐',aliases=['alignment'])]
        geometry='The alignment of geometric display positions is adjusted.'
        self.assertEqual(content.relink(geometry,entities,'Ptest'),geometry)
        heading='Alignment controls the position of physical objects.'
        self.assertEqual(content.relink(heading,entities,'Ptest'),heading)
        for prefix in ['物理','几何','建筑']:
            sentence='系统让地图中的第二个地标也与'+prefix+'模型对齐。'
            self.assertEqual(content.relink(sentence,entities,'Ptest'),sentence)
        model='语言模型对齐用于训练语言模型。'
        self.assertEqual(content.relink(model,entities,'Ptest'),'语言[[模型对齐|模型对齐]]用于训练语言模型。')
        embodied='物理世界中的语言模型对齐仍是语言模型训练问题。'
        self.assertEqual(content.relink(embodied,entities,'Ptest'),'物理世界中的语言[[模型对齐|模型对齐]]仍是语言模型训练问题。')
        explicit='几何 alignment 与 [[模型对齐|alignment]] 在这里具有不同含义。'
        self.assertEqual(content.relink(explicit,entities,'Ptest'),explicit)
        explicit_local='地标也与物理[[模型对齐|模型对齐]]。'
        self.assertEqual(content.relink(explicit_local,entities,'Ptest'),explicit_local)
        # The alias remains available to registry search and explicit redirects.
        self.assertEqual(entities[0]['aliases'],['alignment'])

    def test_stance_terms_require_explicit_disambiguation(self):
        entities=[dict(id='Cstance',canonical_name='立场',aliases=['stance'])]
        generic='女性主义立场理论强调知识的社会位置；研究者立场需要说明。 A political stance differs from Stance detection.'
        self.assertEqual(content.relink(generic,entities,'Ptest'),generic)
        explicit=generic+' NLP用[[立场|stance]]表示文本对议题的态度。后文的立场与stance不重复链接。'
        self.assertEqual(content.relink(explicit,entities,'Ptest'),explicit)
        self.assertEqual(content.relink('[[立场]]用于NLP任务。'+generic,entities,'Ptest'),
            '[[立场]]用于NLP任务。'+generic)
        self.assertEqual(entities[0]['aliases'],['stance'])

    def test_direct_preference_optimization_does_not_bind_method_family(self):
        entities=[dict(id='Cpref',canonical_name='偏好优化',aliases=['preference optimization'])]
        compounds=[
            '直接偏好优化（DPO）利用较好与较差回答之间的比较。',
            '| 直接偏好优化，DPO | 同提示下的偏好回答对及参考模型 |',
            'Tülu 3公开了监督微调、直接偏好优化和可验证奖励强化学习的配方。',
            '2023年的直接偏好优化（Direct Preference Optimization，DPO）重新参数化目标。',
            '2023年的直接偏好优化研究进一步把奖励重新参数化。',
            'direct preference optimization', 'DIRECT Preference Optimization',
            '即Direct preference optimization', 'direct\tpreference optimization']
        for text in compounds:
            with self.subTest(text=text):self.assertEqual(content.relink(text,entities,'Ptest'),text)
        text='直接偏好优化是具体算法；偏好优化是较宽的方法族。'
        self.assertEqual(content.relink(text,entities,'Ptest'),
            '直接偏好优化是具体算法；[[偏好优化|偏好优化]]是较宽的方法族。')
        self.assertEqual(content.relink('indirect preference optimization',entities,'Ptest'),
            'indirect [[偏好优化|preference optimization]]')
        explicit='直接偏好优化（DPO）的上位方法族是[[偏好优化|preference optimization]]。'
        self.assertEqual(content.relink(explicit,entities,'Ptest'),explicit)

    def test_first_link_only(self):
        entities=[dict(id='C1',canonical_name='测试',aliases=['testing'])]
        text=content.relink('测试 testing 测试\n\n## 参见\n\n- [[测试]]',entities,'P1')
        self.assertEqual(text.split('## 参见')[0].count('[['),1)
    def test_subheading_does_not_consume_first_prose_link(self):
        entities=[dict(id='Ctv',canonical_name='总变差距离',aliases=['total variation distance'])]
        for level in range(1,7):
            heading='#'*level+' 从准确率到总变差距离的条件'
            paragraph='论文进一步将判别结果联系到总变差距离。'
            self.assertEqual(content.relink(heading+'\n\n'+paragraph,entities,'Psurvey'),
                heading+'\n\n论文进一步将判别结果联系到[[总变差距离|总变差距离]]。')
    def test_explicit_heading_link_consumes_first_prose_link(self):
        entities=[dict(id='Ctv',canonical_name='总变差距离',aliases=['total variation distance'])]
        for level in range(1,7):
            for link in ('[[总变差距离]]','[[total variation distance|TV]]'):
                text='#'*level+' 从准确率到'+link+'\n\n总变差距离用于比较分布。'
                self.assertEqual(content.relink(text,entities,'Psurvey'),text)
    def test_heading_protected_literals_do_not_consume_first_prose_link(self):
        entities=[dict(id='Ctv',canonical_name='总变差距离',aliases=[])]
        for literal in ('`[[总变差距离]]`','[说明](https://example.org/[[总变差距离]])','[[未知目标|总变差距离]]'):
            text='### '+literal+'\n\n总变差距离用于比较分布。'
            self.assertEqual(content.relink(text,entities,'Psurvey'),
                '### '+literal+'\n\n[[总变差距离|总变差距离]]用于比较分布。')
    def test_published_explicit_heading_links_do_not_repeat_in_prose(self):
        cases=[
            ('P03','C044','技术框架','### [[技术框架|技术框架]]不是功能清单',
             '论文以技术框架（technological frames）描述人们关于技术及其工作用途的假设、期待和解释。'),
            ('P11','C017','冷启动','### 如何解决[[冷启动|冷启动]]',
             '这是一种冷启动安排，不是论文对300名用户做有效性实验。'),
            ('C019','C024','参与式设计','### [[参与式设计|参与式设计]]中的利益相关者理解',
             '这里，半结构访谈是参与式设计中理解利益相关者的一种技术；参与式设计则是让受设计影响的人参与设计过程的更广泛安排。'),
            ('P305e0b7caac9','C156874a88ab6','机器人形态','### [[机器人形态|机器人形态]]：分开记录四类线索',
             '机器人形态在这里不限于外壳，而包括外观、交流、运动和情境信息四个维度。')]
        for paper_id,target_id,name,heading,paragraph in cases:
            with self.subTest(paper_id=paper_id):
                text=heading+'\n\n'+paragraph
                self.assertEqual(content.relink(text,[dict(id=target_id,canonical_name=name,aliases=[])],paper_id),text)
    def test_pull_conflict_cannot_commit_candidate(self):
        from automation import inbox
        calls=[]
        def fake_git(*args,**kwargs):
            calls.append(args)
            if args[:2]==('rev-parse','HEAD'):return 'baseline'
            if args[:2]==('pull','--rebase'):raise RuntimeError('conflict')
            return ''
        with patch.object(self.r,'clean_git'),patch.object(self.r,'verify_depth'),patch.object(inbox,'git',side_effect=fake_git):
            with self.assertRaises(ValueError):self.r.publish(self.root,{'title':'Paper'},'baseline')
        self.assertFalse(any(c[0]=='commit' for c in calls));self.assertFalse(any(c[0]=='add' for c in calls))
    def test_recover_interrupted_trash_move(self):
        p=self.pdf('a.pdf');digest,r=self.published(p);dest=self.r.inbox/'.trash'/digest/'a.pdf';dest.parent.mkdir(parents=True);p.rename(dest)
        r['trash']=[dict(path=dest.relative_to(self.r.inbox).as_posix(),source='a.pdf',trashed_at=stamp(),purged_at=None)]
        with patch.object(self.r,'remote_has',return_value=True),patch.object(self.r,'deployed',return_value='ok'):self.r.cleanup(0)
        self.assertEqual(r['status'],'cleaned');self.assertTrue(dest.exists())
    def test_failed_file_does_not_stop_next_record(self):
        bad=self.pdf('a.pdf');good=self.pdf('z.pdf',b'valid');seen=[]
        def process(digest,files):
            seen.append(digest)
            if digest==sha(bad):self.r.data['papers'][digest]['status']='failed'
            else:self.r.data['papers'][digest]['status']='published'
        with patch.object(self.r,'process',side_effect=process),patch.object(self.r,'cleanup'):self.r.run()
        self.assertEqual(len(seen),2);self.assertEqual(self.r.data['papers'][sha(good)]['status'],'published')
    def test_remote_tip_and_ancestor_both_required(self):
        from automation import inbox
        def fake_git(*args,**kwargs):
            if args[0]=='ls-remote':return 'a'*40+'\trefs/heads/main'
            if args[0]=='rev-parse':return 'b'*40
            return ''
        with patch.object(inbox,'git',side_effect=fake_git):
            with self.assertRaises(ValueError):self.r.remote_has('c'*40)
    def test_two_paper_stable_concept_promotion(self):
        q={'page':1,'section':'Example','quote':'example'};fact={'text':'示例概念（example）是测试对象。','evidence':[q]};meta={k:{'value':'','evidence':[]} for k in ['title','title_zh','authors','year','venue','doi','arxiv','code']};meta['title']={'value':'New paper','evidence':[q]}
        entities=[dict(id='Pold',type='论文',canonical_name='Old paper',aliases=[],markdown_path='papers/Pold.md',html_path='papers/Pold.html',appears_in_papers=['Pold'],cites_papers=[])]
        for i in range(2):entities.append(dict(id='C'+str(i),type='概念',canonical_name='概念'+str(i),aliases=['term'+str(i)],markdown_path='concepts/C'+str(i)+'.md',html_path='concepts/C'+str(i)+'.html',appears_in_papers=['Pold']))
        wiki=self.root/'wiki';content.dump(wiki/'registry.json',{'entities':entities,'counts':{}});content.dump(wiki/'redirects.json',{})
        for e in entities:content.write(wiki/e['markdown_path'],content.front({'id':e['id'],'title':e['canonical_name']},'定义。\n\n## 在本站论文中的应用\n\n## 参见\n\n## 参考文献'))
        concept=lambda original,name,existing:dict(original_term=original,canonical_name=name,existing_id=existing,aliases=[],stable=True,prerequisite=False,definition=fact,application=fact)
        concepts=[concept('term0','概念0','C0'),concept('term1','概念1','C1'),concept('example','示例概念','')]
        data=dict(metadata=meta,field='测试',lead=[fact],background=[],method=[fact],contributions=[fact]*3,datasets=[],results=[],limitations=[],concepts=concepts,cites_existing=[],introduced_methods=[])
        history=dict(metadata=meta,paper_id='Pold',concepts=[concepts[-1]])
        paper,created,_=content.generate(self.root,data,[{'text':'example'}],'d'*64,[],[history]);self.assertEqual(created,['示例概念'])
        updated=json.loads((wiki/'registry.json').read_text());new=next(e for e in updated['entities'] if e['canonical_name']=='示例概念');self.assertEqual(set(new['appears_in_papers']),{'Pold',paper['id']})
        self.assertIn('[[Old paper]]',(wiki/new['markdown_path']).read_text())

    def test_numeric_substring_is_not_evidence(self):
        q={'page':1,'section':'Example','quote':'42'};fact={'text':'测得 4 个。','evidence':[q]}
        metadata={k:{'value':'','evidence':[]} for k in ['title','title_zh','authors','year','venue','doi','arxiv','code']};metadata['title']={'value':'42','evidence':[q]}
        data=dict(metadata=metadata,field='测试',lead=[fact],background=[],method=[fact],contributions=[fact]*3,datasets=[],results=[],limitations=[],concepts=[],cites_existing=[],introduced_methods=[],review=[],publishable=True,checklist=[dict(item=i,status='pass',reason='synthetic test') for i in range(1,13)])
        with self.assertRaisesRegex(ValueError,'数字未出现'):content.validate(data,[{'text':'42'}])
        fact['text']='测得 42 个。';content.validate(data,[{'text':'42'}])

if __name__=='__main__':unittest.main()
