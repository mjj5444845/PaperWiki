---
id: C4af74cbcb08b
title: 模型对齐
aliases:
- alignment
type: 概念
field: 自然语言处理与大语言模型评估
created: '2026-12-03'
updated: '2026-12-03'
---

模型对齐（alignment）是使模型行为符合选定的人类意图、偏好或规范的目标与方法集合。在[[大语言模型]]开发中，它常通过示范学习、[[偏好优化|偏好优化]]和[[强化学习|强化学习]]改变预训练模型的回答分布，以改善指令遵循、安全性或任务表现。不同方法使用的反馈、目标与适用范围并不相同；“对齐模型”通常指采用某种训练流程的版本，并不表示它已经符合所有人的价值或在所有场景下可靠。[^auto1][^rlhf]

## 从文本预测到行为目标

预训练主要学习什么文本在上下文中可能出现，而用户可能要求模型按指定格式回答、承认不知道，或避免某些行为。这些目标需要另外提供信号。Ouyang等人的InstructGPT研究将示范答案与人类比较判断用于[[后训练|后训练]]，说明较高的续写能力与较符合用户意图的回答不是同一个优化目标。这里的对齐针对具体提示分布和反馈群体，评价结果也应保留相应范围。[^rlhf]

对齐改变的是生成过程的概率分配，而不只是给固定答案加一层措辞。相同提示下，某些回答会变得更容易生成，另一些会变得更少出现。因此，评价既可以问某个回答是否正确，也可以问多次生成是否保留了任务所需的覆盖率、差异或随机性。[[Base Models Beat Aligned Models at Randomness and Creativity]]正是从后一类问题检验后训练版本。[^auto2]

## 常见方法怎样工作

### 示范学习与人类反馈强化学习

[[监督微调|监督微调]]（supervised fine-tuning，SFT）的输入是提示及其示范答案。模型学习在该提示下提高示范文本的生成概率，使预训练形成的续写分布转向任务要求。示范能够教会回答格式与行为，但不直接提供所有替代答案之间的相对评价。[^rlhf]

典型人类反馈强化学习（RLHF）在SFT之后增加两个环节：先让标注者比较同一提示的不同回答，训练[[奖励模型|奖励模型]]预测偏好；再让[[语言模型|语言模型]]生成回答，以奖励模型给出的分数更新策略。Ouyang等人的流程使用近端策略优化（PPO）完成后一步。训练后的输出是新的语言模型策略，奖励模型则是训练中提供分数的独立构件。[^rlhf]

常见目标可概括为提高预期奖励，同时惩罚新策略偏离参考策略。将提示上的平均显式写出，可表示为：

$$J(π)=E_{x∼ρ}\left[E_{y∼π(·\mid x)}[r(x,y)]-βD_{KL}\bigl(π(·\mid x)\|π_{ref}(·\mid x)\bigr)\right].$$

其中，$x$是提示，$ρ$是训练提示分布，$y$是回答，$r$是奖励分数，$π$是正在优化的回答分布，$π_{ref}$是参考分布，$β>0$控制偏离惩罚。内层期望对回答取平均，外层期望同时对奖励和KL项按提示取平均。KL项约束训练不要只追逐高分而任意改变分布；它并不能自动保证反馈正确、偏好具有代表性或任务需要的多样性完整保留。[^dpo]

### 直接偏好优化与可验证奖励

[[直接偏好优化|直接偏好优化]]（Direct Preference Optimization，DPO）同样使用较好、较差回答的比较，但利用奖励与最优策略之间的解析关系，把训练写成直接作用于语言模型的分类损失。其更新提高较好回答相对于参考模型的概率，并降低较差回答的相对概率；它不需要先拟合独立奖励模型再运行在线强化学习循环。DPO仍依赖比较数据所表达的目标，不能理解为免除了偏好选择。[^dpo]

Tülu 3把SFT、DPO和[[可验证奖励强化学习|可验证奖励强化学习]]（RLVR）组织为多阶段流程。RLVR针对具有程序可检查结果的任务：模型生成候选，验证函数检查答案或指令约束，正确时给奖励，否则不给，再用PPO更新。它以验证函数替代学习得到的奖励评分，适用于可检查的结果；诗歌是否原创等开放判断则没有在该流程中被自动解决。[^tulu]

## 一个分布目标的例子

West与Potts要求模型均匀生成0至10的整数。对于这个目标，7和8都合法，而且长期概率应相同；若训练反馈持续略微偏爱7，提高该答案概率便可能改善奖励，却损害均匀分布。论文查询的Tulu奖励模型对7打5.29分、对8打5.28分，展示了微小分数差异的可能作用。作者没有通过改变奖励并重新训练证明其因果影响，且现实训练还有参考策略约束，不能据此推断所有对齐方法都会只输出7。[^reward]

这一区分也适用于偏好与原创性。回答更悦人、较常受到选择，不等于它在创意任务中最有新意。需要何种分布，必须由应用目标决定；偏好、有效性、多样性和安全性应分别获得证据。[^paper-poetry]

## 在本站论文中的应用

在《Base Models Beat Aligned Models at Randomness and Creativity》中，对齐是版本比较的主要变量。研究用单整数频率与序列重复结构检查分布变化，用知晓近似行动概率的贪心对手检查策略是否容易被利用，再把诗歌原创性、悦人性与总体偏好分开评价。其结果限定于受测配方与任务，也没有把现成版本比较当作完全控制训练数据的因果消融。[^auto2][^paper-method]

