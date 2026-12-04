---
id: Cf2baeaaf73e3
title: 视觉语言模型
aliases:
- Vision-Language Models
type: 概念
field: 人机智能交互
created: '2026-12-04'
updated: '2026-12-04'
---

视觉语言模型（Vision-Language Model，VLM）是学习视觉信息与自然语言之间联系的一类[[机器学习|机器学习]]模型。它既包括把图像与文本映射到共同表示空间、用于匹配和分类的模型，也包括融合视觉特征与语言上下文、生成描述或回答的模型。CLIP代表双编码器对齐路线，LLaVA则把视觉编码器连接到[[大语言模型|大语言模型]]；两者的输出和训练目标不同，不能用其中一种架构定义全部VLM。[^clip][^llava]

## 原理与组成

视觉信息首先需要转成模型可计算的表示：视觉编码器从像素提取整体图像向量或图像块特征，语言部分则把词元转成向量。跨模态对齐或连接模块学习两种表示之间的对应关系，使图像能够与描述比较，或使语言生成过程能够利用图像。这里的“对齐”指表示与信息接口的学习，不表示模型已经完整理解画面中的所有关系。[^clip][^llava][^blip2]

### 双编码器与共同表示空间

2021年的CLIP分别使用图像编码器和文本编码器，经线性投影把输出放入同一空间，再进行单位长度归一化。图像编码器可以采用ResNet或视觉Transformer，文本编码器采用Transformer。两个编码器分别处理输入，输出之间通过相似度联系，而不是直接生成图像的文字说明。[^clip]

设一个训练批次包含N对图文样本，第i张图像与第i条文本配对。归一化图像向量为v_i，文本向量为t_i，两者维度相同；向量归一化要求原向量非零。配对得分与对称对比损失可写为：

$$
s_{ij}=\frac{v_i^{\mathsf T}t_j}{\tau},\qquad
\mathcal L_{\mathrm{CLIP}}=-\frac{1}{2N}\sum_{i=1}^{N}\left[\log\frac{e^{s_{ii}}}{\sum_{j=1}^{N}e^{s_{ij}}}+\log\frac{e^{s_{ii}}}{\sum_{j=1}^{N}e^{s_{ji}}}\right].
$$

其中i、j是批次内样本索引，转置符号T表示向量转置；v_i与t_j均为单位向量，因此其内积等于[[余弦相似度]]，τ是正的温度参数。第一项要求每张图像在候选文本中找到配对文本，第二项反向要求文本找到配对图像；N大于1时，其他批次样本提供对比对象。训练同时调整编码器与投影，使真实配对相对于其他组合获得更高得分。该目标学习的是图文对应关系，不是逐词预测描述。[^clip]

### 视觉连接与条件生成

2023年原始LLaVA采用CLIP ViT-L/14视觉编码器提取图像块特征Z_v，再用可训练线性投影W得到视觉词元H_v，即H_v=WZ_v。W把视觉特征的维度转换为Vicuna[[语言模型|语言模型]]所需的嵌入维度；这些视觉词元与语言指令共同进入语言模型，回答则逐词元生成。这里使用的是CLIP的视觉编码部分，完整系统的任务已经不同于CLIP的双编码器匹配。[^llava]

对单轮指令情形，把答案似然改写成负对数损失，可表示为：

$$
\mathcal L_{\mathrm{gen}}=-\sum_{k=1}^{L}\log p_{\psi}(y_k\mid H_v,X,y_{<k}).
$$

X是生成开始前给定的语言指令及上下文，y_k是第k个目标答案词元，y_{<k}是此前的答案词元，L是答案长度，p_ψ是参数ψ决定的条件概率。损失计算针对助手回答及停止标记，不把用户指令本身全部当作待预测答案。[^llava]

原始LLaVA分两阶段训练：先冻结视觉编码器和语言模型，用图像—描述数据训练W，使视觉特征适配语言模型；再保持视觉编码器冻结，利用视觉指令数据更新W和语言模型。前一阶段解决输入接口的兼容，后一阶段训练模型根据图像和指令组织回答。[^llava]

## 一个可走通的例子

以下是CLIP式分类的示意例算，非实验结果。输入一张待分类照片，并把“猫的照片”“狗的照片”作为两个候选描述。图像编码器产生照片向量，文本编码器分别产生两个描述向量；归一化后，假设两组内积分别为0.2和0.8。使用相同的正温度参数，第二个候选得分更高，分类输出便是“狗”。这个流程通过更换候选描述指定分类任务，无须为这两个类别重新训练分类器；它输出的是候选之间的比较结果，不能直接代替自由形式问答。[^clip]

## 发展与变体

CLIP与LLaVA展示了表示学习和条件生成之间的一种衔接：前者学习可比较的图文表示，后者复用其视觉编码器，再训练连接层和语言生成过程。生成式VLM的连接模块也可以比线性投影复杂。[^clip][^llava]

