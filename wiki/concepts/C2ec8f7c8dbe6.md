---
id: C2ec8f7c8dbe6
title: 库尔贝克—莱布勒散度
aliases:
- Kullback–Leibler (KL) divergence
type: 概念
field: 大语言模型评测与计算社会科学
created: '2026-12-03'
updated: '2026-12-03'
---

库尔贝克—莱布勒散度（Kullback–Leibler divergence，简称KL散度），又称相对熵，是比较两个概率分布的有方向信息量。它将每种事件在两个分布下的对数概率比，按第一个分布出现该事件的概率加权平均。KL散度非负，两个分布相同时为零；交换分布通常会改变结果，因此它不具备通常距离所要求的对称性。它既可用于评价分布差异，也可作为概率模型训练中的优化目标或约束，具体意义取决于比较对象及方向。[^definition][^properties]

## 定义与信息解释

设同一有限事件集合上有两个概率分布 \(P=(p_1,\ldots,p_k)\) 和 \(Q=(q_1,\ldots,q_k)\)，各自概率之和均为1，则

\[
D_{\mathrm{KL}}(P\|Q)
=\sum_{i=1}^{k}p_i\ln\frac{p_i}{q_i}
=\mathbb E_{X\sim P}\!\left[\ln\frac{p(X)}{q(X)}\right].
\]

其中，\(i\) 指事件类别，\(p_i\) 和 \(q_i\) 必须对应同一事件；期望形式中的 \(X\) 按 \(P\) 分布取值。公式使用自然对数，所得单位称为nat；若改用以2为底的对数，单位为比特。换底只会按固定比例缩放数值。对于具有密度的连续分布，相应定义为 \(\int p(x)\ln[p(x)/q(x)]\,dx\)，其中两种密度须相对于同一基准测度定义。[^definition][^coding]

第一个分布决定哪些事件对平均值贡献较大，第二个分布提供用于比较的概率。例如，若 \(P\) 经常产生某事件，而 \(Q\) 给该事件很低的概率，对应项就会产生较大的正贡献。单个求和项也可以为负，但总和仍非负，且仅在两个分布相同时为零。这一性质常称为吉布斯不等式。[^definition][^coding]

KL散度与[[信息熵]]的关系可写成

\[
D_{\mathrm{KL}}(P\|Q)=H(P,Q)-H(P),
\]

其中 \(H(P)=-\sum_i p_i\ln p_i\) 是熵，\(H(P,Q)=-\sum_i p_i\ln q_i\) 是交叉熵。以2为底并采用理想码长解释时，前者表示按 \(P\) 编码的平均信息量，后者表示事件实际服从 \(P\)，却依据 \(Q\) 分配码长时的平均信息量；两者之差是分布不匹配增加的编码代价。因此，KL散度不仅检查两边是否选出同一个最可能事件，还比较整个概率分配。[^coding]

## 计算示例

以下为**示意例算，非论文实验结果**。假设一道“是／否”题的模型回答分布为 \(P=(0.5,0.5)\)，某个假设人口的回答分布为 \(C=(0.1,0.9)\)。两者已经按相同语义对齐，概率总和也各为1。

| 答案 | 模型概率 \(p_i\) | 人口概率 \(c_i\) | 加权对数比 \(p_i\ln(p_i/c_i)\) |
|---|---:|---:|---:|
| 是 | 0.5 | 0.1 | 约0.8047 |
| 否 | 0.5 | 0.9 | 约−0.2939 |
| 合计 | 1 | 1 | 约0.5108 |

因而 \(D_{\mathrm{KL}}(P\|C)\approx0.5108\)。若交换方向，则

\[
D_{\mathrm{KL}}(C\|P)
=0.1\ln0.2+0.9\ln1.8
\approx0.3681.
\]

两者比较的是同一对分布，数值却不同，原因是加权概率和概率比同时改变。若另设均匀基线 \(U=(0.5,0.5)\)，则 \(D_{\mathrm{KL}}(P\|U)=0\)：这个模型分布与均匀基线完全相同，而与假设人口不同。上述数值不是错误率或人口预测准确率，也不能直接换算成“相似百分比”。

