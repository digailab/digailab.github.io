## 概览 {#overview}

**侦探困在时间循环里，直到结尾才揭开真相。你会给这部电影打什么标签？** 有人会根据故事设定选“科幻”，有人会因为最后一幕选“反转结局”。两个标签都贴切。要预测某位观众会选哪一个，可以先看看这位观众以往的选择。

PerFit 从多位用户的历史记录中学习如何调整语言模型的隐藏状态，再用少量参数适应每个人的偏好。在电影标签预测任务上，PerFit 的准确率达到 **63.0%**。与分两个阶段学习低秩权重更新的 OPPU 相比，PerFit 为每位用户训练的参数减少了 **98.44%**。

## 研究动机 {#motivation}

### 读过你的历史记录后，模型内部发生了什么变化？

检索过去的例子能帮助模型判断观众的喜好。不过，按剧情相似度找来十几部时间旅行电影，模型也未必能看出这位观众更习惯按题材还是按结局打标签。我们想知道，模型读过用户的历史记录后，从中学到了哪些规律？

我们把每个问题交给 Llama 2 7B 两次。第一次只输入问题，第二次用关键词排序算法 BM25 从该用户的历史记录中检索相关内容，连同问题一起输入。两次都在第 16 层记录最后一个输入词元的隐藏状态。对每位用户，我们分别求出两组状态的均值，用带历史记录的均值减去不带历史记录的均值，把这个差向量称为**个性化偏移**。

[六项任务的分析结果](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=18)显示，少数几个方向就能解释大部分偏移向量的方差。要解释 90% 的方差，电影标签预测只需三个方向，新闻分类只需四个。下图中，新闻分类任务的散点都落在原点左侧，沿纵轴则分散开来。这个现象启发我们先学习用户共有的偏移，再针对个人做调整。

![新闻分类任务中，用户的偏移向量集中在原点左侧，沿第二主成分方向分散开来。](assets/news-shifts.png "[原文第 4 页图 2 左上角](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=4) · 每个点代表一位用户，黄色星号标出 LaMP-2N 上所有用户的平均偏移。")

## 方法 {#method}

### 每次只调整少数几个坐标

在选定的模型层，PerFit 将隐藏状态投影到学得的几个方向上，根据当前输入预测这些方向上的新坐标，再把坐标变化映射回原空间，加到隐藏状态上。这个子空间以外的分量保持不变。整个训练过程中，语言模型自身的权重始终固定。

![共享偏移将隐藏状态移到共同的起点，三条箭头表示不同用户各自的调整方向。](assets/two-stages.png "[原文第 6 页图 3](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=6) · 个人调整以共享调整后的隐藏状态为起点。")

1. **学习群体共性。** 我们汇集多位用户的样本，一起训练前后两次变换。这样，所有用户都能共用第一次变换，第二次变换也有了共同的初始参数。
2. **学习个人偏好。** 我们固定第一次变换，为每位用户复制一份第二次变换的参数，再用各自的历史记录单独微调。在电影标签预测中，共享变换调整 32 个方向，个人变换只需调整 4 个方向。

## 实验 {#experiments}

### 个人调整能带来多大提升？

我们在 [LaMP 基准](https://lamp-benchmark.github.io/)按时间划分的六项任务上评测了 Llama 2 7B。以电影标签预测为例，我们用 829 位用户的数据训练共享模型，再选取另外 100 位历史记录较丰富的用户评测个性化效果。模型要为每部电影从 15 个候选标签中选出一个，数据划分见[原文表 6](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=27)。

只使用共享阶段时，预测准确率为 **46.6%**。将两个阶段的秩相加，把全部容量用于个人变换，准确率为 62.0%。依次训练两个阶段后，准确率达到 63.0%。这组[消融实验](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=9)表明，提升主要来自对观众个人历史的学习。

![新闻分类与电影标签预测的准确率和 F1、商品评分预测误差、可训练参数占模型总参数的比例及相对 OPPU 的降幅。](assets/classification.png "[原文第 7 页表 2](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=7) · 箭头指明指标越高越好还是越低越好，TLE 表示运行超时。蓝色和红色数字分别对应共享阶段和个人阶段，粗体表示最优结果。")

在新闻分类上，PerFit 的准确率高于 OPPU，F1 略低。两种方法在商品评分预测上的两项误差相同。对电影标签预测任务，PerFit 相比 OPPU 在**共享阶段减少了 91.67%** 的可训练参数，在**个人阶段减少了 98.44%**。

### 用来写标题和改写推文，效果如何？

我们用 ROUGE-L 比较生成文本与用户的参考文本。按相同顺序匹配的词占比越高，得分越高。[原文表 3](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=7)显示，PerFit 在生成新闻标题和论文标题时得分更高，OPPU 在改写推文时得分更高。

| 任务 | OPPU | PerFit |
| --- | ---: | ---: |
| 生成新闻标题 | 0.171 | 0.186 |
| 生成论文标题 | 0.442 | 0.451 |
| 改写推文 | 0.483 | 0.472 |

## 资源与复现 {#resources}

复现电影标签预测实验时，先按[代码仓库](https://github.com/JiahongLiu21/PerFit)中的说明配置环境，再将下方命令中的模型路径改为本地 Llama 2 7B 权重所在的目录。仓库已在 `data/movie_tagging/` 下提供划分好的数据。

```bash
bash run.sh --task_name=movie_tagging --cuda_device=0 \
  --model_path=/path/to/Llama-2-7b-hf
```

[训练脚本](https://github.com/JiahongLiu21/PerFit/blob/main/run.sh)会复用已有的共享阶段检查点，并在评测结束后打印结果文件路径。电影标签预测的默认设置是在第 14 和第 15 层调整输入开头和结尾各 7 个词元的隐藏状态。其余任务的设置见[原文第 30 页表 9](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=30)。
