---
id: Cdc2e6fac576e
title: 潜在结果
aliases:
- potential outcomes
type: 概念
field: 机器学习可解释性、因果归因与训练动力学
created: '2026-12-03'
updated: '2026-12-03'
---

潜在结果（potential outcome）是因果推断中表示同一研究单位在某项明确干预下会取得何种结果的量。潜在结果框架（potential outcomes framework）通过比较同一单位或同一总体在不同干预下的结果来定义因果效应，并区分这个效应与实际观测到的组间差异。它提供因果问题的表达方式；能否从数据求出效应，还取决于研究设计、识别假设和估计方法。[^rubin][^holland]

## 直观原理与形式化定义

设研究包含单位$i=1,…,N$，单位可以是人、家庭或实验地块，结果在预先规定的时点测量。用$a∈\{0,1\}$表示两种待比较的处理：$a=1$为指定干预，$a=0$为指定对照。$Y_i(1)$和$Y_i(0)$分别表示第$i$个单位在两种处理下的潜在结果。这里比较的是同一个单位在同一评价时点的两个结果，而不是该单位干预前后的两个观测值。[^rubin]

令$T_i$表示实际接受的处理，$Y_i^{obs}$表示实际观测结果。一致性（consistency）将实际处理与相应潜在结果连接起来：

$$Y_i^{obs}=Y_i(T_i)=T_iY_i(1)+(1-T_i)Y_i(0).$$

因此，$T_i=1$时观测到$Y_i(1)$，$T_i=0$时观测到$Y_i(0)$。另一个结果没有被这次观察揭示，是相对于实际经历的反事实结果。潜在结果并非全部都与事实相反，其中与实际处理相对应的一项就是观测结果。[^rubin]

最常用的单位层面因果效应是差值：

$$\tau_i=Y_i(1)-Y_i(0).$$

由于一次经历只揭示其中一项，通常无法直接观察同一单位的$\tau_i$。Holland将这一困难称为“因果推断的根本问题”（fundamental problem of causal inference）。重复测量同一对象也需要额外的时间稳定性或无残留效应等假设，才能用后一次经历代替原本缺失的结果。[^holland]

统计分析可以改为估计总体平均效应。有限总体的平均处理效应为

$$\tau_N=\frac{1}{N}\sum_{i=1}^{N}[Y_i(1)-Y_i(0)].$$

若用随机抽取的单位表示目标总体，则平均处理效应（average treatment effect，ATE）写为

$$\tau=E[Y(1)-Y(0)]=E[Y(1)]-E[Y(0)],$$

其中$E$表示对同一目标总体取期望。平均效应可以通过两个总体均值之差表达，这使研究者能够利用不同单位提供的信息；它仍不要求、也不保证识别每个单位的效应。[^holland]

## 从观测数据识别效应

对于一次性二元处理，常见数据输入是实际处理$T_i$、处理前协变量$X_i$和结果$Y_i^{obs}$。直接计算$E[Y^{obs}∣T=1]-E[Y^{obs}∣T=0]$比较的是两个实际受处理不同的人群。要将它解释为同一总体的干预效应，需要说明这些人群为什么能够相互提供反事实信息。[^rr]

首先，干预必须明确到足以确定对应的结果。只写“接受培训”，却混合不同课程、时长和实施方式，可能掩盖会改变结果的处理版本。通常使用的稳定单位处理值假设（stable unit treatment value assumption，SUTVA）包含无隐藏处理版本和单位间无干扰两部分；后一部分要求某单位的结果不随其他单位接受的处理改变。有干扰时仍可研究潜在结果，但需要扩展其下标。[^rubin]

在一致性及上述简化设定下，观察研究中一组常用的充分识别条件是条件可交换性与正值性。条件可交换性（conditional exchangeability）可写为

$$\{Y(1),Y(0)\}\mathrel{\perp\!\!\!\perp}T∣X.$$

符号$\perp\!\!\!\perp$表示条件独立：给定协变量$X$后，实际接受哪种处理不再携带关于潜在结果的额外信息。正值性（positivity）要求目标总体中有关的协变量取值都有机会接受两种处理：

$$0<e(x)<1,\qquad e(x)=\Pr(T=1∣X=x).$$

这里$x$是协变量向量的一个取值，$e(x)$称为倾向评分。Rosenbaum与Rubin把联合条件独立和这个概率条件合称为强可忽略处理分配。[^rr]

这些条件给出从潜在量到观测量的计算桥梁。以离散协变量为例，标准化（standardisation）按目标总体的协变量分布加权各层观测均值：

$$\mu_a=E[Y(a)]=\sum_x E[Y^{obs}∣T=a,X=x]\Pr(X=x),\qquad \tau=\mu_1-\mu_0.$$

操作上，先在各协变量层估计两种处理的结果均值，再用同一组总体权重分别汇总，最后求差。条件可交换性允许以同层实际接受处理者的结果代表该层的潜在结果，一致性连接两种结果，正值性保证相应层内的比较有数据支持。连续协变量需要以积分或相应模型替代求和。[^rr][^hr]

## 一个完整的计算例子

