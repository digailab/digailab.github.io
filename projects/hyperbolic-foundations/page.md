## Overview {#overview}

**What does a photograph of a golden retriever tell us that the caption “a dog” leaves out?** The image fixes a breed, a pose and a setting. The same caption could describe thousands of other photographs. A model can learn that the image and caption are close in meaning, yet still miss which one is more specific.

In this survey with colleagues at Yale University, we examine how foundation models use hyperbolic geometry to express such hierarchies. We follow the geometry through language models, vision Transformers and models that learn from both images and text.

## Motivation {#motivation}

### How much room does a hierarchy need?

Consider a tree in which each node has two children. At depth 10, it has 1,024 nodes. If we place each new level one unit farther from the root, a Euclidean circle offers a circumference that grows linearly with depth. Keeping neighboring leaves well separated gets harder as the tree grows.

In a hyperbolic plane, circumference grows exponentially with distance from the center. This growth matches the branching pattern of the tree. A model can use distance from the origin to represent specificity and different directions to separate branches. General concepts such as animal can sit near the center, with individual breeds farther out.

## Taxonomy {#method}

### Where does the model use curvature?

A paper may describe a hyperbolic model even when its encoder is an ordinary Transformer. We distinguish three ways to introduce geometry by tracing a representation through the network.

- **Hybrid models** combine Euclidean and hyperbolic components. Hyp-ViT encodes images with a Euclidean vision Transformer, then maps the embeddings into hyperbolic space to compute the loss.
- **Tangent-space models** represent data on a curved surface but carry out operations in a flat space attached to a point on that surface. HVT maps features into this tangent space, applies operations such as normalization, then maps the results back.
- **Fully hyperbolic models** define operations directly on the manifold. LViT starts with hyperbolic patch embeddings and keeps the image representations in Lorentz space through the Transformer.

![The hybrid route lifts Euclidean features before the loss. The other routes perform operations through a tangent plane or directly on the curved surface.](assets/modes.png "[Figure 2, p. 5](https://arxiv.org/pdf/2507.17787#page=5) · Follow the arrows from the input to identify where the representation changes spaces.")

The choice of coordinates is a separate decision. The Poincaré ball and the Lorentz hyperboloid describe the same geometry. [Figure 1](https://arxiv.org/pdf/2507.17787#page=2) draws the same shortest path in both representations.

## Model comparisons {#experiments}

### Adapting a language model or training one

Our comparison covers **16 methods**. Consider two that use Lorentz coordinates. HypLoRA keeps a pretrained Euclidean model and adds a low-rank update computed in hyperbolic space. HELM trains a hyperbolic language model. Its MiCE variant lets different experts operate at different curvatures and combines their outputs before the next Transformer block.

![A table groups 16 methods by architecture, modality, geometric mode and the choice of Klein, Poincaré or Lorentz coordinates.](assets/models.png "[Table 1, p. 5](https://arxiv.org/pdf/2507.17787#page=5) · Read across the HypLoRA and HELM rows to see how two models can share a manifold and differ in how they use it.")

Fine-tuning and pretraining have different computational costs and test different forms of transfer. To isolate the effect of curvature, a comparison also needs to match the training data, model size and which parameters can change.

### Which image fits the caption?

MERU adds a directional constraint to image-text matching. Imagine a cone that starts at the embedding of “a dog” and opens toward more specific examples. A matching image inside this cone incurs zero entailment loss. Outside it, the penalty grows with the angle by which the image misses the cone. HyCoCLIP extends this idea to objects within an image and the phrases that describe them.

![The top example places an image outside a text embedding’s cone. In the lower example the image falls inside, giving zero entailment loss.](assets/cone.png "[Figure 5, p. 7](https://arxiv.org/pdf/2507.17787#page=7) · The penalty measures the excess angle beyond the cone boundary. Original illustration by Desai and colleagues.")

## Reading guide {#resources}

[HyperCore](https://github.com/Graph-and-Geometric-Learning/HyperCore), one of the frameworks covered in Section 4.4, provides PyTorch examples of hyperbolic models.

Start with the [KDD 2025 tutorial](https://hyperboliclearning.github.io/events/kdd2025tutorial.html) and its [lecture slides](https://hyperboliclearning.github.io/events/materials/kdd25.pdf). For the operations behind the examples, [Section 3](https://arxiv.org/pdf/2507.17787#page=2) develops the layers and attention mechanisms. Use Table 1 to find the original studies, then turn to [Section 4.4](https://arxiv.org/pdf/2507.17787#page=8) for implementation tools including Geoopt, Geomstats and HyperCore.
