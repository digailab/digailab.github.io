## 项目概览 {#overview}

**以苏克雷为首都的国家，与哪些国家接壤？** 在 [ComplexWebQuestions 的一道题](https://aclanthology.org/2026.findings-emnlp.1473.pdf#page=19)中，检索器找到了三段材料。一段说苏克雷是玻利维亚的首都，一段介绍电视节目 *What a Country!*，另一段介绍澳大利亚的旅游区 Capital Country。三段都命中了英文问题里的关键词，却只有第一段能帮助我们确定要查哪个国家。

我们与澳门大学和中国电信人工智能研究院（TeleAI）的研究者合作开发了 FCPRAG，让模型学习每段材料应在回答中占多大权重。在 ComplexWebQuestions 上，Llama-3-8B 使用 FCPRAG 后，F1 从等权融合时的 **43.08** 提高到 **50.63**，提升了 **7.55 分**。

## 研究动机 {#motivation}

### 如何衡量一段材料的价值？

常规的检索增强生成（RAG）把检索到的段落放进提示词，供模型阅读。参数化检索增强生成（PRAG）则预先把每段材料编码成一个 LoRA 适配器，用少量参数调整语言模型的权重。推理时，PRAG 把选中的适配器等权合并。这样能缩短提示词，但介绍电视节目的段落和介绍玻利维亚的段落，在合并时却占了同样的权重。

总是优先采用排名第一的段落，也可能遗漏关键线索。假设检索器还找到了玻利维亚的邻国名单，即便其中从未提及苏克雷，这份名单也能回答问题的后半部分。我们想知道，**在其他证据已经给定的情况下，每个适配器还能提供多少帮助**。

## 方法 {#method}

### 为每个问题单独校准权重

我们根据每段材料生成改写文本和问答对，训练对应的适配器，保持基座模型的参数不变。推理时，一个小型神经网络比较问题和各段材料的向量表示，给每个适配器打分。

![控制器对问题和段落的组合打分，调整权重后交给合并模块，由它合并各段对应的 LoRA 适配器。](assets/fusion.png "[图 1，第 3 页](https://aclanthology.org/2026.findings-emnlp.1473.pdf#page=3) · FCPRAG 与 PRAG 使用相同的检索段落，控制器决定各个适配器对模型的影响有多大。")

从分数到融合权重，中间有两个调节环节。**温度**越低，得分差异对权重的影响越大。**混合门控**决定按分数分配的权重与均匀权重分别占多少。分数难以区分证据好坏时，门控可以让各段的权重接近均等。合并后的适配器只需注入一次。在 *Parametric-only* 模式下，提示词中只放问题。在 *Combine* 模式下，提示词还会附上检索到的材料。

### 逐个移除适配器，观察答案变化

对每个训练问题，我们先等权合并全部适配器，测量答案的 F1。随后每次去掉一个适配器，重新测量 F1。移除后降幅越大，该适配器在训练目标中的权重就越高。我们把这些差值转换为一个分布，让控制器学习这个分布。如果各适配器贡献相近，我们就降低这道题在训练中的权重。

![先评测完整组合，再依次移除一个适配器，根据前后得分差计算训练目标。](assets/labels.png "[图 5，第 16 页](https://aclanthology.org/2026.findings-emnlp.1473.pdf#page=16) · 当检索到三个段落时，构造一个训练标签需要评测四次。不同版本的控制器可以复用这些标签。")

## 实验 {#experiments}

各方法共用同一个检索器，每道题都使用排名前三的相同段落。我们在四个问答基准上测试了 Llama-3.2-1B、Qwen2.5-1.5B 和 Llama-3-8B。在 2WikiMultiHopQA 上，把原文也放进提示词有助于 Llama-3-8B 作答。FCPRAG-Combine 在四个子任务上的宏平均 F1 达到 **47.04**，PRAG-Combine 为 **42.39**。在 PopQA 上使用 Qwen2.5-1.5B 时，PRAG-Combine 得分更高，为 23.01，FCPRAG-Combine 为 20.77。

![常规 RAG、PRAG、DyPRAG 和 FCPRAG 在不同基座模型及问答基准上的 F1，以及提示词附带原文时的结果。](assets/qa.png "[表 2，第 6 页](https://aclanthology.org/2026.findings-emnlp.1473.pdf#page=6) · F1 越高越好，平均排名越低越好。每组基座模型中，蓝色标出最优值，下划线标出次优值。")

### 训练标签的构造方式有多重要？

我们在 HotpotQA 上使用 Qwen2.5-1.5B 和 Parametric-only 模式，固定评分网络的结构，只改变标签的构造方式。单独评估各适配器时，宏平均 F1 为 **32.47**。改用适配器对整个组合的贡献来构造标签后，宏平均 F1 达到 **33.91**，其中比较类问题的提升最大。[表 6](https://aclanthology.org/2026.findings-emnlp.1473.pdf#page=16) 分列了比较类和桥接类问题的结果。

## 项目资源 {#resources}

[代码仓库](https://github.com/ReinerBRO/FCPRAG)中的[示例脚本](https://github.com/ReinerBRO/FCPRAG/blob/main/examples/run_fcprag_pipeline.sh)默认使用 [HotpotQA](https://hotpotqa.github.io/) 的桥接类问题。设置 `DATA_PATH` 和 `MODEL_NAME` 后，运行 `bash examples/run_fcprag_pipeline.sh`。脚本先在本地生成适配器和训练标签，再训练并评估控制器。仓库未附带已训练的适配器和模型检查点。
