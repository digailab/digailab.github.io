## Overview {#overview}

**Can a classifier trained on product photos recognize a chair in a clip art collection?** The answer depends in part on when the model gets to see the drawings. If the first drawing arrives at evaluation time, we have a **domain generalization** problem. If we can study a batch of unlabeled drawings before evaluation, we can use **unsupervised domain adaptation**.

We survey both settings for CLIP, a vision-language model that learns to place matching images and text near each other. The distinction matters even when two studies use the same images, class names and pretrained weights.

![Both panels transfer a classifier from a source domain to a target domain. Only the adaptation panel provides unlabeled target examples during training.](assets/domains.png "[Figure 4, p. 4](https://arxiv.org/pdf/2504.14280#page=4) · The shaded target on the left stays hidden during training. On the right, its images can guide adaptation.")

## Motivation {#motivation}

### What can we learn from a class name?

CLIP can classify a drawing by comparing its image embedding with text embeddings for candidate descriptions such as “a drawing of a chair.” A class name gives the model a useful starting point across styles. The context around the name matters, too. A prompt that emphasizes photographic detail may be a poor fit for a line drawing.

We group generalization methods by how they use this prior. **CoOp** learns the context around each class name while keeping the encoders fixed. **CoCoOp** conditions that context on each image. Other methods use CLIP as a feature extractor and train adapters or combine features from several layers to capture cues that survive a change in style.

## Taxonomy {#method}

### What information can the model use?

We record how many source domains a study uses, which source information remains available and how the category sets overlap. Consider three ways to adapt a model to the same batch of unlabeled drawings.

- **Source-available.** We still have labeled photos. MAwLLM also draws on fine-grained knowledge from a large language model to guide prompt learning and align images with text.
- **Source-data-free.** We retain a model trained on the photos but lose access to the photos themselves. DIFO uses prompt learning and distillation to guide adaptation.
- **Source-fully-free.** We start from a general pretrained model and the target images alone. ReCLIP corrects the alignment between visual and text embeddings, assigns provisional labels and refines both encoders through self-training.

### Which classes should the model recognize?

In a **closed set**, photos and drawings cover the same categories. In a **partial set**, the drawings cover a subset. An **open set** adds categories to the original ones. In an **open-partial set**, the two collections share some classes and each has its own additions.

![Four pairs of blue and yellow regions show identical, nested and partially overlapping source and target category sets.](assets/labels.png "[Figure 7, p. 5](https://arxiv.org/pdf/2504.14280#page=5) · A yellow symbol without a blue counterpart marks a class that appears only in the target domain.")

Suppose the photos show chairs and tables, while the drawings show chairs and lamps. A useful classifier should recognize the chairs and flag the lamps as unknown. Assigning every drawing to the nearest source category would force a choice between chair and table.

## Reading the evidence {#experiments}

[Table 3](https://arxiv.org/pdf/2504.14280#page=12) collects published results on Office-Home, which spans **65 categories** across Art, Clipart, Product and Real-World images. Here we hold the backbone fixed at ViT-B/16 and read the average accuracy alongside the source access each method assumes.

| Method | Source information during adaptation | Average accuracy |
| --- | --- | ---: |
| Zero-shot CLIP | No adaptation | 82.4% |
| MAwLLM | Labeled source images | 87.9% |
| CDBN | Source-trained model | 86.2% |
| ReCLIP | No source-specific model or images | 87.0% |

The published averages combine different protocols. In particular, ReCLIP reports one score per target domain, while MAwLLM reports individual source-to-target transfers. For open sets, [Section 5.2](https://arxiv.org/pdf/2504.14280#page=14) also explains how the harmonic mean of known-class accuracy and unknown detection accuracy penalizes a model that neglects either task.

## Reading list {#resources}

The [companion reading list](https://github.com/jindongli-Ai/Survey_on_CLIP-Powered_Domain_Generalization_and_Adaptation) follows the survey’s taxonomy. Start with Section 3 for generalization or Section 4 for adaptation. For the chair and lamp example, follow the open-partial-set entries under the relevant source access condition, then check how each paper averages accuracy across known classes.
