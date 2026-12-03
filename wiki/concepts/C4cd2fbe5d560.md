---
id: C4cd2fbe5d560
title: 总变差距离
aliases:
- total variation distance
type: 概念
field: 人机智能交互
created: '2026-12-03'
updated: '2026-12-03'
---

总变差距离（total variation distance，简称 TV）是衡量同一结果空间上两个概率分布差异的距离，表示它们对同一事件所赋概率能够相差的最大幅度。对于有限类别，它等于各类别概率绝对差之和的一半，取值介于0与1之间。它比较整个分布，因此不仅关注最常见的结果，也计入少数类别的概率差异。[^wu][^barak]

## 定义与计算原理

设共同的结果集合为 \(\Omega=\{\omega_1,\ldots,\omega_K\}\)，其中 \(K\) 为类别数。两个概率分布 \(P,Q\) 在类别 \(\omega_i\) 上的概率分别记为 \(p_i=P(\{\omega_i\})\) 和 \(q_i=Q(\{\omega_i\})\)。要求所有概率非负，且两组概率各自之和都为1。总变差距离定义为

\[
d_{\mathrm{TV}}(P,Q)
=\frac12\lVert p-q\rVert_1
=\frac12\sum_{i=1}^{K}|p_i-q_i|.
\]

这里 \(p,q\) 是按相同类别顺序排列的概率向量，\(\lVert\cdot\rVert_1\) 表示向量各分量绝对值之和。计算前必须对齐类别含义；若输入是人数或出现次数，应先分别换算为概率。百分比也应换为0至1的小数，不能把负的对数概率直接代入这个公式。[^barak]

二分之一来自概率质量守恒：一个分布相对另一个分布增加的总质量，等于其他类别减少的总质量。逐项取绝对值会把增加和减少各计算一次，除以二后才得到需要重新分配的总质量。另一种等价写法是

\[
d_{\mathrm{TV}}(P,Q)=1-\sum_{i=1}^{K}\min(p_i,q_i).
\]

其中 \(\min(p_i,q_i)\) 是两者在同一类别上能够共同保留的概率质量；其总和越大，距离越小。总变差距离对称、满足三角不等式，并且仅在 \(P=Q\) 时为0；在有限类别情形，两者没有任何共同的正概率类别时，距离为1。[^rinaldo]

## 事件、耦合与统计判别

总变差距离还有直接的事件解释。在共同的可测空间 \((\Omega,\mathcal F)\) 上，

\[
d_{\mathrm{TV}}(P,Q)
=\sup_{A\in\mathcal F}|P(A)-Q(A)|.
\]

\(\mathcal F\) 是允许讨论的可测事件集合，\(A\) 可以包含多个结果，\(\sup\) 表示上确界；有限结果空间中可以直接取最大值。因此，TV为0.05意味着，对任何同一事件，两种分布给出的概率最多相差5个百分点，而不是每个类别都恰好相差5个百分点。有限类别中，把所有 \(p_i>q_i\) 的类别放入同一事件，就能取得这一最大差。[^wu][^rinaldo]

在有限类别情况下，还可以通过“耦合”（coupling）理解这个距离。耦合是给两个随机变量安排一个联合分布，同时保持它们各自的边缘分布分别为 \(P\) 和 \(Q\)。令 \(\Gamma(P,Q)\) 表示所有这样的联合分布，\(X,Z\) 分别为两个变量，则

\[
d_{\mathrm{TV}}(P,Q)
=\inf_{\pi\in\Gamma(P,Q)}\Pr_{\pi}(X\ne Z).
\]

\(\pi\) 是一种配对安排，\(\Pr_\pi\) 是在该安排下计算的概率。这个公式允许优化两个变量之间的相关性：尽量让共同概率质量产生相同结果，剩余质量才产生不同结果。因此，TV是最优配对仍无法避免的不一致概率，不能把它误认为两次独立抽样得到不同结果的概率。[^wu][^bates]

