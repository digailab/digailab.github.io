## Overview {#overview}

**What happens when a skip connection adds two identical points?** In an ordinary neural network the result is twice the input. In the Lorentz model of hyperbolic space, doubling a point moves it off the surface where valid representations live. A residual block needs a way to carry earlier features forward while keeping its output on that surface.

In collaboration with Neil He and Rex Ying at Yale University, we developed **LResNet**. We take a weighted sum of the two branches and normalize it to the hyperboloid. When the branches agree, this operation returns the original point.

## Motivation {#motivation}

### Why the order of the branches matters

One way to combine hyperbolic points is to treat one as the starting point and transport the other branch’s update to it. Swapping their roles can change the result. In our Disease link prediction experiment, reversing this operation changed ROC AUC from 86.8% to 67.7%. On Airport, the two directions scored 93.6% and 93.7% ([Table 5](https://arxiv.org/pdf/2412.14695#page=9)).

Another approach adds both points in a flat tangent space and maps the sum back. Every skip connection then needs multiple nonlinear maps. The third panel below shows how to combine the branches directly.

![Parallel transport, tangent-space addition and the direct LResNet connection on the hyperboloid.](assets/residuals.png "[Figure 1, p. 2](https://arxiv.org/pdf/2412.14695#page=2) · The gray planes are tangent spaces. LResNet computes the merged point on the orange surface without a round trip through those planes.")

## Method {#method}

### A worked example

At curvature −1, the first coordinate of a point on the upper hyperboloid is positive. Its square exceeds the sum of the other squared coordinates by exactly one. Take the two points `(3, 2, −2)` and `(3, 2, 2)` from [Section 4.1](https://arxiv.org/pdf/2412.14695#page=5).

1. **Combine the branches.** With equal weights, the sum is `(6, 4, 0)`. The opposing last coordinates cancel.
2. **Measure the sum.** The difference of squares is now `36 − 16 = 20`. Its square root gives the normalization factor.
3. **Return to the surface.** Divide every coordinate by `√20`. The difference of squares returns to one, and the final coordinate stays zero in either order.

This is the **weighted Lorentzian centroid**. Only the ratio of the branch weights matters, so we can fix one weight at one and allow the second to vary. For nonnegative weights with the first fixed this way, the denominator stays bounded away from zero. Computing it takes time linear in the embedding dimension.

### Where the connection fits

In a graph convolutional network we carry earlier node features across message-passing layers. In an image model we merge a block’s input with the result of two convolutions. In a graph Transformer the same operation combines global attention with information from neighboring nodes.

![The merge operation connects graph convolutions, forms an image residual block and joins two graph Transformer branches.](assets/architectures.png "[Figure 2, p. 6](https://arxiv.org/pdf/2412.14695#page=6) · The circled plus marks the Lorentzian merge in each architecture.")

## Experiments {#experiments}

### Isolating the residual connection

We tested four residual connections in a hyperbolic SGFormer. The table shows node classification accuracy on graphs where neighbors often have different labels. The space addition baseline adds the spatial coordinates and reconstructs the remaining coordinate.

| Residual connection | Chameleon | Squirrel | Actor |
| --- | ---: | ---: | ---: |
| Parallel transport | 46.7% | 38.5% | 35.5% |
| Tangent space | 47.0% | 42.1% | 34.9% |
| Space addition | 47.2% | 43.0% | 35.3% |
| **LResNet** | **47.8%** | **43.9%** | **38.0%** |

[Tables 2 and 3](https://arxiv.org/pdf/2412.14695#page=7) report variation across runs and the image classification results. On CIFAR-100, replacing space addition with LResNet raised test accuracy from 74.3% to 74.8%.

### What changes with depth?

We varied graph convolution depth from 4 to 64 layers. At each depth we measured the change in link prediction ROC AUC relative to HyboNet without residual connections. On Disease, LResNet stayed above that baseline at every tested depth. On Airport, both methods helped at 64 layers, with a larger gain for LResNet.

![Changes in link prediction ROC AUC on Disease and Airport as networks grow deeper.](assets/depth.png "[Figure 3, p. 9](https://arxiv.org/pdf/2412.14695#page=9) · Zero denotes HyboNet at the same depth. Orange shows LResNet and blue shows tangent-space addition. Higher values indicate larger gains.")

## Resources {#resources}

The [Yale project page](https://graph-and-geometric-learning.github.io/projects/lresnet) explains the construction. [Equation 8](https://arxiv.org/pdf/2412.14695#page=4) gives the normalization for arbitrary negative curvature. The [implementation](https://github.com/Graph-and-Geometric-Learning/LResNet) includes separate examples for graph learning, image classification and out-of-distribution detection.