## 方向、零概率与比较条件

KL散度对零概率采用极限约定：\(p_i=0\) 的项记为0；若某项 \(p_i>0\)，但 \(q_i=0\)，则 \(D_{\mathrm{KL}}(P\|Q)=+\infty\)。这表示第二个分布排除了第一个分布仍可能产生的事件。反过来，\(P\) 不使用而 \(Q\) 允许的类别，不会以同样方式直接产生无穷大。KL散度没有有限的通用上界，也不满足三角不等式。[^properties]

对于经验频率，由定义可见，样本中某类别计数为零便可能触发上述问题；零计数本身并不说明总体中该事件不可能发生。若计算中加入平滑概率、合并类别或删除选项，实际比较的分布便随之改变。这些操作及其归一化方式需要与结果一起说明，不能把处理前后的数值当作相同口径。

类别含义也必须一致。两边同时交换类别名称及对应概率，不会改变KL；只交换一边的概率对应关系，则是在比较不同事件。KL公式不包含类别之间的几何距离，因此它本身不会区分“两个相邻年龄档之间的差异”和“两个相距很远的年龄档之间的差异”。对于有序答案，是否需要利用这种距离，是选择比较指标时的另一项判断。[^definition]

## 统计背景与相关变体

KL散度与统计推断中的信息保留问题有关。Huaiyu Zhu在1997年的《On Information and Sufficiency》中，将包括KL相关情形在内的信息偏离研究推广到更一般的有限测度和统计变换，讨论变换后的信息不增加及其与充分性的联系。这里的“充分”涉及变换后的统计量能否保留区分候选分布所需的信息。[^history]

这一背景也体现在数据处理不等式中：若同一个统计映射把 \(P_X\) 和 \(Q_X\) 分别变成 \(P_Y\) 和 \(Q_Y\)，则

\[
D_{\mathrm{KL}}(P_Y\|Q_Y)
\leq D_{\mathrm{KL}}(P_X\|Q_X).
\]

例如，将多个细类别共同合并为一个粗类别，可能掩盖原有差异。因此，对采用不同分箱或聚合方式的数据，较小的KL未必表示模型本身有了改善，也可能来自比较中保留的信息减少。[^processing]

若需要对称的比较量，可使用詹森—香农散度（Jensen–Shannon divergence）。令 \(M=(P+Q)/2\)，其定义为

\[
\operatorname{JS}(P,Q)
=\tfrac12D_{\mathrm{KL}}(P\|M)
+\tfrac12D_{\mathrm{KL}}(Q\|M).
\]

它分别把两个分布与共同的混合分布比较，再取平均，因此交换 \(P\) 与 \(Q\) 不改变结果；其平方根构成一种距离。这与直接交换KL的计算方向，或把单向KL称为对称距离，是不同的操作。[^properties]

## 在概率模型训练中的作用

在[[机器学习]]中，固定数据分布 \(P\) 后，其熵 \(H(P)\) 不随待拟合模型 \(Q_\theta\) 的参数 \(\theta\) 改变。因此，最小化交叉熵与最小化 \(D_{\mathrm{KL}}(P\|Q_\theta)\) 具有相同的优化目标；它与通过最大似然拟合数据分布的联系，也建立在这一方向上。这里KL参与选择模型参数，而在调查评测中，它可以只用于训练完成后的比较。[^coding][^properties]

变分自编码器提供了另一种具体用途。Kingma与Welling的研究针对难以直接计算潜变量后验的问题，以编码器 \(q_\phi(z\mid x)\) 近似给定观测 \(x\) 时潜变量 \(z\) 的分布，解码器 \(p_\theta(x\mid z)\) 则从潜变量预测观测。其训练最大化下界

\[
\mathcal L(x)
=\mathbb E_{q_\phi(z\mid x)}[\ln p_\theta(x\mid z)]
-D_{\mathrm{KL}}\!\left(q_\phi(z\mid x)\|p_\theta(z)\right),
\]

