## Overview {#overview}

**What should a model know about the distance from December to January?** On a number line the two months sit at opposite ends. On a circle they are neighbors. Now give each month a branching hierarchy of events, topics and subtopics. A good representation would preserve both the calendar cycle and the branches attached to it.

In this LoG 2025 position paper, we argue that **the geometry of a foundation model should reflect the relationships it needs to preserve**. We developed this perspective with collaborators at Yale University, The Chinese University of Hong Kong, Xi’an Jiaotong University and Harvard University. We study where geometry matters, how to measure the effects and how to incorporate it into a model.

## Motivation {#motivation}

### Which distance does the model actually use?

Imagine laying a string along a globe between two cities. We can place the globe in three-dimensional Euclidean space and keep the length of the string unchanged. Yet the straight line between the cities now cuts through the globe. A model measuring straight-line distance would underestimate the journey along the surface.

This distinction matters for embeddings. A representation can preserve local steps while changing the shortest distance between faraway points. Adding coordinates can help, but some structures retain distortion even in high dimensions. For a growing complete binary tree, for instance, the lower bound on Euclidean distortion grows with the tree’s depth.

![A branching graph, a grid and a circular arrangement above a curved surface, a plane and a sphere.](assets/structures.png "[Figure 1, p. 1](https://arxiv.org/pdf/2504.08896#page=1) · A hierarchy, a regular grid and a cycle call for different notions of distance.")

## Design choices {#method}

### Three ways to introduce geometry

1. **Adapt a pretrained model.** Keep the backbone and train prompts or low-rank updates in a space suited to the task. A second option is to distill a teacher’s representations into a smaller student that uses a different geometry.
2. **Pretrain in a chosen geometry.** Estimate the structure of the data, then define position, attention, normalization and residual connections consistently in the chosen space. Even a simple sum may need a projection to keep the result on the surface.
3. **Combine geometries.** Give separate attention heads or experts access to different spaces. A router can select experts for each input, or a fusion layer can combine attention maps computed on several manifolds.

![Three architectures show adapters and distillation, a decoder built on a manifold, and a hybrid network with routing.](assets/roadmap.png "[Figure 4, p. 8](https://arxiv.org/pdf/2504.08896#page=8) · From left to right, we can adapt an existing model, pretrain a new one or combine multiple geometries.")

## Evidence {#experiments}

### A controlled test with 96 nodes

We embedded three graphs with 96 nodes each in four spaces, holding the total dimension at six. For the mixed space we allocated three dimensions to a hyperbolic component and three to a spherical one. **Lower distortion** means the embedding more closely preserves distances in the original graph.

| Geometry | Tree | Cycle | Ring of trees |
| --- | ---: | ---: | ---: |
| Euclidean | 0.1036 | 0.1042 | 0.1060 |
| Hyperbolic | **0.0454** | 0.2356 | 0.0736 |
| Spherical | 0.1440 | **0.0011** | 0.1365 |
| Hyperbolic × spherical | 0.0624 | 0.1337 | **0.0686** |

The best choice changed with the graph ([Table 2](https://arxiv.org/pdf/2504.08896#page=5)). The mixed space fit the ring of trees best, just as the calendar example suggests. The difference persisted as we varied the dimension. For the tree, four hyperbolic dimensions gave less distortion than 50 Euclidean dimensions.

![Log-scale distortion curves for trees, cycles and rings of trees across embedding dimensions.](assets/distortion.png "[Figure 5, p. 24](https://arxiv.org/pdf/2504.08896#page=24) · Read each panel vertically at a fixed dimension. The lowest curve identifies the most faithful embedding at that size.")

### Do language models show similar structure?

We built similarity graphs from token embeddings and measured how closely their distances resemble those of a tree. On this measure, called δ-hyperbolicity, a tree scores zero. Across four language models and six corpora the reported means ranged from 0.07 to 0.20 ([Table 1](https://arxiv.org/pdf/2504.08896#page=5)). These measurements motivate testing tree-like geometries in language models. Whether a particular reduction in distortion improves downstream accuracy remains an open question.

## Reading guide {#resources}

[Section 3.1](https://arxiv.org/pdf/2504.08896#page=4) develops the distance argument. For implementation, [Table 4](https://arxiv.org/pdf/2504.08896#page=26) pairs common neural network operations with their manifold counterparts. [Section 5](https://arxiv.org/pdf/2504.08896#page=9) examines the cost of those operations and whether reducing the embedding dimension could offset that cost.
