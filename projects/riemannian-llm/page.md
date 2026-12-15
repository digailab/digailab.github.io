## Overview {#overview}

**Should a language model measure similarity the same way when naming a barking animal and when reporting a temperature?** In the first sentence, distinctions between animal names matter. In the second, small differences between numbers may determine the answer.

We developed **rLLM (Riemannian Large Language Modeling)** with colleagues at The Chinese University of Hong Kong, Peking University, Tsinghua University and Kuaishou Technology. The model learns which dimensions to emphasize each time it predicts a token. At 3.8B parameters, this change raised the six-task ChatCORE score after reinforcement learning from 44.8% to **47.8%**.

## Motivation {#motivation}

### What can change with the context?

A Transformer summarizes the preceding text in a hidden vector. A standard language model head compares this vector with every token in the vocabulary using an inner product. The hidden vector changes with each sentence, while the rule for comparing vectors stays fixed.

Imagine two candidates that differ from the current state by the same amount along different axes. A distance that weights both axes equally gives the candidates the same score. If one axis matters more in this context, increasing its weight makes a mismatch along that axis more costly. Our question was whether the model could learn these weights directly from the hidden state.

## Method {#method}

### One set of weights per prediction

We keep the Transformer body unchanged and modify the output head. A small two-layer network with a bottleneck of 64 units reads the current hidden state and produces one weight per dimension. We bound each weight between 0.5 and 1.5. The positive weights form the diagonal of a local metric tensor.

![The standard output head uses an inner product. The rLLM head predicts diagonal weights from the current hidden state and applies them to candidate token distances.](assets/head.png "[Figure 2, p. 4](https://aclanthology.org/2026.findings-emnlp.2087.pdf#page=4) · Every candidate at the same position shares the predicted metric. The next position gets a new set of weights.")

For each candidate, we square the difference in each coordinate, multiply by its weight and sum across coordinates. Smaller weighted distances receive higher scores. A learned scale controls how sharply the model favors its closest candidates.

At a given position, part of the expanded distance depends only on the hidden state. It cancels when we normalize scores across the vocabulary. We can therefore compute the remaining terms with matrix products. The adaptive network adds about **295,000 parameters** to the 3.8B model, or 0.008%.

## Experiments {#experiments}

### Follow the model through three stages

We trained GPT-family models from scratch at 2.8B, 3.8B and 5.0B parameters. We pretrained on FineWeb-Edu, applied supervised fine-tuning (SFT) using SmolTalk, MMLU and GSM8K, and then used GSM8K for reinforcement learning (RL).

Base CORE combines 22 in-context learning tasks. ChatCORE averages six tasks after fine-tuning and RL. Both scores adjust for chance performance. At 3.8B, Base CORE rose from 0.365 to 0.377. At 5.0B the baseline held a small lead after pretraining, 0.376 versus 0.373, and rLLM led after both later stages.

![Bar charts compare the two heads at three model sizes after pretraining, supervised fine-tuning and reinforcement learning.](assets/training.png "[Figure 3, p. 6](https://aclanthology.org/2026.findings-emnlp.2087.pdf#page=6) · Higher scores are better. The dagger marks the unusually low 2.8B baseline after RL, driven by a sharp drop on SpellingBee.")

### Does training on arithmetic help other tasks?

At 3.8B, rLLM scored higher on all six tasks after RL. The largest gap was on HumanEval, a coding benchmark outside the RL training set, where scores rose from 0.085 to 0.140. At 5.0B, rLLM led on four tasks and trailed on GSM8K and SpellingBee.

![For each model size the table compares six individual task scores and their ChatCORE average after reinforcement learning.](assets/tasks.png "[Table 2, p. 7](https://aclanthology.org/2026.findings-emnlp.2087.pdf#page=7) · Bold marks the higher score within each pair. Multiply ChatCORE by 100 for the percentage scale above.")

We also repeated the 2.8B comparison with three training seeds. [Table 8](https://aclanthology.org/2026.findings-emnlp.2087.pdf#page=14) shows why task composition matters. Excluding SpellingBee reduced the mean post-RL advantage from 13.77 to 1.16 percentage points.

## Resources {#resources}

The [official rLLM repository](https://github.com/digailab/riemannianllm) is private. Sign in with an authorized GitHub account to view the code. The paper links below are public.

[Section 3.4](https://aclanthology.org/2026.findings-emnlp.2087.pdf#page=4) gives the metric and scoring equations. [Appendices A and B](https://aclanthology.org/2026.findings-emnlp.2087.pdf#page=12) specify training settings and chance baselines. To compare the adaptive metric with a single fixed set of weights, see the global diagonal head in [Table 3](https://aclanthology.org/2026.findings-emnlp.2087.pdf#page=8).