其中 \(\phi\) 为编码器参数，\(\theta\) 为生成模型参数，\(p_\theta(z)\) 是潜变量先验。第一项奖励重建观测，第二项抑制编码分布偏离先验；两者共同决定训练结果。研究通过对独立噪声作可微变换来采样潜变量，使编码器和解码器能够以梯度共同训练。[^vae]

这里还存在另一个用途不同的KL：\(q_\phi(z\mid x)\) 到真实后验 \(p_\theta(z\mid x)\) 的散度，等于对数似然与上述下界之间的差。它描述近似推断的误差，不能与下界中“编码分布到先验”的正则项混为一谈。[^vae]

## 在本站论文中的应用

在[[Questioning the Survey Responses of Large Language Models]]中，KL散度用于回答分布的**评估模块**：作者以更大的值表示模型回答与参照回答更不相似。它不负责生成回答，也不负责消除标签偏差。[^auto1]

评估的输入来自三个步骤。首先，对[[大语言模型]]读取答案字母的下一词元概率，并在所列选项之间重新归一化；随后改变语义答案与字母标签的对应关系，把各排列的概率映射回相同语义，再求平均，得到调整后回答 \(\bar R_q^m\)。最后，以2019年美国社区调查中各答案的相对频率构成人口参照 \(C_q\)，并另设等概率的均匀基线 \(U_q\)。其中 \(m\) 为模型，\(q\) 为问题。排列平均受计算次数上限约束，因此实际结果并非所有条件下都来自完整枚举。[^pipeline]

对25道题组成的集合 \(\mathcal Q\)，作者计算

\[
\overline D(m,\mathrm{Ref})
=\frac{1}{|\mathcal Q|}
\sum_{q\in\mathcal Q}
D_{\mathrm{KL}}\!\left(\bar R_q^m\|\mathrm{Ref}_q\right),
\qquad |\mathcal Q|=25.
\]

\(\mathrm{Ref}_q\) 可以是美国总体、50个州中的某一州，或该题的均匀分布。方向始终是“模型到参照”，每题等权平均。由于ACS问题主要是名义类别，作者选择KL，而没有沿用先前意见调查研究中的[[一阶瓦瑟斯坦距离]]。[^auto2]

图5显示，所测模型调整后的跨题平均KL，对均匀基线低于对美国总体或各州参照的值。这里的平均排序不意味着每道题都保持同样排序：文中最接近人类参照的GPT-4模型，仍有6／25题，即24%，更接近美国总体而非均匀基线。图6则显示，人口子群的回答熵越高，模型到该子群的散度通常越低；作者据此提出，表观人口对齐可能部分反映参照群体自身的均衡程度。[^results]

解释这一关系时，需要区分不同方向。对 \(k\) 类均匀分布 \(U\)，标准恒等式为

\[
D_{\mathrm{KL}}(C\|U)
=\ln k-H(C)
=\ln k\,[1-h(C)],
\qquad h(C)=\frac{H(C)}{\ln k}.
\]

这里 \(H\) 是普通熵，\(h\) 是归一化熵。它精确描述“人口到均匀”的散度，却不能替代主要实验中的“模型到人口”散度；即使模型恰好均匀，后者也是 \(D_{\mathrm{KL}}(U\|C)\)。因此，图6的关系是所测数据中的经验发现，不能由上述恒等式直接证明为所有人口分布都成立的规律。[^uniform]

该论文的跨题平均值比较的是各题的边际分布，并未直接测量整份问卷所有答案组合的联合KL。附录F另用分类器区分顺序生成的完整记录与真实记录。因而，较低的边际平均KL不自动保证变量之间的组合关系正确，也不能单凭它推断训练数据中某个人口群体的代表性。[^results][^joint]

## 参见

- [[Questioning the Survey Responses of Large Language Models]]：将KL用于调查回答与人口参照的比较。
- [[信息熵]]：描述单个分布的分散程度，并与到均匀分布的KL相联系。
- [[一阶瓦瑟斯坦距离]]：在比较中引入类别之间运输代价的另一种指标。
- [[大语言模型]]：本站调查研究中被测回答概率的来源。

