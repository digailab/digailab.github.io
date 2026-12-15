## 概览 {#overview}

**词元之间的几何关系，能帮助大模型微调吗？** HypLoRA 在双曲面上学习低秩更新。空间向外扩张时，层次结构中的不同分支也有了更多伸展的余地。

在 GSM8K 上，HypLoRA 将 Qwen2.5-7B 的准确率从 **78.6% 提升到 87.9%**。两种适配器都只训练模型中 0.71% 的参数。

## 研究动机 {#motivation}

### 常见的词离原点有多远？

从 *fruit* 到 *apple*，我们从一个类别走到了一个具体的例子。词元的嵌入向量能否反映这种层次关系？

在算术推理数据集中，少量词元出现得格外频繁。我们观察到，*to* 和 *in* 等高频词元的嵌入通常更靠近原点，*dog* 和 *apple* 等较少出现的词元则往往离原点更远。

![GSM8K 与 AQuA 数据集上 LLaMA3-8B 的词频分布及词元范数与词频的关系。](assets/frequency.png "[论文图 1，第 2 页](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=2) · 每组左图展示长尾分布，右图按嵌入范数汇总词频。横向对比能看到两个数据集上的共同趋势。")

为了看清这种关系，我们把词元分为四组。以 LLaMA3-8B 为例，包含 *to* 和 *in* 的一组平均出现 4,937.4 次，平均范数为 0.353。包含 *dog* 和 *apple* 的一组只出现了 97.1 次，平均范数却达到 0.569。这个比较描述了两者之间的相关性，不能单凭词频判断一个词的抽象程度。

![LLaMA3-8B 的四组词元平均出现频次逐组下降，平均嵌入范数从 0.353 升至 0.569。](assets/tokens-zh.svg "表 1 · 每行只列两个示例词元，平均频次和范数按照该组的全部词元计算。")

![四个模型的平均相对双曲性在 MAWPS 上为 0.08，在 SVAMP 和 GSM8K 上为 0.09，在 AQuA 上为 0.10。](assets/delta-zh.svg "表 2 · 先在单条提示内测量，再对四个模型取平均。各项的报告波动均为 ±0.01。")

### 一条提示里的词元有多像一棵树？

我们测量了每条提示内部的词元嵌入距离。理想树的相对 δ 双曲性为零。四个数据集上的平均值在 **0.08 到 0.10** 之间。这种局部结构启发我们用双曲空间设计适配器。至于整个词表能否用一棵树描述，还需要另外验证。

![相对双曲性的参照值以及四个语言模型在四项算术推理数据上的逐项测量。](assets/hyperbolicity.png "[论文表 2，第 6 页](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=6) · 左表给出参照空间，右表按模型和任务分列结果。LLaMA3-8B 在四个任务上的均值范围为 0.06 至 0.08。")

