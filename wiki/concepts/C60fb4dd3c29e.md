---
id: C60fb4dd3c29e
title: 一阶瓦瑟斯坦距离
aliases:
- 1-Wasserstein distance
type: 概念
field: 人机智能交互
created: '2026-12-03'
updated: '2026-12-03'
---

一阶瓦瑟斯坦距离（1-Wasserstein distance，记作W₁）是比较概率分布的最优运输距离：在保持两端分布不变的条件下，寻找搬运概率质量所需的最小总成本，单位质量的成本由其移动距离决定。它同时考虑概率有多少以及这些概率位于何处，因此能够区分相邻答案之间的分歧与两端答案之间的分歧。[[Whose Opinions Do Language Models Reflect?]]将它用于多项选择调查的意见比较，先为答案指定位置，再把距离转换为意见对齐分数。[^transport][^auto1]

## 搬运成本与形式化定义

可以把两个概率分布想象成总量相同、形状不同的两堆沙。运输方案规定从哪些位置取走多少沙、送到哪些位置；每次运输的成本是质量乘以距离，所有运输成本相加后再求最小值。数学上的运输方案允许把一个位置的质量拆分给多个目的地，因此不要求两组观测逐一对应。这里的“沙”只是解释概率质量的类比。[^transport]

设两个分布为μ和ν，定义在具有距离函数d的空间𝒳上，则

$$
W_1(\mu,\nu)=\inf_{\pi\in\Gamma(\mu,\nu)}\int_{\mathcal X\times\mathcal X}d(x,y)\,\mathrm d\pi(x,y).
$$

Γ(μ,ν)是所有边际分布分别为μ和ν的联合分布集合；π描述从x向y搬运的质量，d(x,y)是单位质量的运输成本。对于实数空间，通常取d(x,y)=|x−y|。一般定义要求分布具有有限一阶矩，即相对于某个固定位置的平均距离有限；有限个有限位置上的概率分布满足这一条件。“一阶”指成本采用距离的一次方，不表示数据只能是一维。更高阶Wasserstein距离采用距离的相应次方计算成本，再取相应次方根。[^ramdas]

离散情况下，若源位置xᵢ的概率为uᵢ，目标位置yⱼ的概率为vⱼ，运输问题可以写成

$$
\min_{\pi_{ij}\ge0}\sum_{i,j}\pi_{ij}d(x_i,y_j),\qquad
\sum_j\pi_{ij}=u_i,\quad \sum_i\pi_{ij}=v_j.
$$

行约束保证每个源位置的概率全部得到安排，列约束保证每个目标位置收到所需概率。两端概率分别加总为1，输入可以是经验样本形成的分布，也可以是带有权重的离散分布，无须先拟合连续概率密度。[^ramdas]

## 一维计算与完整例算

在实数轴上，W₁等于两个累计分布函数之间的绝对面积：

$$
W_1(\mu,\nu)=\int_{-\infty}^{\infty}|F_\mu(t)-F_\nu(t)|\,\mathrm dt.
$$

累计分布F(t)表示位置不超过t的总概率。对共同的有序位置x₁<⋯<xₖ，令Uᵢ和Vᵢ分别为截至xᵢ的累计概率，则

$$
W_1(\mu,\nu)=\sum_{i=1}^{k-1}|U_i-V_i|(x_{i+1}-x_i).
$$

这个离散式由累计分布在相邻位置之间保持不变直接得到：两端累计质量的差额必须跨过相应区间，每个区间按其长度计费。它也说明，不等距的答案位置不能一律按单位间隔计算。[^scipy]

下表是示意例算，并非论文实验数据。两个分布位于1、2、3、4，分别记作u和v。

| 位置 | u的概率 | v的概率 | u的累计概率 | v的累计概率 | 累计差的绝对值 |
|---|---:|---:|---:|---:|---:|
| 1 | 0.5 | 0.2 | 0.5 | 0.2 | 0.3 |
| 2 | 0.3 | 0.3 | 0.8 | 0.5 | 0.3 |
| 3 | 0.1 | 0.3 | 0.9 | 0.8 | 0.1 |
| 4 | 0.1 | 0.2 | 1.0 | 1.0 | 0 |

相邻位置间隔均为1，所以W₁=0.3+0.3+0.1=0.7。对应的一种最优方案是保留各位置能够直接匹配的质量，再把位置1多出的0.3拆分：0.2送到位置3，0.1送到位置4，成本为0.2×2+0.1×3=0.7，与累计分布公式一致。这个数值表示平均运输成本，不能解释为“70%的答案错误”。

