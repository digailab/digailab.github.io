## Overview {#overview}

**Which tag would you give a film about a detective stuck in a time loop?** One viewer might pick “sci-fi” for the premise. Another might pick “twist ending” for the final reveal. Both tags fit the plot. To predict which one a viewer will choose, it helps to know how they tagged other films.

PerFit learns to adjust a language model’s hidden states using patterns shared across users and a small set of parameters for each person. On movie tagging, we reached **63.0% accuracy** with **98.44% fewer trainable parameters per user** than OPPU, a method that trains low-rank weight updates in two stages.

## Motivation {#motivation}

### What changes when the model sees your history?

Retrieving past examples can help the model infer a viewer’s tastes. A search for similar plots might also return a dozen time travel films without revealing whether the viewer tends to tag a story by its genre or its ending. We wanted to see which patterns the model picks up when it reads a user’s history.

We ran each query through Llama 2 7B twice, once on its own and once with relevant history retrieved by BM25, a keyword ranking method. At layer 16, we recorded the hidden state of the last input token. For each user, we subtracted the average state without history from the average with history. We call this difference a **personalization shift**.

A few directions accounted for most of the variation across users. In the [analysis of all six tasks](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=18), three directions captured 90% of the variance for movie tagging and four for news categorization. In the news example below, the points lie to the left of the origin and spread out vertically. This pattern suggested that we could learn a common shift and then refine it for each person.

![News categorization shifts cluster to the left of zero and vary along the second principal component.](assets/news-shifts.png "[Figure 2, p. 4, upper left](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=4) · Each point represents one user. The yellow star marks the mean shift on LaMP-2N.")

## Method {#method}

### Adjusting a few coordinates at a time

At selected layers, PerFit projects the hidden state onto a small set of learned directions. It predicts new coordinates along those directions from the current input and adds the resulting change back to the hidden state. The components outside this subspace stay intact. We keep the language model’s weights fixed throughout training.

![A shared shift moves the hidden state to a common starting point. Three arrows show how individual users can then steer it in different directions.](assets/two-stages.png "[Figure 3, p. 6](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=6) · Each user’s adjustment acts on the output of the shared adjustment.")

1. **Learn from the group.** We train both transformations on examples pooled across users. This gives everyone the same first transformation and a starting point for the second.
2. **Adapt to one person.** We keep the first transformation fixed and tune a copy of the second on that person’s history. For movie tagging, the shared transformation uses 32 directions and the personal one uses four.

## Experiments {#experiments}

### How much does the personal adjustment help?

We evaluated Llama 2 7B on six tasks from the time-ordered [LaMP benchmark](https://lamp-benchmark.github.io/). For movie tagging, we trained the shared model on data from 829 users and evaluated personalization on 100 others with long histories. The model chose one of 15 tags for each film, as described in [Table 6](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=27).

Using the shared stage alone gave **46.6% accuracy**. Training a single personal transformation with the combined rank of both stages reached 62.0%. Training the two stages in sequence reached 63.0%. This [ablation study](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=9) shows how much of the gain came from seeing the viewer’s own examples.

![Accuracy and F1 for news and movie tags, rating prediction errors, and trainable parameter counts relative to model size and OPPU.](assets/classification.png "[Table 2, p. 7](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=7) · Arrows show which scores are better. TLE means the run exceeded the time limit. Blue indicates shared parameters and red indicates personal parameters. Bold marks the best scores.")

On news categorization, PerFit achieved higher accuracy than OPPU but slightly lower F1. The two methods tied on both product rating errors. For movie tagging, PerFit reduced trainable parameters by **91.67% in the shared stage** and **98.44% in the personal stage** relative to OPPU.

### Does the advantage carry over to writing?

We used ROUGE-L to compare generated text with each user’s reference. Higher scores indicate longer sequences of matching words in the same order. [Table 3](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=7) gives the results for all three writing tasks. PerFit led on both headline and title generation, while OPPU scored higher on tweet paraphrasing.

| Task | OPPU | PerFit |
| --- | ---: | ---: |
| News headlines | 0.171 | 0.186 |
| Scholarly titles | 0.442 | 0.451 |
| Tweet paraphrasing | 0.483 | 0.472 |

## Resources {#resources}

To reproduce the movie experiment, follow the [repository setup](https://github.com/JiahongLiu21/PerFit) and point the command below to a local Llama 2 7B checkpoint. The repository includes the prepared splits in `data/movie_tagging/`.

```bash
bash run.sh --task_name=movie_tagging --cuda_device=0 \
  --model_path=/path/to/Llama-2-7b-hf
```

The [training script](https://github.com/JiahongLiu21/PerFit/blob/main/run.sh) reuses an existing shared checkpoint and prints the evaluation file path when it finishes. For this task, it intervenes at layers 14 and 15 on the first and last seven input tokens. [Table 9](https://proceedings.iclr.cc/paper_files/paper/2026/file/7a1ac10ea9d98178a389c7fbb3575567-Paper-Conference.pdf#page=30) lists the settings for each task.
