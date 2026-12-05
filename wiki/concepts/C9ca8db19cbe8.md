---
id: C9ca8db19cbe8
title: 机器人透明度
aliases:
- transparency
type: 概念
field: 人类与机器人交互
created: '2026-12-05'
updated: '2026-12-05'
---

机器人透明度（transparency）是[[人类—机器人交互|人类—机器人交互]]中，用户理解机器人意图、能力与行动的清晰程度。不同研究对其组成和测量方式有不同界定，尚不能用一个指标涵盖全部含义。[^auto1] 透明度可以通过动作表达、状态显示和语言解释实现；评价时还须区分机器人提供了哪些信息，以及用户实际形成了怎样的理解。[^conveyance]

## 内涵与机制

Alonso和de la Puente的2018年综述将一种常见含义概括为理解系统正在做什么、为什么这样做，以及接下来会做什么。其介绍的[[情境意识|情境意识]]透明度模型进一步区分三个层次：呈现当前状态、目标和进度；说明行为理由及能力限制；支持对后续行为和成功、失败可能性的预判。这些层次说明，状态可见、理由可理解与未来可预测分别解决不同的信息需要。[^alonso]

机器人行为还需要与用户的[[心智模型]]相联系，即用户对机器人如何运作的认识。用户不知道环境已经改变时，即使看见机器人正在拾取物品，也可能误判它拿的是什么、为何选择这个位置。因此，透明度涉及将行为放进用户能够理解的任务情境，而不只是描述正在执行的动作。HBToM研究讨论了以下相关维度，但没有把它们全部作为独立测量项。[^auto1][^hb-measure]

| 维度 | 关注的理解 | HBToM研究中的处理 |
|---|---|---|
| 可辨读性（Legibility） | 从当前行为理解机器人正在做什么。 | 询问参与者是否理解机器人的当前行为。 |
| 可预测性（Predictability） | 预判接下来的运动或行动。 | 询问参与者能否预测下一步行为。 |
| 可解释性（Explainability） | 理解行动的理由及相关信息。 | 通过预设解释传达环境变化，没有另设独立的可解释性评分项。 |
| 符合预期程度（Expectability） | 行为与用户已有预期是否相符。 | 询问机器人是否按参与者预期行动。 |

这些维度不能简单互换。Dragan、Lee和Srinivasa在2013年的运动研究中，将可辨读性定义为从一段轨迹尽早推断正确目标，将可预测性定义为已知目标时，实际轨迹是否符合观察者预期。在两个候选物体靠得很近的例子中，直接伸手可能符合预期，却迟迟不能表明要拿哪一个；朝远离另一候选物体的方向弯曲，可以更早表达目标，却可能偏离预期路径。这里的可辨读性具体指目标推断，比HBToM问卷中的一般行为理解更窄。[^motion]

## 传达方式与测量

Schött、Amin和Butz在2023年综述中按信息与机器人的整合程度区分三种实现方式：通过机器人自身的运动、凝视和表情传意；利用机身上的屏幕、扬声器等设备解释；通过外部界面或研究人员说明机器人。动作线索适于表达注意方向和近期意图，语言及显示界面可以提供更详细的理由。该分类组织的是信息如何传达，不能直接据此判定哪一种方式最透明；综述也指出，过多信息可能使用户负担过重。[^conveyance]

测量可以同时关注主观感受与具体理解表现。例如，Dragan等人的运动实验让观察者在能够判断目标时停止视频，记录判断内容和所用时间；这不同于事后询问是否觉得行为容易理解。[^motion] 因而，“提供了解释”“用户认为自己理解了”和“用户正确预测了行动”分别需要对应证据。

量表研究也反映了这种区分。Angelopoulos等人于2024年发布的《Measuring Transparency in Intelligent Robots》预印本，通过题项生成、探索性因子分析和验证性因子分析开发机器人透明度量表TOROS，整个过程涉及1,223名参与者，最终形成26题及英语、德语、意大利语版本。三个因子分别涉及难以理解运行、目标与过程的程度，解释是否清楚有用，以及能否预判未来行为。作者强调，设计中操纵的维度与用户感知到的维度并不一一对应，并报告跨语言测量不变性尚不完整。[^toros]

## 在本站论文中的应用

[[Robot, Did You Read My Mind? Modelling Human Mental States to Facilitate Transparency and Mitigate False Beliefs in Human–Robot Collaboration]]把透明度用于研究机器人如何处理协作者不知道的环境变化。其[[心智理论]]模型同时考虑信念与欲望：信念指用户认为玩具在哪里，欲望指希望先处理哪件玩具；[[错误信念理解]]则要求识别用户的位置信念何时与实际布局不同。研究以可辨读性、可预测性和符合预期程度评价感知透明度，并比较不同交互条件。[^auto2][^hb-system]

### 心理状态推断怎样进入解释模块

HBToM中的透明行为由多个模块衔接产生。内部推断决定哪些信息与用户有关，规划模块组织行动，解释模块再将相关变化传达给用户。图1展示了感知、心理状态推断、行动与解释之间的循环。[^hb-system]

