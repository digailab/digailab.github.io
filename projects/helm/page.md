## Overview {#overview}

**How does a language model represent the difference between a subject, biology and photosynthesis?** Each word narrows the topic. In a case study of our 1B-parameter model, the average embedding norm increased from one group of words to the next, placing the more specific terms farther from the origin. The model learned this ordering through next-token prediction.

In collaboration with Yale University’s Graph and Geometric Learning Lab, we developed **HELM**, a family of hyperbolic language models. The dense model, HELM-D, uses a common geometry throughout each decoder block. HELM-MiCE lets a token draw on several experts, each working in a space with its own curvature.

## Motivation {#motivation}

### How much room does a concept need?

A broad subject can branch into many subfields, each with many more specific concepts. In hyperbolic space the available volume grows exponentially with distance from the center, leaving room for these branches to spread apart. Curvature controls how quickly that room grows.

We measured the local geometry of token embeddings from three pretrained language models using 1,000 RedPajama samples. [Figure 1](https://arxiv.org/pdf/2505.24722#page=2) shows a wide range of negative curvature values. This prompted us to ask whether different tokens could benefit from different curvatures within a single layer.

## Method {#method}

### Inside the decoder

We represent each token as a point on a hyperboloid, the surface used in the Lorentz model of hyperbolic space. Each block first mixes information across positions through attention, then transforms each token through a feed-forward network. A Lorentzian residual connection merges each update with its input.

![The HELM decoder alternates normalization, attention and a dense or expert feed-forward layer.](assets/decoder.png "[Figure 3, p. 7](https://arxiv.org/pdf/2505.24722#page=7) · Both variants use Lorentz RMSNorm. The choices in blue and yellow distinguish their attention and feed-forward layers.")

Two operations keep the representations on the surface. **Hyperbolic rotary positional encoding (HoPE)** rotates pairs of spatial coordinates according to token position, letting attention depend on relative distance in the sequence. **Lorentz RMSNorm** normalizes the spatial coordinates and recomputes the remaining coordinate to satisfy the hyperboloid constraint.

### Following a token through the experts

1. A gate scores how well the token matches each routed expert. We activate the two highest-scoring experts alongside one shared expert.
2. We rescale the token for each expert’s curvature. Each expert runs a hyperbolic feed-forward network and maps its output back to the input space.
3. We combine the outputs with a Lorentzian centroid, a weighted average normalized to lie on the hyperboloid. The residual connection then incorporates the original token.

HELM-MiCE also uses **hyperbolic multi-head latent attention (HMLA)**. During generation it caches a compressed key-value representation and a shared positional key. The heads reconstruct the content they need from this compact state.

![Token routing and projection between curvatures on the left, and compressed attention states on the right.](assets/experts.png "[Figure 2, p. 6](https://arxiv.org/pdf/2505.24722#page=6) · MiCE brings expert outputs into a common geometry before merging them. HMLA separates position from content.")

## Experiments {#experiments}

### A matched pretraining comparison

We trained all models from scratch on roughly 5 billion English Wikipedia tokens with the Llama 3.1-8B tokenizer. We matched each baseline to its HELM counterpart in parameter count and training setup. We supplied five examples per question on MMLU and ARC-Challenging and none on the other three benchmarks.

At 1B parameters, HELM-MiCE averaged **24.9% accuracy** across the five tasks, compared with **23.9%** for our DeepSeekV3 baseline. The largest difference was on MMLU, where accuracy rose from 23.6% to 25.9%.

![Multiple-choice accuracy for HELM-D, HELM-MiCE and matched LLaMA and DeepSeekV3 baselines.](assets/accuracy.png "[Table 1, p. 8](https://arxiv.org/pdf/2505.24722#page=8) · Higher accuracy is better. The 115M and 120M rows average three runs. Bold scores mark the best result in each column.")

### What does varying curvature contribute?

At 120M parameters, fixing every expert’s curvature at −1 gave 23.7% mean accuracy. Allowing different curvatures raised it to 24.1%, with gains on four tasks and a small decline on CommonsenseQA ([Table 2](https://arxiv.org/pdf/2505.24722#page=9)). The geometry also has a computational cost. At 1B parameters a training iteration took 119.4 seconds for HELM-MiCE and 83.5 seconds for the baseline ([Table 4](https://arxiv.org/pdf/2505.24722#page=23)).

## Resources {#resources}

The [Yale project page](https://graph-and-geometric-learning.github.io/projects/helm) walks through the architecture. In the [code repository](https://github.com/Graph-and-Geometric-Learning/helm), `helm/utils/prep_data.py` prepares the English Wikipedia snapshot `20231101.en`. The example `example/train_mice_120M.sh` shows the routing settings for the smaller model. [Table 3](https://arxiv.org/pdf/2505.24722#page=10) gives the word groups and norms from the opening example.
