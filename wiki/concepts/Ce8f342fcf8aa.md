---
id: Ce8f342fcf8aa
title: 具身
aliases:
- embodiment
type: 概念
field: 人类与机器人交互
created: '2026-12-04'
updated: '2026-12-04'
---

具身（embodiment）是讨论智能体的身体实现，以及身体如何参与感知、行动和环境互动的概念，不同研究对它采用不同范围的定义。机器人研究可以关注控制、身体和环境的动态耦合；[[人类—机器人交互]]实验则可以把具身操作化为实体身体与数字身体的区别。后一用法允许[[虚拟智能体]]具有数字具身，同时把身体的实现形式与它是否同用户共处分别考察。[^ziemke][^pfeifer][^auto1]

## 定义与主要用法

Tom Ziemke在2003年梳理了六种具身观念，指出研究者对于什么身体足以支持何种认知并无统一答案。这些观念提出的要求不同，不能简单排成从低到高的能力等级。[^ziemke]

| 具身观念 | 关注的关系或要求 |
|---|---|
| 结构耦合（structural coupling） | 智能体与环境能够相互改变状态 |
| 历史具身（historical embodiment） | 当前能力体现此前互动、适应或发展的历史 |
| 物理具身（physical embodiment） | 系统具有实体身体；较严格的版本强调感知器与执行器连接 |
| 类生物具身（organismoid embodiment） | 身体具有与生物相关的形态或感觉运动能力 |
| 生物体具身（organismic embodiment） | 将认知与活的、自我维持的生物组织联系起来 |
| 社会具身（social embodiment） | 姿势、表情和动作参与社会信息加工 |

其中，结构耦合的宽泛定义甚至可以涵盖非认知物体，因此满足这一条件本身不能证明系统具有认知。社会具身则主要讨论身体在社会互动中做什么，与前几种观念所问的“需要什么身体”有所不同。[^ziemke]

Jamy Li的2015年综述采用较窄的操作定义：具身是智能体本身的实体或数字状态，独立于它向用户呈现的方式。实体具身指由机械部件、马达和执行器等构成的机器人；数字具身指计算机图形生成的角色。这个定义用于组织实验对照，并未试图检验上述全部认知理论。[^auto1]

身体的实现形式还须与[[机器人形态]]区分。形态描述身体的形式和结构，如人形、兽形、夸张造型和功能型；这些形态既可以由机械结构实现，也可以由图形实现。人形外观不是实体具身的必要条件，只有头部、手臂或眼睛的机器人也可以作为具身交互刺激。[^li-form]

## 身体如何参与行为

Pfeifer、Lungarella和Iida将具身解释为控制、身体与环境之间的双向动态关系。依据其图1，这种关系可理解为一个循环：控制系统发出运动指令，身体的结构和材料决定动作如何发生；动作改变与环境的接触，同时产生机械反馈；感知器接收由动作和身体共同塑造的刺激，再影响后续控制。因此，行为不能只由内部程序解释。[^pfeifer]

被动动态步行器说明了身体结构的作用：经过设计的腿、脚和重心能够利用重力、摩擦和斜坡条件形成步行运动，无须由微处理器逐步控制。这个例子展示的是机械系统与环境共同产生行为，并不意味着它具备一般智能。[^pfeifer]

在社会互动中，身体还提供表达渠道。Li讨论的具身程度包括是否支持语音、手势和移动，以及运动自由度（degrees of freedom，DoF）和身体部位的实现范围。头部转动、手臂动作和全身姿态能够表达的信息不同；所以“具有身体”与“能够用身体完成某种交流”是两个需要分别描述的问题。[^li-form]

## 数字身体的系统实例

Cassell等人的Rea是以投影图形身体介绍房产的会话智能体，使用摄像机和麦克风接收用户行为，并生成语音、视线、表情和手势。它说明数字具身可以参与互动控制，而不只是显示一个角色。[^rea]

Rea的输入管理器收集感知信息，理解模块将行为解释为交谈内容和互动意图；决策模块选择回应，生成模块把意图转为语言与动作，动作调度器协调二者的执行。用户以手势表示想插话时，系统可以结束当前句再让出话轮；用户直接开口打断时，则立即让出话轮。身体线索由此进入感知、决策和输出的完整流程。[^rea]

## 与物理在场的区别

[[物理在场]]描述智能体与用户的呈现关系，具身描述身体如何实现。机器人通过视频出现时，其身体仍然是实体的，只是用户经由显示设备观看它。因此，比较实体与数字具身时，不能直接把身体材料、观看方式和共处关系视为同一变量。[^li-framework]

Li依据图1和表1区分三种主要条件：[^li-framework]

| 条件 | 身体实现 | 用户接触到的呈现 |
|---|---|---|
| 共处机器人（CR） | 实体具身 | 机器人直接位于用户的物理空间 |
| 远程呈现机器人（TR） | 实体具身 | 实体机器人的实时或录制视频 |
| 虚拟智能体（VA） | 数字具身 | 计算机生成的屏幕或投影角色 |

CR与TR比较保持实体身体这一属性，改变在场方式；TR与VA比较保持数字呈现，改变具身；CR与VA则同时改变两者。这里的远程呈现机器人是通过视频被看见的机器人本身，不应与在屏幕上显示远程人类操作者的移动通信平台混同。[^li-framework]

## 在本站论文中的应用

### 条件编码与对照构建

在[[The benefit of being physically present: A survey of experimental works comparing copresent robots, telepresent robots and virtual agents|《物理在场的益处》]]中，具身首先用于实验刺激的分类。作者读取各研究中身体的实体或数字实现、呈现方式和参与者所在环境，将条件归入上述类别，再按两两比较组织证据。具有实体躯干和数字面孔的混合刺激被排除，目的是避免在这套分类中同时混入不同身体实现。[^li-framework]

