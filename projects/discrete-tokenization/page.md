## Overview {#overview}

**What should a speech token remember?** A transcript needs the words. Reading the sentence back in the original speaker’s voice also requires information about its sound. A tokenizer has to decide which distinctions to preserve before a language model ever sees the recording.

We survey **eight approaches** to discrete tokenization and follow them from compression and search to single-modality and multimodal language models. We ask what each token represents, how the tokenizer learns it and which downstream task can tell us whether the representation works.

## Motivation {#motivation}

### From a continuous signal to a token ID

An encoder turns a short segment of speech into a vector. In **vector quantization (VQ)**, we keep a table of representative vectors called a codebook. The tokenizer finds the nearest entry and sends its index. Given the same table, a decoder can look up the vector and use it to reconstruct the sound.

![An encoder output selects one entry in a codebook. The diagram on the right partitions the plane according to the nearest entry.](assets/nearest.png "[Figure 4, p. 4](https://arxiv.org/pdf/2507.22920#page=4) · Green inputs inside the same region share the index of the pink codeword.")

Every input in a region receives the same ID. This makes compression possible, but details that distinguish those inputs disappear. Training introduces a second issue. If the encoder repeatedly chooses the same few entries, many other entries receive little training signal. We call this **codebook collapse**. [Section 2.9](https://arxiv.org/pdf/2507.22920#page=8) reviews remedies such as resetting unused entries and spreading updates across several candidates.

## Eight approaches {#method}

### How several codes can describe one input

**Residual vector quantization (RVQ)** starts with a coarse approximation. Subtract the selected vector from the input, pass the residual to the next codebook and repeat. The decoder adds the selected vectors. Each additional stage costs another index and can recover finer detail.

![Successive codebooks encode the residual left by the previous approximation. Arrows on the right show their sum approaching the original vector.](assets/residual.png "[Figure 5, p. 4](https://arxiv.org/pdf/2507.22920#page=4) · The pink dashed arrow is the error that the next stage tries to encode.")

**Product quantization (PQ)** splits the input into shorter vectors and quantizes each part independently. **Additive quantization (AQ)** selects full-length vectors from several codebooks and sums them. PQ makes each search smaller. AQ lets each selected vector contribute to every coordinate.

### How to specify the codes without learning a table

**Finite scalar quantization (FSQ)** rounds each coordinate to one of a few fixed levels. **Lookup-free quantization (LFQ)** keeps the sign of each coordinate. **Binary spherical quantization (BSQ)** normalizes the vector and places its binary codes on a unit sphere.

![The three two-dimensional examples show a nine-point grid, four corners of a square and four points on a circle.](assets/geometry.png "[Figure 9, p. 7](https://arxiv.org/pdf/2507.22920#page=7) · In this example FSQ uses three levels on each axis. LFQ and BSQ each produce four possible codes.")

The eighth approach uses graph structure. **Graph anchor-relation tokenization (GART)** describes a node through nearby anchor nodes and connected relation types. Many nodes can share this vocabulary while retaining information about their neighborhoods.

## Evidence and applications {#experiments}

### Can the best reconstruction predict the best generation?

[Table 3](https://arxiv.org/pdf/2507.22920#page=9) compares ImageNet reconstruction at 256 × 256 and generation at 128 × 128. Lower Fréchet Inception Distance (FID) is better within each column.

| Tokenizer | Reconstruction FID | Generation FID |
| --- | ---: | ---: |
| FSQ | 1.067 | 7.33 |
| BSQ | 0.700 | 7.82 |

BSQ scores better on reconstruction and FSQ on generation in this comparison. For a speech application, the analogous question is whether the tokens should support faithful playback, language understanding or both. SpeechTokenizer separates semantic and acoustic information across RVQ layers. AnyGPT then uses SpeechTokenizer for speech, EnCodec for music and SEED for images, letting a single language model work with the resulting sequences.

## Reading list {#resources}

The [authors’ reading list](https://github.com/jindongli-Ai/LLM-Discrete-Tokenization-Survey) and [DIGAI Lab collection](https://github.com/digailab/awesome-discrete-token-for-llms) group papers by technique and application. To follow the speech example, start with RVQ in Section 2.2 and the audio codecs in Section 3.2. [Table 5](https://arxiv.org/pdf/2507.22920#page=23) covers single-modality systems and [Table 6](https://arxiv.org/pdf/2507.22920#page=24) covers multimodal systems. Both list quantization methods, language models and links to available implementations.
