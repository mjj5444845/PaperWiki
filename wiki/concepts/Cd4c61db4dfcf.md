---
id: Cd4c61db4dfcf
title: 认知信任
aliases:
- cognitive trust
type: 概念
field: 人类与机器人交互
created: '2026-12-05'
updated: '2026-12-05'
---

认知信任（cognitive trust）是对受信者能力和可靠性的信念，体现信任的能力成分。[^auto1] 它关注对方能否提供有用的信息、作出适切判断并可靠地完成任务。在[[人类—机器人交互|人类—机器人交互]]研究中，认知信任是用户对机器人的评价，需要与机器人的实际表现、用户是否采取依赖行动，以及用户对自己评价的确定程度分别测量。[^measures][^delegation]

## 判断依据与形成机制

认知信任属于[[信任|信任]]的一个维度。信任发生在结果仍有不确定性、依赖可能使自己受到损害的情境中；认知信任则强调依赖判断所依据的知识和理由。Ning等采用McAllister的认知—情感框架，把能力与可靠性评价归入认知信任，把相信对方关心自己、能够形成情感亲近的评价归入[[情感信任|情感信任]]。两种评价可以同时存在，划分维度也不意味着它们相互独立。[^auto1][^relations]

这种判断可以理解为从可观察线索到可信程度评价的过程：用户接触有关系统的信息，形成对其表现的预期，再根据实际互动更新预期。Miller等对机器人学习信任的研究区分了互动前的初始学习信任与互动中的动态学习信任；前者利用已有知识和介绍信息，后者随着观察到的系统行为而调整。其理论框架把声誉、目的、过程、表现和外观列为可能使用的信息来源。信息是否改变判断，取决于它相对于原有预期提供了什么新证据。[^miller]

因此，重复接触提供了更新信任的机会，评价也可能保持稳定。卡牌交谈研究中，机器人各轮展示的能力基本一致；作者认为，参与者可能较早形成能力判断，后续缺少足够的新证据便不再明显调整。这是对该实验模式的解释，适用范围限于其任务与测量。[^interpretation]

能力、信任和行动之间仍需保留区别：机器人提供了正确信息，是有关其表现的证据；用户相信它能够分析问题，是认知信任；用户随后把任务交给它，是依赖或委托选择。某项实验若只收集第二类评价，就不能据此确认第一类能力已经得到客观验证，或第三类行为一定会发生。[^measures][^delegation]

## 研究发展与测量方式

认知与情感维度的区分也用于服务关系研究。Johnson与Grayson在2005年研究英国一家金融顾问公司的349名客户，考察专业知识、产品表现、公司声誉、满意度和相似性与两种信任的关系。作者报告，两种维度能够在数据中区分，并且具有共有及各自特有的前因。该证据来自金融服务关系，不能直接代替机器人场景中的测量检验。[^johnson]

机器人研究常通过改编人际信任问卷来测量认知信任。Anzabi与Umemuro的2023年实验把题项中的人物称谓改为NAO，把工作语境改为互动语境，分别计算认知和情感题项的平均分。其认知题项涉及能力疑虑、分析是否充分、行为是否疏忽、专业程度及他人的评价，说明问卷测量的是用户对可靠性的综合判断。[^anzabi]

同一研究把善意和能力组合成四种机器人条件。善意且有能力与善意但缺乏能力的条件之间，认知信任变化没有显著差异；善意但缺乏能力与有能力但缺乏善意的条件之间也没有显著差异。这些结果限制了把能力操纵与认知信任分数作一一对应的解释。[^anzabi]

不同研究的测量内容并不完全相同。Cantucci、Marini与Falcone的2025年预印本在373人的在线视频模拟实验中，以能力、决策能力、任务一致性和遵循指令四项测量认知信任，另询问参与者愿意给机器人多少控制权。路径分析显示，认知信任与委托选择存在显著关系，情感信任的相应关系未显著。其委托指标来自模拟情境中的选择题，仍需与实际长期使用中的依赖行为区分。[^delegation]

## 在本站论文中的应用

### 卡牌解释模块如何提供能力评价的依据

[[“What’s on your mind?”: Understanding the Development of Multidimensional Trust in Social Robots|《“你在想什么？”：理解对社交机器人的多维信任发展》]]把认知信任用于考察用户如何评价机器人Navel的知识分享与逻辑解释能力。任务的第四项设计要求TR4，明确要求通过这两类表现引出认知信任；第三项要求TR3则通过披露个人关切引出情感脆弱性。二者使用户在同一场交谈中，既评价解释是否有用，也评价表达困难后能否得到关怀。[^auto2]

一轮任务首先由Navel问候并引出个人话题，用户回答追问、补充处境后在屏幕上抽卡。接着进行四次讨论循环：机器人观察卡面符号、解释其意义、提出反思问题，用户回答后再获得贴合语境的简短反馈。认知信任具体作用于其中的知识与解释环节：用户能够据此判断机器人是否理解信息、能否把象征内容与自己提出的问题建立适切联系。[^task]