Hernán与Robins用20人的教学数据说明标准化。其问题是心脏移植相对于不移植，对六个月死亡风险有何影响；这些数字用于方法演示，不是临床疗效结论。将原文表1按处理前病情汇总如下，$Y=1$表示死亡：[^hr]

| 处理前病情 | 总人数 | 不移植：死亡数／人数 | 移植：死亡数／人数 |
|---|---:|---:|---:|
| 非危重 | 8 | 1／4 | 1／4 |
| 危重 | 12 | 2／3 | 6／9 |

直接比较时，移植组死亡比例为$7/13$，未移植组为$3/7$；但两组危重者构成不同。若病情分层足以实现条件可交换性，就把两种处理都标准化到同一总体：非危重者权重为$8/20=0.4$，危重者为$12/20=0.6$。两种处理下的风险分别为

$$\mu_0=0.4\times\frac14+0.6\times\frac23=0.5,$$

$$\mu_1=0.4\times\frac14+0.6\times\frac69=0.5.$$

因此，这个教学设定的平均风险差为$0$，风险比为$1$。计算比较了同一20人总体在两种干预下的平均风险，没有逐人补出所有缺失结果；结论依赖分层可交换性等条件。原文为展示机制而忽略抽样变异，实际样本分析还须报告统计不确定性。[^hr]

## 发展与变体

据Rubin在2005年的回顾，Neyman在1923年农业随机实验研究中使用了潜在产量记号，Rubin在1974年将潜在结果的表达用于随机与非随机研究。因而，这一框架的历史早于它在具体[[机器学习|机器学习]]归因方法中的应用。[^rubin]

Rosenbaum与Rubin在1983年发展了倾向评分的平衡性质，为匹配、分层和调整提供依据。在强可忽略分配等条件下，可以利用较低维的评分组织处理组与对照组的比较；平衡已测协变量并不自动保证不存在未测混杂。[^rr]

二元处理也可以扩展为多种明确干预，分别定义$Y_i(a)$。另一种重要扩展处理单位间干扰：若某人的结果还受他人处理影响，就写成依赖处理向量的潜在结果。Hudgens与Halloran在2008年研究了组内允许干扰、组间无干扰的部分干扰设定，并区分直接、间接、总效应和总体效应。例如，疫苗研究既可以问本人接种的作用，也可以问周围人的接种覆盖率如何影响未接种者。[^interference]

## 适用条件与局限

潜在结果明确了所求因果量，却不能单凭记号消除混杂、补足没有对照的数据，或验证反事实。观察数据中的条件可交换性需要实质知识支持；若某类单位只能接受一种处理，标准化比较缺乏对应信息。使用统计模型进行外推还会引入额外的模型假设。[^rr][^hr]

结果也依赖研究单位、对照、评价时点和目标总体的选择。同一个干预相对于不同对照可以有不同效应；总体平均为零也可以与单位间效应差异并存。对于可以重置和复制的设备或计算过程，重复运行能够提供反事实信息，但仍需说明复制了哪些初始条件、哪些变化被当作干预。[^holland]

## 在本站论文中的应用

[[Who Gets Credit or Blame? Attributing Accountability in Modern AI Systems]]在§3.2引入潜在结果，在§4.1用它定义训练阶段责任归因。研究问题是：对于一个具体模型开发过程，某阶段全部执行与全部跳过时，最终模型行为相差多少。阶段$S=\{t_1,…,t_s\}$是更新步骤的集合，步骤索引属于$\{0,…,K-1\}$，$K$为总更新步数。处理$T_S=1$表示执行这些更新，$T_S=0$表示跳过。这里接受干预的是开发过程，测试实例用于评价结果。[^paperdef]

作者把参数$\theta_k$与动量速度$v_k$合为完整训练状态$\xi_k=(\theta_k,v_k)$，再定义其潜在轨迹$\xi_k(1_S)$和$\xi_k(0_S)$。在主文规定的反事实中，阶段之外执行正常更新，阶段之内保持参数和速度都不变：

$$\xi_{k+1}(0_S)=\xi_k(0_S),\qquad k∈S.$$

删除阶段之后，后续训练继续从改变后的状态演化。因此，阶段作用包含经过后续更新传播的影响，不能只用阶段开始和结束时的性能差代替。[^paperdef]

令$x$在以下公式中特指模型评价实例，$\gamma(x,\theta)$为指定性能函数。最终性能的潜在结果及阶段效应为

$$Y_K(T_S)=\gamma(x,\theta_K(T_S)),$$

$$\tau_{K,S}=Y_K(1_S)-Y_K(0_S)=\gamma(x,\theta_K)-\gamma(x,\theta_K(0_S)).$$

这一步确定了估计目标。AA-Score随后借助[[泰勒展开]]，沿观测到的[[学习动力学]]传播状态扰动，近似计算这个目标；它是一种估计器，潜在结果定义本身允许接入其他估计方法。作者将逐步近似分数相加为阶段分数，可加性来自一阶近似，并非真实阶段效应必然严格可加。[^paperdef][^paperest]

