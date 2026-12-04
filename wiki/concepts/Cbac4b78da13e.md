---
id: Cbac4b78da13e
title: 个性化服务
aliases:
- Personalized service
type: 概念
field: 人类与机器人交互
created: '2026-12-04'
updated: '2026-12-04'
---

个性化服务（personalized service）是服务互动中旨在使顾客获得个别对待、使服务体验体现个人特征的一类行为。它可以体现为沟通中的个人认可，也可以利用服务记录组织针对特定顾客的表达。[^auto1][^auto2] 在[[人类—机器人交互]]中，基于记忆的个性化利用特定用户的服务记录和共同经历组织后续互动，使反复相遇具有连续性；这种做法既可能支持关系发展，也可能因话题不合适而引起不适。[^auto2][^risks]

## 概念范围与分类

Surprenant和Solomon在1987年的服务研究中，把个性化视为多维现象，并在模拟银行服务中操纵其类型与程度，考察消费者的服务评价。作者强调，各种个性化方式不一定都会提高满意度；服务性质及顾客对于个性化的期待，是理解评价的背景。[^classic]

Lee等人在2012年的机器人研究中，将相关工作归为三个重叠方向：增强友好程度或社会临场感；适配用户偏好或允许用户定制系统；在重复相遇中调整互动。这一分类用于交代机器人研究的关注方向。Snackbot研究聚焦重复相遇，强调利用共同经历，而不只是识别某人曾经来过。[^auto1][^auto2]

## 基于记忆的运作机制

在基于记忆的个性化中，保存记录只是一个环节；记录还需要与特定用户关联，并在后续互动中被实际使用。Snackbot把订单历史用于回顾零食选择，把配送在场记录用于提及错过顾客的次数，把机器人故障记录用于回顾失误并致歉。这三类信息在该研究中都用于组织后续对话脚本。[^auto2][^topics]

Snackbot研究提出的关系机制是：机器人承认曾与某人共同经历过的事件，可能使对方感到受到特别关注；谈话与自身经历有关，也可能提高相关性感受，使用户期待下一次互动。这些是作者对个性化为何可能支持[[融洽关系]]和持续投入的解释。实验没有分别操纵个人认可、相关性感受或共享历史，也没有证明这些因素构成确定的中介路径。[^auto2][^interpretation]

个性化信息的来源与个性化效果的测量也应区分。用户主动披露个人信息，可以被研究者用作关系行为指标，但系统未必会保存并利用这些发言。Snackbot正是如此：研究统计了参与者的自我披露，却没有据其发言内容生成下一次个性化对话。[^topics][^evaluation]

## 在本站论文中的应用

### Snackbot中的三个信息组件

[[Personalization in HRI: A Longitudinal Field Experiment]]将个性化用于办公室零食配送的对话模块。系统记录既往配送和互动，研究者使用这些资料创建或更新与特定用户的后续脚本。原文表2完整列出三类信息：[^auto2][^topics]

| 信息组件 | 使用的记录 | 在对话模块中的具体作用 |
|---|---|---|
| 零食选择 | 喜爱的零食、是否常选健康食品、是否喜欢变化，以及群体消费模式 | 提及用户第几次订购某种零食，再询问它是否是其偏好 |
| 服务使用模式 | 是否规律使用、配送时是否在办公室，以及没有使用服务的时间 | 回顾此前有几次配送没有遇见用户，表达再次见面的高兴 |
| 机器人自身行为 | 在该用户面前发生的故障和错误 | 回顾故障次数、道歉，并感谢用户耐心等待 |

第三类信息把机器人自身的服务表现纳入关系叙述。服务数据库保存故障和错误，使机器人能够回顾自己在某位用户面前的表现；这描述的是记录的利用，不涉及意识或一般自我理解能力。研究没有根据用户说过的话进行个性化，作者给出的原因是当时的语言技术不足以现实地支持这种做法。[^topics]

### 从记录到下一次对话

这项服务的输入来自注册用户的订单，以及配送过程中积累的互动资料。用户在网站指定零食、配送日和办公室号码；网站没有直接连接机器人，操作者需要将订单转成含姓名、零食和目的地的配送计划。机器人使用激光雷达自主导航，但目的地输入、脚本加载及对话节点选择仍有人工参与。[^system]

以表2的零食偏好话题为例，其处理过程可以沿着原文模板走通：

1. 服务累积某位用户订购某种零食的记录。
2. 研究者依据这段历史创建或更新相应对话，内容包括零食名称及订购次数。
3. 操作者按实验条件和互动进度加载脚本，在用户回应时选择预设节点。
4. 机器人提及对方已第几次订购这种零食，并询问它是否是其最喜欢的品种。[^auto2][^system][^topics]

