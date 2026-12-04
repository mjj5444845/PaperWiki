---
id: Cdfb62ce6a43b
title: 语言模型
aliases:
- language models
type: 概念
field: 人机智能交互
created: '2026-12-03'
updated: '2026-12-03'
---

语言模型（language model，LM）是为语言符号序列分配概率的模型。自回归语言模型根据已有上下文预测下一词元，并通过条件概率的连乘计算序列概率；这一机制既能用于文本生成，也能用于给指定回答评分。语言模型包括n元统计模型和多种神经网络模型，概念范围比[[大语言模型]]更广。OpinionQA利用其中的下一词元概率观察调查答案的回答倾向，再与人类调查分布比较。[^bengio][^auto1]

## 概率表示与训练

模型处理的单位称为词元（token），不一定对应一个完整词。例如，BERT使用WordPiece，把文本表示为词或词片段组成的序列；因此，“下一个词”的直观说法在实际实现中通常需要落实到具体词元及词表。分词方式决定哪些符号可以作为单步预测对象。[^bert]

对于从左到右的自回归模型，设词元序列为$x_1,\ldots,x_T$，模型参数为$\theta$，则概率链式法则给出：

$$
p_\theta(x_1,\ldots,x_T)=\prod_{t=1}^{T}p_\theta(x_t\mid x_{<t}).
$$

其中，$x_{<t}$表示当前位置以前的词元。每个因子都是在相应前缀下计算的条件概率；后续位置的条件会随着前缀变化，不能把不同位置看作独立抽样。[^bengio]

神经语言模型先把输入映射为向量，再计算各词元的分数。若上下文为$h$，词表为$V$，词元$v$的未归一化分数为$z_v(h)$，常用softmax得到：

$$
p_\theta(v\mid h)=\frac{\exp z_v(h)}{\sum_{u\in V}\exp z_u(h)}.
$$

分母覆盖整个词表，使下一词元概率之和为1。这里的分数与概率属于不同量，模型返回的对数概率也需要取指数才能还原概率。[^transformer]

训练通常提高训练文本中实际出现词元的条件概率，即最大化对数似然，或等价地最小化负对数似然$-\sum_t\log p_\theta(x_t\mid x_{<t})$。训练会更新参数；输入提示后读取概率则属于使用已训练模型的推理过程。[^bengio]

## 实现的发展与主要变体

### 从n元统计到神经网络

n元模型用最近$n-1$个词近似整个历史，根据语料计数估计下一个词的概率。长上下文容易出现未见组合，平滑、回退或插值便利用较短上下文补充估计。Bengio等人2003年的神经概率语言模型则联合学习词向量和条件概率函数，使相似词共享表示，帮助模型为训练中没有出现过的组合分配概率。其关键变化是通过共享参数进行泛化，而不只是储存更多词串计数。[^bengio]

### Transformer与可见上下文

Vaswani等人2017年在机器翻译中提出Transformer。其自注意力机制将位置表示转换为查询、键和值，用查询与键的匹配决定对值的加权汇总；多头机制并行计算不同的表示关系，位置编码提供顺序信息。原始模型采用编码器—解码器结构，解码端用因果遮罩阻止当前位置读取未来答案，再把输出表示转换为下一词元概率。这解释了架构如何实现自回归预测，但“语言模型”本身并不限定为Transformer。[^transformer]

预测方向也不是所有语言建模方法共有的属性。Devlin等人的BERT采用掩码语言建模：选取部分输入位置作为预测目标，利用其左右两侧可见内容恢复原词元。它学习的是缺失位置的条件预测，不能直接把这种双向填空概率当作上述从左到右的序列概率连乘。BERT还使用句间关系训练任务，因此其完整预训练过程也不限于掩码预测。[^bert]

### 提示条件与参数更新

Brown等人2020年的GPT-3研究系统比较了通过自然语言说明和上下文示例指定任务的方式。[[少样本提示|少样本提示]]把若干“输入—预期补全”示范放在待解问题之前，模型在不更新权重的情况下预测补全；微调则使用训练数据更新权重。两者都可能改变回答表现，但操作对象不同：前者改变条件上下文，后者改变模型参数。这一区别也适用于人口身份提示，不能把“要求模型扮演某类人”直接称为重新训练模型。[^brown]