一个具体实例是附录E.2.1的MNIST插入实验：作者先排除训练子集中的数字4，在第30步插入一张4，并评价最终模型对该图和另一张4的表现。把插入步作为$S=\{30\}$，$Y_K(1_S)$对应执行插入更新后的最终性能，$Y_K(0_S)$对应跳过这一步、继续其余训练后的最终性能。图3(a)和图5中该步骤的高正AA-Score，被作者解释为它提高了所评数字4的对数似然；分数的正负始终相对于所选评价标签和性能函数。[^paperexample]

反事实的具体实施还包含协议选择。局部MNIST插入及错标实验在原训练循环内跳步，学习率调度继续推进，跳过步不更新动量；完整阶段删除实验则从被删阶段之前的检查点启动后续阶段，并重新初始化动量缓冲与学习率调度器。冻结和重置优化器状态规定了不同的训练操作，因而比较结果须按所属协议理解。所给版本的主文状态递推未显式展开阶段边界重置映射与传播估计的对应关系。[^paperprotocol]

这一应用依赖训练轨迹、优化器状态及超参数记录，训练后仍需进行扰动传播计算。一阶估计在两条轨迹明显分离时可能不足，扩展到大规模模型还有计算代价。作者将分数定位为审计和诊断线索，并明确指出：训练阶段对某个性能量的效应，不应被当作个人过错的决定性证据。[^paperlimits]

## 参见

- [[Who Gets Credit or Blame? Attributing Accountability in Modern AI Systems]]
- [[泰勒展开]]
- [[学习动力学]]

## 参考文献

[^rubin]: Donald B. Rubin（2005）。[Causal Inference Using Potential Outcomes: Design, Modeling, Decisions](https://www.personal.soton.ac.uk/cz1y20/Reading_Group/mlts-2023/week10/Causal%20Inference%20Using%20Potential%20Outcomes_Rubin2005.pdf)。Journal of the American Statistical Association，100(469)：322—331。所阅PDF物理第3—5页，期刊第323—325页，§§2—4；涵盖单位、潜在结果、SUTVA、发展回顾和分配机制。

[^holland]: Paul W. Holland（1986）。[Statistics and Causal Inference](https://www.cs.columbia.edu/~blei/fogm/2020F/readings/Holland1986.pdf)。Journal of the American Statistical Association，81(396)：945—960。所阅PDF物理第3—5页，期刊第946—948页，§§3—4；涵盖相对对照的效应、根本问题、平均效应及重复测量的附加假设。

[^rr]: Paul R. Rosenbaum、Donald B. Rubin（1983）。[The central role of the propensity score in observational studies for causal effects](https://www.math.mcgill.ca/dstephens/SISCR2017/Articles/Rosenbaum-Rubin-Bka83.pdf)。Biometrika，70(1)：41—55。PDF物理第1—6页，§§1.1—1.3、2.2，尤其强可忽略分配定义、式(2.3)—(2.5)及定理3—4。

[^hr]: Miguel A. Hernán、James M. Robins（2006）。[Estimating causal effects from epidemiological data](https://bpb-us-e2.wpmucdn.com/sites.wustl.edu/dist/2/2992/files/2021/06/Hernan-Estimating-Causal-Effects.pdf)。Journal of Epidemiology and Community Health，60(7)：578—586。PDF物理第1—5页的表1、条件随机化、标准化与教学计算；物理第6页附录A.1—A.3.1说明正值性及均值推广。正文以T和X替换原文A和L，并按原表汇总人数。

[^interference]: Michael G. Hudgens、M. Elizabeth Halloran（2008）。[Toward Causal Inference With Interference](https://pmc.ncbi.nlm.nih.gov/articles/PMC2600548/)。Journal of the American Statistical Association，103(482)：832—842。所阅为PMC作者稿全文，§§1.1、2.1—2.2及§3，说明处理向量、部分干扰与不同效应目标。

[^paperdef]: Shichang Zhang、Hongzhe Du、Jiaqi W. Ma、Himabindu Lakkaraju（2026）。[Who Gets Credit or Blame? Attributing Accountability in Modern AI Systems，v5](https://arxiv.org/pdf/2506.00175v5)。所附PDF物理第3—4页，§§3.2、4.1，定义3.1—3.2、式(5)及图2。

[^paperest]: Zhang等，[原论文v5](https://arxiv.org/pdf/2506.00175v5)，PDF物理第4—5页，§4.2、估计器4.1—4.3；物理第13—15页附录A。此处区分潜在结果所定义的目标与作者提出的一阶估计，不对附录推导作正确性背书。

[^paperexample]: Zhang等，[原论文v5](https://arxiv.org/pdf/2506.00175v5)，PDF物理第7页图3(a)、物理第20页附录E.2.1及物理第22页图5。插入步为第30步，图中显示的是估计效应。

[^paperprotocol]: Zhang等，[原论文v5](https://arxiv.org/pdf/2506.00175v5)，PDF物理第7—8页§5.2及物理第20页附录E.1；与物理第4页§4.1的形式反事实分别阅读。

[^paperlimits]: Zhang等，[原论文v5](https://arxiv.org/pdf/2506.00175v5)，PDF物理第5页§4.3、物理第9页§6及物理第10页Impact Statement；计算代价另见物理第18页附录C。
