## Overview {#overview}

**Which parts of a graph model should clients share?** In FlatLand, each client learns a curved space that fits its own graph. The clients share the weights that act on spatial coordinates and keep the weights tied to local geometry.

On the Cora citation network split among 20 clients, FlatLand reached **82.49%** node classification accuracy. A Euclidean model using the same parameter split reached **76.23%**.

## Motivation {#motivation}

### A paper with three links

Imagine that two research libraries each maintain a citation graph. One library holds a few widely cited surveys and many papers with just one or two links. In the other library, most papers have about the same number of links. A paper with three links plays a different role in each collection.

In federated learning, each library trains a model locally and sends updates to a server. Averaging every weight can blur distinctions between the two graphs. We asked whether the geometry of each graph could tell us which weights to keep local.

![Three CiteSeer clients have different degree distributions. A vector maps to different heights on three Lorentz surfaces.](assets/figure-1.png "[Figure 1, page 1](https://raw.githubusercontent.com/mlresearch/v306/main/assets/liu26b/liu26b.pdf#page=1) · The stars mark the same degree in three client graphs and illustrate how the choice of curvature changes its representation.")

### How much room does a hierarchy need?

In a branching network, the number of nodes can grow rapidly with distance from a hub. Hyperbolic space gives those nodes more room. The more negative the curvature, the faster the available space grows with distance. We measured curvature on client subgraphs of citation and product networks and found substantial variation even among clients drawn from the same graph.

## Method {#method}

### One shared transformation, several local geometries

We use the Lorentz model of hyperbolic space. Each point has spatial coordinates and an additional *time-like coordinate*. This coordinate describes the point’s height on a hyperboloid. The term comes from geometry and does not refer to a timestamp.

![Clients estimate curvature, train in separate Lorentz spaces and send only shared parameters to a central server.](assets/figure-3.png "[Figure 3, page 5](https://raw.githubusercontent.com/mlresearch/v306/main/assets/liu26b/liu26b.pdf#page=5) · Each client keeps the colored parameters and its scale K. The server averages the shared parameters in beige.")

1. **Fit a surface.** Each client estimates the average Forman–Ricci curvature of its graph to initialize a positive scale K. The surface has curvature −1/K. The client updates K as it learns to predict labels.
2. **Split each layer.** A local vector of weights acts on the time-like coordinate. A shared matrix acts on the spatial coordinates. The layer adds these contributions, then reconstructs the output height using the client’s current K.
3. **Exchange the shared matrices.** The server averages the uploaded matrices, weighting each update by the client’s data size. Each client combines the result with its own weights and scale for the next round.

This split lets the server aggregate updates directly. Clients can use the same averaged matrix on surfaces with different curvatures, without a separate computation to estimate how similar every pair of clients is.

## Experiments {#experiments}

### Does geometry explain the gain?

We partitioned each citation network into disjoint subgraphs and assigned each to a client. We measured node classification accuracy across clients and summarized five trials. The Euclidean ablation, FlatLand (E), retains the parameter split. Comparing it with the full model isolates the effect of changing the underlying geometry.

| Network | Clients | FlatLand (E) | FlatLand | Gain (points) |
| --- | ---: | ---: | ---: | ---: |
| Cora | 10 | 78.53% | 80.46% | +1.93 |
| Cora | 20 | 76.23% | 82.49% | +6.26 |
| CiteSeer | 10 | 70.68% | 73.90% | +3.22 |
| CiteSeer | 20 | 66.29% | 72.24% | +5.95 |

In both networks the gap widened at 20 clients. [Table 4, page 8](https://raw.githubusercontent.com/mlresearch/v306/main/assets/liu26b/liu26b.pdf#page=8) reports the standard deviations and additional baselines.

### What should stay local?

On Cora with 20 clients, fixing a single curvature for all clients reduced accuracy to **78.83%**. Averaging the time-like weights as well as the spatial weights reduced it to **71.76%**. Starting every client at the same curvature and then letting it learn its own value yielded **81.91%**. The ability to adapt mattered more here than the precise starting value.

![Table 8 compares personalization, curvature and initialization variants on Cora and CiteSeer with 20 clients.](assets/table-8.png "[Table 8, page 33](https://raw.githubusercontent.com/mlresearch/v306/main/assets/liu26b/liu26b.pdf#page=33) · Mean accuracy in percent. The row w/o DS shares both weight blocks. The row w/o TS fixes the same curvature across clients.")

The benefit varies by graph. On Amazon Photo with 20 clients, FedGTA reached 92.61% and FlatLand reached 91.06% ([Table 1](https://raw.githubusercontent.com/mlresearch/v306/main/assets/liu26b/liu26b.pdf#page=6)). A natural next question is how to accommodate clients whose graphs are nearly flat or positively curved.

## Reproduction {#resources}

The [official implementation](https://github.com/HUBERILT/FlatLand_ICML) includes Cora and CiteSeer partitions for 10 and 20 clients. After setting up the environment, run `./run.sh Cora 20 0 42` for one trial on GPU 0. For the five-trial comparison, use seeds 42 through 46 and record accuracy at the final local epoch of the final communication round. The repository lists the settings for each partition in `configs/homophily.yaml`.
