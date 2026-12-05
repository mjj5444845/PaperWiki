---
id: C2d9d0e5f08da
title: 相互凝视（mutual gaze）
aliases:
- mutual gaze
type: 概念
field: 人类与机器人交互
created: '2026-12-05'
updated: '2026-12-05'
---

相互凝视（mutual gaze）是两名互动者在同一时段彼此进行眼神接触的行为。它具有双向性：一方看向另一方，并不足以确定已经发生相互凝视。研究可以分别测量其发生次数、单次持续时间和占观察时间的比例，这些指标回答不同问题，也可能呈现不同变化方向。[^auto1][^auto2][^mayrand]

## 定义与社会作用

相互凝视需要与直视刺激区分。Hamilton在2016年的综述中，将看起来朝向观看者的眼睛称为直视；刺激可以来自现场人物、照片、视频或计算机角色。相互凝视则指两人实际彼此看向对方。因此，观看一张直视照片可以引起对直视的反应，却不能据此认定照片与观看者建立了双向互动。[^hamilton]

目光既接收信息，也向伙伴传递注意方向。其社会含义依赖情境，以及观看者是否相信对方真的能够看见自己。Hamilton据所综述研究指出，直视对唤醒、动作和社会认知的作用受到这些条件调节，不能仅凭看了多久就确定兴趣、情感或交流意图。[^hamilton]

Hietanen等人在2020年的实验中，让32名成年人经历现场面对面、双向视频通话和单向实时视频三种条件，并比较直视与偏移视线的反应。单向条件仍实时传输模特的影像，但移除了使模特看见参与者的摄像机，并向参与者展示断开的连接。现场和双向通话中，直视较偏移视线产生更强皮肤电反应；单向实时视频中未出现这种增强。作者据此讨论被看见的体验，说明物理共处并非这类反应的必要条件；实验没有证明所有媒介中的眼神交流效果相同。[^hietanen]

## 与其他注视行为的关系

| 行为 | 判断重点 |
|---|---|
| 单向注视 | 一方看向另一方，另一方可能看向别处 |
| 相互凝视 | 双方同时彼此眼神接触 |
| [[共同注视（shared gaze）]] | 双方同时看向同一个目标 |
| [[联合注意（joint attention）]] | 按研究规定的线索、回应和时序条件识别注意协调 |

在Ramnauth等人的家庭机器人研究中，联合注意特指先眼神接触，再由一方转向目标并引导另一方跟随。因此，相互凝视可以是序列的起点，却不是整个序列；当双方随后一起看屏幕时，对视已经结束，但共同注视可以开始。[^definitions]

这一关系可用一个示意过程说明：甲看乙、乙仍看屏幕时是单向注视；乙回看甲后形成相互凝视；甲转向屏幕后，对视结束；乙跟随看屏幕时形成共同注视。若满足所用协议的其余条件，这段过程才会被识别为联合注意。这是依据定义编排的示意过程，并非额外实验记录。[^definitions]

## 测量与操作化

双人测量须对齐两人的记录，并规定看向对方哪些区域才算对视。Mayrand等人在2023年的双人移动眼动研究中，为伙伴面部设置逐帧调整的动态兴趣区域，将鼻梁以上至额头的区域与鼻梁以下至下巴的区域分开，比较眼区—眼区、眼区—嘴区和嘴区—嘴区的同时观看。这里的眼区是较宽的面部区域，不能理解为眼球表面的精确落点。[^mayrand]

该研究的完整分析包含14名成年人、7对伙伴；所选分析时段内，相互面部观看约占12%，眼区—眼区约占3.5%。这些比例说明，把所有相互看脸都称为眼神接触，会改变测量范围；它们不是日常对话必须达到的标准，也不能直接作为儿童家庭干预的比较基线。[^mayrand]

次数表示出现了多少次行为，单次时长表示每次维持多久，时间比例则还取决于总观察时长。另须区分能够观察到没有对视，与因遮挡、眼睛离开摄像机视野而无法分类；后者属于测量缺失条件。[^auto1]

## 在本站论文中的应用

《[[Gaze Behavior During a Long-Term, In-Home, Social Robot Intervention for Children with ASD]]》对既有家庭干预录像进行再分析，相互凝视在其中承担两项具体作用：作为待验证的行为类别，以及作为后续注视跟随分析的先行条件。[^application]

系统将Jibo默认单眼显示改为一对动画眼睛，用注视、姿态和动作示范社会行为。图1的过程是儿童先看机器人，机器人把注意导向屏幕，再转向照护者，期望儿童跟随。实时跟踪摄像机与感知计算机提供注意信息，主计算机协调游戏和机器人；另一台摄像机保存事后分析录像。研究未单独比较单双眼显示或开关注视引导，因而这些设计不能各自获得独立效果归因。[^system]

事后处理使用OpenFace逐帧提取注视方向和面部特征，再以视觉锥及目标位置估计注意对象，合并连续同目标帧形成事件。正常两张人脸的画面中，最右侧指定为儿童、最左侧指定为照护者；超过两张人脸出现时才人工选择正确身份。[^detection]

人工验证从13名参与儿童的前两周、后两周各抽一场，共26场、12.4小时。表I的相互凝视行来自验证录像中的5,823个算法事件，报告如下：[^validation]