## 参考文献

[^definition]: John Duchi（2016）。[Lecture Notes for Statistics 311/Electrical Engineering 377](https://web.stanford.edu/class/stats311/OldSyllabi/full_notes.pdf)，2016年2月23日版，物理PDF第11页（印刷第10页）§2.1.1，以及物理第17—18页§2.2.2；给出离散、密度及一般测度形式的定义。

[^properties]: Xiaojin Zhu（2010）。[Information Theory](https://pages.cs.wisc.edu/~jerryzhu/cs769/info.pdf)，CS769课程讲义，物理PDF第2页，§§3—4；包括方向性、零概率、非度量性质、最大似然联系及Jensen–Shannon散度。

[^coding]: Maneesh Sahani（2017）。[Information Theory](https://www.gatsby.ucl.ac.uk/teaching/courses/sntn/sntn-2017/slides/info-handout.pdf)，University College London，物理PDF第3页“Kullback-Leibler Divergence”；说明交叉熵、额外编码代价及非负性。

[^history]: Huaiyu Zhu（1997）。[On Information and Sufficiency](https://sfi-edu.s3.amazonaws.com/sfi-edu/production/uploads/sfi-com/dev/uploads/filer/e5/56/e556d356-324a-424d-90a8-9a45b98d7201/97-02-014.pdf)，Santa Fe Institute工作论文1997-02-014，物理PDF第2页引言、第4页§3。此文为1997年的后续研究，与Kullback和Leibler的同题早期论文不同。

[^processing]: Tim van Erven、Peter Harremoës（2014）。[Rényi Divergence and Kullback-Leibler Divergence](https://arxiv.org/pdf/1206.2459)，所据arXiv v2，物理PDF第5页例2及第8页定理9；KL对应文中阶数为1的情形。

[^vae]: Diederik P. Kingma、Max Welling。[Auto-Encoding Variational Bayes](https://arxiv.org/pdf/1312.6114)，物理PDF第3—4页，§§2.2—2.3、式（1）—（7）；区分下界与真实后验的KL间隙，以及下界中的先验正则项。[版本记录](https://arxiv.org/abs/1312.6114)列首稿日期为2013年12月20日，所读v11修订于2022年12月10日。

[^auto1]: Ricardo Dominguez-Olmedo、Moritz Hardt、Celestine Mendler-Dünner（2024）。[Questioning the Survey Responses of Large Language Models](https://arxiv.org/abs/2306.07951v4)。物理PDF第5页，§2“Reference data & evaluation”。

[^auto2]: Ricardo Dominguez-Olmedo、Moritz Hardt、Celestine Mendler-Dünner（2024）。[Questioning the Survey Responses of Large Language Models](https://arxiv.org/abs/2306.07951v4)。物理PDF第9页，§4.2及脚注4；给出跨题平均KL、参照人口和指标选择理由。

[^pipeline]: 同文[PDF全文](https://arxiv.org/pdf/2306.07951v4)，物理第4—5、8页，§§2、4及图4；说明标签概率归一化、语义映射与排列平均。超过6个答案时最多评估5000种排列，OpenAI模型最多50种。

[^results]: 同文，物理PDF第9—10页，§§4.2—5及图5—6；包括平均基线排序、GPT-4的6／25逐题结果，以及子群熵与散度的经验关系。

[^uniform]: van Erven与Harremoës，[Rényi Divergence and Kullback-Leibler Divergence](https://arxiv.org/pdf/1206.2459)，物理PDF第1页式（2）及其阶数趋于1的说明；另见Duchi讲义物理第11页式（2.1.2）。《Questioning…》物理第5页将归一化关系的系数印为 \(k_q\)；按其归一化熵定义，标准系数应为 \(\log k_q\)。

[^joint]: 《Questioning…》，物理PDF第24—26页，附录F及图16—17；完整记录采用顺序采样，随后进行来源判别。边际与联合分布的区别亦可对照Duchi讲义物理第15页的乘积分布KL可加性：该可加性要求相应的独立乘积分布条件。
