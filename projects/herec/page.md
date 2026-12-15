## Overview {#overview}

A reader who usually buys detective novels might want the next book in a favorite series today and a political thriller tomorrow. Both requests start from the same reading history. How can the reader tell a recommender which direction to take?

**HERec gives the reader two choices.** They can decide how much of a list to open up to new items and how far to look beyond familiar interests. We learn a hierarchy of users and items from interactions and text, then use its branches to guide that search.

## Motivation {#motivation}

### What makes a useful surprise?

Suppose we want to recommend a new book about a detective investigating political corruption. A description connects it to both mystery novels and political thrillers. Purchase histories may reveal a more specific connection to readers who enjoy courtroom dramas. For a book with few purchases, the description may be our strongest clue.

We use **hyperbolic space** because it has room for many branches as we move away from the center. A broad interest in fiction can split into increasingly specific preferences. Two readers might like the same genre while following different branches within it. The model learns these groups from data, so it can pick up distinctions that the catalog’s genre labels miss.

## Method {#method}

### Combining reading histories and text

We learn two views of the same user or item. The first describes who interacted with what. The second describes the content and preferences behind those interactions.

![A graph encoder and a profile encoder project users and items into a shared hyperbolic space. Clustering the aligned embeddings yields a tree.](assets/architecture.png "[Figure 2, p. 4](https://arxiv.org/pdf/2411.13865v4#page=4) · The two paths share a geometry. The tree on the right provides the choices for exploration.")

1. **Learn from interactions.** A graph links readers to books they purchased. We aggregate information across the graph and train the model to place an observed book closer to its reader than a sampled alternative.
2. **Align the profiles.** A language model summarizes text such as titles, descriptions and reviews. We encode the resulting profiles, project them to the hyperboloid and minimize the squared hyperbolic distance between each profile and its graph representation.
3. **Build the hierarchy.** We cluster nearby embeddings, compute a hyperbolic center for each group and cluster those centers again. Repeating this process produces a tree with broad groups near the root and specific interests near the leaves.

### Two controls for one list

**Temperature** sets the fraction of recommendations available for replacement. With 20 books and a temperature of 0.5, the implementation can replace up to ten titles. It removes candidates already in the list, so the actual number can be smaller.

**Layer** sets the size of the candidate pool. A high layer number selects a group closer to the leaves. A lower number moves toward the root and brings more branches into reach. In our example, a reader could keep the same ten slots open while widening the search from detective stories to other kinds of fiction.

## Experiments {#experiments}

### Relevance and variety

We evaluated recommendations on Amazon Books, Yelp and Google Reviews. Recall@20 measures the fraction of held-out relevant items in the first 20 results. Div@20 measures the average distance between pairs of recommended items. These metrics answer different questions. A list can span many topics and still miss a reader’s interests.

On Amazon Books, HERec increased Recall@20 from **15.99% to 16.82%** over the hyperbolic baseline HICF. Div@20 rose from **0.5261 to 0.5754**. The improvement depends on the cutoff. On Google Reviews, HERec scored above HICF on Div@20 but below it on Div@10.

![Table comparing seven baselines with HERec across three datasets. HERec has the highest Recall at 20 on all three.](assets/ranking.png "[Table 1, p. 7](https://arxiv.org/pdf/2411.13865v4#page=7) · Ours denotes HERec. Bold marks the highest score in each column for a dataset. Underlining marks the runner-up.")

### Which books benefit most?

We ranked items by their number of training interactions. The most popular 20% form the head, and the remaining 80% form the tail. On Amazon Books, the **relative gain in Recall@20** over HICF was 3.59% for head items and 8.58% for tail items. The same pattern appears on Yelp and Google Reviews in [Table 4](https://arxiv.org/pdf/2411.13865v4#page=9). Text gives the model another way to locate items with sparse interaction histories.

### How far should the search reach?

We fixed the temperature at 0.5 and varied the layer. Moving toward the leaves generally improved recall and reduced diversity. A reader seeking a familiar style and a reader looking to branch out can therefore choose different points on the same curve.

![Five curves for each dataset show how deeper layers generally raise recall and ranking quality while reducing list diversity.](assets/layers.png "[Figure 5, p. 9](https://arxiv.org/pdf/2411.13865v4#page=9) · The horizontal axis moves from broad groups on the left to narrower groups on the right.")

These experiments measure recommendations against historical interactions. Understanding how people use the controls over time requires a longitudinal study.

## Resources {#resources}

The [HERec repository](https://github.com/Martin-qyma/HERec) provides prepared data files and instructions. With the Amazon files in `data/amazon`, compare the saved ranking with a run that explores layer 5.

```bash
python hierarchy.py --mode evaluate --dataset amazon
python hierarchy.py --mode balance --dataset amazon --temperature 0.5 --layer 5
```

The second command samples replacements, so individual lists can vary. For a controlled comparison, hold the embeddings and initial ranking fixed and vary one setting at a time.

Figures and table by Qiyao Ma et al., cropped from the [KDD 2026 paper](https://arxiv.org/pdf/2411.13865v4) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