2023年的BLIP-2使用查询Transformer，即Q-Former，连接冻结的视觉编码器与冻结的大语言模型。其32个可学习查询是训练参数，通过交叉注意力读取图像特征，输出固定数量的视觉表示。第一阶段联合训练图文对比、图文是否匹配的二分类，以及以图像为条件的文本生成；不同注意力掩码控制查询与文本能否互相读取。第二阶段将查询输出投影为语言模型的视觉前缀：连接OPT时采用语言建模目标，连接FlanT5时采用前缀语言建模目标。这说明生成式VLM可以通过训练桥接模块利用已有模型，不必全部采用LLaVA的参数更新方式。[^blip2]

## 适用条件与局限

模型能力取决于任务、训练资料、视觉分辨率和输出接口。CLIP原研究发现，零样本模型在合成场景计数等复杂任务上较弱。原始LLaVA也记录过把画面中的草莓与酸奶误判为“草莓味酸奶”的情况，作者将其解释为未充分掌握图像中的复杂语义。因此，图文关联、细节辨认和关系理解需要分别检验，语言回答流畅并不足以保证内容正确。[^clip-limit][^llava-limit]

## 在本站论文中的应用

[[GameVerse: Can Vision-Language Models Learn from Video-based Reflection?]]将VLM用于游戏行动、失败反思和进度评估。行动实验包含Qwen3-VL-8B、Qwen3-VL-32B、GPT-4o、GPT-4o-mini、Seed-1.8及Gemini-2.5-Pro、Flash。论文通过模型接口比较能力，没有给出这些被测模型统一的内部架构；上述CLIP、LLaVA和BLIP-2机制不能据此视为所有被测模型的实现。[^gv-agent]

### 从截图到动作

行动者接收游戏截图、任务与操作说明，并输出可由执行器落实的动作。十款游戏使用的零样本代理提供当前截图和上一步截图—动作对；另外五款使用记忆代理，依次复核最近五步与历史摘要、检索长期记忆、结合当前截图选择动作，再更新历史。这里的记忆是代理系统提供的上下文机制。[^gv-agent]

输出可以是格子位置、发射角度等语义动作，也可以是鼠标点击、拖拽、按键、释放按键或等待等GUI操作。采用后一接口时，VLM构成[[图形用户界面智能体]]中的决策部分：模型不仅要判断应做什么，还要把意图落实为坐标、按键和持续时间。论文把正确计划与实际操作不一致归为执行错误，用以区分高层决策与[[视觉定位]]的困难。[^gv-action]

“以视觉为中心”也有具体的信息边界。Mini Metro使用OpenCV轮廓检测提供站点辅助坐标，VLM仍须把截图中的目标对应到坐标；Scene Investigators实验则对界面进行了1000×1000归一化，以处理作者观察到的定位偏差。这些是从图像或界面得到的辅助处理，说明相关任务的输入包含超过未经处理截图的信息，但并非读取游戏内部状态的同一种安排。[^gv-input]

### 从失败视频到重试上下文

反思者执行[[自我反思（语言模型智能体）|自我反思]]时，输入不再只是当前画面。系统先记录失败尝试的视觉轨迹，取得对应任务的专家教程，再让模型诊断失败场景与原因；诊断文本随后指导专家视频分析，提取策略和执行差异。输出是压缩后的经验文本，被放入下一次尝试的系统提示。整个流程使视觉经历通过语言上下文影响后续动作。[^gv-reflect]

视频的接收方式依接口而异。论文称Qwen3-VL、Gemini-2.5和Seed-1.8通过API直接接收视频；GPT-4o和GPT-4o-mini接收从视频中均匀抽取的图像，初始为每秒一帧，超出上下文窗口后继续降采样。直接接收视频只描述接口能力，不能据此推断所有模型内部均连续处理全部视频帧。[^gv-reflect]

这一阶段没有按前述生成损失重新训练模型权重。论文所谓策略更新是经验注入后的上下文变化；把失败反思类比为[[强化学习|强化学习]]、把教程模仿类比为[[监督微调|监督微调]]，是作者对信息作用的解释，不是实验实际执行了RL或SFT参数训练。[^gv-reflect][^gv-ablation]

Angry Birds第2关提供了具体流程实例。Qwen3-VL-8B原先直接攻击上层木板；对照失败与教程后，经验改为攻击中央支撑及右侧平台，并利用倒塌物体沿斜坡滚动造成后续破坏。这些经验进入下一次行动上下文，模型重新选择攻击方案。物理第7页图6(c)—(d)展示的单条案例原始分数由13,250变为42,580；这是案例轨迹，不是全部关卡或多次试验的平均收益。[^gv-case]

### 从视觉轨迹到进度判断

评分模块另用Gemini-3-pro处理七款游戏。它先从专家视频生成带时间戳、标题和场景描述的参考里程碑集合M_ref，再检查代理轨迹，输出节点是否完成及其视觉依据。参考集合非空时，过程分为：

