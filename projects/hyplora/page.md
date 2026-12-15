## Overview {#overview}

**Can the geometry of language help us fine-tune a model?** HypLoRA learns a low-rank update on a hyperbolic surface, where a tree of related concepts has room to branch.

On GSM8K, HypLoRA raises Qwen2.5-7B’s accuracy from **78.6% to 87.9%**. Both adapters train just 0.71% of the model’s parameters.

## Motivation {#motivation}

### Where do common words sit?

Think of the path from *fruit* to *apple*. One word names a category and the other names a specific example. We asked whether token embeddings carry a geometric trace of this hierarchy.

Across the arithmetic datasets, a few tokens account for many occurrences. In the models we examined, common tokens like *to* and *in* tend to sit closer to the origin. Less frequent tokens like *dog* and *apple* tend to sit farther away.

![Token frequencies and embedding norms on GSM8K and AQuA for LLaMA3-8B.](assets/frequency.png "[Figure 1, p. 2](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=2) · Each pair shows the long tail of token counts on the left and frequency by embedding norm on the right. The pattern appears in both datasets.")

We grouped tokens to examine that relationship more closely. In LLaMA3-8B, the group containing *to* and *in* had a mean count of 4,937.4 and a mean norm of 0.353. For the group containing *dog* and *apple*, the corresponding values were 97.1 and 0.569. This is a correlation. Frequency alone cannot tell us how abstract a token is.

![Four token groups in LLaMA3-8B have mean norms of 0.353, 0.456, 0.499 and 0.569 as frequency falls.](assets/tokens.svg "Table 1 · Each row shows two examples from a larger group. The reported means cover the entire group.")

![Mean relative hyperbolicity across four models is 0.08 for MAWPS, 0.09 for SVAMP and GSM8K, and 0.10 for AQuA.](assets/delta.svg "Table 2 · Prompt-level measurements averaged across four models. Each reported variation is ±0.01.")

### How tree-like is a prompt?

We measured the distances between token embeddings within each prompt. A perfect tree has relative δ-hyperbolicity of zero. Across four datasets, the average values were **0.08 to 0.10**. This local pattern motivates a hyperbolic adapter. It leaves open how well a single tree describes the full vocabulary.

![Reference metric spaces and per-model measurements of relative hyperbolicity for four arithmetic datasets.](assets/hyperbolicity.png "[Table 2, p. 6](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=6) · Reference spaces appear on the left and model measurements on the right. For LLaMA3-8B the four means range from 0.06 to 0.08.")