图1的“The Untainted Mirror”卡牌提供了一个实例。卡面将镜子联系到自我反思；§3.1进一步说明，机器人可以把这种解释联系到用户的内在愿望，再邀请用户表达意见或联系自己的处境。其作用链是“卡面符号—象征解释—个人处境的联系—用户反思回答”。在这一任务里，认知信任的对象是Navel提供有用、可信信息及解释的能力；卡牌本身的可信度另行询问。[^cards]

这一流程结合了固定刺激与个性化语言。所有参与者看到的卡牌顺序及相应脚本相同，图3中由[[语言模型|语言模型]]定制的是追问、反思问题和回应反馈。系统通过使用GPT-4的本地中央Web服务器管理流程，网页呈现卡面与按钮，Navel通过语音和表情参与交谈。因而，用户评价的解释能力来自这些组件共同呈现的互动，实验没有分别测量语言模型、脚本或机器人外形对认知信任的独立贡献。[^task][^implementation]

### 社会态度与能力水平的关系

研究保持机器人的能力水平不变，比较两种社会态度。社会条件结合鲜明表情、温暖支持性语言、共同参与的措辞，以及姓名和既往话题记忆；基线条件使用中性表情、客观而疏远的语气，不调用这些记忆。表1中的共同参与代词、认可、主观意见、关系性评论和跨会话记忆，是这项组合操纵的具体话语原则。[^conditions]

该设计考察的是：在提供相近信息的情况下，社会表达是否伴随能力与可靠性评价的改变。它没有设置多个能力水平，也没有逐项移除社会线索。因此，即使出现条件差异，也不能把差异归给单一表情、称呼或记忆功能，更不能据此认定机器人的实际能力提高。[^conditions][^limits]

### 测量结果及其边界

40名参与者均衡分入社会和基线两组，各完成三轮主任务，每轮交谈4—5分钟。认知信任在每轮结束后用改编问卷测量，题项中的“this person”改为“Navel”、“work”改为“interact”，该维度单独计算平均分。每次完成认知问卷后，参与者再以0—100%报告对评分的确定程度。t₁是首次主交谈结束后的测量，已经包含一次互动经验。[^design][^measures]

| 比较对象 | 原论文报告 | 可支持的判断 |
|---|---|---|
| 认知信任随轮次变化 | F=2.447，p=.093，ges=.014 | 未达到p<.05；作者认为时间效应的实际意义有限 |
| 社会与基线条件的认知信任 | F=3.089，p=.087，ges=.059；社会组M=4.63、SD=.710，基线组M=4.30、SD=.652 | 社会组较高属于作者所称的边缘趋势 |
| 认知信任判断确定度随轮次变化 | F=11.967，p=.001，ges=.090；t₁至t₂、t₁至t₃的校正比较显著 | 参与者在后续轮次更有把握作出评价 |

表中M、SD分别表示均值与标准差，条件均值为跨轮次汇总，ges为原文报告的效应量。认知信任与认知判断确定度的社会态度×轮次交互均未显著；确定度的社会态度主效应p=.100，也未达到p<.05。确定度提高表示参与者更确信自己的评分，研究没有将其与客观正确标准比较。[^results]

开放回答使能力评价的内容更具体：正面评价涉及知识、适应性和建议质量，负面评价涉及建议无用或过于含混。13名参与者报告认知信任相对稳定，另有7人描述随熟悉互动而增加；这些人数没有被报告为覆盖全部参与者的互斥分类。[^qualitative]

认知与情感信任在社会组、基线组中的相关系数分别为.60和.54。作者据此强调两种维度有区别但相互关联，并把认知信任较稳定、情感信任首尾轮增加的模式解释为不同的发展过程。论文没有报告“信任维度×轮次”的直接联合检验，也没有主交谈前的认知信任基线，因此无法直接观察其首次形成过程，或仅凭两项分别检验的显著性差异确认发展速度不同。[^relations][^interpretation]

## 适用条件与局限

解释认知信任结果，需要明确被评价的任务及证据来源。卡牌实验中，卡牌内容与轮次绑定，卡牌信任又与机器人信任相关；即使卡牌信任和轮次没有显著相关，也无法充分排除内容对能力评价的影响。该研究依赖自报，三轮连续互动发生在不到一小时内，结论也受到年轻学生或毕业者为主的样本、半固定脚本及能力水平固定的限制。作者建议增加顺序平衡、行为指标、纵向观察和多个能力水平的比较。[^limits]