| 模块 | 输入、处理与输出 | 与透明度的具体关系 |
|---|---|---|
| 贝叶斯信念更新 | 根据机器人行动、用户可能获得的观察及先前信念，更新人的信念与欲望联合后验。 | 区分机器人掌握的实际状态与用户可能相信的状态，为解释内容提供依据。 |
| 偏好相关规划 | 用[[部分可观测马尔可夫决策过程]]表示位置和观察者信念；采用MAXQ[[分层强化学习]]组织收集、配送子任务，并以偏好相关奖励引导顺序。 | 使行动选择能够考虑用户想先处理什么；这一模块本身不等于面向用户的解释。 |
| 动态贝叶斯网络 | 表示世界、位置、观察、信念、欲望和行动的时间依赖，使用前向—后向算法联合推断心理状态。 | 将拾取、配送改变环境后的情况纳入后续推断，避免始终按初始布局解释用户指令。 |
| 解释与询问 | 根据所纳入的心理状态及错误信念情境选择预设脚本。 | 说明玩具位置已经变化；完整条件还询问继续拾取当前物品还是转往另一位置。 |

网络中的关键修改是行动会影响后续世界状态，因为机器人拿起和送达物品本身就会改变环境。论文还使用包含后续轨迹信息的全序列推断，但没有详述在线交互时未来序列如何获得。面向用户的语言是预设脚本，不能据此认定机器人会自动生成任意形式的推理解释。[^hb-system]

### 换位案例中的解释过程

任务是在Unity虚拟房间中整理球和泰迪熊。参与者先看到左侧泰迪熊、右侧球；随后雾遮住环境，两件玩具的位置被交换。用户仍可能按旧布局选择位置，使表面的“去右边”指令与实际想要的“先拿球”产生分离。[^hb-case]

模型演示的两条轨迹均设定用户偏好球，并误以为球在位置I₂，实际球已在I₁、泰迪熊在I₂。机器人到I₂发现泰迪熊后，说明换位并询问下一步。情境1中，用户要求转查I₁，模型据此更新其信念，机器人随后收取并送达球；情境2中，用户忽略解释，坚持收取I₂的物品，模型仍推断其保有错误信念，直到用户看到机器人实际拿的是泰迪熊。解释已经送出，并不保证用户立即接受信息。[^hb-case]

两条轨迹到最后一步，对两种物品偏好的后验都趋于接近。作者解释，此时只剩一件物品，无论原先偏好哪件，接下来都会收取、配送剩余物品，行动已难以区分原偏好。这些图展示的是选定轨迹上的模型推断，没有提供全体用户心理状态识别准确率或错误信念纠正率。[^hb-case]

### 四种条件与测量

四种条件都先询问左右偏好，也都解释行动；区别在于是否考虑信念、是否服从偏好，以及是否允许重新选择。[^hb-conditions]

| 条件 | 行动和解释 |
|---|---|
| C1：信念与欲望 | 按初始选择前往；发现换位后告知，并让用户重新选择当前物品或另一位置，随后遵从选择。 |
| C2：仅信念 | 告知换位，随后直接收取、配送当前位置物品，不追加选择。 |
| C3：仅欲望 | 按用户初始选择行动，说明正在按建议拾取，不告知换位。 |
| C4：两者均不考虑 | 前往未经用户选定的位置，只作一般拾取说明。 |

C3服从的是可能建立在错误信念上的初始选择，因此不保证取得用户真正想要的玩具。四条件同时改变了行动、解释内容和选择机会，无法把组间差异单独归因于某一个内部推断模块。[^hb-conditions]

研究最终分析110名参与者的在线随机组间数据，每人只接触一个条件。透明度三个问题均采用7点评分。作者以因子分析所得载荷0.815、0.852、0.828归一化为权重，构造综合分数：[^hb-measure]

$$
T=0.327L+0.341P+0.332E.
$$

其中L、P、E依次代表可辨读性、可预测性和符合预期程度，三个权重合计1。这是该研究的操作性测量，不是机器人透明度的通用定义，也不是TOROS的计分公式。因子载荷反映条目与共同因子的关联，不能解释为各维度对透明度的独立因果贡献。[^hb-measure]

### 结果及解释边界

作者报告，综合透明度上C1、C2分别高于C3、C4，C1与C2未显著不同。不过，第6.2节对三个配对重复列出相同的t值及自由度，却给出不同p值，精确统计结果存在报告疑点。感知透明度与感知心智理论评分的[[皮尔逊相关系数|皮尔逊相关系数]]为0.607，p<0.01；这一关联不能单独证明提高内部推断能力会导致透明度提升。[^hb-results]

