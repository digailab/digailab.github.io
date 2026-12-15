## Overview {#overview}

**How much can the starting weights change what a model learns from a street scene?** Consider a network that labels every pixel and estimates its distance from the camera. Both tasks update the same encoder. With the image order fixed, even a small change in initialization can shift the balance between tasks.

We developed **Curvature-Guided Parameter Initialization (CPI)** with colleagues at Nanyang Technological University, the Jinan-NTU Green Technology Research Institute and Huawei. CPI uses a short warm-up to adjust the shared weights. The chosen multi-task optimizer then trains the model with its usual update rule.

## Motivation {#motivation}

### Isolate the effect of initialization

Changing the random seed can affect several parts of training. To isolate the starting weights, we fixed a seed and added a small perturbation to the initial parameters. We tried ten directions, each with a length of 0.0001, and trained each model independently under the same conditions.

On Cityscapes, some perturbations improved the final balance between tasks. Others made it worse. Can we find a better nearby starting point before committing to a full training run?

![Two plots show ten perturbations per seed, with both better and worse results around each reference circle.](assets/perturbations.png "[Figure 3, p. 4](https://luckiligent.github.io/assets/files/CPI_NeurIPS2026.pdf#page=4) · The dashed circle marks each seed’s original result. Points closer to the center indicate a better trade-off.")

## Method {#method}

### Probe how each loss bends

Gradients describe the slope of a task’s loss. Curvature measures how quickly that slope changes. Under the local conditions in our analysis, moderate positive curvature supports stable early steps on a weighted combination of task losses. We use this result to guide the search near initialization.

![A dotted warm-up path connects the random start to a new initialization, where a dashed training path begins.](assets/warmup.png "[Figure 1, p. 2](https://luckiligent.github.io/assets/files/CPI_NeurIPS2026.pdf#page=2) · The two paths separate the adjustment to the starting weights from standard multi-task training.")

1. **Measure local curvature.** For each task, we compare gradients at the current weights and after a small step in a random direction. We project the difference onto that direction and divide by the step size. We average five probes per task.
2. **Choose a direction.** We repeat the curvature estimate on opposite sides of the current point. The difference tells us how the estimate changes. CPI favors moves that reduce negative curvature or temper very large positive curvature.
3. **Limit changes in loss.** For each task, we remove the part of its proposed move that points along its gradient. This keeps the first-order effect of that move on its own loss small. We sum the projected moves to update the shared weights.

The warm-up lasts at most one epoch and can end early when successive updates remain small. On CelebA and QM9, tasks with similar gradients share some of the computation.

## Experiments {#experiments}

### Compare the same optimizer with two starts

We report **Δm%**, the mean relative change in performance against separate single-task models, accounting for whether each metric measures accuracy or error. Lower values indicate a better balance. A negative value means the shared model outperformed the single-task models on average.

We reproduced FairGrad and compared it with CPI-FairGrad. The three-seed averages come from [Table 4](https://luckiligent.github.io/assets/files/CPI_NeurIPS2026.pdf#page=9) and [Tables 5 and 6](https://luckiligent.github.io/assets/files/CPI_NeurIPS2026.pdf#page=15).

| Benchmark | Tasks | FairGrad-R | CPI-FairGrad |
| --- | --- | ---: | ---: |
| Cityscapes | Segmentation and depth | 4.23 | 2.74 |
| NYU-v2 | Segmentation, depth and surface normals | −4.77 | −5.82 |
| CelebA | 40 binary attributes | 1.09 | 0.52 |
| QM9 | 11 regression targets | 59.9 | 55.2 |

On Cityscapes, relative depth error fell from 31.47 to 28.94, while segmentation mean intersection over union moved from 74.61 to 73.76. The aggregate score captures the trade-off between these changes.

### Does the pattern hold across seeds?

In a separate experiment, we paired runs for five seeds. On Cityscapes, CAGrad improved with CPI for every seed shown. FairGrad improved for four, with seed C favoring the original start.

![Paired bars for FairGrad and CAGrad on Cityscapes and NYU-v2 across seeds A through E.](assets/paired.png "[Figure 4, p. 9](https://luckiligent.github.io/assets/files/CPI_NeurIPS2026.pdf#page=9) · Solid bars show the original method. Hatched bars show the same method with CPI. Lower Δm% is better.")

## Resources {#resources}

[Algorithm 1](https://luckiligent.github.io/assets/files/CPI_NeurIPS2026.pdf#page=5) gives the warm-up loop. [Appendix A](https://luckiligent.github.io/assets/files/CPI_NeurIPS2026.pdf#page=14) details the training settings and task grouping. [Figure 6](https://luckiligent.github.io/assets/files/CPI_NeurIPS2026.pdf#page=16) compares the extra initialization time with full training time, from 0.10% on Cityscapes to 3.55% on CelebA.
