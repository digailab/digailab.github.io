## Overview {#overview}

**Which countries border the country whose capital is Sucre?** In a [ComplexWebQuestions example](https://aclanthology.org/2026.findings-emnlp.1473.pdf#page=19), the retriever found a passage linking Sucre to Bolivia, a TV show called *What a Country!* and an Australian tourism region called Capital Country. All three passages matched words in the question. Only one supplied the link we needed.

We developed FCPRAG with researchers at the University of Macau and China Telecom’s TeleAI to learn how much each passage should influence an answer. On ComplexWebQuestions, Llama-3-8B scored **50.63 F1** with FCPRAG and **43.08** with equal weighting, a gain of **7.55 points**.

## Motivation {#motivation}

### When does a passage earn its weight?

In conventional retrieval-augmented generation (RAG), the model reads the retrieved passages in its prompt. Parametric RAG (PRAG) encodes each passage offline as a LoRA adapter, a small update to the language model’s weights. At inference time, PRAG merges the selected adapters with equal weights. This keeps the prompt short, but the TV show can have as much influence on the merge as the passage about Bolivia.

Always favoring the highest-ranked passage creates a different problem. Imagine the retriever also found a list of Bolivia’s neighbors. That passage could supply the second half of the answer even if it never mentioned Sucre. We want to learn **what each adapter adds in the presence of the others**.

## Method {#method}

### Calibrate the merge for each question

We train an adapter for each passage using rewritten text and question-answer pairs derived from it. The base model stays frozen. At inference time, a small neural network compares the question embedding with each passage embedding and produces a score for each adapter.

![The controller scores question and passage pairs, adjusts the weights and passes them to the module that merges the LoRA adapters.](assets/fusion.png "[Figure 1, p. 3](https://aclanthology.org/2026.findings-emnlp.1473.pdf#page=3) · The controller uses the same retrieved passages as PRAG. It changes how strongly their adapters influence the model.")

Two controls determine how those scores affect the merge. A lower **temperature** sharpens differences between scores. A **mixing gate** blends the resulting weights with equal weights. When the scores provide little guidance, the gate can bring the merge close to uniform. We inject the merged adapter once. In *Parametric-only* mode the prompt contains the question. In *Combine* mode it also contains the retrieved passages.

### Learn from the missing passage

For each training question, we measure answer F1 with all adapters weighted equally. We then omit one adapter at a time and measure F1 again. A large drop gives that adapter a larger training target. We turn these differences into a distribution and train the controller to match it, giving less emphasis to questions where all contributions look alike.

![An evaluation with all adapters and a series of leave-one-out evaluations yield the training weights.](assets/labels.png "[Figure 5, p. 16](https://aclanthology.org/2026.findings-emnlp.1473.pdf#page=16) · With three passages, building a training label takes four evaluations. We reuse these labels across controller variants.")

## Experiments {#experiments}

We held the retriever and its top three passages fixed across methods. We tested Llama-3.2-1B, Qwen2.5-1.5B and Llama-3-8B on four question-answering benchmarks. On 2WikiMultiHopQA, adding passages to the prompt helped Llama-3-8B. FCPRAG-Combine reached **47.04** macro F1 across four subtasks, compared with **42.39** for PRAG-Combine. On PopQA with Qwen2.5-1.5B, the same comparison favored PRAG-Combine, 23.01 to 20.77.

![Answer F1 by benchmark and backbone for standard RAG, PRAG, DyPRAG and FCPRAG, with and without passages in the prompt.](assets/qa.png "[Table 2, p. 6](https://aclanthology.org/2026.findings-emnlp.1473.pdf#page=6) · Higher F1 and lower average rank are better. Blue marks the best result in each model block and underlining marks second place.")

### Does the training signal matter?

On HotpotQA with Qwen2.5-1.5B in Parametric-only mode, we held the scoring network architecture fixed and changed how we built the labels. Measuring each adapter in isolation yielded **32.47** macro F1. Measuring its contribution to the merge yielded **33.91**, with the largest gain on comparison questions. [Table 6](https://aclanthology.org/2026.findings-emnlp.1473.pdf#page=16) separates these from bridge questions.

## Resources {#resources}

The [code repository](https://github.com/ReinerBRO/FCPRAG) includes a [pipeline script](https://github.com/ReinerBRO/FCPRAG/blob/main/examples/run_fcprag_pipeline.sh) configured for [HotpotQA](https://hotpotqa.github.io/) bridge questions. Set `DATA_PATH` and `MODEL_NAME` before running `bash examples/run_fcprag_pipeline.sh`. The script builds the adapters and training labels locally, then trains and evaluates the controller. The release excludes pretrained adapters and checkpoints.