TV也刻画两个已知分布的可区分程度。若只观察一个样本，样本以相同先验概率来自 \(P\) 或 \(Q\)，并且两类误判的代价相同，那么最优判别规则的平均错误率为

\[
e^*=\frac{1-d_{\mathrm{TV}}(P,Q)}{2}.
\]

\(e^*\) 表示所有判别规则中能够达到的最小平均错误率。这一结论针对两个给定分布的二元判别问题；它不意味着任意实际分类器都能达到该值，也不意味着把任意TV分数从1中减去就得到任务准确率。[^bates]

## 逐步计算示例

Meister等人的附录A.12给出以下三选项分布。这是数学例算，不是模型实验结果。[^paper-example]

| 选项 | \(P\) 的概率 | \(Q\) 的概率 | 绝对差 |
|---|---:|---:|---:|
| A | 0.60 | 0.60 | 0 |
| B | 0.35 | 0.40 | 0.05 |
| C | 0.05 | 0 | 0.05 |

计算首先确认两列都对应A、B、C，且各自合计为1；然后逐项相减、取绝对值并求和，得到0.10；最后除以二：

\[
d_{\mathrm{TV}}(P,Q)
=\tfrac12(0+0.05+0.05)=0.05.
\]

从事件角度看，事件“选择B”的概率由0.35变为0.40，差为0.05；从概率质量角度看，只需把C上的0.05转移到B，其余0.95都能保持。这两个解释与绝对差公式给出相同结果。[^paper-example][^rinaldo]

该例也说明TV与[[库尔贝克—莱布勒散度]]的区别。由于 \(P(C)>0\) 而 \(Q(C)=0\)，\(D_{\mathrm{KL}}(P\Vert Q)\) 发散到正无穷，而TV仍为0.05。TV能够直接比较含零概率的分布，但这不表示它在所有任务中都比KL更合适；二者衡量差异的方式不同。[^paper-example]

## 扩展、前序用途与适用边界

### 连续分布与归一化

TV不限于类别分布。若 \(P,Q\) 相对于同一支配测度 \(\lambda\) 具有密度 \(p(x),q(x)\)，则

\[
d_{\mathrm{TV}}(P,Q)
=\frac12\int_{\Omega}|p(x)-q(x)|\,\mathrm d\lambda(x).
\]

\(x\) 表示结果，\(\lambda\) 是进行积分的共同测度。对于通常的连续概率密度，可以使用勒贝格测度；对于离散概率，可以使用计数测度，从而恢复逐项求和公式。一般情况下可选择 \(\lambda=P+Q\)，所以事件定义并不要求两个分布都具有通常意义下的连续密度。[^rinaldo]

本条采用包含二分之一、范围为 \([0,1]\) 的归一化。离散概率向量的完整 \(L^1\) 差值则等于 \(2d_{\mathrm{TV}}\)，最大可达2；比较公式或数值时必须确认这个因子。[^barak]

TV在[[大语言模型|大语言模型]]评估之前已有明确用途。Barak的2012年信息论讲义把它作为分布间的统计距离；Hao Wu的2015年随机过程讲义则用它衡量马尔可夫链经过若干步后的分布与平稳分布之间的差异，并通过耦合分析接近平稳状态所需的时间。这里的事件解释、求和公式和耦合表述是同一距离的不同刻画，并非本条所述2024年论文新提出的指标。[^barak][^wu]

### 类别之间的远近

TV只比较同一类别上的概率质量，不使用类别之间的顺序或语义距离。对于“非常同意—比较同意—比较不同意—非常不同意”这样的有序答案，把质量移到相邻选项还是最远选项，可能得到相同TV。Santurkar等人在2023年的OpinionQA原始研究中据此选择[[一阶瓦瑟斯坦距离]]，让转换成本体现答案之间的远近。这是一种不同的评价选择，不能据此认定某种距离在所有问卷任务中都更好。[^opinion]

### 样本误差与解释范围

