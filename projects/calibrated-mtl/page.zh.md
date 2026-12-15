## 概览 {#overview}

**两个任务在一批八张图像上出现了梯度冲突，换八张图像还会冲突吗？** 同时学习语义分割和深度估计时，网络会从每个任务得到一个梯度。这两个梯度有时指向相反的方向。只看一小批街景图像，我们可能会高估这种分歧在整个数据集上出现的频率。

我们与中国科学技术大学和南洋理工大学的研究人员合作提出了 **VarGrad**。它先校准每个任务的梯度，再交给多任务优化器合并。我们还设计了一个可选的调度策略，用来决定哪些训练步需要执行完整的梯度合并。

## 研究动机 {#motivation}

### 批大小如何影响梯度冲突？

当两个任务的梯度夹角大于 90 度时，我们记为一次冲突。发生冲突的训练步占全部训练步的比例就是**冲突率**。在 Cityscapes 上使用 FairGrad 时，批大小从 8 增至 48，冲突率从约 0.39 降至 0.27。可见，采样噪声会影响优化器判断任务冲突时所依据的信号。

![左图中 FairGrad 的冲突率随批大小增加而降低，右图对比 VarGrad 和 MoCo 在 200 个训练轮次中的变化。](assets/conflict.png "[图 2，第 3 页](https://openaccess.thecvf.com/content/CVPR2026F/papers/Cao_Towards_Calibrated_Gradient-based_Multi-Task_Learning_CVPRF_2026_paper.pdf#page=3) · 批大小为 8 时，橙色星形和蓝色三角形分别代表 VarGrad 和 MoCo。两张图中的纵轴数值均越低越好。")

增大批大小需要更多显存。即便每批只有少量样本，我们仍然可以利用各任务在此前训练步中积累的梯度信息。

## 方法 {#method}

### 先校准各任务的梯度，再合并更新方向

1. **记录变化。** 为每个任务保留上一步的原始梯度和一个持续更新的梯度估计值。用当前原始梯度减去上一步的原始梯度，得到相邻两步的变化量。
2. **更新估计值。** 将变化量按比例缩放后加到当前梯度上，再用动量法把结果与历史估计值合并。动量系数控制历史信息所占的权重。
3. **合并各任务的梯度。** 把得到的估计值交给选定的优化器。不同优化器仍按各自的规则确定共享参数的更新方向。

![橙色和蓝色箭头代表两个任务的梯度，红色箭头代表 MGDA 和 CAGrad 各自算出的联合更新方向，虚线表示校准后的方向。](assets/correction.png "[图 4，第 4 页](https://openaccess.thecvf.com/content/CVPR2026F/papers/Cao_Towards_Calibrated_Gradient-based_Multi-Task_Learning_CVPRF_2026_paper.pdf#page=4) · 下排展示各任务的梯度发生变化后，联合更新方向如何随之变化。")

### 哪些训练步需要完整的多任务优化？

分别计算各任务的梯度可能需要多次反向传播。**选择性多任务优化（SMO）** 根据任务损失决定何时付出这部分计算成本。我们用 FAMO 根据损失得到各任务的权重，再用最大权重除以最小权重。如果比值超过阈值，就执行完整的多任务更新。否则，直接对各任务损失之和做一次反向传播。

## 实验 {#experiments}

### 固定基础优化器，校准带来了什么变化？

我们在 CelebA、QM9、Cityscapes 和 NYU-v2 上评估 VarGrad，并对三个随机种子的结果取平均。综合指标 **Δm%** 衡量多任务模型相对于独立单任务模型的性能变化。数值越低越好，负值表示多任务模型平均优于单任务模型。

在 Cityscapes 上，我们采用 SegNet 主干网络，并为各任务配备独立的注意力模块。[表 4](https://openaccess.thecvf.com/content/CVPR2026F/papers/Cao_Towards_Calibrated_Gradient-based_Multi-Task_Learning_CVPRF_2026_paper.pdf#page=8)比较了三种优化器在校准前后的表现。

| 优化器 | 原始 Δm% | 加入 VarGrad 后的 Δm% |
| --- | ---: | ---: |
| CAGrad | 11.87 | 9.61 |
| MGDA-R | 6.64 | 5.10 |
| FairGrad | 5.18 | 2.60 |

在 FairGrad 上加入 VarGrad 后，深度估计的相对误差从 32.25 降至 30.04，分割的平均交并比则从 75.72 降至 74.75。在额外包含表面法向量预测任务的 NYU-v2 上，VarGrad 的 Δm% 为 **−5.85**，FairGrad 为 −4.66。

### 完整更新的频率可以降到多少？

在另一组 Cityscapes 实验中，启用 SMO 的 VarGrad 有 **44.84% 的训练步**执行了完整的多任务优化，Δm% 为 5.90。FairGrad 每一步都执行完整优化，Δm% 为 5.18。这项实验统计了计算成本较高的操作出现的频率。实际训练时长还取决于其余训练步的耗时。

![VarGrad 启用选择性调度后，Δm% 为 5.90，完整更新占比为 44.8%。FairGrad 的 Δm% 为 5.18，每步都执行完整更新。](assets/schedule.png "[图 5，第 8 页](https://openaccess.thecvf.com/content/CVPR2026F/papers/Cao_Towards_Calibrated_Gradient-based_Multi-Task_Learning_CVPRF_2026_paper.pdf#page=8) · 左轴表示 Δm%，右轴表示执行完整更新的训练步占比。")

## 资源 {#resources}

[CVPR Findings 补充材料](https://openaccess.thecvf.com/content/CVPR2026F/supplemental/Cao_Towards_Calibrated_Gradient-based_CVPRF_2026_supplemental.zip)包含论文附录和 Cityscapes 实验代码。在 `experiments/cityscapes/` 目录中，示例脚本 `run_vargrad.sh` 选择了每步都执行完整更新。要考察调度策略的影响，可以固定随机种子和批大小，对比 `trainer_vargrad.py` 中 `--use_threshold` 开启和关闭时的结果。
