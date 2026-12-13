---
id: C34aab13a51ce
title: 自编码器
aliases:
- auto-encoders
type: 概念
field: 人类与机器人交互
created: '2026-12-12'
updated: '2026-12-12'
---

**自编码器**（autoencoder，简称AE）是一类通过学习重建输入来获得内部表示的神经网络。编码器将输入变成一组内部特征，解码器再根据这些特征尝试恢复原始输入。通过限制内部表示的容量、改变输入的完整程度或增加其他学习目标，自编码器可以用于降维、特征提取和多模态信息融合。监督自编码器还利用人工标注，使内部表示同时保留与预测任务相关的信息。[^book][^ngiam][^supervised]

## 基本原理

### 编码、解码与训练

设一个样本由$d$个数构成，写作$x\in\mathbb R^d$。确定性自编码器先用编码函数$f_\theta$产生表示$h$，再用解码函数$g_\phi$给出重建结果$r$。

$$h=f_\theta(x),\qquad r=g_\phi(h).$$

$\theta$和$\phi$分别是两部分的参数。训练时以输入本身作为重建目标。对于连续数值，一种常用损失是按样本和输入分量平均的平方重建误差。若有$N$个训练样本，可写成

$$L_{\mathrm{rec}}=\frac{1}{Nd}\sum_{i=1}^{N}\sum_{j=1}^{d}(x_j^{(i)}-r_j^{(i)})^2.$$

上标$(i)$标记样本，下标$j$标记输入分量。训练算法可以借助反向传播，把解码结果与原输入的误差传回编码器和解码器，调整两部分参数。基本重建任务无需为每个样本另行制作类别标签。训练完成后，可以抽取$h$作为其他分类或回归模型的输入。[^book][^vincent]

### 压缩可能保留和舍弃什么

**示意例算，非实验结果。** 假设二维输入为$(x_1,x_2)$，编码器只保存平均数$h=(x_1+x_2)/2$，解码器把它复制两次，得到$r=(h,h)$。按上式对每个样本的两个分量取平均，结果如下。[^book]

| 输入 | 编码 | 重建 | 平均平方误差 |
|---|---:|---|---:|
| $(3,3)$ | 3 | $(3,3)$ | 0 |
| $(2,4)$ | 3 | $(3,3)$ | 1 |
| $(4,2)$ | 3 | $(3,3)$ | 1 |

三个样本都能用一个数表达其平均水平，后两个样本的大小顺序却无法从编码中恢复。如果下一项任务只关心平均数，这个表示已经包含所需信息。如果任务要判断哪个分量较大，这种压缩便丢失了关键差异。自编码器的重建表现与下游任务的表现因此需要分别检验。[^book][^supervised]

### 表示容量与约束

编码维数小于输入维数的网络称为欠完备自编码器。较窄的编码层迫使信息经过一个瓶颈。在编码和解码都是线性或仿射变换、采用平方重建损失并达到相应最优解的条件下，欠完备自编码器可以学习主成分分析（PCA）所对应的主子空间。确定这个子空间并不要求网络内部每条坐标轴恰好等于某个主成分方向。[^book][^vincent]

单纯缩小维数也不保证得到有用的表示。具有足够容量的非线性编码器和解码器可能记住有限训练样本。若编码层与输入等维甚至更宽，网络还可能学习直接复制输入的恒等映射。[[稀疏自编码器|稀疏自编码器]]在重建损失之外加入作用于隐藏表示的惩罚项$\Omega(h)$，限制大量隐藏单元同时活跃，使网络即使拥有较多单元，也需要选择性地使用它们。[^book]

## 发展与主要变体

### 深层自编码器

用神经网络重建输入以学习表示的研究可以追溯到20世纪80年代。传统用途包括降低资料维数和提取供其他任务使用的特征。深层结构能够进行多步非线性变换，也带来了怎样初始化和训练多个隐藏层的问题。[^book][^hinton]

