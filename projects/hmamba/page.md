## Overview {#overview}

**What should a movie app recommend after a science fiction fan watches a comedy?** The latest choice may signal a new interest. It may also be a brief detour from a preference that spans hundreds of ratings. A useful prediction depends on both the order of those ratings and the relationships among the movies.

We developed **HMamba** to track a sequence of interactions in a space that can represent broad interests alongside individual choices. On MovieLens 1M, HMamba-Full placed the next movie in its top ten for **32.65%** of predictions, compared with 31.21% for Mamba4Rec.

## Motivation {#motivation}

### A viewing history has two kinds of structure

Time gives us a sequence. Genres give us a hierarchy. Two movies can sit far apart in a viewer’s history and still belong to the same branch of that hierarchy. A movie that combines comedy and science fiction can also connect two branches.

Mamba updates a compact state as each new interaction arrives. That makes the work of encoding a history grow linearly with its length at a fixed model size. We wanted to keep this property while giving related movies room to form distinct groups.

Hyperbolic space offers a useful geometric property. The space available around a point grows exponentially with distance. A broad category can sit near the center, with room farther out for many specific titles and the viewers who choose them.

![Two layouts of MovieLens 1M show genres, individual films and viewers in hyperbolic and Euclidean coordinates.](assets/movie-hierarchy.png "[Figure 1, preprint p. 3](https://arxiv.org/pdf/2505.09205#page=3) · Colored points represent movies connected to genre labels. The gray points around the outside represent users.")

## Method {#method}

### From item IDs to a running state

The model receives item IDs in chronological order. The genre labels in the illustration explain the structure we want to learn. The encoder learns from the interactions themselves.

1. **Represent each choice.** We look up a vector for each item. In HMamba-Full, an exponential map places these vectors on a hyperboloid, a curved surface used to model hyperbolic space.
2. **Update the history.** A short convolution combines nearby interactions. A selective state space model then controls which information carries forward. Curvature enters the calculation that converts the continuous state dynamics into a discrete update for each position.
3. **Gate the output.** A second branch transforms the current input and modulates the state space output. This gives the model a way to adjust the contribution of the accumulated history at each step.

![Three interaction histories feed a shared Mamba block containing convolution, a selective state space model and a gate, followed by two scoring options.](assets/architecture.png "[Figure 2, preprint p. 6](https://arxiv.org/pdf/2505.09205#page=6) · Follow the upper branch inside the block for the sequence update and the lower branch for the gate.")

### Two ways to score the next item

**HMamba-Full** ranks candidates by their hyperbolic distance from the encoded history. Closer items receive higher scores. **HMamba-Half** uses a hybrid design with Euclidean dot products for scoring. The linear dependence on history length applies to the sequence encoder. Scoring every candidate also incurs a cost that grows with catalog size.

## Experiments {#experiments}

### Which scoring rule works best?

We evaluated MovieLens 1M and three location-based datasets using one encoder layer and a hidden size of 32. Hit rate at ten (HR@10) measures how often the target appears in the first ten results. NDCG@10 and mean reciprocal rank (MRR@10) also reward earlier hits.

HMamba-Full led on all three metrics on MovieLens 1M, New York and California. On MovieLens 1M its hit rate exceeded Mamba4Rec by **1.44 percentage points**. On New York, the gap was 0.05 percentage points.

![Table of HR, NDCG and MRR at ten for twelve recommendation models, grouped by MovieLens 1M, New York, California and Texas.](assets/ranking.png "[Table 4, preprint p. 17](https://arxiv.org/pdf/2505.09205#page=17) · The two shaded columns compare the Full and Half variants. Red marks the highest score in each row.")

Texas favored HMamba-Half. Its HR@10 reached 0.0483, compared with 0.0474 for HMamba-Full and 0.0450 for Mamba4Rec. This reversal makes the scoring rule worth testing separately on a new catalog.

## Resources {#resources}

The figures and scores above follow the [public preprint](https://arxiv.org/abs/2505.09205). The journal version appears in ACM Transactions on Information Systems, volume 44, issue 5, article 106 (2026). To compare the two variants on [MovieLens 1M](https://grouplens.org/datasets/movielens/1m/), see `hmamba_full.py` and `hmamba_half.py` in the [code repository](https://github.com/CoderPowerBeyond/HMamba). The entry point `run.py` imports the Full variant and reads `config.yaml`.