认知信任的设计目标是使用户的依赖判断与系统能力相称。Ning等指出，卡牌任务的风险包括用户高估Navel的能力，并采纳系统无法负责任生成的建议。研究采取知情同意、转录化名和事后说明刺激大多预定且无超自然力量等措施，但没有另设实验检验这些措施的效果。[^ethics]

## 参见

- [[信任|信任]]
- [[情感信任|情感信任]]
- [[自我披露|自我披露]]
- [[社会线索|社会线索]]
- [[“What’s on your mind?”: Understanding the Development of Multidimensional Trust in Social Robots|“What’s on your mind?”: Understanding the Development of Multidimensional Trust in Social Robots]]

## 参考文献

[^auto1]: Chih-Wei (Charlotte) Ning、Carolina Centeio Jorge、Myrthe L. Tielman、Mark A. Neerincx（2026）。[“What’s on your mind?”: Understanding the Development of Multidimensional Trust in Social Robots](https://doi.org/10.1145/3757279.3785556)。PDF物理第2页，§1 Introduction。

[^auto2]: Chih-Wei (Charlotte) Ning、Carolina Centeio Jorge、Myrthe L. Tielman、Mark A. Neerincx（2026）。[“What’s on your mind?”: Understanding the Development of Multidimensional Trust in Social Robots](https://doi.org/10.1145/3757279.3785556)。PDF物理第3页，§3 Task。

[^miller]: Linda Miller、Johannes Kraus、Franziska Babel、Martin Baumann（2021）。[More Than a Feeling—Interrelation of Trust Layers in Human-Robot Interaction and the Role of User Dispositions and State Anxiety](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2021.592711/full)。Frontiers in Psychology，12：592711。Theoretical Background中的Trust in Automation and Robots。

[^johnson]: Devon Johnson、Kent Grayson（2005）。[Cognitive and affective trust in service relationships](https://researchwith.montclair.edu/en/publications/cognitive-and-affective-trust-in-service-relationships/)。Journal of Business Research，58(4)：500—507，DOI：10.1016/S0148-2963(03)00140-1。此处依据蒙特克莱尔州立大学机构记录中的作者摘要和书目信息。

[^anzabi]: Naeimeh Anzabi、Hiroyuki Umemuro（2023）。[Influence of Social Robots’ Benevolence and Competence on Perceived Trust in Human-Robot Interactions](https://www.jstage.jst.go.jp/article/jje/59/6/59_258/_pdf/-char/en)。The Japanese Journal of Ergonomics，59(6)：258—273，DOI：10.5100/jje.59.258。§§2-2、3-5、4-2及附录；PDF物理第3—4、6、10—12、15—16页。

[^delegation]: Filippo Cantucci、Marco Marini、Rino Falcone（2025）。[The Role of Robot Competence, Autonomy, and Personality on Trust Formation in Human-Robot Interaction](https://arxiv.org/html/2503.04296v1)。arXiv:2503.04296v1，2025年3月6日预印本，§§V-A—V-C、VI-D。

[^task]: Ning等（2026），[原论文](https://doi.org/10.1145/3757279.3785556)，PDF物理第3页，§3.1及图3。

[^cards]: Ning等（2026），[原论文](https://doi.org/10.1145/3757279.3785556)，PDF物理第1页图1、物理第3—4页§3.1。

[^implementation]: Ning等（2026），[原论文](https://doi.org/10.1145/3757279.3785556)，PDF物理第4页，§§3.1、3.3及脚注1—3。

[^conditions]: Ning等（2026），[原论文](https://doi.org/10.1145/3757279.3785556)，PDF物理第4页，表1与§3.2。

[^design]: Ning等（2026），[原论文](https://doi.org/10.1145/3757279.3785556)，PDF物理第4—5页，§§4、4.2、4.4。

[^measures]: Ning等（2026），[原论文](https://doi.org/10.1145/3757279.3785556)，PDF物理第5页，§4.3.2。

[^results]: Ning等（2026），[原论文](https://doi.org/10.1145/3757279.3785556)，PDF物理第6页，§§5.3、5.5及图4(a)、(c)。数值按原文报告。

[^qualitative]: Ning等（2026），[原论文](https://doi.org/10.1145/3757279.3785556)，PDF物理第7页，§5.7.1。

[^relations]: Ning等（2026），[原论文](https://doi.org/10.1145/3757279.3785556)，PDF物理第6页图5、物理第7—8页§6.1.5。

[^interpretation]: Ning等（2026），[原论文](https://doi.org/10.1145/3757279.3785556)，PDF物理第7页，§§6.1.1、6.1.3—6.1.5；测量时点见物理第4页§4。

[^limits]: Ning等（2026），[原论文](https://doi.org/10.1145/3757279.3785556)，PDF物理第8页，§6.3；样本见物理第4页§4.2。

[^ethics]: Ning等（2026），[原论文](https://doi.org/10.1145/3757279.3785556)，PDF物理第8页，§6.2。