词元分组、距离定义和对照实验见[论文第 4 节](https://arxiv.org/html/2410.04010v2#S4)。

## 方法 {#method}

### 在洛伦兹空间做低秩更新

标准 LoRA 在冻结权重矩阵的输出上加一个低秩修正项。HypLoRA 保留冻结分支，将修正项的计算移到双曲面上。

![输入 x 一路经过冻结权重 W，另一路依次经过指数映射、洛伦兹低秩变换和对数映射。两路相加得到 z。](assets/method-zh.svg "基础层在欧氏空间中计算，适配器则通过洛伦兹模型进入双曲空间，完成更新后再返回。")

1. **映射到曲面。** 指数映射将隐藏状态从切空间送到双曲面上。
2. **在曲面上更新。** 洛伦兹低秩变换（LLR）用矩阵 A 和 B 变换空间坐标，再根据变换结果重建时间坐标，使点仍落在双曲面上。
3. **映射回切空间。** 对数映射将更新结果送回切空间，随后与冻结分支的输出相加。

![公式 9。输出 z 等于 Wx 加上适配器修正项。修正项由指数映射、洛伦兹低秩变换和对数映射依次计算得到。](assets/equation.svg "公式 9 · 蓝色部分表示可训练的适配器分支。K 控制曲率。")

### 为什么要在曲面上计算？

如果把一个点映射到双曲面后立刻映射回来，两次映射就会相互抵消，更新也可能退化为普通 LoRA。HypLoRA 把低秩变换放在两次映射之间，让双曲几何直接参与计算。

### 向量的长度怎样影响更新？

考虑方向相同、长度相差一倍的两个输入。在线性分支中，把输入放大到两倍，低秩修正项 BAx 也会放大到两倍。在 HypLoRA 中，映射和低秩变换的组合会引入依赖输入范数的高阶项。模型因此可以根据输入离原点的距离来调整修正幅度。[命题 1 和附录 E](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=9) 给出了推导。

如果输入维度为 d，输出维度为 k，秩为 r，两个小矩阵只需 r(d + k) 个权重。额外的几何映射会消耗计算时间。我们在下方分别报告了准确率和推理开销。

## 实验 {#experiments}

### 一道需要保留时间条件的题

在[案例 2](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=35) 中，一个人需要累计步行 240 分钟，计划连续三周、每周走四天。每天应走多久？

| 模型 | 计算过程 | 每天用时 |
| --- | --- | --- |
| LoRA | 240 ÷ 4，遗漏三周这个条件 | 60 分钟 |
| HypLoRA | 240 ÷ 3 ÷ 4，先算每周，再算每天 | 20 分钟 |

两次回答的差别在于能否保留三周这个条件。下面的评测表明，这种差别在不同模型和任务上的幅度并不相同。

### 算术推理

我们在 Math10K 上训练，用四个基准中与训练集不重叠的题目评测。微平均给每道测试题相同的权重，所以题量更大的数据集对结果影响更大。六个基础模型的微平均准确率均有提升，其中 Qwen2.5-7B 提升了 **7.5 个百分点**。具体任务的表现有所差异，例如 Gemma3-4B 在 SVAMP 上提升了 6.6 个百分点，在 MAWPS 上下降了 2.6 个百分点。

[算术推理准确率 · 表 3](tables/arithmetic.md)

![算术推理完整结果，含各模型可训练参数占比、四个基准准确率和微平均值。](assets/arithmetic.png "[论文表 3，第 8 页](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=8) · GSM8K 占测试题的 46.9%。表头括号给出了各任务的权重。")

### 常识推理

在 Commonsense170K 上训练后，LLaMA3-8B 的平均准确率提升幅度最大，达到 **4.0 个百分点**。Qwen2.5-7B 在 ARC-Challenge 上提升了 5.5 个百分点，在 BoolQ 上下降了 0.6 个百分点。

[常识推理准确率 · 表 4](tables/commonsense.md)

![三个基础模型在八个常识推理任务上的结果和报告的平均值。](assets/commonsense.png "[论文表 4，第 9 页](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=9) · 八个任务的样本规模接近，论文在这里使用各任务准确率的平均值。")

以上数据来自[正式论文](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=8)。表 4 中 Gemma3-4B 和 Qwen2.5-7B 的 HypLoRA 平均值与展示的各项分数直接求均值略有差异，页面保留论文报告值。

### 曲率与计算开销

我们比较了 Gemma3-4B 在两种初始化下的表现。洛伦兹模型的曲率为 −1/K。当 K 从 0.5 初始化时，算术推理微平均准确率为 77.8%，从 1.0 初始化时为 75.8%。MAWPS 上的顺序恰好相反，因此选择初值时还要看目标任务。

![Gemma3-4B 曲率初值对照以及 Gemma-7B、LLaMA3-8B 在 A100 上的推理 GPU 小时数。](assets/efficiency.png "[论文表 5 和图 2，第 10 页](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=10) · 左侧是曲率参数对照，右侧给出了四个基准上的推理 GPU 小时数，越低越省时。")

在图 2 的两组模型中，HypLoRA 的推理耗时介于 LoRA 和 DoRA 之间。投影带来了额外的计算量，但显存变化很小。例如，在 LLaMA3-8B 上，LoRA 和使用指数、对数映射的 HypLoRA 分别分配了 30.12 GB 和 30.14 GB 显存，详见[表 10](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=34)。

## 复现实验 {#resources}

[项目代码](https://github.com/marlin-codes/HypLoRA)按论文表格组织训练和评测脚本。先按照仓库说明准备环境、模型和数据，再从仓库根目录运行下面两条命令，复现 Qwen2.5-7B 的算术推理实验。

```bash
bash scripts/table3/hyplora/qwen2.5-7b/finetune.sh
bash scripts/table3/hyplora/qwen2.5-7b/eval.sh
```

复现常识推理实验时，将脚本路径中的 `table3` 换成 `table4`。比较结果时，请保持基础模型、数据划分和评测批量大小一致。这组实验聚焦算术与常识推理，代码和多语言任务仍待进一步验证。