Hinton和Salakhutdinov在2006年研究了逐层预训练深层自编码器的方法。研究者先训练一个受限玻尔兹曼机，把它学到的特征作为训练下一个受限玻尔兹曼机的资料，逐步形成多层结构。随后将预训练网络展开为编码和解码两部分，再以重建误差进行反向传播，联合微调网络。[^hinton]

在MNIST手写数字实验中，编码器各层宽度依次为784、1000、500、250和30，末端以30个数表示一幅784像素的图像。研究者使用60000幅训练图像微调，并在10000幅新图像上测试。图2B将三种30维表示的重建结果并列，报告的每幅图像平均平方误差如下。[^hinton]

| 重建方法 | 每幅图像平均平方误差 |
|---|---:|
| 深层自编码器 | 3.00 |
| 逻辑PCA | 8.01 |
| 普通PCA | 13.87 |

这些数字衡量重建图像与原图的差距。它们说明该实验中的30维自编码表示有较低的重建误差，不能直接解释为识别手写数字的分类准确率。[^hinton]

### 去噪和多模态重建

去噪自编码器将训练输入和重建目标区分开来。研究者先从原始样本$x$生成受损版本$\tilde x$，然后计算$h=f_\theta(\tilde x)$及$r=g_\phi(h)$，最后用完整的$x$评价$r$。Vincent等人研究了添加高斯噪声、随机将部分分量置零，以及随机替换成取值范围两端的椒盐噪声。每次呈现同一样本时都可以重新生成扰动，网络由此学习怎样利用未受损的线索重建原始资料。[^vincent]

多模态自编码器利用不同信息来源之间的关系。Ngiam等人在2011年的视听学习研究中，将音频和视频接入同一个重建网络。增强后的训练资料中，三分之一只有视频，三分之一只有音频，三分之一同时具有两种输入。缺失模态在输入端置零，网络始终以重建音频和视频两者为目标。例如，网络只收到说话者的面部视频时，也要尝试恢复与口部动作相关的声学信息。该训练设计明确规定了怎样模拟模态缺失。[^ngiam]

### 监督自编码器

监督自编码器在表示层上再连接一个预测函数$q_\psi$，利用$\hat y=q_\psi(h)$估计人工提供的目标$y$。一种联合训练方式是最小化

$$L=\alpha L_{\mathrm{rec}}+\beta L_{\mathrm{pred}},$$

其中$L_{\mathrm{pred}}$衡量预测与标注之间的差距，$\alpha$和$\beta$控制两个目标的相对权重。编码器同时收到重建和预测两条路径的学习信号。预测任务可以约束编码器保留与目标有关的信息，重建任务也可以作为监督模型的辅助正则化手段。[^supervised]

Le、Patterson和White在2018年分析了特定线性监督自编码模型的泛化性质，并在深层架构上比较预测损失的权重。该实验保持重建项的权重不变，降低预测项权重时，结果在0.01处最好，继续降低则开始变差。这个值来自其具体实验，其他任务在损失量纲、输入维数和标注方式上可能不同，需要另行选择权重。[^supervised]

### 掩码自编码器

He等人于2021年11月11日公开掩码自编码器（masked autoencoder，MAE）的第一版预印本，论文随后发表于CVPR 2022。该设计将图像划分为互不重叠的块，随机遮挡其中较高比例的块，例如75%。编码器只处理仍然可见的图像块，轻量解码器将编码后的可见块和代表缺失位置的掩码标记组合起来，利用位置编码重建图像。[^maepre][^mae]

研究者仅在被遮挡的块上计算像素均方误差，预训练后保留编码器供其他视觉任务使用。论文图3展示了部分重建内容与原图不同、但在语义上仍合理的例子。根据可见部分生成合理补全并不能保证恢复实际被遮挡的全部细节。[^mae]

## 在本站论文中的应用

### PPA-net的多模态特征层

《[[Personalized machine learning for robot perception of affect and engagement in autism therapy|用于自闭症治疗中机器人情感与参与度感知的个性化机器学习]]》把监督自编码器用在PPA-net的第一个特征处理环节。该研究从35名自闭症儿童与NAO互动的记录中，连续估计效价、唤醒度和参与度。约一半数据至少缺少一种模态，OpenFace成功提取面部特征的图像帧占56%，接受佩戴腕带的儿童占73%。研究者希望利用各模态之间的互补信息，降低噪声和部分观察缺失对随后预测的影响。[^ppa]

