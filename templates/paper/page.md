## Overview {#overview}

HypLoRA learns a low-rank update on a hyperbolic surface, where a tree of related concepts has room to branch.

## Motivation {#motivation}

Think of the path from *fruit* to *apple*. One word names a category and the other names a specific example. We asked whether token embeddings carry a geometric trace of this hierarchy.

## Method {#method}

1. **Lift.** The exponential map takes the hidden state from the tangent space onto the hyperboloid.
2. **Adapt.** The direct Lorentz low-rank transform (LLR) applies matrices A and B to the spatial coordinates. It then reconstructs the time coordinate so the point stays on the hyperboloid.
3. **Return.** The logarithmic map brings the result back to the tangent space. The layer adds this correction to the frozen output.

## Experiments {#experiments}

On GSM8K, the accuracy of Qwen2.5-7B rose from **78.6% to 87.9%**. The table shows two models from [Table 3 of the paper](https://arxiv.org/html/2410.04010v2#S5.T3).

[Arithmetic accuracy](tables/results.md)