$$
S=\frac{|M_{\mathrm{finished}}|}{|M_{\mathrm{ref}}|}.
$$

M_finished是判为完成的参考节点子集，竖线表示集合大小，S为0至1的比例，实验再换算到百分制。主文说明所有里程碑经过人工核验。评分者与行动者承担不同任务，节点匹配也不是无误差的游戏内部真值：附录指出，代理输入的离散帧可能漏掉帧间发生的事件。[^gv-score]

### 应用边界

反思没有在每项任务上改善行动。GUI主表中，Gemini-2.5-Pro在Plants vs. Zombies的百分制均值由33.4±17.2变为30.3±16.4；Genshin Impact表26中，七个模型的零样本、记忆及加入反思的配置均为14.3±0.0，只完成七个节点中的首个基本操作节点。这些结果分别说明了下降与无变化，不能用成功案例替代。[^gv-result]

作者把部分失败解释为经验难以落实到行动，以及推理延迟使观察与执行之间的环境状态发生变化。当前系统还只被动接收单轮失败和教程，主动查询视频片段、多轮诊断属于未来方向。因而，这篇论文评价的是特定代理、任务和接口中的视觉决策与上下文适应，不足以证明视觉输入本身带来准确理解、精细控制或稳定的跨任务改善。[^gv-limit]

## 参见

- [[计算机视觉]]
- [[自我反思（语言模型智能体）|自我反思]]
- [[视觉定位]]
- [[图形用户界面智能体]]
- [[GameVerse: Can Vision-Language Models Learn from Video-based Reflection?]]

## 参考文献

[^clip]: Alec Radford等（2021）。[Learning Transferable Visual Models From Natural Language Supervision](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf)。ICML，PMLR 139；物理第2—4页，§2.2—2.3、§3.1，图1、图3。

[^llava]: Haotian Liu、Chunyuan Li、Qingyang Wu、Yong Jae Lee（2023）。[Visual Instruction Tuning](https://proceedings.neurips.cc/paper_files/paper/2023/file/6dcf277ea32ce3288914faf369fe6de0-Paper-Conference.pdf)。NeurIPS；物理第4—5页，§4.1—4.2，式(1)、式(3)、表2。

[^blip2]: Junnan Li、Dongxu Li、Silvio Savarese、Steven Hoi（2023）。[BLIP-2: Bootstrapping Language-Image Pre-training with Frozen Image Encoders and Large Language Models](https://proceedings.mlr.press/v202/li23q/li23q.pdf)。ICML，PMLR 202；物理第2—4页，§3.1—3.3，图2—3。

[^clip-limit]: Radford等（2021）。[Learning Transferable Visual Models From Natural Language Supervision](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf)。物理第5页，§3.2的复杂任务与计数结果；第8—9页，§6。

[^llava-limit]: Liu等（2023）。[Visual Instruction Tuning](https://proceedings.neurips.cc/paper_files/paper/2023/file/6dcf277ea32ce3288914faf369fe6de0-Paper-Conference.pdf)。物理第7—8页，§5.1的Limitations及表6。

[^gv-agent]: Kuan Zhang等（2026）。[GameVerse: Can Vision-Language Models Learn from Video-based Reflection?](https://arxiv.org/html/2603.06656v2)。§4.1、附录A.1；所供PDF物理第5、13—14页。

[^gv-action]: Zhang等（2026）。[GameVerse](https://arxiv.org/html/2603.06656v2)。§3.1的Dual Action Space、§4.6、附录A.2；所供PDF物理第3—4、8、14页，表6。

[^gv-input]: Zhang等（2026）。[GameVerse](https://arxiv.org/html/2603.06656v2)。附录D.9.3的Pixel-level Localization Bias及D.13.2；所供PDF物理第48、63页。

[^gv-reflect]: Zhang等（2026）。[GameVerse](https://arxiv.org/html/2603.06656v2)。§3.2及附录A.3；所供PDF物理第4、14—15页，图8及视频输入说明。

[^gv-ablation]: Zhang等（2026）。[GameVerse](https://arxiv.org/html/2603.06656v2)。§4.3；所供PDF物理第6—7页，表5及RL、SFT类比说明。

[^gv-case]: Zhang等（2026）。[GameVerse](https://arxiv.org/html/2603.06656v2)。§4.4的Case Study 2；所供PDF物理第7页，图6(c)—(d)。

[^gv-score]: Zhang等（2026）。[GameVerse](https://arxiv.org/html/2603.06656v2)。§3.3及附录A.4；所供PDF物理第4—5、15—18页，图9、表8—9及离散帧匹配说明。

[^gv-result]: Zhang等（2026）。[GameVerse](https://arxiv.org/html/2603.06656v2)。所供PDF物理第6页表3；第66—67页附录D.14.1、D.14.3及表26。

[^gv-limit]: Zhang等（2026）。[GameVerse](https://arxiv.org/html/2603.06656v2)。§4.5—4.6及§5的Limitations and Future Work；所供PDF物理第7—9页。