See [Section 4 of the paper](https://arxiv.org/html/2410.04010v2#S4) for the token groups, distance measure and controls.

## Method {#method}

### A low-rank update in Lorentz space

A standard LoRA layer adds a low-rank correction to the output of a frozen weight matrix. HypLoRA keeps the frozen path intact and changes where the adapter computes its correction.

![The frozen path multiplies x by W. The adapter applies exp, LLR and log in sequence. Both outputs add to produce z.](assets/method.svg "The base layer stays in Euclidean space. The adapter takes a round trip through the Lorentz model of hyperbolic space.")

1. **Lift.** The exponential map takes the hidden state from the tangent space onto the hyperboloid.
2. **Adapt.** The direct Lorentz low-rank transform (LLR) applies matrices A and B to the spatial coordinates. It then reconstructs the time coordinate so the point stays on the hyperboloid.
3. **Return.** The logarithmic map brings the result back to the tangent space. The layer adds this correction to the frozen output.

![Equation 9. z equals W times x plus the logarithmic map of the Lorentz low-rank transform BA applied to the exponential map of x.](assets/equation.svg "Equation 9 · The blue term is the trainable adapter branch. K controls the curvature.")

### Why work on the surface?

Mapping a point to the surface and immediately back can cancel the two maps. The update would then behave like ordinary LoRA. Placing the low-rank transformation between them lets the adapter use the geometry of the surface.

### How the input norm changes an update

Consider two inputs pointing in the same direction, one twice as long as the other. In a linear adapter, doubling the input doubles the correction BAx. With HypLoRA, the maps and the low-rank transform together introduce higher-order terms that depend on the input norm. The adapter can therefore adjust the size of its correction according to the distance from the origin. [Proposition 1 and Appendix E](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=9) give the derivation.

For input width d, output width k and rank r, the two small matrices contain r(d + k) weights. The geometric maps add computation, so we also measure inference cost below.

## Experiments {#experiments}

### A worked example

In [Case 2](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=35), a walker needs to log 240 minutes over three weeks and walks on four days each week. How long should each walk last?

| Adapter | Calculation | Minutes per walk |
| --- | --- | ---: |
| LoRA | 240 ÷ 4, omitting the three weeks | 60 |
| HypLoRA | 240 ÷ 3 ÷ 4, first per week and then per day | 20 |

The second answer keeps track of both time scales. The benchmark results below show how the size of the gain varies across models and tasks.

### Arithmetic reasoning

We trained on Math10K and evaluated on held-out problems from four benchmarks. The micro-average gives each test problem equal weight, so the larger datasets have more influence. HypLoRA improved the reported micro-average for all six base models. On Qwen2.5-7B the gain was **7.5 percentage points**. Results varied by task. For example, Gemma3-4B gained 6.6 points on SVAMP and lost 2.6 on MAWPS.

[Arithmetic accuracy · Table 3](tables/arithmetic.md)

![Original arithmetic results for six base models with trainable parameter shares, per-task accuracies, and micro-averages.](assets/arithmetic.png "[Table 3, p. 8](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=8) · GSM8K supplies 46.9% of the test problems. The column headings give the weights of the four datasets.")

### Commonsense reasoning

After training on Commonsense170K, the largest reported average gain was **4.0 percentage points** on LLaMA3-8B. On Qwen2.5-7B, ARC-Challenge improved by 5.5 points while BoolQ fell by 0.6.

[Commonsense accuracy · Table 4](tables/commonsense.md)

![Published results for three base models on eight commonsense benchmarks with the reported average.](assets/commonsense.png "[Table 4, p. 9](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=9) · The eight test sets have comparable sizes. Here the paper reports an average across tasks.")

The tables reproduce the [published results](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=8). For Gemma3-4B and Qwen2.5-7B, the HypLoRA averages in Table 4 differ slightly from the means of the displayed scores. We retain the published averages.

### Curvature and computational cost

We tested two initializations of the learnable curvature parameter K on Gemma3-4B. The Lorentz model has curvature −1/K. Starting at K = 0.5 gave 77.8% micro-average accuracy on arithmetic, compared with 75.8% at K = 1.0. The order reversed on MAWPS, so the best starting value depends on the target task.

![Gemma3-4B curvature ablation and inference costs on A100 GPUs for Gemma-7B and LLaMA3-8B.](assets/efficiency.png "[Table 5 and Figure 2, p. 10](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=10) · The left panel compares initializations. On the right, shorter bars indicate fewer A100 GPU hours for inference.")

For both models in Figure 2, HypLoRA used more inference time than LoRA and less than DoRA. The memory difference was small. On LLaMA3-8B, LoRA allocated 30.12 GB and the exponential/logarithmic version of HypLoRA allocated 30.14 GB. See [Table 10](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=34).

## Reproduction {#resources}

The [code repository](https://github.com/marlin-codes/HypLoRA) organizes the training and evaluation scripts by paper table. After preparing the environment, model weights and datasets as documented there, run the following commands from the repository root for Qwen2.5-7B on arithmetic.

```bash
bash scripts/table3/hyplora/qwen2.5-7b/finetune.sh
bash scripts/table3/hyplora/qwen2.5-7b/eval.sh
```

For commonsense reasoning, switch from `table3` to `table4` in both paths. Match the base checkpoint, evaluation split and batch size when comparing results. This evaluation covers arithmetic and commonsense reasoning. Code generation and multilingual tasks remain open directions.