传感输入包括面部标志点、头部姿态、视线、面部动作单元、身体姿态、声音和自主生理特征。腕部加速度归入身体特征，生理特征包括皮电、脉搏相关信号及皮肤温度。研究者将声音和腕部记录按时间戳与视觉资料对齐。补充说明S3称使用原始血容量脉搏（BVP），表S3则把对应的一组特征标为心率。[^ppafeatures]

### 重建和情感预测的联合训练

按该论文的方法正文，输入$x$经编码器得到$h_0=W_ex+b_e$。重建层计算$z_0=W_e^Th_0+b_d$，解码矩阵与编码矩阵以转置方式绑定。这种参数共享并不保证编码可无损逆转。另一条路径从同一个$h_0$计算辅助预测$\hat y_0=W_ch_0+b_c$，由伴随目标函数（CoF）约束表示层。下标$e$、$d$、$c$分别表示编码、解码和辅助预测，$W$为权重，$b$为偏置。[^ppaloss]

辅助预测的三个目标来自五名治疗师对视听记录的独立连续评分。研究者在前后2秒范围内选择使平均编码者间一致性最高的平移量，然后依据两两[[组内相关系数]]（ICC）选取一致性最高的三人，将其评分取平均。这样得到的三维向量$y$与传感输入共同用于训练。[^ppacoding]

论文式4对全部儿童的$N$个训练样本求平均。以上标$(i)$表示样本，验证集选出$\lambda=0.8$后，损失为

$$L_0=\frac{1}{N}\sum_{i=1}^N\left[0.2\lVert x^{(i)}-z_0^{(i)}\rVert_2^2+0.8\lVert\hat y_0^{(i)}-y^{(i)}\rVert_2^2\right].$$

两个平方范数分别对输入分量和三个预测分量的平方差求和。系数代表损失函数中的相对权重，不能据此认为两个分支实际提供的梯度或性能收益恰好占20%和80%。训练采用平方误差，最终评价使用预测与人工合成评分之间的ICC。[^ppaloss][^ppaeval]

### 编码怎样进入个性化网络

PPA-net把250维编码与治疗师给出的儿童自闭症评定量表（Childhood Autism Rating Scale，CARS）15项分数拼接，形成265维输入，再通过输出为200维的融合层。重建和辅助预测为编码器提供训练依据，后续网络使用编码与行为评分构成的表示。[^ppaloss][^ppapath]

在论文所举的日本组女童$k$的例子中，共享特征层和融合层处理完输入后，表示依次通过日本组分支、相应女性分支和儿童$k$的专属层。模型先在全体儿童的数据上训练共享网络GPA-net，再复制各分支。第一次微调按儿童路径累积梯度，第二次微调只调整各人的专属层。这样，使用共同编码的儿童仍然可以得到不同的个体预测。[^ppapath]

论文图5E将编码器标为381×250的ReLU层，表S3也将传感特征编号列至381、CARS列为382至396。方法正文却报告396×250的编码器，式1写作线性映射。这些记载对输入维数和激活函数的说明不同，均支持250维编码和随后拼接15项评分的配置。[^ppaloss][^ppafeatures]

### 实验能说明的范围

研究在每名儿童一次会话中经过编码的资料上随机划分40%训练、20%验证和40%测试，重复10次。单模态与融合模态的比较显示，合并队列中融合后的三个输出均优于各单独模态。PPA-net的平均ICC为0.59，共享网络GPA-net为0.54。两者都包含自编码特征层，因此这项差值无法单独衡量自编码器的贡献。研究没有报告分别移除自编码器和CoF的完整对照，也没有充分说明缺失值填补、观测掩码及重建损失是否排除缺失位置。[^ppaeval]

PPA-net的测试基于已参与训练的儿童的其他片段，未覆盖完全未见的儿童或独立的新会话。论文另设CI-MLP留一儿童对照，训练时完全排除目标儿童，平均ICC为0.20。该结果属于另一种网络和训练条件。上述感知结果均来自离线分析。[^ppaeval]

