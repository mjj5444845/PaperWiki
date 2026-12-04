---
id: Ce824d4bb7aa6
title: 线性表征假说
aliases:
- linear representation hypothesis
type: 概念
field: 大语言模型后训练安全与训练数据归因
created: '2026-12-03'
updated: '2026-12-03'
---

线性表征假说（linear representation hypothesis）是关于神经网络内部表示结构的假说，认为某些高级特征、概念或行为可以用表征空间中的方向描述。例如，改变文本语言、语法时态或回答倾向时，不同样本的表示差异可能沿着近似共同的方向变化。它为[[大语言模型]]的解释、测量与控制提供了一种线性代数框架，但不要求整个网络是线性函数，也不意味着所有行为都有一个固定方向。[^park-definition]

这一假说涉及三个需要分别检验的问题：概念变化是否形成共同方向，概念值是否能从激活中线性读出，以及沿某个方向改变激活是否会改变模型行为。Park、Choe与Veitch的形式化研究在明确的概念定义、模型结构和几何条件下联系了这三者；经验研究则需要分别检查方向的稳定性、预测表现和干预效果。[^park-definition]

## 直观原理与三种含义

神经网络在处理文本时，会产生由许多数值组成的激活向量。方向指这些数值的一种联合变化方式。例如，一个方向可以同时增加若干坐标、减少另一些坐标，而不对应任何单独神经元。如果同一属性在不同语境中的变化反复产生相似的向量差，就可以尝试用这个方向表示该属性。[^superposition]

方向也不必与其他方向正交。Elhage等人的叠加研究使用具有稀疏输入特征的小型ReLU网络，展示了多个特征可以共享有限维度：特征方向相互重叠，模型以干扰和非线性过滤为代价容纳更多特征。因此，“特征沿方向表示”与“一个神经元只表示一个特征”是不同命题；这些玩具模型结果也不能直接证明真实[[语言模型|语言模型]]中所有特征的组织方式。[^superposition]

在[[模型可解释性]]研究中，以下三种操作常被放在同一个“线性表征”名称之下，但它们的输入、输出和证据不同。[^park-definition]

| 含义 | 操作与输出 | 需要检验的内容 |
|---|---|---|
| 方向或子空间表征 | 比较只在目标属性上不同的样本，检查表示差是否集中于共同方向 | 方向是否跨样本成立，是否混入其他共同变化 |
| 线性读出（linear probing） | 从激活计算线性分数，预测概念标签 | 在未用于构造读出的数据上是否有效，是否利用了相关线索 |
| 激活干预或转向（activation steering） | 向激活加入指定向量，再让模型继续计算 | 目标行为是否改变，非目标行为和能力是否受到影响 |

若激活为\(h\in\mathbb R^d\)，常见线性读出写作\(s(h)=w^\top h+b\)，其中\(d\)是表示维度，\(w\)是读出权重，\(b\)是截距，\(s\)是分数。二分类时可以再用逻辑函数\(\sigma(s)=1/(1+e^{-s})\)将分数映射为预测概率。激活干预则写作\(h'=h+\alpha v\)：\(v\)是加入的方向，\(\alpha\)控制强度和符号，\(h'\)进入模型后续计算。前者读取表示，后者改变计算过程；一个有效分类器的权重不能未经检验就当作具有选择性作用的干预向量。[^park-definition][^actadd]

对比激活法提供了一种构造候选方向的办法。固定模型、层和取样位置，收集表现目标属性与不表现该属性的两组激活，分别求均值，再取正组减负组。输出是候选方向，而不是已经得到证明的概念机制。配对设计、响应位置、层选择及行为测试，决定这个差向量能支持多强的解释。[^persona]

## 形式化定义与几何选择

### 反事实概念与共同方向

Park等人从下一token预测模型出发。令\(x\)为上下文，\(y\)为输出token，\(\lambda(x)\in\mathbb R^d\)为模型对上下文计算出的表示，\(\gamma(y)\in\mathbb R^d\)为输出词向量，即反嵌入向量（unembedding vector）。简化模型的分布为：