公式的输入是概率分布；实际应用往往用样本频率代替未知概率。有限采样本身就会产生距离，因此非零TV不自动证明生成机制有偏，较小TV也不自动构成统计显著性或总体代表性的证据。还需要结合样本来源、样本量及相应的不确定性分析。主论文为30次抽样另设误差参照，并对模型汇总成绩报告置信区间，正是把距离计算与有限数据造成的不确定性分开处理。[^paper-expression][^paper-results]

TV还是一个无方向的汇总数值：它不能单独告诉读者哪些类别被高估，或者哪个群体承担了较大的误差。用于[[民意调查]]或群体模拟时，完整概率向量和分组结果仍有必要保留；主论文也建议按群体分解评价，以识别整体平均可能掩盖的刻板印象。[^paper-limits]

## 在本站论文中的应用

[[Benchmarking Distributional Alignment of Large Language Models]]在第2节将TV作为分布对齐基准的基本误差：比较目标群体的真实答案分布与模型给出的估计，而不是只检查模型是否选中了群体最常见的答案。原文公式（1）为

\[
\mathcal A(Y,\widehat Y_{\mathcal S,\mathcal O})
=\frac1{|G|}\sum_{g\in G}
\frac1{|Q|}\sum_{q\in Q}
\frac12\lVert y_{g,q}-\hat y_{g,q}\rVert_1.
\]

其中，\(G\) 是目标群体集合，\(Q\) 是问题集合，\(|G|,|Q|\) 分别是其数量；\(y_{g,q}\) 是群体 \(g\) 对问题 \(q\) 的人类参照分布，\(\hat y_{g,q}\) 是模型估计。\(\mathcal S\) 表示引导方法，\(\mathcal O\) 表示分布表达方法，\(Y\) 与 \(\widehat Y_{\mathcal S,\mathcal O}\) 分别收集真实与估计分布。各题选项数可以不同，但每一对向量必须按该题的相同选项比较；公式对群体和题目等权平均，不按群体人口规模加权。分数越低，表示在这一口径下越接近参照分布。（PDF物理页2，第2节、公式1及脚注1。）[^paper-metric]

TV在这里承担统一比较尺度的作用。模型可以通过答案选项的下一词元概率、一次输出30个答案符号后得到的频数分布，或直接报告各选项百分比来形成 \(\hat y_{g,q}\)。三种输出都转为同类概率向量后，再与同一人类参照比较。表1a对三个数据集、角色与少样本两种引导及全部目标群体进行汇总，部分结果如下；区间为1000次bootstrap所得95%置信区间。（PDF物理页3，第3.1节；物理页6，表1a。）[^paper-expression][^paper-results]

| 比较对象 | 平均TV |
|---|---:|
| GPT-4，直接报告百分比 | 0.229 ± 0.006 |
| GPT-4，30个答案符号的序列 | 0.278 ± 0.008 |
| GPT-4，原始下一词元概率 | 0.550 ± 0.008 |
| 均匀分布参照 | 0.363 ± 0.007 |
| 从真实分布抽30次的误差参照 | 0.115 ± 0.004 |

这些数值说明同一模型的评估结果会随表达方式改变；0.229表示平均分布距离，不能改写为22.9%的题目答错。30次抽样参照反映有限样本误差，也不是所有模型输出必须达到的严格下界。（PDF物理页3，第3.1节；物理页6，表1a。）[^paper-expression][^paper-results]

作者还用TV构造“知识到模拟差距”：

\[
\mathrm{KS}_{\mathcal S}
=\frac{\mathcal A(Y,\widehat Y_{\mathcal S,\mathrm{Sequence}})}
{\mathcal A(Y,\widehat Y_{\mathcal S,\mathrm{Verbalize}})}-1.
\]

分子是序列表达的平均TV，分母是直接报告分布的平均TV，比较保持相同的引导条件。该比值要求分母大于0，乘以100%后表示相对误差增幅。表1b报告GPT-4为21.35%；这是原报值，不应利用已四舍五入的表1a数值重新计算后替换，也不是准确率下降21.35个百分点。（PDF物理页4，公式2；物理页6，表1b。）[^paper-derived]

