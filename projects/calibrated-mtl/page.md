## Overview {#overview}

**If two tasks disagree on a batch of eight images, would they still disagree on the next eight?** A network learning both semantic segmentation and depth estimation receives a gradient from each task. These two directions sometimes oppose each other. A small sample of street scenes can make that disagreement look more frequent than it is across the dataset.

Together with colleagues at the University of Science and Technology of China and Nanyang Technological University, we developed **VarGrad** to calibrate each task’s gradient before a multi-task optimizer combines them. A separate scheduling option lets us choose when to run the full combination step.

## Motivation {#motivation}

### Measure conflict at different batch sizes

We count a conflict whenever two task gradients form an angle greater than 90 degrees. The **conflict ratio** is the fraction of training steps where this happens. On Cityscapes with FairGrad, increasing the batch size from 8 to 48 lowered that ratio from about 0.39 to 0.27. Sampling noise can affect the signal that the optimizer uses to resolve disagreements.

![FairGrad’s conflict ratio falls as batch size grows. A second plot compares how VarGrad and MoCo progress over 200 epochs.](assets/conflict.png "[Figure 2, p. 3](https://openaccess.thecvf.com/content/CVPR2026F/papers/Cao_Towards_Calibrated_Gradient-based_Multi-Task_Learning_CVPRF_2026_paper.pdf#page=3) · At batch size 8, the orange star marks VarGrad and the blue triangle marks MoCo. Lower values are better on both plots.")

Larger batches demand more GPU memory. Even with small batches, we can use each task’s gradient history to guide the next update.

## Method {#method}

### Calibrate each direction before merging

1. **Track change.** For each task, store its previous raw gradient and a running estimate. Subtract the previous raw gradient from the current one to measure the change between steps.
2. **Update the estimate.** Add a scaled version of that difference to the current gradient. Combine the result with the running estimate using momentum. The coefficient controls how much weight the history receives.
3. **Combine the tasks.** Pass the resulting estimates to the chosen optimizer. Each method retains its own rule for selecting the shared update direction.

![Orange and blue task gradients feed a red joint update for MGDA and CAGrad. Dashed arrows show the calibrated directions.](assets/correction.png "[Figure 4, p. 4](https://openaccess.thecvf.com/content/CVPR2026F/papers/Cao_Towards_Calibrated_Gradient-based_Multi-Task_Learning_CVPRF_2026_paper.pdf#page=4) · The lower row illustrates how changing the task gradients can change the joint update.")

### Decide when to run the full optimizer

Computing separate gradients can require multiple backward passes. **Selective Multi-Task Optimization (SMO)** uses task losses to decide when to incur that cost. We use FAMO to derive a weight for each task, then divide the largest weight by the smallest. If the ratio exceeds a threshold, we run the full multi-task update. Otherwise, we backpropagate through the sum of the losses.

## Experiments {#experiments}

### What changes with the same base optimizer?

We evaluated VarGrad on CelebA, QM9, Cityscapes and NYU-v2, averaging results over three random seeds. Our aggregate metric, **Δm%**, measures relative performance against separate single-task models. Lower values are better. Negative values indicate a gain over single-task training on average.

On Cityscapes, we used a SegNet backbone with task-specific attention. [Table 4](https://openaccess.thecvf.com/content/CVPR2026F/papers/Cao_Towards_Calibrated_Gradient-based_Multi-Task_Learning_CVPRF_2026_paper.pdf#page=8) compares each optimizer with and without calibration.

| Optimizer | Original Δm% | With VarGrad Δm% |
| --- | ---: | ---: |
| CAGrad | 11.87 | 9.61 |
| MGDA-R | 6.64 | 5.10 |
| FairGrad | 5.18 | 2.60 |

With FairGrad, relative depth error fell from 32.25 to 30.04 while segmentation mean intersection over union fell from 75.72 to 74.75. On NYU-v2, which adds surface normal prediction, VarGrad reached **−5.85** compared with −4.66 for FairGrad.

### How often do we need a full update?

In a separate Cityscapes experiment, VarGrad with SMO ran the full optimizer on **44.84% of steps** and scored 5.90. FairGrad used it on every step and scored 5.18. This comparison measures how often the expensive operation runs. Elapsed training time also depends on the cost of the remaining steps.

![VarGrad with selective scheduling scores 5.90 and uses full updates on 44.8% of steps. FairGrad scores 5.18 and uses them on every step.](assets/schedule.png "[Figure 5, p. 8](https://openaccess.thecvf.com/content/CVPR2026F/papers/Cao_Towards_Calibrated_Gradient-based_Multi-Task_Learning_CVPRF_2026_paper.pdf#page=8) · Read Δm% on the left axis and the percentage of full updates on the right.")

## Resources {#resources}

The [CVPR Findings supplement](https://openaccess.thecvf.com/content/CVPR2026F/supplemental/Cao_Towards_Calibrated_Gradient-based_CVPRF_2026_supplemental.zip) includes the appendix and Cityscapes code. In `experiments/cityscapes/`, the example `run_vargrad.sh` selects full updates at every step. To study scheduling, compare the two settings of `--use_threshold` in `trainer_vargrad.py` while keeping the seed and batch size fixed.