## 参见

- [[机器学习]]
- [[组内相关系数]]
- [[Personalized machine learning for robot perception of affect and engagement in autism therapy]]

## 参考文献

[^book]: Ian Goodfellow、Yoshua Bengio、Aaron Courville（2016）。[Deep Learning，第14章 Autoencoders](https://www.deeplearningbook.org/contents/autoencoders.html)，MIT Press，印刷第499–502页，图14.1、§14.1–14.2.1及式14.1–14.2。

[^vincent]: Pascal Vincent等（2010）。[Stacked Denoising Autoencoders: Learning Useful Representations in a Deep Network with a Local Denoising Criterion](https://jmlr.org/papers/volume11/vincent10a/vincent10a.pdf)，《Journal of Machine Learning Research》11，3371–3408，PDF物理第6–11页，印刷第3376–3381页，基本自编码器、§3.1、图1及§3.3。

[^hinton]: Geoffrey E. Hinton、Ruslan R. Salakhutdinov（2006）。[Reducing the Dimensionality of Data with Neural Networks](https://www.cs.toronto.edu/~rsalakhu/papers/science.pdf)，《Science》313，504–507，PDF物理第1–4页，尤见第2页（印刷第505页）图1、图2B及第4页（印刷第507页）MNIST实验说明。

[^ngiam]: Jiquan Ngiam等（2011）。[Multimodal Deep Learning](https://people.csail.mit.edu/khosla/papers/icml2011_ngiam.pdf)，ICML 2011，PDF物理第3–4页，图3及视听双模态训练资料构造。

[^supervised]: Lei Le、Andrew Patterson、Martha White（2018）。[Supervised autoencoders: Improving generalization performance with unsupervised regularizers](https://papers.neurips.cc/paper_files/paper/2018/file/2a38a4a9316c49e5a833517c45d31070-Paper.pdf)，NeurIPS 2018，PDF物理第2–3页§2–3、式1与图1，以及第8–9页§4深层架构的损失权重比较和图4。

[^maepre]: Kaiming He等（2021）。[Masked Autoencoders Are Scalable Vision Learners，arXiv第一版](https://arxiv.org/abs/2111.06377v1)，摘要及Submission history，2021年11月11日。

[^mae]: Kaiming He等（2022）。[Masked Autoencoders Are Scalable Vision Learners](https://openaccess.thecvf.com/content/CVPR2022/papers/He_Masked_Autoencoders_Are_Scalable_Vision_Learners_CVPR_2022_paper.pdf#page=1)，CVPR 2022，PDF物理第1–4页，图1、图3及§3的Masking、MAE encoder、MAE decoder、Reconstruction target。

[^ppa]: Ognjen Rudovic、Jaeryoung Lee、Miles Dai、Björn Schuller、Rosalind W. Picard（2018）。[Personalized machine learning for robot perception of affect and engagement in autism therapy](https://doi.org/10.1126/scirobotics.aao6760)，《Science Robotics》3（19），eaao6760。[MIT合订PDF](https://dam-prod.media.mit.edu/x/2019/01/17/RudovicEtAl18-PML-Science.pdf)，物理第1–4页，图1–3及System design。

[^ppafeatures]: Rudovic等（2018），PDF物理第8、17–19、23页，Feature fusion and autoencoding、补充说明S3及表S3。

[^ppaloss]: Rudovic等（2018），PDF物理第7–9页，图5A、5E、Feature fusion and autoencoding、式1–4及网络尺寸说明。

[^ppacoding]: Rudovic等（2018），PDF物理第2、19、24页，Introduction、补充说明S4及表S4。

[^ppapath]: Rudovic等（2018），PDF物理第3、7、9–10页，图2、图5B–F、式5–7及Network personalization。

[^ppaeval]: Rudovic等（2018），PDF物理第5–10、14–16、20–23页，Effects of different modalities、Study design、Limitations and future work、补充说明S1–S2、图S1–S3及表S1、S3。
