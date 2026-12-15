## Overview {#overview}

**If we double the width of a click predictor, how much of that extra space does it use?** A model can assign hundreds of coordinates to an ad impression while encoding most of the variation along just a few directions.

In collaboration with Tencent, we traced this loss of diversity through individual layers of RankMixer. We designed **RankElastor** to spread feature interactions over more directions and preserve them in the next layer. On Criteo, this raised the area under the ROC curve (AUC) from **0.81375 to 0.81482**.

## Motivation {#motivation}

### Where does a wider model lose information?

Consider the fields describing one impression, such as the device, ad category and time of day. A recommender embeds these fields and groups them into a matrix of tokens. If several tokens point in nearly the same direction, their rows can look different yet carry highly redundant information.

We measure this concentration with **effective rank**. For each example, we divide the sum of squared singular values of its representation matrix by the largest squared singular value. If one direction dominates, the ratio approaches one. If four directions contribute equally and the rest contribute nothing, the ratio is four.

RankMixer alternates between exchanging blocks of coordinates across tokens and applying a feedforward network to each token separately. Measuring rank after both operations exposes a repeating pattern. Mixing raises it, and the feedforward step gives back part of the gain. On Avazu, the final average even drops below the starting value.

![Lines trace average effective rank after each of two mixing steps and two feedforward steps on Criteo and Avazu.](assets/effective-rank.png "[Figure 6, p. 8](https://arxiv.org/pdf/2605.23191#page=8) · Follow the blue line through the two blocks of RankMixer. RankElastor, in orange, retains more of the first increase.")

## Method {#method}

### Let any two coordinates interact

RankMixer exchanges whole blocks according to a fixed permutation. In RankElastor, we flatten the token matrix and learn a dense linear transformation. Each output coordinate can draw on any input coordinate, including one from a different field group. We add the original input through a residual connection, normalize the result and restore the token layout.

### Gate the features inside each token

We give each token two learned projections. One passes through a GELU activation and gates the other by elementwise multiplication. This lets one feature control how strongly another contributes. We project their product back to the token width and add a separate linear path from the input. These multiplicative interactions give the network a way to retain directions that would otherwise shrink.

![RankMixer uses a block transpose and a conventional feedforward network. RankElastor learns a full mixing matrix and combines two projection branches with a gate.](assets/architecture.png "[Figure 3, p. 5](https://arxiv.org/pdf/2605.23191#page=5) · Read from the bottom up. Purple marks trainable components, including the new mixing matrix on the right.")

## Experiments {#experiments}

### Do the changes improve click prediction?

We trained both architectures with two blocks using FuxiCTR and averaged ten random initializations. AUC measures how well the model orders clicked and unclicked impressions. LogLoss penalizes inaccurate click probabilities, especially confident errors.

| Dataset | Model | AUC ↑ | LogLoss ↓ |
| --- | --- | ---: | ---: |
| Criteo | RankMixer | 0.81375 | 0.43799 |
| Criteo | RankElastor | **0.81482** | **0.43730** |
| Avazu | RankMixer | 0.79270 | 0.37218 |
| Avazu | RankElastor | **0.79323** | **0.37196** |

[Table 2](https://arxiv.org/pdf/2605.23191#page=6) reports the full comparison. In the [ablation study](https://arxiv.org/pdf/2605.23191#page=7), removing full mixing reduced Criteo AUC to 0.81413. Replacing the gated network with a standard GELU feedforward network reduced it to 0.81349.

### What does scaling cost?

We varied feedforward width and block count independently. RankElastor kept its lead across the tested sizes. The dense mixing matrix grows quadratically with the number of coordinates per example. In our base configurations, training took about **10–15% longer per epoch** than RankMixer with similar GPU memory use.

![Eight plots compare AUC and LogLoss when increasing feedforward width or the number of blocks on Criteo and Avazu.](assets/scaling.png "[Figure 7, p. 9](https://arxiv.org/pdf/2605.23191#page=9) · The horizontal axis shows dense parameter count relative to each base model. Markers are measurements and dashed lines are fitted trends.")

## Resources {#resources}

The [PyTorch implementation](https://github.com/vasile-paskardlgm/RankElastor) includes a preparation script, `bash 1.prepare.sh`, for [Criteo](https://huggingface.co/datasets/reczoo/Criteo_x1) and [Avazu](https://huggingface.co/datasets/reczoo/Avazu_x4). To trace where rank changes, compare the outputs of `src/Token_Mixing.py` and `src/Token_FFN.py` on the same examples.