透明度与[[信任]]也不能合并为同一结果。C1的透明度评分最高，而C2的绩效信任与道德信任评分最高；正文报告显著的信任配对仅为C2高于C4，p值分别为0.014和0.006。因此，“最透明的机器人获得最高信任”的假设未获确认。自定义透明度分数与多维信任量表MDMT v2中的透明度分量表仅呈较弱正相关（r=0.253，p<0.01），两套条目在联合因子分析中还分别聚为不同因子。[^hb-trust]

这些发现适用于短时、双物品的在线虚拟协作。作者指出，缺少实体机器人共在可能影响行为理解和信任评价；复杂偏好、复杂场景及现实环境验证仍属于未来工作。该研究支持继续考察结合用户信念的解释方式，但没有给出可直接外推到所有机器人、任务和用户群体的透明度增益。[^hb-limits]

## 参见

- [[Robot, Did You Read My Mind? Modelling Human Mental States to Facilitate Transparency and Mitigate False Beliefs in Human–Robot Collaboration]]
- [[心智理论]]
- [[错误信念理解]]
- [[分层强化学习]]
- [[部分可观测马尔可夫决策过程]]

## 参考文献

[^auto1]: Georgios Angelopoulos、Mehdi Hellou、Samuele Vinanzi、Alessandra Rossi、Silvia Rossi、Angelo Cangelosi（2025）。[Robot, Did You Read My Mind? Modelling Human Mental States to Facilitate Transparency and Mitigate False Beliefs in Human–Robot Collaboration](https://doi.org/10.1145/3737890)。PDF 第3页，1 Introduction。

[^auto2]: Georgios Angelopoulos、Mehdi Hellou、Samuele Vinanzi、Alessandra Rossi、Silvia Rossi、Angelo Cangelosi（2025）。[Robot, Did You Read My Mind? Modelling Human Mental States to Facilitate Transparency and Mitigate False Beliefs in Human–Robot Collaboration](https://doi.org/10.1145/3737890)。PDF 第17页，6.2 Transparency Ratings。

[^alonso]: Victoria Alonso、Paloma de la Puente（2018）。[System Transparency in Shared Autonomy: A Mini Review](https://www.frontiersin.org/journals/neurorobotics/articles/10.3389/fnbot.2018.00083/full)。《Frontiers in Neurorobotics》12，83。第3—4节，尤其第4节的三个透明度层次。

[^motion]: Anca D. Dragan、Kenton C. T. Lee、Siddhartha S. Srinivasa（2013）。[Legibility and Predictability of Robot Motion](https://publications.ri.cmu.edu/storage/publications/pub_files/2013/3/legiilitypredictabilityIEEE.pdf)。PDF物理第1—2页，第I—II节及图1；物理第5页，第V-B节关于目标判断内容与判断时间的测量。

[^conveyance]: Svenja Y. Schött、Rifat Mehreen Amin、Andreas Butz（2023）。[A Literature Survey of How to Convey Transparency in Co-Located Human–Robot Interaction](https://www.mdpi.com/2414-4088/7/3/25)。《Multimodal Technologies and Interaction》7（3），25。第1节、第4.3节及第5节，信息负担、传达模态和整合程度分类。

[^toros]: Georgios Angelopoulos、Dimitri Lacroix、Ricarda Wullenkord、Alessandra Rossi、Silvia Rossi、Friederike Eyssel（2024）。[Measuring Transparency in Intelligent Robots](https://arxiv.org/pdf/2408.16865)。arXiv:2408.16865v1，2024年8月29日。PDF物理第1页摘要、第3—5页量表开发，第12—13页Discussion。本文采用此次实际查阅的预印本版本。

[^hb-system]: Angelopoulos等（2025），[原论文](https://doi.org/10.1145/3737890)，PDF物理第2—3、6—10页，第1节、第3—3.3节、图1—2及式（1）—（7）。原论文页码均按用户所给29页版本的物理页计。

[^hb-case]: [原论文](https://doi.org/10.1145/3737890)，PDF物理第10—12页，第3.4节、图3—4；物理第15—19页，第6.1节、图6—11。用户忽略解释与末步偏好趋近的说明见物理第16页。

[^hb-conditions]: [原论文](https://doi.org/10.1145/3737890)，PDF物理第11—13页，第4节、第5.1节。条件定义采用第4节的操作说明。

[^hb-measure]: [原论文](https://doi.org/10.1145/3737890)，PDF物理第13—14页，第5.1—5.2节；物理第17、19页，第6.2节、式（8）。

[^hb-results]: [原论文](https://doi.org/10.1145/3737890)，PDF物理第19页，第6.2节的综合透明度比较；物理第21页图13；物理第23页，第6.3节相关分析；物理第25页，第7节。第19页重复报告t(57)=4.547，却分别附p<0.001、p=0.008和p=0.002，本文未推测其正确值。

[^hb-trust]: [原论文](https://doi.org/10.1145/3737890)，PDF物理第24页，第6.5节、图18；物理第25页，第7节关于第三项假设的讨论。

[^hb-limits]: [原论文](https://doi.org/10.1145/3737890)，PDF物理第25—26页，第7.1节及第8节。
