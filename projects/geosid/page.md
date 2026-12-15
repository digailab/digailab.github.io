## Overview {#overview}

**How early can a recommender tell two products apart?** Suppose a moisturizer and a sunscreen both start with the same three tokens in a catalog. A model generating one token at a time has to wait for the fourth to distinguish them. When many products share the same prefix, later tokens carry most of the burden.

We developed **GeoSID** to improve the semantic IDs that a generative recommender learns to predict. We adjust the geometry of item representations just before the tokenizer assigns codes. On Amazon Beauty, the RPG recommender retrieved the next item in its top ten **8.25%** of the time, up from **7.63%** with its original IDs.

## Motivation {#motivation}

### A codebook sees only part of an item

A text encoder maps a product description to a vector. A tokenizer then turns the vector into a sequence of codes, its *semantic ID*. Each code comes from a finite set of choices called a codebook.

Text embeddings often concentrate along a few directions. Many items can therefore compete for the same small set of codes. Even when the full vectors look well spread out, the part presented to an individual codebook may still be tightly clustered. We asked what would happen if we adjusted the distribution at each point where the tokenizer actually makes a choice.

## Method {#method}

### Measure concentration from several angles

Our regularizer, **GeoReg**, projects a batch of vectors onto randomly sampled lines. On each line it compares the projected distribution with a Gaussian reference, using a characteristic function to measure differences in shape at multiple frequencies. The reference has the same spread in every direction. We use 256 projections by default and combine their discrepancies into one penalty.

### Choose the right vectors to adjust

1. **Residual quantization.** The first code approximates an item. The next code describes the residual, the part that the first code left unexplained. With RVQ, we normalize the residuals at each level and add a GeoReg penalty for that level to the tokenizer’s training loss.
2. **Product quantization.** RPG rotates the embedding using optimized product quantization (OPQ) and divides it into blocks. Each block supplies a token. We optimize the rotated item vectors directly, applying GeoReg separately to each block. Squared error and cosine penalties keep the results close to the original vectors in position and direction.

![GeoReg operates on the remaining error at each residual quantization level or on individual blocks after OPQ rotation.](assets/tokenizers.png "[Figure 1, p. 4](https://aclanthology.org/2026.emnlp-main.960.pdf#page=4) · Both paths export semantic IDs to the original recommender. Shaping adds work during tokenization and leaves inference unchanged.")

## Experiments {#experiments}

### Does the placement matter?

We ordered each user’s Amazon reviews by time and held out the last item for testing. We retained each backbone’s preprocessing and decoding protocol. For each of Beauty, Toys and Sports, we averaged results over three random seeds.

On Beauty, applying GeoReg to each full vector reduced RVQ Recall@10 from 0.0641 to 0.0637. Applying it at each residual level raised the score to **0.0665**. For RPG, the corresponding scores were 0.0763 without shaping, 0.0809 with global shaping and **0.0825** with blockwise shaping.

![Six density plots show RVQ residuals and RPG blocks before shaping, with global regularization and with local regularization.](assets/projections.png "[Figure 2, p. 7](https://aclanthology.org/2026.emnlp-main.960.pdf#page=7) · The third and sixth panels show the effect of applying GeoReg directly inside the two quantizers on Beauty.")

### Can we tell products apart earlier?

For the 12,101 Beauty products, [Prefix Collision@3](https://aclanthology.org/2026.emnlp-main.960.pdf#page=8) measures how often different items share their first three tokens. It fell from 0.1258 to 0.1159, a **7.87% relative reduction**. Code usage also became more even.

RPG with GeoSID achieved the highest Recall@10 in all three categories. Rank position tells a more nuanced story. On Sports, LETTER-TIGER achieved an NDCG@10 of 0.0292, ahead of 0.0263 for RPG with GeoSID.

![Recall and NDCG at cutoffs five and ten across Beauty, Toys and Sports for item ID models, semantic ID models and GeoSID variants.](assets/ranking.png "[Table 2, p. 7](https://aclanthology.org/2026.emnlp-main.960.pdf#page=7) · Recall counts hits within the cutoff. NDCG rewards placing the correct product closer to the top.")

## Resources {#resources}

[Appendices A and B](https://aclanthology.org/2026.emnlp-main.960.pdf#page=11) give the settings and pseudocode for both tokenizers. The [Amazon Reviews archive](https://cseweb.ucsd.edu/~jmcauley/datasets/amazon/links.html) supplies product metadata and interactions. The [project repository](https://github.com/hexinrong122/GeoSID) currently provides a method overview, with implementation files pending release.
