## Overview {#overview}

**Can the geometry of language help us fine-tune a model?** HypLoRA learns a low-rank update on a hyperbolic surface, where a tree of related concepts has room to branch.

On GSM8K, HypLoRA raises Qwen2.5-7B’s accuracy from **78.6% to 87.9%**. Both adapters train just 0.71% of the model’s parameters.

## Motivation {#motivation}

### Where do common words sit?

Think of the path from *fruit* to *apple*. One word names a category and the other names a specific example. We asked whether token embeddings carry a geometric trace of this hierarchy.

Across the arithmetic datasets, a few tokens account for many occurrences. In the models we examined, common tokens like *to* and *in* tend to sit closer to the origin. Less frequent tokens like *dog* and *apple* tend to sit farther away.

![Four token groups in LLaMA3-8B have mean norms of 0.353, 0.456, 0.499 and 0.569 as frequency falls.](assets/tokens.svg "Table 1 · Each row shows two examples from a larger group. The reported means cover the entire group.")

![Mean relative hyperbolicity across four models is 0.08 for MAWPS, 0.09 for SVAMP and GSM8K, and 0.10 for AQuA.](assets/delta.svg "Table 2 · Prompt-level measurements averaged across four models. Each reported variation is ±0.01.")

### How tree-like is a prompt?

We measured the distances between token embeddings within each prompt. A perfect tree has relative δ-hyperbolicity of zero. Across four datasets, the average values were **0.08 to 0.10**. This local pattern motivates a hyperbolic adapter. It leaves open how well a single tree describes the full vocabulary.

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

## Experiments {#experiments}

### Arithmetic reasoning

We trained on Math10K and tested on four benchmarks. HypLoRA improved the reported micro-average for all six base models. On Qwen2.5-7B the gain was **7.5 percentage points**. Results varied by task. For example, Gemma3-4B gained 6.6 points on SVAMP and lost 2.6 on MAWPS.

[Arithmetic accuracy · Table 3](tables/arithmetic.md)

### Commonsense reasoning

After training on Commonsense170K, the largest reported average gain was **4.0 percentage points** on LLaMA3-8B. On Qwen2.5-7B, ARC-Challenge improved by 5.5 points while BoolQ fell by 0.6.

[Commonsense accuracy · Table 4](tables/commonsense.md)

The tables reproduce the [published results](https://papers.nips.cc/paper_files/paper/2025/file/2a711847bb13b3c55ad74853b7efd70a-Paper-Conference.pdf#page=8). For Gemma3-4B and Qwen2.5-7B, the HypLoRA averages in Table 4 differ slightly from the means of the displayed scores. We retain the published averages.

### Reproduce the experiments

The [HypLoRA repository](https://github.com/marlin-codes/HypLoRA) includes the adapter, training instructions and scripts for analyzing token frequencies and norms. The study evaluates arithmetic and commonsense reasoning. Performance on code and multilingual tasks remains an open question.