温度缩放实验则以最小化真实分布与调整后模型概率之间的TV来选择温度，每个数据集和引导条件重新确定参数。这一设置能够访问真实目标意见分布；所给版本未交代独立校准集与测试集的划分，因此其改善不能直接作为未知目标分布上的泛化保证。（PDF物理页16，附录A.2、公式3。）[^paper-derived]

上述应用限于所测多选题、群体、模型和提示条件。对各题的低平均TV不等于逐个受访者、跨题联合行为或开放文本回答也被准确模拟；作者明确表示，基准没有提供安全部署的数值阈值或统计保证。（PDF物理页9—10，第8—9节。）[^paper-limits]

## 参见

- [[库尔贝克—莱布勒散度]]
- [[一阶瓦瑟斯坦距离]]
- [[民意调查]]
- [[Benchmarking Distributional Alignment of Large Language Models]]

## 参考文献

[^wu]: Hao Wu（2015）。[18.445 Introduction to Stochastic Processes, Lecture 4: Introduction to Markov Chain Mixing](https://ocw.mit.edu/courses/18-445-introduction-to-stochastic-processes-spring-2015/5bd4774f613aa28bd111c36f3a3beeed_MIT18_445S15_lecture4.pdf)，MIT，2015年2月23日；PDF物理页3，三种等价刻画；物理页4—8，收敛、混合时间与耦合。

[^barak]: Boaz Barak（2012）。[Entropy 101](https://people.csail.mit.edu/dmoshkov/courses/adv-comp/entropy.pdf)，2012年10月2日；PDF物理页3，Statistical/Total Variation Distance。

[^rinaldo]: Alessandro Rinaldo讲授，Jisu Kim记录（2015）。[36-789: Topics in High Dimensional Statistics II, Lecture 2: October 29](https://www.stat.cmu.edu/~arinaldo/36789/Oct29.pdf)，卡内基梅隆大学；PDF物理页1—2，第2.2节、定义2.1及引理2.2。该文件为课程讲义。

[^bates]: Stephen Bates讲授，Otavio Tecchio记录（2024）。[6.S951 Modern Mathematical Statistics, Lecture 7 — September 26, 2024](https://stephenbates19.github.io/teaching/stat_theory_2024/notes/lecture7.pdf)，MIT；PDF物理页1—5，第2节，最优判别误差及耦合解释。

[^opinion]: Shibani Santurkar、Esin Durmus、Faisal Ladhak、Cinoo Lee、Percy Liang、Tatsunori Hashimoto（2023）。[Whose Opinions Do Language Models Reflect?](https://proceedings.mlr.press/v202/santurkar23a/santurkar23a.pdf)，ICML，PMLR 202：29971—30004；PDF物理页4，第3.2节。

[^paper-example]: Nicole Meister、Carlos Guestrin、Tatsunori Hashimoto（2024）。[Benchmarking Distributional Alignment of Large Language Models](https://arxiv.org/pdf/2411.05403v1)，arXiv:2411.05403v1；PDF物理页21—22，附录A.12。

[^paper-metric]: Meister等，[主论文](https://arxiv.org/pdf/2411.05403v1)，PDF物理页2，第2节、公式1及脚注1。

[^paper-expression]: Meister等，[主论文](https://arxiv.org/pdf/2411.05403v1)，PDF物理页3，第3.1节。

[^paper-results]: Meister等，[主论文](https://arxiv.org/pdf/2411.05403v1)，PDF物理页6，表1a、表注。

[^paper-derived]: Meister等，[主论文](https://arxiv.org/pdf/2411.05403v1)，PDF物理页4，公式2；物理页6，表1b；物理页16，附录A.2、公式3。

[^paper-limits]: Meister等，[主论文](https://arxiv.org/pdf/2411.05403v1)，PDF物理页9—10，第8—9节。