在[[How Do We Research Human-Robot Interaction in the Age of Large Language Models? A Systematic Review]]的“感知—交互—对齐”框架中，对齐的范围更宽：长期个性化利用用户反馈调整行为，情节记忆保留共同经历，修复机制分别处理任务执行、社会互动与伦理规范。这里是互动生命周期中的反馈维度，可涉及参数调整、检索与规则约束，不能整体等同于某一种语言模型后训练算法。[^hri]

[[Chunky Post-Training: Data Driven Failures of Generalization]]把对齐目标的适用边界具体化为行为误用问题：反迎合数据原本教授模型反驳错误前提，却可能使模型连相同问法的真实前提也否定。其SURF模块搜索这类不当反驳或拒绝，TURF模块提出相关训练特征，再以数据消融检验局部关联。实验中，增加正确接受真事实的样本或减少特定反驳样本，降低了错误反驳，而正确拒绝假事实仍超过90%；这说明应同时检查行为是否出现及其使用条件。[^chunky]

该论文还比较Tülu 3的SFT、DPO和最终RLVR检查点，发现不同输入特征引起的行为变化可以增强，也可以减弱。它主要追查SFT数据，消融未包含完整RL管线，因此不能据此断言偏好优化普遍修复或普遍恶化所有对齐边界。[^chunky-stages]

## 多样性与适用边界

Kirk等人的摘要生成实验观察到，RLHF相对SFT降低了部分同输入多样性指标。另一方面，Shypula等人先过滤不合格输出，再按语义区分等价内容，发现偏好训练可以因提高有效答案比例而增加有效语义多样性。这些研究说明，“对齐是否降低多样性”取决于指标考察表面形式、内容差异还是合格输出集合。[^kirk][^effective]

后续Verbalized Sampling要求模型列出多个候选及概率，通过把提示对象从单个回答改为回答分布，扩大可生成的候选集合。该研究在创意写作等任务中报告多样性改善，显示分布收窄可以在部分任务中于推理阶段缓解。此类结果并不保证概率已经校准，也不能代替目标场景下的安全、随机性或质量验证。[^vs]

## 参见

- [[Base Models Beat Aligned Models at Randomness and Creativity]]
- [[大语言模型]]
- [[随机数生成]]
- [[混合策略]]
- [[How Do We Research Human-Robot Interaction in the Age of Large Language Models? A Systematic Review]]
- [[Chunky Post-Training: Data Driven Failures of Generalization]]

## 参考文献

[^auto1]: Peter West、Christopher Potts（2025）。[Base Models Beat Aligned Models at Randomness and Creativity](https://arxiv.org/abs/2505.00047v2)，PDF物理第1页，Abstract。
[^auto2]: 同上，PDF物理第1—2页，§1、图1。
[^reward]: 同上，PDF物理第18、20页，附录A.3.1、表7。
[^paper-poetry]: 同上，PDF物理第8—9页，§4.1—4.2。
[^paper-method]: 同上，PDF物理第2—7、17页，§2—3、附录A.2。
[^rlhf]: Long Ouyang等（2022）。[Training language models to follow instructions with human feedback](https://proceedings.neurips.cc/paper_files/paper/2022/file/b1efde53be364a73914f58805a001731-Paper-Conference.pdf)，摘要、§3.1，PDF物理第1、5页。
[^dpo]: Rafael Rafailov等。[Direct Preference Optimization: Your Language Model is Secretly a Reward Model](https://arxiv.org/html/2305.18290v3)，§3—4、式3—7及DPO outline。本文目标函数将式3中对提示的平均显式作用于奖励与KL两项。
[^tulu]: Nathan Lambert等。[Tülu 3: Pushing Frontiers in Open Language Model Post-Training](https://arxiv.org/html/2411.15124v4)，§4—6、图18。
[^hri]: Yufeng Wang等（2026）。[How Do We Research Human-Robot Interaction in the Age of Large Language Models? A Systematic Review](https://arxiv.org/html/2602.15063v1)，§4.3.1—4.3.2。此处使用可访问预印本核对术语范围。
[^kirk]: Robert Kirk等（2024）。[Understanding the Effects of RLHF on LLM Generalisation and Diversity](https://proceedings.iclr.cc/paper_files/paper/2024/file/5a68d05006d5b05dd9463dd9c0219db0-Paper-Conference.pdf)，§6.2，PDF物理第8页。
[^effective]: Alexander Shypula等（2025）。[Evaluating the Diversity and Quality of LLM Generated Content](https://arxiv.org/html/2504.12522v1)，§3、§5.1。
[^vs]: Jiayi Zhang等（2025）。[Verbalized Sampling: How to Mitigate Mode Collapse and Unlock LLM Diversity](https://arxiv.org/html/2510.01171v3)，§4—5。所引用版本为v3；外部来源于2026年12月3日查阅。
[^chunky]: Seoirse Murray等（2026）。[Chunky Post-Training: Data Driven Failures of Generalization](https://arxiv.org/abs/2602.05910v1)，PDF物理第3—6、8页，§3.1、§4.1、§4.4.1、图10。
[^chunky-stages]: 同上，PDF物理第9、18页，§5.1、附录B.2、图22。