| 指标 | 数值 |
|---|---:|
| 敏感度 | 93% |
| 特异度 | 90% |
| 阳性预测值 | 92% |
| 阴性预测值 | 88% |
| ROC曲线下面积 | 92% |
| F1 | 93% |

这些百分比评价检测分类性能。F1为93%不表示93%的儿童从干预获益，也不能替代作者另以时间重叠评价的准确率。正文没有完整给出视觉锥角度或注视跟随的全部时间判据，不能仅凭类别名称重建整个识别程序。[^validation][^detection]

## 对视与后续行为的不同变化

儿童—照护者结果显示，自发相互凝视频次增加，t＝4.31、p＝0.009；但首周至末周的相互凝视时长减少1.43秒，β＝−0.20、p＝0.002。与此同时，联合注意后的共同注视时长增加，β＝0.27、p≤0.001。频次增加、单次对视缩短与后续共同注视延长，可以同时成立。[^auto2]

作者将这一组合解释为较短的眼神交流提示可能已足以支持较长的共享注意。这里解释的对象是注意提示及其后的行为，不是直接测得的共同理解、情感亲密或认知加工效率。持续时间经过对数变换，β也不能直接换成增加或减少的秒数。[^auto2]

人—机器人组合又呈现另一种模式。儿童与机器人的眼神交流时长增加，β＝0.05、p≤0.001；眼神交流后儿童转向照护者的频次在两周后增加，t＝4.56、p≤0.001。照护者与机器人的眼神交流时长也增加，β＝0.33、p≤0.001，随后跟随机器人看儿童的频次增加，t＝2.80、p＝0.02。不能把儿童—照护者对视时长下降的结果套用于这些组合。[^robot]

照护者一般看向儿童的次数与时长随研究下降，却可以同时在跟随机器人的特定序列中更常看向儿童：两项结果采用的条件集合不同。儿童—照护者及机器人—儿童相关联合注意回归没有显著临床量表效应，也不能把其他目标上的量表关联推广到全部眼神交流结局。[^scope]

完成样本仅包括13名6—12岁、DAS-II测得IQ不低于70的自闭症谱系障碍儿童及其照护者。所观察变化发生在一个月干预期间；组件作用无法分离，连续注视指标的干预后保持性尚未确定。[^limits]

## 参见

- [[Gaze Behavior During a Long-Term, In-Home, Social Robot Intervention for Children with ASD]]
- [[联合注意（joint attention）]]
- [[共同注视（shared gaze）]]

## 参考文献

[^auto1]: Rebecca Ramnauth、Frederick Shic、Brian Scassellati（2025）。[Gaze Behavior During a Long-Term, In-Home, Social Robot Intervention for Children with ASD](https://doi.org/10.1109/HRI61500.2025.10973892)。PDF物理第3页（印刷951页），§II-C，尤其Performance by Gaze Component。

[^auto2]: Ramnauth等（2025），PDF物理第4—5页（952—953页），时长变换及β说明；第7页（955页），§III-C1及§IV-A。

[^hamilton]: Antonia F. de C. Hamilton（2016）。[Gazing at me: the importance of social meaning in understanding direct-gaze cues](https://antoniahamilton.com/Hamilton_PTRS_2015.pdf)。Philosophical Transactions of the Royal Society B，371：20150080。PDF物理第1页，§1及摘要；第2—3页，§4。

[^hietanen]: Jonne O. Hietanen、Mikko J. Peltola、Jari K. Hietanen（2020）。[Psychophysiological responses to eye contact in a live interaction and in video call](https://onlinelibrary.wiley.com/doi/full/10.1111/psyp.13587)。Psychophysiology，57：e13587。§2.1—2.3、§3.1及§4。

[^mayrand]: Florence Mayrand、Francesca Capozzi、Jelena Ristic（2023）。[A dual mobile eye tracking study on natural eye contact during live interactions](https://www.nature.com/articles/s41598-023-38346-9?code=000&error=cookies_not_supported)。Scientific Reports，13：11385。Participants、Regions of Interest、Analyses及The prevalence of mutual and non-mutual looks。

[^definitions]: Ramnauth等（2025），PDF物理第3—4页（951—952页），§II-C—D；第6—7页（954—955页），§III-C。

[^application]: Ramnauth等（2025），PDF物理第1—2页（949—950页），§I；第3—4及6—7页，§II-C—D、§III-C。

[^system]: Ramnauth等（2025），PDF物理第2—3页（950—951页），§II-B、图1—2；第8页（956页），§IV-A。

[^detection]: Ramnauth等（2025），PDF物理第3—4页（951—952页），§II-C、图3—4。

[^validation]: Ramnauth等（2025），PDF物理第3—4页（951—952页），Annotation Method、表I及Performance by Subject。

[^robot]: Ramnauth等（2025），PDF物理第7页（955页），§III-C2—C3。

[^scope]: Ramnauth等（2025），PDF物理第6—7页（954—955页），§III-B及§III-C1—C3。

[^limits]: Ramnauth等（2025），PDF物理第2页（950页），§II-A；第8页（956页），§IV-A及§V。