这一流程的输出是对已发生选择的回顾和询问。论文没有把它实现为自动替用户更换零食，也没有报告从用户全部行为中学习偏好的通用算法。其他两个组件采用相近的组织方式，只是将输入换成未遇见用户的次数，或机器人此前的故障记录。[^topics]

执行层采用[[绿野仙踪法]]：隐藏操作者通过音视频观察用户，并点击脚本节点。为保持参与者体验一致，操作者不能即兴发挥；回应采用通用语句或是／否分支，机器人还会主动提问和引导话轮。因此，这项研究检验的是半自主服务中加入历史相关内容的效果，其证据不能直接代表完全自主开放对话的表现。[^system][^limits]

### 与共同的社会性服务比较

Snackbot的基本互动依次包括识别顾客、问候和闲聊、完成零食交易、告别。两组均使用这一结构，闲聊涉及时间与季节、组织活动、地域话题、零食知识、天气和笑话。个性化是在共同的社会性服务上增加个人经历回顾，而非将一个会交谈的机器人与一个完全不交谈的机器人比较。[^system][^topics]

整个现场实验约持续4个月，每人的服务期约为2个月，最终纳入21人，其中个性化组9人、对照组12人。两个时期中，第一时期两组均进行社会性互动，并积累基线资料；第二时期仅个性化组增加基于历史的内容。条件按走廊分配，以减少邻近办公室听见不同条件对话造成的影响。[^study]

### 个性化与服务效果的区别

研究将关系行为、互动投入和总体满意度分别测量，结果没有在所有指标上呈现相同变化。下表中的行为数值以每次互动为单位，亲近感和满意度采用7点评分：[^evaluation]

| 指标 | 主要结果 | 证据边界 |
|---|---|---|
| 自我披露 | 个性化组由第一时期的0.26增至第二时期的0.68；对照组后期为0.25 | 时期×条件交互原报p=0.03 |
| 亲近感 | 个性化组4.72，对照组3.08 | 原报p=0.1，未达到0.05水平 |
| 总体满意度 | 个性化组6.05，对照组6.22 | 没有显著条件差异 |

这些结果支持对具体关系行为作有限判断，不能把个性化定义为必然提高满意度的技术。继续使用意愿和支付意愿也没有显著条件差异；免费零食可能使两组总体评价都较高。多种个性化话题混合使用，且个性化条件下机器人多说一两个话轮，研究无法分离各组件的作用，也没有排除额外话语带来的影响。[^evaluation][^limits]

## 后续实现与变体

2021年Irfan、Hellou和Belpaeme的个性化咖啡师数据集把任务型服务的机制具体化为：用顾客身份关联订单，向熟客建议最常点的饮品和零食，并列时采用最近订单；认错身份、记错偏好或顾客改变选择时，则需要纠正并接受新订单。其知识库保存互动序号、身份和最终订单，研究还比较了预先提供偏好与要求模型从历史中提取偏好的条件。所测模型尚不足以支持该研究设定的长期个性化，这一结论限于当时评测的模型和数据。[^coffee]

2022年Ligthart等将记忆用于儿童跨次对话：Redis历史库存储兴趣、叙事选择和已谈话题，GOAL对话管理智能体据此回指旧信息、选择后续内容，并将新内容接到既有偏好上。例如，儿童说想养熊猫，下一次便可安排熊猫话题。这扩展了Snackbot未利用用户发言的实现。研究有46名儿童开始参与，两个月安排5次互动，44人完成全部互动；末次个性化组的继续互动意愿和亲近评分较高，但两组亲近评分均下降，自我披露没有增加。[^child]

## 适用条件与局限

### 记录准确与话题适宜

Snackbot访谈展示了同类记忆可能产生不同体验。参与者N因机器人知道自己从未遇上它故障而感到特别；参与者M则因机器人指出自己经常点Reese’s花生酱杯而尴尬，觉得吃垃圾食品的习惯被公开点明。配送时不在办公室也是较敏感的话题。准确记录事实，并不能单独决定是否适合在当下说出。[^interpretation][^risks]

作者因此建议，个性化应围绕有意义的关系选择值得回顾的事件，而不是重复所有可保存的事实。例如，照护机器人可以强调用户独立完成日常活动的时刻。护理院配送、健康零食说服和重复任务辅助均是论文提出的应用设想，未在该实验中得到相应场景的验证。[^risks]

### 隐私、社交压力与推广

Snackbot参与者表示，对本研究用于个性化的具体主题或事件没有隐私顾虑；这一陈述不能证明其他数据或服务场景没有风险。两组都感到一定的礼貌和社交压力，因为办公室互动可能被他人听见。个性化的评价因而同时取决于所用信息、表达方式和交往场所。[^risks]