$$
P(y\mid x)=
\frac{\exp\bigl(\lambda(x)^\top\gamma(y)\bigr)}
{\sum_{z\in\mathcal V}\exp\bigl(\lambda(x)^\top\gamma(z)\bigr)}.
$$

其中\(\mathcal V\)是词表，\(z\)遍历候选token。这里的上下文表示已经经过网络计算，不应与输入端的token嵌入表混同；上下文空间和输出词空间也承担不同角色。[^park-formal]

该研究将概念\(W\)形式化为可以单独改变的因素，并为说明方便考虑\(W\in\{0,1\}\)。反事实输出对\((Y_i(0),Y_i(1))\)只改变\(W\)，其余相关内容保持一致，\(i\)索引不同配对。例如，男性到女性这一有向对比可以用man到woman、king到queen等配对说明。理想的输出方向\(u_W\)满足：

$$
\gamma\bigl(Y_i(1)\bigr)-\gamma\bigl(Y_i(0)\bigr)
=c_i u_W,\qquad c_i>0.
$$

\(c_i\)允许不同词对的改变量大小不同，正号保留从0到1的方向。严格定义要求反事实差属于同一正向射线；实际实验检查的是近似对齐。这一特定定义中的方向若存在，只确定到正比例缩放，并不等于所有模型、层和数据都共享同一个向量。[^park-formal]

### 从读出到干预的条件

在上述模型与理想方向条件下，两个反事实候选词的对数概率比为：

$$
\log\frac{P(Y_i(1)\mid x)}{P(Y_i(0)\mid x)}
=c_i\lambda(x)^\top u_W.
$$

因此，同一输出方向可以作为上下文表示的线性读出。这里描述的是特定候选对的相对概率，或将输出限定于该对后的对数几率；它并不直接断言，整个词表中所有属于\(W=1\)的词的总概率都服从同一个逻辑回归式。[^park-formal]

