## 概览 {#overview}

**连名字都不知道，怎么找到一个人？** 一道关于碧昂丝的问题，可能需要先查一部纪录片的制片人，再去读另一位人物的传记。每找到一条线索，下一步要搜的内容就会改变。

我们设计了 Ψ-RAG，让模型能顺着线索跨文档检索。它把多篇文档的段落组织成一棵树，由语言模型判断何时需要再次搜索。在六个问答基准上，使用摘要的 Ψ-RAG 平均 F1 得分为 **62.77**，HippoRAG 2 为 **55.41**。

## 研究动机 {#motivation}

### 从歌手查到制片人

[论文表 11](https://raw.githubusercontent.com/mlresearch/v306/main/assets/zhao26bk/zhao26bk.pdf#page=26) 记录了这样一道题。有位歌手对碧昂丝影响很大，后来有人为这位歌手拍了一部纪录片。这部片子的制片人曾和谁结婚？

1. 一段资料提到，碧昂丝深受 **迈克尔·杰克逊** 的影响。
2. 另一段资料显示，纪录片 *Michael Jackson: The Life of an Icon* 的制片人是 **戴维·格斯特**。
3. 智能体现在知道该搜谁了。它用格斯特的名字查询配偶信息，找到了提及 **丽莎·明奈利** 的段落。

第一轮检索找到了前两条证据，第二轮才补上最后一环。介绍明奈利的段落提到了格斯特，却几乎没有出现原问题中的关键词。

### 当一种主题占据大多数文档

线索也可能在建索引时就被淹没。如果聚类算法倾向于让各组大小相近，文档较少的主题就容易混入大组。上层摘要一旦略过这个小主题，检索时便很难选中相应的分支。

我们将 50 篇体育报道分别与 5 篇商业、娱乐或科技报道混合。下图展示了三组实验。使用 Ψ-RAG 时，小主题的分支与体育报道的分支重叠得更少。

![上排为 RAPTOR，下排为 Ψ-RAG。下排中商业、娱乐和科技报道的检索路径与体育报道的重叠更少。](assets/imbalanced-corpus.png "[论文图 5，第 6 页](https://raw.githubusercontent.com/mlresearch/v306/main/assets/zhao26bk/zhao26bk.pdf#page=6) · 红叉标出与小主题节点共用同一个父节点的体育主题节点。")

## 方法 {#method}

### 先为整个文档集合建一棵树

我们把文档分成段落，将每段编码成向量，按相似度从高到低处理段落对。两个还未分组的段落组成新组。如果其中一个已经有了归属，就可以把另一个直接接到同一父节点下。两棵子树深度不同时，我们会选择合适的层级连接它们，使所有叶节点到根的距离一致。

通过反复**合并与折叠**，来自不同文档的相关段落可以聚到一起。我们把过大的组拆开，使输入长度适合语言模型的上下文窗口。随后，模型为每个内部节点生成一段摘要或一组关键短语，叶节点则保留原文。

![左侧把跨文档的段落组织成摘要树。右侧的智能体根据已有证据决定继续检索还是回答问题。](assets/tree-retrieval.png "[论文图 2，第 3 页](https://raw.githubusercontent.com/mlresearch/v306/main/assets/zhao26bk/zhao26bk.pdf#page=3) · 左侧为建索引的过程，右侧展示了事实问答和文档概括两种任务。")

### 检索时沿着证据追问

我们从根节点向下搜索，按查询与节点的向量相似度选择分支。同时，BM25 在原文中匹配戴维·格斯特这样的人名。问答实验中，两路检索各取前 10 个候选段落，合并重排后将最相关的 5 段交给智能体。

智能体对照原问题阅读证据，判断能否回答。如果还缺少线索，它会提出更具体的查询。检索次数用尽后，若证据仍然不足，它会说明资料中没有提及答案。

## 实验 {#experiments}

### 哪些任务受益最多？

我们评测了两个单跳问答和四个多跳问答数据集。在 **MultiHop-RAG** 上，摘要版 Ψ-RAG 的 F1 得分为 56.23，HippoRAG 2 为 19.36。在 **HotpotQA** 上，HippoRAG 2 以 75.40 略高于 Ψ-RAG 的 74.59。六项平均分背后，不同任务的收益差异很大。

![六个问答基准的精确匹配率与 F1 得分。最右侧两列分别列出这两项指标的平均值。](assets/qa-results.png "[论文表 2，第 7 页](https://raw.githubusercontent.com/mlresearch/v306/main/assets/zhao26bk/zhao26bk.pdf#page=7) · 末两行依次使用摘要和关键短语，粗体标出各列最高分。")

### 给追问补充上下文有用吗？

在使用关键短语的版本中，我们保留了检索流程，去掉了让智能体给后续查询补充上下文的指令。MuSiQue 上的 F1 从 **47.83 降至 45.82**，MultiHop-RAG 上则只下降了 0.15 分。[论文表 5](https://raw.githubusercontent.com/mlresearch/v306/main/assets/zhao26bk/zhao26bk.pdf#page=8) 展示了四个多跳任务上的对照结果。

## 复现与资源 {#resources}

[代码仓库](https://github.com/Newiz430/Psi-RAG)提供了基准测试配置、已保存的输出和自建索引说明。完成环境配置后，运行 `python main.py --config musique_summary` 即可使用 [MuSiQue 预设配置](https://github.com/Newiz430/Psi-RAG/blob/main/conf/musique_summary.py)。

如需重新生成答案，可启用 `force_qa_from_scratch` 并使用[已发布的索引](https://huggingface.co/Newiz430/Psi-RAG)。如果还想从头构建摘要树，可同时启用 `force_index_from_scratch`。[论文附录 C](https://raw.githubusercontent.com/mlresearch/v306/main/assets/zhao26bk/zhao26bk.pdf#page=22) 列出了实验所用模型、检索次数和提示词。