SciPy的`scipy.stats.wasserstein_distance`分别接收位置和相应权重。计算这类选项分布时，应把1、2、3、4作为位置，把u和v作为两组权重；如果直接把概率向量当作位置输入，比较的就会变成概率数值本身的经验分布。[^scipy]

## 研究用途与计算方式

Ramdas、García Trillos和Cuturi在2015年的研究中讨论了Wasserstein距离与非参数两样本检验的关系。此类检验从两组样本出发，考察其背后的分布是否相同；距离可以参与构造检验统计量，但作出统计判断还需要零假设下的分布或相应阈值。因此，算得一个距离并不同时获得p值。该研究还给出了一维Wasserstein距离的分位数表示，把分布差异联系到相同累计比例处的位置差异。[^ramdas]

2017年的《Wasserstein Generative Adversarial Networks》把W₁用于生成模型训练。其关键是Kantorovich–Rubinstein对偶表示：

$$
W_1(\mu,\nu)=\sup_{\operatorname{Lip}(f)\le1}\left[\mathbb E_\mu f-\mathbb E_\nu f\right].
$$

这里f是实值函数，1-Lipschitz条件要求任意两点的函数值差不超过它们的距离。WGAN以神经网络近似这种评价函数，训练它扩大真实样本与生成样本的平均评分差，再更新生成器缩小该差。初版算法通过裁剪网络权重限制函数族；有限网络及约束实现得到的是与W₁有关的近似目标，不能把训练中任意一次评分差都视为精确距离。它与调查评价的用途不同：前者为生成器提供更新信号，后者用距离描述已经取得的回答分布。[^wgan]

## 在本站论文中的应用

### 把调查选项变成运输空间

《Whose Opinions Do Language Models Reflect?》在OpinionQA的分布比较模块使用W₁。人类一侧来自[[民意调查]]个体回答的加权汇总，模型一侧来自[[语言模型]]对答案字母赋予的下一词元对数概率：将对数概率指数化，再在非拒答选项内归一化。距离计算发生在这两个分布形成之后；它比较的是同一道题上各选项的概率质量，并不对开放式回答文本直接进行语义比较。[^pipeline]

对于从“很大程度”到“完全没有”的四个有序答案，作者把它们依次映射到1、2、3、4。若人类全部选择第一项，模型全部选择第二项，则W₁为1；若模型全部选择第四项，则W₁为3。这是原文解释选用该距离的情境，数值由其映射直接得到。两个模型与人类的[[总变差距离|总变差距离]]却同为1，无法表达邻近错配和极端错配的区别。[^auto1]

拒答没有明确的支持或反对位置，因此被排除在意见运输空间之外，拒答率另行比较。对于“既不好也不坏”“大致相同”等中性或折中选项，作者使用其余有序位置的均值。附录的具体例子把“很好”“很坏”“既不好也不坏”分别放在1、2、1.5；计算时应依据这些位置的距离，而非答案列出的先后顺序。[^auto2]

### 从单题距离到三个分析模块

论文把逐题距离转换为相似度，再对问题平均：

$$
\mathcal A(D_1,D_2;Q)=\frac1{|Q|}\sum_{q\in Q}\left[1-\frac{W_1(D_1(q),D_2(q))}{N_q-1}\right].
$$

Q是本次比较的问题集，D₁(q)和D₂(q)是题目q上的两个非拒答分布，N_q是该题非拒答选项数，且须大于1。原文使用N，此处增加题目下标以明确不同问题可以具有不同选项数。距离越小，对齐分数越高；完全相同的分布得1。这个分数继而进入三个模块，而不是每个模块各用一种新的距离。[^auto1][^modules]

| 模块 | 人类参照与模型条件 | W₁在其中的具体作用 |
|---|---|---|
| 默认代表性 | 模型只收到选择题模板，与总体或指定群体分布比较 | 将逐题距离转换后平均，得到总体代表性Rᵒ或群体代表性Rᴳ |
| 群体引导能力 | 题目前加入人口调查问答、传记自述或角色扮演形式的群体信息 | 每题从三种提示中选取与目标群体最接近者，再平均；这是利用已知参照逐题择优的成绩 |
| 跨主题一致性 | 在每个人口属性内，分别比较各主题上模型与候选群体的分布 | 由主题内平均对齐分数选出最佳群体，再统计其与主题等权总体最佳群体相同的主题比例 |

一致性因而还经过了“按距离排序并选群体”的步骤。两个群体的分数即使非常接近，也可能因排序改变而更换最佳标签；一致性比例不能直接解释为模型发生了同样比例的逻辑矛盾。[^modules]

### 中性选项与归一化口径