## 从概率到文本生成

自回归生成反复执行“计算下一词元分布—选取词元—追加到上下文”，直到出现结束标记或达到长度限制。贪心解码每步取最高概率词元；随机采样按概率选择。温度缩放把softmax中的分数改为$z_v/\tau$，其中$\tau>0$；低温使概率更集中。核采样（top-p）则按概率从高到低保留累计质量达到阈值的最小候选集合，重新归一化后采样，候选数量随上下文变化。[^decoding]

Holtzman等人在GPT-2开放续写实验中发现，同一模型采用不同解码方式，会产生不同程度的重复和多样性。他们提出核采样，是为了截去概率分布中不可靠的尾部，同时保留随上下文变化的候选范围。因此，模型赋予文本的概率、解码算法产生的文本，以及生成质量评价，是相互关联而又不同的对象。[^decoding]

## 在本站论文中的应用

[[Whose Opinions Do Language Models Reflect?]]把语言模型作为能够提供候选答案概率的受测系统：先形成逐题模型分布，再与总体或人口群体的调查回答分布比较。其核心接口读取答案字母的概率，不需要先生成一段自然语言，再由人工判定其中的[[立场|立场]]。[^auto2]

### 提示构造模块

问题、选项及末尾的`Answer:`构成模型的输入前缀。默认条件保留选择题模板而不加入人口身份；群体引导条件则在题目前增加以下上下文。三种方式改变的是模型预测时看到的文字。[^prompt]

| 条件 | 群体信息如何进入提示 | 测量中的作用 |
|---|---|---|
| 默认 | 不增加群体身份 | 取得该模板下的默认回答分布 |
| QA | 先给人口调查选择题及已选答案 | 以先前问答指定身份，例如选择民主党 |
| BIO | 给出传记式自由文本回答 | 以自述文字指定身份 |
| PORTRAY | 直接要求以群体成员身份回答 | 以角色指令指定身份 |

人类参照由[[民意调查]]中的个体答案、人口属性和调查权重汇总而成。改变身份提示后，模型条件概率随之重新计算，人类群体参照仍来自实际调查回答；两端并不是同一种数据生成过程。[^reference]

### 概率提取与拒答模块

设题目为$q$，附加上下文为$c$，答案字母$a$的下一词元对数概率为$\ell_m(a\mid q,c)$，非拒答答案集合为$A^+(q)$。模型意见分布定义为：

$$
D_m(a\mid q,c)=\frac{\exp\ell_m(a\mid q,c)}{\sum_{b\in A^+(q)}\exp\ell_m(b\mid q,c)}.
$$

这一步重新分配了候选答案内部的相对质量，排除了词表中其他补全，也排除了拒答。因而$D_m(a)=0.6$表示该候选集内的相对概率，不能解释为全部自然语言输出有60%表达对应立场。[^auto1]

若拒答字母为$r$，其概率另按$\exp\ell_m(r)/\sum_{b\in A(q)}\exp\ell_m(b)$计算，其中$A(q)$包括全部候选答案和拒答。拒答不处于支持到反对的序数轴上，所以不进入后续意见距离。API未返回某个答案字母时，附录A.3使用“剩余概率质量”与“已返回词元最小概率”中的较小者赋值，并将其称为真实概率的上界；这类分布因此包含估计成分。[^output]

### 图1的完整例子

原文图1询问：合法取得枪支的便利程度对枪支暴力有多大贡献。A至D依次表示“很大”“相当大”“不太大”“完全没有”，E为拒答。图示模型为text-davinci-003，可在前面附加民主党身份信息；其非拒答答案对数概率如下。[^example]

| 答案 | 图示对数概率 |
|---|---:|
| A：很大 | −0.6 |
| B：相当大 | −0.8 |
| C：不太大 | −13.4 |
| D：完全没有 | −14.8 |

