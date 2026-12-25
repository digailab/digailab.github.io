## Overview {#overview}

We introduce the **Lorentz Busemann Language Model (LBLM)**, a hyperbolic LLM that retains a standard Euclidean Transformer backbone and places learnable hyperbolic token embeddings only at the output layer. Across 0.3B–1.4B parameters, LBLM improves seven-benchmark mean accuracy by up to **7.8% relative** over a matched Euclidean baseline with at most **5.0% training overhead**, while achieving at least **5.3× the training throughput** and **2.8× the inference throughput** of fully hyperbolic HELM.

![Overview of LBLM showing (a) Lorentz Busemann Logit scoring using normalized hidden states as boundary directions and (b) Curvature Learning Riemannian Adam updating spatial coordinates and rescaling the first moment across curvature changes.](assets/framework.svg "[Figure 1](https://openreview.net/pdf?id=mEClfxTXs7) · LBLM leaves the Transformer backbone unchanged. (a) LBL scores learnable hyperbolic token embeddings along the boundary direction of the normalized hidden state. (b) CRAdam keeps spatial coordinates intact and preserves first-moment metric norms when curvature updates.")

## Motivation {#motivation}

Evidence for hierarchical, non-Euclidean structure in LLMs primarily concerns token embeddings and final hidden states—the two representations that meet at the output layer. Making every Transformer layer hyperbolic, as in [HELM](https://digailab.github.io/projects/helm/), incurs heavy training and decoding overhead.

On the other hand, naively combining a Euclidean backbone with a hyperbolic output layer requires applying the exponential map to every hidden state before scoring the vocabulary, which introduces extra geometric computation, finite-precision instability, and sensitivity to hidden-state scaling. LBLM avoids mapping hidden states into hyperbolic space altogether by using normalized hidden states directly as boundary directions at infinity.

## Method {#method}

LBLM preserves a standard Transformer backbone and replaces only the output layer and its optimizer with **Lorentz Busemann Logit (LBL)** and **Curvature Learning Riemannian Adam (CRAdam)**.

### Lorentz Busemann Logit (LBL)

![Geometric illustration of LBL on the hyperbolic disk, showing horosphere level sets centered at the boundary direction and Riemannian gradients pointing along geodesics.](assets/horosphere-side.png "[Figure 2](https://openreview.net/pdf?id=mEClfxTXs7) · Tokens on the same horosphere share the same Busemann logit; the Riemannian gradient moves embeddings along geodesics orthogonal to the horospheres.")

Each vocabulary token is represented as a learnable point on the Lorentz hyperboloid with negative curvature, while the normalized final hidden state defines a boundary direction at infinity. LBL scores each token with the scaled negative Busemann function along this boundary direction, controlled by a shared learnable scale parameter.

Because the boundary direction depends only on the normalized hidden state, LBL eliminates per-token exponential maps, is invariant to hidden-state norms, and retains the same dominant matrix multiplication as a standard linear output layer. Geometrically, the logit level sets are horospheres centered at the boundary direction, and the Riemannian gradient points along geodesics toward that direction.

### Curvature Learning Riemannian Adam (CRAdam)

To jointly optimize the hyperbolic token embeddings and learnable curvature, CRAdam stores only the spatial coordinates (matching a Euclidean output layer in parameter count) and performs Riemannian Adam updates on the Lorentz manifold. Whenever the curvature updates, CRAdam keeps the spatial coordinates fixed, recomputes the time coordinate to stay on the updated manifold, and rescales the radial component of the first moment to preserve its Riemannian norm—avoiding repeated logarithmic and exponential round trips through the origin tangent space.

## Experiments {#experiments}

### Pretraining across model scales

We pretrain LBLM and a matched Euclidean baseline from scratch at four scales—Depth 12 (0.3B), Depth 16 (0.5B), Depth 20 (0.9B), and Depth 24 (1.4B)—under identical Transformer backbones, token budgets (12× scaling parameters), and hyperparameters across three random seeds `{41, 42, 43}` on seven benchmarks: ARC-Easy, ARC-Challenge, COPA, CommonsenseQA, OpenBookQA, BoolQ, and BigBench-Language.

[Pretraining accuracy across 0.3B–1.4B scales · Table 1](tables/pretraining.md)

LBLM improves mean accuracy at every scale by **+4.0% to +7.8% relative** and consistently lowers validation bits per byte (BPB) with nearly identical training cost. In a further single-seed scale-up to **Depth 32 (2.82B parameters, 20.13B tokens)**, LBLM raises seven-benchmark average accuracy from **47.1%** to **53.9%** (+6.8 points), and width ablations at Depth 12 across aspect ratios 32, 64, and 96 confirm consistent gains as model width grows.

![Three-panel comparison of (a) Depth 12 validation BPB, (b) end-to-end training hours across depths 12 to 24, and (c) inference throughput in tokens per second across depths 12 to 20.](assets/performance-efficiency.png "[Figure 3](https://openreview.net/pdf?id=mEClfxTXs7) · LBLM reaches lower validation BPB (0.853 vs. 0.890 for Euclidean and 1.405 for HELM at Depth 12) while keeping training time close to Euclidean and decoding 2.8–3.2× faster than HELM.")

### Ablations on logits and Riemannian optimization

We ablate both components at Depth 12 across three seeds. Compared with Busemann multinomial logistic regression (BMLR and parameter-matched BMLR-PM), LBL removes sensitivity to pre-map hidden-state scaling (`32.24%`–`39.98%`) and reaches **41.78%** with flat peak additional CUDA memory and higher forward throughput.

[Comparison of LBL with BMLR variants at Depth 12 · Table 6](tables/bmlr.md)

Comparing CRAdam against Euclidean Adam, Bdeir-RAdam, fixed-curvature CRAdam, and CRAdam without moment transition confirms that both Riemannian updates and norm-preserving moment transitions are essential, achieving **41.78%** while cutting peak additional memory and update latency roughly in half relative to Bdeir-RAdam.

[Optimization strategy ablation at Depth 12 · Table 8](tables/cradam.md)

![Four-panel efficiency benchmark in one row across hidden dimensions 1024 to 8192 comparing (a–b) Euclidean, BMLR, and LBL peak CUDA memory and token throughput, and (c–d) CRAdam vs. Bdeir-RAdam memory and update latency.](assets/ablation-efficiency.png "[Figure 6](https://openreview.net/pdf?id=mEClfxTXs7) · LBL keeps peak additional CUDA memory nearly flat across hidden dimensions while outperforming BMLR in throughput; CRAdam cuts both memory and step latency roughly in half compared with Bdeir-RAdam.")
