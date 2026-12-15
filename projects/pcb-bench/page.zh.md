## 概览 {#overview}

**熟悉电路板设计规则的模型，能看懂一张真实的布局图吗？** 我们用 PCB-Bench 从三个层面考察这个问题。模型先要解释设计规则，再从布局图中辨认局部特征，最后根据整张印制电路板（PCB）的截图判断它的用途。

不同任务适合的模型也不同。在基础图文单选题上，GPT-5 以 **83.26%** 的准确率领先。换成图文填空题，表现最好的是 Gemini-2.5-Pro，准确率为 **84.00%**。即便面对同一块电路板，答好这两类问题也需要不同的推理能力。

## 研究动机 {#motivation}

### 四个接口能告诉我们什么？

观察图 3 最右侧的电路板。沿着下边缘，可以看到四个外形相近的接口。接口旁的标记、上方成组排列的指示灯，以及通向中央芯片的走线，都是判断这块板用途的线索。

![三张 PCB 编辑器截图。最右侧电路板下方并排分布着四个接口，中央有一枚芯片。](assets/board-screenshots.png "[原文图 3，第 6 页](https://proceedings.iclr.cc/paper_files/paper/2026/file/051f3997af1dd65da8e14397b6a72f8e-Paper-Conference.pdf#page=6) · 基准中的三种电路板布局。模型看到的就是设计软件中的这类视图。")

[附录 C.5.3 的案例](https://proceedings.iclr.cc/paper_files/paper/2026/file/051f3997af1dd65da8e14397b6a72f8e-Paper-Conference.pdf#page=38)给出了项目资料中的答案。这是一块千兆以太网交换机主板。GPT-5 认出了交换机，却把速率判断为 10/100 Mbps。GPT-5-nano 则把这几个接口当成开发板的扩展口。前一个回答误判了技术规格，后一个回答连电路板的用途也判断错了。

## 评测设计 {#method}

### 三类任务分别给模型哪些线索？

1. **设计知识。** 我们为 1,800 多道开放题分别编写对应的单选题，共得到约 3,700 道文字题。把两种题型配对，可以观察模型在没有选项提示时能否独立解释设计规则。元件布局和布线都分别考察总体原则与实现细节。
2. **局部读图。** 图文任务包含 300 道单选题、100 道填空题和 100 道开放题。模型需要根据图片识别元件、统计局部特征，或沿着走线追踪连接关系。
3. **整板理解。** 我们从 OSHWHub 收集了 174 个公开项目，每个项目都包含设计文件和说明文档。评测时只向模型展示一张编辑器截图，要求它描述板子的结构、功能或应用场景。模型看不到原理图和项目说明。

### 如何编制题目？

领域专家先拟定覆盖 25 个以上主题的知识大纲。我们按照各个知识点编写题目和参考答案，统一标注格式，再由专家逐轮检查问题是否存在歧义、技术表述是否准确。

![从资料收集到专家拟定大纲、出题、标注和审核的过程。](assets/question-pipeline.png "[原文图 4，第 6 页](https://proceedings.iclr.cc/paper_files/paper/2026/file/051f3997af1dd65da8e14397b6a72f8e-Paper-Conference.pdf#page=6) · 专家先确定要考察的知识点，题目通过审核后才能进入题库。")

## 实验结果 {#experiments}

### 题目变了，模型表现如何变化？

我们逐题独立测试，不给模型提供作答示例。在纯文字布线单选题中，GPT-5 回答总体原则问题的准确率为 **99.16%**，回答实现细节问题的准确率为 **90.17%**。题型相同，仅考察层次改变，准确率就相差 8.99 个百分点。[原文表 2](https://proceedings.iclr.cc/paper_files/paper/2026/file/051f3997af1dd65da8e14397b6a72f8e-Paper-Conference.pdf#page=8)也列出了元件布局任务的分项结果。

图文任务还展示了评价指标对模型排名的影响。在基础布线错误识别子集上，Gemini-2.5-Pro 的准确率达到 100%。对于布局和布线两组开放题，GPT-5 的 BERTScore 都最高。如果改用 Sentence-BERT 相似度衡量回答与参考答案的接近程度，两组任务的第一名都变成了 GPT-5-nano。

![表 3 比较九个模型在图文单选、填空、布线错误识别以及布局和布线开放题上的表现。](assets/multimodal-results.png "[原文表 3，第 8 页](https://proceedings.iclr.cc/paper_files/paper/2026/file/051f3997af1dd65da8e14397b6a72f8e-Paper-Conference.pdf#page=8) · 前三列为百分制准确率，后四列衡量模型回答与参考答案的语义相似度。蓝色标出各列最高分。")

### 如何解读整板描述的分数？

[原文表 4](https://proceedings.iclr.cc/paper_files/paper/2026/file/051f3997af1dd65da8e14397b6a72f8e-Paper-Conference.pdf#page=9)显示，在整板描述任务中，Qwen3-VL-235B-A22B-thinking 获得最高的 BERTScore（0.8293），InternVL-3-78B 获得最高的 F1（0.8849）。即使描述与参考答案的措辞接近，模型仍可能写错交换机的速率。在工程场景中，涉及具体元件和技术规格的判断，还需要逐项对照设计文件核实。

## 复现实验 {#resources}

代码仓库分别为[文字问答](https://github.com/digailab/PCB-Bench/tree/main/Task1-Text-Text-QA_evaluation)、[图文问答](https://github.com/digailab/PCB-Bench/tree/main/Task2-Image-Text-QA_and_CQ_evaluation)和[整板描述](https://github.com/digailab/PCB-Bench/tree/main/Task3-PCB_design_understanding)提供数据、配置文件和运行脚本。比较新模型时，请固定任务、提示格式和评分指标。[附录 C.3](https://proceedings.iclr.cc/paper_files/paper/2026/file/051f3997af1dd65da8e14397b6a72f8e-Paper-Conference.pdf#page=20)列出了实验使用的提示模板。