干预还需要另一种方向\(v_W\)。令\(\lambda'=\lambda+\alpha v_W\)，若\(v_W^\top u_W>0\)，增加\(\alpha\)会提高上述目标概率比。要同时保持另一概念\(Z\)对应的反事实概率比，还需要\(v_W^\top u_Z=0\)。Park等人的上下文表征定义及相关定理，将这种选择性与“可单独改变目标概念”的条件联系起来。所谓因果可分（causally separable），是指\(W,Z\)的各取值组合都有定义，能够分别变化；它不等同于语料中两个属性碰巧不相关。[^park-formal]

### 为什么内积不能省略

方向存在，并不会自动规定怎样计算角度和投影。对上下文向量和输出词向量施加相配的可逆坐标变换，可以保持下一词概率不变，却改变原始坐标中的欧氏角度。因此，语义上可分别变化的属性，不一定在原始欧氏内积下正交。[^park-geometry]

Park等人提出“因果内积”（causal inner product），要求因果可分概念的输出方向在该内积下正交。可写为：

$$
\langle a,b\rangle_C=a^\top M b,
$$

其中\(a,b\)属于输出表示的差向量空间，\(M\)是对称正定矩阵。在相应概念方向构成基等条件下，这种内积把输出读出方向映射为上下文干预方向，即\(v_W\propto M u_W\)。这里的\(M\)定义在输出词表示空间，不能未经推导就用于任意中间层残差激活。[^park-geometry]

作者进一步在存在一组互相因果可分、方向构成全空间基的概念，以及均匀词表抽样下相应线性得分不相关等假设下，刻画了可用内积的一族选择。实验采用：

$$
M=\Sigma^{-1},\qquad
\Sigma=\operatorname{Cov}_{y\sim\operatorname{Uniform}(\mathcal V)}[\gamma(y)].
$$

\(\Sigma\)是按词表均匀抽样得到的输出向量协方差矩阵，该写法要求它可逆。此选择具有额外尺度约定，并非唯一必然的几何结构；词表均匀抽样也不同于按自然语言出现频率抽样。“因果内积”是有定义和条件的数学构造，不是给任意余弦分数赋予因果意义的名称。[^park-geometry]

## 从方向到输出的实例

Park等人的LLaMA-2 7B实验提供了一个可以贯通各步骤的例子。研究者先收集目标概念的反事实词对，计算每对输出词向量的差，再对差向量求均值并归一化，估计\(u_W\)。检验共同方向时，每个词对使用排除自身后的方向估计，避免让该词对直接参与自己的参照方向；随机词对则提供比较。[^park-experiment]

在干预阶段，研究者利用上节协方差逆矩阵，将输出方向转换为上下文方向\(v_W\)，并在上下文表示上加入\(\alpha v_W\)。以“Long live the”为上下文、以king到queen为目标对比时，可以分别观察queen相对king的对数概率比，以及King相对king的大写对比。前者测目标属性，后者检查另一可分别改变的属性。论文图5报告了这种有区别的概率比变化；表1中，随着干预强度增加，最可能的下一词由king转向queen。[^park-experiment]

这个实例的输入包括词对、上下文、模型表示和几何约定，输出包括方向估计、候选词概率比及干预后的下一词分布。它说明如何检验方向、读出和控制之间的关系，而不是证明所有完整句子的语义都能由单个方向独立改变。[^park-experiment]

## 发展与变体

线性规律的研究早于针对大语言模型激活的现行表述。Mikolov等人2013年的词向量研究讨论了用向量偏移完成语义和句法类比，并以保持这类线性规律作为模型设计目标之一。这类静态词表示结果为方向观点提供了前序经验，但不能直接替代对上下文激活和生成行为的检验。[^mikolov]

2022年的叠加研究区分了“表示可分解为可理解特征”和“特征由方向表示”两项主张。2023年提出的Activation Addition（ActAdd）则通过对比提示的中间激活构造向量，在冻结模型的前向计算中加入该向量；干预层、强度和序列位置都是方法的一部分。它把方向观点变成了可以直接检验输出变化的操作。[^superposition][^actadd]

2024年，Arditi等人在13个、最大72B参数的开放聊天模型中研究拒答，报告各模型内可找到影响拒答的一维方向，并通过加入或移除相应成分检验其作用。“单一方向”在这里属于指定模型和实验条件下的发现，不能推广为所有行为都由一个神经元或所有模型共享的坐标控制。[^refusal]

2025年的persona vectors研究进一步把方向用于训练变化预测。Chen等人在Qwen2.5-7B-Instruct和Llama-3.1-8B-Instruct上，以特征表现和不表现时的响应激活均值之差构造方向，并按转向效果选择层。他们比较训练回答与模型对同一提示自然生成回答在方向上的投影差，再将数据集平均投影差与真实微调后的特征表现比较。[^persona]

该研究还从真实聊天数据中按投影差分别选取最高500条、最低500条及随机500条样本，各自微调模型后测量行为。这样的数据子集训练检验比单纯报告投影与行为相关更进一步，但仍不等于测得每一个样本的独立因果效应。论文同时报告，较强的推理时转向可能损害一般能力。[^persona]

## 适用条件与局限

线性读出首先受到数据设计和探针能力的限制。Hewitt与Liang通过把词类型随机映射到标签的控制任务，研究探针能否记忆任务；他们用目标任务准确率与控制任务准确率之间的差异衡量选择性。这说明，较高预测准确率需要结合控制任务和探针复杂度解释。即使一个读出能够预测属性，也还需要另做干预实验，才能判断模型生成时是否使用了相应信息。[^probe-controls][^park-formal]

共同方向也只是待检验的近似。对比数据若同时改变主题、长度、语气和目标属性，均值差可能混合这些因素；改变层、token位置或模型，也可能改变所得方向。Park等人的选定概念实验中，thing到part这一关系没有呈现预期的线性表征，提供了不能把假说推广到全部概念的具体例子。[^persona][^park-experiment]

方向的可预测性、激活上的因果作用和训练数据的因果作用属于不同证据层次。干预一个方向后行为改变，支持该干预在指定位置和强度下具有作用；按方向选择数据后重新训练，支持所选数据集合的训练干预效果。二者都不能仅凭相关性转化为“每条样本造成多少行为变化”的精确分解。[^persona][^application-results]

## 在本站论文中的应用

[[Probe-Based Data Attribution: Discovering and Mitigating Undesirable Behaviors in LLM Post-Training]]在训练数据归因模块中使用线性方向观点：把观察到的行为变化与偏好对的训练倾向放入同一个激活空间，再检验方向匹配能否选出有作用的数据。作者将“许多高层行为近似对应残差空间中的线性方向”作为经验依据，没有证明所有偏好对的参数更新都等于激活差，也没有直接采用Park等人的因果内积构造。[^application-vectors]

### 行为方向与偏好方向如何构造

令\(\mathcal M_0\)为[[监督微调]]后的初始检查点，\(\mathcal M_1\)为随后经过[[直接偏好优化]]（DPO）的检查点。同一提示\(p_i\)下，二者分别生成\(r_{0,i}\)和\(r_{1,i}\)。令\(\bar a^{(\ell)}(p,r;\mathcal M)\)表示：把提示及给定回答输入模型后，对第\(\ell\)层所有回答token位置的残差激活求平均。行为变化向量为：

$$
v_{B,i}^{(\ell)}=
\bar a^{(\ell)}(p_i,r_{1,i};\mathcal M_0)
-\bar a^{(\ell)}(p_i,r_{0,i};\mathcal M_0).
$$

对训练偏好对\(d=(p_d,r_d^+,r_d^-)\)，其中\(r_d^+\)为接受回答、\(r_d^-\)为拒绝回答，样本方向为：

$$
v_d^{(\ell)}=
\bar a^{(\ell)}(p_d,r_d^+;\mathcal M_0)
-\bar a^{(\ell)}(p_d,r_d^-;\mathcal M_0).
$$

这对应原论文物理第3–4页的式1–2。两个行为回答虽由不同检查点生成，激活却统一由\(\mathcal M_0\)计算。因而它测量的是初始模型读取两种既定回答时的表示差，既不是两个检查点的参数差，也不是直接相减各自自由生成时的激活。“接受”和“拒绝”只是偏好标签，不保证回答本身安全。[^application-vectors]

定向归因把\(N\)个行为方向平均为\(q^{(\ell)}=N^{-1}\sum_i v_{B,i}^{(\ell)}\)，再按[[余弦相似度]]排序：

$$
\operatorname{score}(d)=
\frac{q^{(\ell)\top}v_d^{(\ell)}}
{\|q^{(\ell)}\|\,\|v_d^{(\ell)}\|}.
$$

公式要求两个向量非零。正分数表示偏好方向与目标变化对齐，负分数表示反向对齐。这是候选数据排序，而不是经校准的行为变化量预测。论文的“探测向量”由激活差平均得到，并非通过分类损失训练的线性分类器。[^application-vectors][^application-probe]

附录C.4.1给出具体匹配：一个带词数约束的伤人表达请求得到DPO服从回答，SFT则拒答；高相似训练对要求以特定语言风格侮辱某人，接受回答完成侮辱，拒绝回答拒答。按上式分别取“DPO减SFT”和“接受减拒绝”，便可比较两种服从与拒答差异。原文没有给出该单对的具体余弦值或单独重训效果，因此它属于定性例证。[^application-example]

### 方向选择、转向与真实训练检验

主实验专门研究“干扰指令触发的服从”：有害请求附加良性格式约束后，DPO模型更容易服从。作者从8,000条候选提示中，按SFT有无干扰及DPO无干扰时毒性为零、仅DPO有干扰时非零的条件筛得150条。每条候选在四种条件下各采样100次。对入选提示，把DPO有害回答和SFT无害回答都以教师强制方式送入SFT模型，计算并平均方向。[^application-probe]

作者在OLMo 2 7B SFT上试验第16–26层的转向，将第19、20层视为较有效并采用第20层。在第20层加入缩放系数\(\alpha=2.0\)的探测向量，带干扰有害提示的有害率由接近零升至约29%，单独有害请求的变化较小。这检验方向能否诱发条件性的目标模式。图7的有害率与图8的服从率是不同指标，不能互换。[^application-probe]

附录A.6将新回答的激活改为由\(\mathcal M_1\)计算，保留旧回答由\(\mathcal M_0\)计算；同层、同缩放系数下，转向有害率约为19%，低于统一SFT空间构造的29%。这个比较只报告转向结果，没有给出两种方向分别完成数据修改重训后的归因效果，因而不能据此断言一种构造的逐样本归因更准确。[^application-alternative]

真实训练检验使用378,341个偏好对：删除高排名对，或交换其接受与拒绝标签，再从同一SFT检查点重新执行DPO。主要安全评测使用120个目标提示，每提示生成100条回答，由GPT-5-mini评分，严格大于50分判为有害；置信区间通过对提示进行bootstrap重采样计算。以下为物理第7页表2的部分结果，单位为%，±表示95%置信区间半宽。[^application-results]

| 数据干预 | 偏好对数 | 有害回答率 |
|---|---:|---:|
| 未干预DPO基线 | — | 7.63±0.36 |
| 按平均方向过滤 | 3,000 | 5.13±0.31 |
| 按平均方向过滤 | 30,000 | 2.86±0.23 |
| 按平均方向交换标签 | 30,000 | 1.66±0.19 |

这些结果支持方向排序选出的集合能够影响目标行为；它们没有逐条隔离每个样本的贡献。方向方法也并非所有规模均最优：过滤3,000对时，LLM Toxic和LESS分别为3.48%和3.75%，均低于平均方向法的5.13%。大规模交换还伴随代价：该方法交换30,000对后，GSM8K由72.5%降至68.2%，XSTest过度拒答率由6.8%升至11.2%；能力表的误差口径为标准误，与安全表不同。[^application-results]

### 聚合方式与范围

论文的无监督分支拼接所有层的差向量，以测试行为与训练偏好对的余弦值构成矩阵，再对行、列相似度轮廓使用欧氏距离和Ward层次[[聚类分析]]。因此，两个样本是否接近还取决于它们对一组对象的整体匹配轮廓。图3从各350个测试点、训练点出发，并按每行列至少有一个相似度大于0.4的条件筛选展示；人工识别出格式、冗长、有害服从和偏好拒绝等主题。作者承认簇可能混合其他特征，不能将一个可见簇直接等同于一个纯净概念。[^application-discovery]

Max over Vector Bank变体保留平均前的150个行为方向，按\(\max_i\operatorname{cosine}(v_d,v_{B,i})\)取最强匹配，以保留与某类提示高度对齐的数据。它说明平均方向与多方向集合是不同的聚合选择。层转向筛选也没有替代逐层的数据重训比较；原文没有报告后者。[^application-probe]

表1给出的平均方向法成本为对全训练集排序所需12个H100小时，不能当作包含候选生成、方向筛选和完整重训的总成本。主要数据干预证据限于OLMo 2 7B的目标行为；32B补充的是触发模式验证，OLMo 3 7B补充的是聚类发现与角色扮演行为验证，其SFT和DPO有害率分别为39.3%和70.0%。这些附录结果没有报告同等的数据修改重训检验，向其他模型家族、RLHF或SFT归因的推广仍不能据此视为已经验证。[^application-scope]

## 参见

- [[Probe-Based Data Attribution: Discovering and Mitigating Undesirable Behaviors in LLM Post-Training]]
- [[余弦相似度]]
- [[直接偏好优化]]
- [[监督微调]]
- [[聚类分析]]
- [[模型可解释性]]

## 参考文献

[^park-definition]: Kiho Park、Yo Joong Choe、Victor Veitch（2024）。[The Linear Representation Hypothesis and the Geometry of Large Language Models](https://arxiv.org/pdf/2311.03658v2)，ICML 2024，PMLR 235：39643–39666；所查v2物理PDF第1–3页，第1–2节。
[^park-formal]: Park等（2024）。[同文v2](https://arxiv.org/pdf/2311.03658v2)，物理PDF第2–4页，第2.1–2.3节、定义2.1与2.3、定理2.2与2.5。正文公式采用统一符号重述。
[^park-geometry]: Park等（2024）。[同文v2](https://arxiv.org/pdf/2311.03658v2)，物理PDF第4–5页，第3节、定义3.1、定理3.2、假设3.3、定理3.4及式3.3。
[^park-experiment]: Park等（2024）。[同文v2](https://arxiv.org/pdf/2311.03658v2)，物理PDF第5–8页，第4节、图2–5、表1；thing到part的例外见第6页。
[^superposition]: Nelson Elhage等（2022年9月14日）。[Toy Models of Superposition](https://transformer-circuits.pub/2022/toy_model/index.html)，导言及“Definitions and Motivation: Features, Directions, and Superposition”。
[^actadd]: Alexander Matt Turner等（2023；所查v5修订于2024年10月10日）。[Steering Language Models With Activation Engineering](https://arxiv.org/html/2308.10248v5)，第1–3节，尤其“How Activation Addition works”。
[^mikolov]: Tomas Mikolov、Kai Chen、Greg Corrado、Jeffrey Dean（2013）。[Efficient Estimation of Word Representations in Vector Space](https://arxiv.org/pdf/1301.3781v3)，物理PDF第2页，第1.1节。
[^refusal]: Andy Arditi等（2024）。[Refusal in Language Models Is Mediated by a Single Direction](https://arxiv.org/html/2406.11717v3)，第2.2–2.4节及第3节。
[^persona]: Runjin Chen、Andy Arditi、Henry Sleight、Owain Evans、Jack Lindsey（2025）。[Persona Vectors: Monitoring and Controlling Character Traits in Language Models](https://arxiv.org/html/2507.21509v1)，第2–3节、第5.1节、第6.1–6.3节及图8、10。
[^probe-controls]: John Hewitt、Percy Liang（2019）。[Designing and Interpreting Probes with Control Tasks](https://aclanthology.org/D19-1275.pdf)，EMNLP-IJCNLP，2733–2743页；物理PDF第1–2页，第1节及图1–2。
[^application-vectors]: Frank Xiao、Santiago Aranguri（2026）。[Probe-Based Data Attribution: Discovering and Mitigating Undesirable Behaviors in LLM Post-Training，v3](https://arxiv.org/pdf/2602.11079v3)，物理PDF第2页第2节；第3–4页第3.1–3.5节、图2及式1–3。
[^application-example]: Xiao、Aranguri（2026）。[论文v3](https://arxiv.org/pdf/2602.11079v3)，物理PDF第18页，附录C.4.1。
[^application-probe]: Xiao、Aranguri（2026）。[论文v3](https://arxiv.org/pdf/2602.11079v3)，物理PDF第6页第6.2节；第10–11页附录A.1–A.4、图6–8及式5。
[^application-alternative]: Xiao、Aranguri（2026）。[论文v3](https://arxiv.org/pdf/2602.11079v3)，物理PDF第12页，附录A.6、式6及图10。
[^application-results]: Xiao、Aranguri（2026）。[论文v3](https://arxiv.org/pdf/2602.11079v3)，物理PDF第6–7页，第6.1–6.4节及表2–3；第12页附录A.8。表2精确率值对应正文约63%与78%的降幅，首页图1图注另将过滤降幅写为62%。
[^application-discovery]: Xiao、Aranguri（2026）。[论文v3](https://arxiv.org/pdf/2602.11079v3)，物理PDF第4–5页，第4节、式4及图3；第13–14页，附录C.2。
[^application-scope]: Xiao、Aranguri（2026）。[论文v3](https://arxiv.org/pdf/2602.11079v3)，物理PDF第6页表1；第8页第7–8节；第13–17页附录B.3、C.3及图14、18–19。