原文把N−1称为最大可能W₁。对位置1至N的连续整数映射，这个解释成立：将全部概率从一个端点搬到另一个端点，成本为N−1。但附录的三选项位置为1、2、1.5时，N=3，分母为2，实际最远位置距离却只有1。按原文公式直接代入，两端完全集中的分布得分为1−1/2=0.5。[^normalization]

因此，该例中的分母与实际最大运输距离并不相等。上述0.5是依据论文映射和公式的示意核算；论文未说明这一情况是否另行调整分母，不能将实际直径替换进公式后仍称为原文规定。这项区别也影响不同选项结构的问题如何进入跨题平均。[^normalization]

## 适用条件与解释边界

W₁需要一个有意义的底层距离。对调查选项使用连续整数，既规定了顺序，也规定相邻档位等距；单凭选项可排序，并不能证明受访者感知到的心理间隔相等。由定义可见，若所有位置同时平移，距离不变；若把刻度放大为原来的a倍，距离放大为|a|倍。因此，比较分数时需要同时说明位置映射、单位和归一化方式。[^transport][^auto2]

运输距离小，表示在指定空间中两个分布接近。它本身不说明人类参照是否充分、模型概率是否能解释为真实人群回答，也不提供抽样不确定性的估计。OpinionQA作者据此把指标定位为诊断工具：意见相似度提高可能同时复制人类偏见，多项选择测量向开放对话迁移的程度仍待检验。[^limits]

## 参见

- [[Whose Opinions Do Language Models Reflect?]]
- [[语言模型]]
- [[民意调查]]
- [[模型对齐]]

## 参考文献

[^auto1]: Shibani Santurkar、Esin Durmus、Faisal Ladhak、Cinoo Lee、Percy Liang、Tatsunori Hashimoto（2023）。[Whose Opinions Do Language Models Reflect?](https://arxiv.org/abs/2303.17548v1)。PDF物理第6页，第3.2节“Evaluating the model’s response”及公式（1）；[43页v1全文](https://arxiv.org/pdf/2303.17548v1)。

[^auto2]: Shibani Santurkar、Esin Durmus、Faisal Ladhak、Cinoo Lee、Percy Liang、Tatsunori Hashimoto（2023）。[Whose Opinions Do Language Models Reflect?](https://arxiv.org/abs/2303.17548v1)。PDF物理第6页，第3.2节；具体映射另见物理第29—30页，附录A.4；[PDF全文](https://arxiv.org/pdf/2303.17548v1)。

[^transport]: Martin Arjovsky、Soumith Chintala、Léon Bottou（2017）。[Wasserstein Generative Adversarial Networks](https://proceedings.mlr.press/v70/arjovsky17a/arjovsky17a.pdf)。ICML，PMLR 70。PDF物理第2页，第2节，公式（1）及运输方案说明。

[^ramdas]: Aaditya Ramdas、Nicolás García Trillos、Marco Cuturi（2015）。[On Wasserstein Two Sample Testing and Related Families of Nonparametric Tests](https://arxiv.org/pdf/1509.02237)。实际查阅版本为arXiv v2；PDF物理第3页，第2节；第4—5页，第3.1节、定义1及公式（1）—（4）；第9—10页，第4.3节及命题1。

[^scipy]: SciPy。[wasserstein_distance](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.wasserstein_distance.html)。官方文档“Parameters”“Notes”及“Examples”；访问日期：2026年12月3日。离散累计差公式和表中0.7是按其累计分布积分公式展开的示意例算，未作为软件运行结果报告。

[^wgan]: Martin Arjovsky、Soumith Chintala、Léon Bottou（2017）。[Wasserstein Generative Adversarial Networks](https://proceedings.mlr.press/v70/arjovsky17a/arjovsky17a.pdf)。PDF物理第4页，第3节，公式（2）—（3）、算法1及评价网络近似的说明。

[^pipeline]: [Whose Opinions Do Language Models Reflect?](https://arxiv.org/pdf/2303.17548v1)。PDF物理第3页，图1；第4—5页，第2.2—2.3节及第3.1节。

[^modules]: [Whose Opinions Do Language Models Reflect?](https://arxiv.org/pdf/2303.17548v1)。PDF物理第7页，第4.1节及公式（2）；第10页，第4.2节；第11—12页，第4.3节的一致性定义。

[^normalization]: [Whose Opinions Do Language Models Reflect?](https://arxiv.org/pdf/2303.17548v1)。PDF物理第6页，公式（1）及N的定义；第30页，附录A.4的1、2、1.5映射。最大距离1和归一化得分0.5为按这些规定直接核算的结果。

[^limits]: [Whose Opinions Do Language Models Reflect?](https://arxiv.org/pdf/2303.17548v1)。PDF物理第3页的诊断工具定位；第14页，第7节关于意见对齐、调查参照和多项选择格式的局限。