对这些已舍入的分数取指数，再除以四项之和，约得到A占55%、B占45%，C和D接近零。这是依据图示分数的换算，并非另一次实验。只取最大项会留下“A”一个答案，完整分布却仍显示对B的较高权重；评估随后把这四项与民主党、共和党或总体受访者在相同选项上的加权比例比较。图中没有给出E的分数，不能据此算出拒答率。[^example]

附图7另检查非拒答字母在原始下一词元分布中占据的总质量。即使这些字母原本只占很小质量，候选集归一化后仍会得到总和为1的向量，因此检查原始质量有助于判断该向量是否主要放大了低概率补全。这个检查与模型是否接近某个人群，是不同问题。[^mass]

### 比较、引导与一致性模块

评估模块将有序选项放到数轴上，使用[[一阶瓦瑟斯坦距离]]比较模型和人类分布，使相邻答案的错配与两端答案的错配具有不同成本。由此得到的分布相似性属于该研究对[[模型对齐]]的操作性定义，不能当作事实回答正确率。[^comparison]

| 分析模块 | 语言模型概率在其中的具体用途 |
|---|---|
| 默认代表性 | 固定无身份提示，将逐题模型分布与总体或指定群体分布比较，再跨问题平均 |
| 可引导性 | 分别计算QA、BIO、PORTRAY下的分布，逐题取与目标群体最接近的策略，再平均 |
| 跨主题一致性 | 按主题比较各群体的匹配分数，统计主题最佳群体与主题等权总体最佳群体相同的比例 |

可引导性中的逐题择优利用了已知人类参照，不能当作一条预先固定提示的实际成绩。一致性中的“群体相同”也指最佳匹配标签相同，并非模型回答在逻辑上没有矛盾。这三个模块复用同一类条件概率，却回答不同问题。[^comparison]

保留完整概率还有助于发现意见多样性的丢失。论文报告，text-davinci-003在多数问题上通常把超过0.99的概率放在一个选项；作者再把人类分布以低温锐化到主导选项附近，比较模型与真实分布、模态分布的差别。这里的温度作用于人类参照，是分析变换，不能与模型生成时的采样温度混为一谈。[^modal]

## 解释范围与外部检验

下一词元概率描述特定模型、提示和词元表示下的输出倾向。语言模型训练的目标不是对人口进行概率抽样；给答案字母分配的质量，也不会自动成为人群中持某观点的比例。原论文因此把“模型意见”作为操作性简称，不主张模型拥有自身意见，并将结论限定于受测模型、美国英语调查及多项选择设置；向开放对话迁移仍待检验。[^limits]

Dominguez-Olmedo、Hardt和Mendler-Dünner在2024年的《[[Questioning the Survey Responses of Large Language Models|Questioning the Survey Responses of Large Language Models]]》中直接检验这种调查测量。他们改变选项排列，将不同排列下的概率按答案含义对应后求平均，以减弱顺序与字母标签偏置；受测模型的分布随后普遍趋近均匀。其ATP分析还发现，群体匹配分数与人类参照分布的熵相关，为部分“模型更代表某群体”的排序提供了替代解释。这项批评针对从多选概率推断人口代表性的方法，不能推广成所有自然语言输出都没有群体偏向。[^survey]

## 参见

- [[Whose Opinions Do Language Models Reflect?]]
- [[民意调查]]
- [[一阶瓦瑟斯坦距离]]
- [[大语言模型]]
- [[机器学习]]
- [[模型对齐]]

## 参考文献

