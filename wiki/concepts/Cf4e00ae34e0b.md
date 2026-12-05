---
id: Cf4e00ae34e0b
title: 新奇效应
aliases:
- novelty effect
type: 概念
field: 人类与机器人交互
created: '2026-12-05'
updated: '2026-12-05'
---

新奇效应（novelty effect）是在接触陌生对象或互动方式时，由新鲜感引起的注意、兴趣和评价反应，以及这些反应随接触经验增加而发生的变化。在[[人类—机器人交互]]研究中，这一概念常用于解释初次接触机器人时的热情为何未必代表长期反应，但相关研究对新奇的定义、表现和消退时间并不完全一致。[^leite][^smedegaard]在儿童机器人研究中，Ligthart等将其具体表述为：儿童逐渐了解机器人能够和不能够做什么后，新鲜感消退，互动兴趣可能减弱。[^auto1]

## 原理与概念边界

新奇与接触者已有的经验和理解有关。Smedegaard在2022年的理论讨论中强调，一个对象即使在技术或历史意义上是新的，也需要被人感知为陌生，才会产生心理上的新奇效应。她进一步提出，社交机器人同时呈现机器属性和社会伙伴属性，可能使人重新理解其身份与能力；因此，新奇的影响还涉及人如何理解机器人，不能只用短暂的兴奋程度概括。这是该作者对新奇现象的理论解释。[^smedegaard]

重复接触则可能使原先陌生的行为变得可预测。Leite、Martinho与Paiva在2013年的长期互动综述中，借用习惯化（habituation），即对重复刺激的行为反应逐渐减弱，解释用户熟悉机器人后互动模式发生的变化。这是理解长期交互的类比，并不意味着每项机器人研究都直接验证了相同的心理机制。该综述还指出，机器人的行为种类越有限，新鲜感可能越快消退。[^leite]

新奇感、熟悉性和[[连续性]]在设计中承担不同作用。新颖内容提供尚未经历的发展；熟悉的互动模式帮助儿童识别和理解机器人；连续性则让新内容承接双方已有的交流。Ligthart等据此主张平衡新内容与熟悉内容，而非把所有重复都视为需要消除的问题。例如，反复出现的专属问候可以保持熟悉感，同时在问候之后推进新的故事情节。[^needs][^modules]

## 测量与时间尺度

新奇效应没有适用于所有机器人的统一消退期限。Leite等认为，研究除了报告持续了多少周或多少月，还应考虑实际互动次数、单次时长、机器人行为的复杂程度，以及机器人是否同时面对多名用户。他们提出结合行为观察与主观测量研究熟悉过程，而不是仅凭日历时长认定新奇已经消失。[^leite]

后续家庭研究也显示，使用减少需要结合具体情境解释。de Jong等在2024年分析321名8—9岁儿童在家使用Cozmo机器人八周的问卷与应用日志，将日志中的使用天数除以相应观察区间的天数，衡量使用频率。两类数据均显示使用下降，第2—4周尤为明显；儿童报告的不使用原因中，想玩其他东西和缺少使用动力较为突出。作者因此要求在新奇消退和期待落差之外，同时考虑其他玩具的竞争。[^domestic]

该研究还发现，自报使用频率高于日志记录，说明“愿意继续互动”、回忆中的使用情况和实际使用行为需要分别解释。其结果涉及特定机器人与家庭环境，也不能把第2—4周直接当作所有机器人新奇效应的消退期限。[^domestic]

## 在本站论文中的应用

### 从初次吸引转向有后续的互动

在[[Memory-Based Personalization for Fostering a Long-Term Child-Robot Relationship]]中，新奇效应首先是设计问题的来源：如果儿童继续见机器人主要依赖初见时的新鲜感，重复相同内容可能不足以维持兴趣。作者希望通过关系发展提供持续互动的动力，使其能够接替新奇感的作用。[^auto2]他们选择了三组可能适合由记忆个性化回应的需要：新颖性与叙事发展、连续性、相似性与熟悉性；这不是儿童关系需要的完整分类。系统使用过去信息调整会话，也不以模拟人类记忆为目标。[^needs]

连续叙事模块将每次会话安排成较长故事的一部分。其基本单位是能够自成一段交流的迷你对话（mini-dialog），分为叙事、闲聊和功能三类。主要叙事中，机器人Hero参加机器人奥运会，每次请儿童帮助准备下一项比赛，最后宣布获得银牌；另有一条关于做梦的故事线。每次约15分钟、包含约7或8个单元的会话，由问候开始、告别结束，叙事与闲聊交替出现。这里用于回应新奇消退的构件，是故事持续出现新发展，并给下一次互动留下内容。[^modules]

兴趣选题模块使新内容与儿童此前的回答相联系。原文的例子是，机器人先询问儿童想养哪种野生动物；儿童回答熊猫后，下一次可以安排熊猫话题。其实现过程是从回答中提取相关实体，连同已使用的迷你对话等信息保存到Redis交互历史；GOAL智能体再结合历史条目和作者编写的单元关系，选择后续对话，并在运行时将历史值填入模板。记忆因而同时参与决定谈论内容和话语表达，而不只是保存回答。[^modules]

内容增补模块进一步把新情节放入已有交流的语境。烩饭案例中，机器人知道儿童喜欢烩饭，便预告自己当晚准备尝试制作，下一次再讲烹饪经历；预告与后续叙述由同一兴趣信息连接。与之配合，姓名、个人偏好和既往话题引用用于表现机器人记得儿童，持久保存的叙事选择则使以前的决定影响后续分支。这些构件把内容更新、个人关联和共同经历结合起来，属于作者提出的关系维持方案。[^modules][^auto2]

