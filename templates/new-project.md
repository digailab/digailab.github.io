+++
name = "HypLoRA"
title = "Hyperbolic Fine-Tuning for Large Language Models"
authors = ["Menglin Yang", "Ram Samarth B B", "Aosong Feng", "Bo Xiong", "Jiahong Liu", "Irwin King", "Rex Ying"]
year = 2025
venue = "NeurIPS"
booktitle = "Advances in Neural Information Processing Systems 38"
topics = ["llm", "geometry"]
paper = "https://proceedings.neurips.cc/paper_files/paper/2025/hash/2a711847bb13b3c55ad74853b7efd70a-Abstract-Conference.html"
summary = "HypLoRA learns a low-rank update in hyperbolic space to model hierarchies among tokens."
code = "https://github.com/marlin-codes/HypLoRA"
+++

## Overview {#overview}

We study whether language models can use the hierarchical structure of token embeddings during fine-tuning. **HypLoRA** learns a low-rank update in hyperbolic space.

## Motivation {#motivation}

A category such as *fruit* can contain more specific concepts such as *apple*. Do token embeddings reflect this relationship?

## Method {#method}

1. Map the input onto a hyperboloid.
2. Apply a low-rank transformation to the spatial coordinates.
3. Map the update back and add it to the output of the frozen layer.

## Experiments {#experiments}

On GSM8K, Qwen2.5-7B reached **87.9%** accuracy with HypLoRA and **78.6%** with LoRA. Both adapters trained 0.71% of the parameters. See [Table 3](https://arxiv.org/html/2410.04010v2#S5.T3).

## Resources {#resources}

The [code repository](https://github.com/marlin-codes/HypLoRA) includes instructions for fine-tuning and evaluation.