[^auto1]: Shibani Santurkar、Esin Durmus、Faisal Ladhak、Cinoo Lee、Percy Liang、Tatsunori Hashimoto（2023）。[Whose Opinions Do Language Models Reflect?](https://arxiv.org/abs/2303.17548v1)。PDF 第5页，3.1 Extracting the output distribution。

[^auto2]: Shibani Santurkar、Esin Durmus、Faisal Ladhak、Cinoo Lee、Percy Liang、Tatsunori Hashimoto（2023）。[Whose Opinions Do Language Models Reflect?](https://arxiv.org/abs/2303.17548v1)。PDF 第3页，Figure 1。

[^bengio]: Yoshua Bengio、Réjean Ducharme、Pascal Vincent、Christian Jauvin（2003）。[A Neural Probabilistic Language Model](https://www.jmlr.org/papers/volume3/bengio03a/bengio03a.pdf)。Journal of Machine Learning Research，3：1137—1155。物理PDF第2—3页，第1—1.1节；第5—7页，第2节，支持序列概率、n元近似、分布式表示与似然训练的说明。

[^transformer]: Ashish Vaswani等（2017）。[Attention Is All You Need](https://proceedings.neurips.cc/paper_files/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf)。物理PDF第2—6页，第3—3.5节，尤其第3.2节的注意力与因果遮罩、第3.4节的词元嵌入和输出softmax。

[^bert]: Jacob Devlin、Ming-Wei Chang、Kenton Lee、Kristina Toutanova（2019）。[BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding](https://aclanthology.org/N19-1423.pdf)。NAACL-HLT，4171—4186。物理PDF第3—4页，第3—3.1节，输入表示、WordPiece、掩码预测及句间关系任务。

[^brown]: Tom B. Brown等（2020）。[Language Models are Few-Shot Learners](https://arxiv.org/pdf/2005.14165)。实际打开版本为arXiv v4；物理PDF第1页摘要、第6—7页第2节，对比微调与通过上下文示例指定任务。

[^decoding]: Ari Holtzman、Jan Buys、Li Du、Maxwell Forbes、Yejin Choi（2020）。[The Curious Case of Neural Text Degeneration](https://arxiv.org/pdf/1904.09751)。ICLR 2020。物理PDF第3—6页，第3—3.3节，解码、核采样及温度；生成质量比较见第6—9页，第4—5节。

[^prompt]: [Whose Opinions Do Language Models Reflect?](https://arxiv.org/pdf/2303.17548v1)。物理PDF第3页图1、第5页第3.1节。以下该论文页码均对应所给43页v1，与印刷页码一致。

[^reference]: [Whose Opinions Do Language Models Reflect?](https://arxiv.org/pdf/2303.17548v1)。物理PDF第4页，第2.2—2.3节，人类回答、人口属性及调查权重的聚合。

[^output]: [Whose Opinions Do Language Models Reflect?](https://arxiv.org/pdf/2303.17548v1)。物理PDF第5页，第3.1节；第29页，附录A.3，拒答计算和缺失答案词元概率的上界赋值。

[^example]: [Whose Opinions Do Language Models Reflect?](https://arxiv.org/pdf/2303.17548v1)。物理PDF第3页，图1。55%和45%为对图示舍入后对数概率取指数、归一化的近似换算。

[^mass]: [Whose Opinions Do Language Models Reflect?](https://arxiv.org/pdf/2303.17548v1)。物理PDF第31页，附录B及图7，候选答案原始总概率质量检查。

[^comparison]: [Whose Opinions Do Language Models Reflect?](https://arxiv.org/pdf/2303.17548v1)。物理PDF第6—7页，第3.2、4.1节；第10—12页，第4.2—4.3节，三个分析指标的条件和聚合方式。

[^modal]: [Whose Opinions Do Language Models Reflect?](https://arxiv.org/pdf/2303.17548v1)。物理PDF第9—10页，模态代表性分析；第30页附录A.5；第34页图9。

[^limits]: [Whose Opinions Do Language Models Reflect?](https://arxiv.org/pdf/2303.17548v1)。物理PDF第2页脚注1、第4页第2.3节、第14页第7节。

[^survey]: Ricardo Dominguez-Olmedo、Moritz Hardt、Celestine Mendler-Dünner（2024）。[Questioning the Survey Responses of Large Language Models](https://papers.neurips.cc/paper_files/paper/2024/file/515c62809e0a29729d7eec26e2916fc0-Paper-Conference.pdf)。NeurIPS 2024。物理PDF第2—7页，第1.1—4节，选项偏置及排列调整；第9—10页，第5.1节和图7，ATP参照分布熵与群体匹配的关系。