功能模块则保留有意重复的元素。儿童可从两首歌曲中选择一首，并为机器人手臂编排动作，共创“秘密握手”；系统保存动作，在以后问候和告别时重复。该元素主要服务于熟悉性和关系连续性。个性化从第二次会话开始，整套操纵合计约每分钟出现一次；对照条件使用等长的泛化话语、默认挥手或随机选题，两组会话时长相同。[^modules]

### 实证结果与解释范围

研究在两个月内安排五次互动，初始46名儿童中，44名完成全部会话并进入分析，个性化组24人、对照组20人。继续互动意愿每次以五点自评测量。图1显示两组初期评分都较高，后期才出现分离，但图中没有直接测量新奇感的曲线。[^results]

| 继续互动意愿的比较 | 作者报告的结果 | 可支持的判断 |
|---|---|---|
| 全程条件×会话交互 | p=.07 | 未达到统计显著，不能认定两组全程变化趋势已明确不同 |
| 第4次会话 | 个性化4.8［4.4，5.0］；对照4.5［3.8，5.0］；p=.15 | 此次组间差异未显著 |
| 第5次会话 | 个性化4.8［4.6，5.0］；对照4.3［3.6，4.7］；p=.007，作者报告d=.85 | 末次探索性比较支持个性化组较高的继续意愿 |

表中评分为中位数［四分位数］。条件主效应同样未达显著，p=.17；组内检验中，个性化组没有显著变化，p=.26，对照组出现下降，p<.0005。作者将结果解释为个性化经过若干次互动后有助于保持兴趣，但不能用一组显著、另一组不显著代替组间交互检验。[^results]

论文没有单独测量新奇感何时消退，也没有直接检验“关系发展替代新奇感”的动机转换过程。两组共享连续叙事，个性化又是八项操纵的组合，因此无法分离故事发展或各项记忆构件的独立作用。两组[[亲近感]]在后期均下降，个性化组只是下降较缓、末次相对较高；这也说明持续关系的形成不能只依据初期热情判断。作者建议增加参与者和会话次数，以确认策略能够维持多久。[^limits]

## 参见

- [[Memory-Based Personalization for Fostering a Long-Term Child-Robot Relationship]]
- [[连续性]]
- [[亲近感]]
- [[人类—机器人交互]]

## 参考文献

[^auto1]: Mike E.U. Ligthart、Mark A. Neerincx、Koen V. Hindriks（2022）。Memory-Based Personalization for Fostering a Long-Term Child-Robot Relationship。所给PDF物理第2页，印刷81页，§II-A1，Novelty and narrative development。

[^auto2]: Mike E.U. Ligthart、Mark A. Neerincx、Koen V. Hindriks（2022）。Memory-Based Personalization for Fostering a Long-Term Child-Robot Relationship。所给PDF物理第4页，印刷83页，§IV，Research Questions and Hypotheses。

[^leite]: Iolanda Leite、Carlos Martinho、Ana Paiva（2013）。[Social Robots for Long-Term Interaction: A Survey](https://viterbik12.usc.edu/wp-content/uploads/2018/06/Social-Robots-for-Long-Term-Interaction-A-Survey.pdf)。International Journal of Social Robotics，5：291—308。§4.2、§5.1—5.2，印刷303—305页，PDF物理第13—15页。DOI：10.1007/s12369-013-0178-y。

[^smedegaard]: Catharina V. Smedegaard（2022）。[Novelty Knows No Boundaries: Why a Proper Investigation of Novelty Effects Within SHRI Should Begin by Addressing the Scientific Plurality of the Field](https://pmc.ncbi.nlm.nih.gov/articles/PMC9198635/)。Frontiers in Robotics and AI，9：741478。§2开头的三项假设、§3.2及§4.1。DOI：10.3389/frobt.2022.741478。

[^needs]: [Ligthart等，2022，原论文](https://repository.tudelft.nl/file/File_b5a68672-4d06-4580-960e-2a3e1f20208f)，§II及§II-A。所给PDF物理第1—2页，印刷80—81页；机构版另有两页封面。

[^modules]: [Ligthart等，2022，原论文](https://repository.tudelft.nl/file/File_b5a68672-4d06-4580-960e-2a3e1f20208f)，§III-A—III-B及表I。所给PDF物理第2—4页，印刷81—83页。

[^domestic]: Chiara de Jong、Jochen Peter、Rinaldo Kühne、Alex Barco（2024）。[Children’s Acceptance of a Domestic Social Robot: How It Evolves over Time](https://pure.uva.nl/ws/files/228106841/hildren_s_Acceptance_of_a_Domestic_Social_Robot.pdf)。ACM Transactions on Human-Robot Interaction，13（2），文章17，1—20页。§2.4.1—2.4.2及§4.1、§4.3—4.4，印刷17:9、17:13—17:15；PDF物理第10、14—16页。DOI：10.1145/3638066。

[^results]: [Ligthart等，2022，原论文](https://repository.tudelft.nl/file/File_b5a68672-4d06-4580-960e-2a3e1f20208f)，§V-C1、§VI-A、图1及§VII-A。所给PDF物理第5—7页，印刷84—86页。

[^limits]: [Ligthart等，2022，原论文](https://repository.tudelft.nl/file/File_b5a68672-4d06-4580-960e-2a3e1f20208f)，§IV—V、§VI-B及§VII-B—VII-D。所给PDF物理第4—8页，印刷83—87页。
