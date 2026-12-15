## Overview {#overview}

**If a model takes six silent steps before answering a question, how much does each step add?** Two people walk toward each other along a trail. One walks 15% faster. To find where they meet, it helps to work out the ratio of their speeds and then divide the trail accordingly. A model that repeats the same information at every step has little room for that progression.

We developed **WIDER**, a training objective that encourages successive hidden states to use a broader range of directions. Adding WIDER to SIM-CoT on Qwen3-1.7B raised accuracy on ASDiv-Aug arithmetic problems from 72.35% to **79.19%**. The model kept the same inference procedure.

## Motivation {#motivation}

### Six positions can look like one

Explicit chain-of-thought models write intermediate steps as text. In implicit reasoning, a model can instead pass a sequence of continuous vectors to the decoder. We stack these vectors as rows of a matrix for each question. The rows in the upper heatmap below look almost identical from top to bottom.

![The baseline shows nearly vertical stripes across six latent steps. With WIDER, the color pattern changes from one row to the next.](assets/trajectories.png "[Figure 1, p. 1](https://aclanthology.org/2026.findings-emnlp.1773.pdf#page=1) · Each row represents a reasoning step. Each column averages 48 hidden dimensions, compressing 3,072 dimensions into 64 bins.")

We call this pattern **latent rank collapse**. Many rows can point along almost the same direction even when their lengths differ. To quantify the effect, we measure effective rank, a continuous estimate of how many directions contribute substantially to the trajectory. A value near one means that one direction dominates.

## Method {#method}

### Penalize the direction shared by many steps

1. **Normalize each state.** We divide each row by its length. This gives each step an equal role in estimating a shared direction.
2. **Find a reference direction for this question.** We sum the normalized rows and normalize the result. Components that point the same way reinforce one another. This estimate avoids a full singular value decomposition during training.
3. **Measure the overlap.** We project each normalized state onto the reference and average the squared projections. We hold the reference fixed during backpropagation so that the penalty acts directly on the states.
4. **Keep the original task objective.** We add the weighted penalty to the model’s existing loss. At inference, the model uses its usual latent steps and decoder.

The strength of the penalty matters. In the [StrategyQA experiment](https://aclanthology.org/2026.findings-emnlp.1773.pdf#page=6) with LLaMA-3B and CODI, accuracy peaked at 78.31% with a weight of 0.10. Doubling the weight to 0.20 brought accuracy down to 75.00%.

## Experiments {#experiments}

### Which questions benefit?

We paired CODI and SIM-CoT with LLaMA-3.2-3B-Instruct and Qwen3-1.7B. CODI learns from an explicit reasoning model through self-distillation. SIM-CoT adds supervision for individual steps using an auxiliary decoder during training. For each pair, we kept the data and answer parser fixed while adding WIDER.

Accuracy improved in **15 of 16** comparisons across four benchmarks. The largest gain was 6.84 percentage points on ASDiv-Aug with Qwen3-1.7B and SIM-CoT. On CommonsenseQA, LLaMA-3B with SIM-CoT moved from 79.61% to 79.12%.

![Matched results for CODI and SIM-CoT on StrategyQA, CommonsenseQA, ASDiv-Aug and AQuA with two language models.](assets/reasoning.png "[Table 1, p. 6](https://aclanthology.org/2026.findings-emnlp.1773.pdf#page=6) · Compare each blue row with the row above it. Acc is percentage accuracy, tok is mean generation length and parentheses show relative change.")

These comparisons isolate the effect of WIDER within each implicit method. On the same Qwen3-1.7B arithmetic test, direct answers without a chain of thought reached 85.07%, ahead of both SIM-CoT variants.

### What changes in the later steps?

On ASDiv-Aug with LLaMA-3B and SIM-CoT, we measured effective rank after each additional state. Both trajectories started close together. By step six, effective rank reached **3.817** with WIDER and 1.487 without it. The share of energy in the strongest direction fell from 98.9% to 73.6%.

![The baseline effective rank levels off near 1.5 while WIDER rises from 1.413 at two steps to 3.817 at six.](assets/rank.png "[Figure 6, p. 8](https://aclanthology.org/2026.findings-emnlp.1773.pdf#page=8) · The widening gap shows that later steps contribute much of the additional diversity.")

## Resources {#resources}

The [WIDER repository](https://github.com/whitesweater/WIDER) provides dataset preparation and training scripts. For a matched comparison, run the same launcher with `baseline` and `wider`, using a separate experiment name for each. [Appendix D](https://aclanthology.org/2026.findings-emnlp.1773.pdf#page=15) gives the corresponding accuracy and effective-rank measurements for CODI on LLaMA-3.1-8B.
