## Overview {#overview}

**How can we tell which field a paper belongs to when papers on the same problem are several citations away?** A paper on image recognition may cite a general optimization method. A second paper on image recognition may use a different method and share few references with the first.

We built Hypformer to combine the clues in a paper’s immediate neighborhood with evidence from across a graph. We use hyperbolic geometry to represent how topics fit together and linear attention to share information across many nodes. On ogbn-arxiv, Hypformer predicted the primary subject of **73.2%** of test papers correctly.

## Motivation {#motivation}

### Where does a new topic fit?

In the example below, computer vision and natural language processing share a parent in artificial intelligence. Move up one level and both belong to computer science, alongside databases. A useful representation should capture their common ground while leaving room for each field to branch into more specialized topics.

![A tree of research topics places computer vision and natural language processing under artificial intelligence. Colored regions show how subfields nest inside broader fields.](assets/hierarchy.png "[Figure 1, p. 1](https://arxiv.org/pdf/2407.01290#page=1) · An illustrative hierarchy of paper topics. Smaller regions group papers by increasingly specific subjects.")

A tree can gain exponentially many branches with depth. In hyperbolic space, the volume within a given radius also grows exponentially as the radius increases. That gives us room to place related topics near their parent and still separate the branches. The remaining challenge is computational. If every paper scores every other paper, doubling the number of papers quadruples the number of scores.

## Method {#method}

### Keeping each layer in hyperbolic space

We represent each paper as a point on a hyperboloid using the Lorentz model. Its spatial coordinates carry the features. An additional coordinate, called the time-like coordinate, depends on those features and the curvature of the space.

We use two building blocks throughout the encoder. **HTC** learns a linear transformation of the input and constructs a point at the target curvature. It produces the queries, keys and values for attention. **HRC** applies operations such as layer normalization, dropout or an activation function to the spatial coordinates, then recomputes the time-like coordinate so the result stays on the hyperboloid.

![Hypformer maps inputs onto a hyperboloid, applies attention and a feedforward layer, and combines the result with an optional graph neural network.](assets/architecture.png "[Figure 4, p. 6](https://arxiv.org/pdf/2407.01290#page=6) · The Transformer shares information across the input. A parallel graph neural network follows local edges, such as citations.")

### Computing attention without a score for every pair

Each paper contributes a key describing what it matches and a value carrying the information it can share. We first combine keys and values across the batch into a single matrix. Each query then reads from that matrix, with a normalization term computed from the keys.

For a batch of N papers with feature width d, the shared matrix has d × d entries. At fixed width, the work in [Equation 16](https://arxiv.org/pdf/2407.01290#page=6) grows linearly with N. The graph branch also has to process the edges in the input.

## Experiments {#experiments}

### Classifying papers at two scales

We used the [Open Graph Benchmark](https://ogb.stanford.edu/docs/nodeprop/) splits, training on older papers and testing on newer ones. On ogbn-arxiv, the model chose among 40 computer science subjects. On ogbn-papers100M, it predicted one of 172 subjects for the labeled arXiv papers in a network of 111,059,956 papers and 1,615,685,872 citations.

| Test accuracy | ogbn-arxiv | ogbn-papers100M |
| --- | ---: | ---: |
| SGFormer | 72.4 ± 0.3% | 65.8 ± 0.5% |
| Hypformer | 73.2 ± 0.2% | 66.1 ± 0.4% |

Compared with SGFormer, we gained 0.8 percentage points on ogbn-arxiv and 0.3 points on the larger graph. [Table 1](https://arxiv.org/pdf/2407.01290#page=7) also reports results on protein and product networks.

### How much memory does one batch need?

We varied the batch size on Amazon2M while keeping the other settings fixed. At 40,000 nodes, hyperbolic softmax attention used 43.26 GB of GPU memory. Linear attention used **3.11 GB** and could process 200,000 nodes in 14.53 GB.

![GPU memory use rises steeply for softmax attention up to 40,000 nodes. The linear attention curve extends to 200,000 nodes.](assets/memory.png "[Figure 5, p. 8](https://arxiv.org/pdf/2407.01290#page=8) · GPU memory on an NVIDIA A100. Each horizontal unit represents 10,000 nodes in a single batch. Lower is better.")

### When do local edges help?

In our [ablation study](https://arxiv.org/pdf/2407.01290#page=9), removing the graph branch reduced accuracy on the Cora citation network from 85.0% to 64.6%. On Mini-ImageNet, we constructed edges by linking images with similar features. Accuracy reached 87.7% without those edges and 87.4% with them. When a graph comes from the same features the Transformer already sees, the extra links may add little information.

## Resources {#resources}

Our [joint project page with Yale’s Graph and Geometric Learning Lab](https://graph-and-geometric-learning.github.io/projects/hypformer) walks through the equations. The [PyTorch repository](https://github.com/Graph-and-Geometric-Learning/hyperbolic-transformer) includes reusable layers and training scripts. After setup, run the [ogbn-arxiv example](https://github.com/Graph-and-Geometric-Learning/hyperbolic-transformer/blob/master/large/examples/arxiv.sh) from the repository root for a single training run.

```bash
cd large
bash examples/arxiv.sh
```