具身在RQ2中承担独立比较变量的作用：机器人视频与外观相似的图形角色都通过数字设备显示。相较之下，RQ1研究在场，RQ3研究具身与在场共同变化的结果。三种比较的职责不同；直接由CR优于VA推出“实体身体本身造成优势”，超出了该对照能够识别的范围。[^auto2][^li-framework]

### 手势识别案例与结果解释

综述收录的Li和Chignell研究使用Robotphone机器人的视频与对应动画进行手势识别比较。这个案例把要辨认的头部和手臂动作放在数字呈现中，考察实体动作的视频与图形动作是否引发不同的识别及评价结果。表3列出的相关指标包括识别一致性、准确率、喜欢程度和逼真感，而不只是笼统询问用户偏爱哪类智能体。[^li-example]

RQ2总共只有4项研究。表3列出的5个行为结果和7个态度结果均未报告显著条件差异；作者据此认为，现有材料没有支持实体具身在这些屏幕比较中产生差异。这个结论限定于所纳入条件，不能证明实体与数字身体等效。综述没有提供用于确证等效的检验或合并效应区间，方向计数也没有按效应量和样本量加权。[^auto2][^li-results]

这一操作定义还限制了理论解释：RQ2研究的是用户如何回应两类可见身体，并未检验身体材料如何改变运动控制、学习或机械适应。综述没有纳入高度逼真人形刺激或沉浸式虚拟现实参与者，明确包含触觉互动的研究也只有1项，因此不能据其结果概括这些条件下的具身作用。[^li-results]

## 研究发展与适用边界

Deng、Mutlu和Matarić在2019年的综述中进一步把社会机器人具身设计分解为设计隐喻与抽象程度：前者描述身体借用了人、动物或其他对象的哪些特征，后者描述这些特征以多写实或多简化的方式实现。它们与任务类型、机器人社会角色一起用于解释研究差异；测量则区分用户对智能体的感知与实际任务表现。[^deng]

这种分解使“采用何种身体”成为具体设计问题：同样是实体机器人，不同形态、表达能力和任务角色仍可能形成不同互动；同样是数字角色，身体也可以承担轮流发言和多模态表达功能。评价具身作用时，需要说明改变了哪个身体属性、保留了哪些呈现条件，以及结果反映的是表现还是主观评价。[^deng][^rea][^li-framework]

## 参见

- [[物理在场]]
- [[虚拟智能体]]
- [[机器人形态]]
- [[拟人化]]
- [[绿野仙踪法]]
- [[The benefit of being physically present: A survey of experimental works comparing copresent robots, telepresent robots and virtual agents]]

## 参考文献

[^auto1]: Jamy Li（2015）。[The benefit of being physically present: A survey of experimental works comparing copresent robots, telepresent robots and virtual agents](https://doi.org/10.1016/j.ijhcs.2015.01.001)。《International Journal of Human-Computer Studies》77：23–37。PDF物理第2页，印刷第24页，§2.1。
[^auto2]: Li（2015），[原论文](https://doi.org/10.1016/j.ijhcs.2015.01.001)，PDF物理第11页，印刷第33页，§4.2。
[^ziemke]: Tom Ziemke（2003）。[What’s that Thing Called Embodiment?](https://escholarship.org/content/qt60w6v9jz/qt60w6v9jz.pdf)。Proceedings of the Annual Meeting of the Cognitive Science Society，25：1305–1310。所读存储库PDF含封面；六种观念及其限制见物理第3–6页，印刷第1306–1309页，各具身分节及结论。
[^pfeifer]: Rolf Pfeifer、Max Lungarella、Fumiya Iida（2007）。[Self-Organization, Embodiment, and Biologically Inspired Robotics](https://people.csail.mit.edu/iida/papers/PfeferEtAlScience2007.pdf)。《Science》318：1088–1093，DOI：10.1126/science.1145803。所读PDF物理第2–4页，印刷第1088–1090页，导论、图1说明及被动动态步行讨论。
[^rea]: Justine Cassell、Timothy Bickmore、Lee Campbell、Hannes Vilhjálmsson、Hao Yan（2001）。[More than just a pretty face: conversational protocols and the affordances of embodiment](https://www.justinecassell.com/publications/embodiment.pdf)。《Knowledge-Based Systems》14：55–64。PDF物理第5–9页，印刷第59–63页，§§4.1–4.3.1。
[^li-form]: Li（2015），[原论文](https://doi.org/10.1016/j.ijhcs.2015.01.001)，PDF物理第2–3页，印刷第24–25页，§2.1。
[^li-framework]: Li（2015），[原论文](https://doi.org/10.1016/j.ijhcs.2015.01.001)，PDF物理第2–4页，印刷第24–26页，图1、§§2.2–3.2及表1；变量隔离建议见物理第12页，§5.3。
[^li-example]: Li（2015），[原论文](https://doi.org/10.1016/j.ijhcs.2015.01.001)，PDF物理第5页，印刷第27页，表2的Li和Chignell行；物理第8页，印刷第30页，表3的RQ2部分。
[^li-results]: Li（2015），[原论文](https://doi.org/10.1016/j.ijhcs.2015.01.001)，PDF物理第6、8、11、13页，印刷第28、30、33、35页，§3.3.2、表3的RQ2部分、§§4.2、5.4。
[^deng]: Eric Deng、Bilge Mutlu、Maja J. Matarić（2019）。[Embodiment in Socially Interactive Robots](https://arxiv.org/pdf/1912.00312)。arXiv:1912.00312。PDF物理第16–18页，§3.2；第25–29页，§§4.1–4.2。