该研究仅在计算机科学楼的单一楼层、使用拟人机器人及人工后台开展。走廊文化、样本背景、录像和免费服务都限制了推广。对于具体系统，既需要判断历史资料是否足以支持相应表达，也需要检验这种表达是否改善了预期的服务或关系指标；对一个组件有效的观察，不能自动归于所有个性化方式。[^limits]

## 参见

- [[Personalization in HRI: A Longitudinal Field Experiment]]
- [[人类—机器人交互]]
- [[融洽关系]]
- [[绿野仙踪法]]
- [[推荐系统]]
- [[机器人自主程度]]

## 参考文献

[^auto1]: Min Kyung Lee、Jodi Forlizzi、Sara Kiesler、Paul Rybski、John Antanitis、Sarun Savetsila（2012）。[Personalization in HRI: A Longitudinal Field Experiment](https://pages.ischool.utexas.edu/hai-files/files/publications/25/2012-HRI-personalization.pdf)。HRI’12，319—326页。所附PDF物理第1—2页（印刷319—320页），§1.1；定义跨页续接。

[^auto2]: Min Kyung Lee、Jodi Forlizzi、Sara Kiesler、Paul Rybski、John Antanitis、Sarun Savetsila（2012）。[Personalization in HRI: A Longitudinal Field Experiment](https://pages.ischool.utexas.edu/hai-files/files/publications/25/2012-HRI-personalization.pdf)。PDF物理第2页（印刷320页），§1.1：互动历史的记录、后续利用及关系机制假设。

[^classic]: Carol F. Surprenant、Michael R. Solomon（1987）。Predictability and Personalization in the Service Encounter。Journal of Marketing，51(2)，86—96页。此处关于多维性、模拟银行情境及满意度边界的论述依据[作者上传页中的论文摘要](https://www.researchgate.net/publication/329819248_Predictability_and_Personalization_in_the_Service_Encounter)；另见[同文扫描版](https://www.ida.liu.se/~steho87/und/htdd01/4999772.pdf#page=3)。

[^topics]: Lee等（2012），[论文全文](https://pages.ischool.utexas.edu/hai-files/files/publications/25/2012-HRI-personalization.pdf)，PDF物理第3页（印刷321页），§2.2.1—2.2.4、表1—2。

[^system]: Lee等（2012），[论文全文](https://pages.ischool.utexas.edu/hai-files/files/publications/25/2012-HRI-personalization.pdf)，PDF物理第2—3页（印刷320—321页），§2.1—2.2.1；人工选择节点的限制另见物理第8页§7。

[^study]: Lee等（2012），[论文全文](https://pages.ischool.utexas.edu/hai-files/files/publications/25/2012-HRI-personalization.pdf)，PDF物理第1、3—4页（印刷319、321—322页），摘要、§3—3.4及表3。

[^evaluation]: Lee等（2012），[论文全文](https://pages.ischool.utexas.edu/hai-files/files/publications/25/2012-HRI-personalization.pdf)，PDF物理第4—6页（印刷322—324页），§3.6.2、§4.3、§4.6、图2。表中p值为原文报告值。

[^interpretation]: Lee等（2012），[论文全文](https://pages.ischool.utexas.edu/hai-files/files/publications/25/2012-HRI-personalization.pdf)，PDF物理第7页（印刷325页），§5.1—5.2。

[^risks]: Lee等（2012），[论文全文](https://pages.ischool.utexas.edu/hai-files/files/publications/25/2012-HRI-personalization.pdf)，PDF物理第7页（印刷325页），§5.3、§6。

[^limits]: Lee等（2012），[论文全文](https://pages.ischool.utexas.edu/hai-files/files/publications/25/2012-HRI-personalization.pdf)，PDF物理第7—8页（印刷325—326页），§7。

[^coffee]: Bahar Irfan、Mehdi Hellou、Tony Belpaeme（2021）。[Coffee With a Hint of Data: Towards Using Data-Driven Approaches in Personalised Long-Term Interactions](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2021.676814/full)。Frontiers in Robotics and AI，8，676814。见§2.2.2—2.2.3的身份、偏好及错误处理任务，以及§4对所测模型的讨论。

[^child]: Mike E. U. Ligthart、Mark A. Neerincx、Koen V. Hindriks（2022）。[Memory-Based Personalization for Fostering a Long-Term Child-Robot Relationship](https://pure.tudelft.nl/ws/portalfiles/portal/136239368/Memory_Based_Personalization_for_Fostering_a_Long_Term_Child_Robot_Relationship.pdf)。HRI’22，80—89页。机制见§III、表I，样本与结果见§V—VII；仓储PDF物理第5—10页对应印刷82—87页，前两页为仓储封页。
