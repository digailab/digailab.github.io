## Overview {#overview}

**Two compounds look alike in a molecular graph. Will they still be neighbors when we compare images of the cells they affect?** The answer can change with the measurement. A graph records which atoms are connected. A cell image captures a response that several different structures might produce.

In a collaboration between the University of Nebraska Medical Center and HKUST(GZ), we developed **GeoPMR** to learn from both kinds of similarity. During pretraining, we compare the relationships among compounds in each view and organize the views in a hierarchy. We then use these representations to predict molecular properties.

## Motivation {#motivation}

### What a matched pair leaves out

Imagine matching each molecular graph with the cellular profile for the same compound. A model can bring every matched pair close together and still move a compound away from its original neighbors. If two compounds share a structural feature, their distance in the graph representation carries information that a list of matched pairs leaves unspecified.

The left panel illustrates that mismatch. The right panel shows why geometry matters for hierarchies. As a tree branches, the number of descendants grows rapidly. Hyperbolic space offers more room for those branches as we move away from the center.

![Three molecular graphs map to a curved sequence of cell profiles. The same branching tree is drawn in Euclidean and hyperbolic space.](assets/geometry.png "[NeurIPS 2026 poster, Motivation](https://neurips.cc/media/PosterPDFs/NeurIPS%202026/152380.png?t=1794799093.2494802) · The red arrows match individual compounds. The tree layouts illustrate how the available space changes with depth.")

## Method {#method}

### Compare neighborhoods across views

**Metric-guided Gromov-Wasserstein alignment (MGW)** learns a separate distance measure for each modality. A diagonal metric lets the encoder assign different weights to different features. For a batch of compounds, we compute a matrix of pairwise distances within each view.

We then look for a soft correspondence between two views. A match receives a lower cost when the distances among matched compounds agree across the two matrices. We use this comparison both between a molecular reference and cellular profiles and between a cellular view and its augmented version.

![Six inputs pass through encoders, alignment and reconstruction. The lower panels show distance matrices, a transport plan and prototypes in a Poincaré ball.](assets/framework.png "[NeurIPS 2026 poster, GeoPMR framework](https://neurips.cc/media/PosterPDFs/NeurIPS%202026/152380.png?t=1794799093.2494802) · MGW compares relationships within views. The hyperbolic module separates levels of description.")

### Give each view a place in the hierarchy

We order the six views from fingerprints, molecular graphs and 3D conformations to gene perturbation profiles, cell morphology and gene expression. This ordering is a modeling assumption. It gives each view a level in the **Hyperbolic Hierarchical Module (HHM)**.

Inside the Poincaré ball, a prototype represents each level. One loss draws each embedding toward its level’s prototype along the shortest path in that space. A second loss penalizes adjacent levels for the same compound when they get too close. Together they let the model keep a compound’s different descriptions distinct.

## Experiments {#experiments}

We evaluated six classification benchmarks and one regression benchmark. The [conference abstract](https://neurips.cc/virtual/2026/loc/sydney/poster/152380) reports the highest mean area under the curve (AUC) on five of the six classification benchmarks among the methods compared. The poster details three of these and the six regression targets in Biogen.

| Benchmark | Metric | CHMR | GeoPMR |
| --- | --- | ---: | ---: |
| ChEMBL | AUC (%) ↑ | 84.5 | 85.7 |
| ToxCast | AUC (%) ↑ | 69.3 | 70.1 |
| Broad | AUC (%) ↑ | 68.5 | 69.9 |
| Biogen | Mean absolute error × 100 ↓ | 41.2 | 40.5 |

The Biogen average includes differences across targets. For example, CHMR had the lower error on ER, 34.3 versus 35.1. GeoPMR had the lower error on the other five targets.

### How much does each module contribute?

On ChEMBL, removing MGW reduced AUC by **2.0 points**. Removing HHM reduced it by **1.4 points**. Keeping the hierarchy and changing its geometry to Euclidean space recovered part of that difference, reaching 84.8% AUC.

![Ablation table comparing GeoPMR with variants that remove MGW, remove HHM or use a Euclidean hierarchy, alongside CHMR.](assets/ablation.png "[NeurIPS 2026 poster, Ablation Studies](https://neurips.cc/media/PosterPDFs/NeurIPS%202026/152380.png?t=1794799093.2494802) · Higher AUC is better in the first three columns. Lower average error is better on Biogen.")

## Resources {#resources}

The [full conference poster](https://neurips.cc/media/PosterPDFs/NeurIPS%202026/152380.png?t=1794799093.2494802) includes the dataset sizes and per-target Biogen results. The [Zenodo archive](https://zenodo.org/records/23905040) contains the pretraining data and all seven benchmarks. The [GeoPMR repository](https://github.com/lulu-beta/GeoPMR) lists the pretraining weights and fine-tuning settings for each benchmark.
