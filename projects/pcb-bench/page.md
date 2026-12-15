## Overview {#overview}

**Can a model that knows the rules of circuit board design read a real layout?** PCB-Bench tests this question at three scales. We ask models to explain a design rule, interpret a specific feature in a layout and describe the purpose of an entire printed circuit board (PCB).

The distinction matters when selecting a model for a particular task. GPT-5 led on basic visual multiple-choice questions with **83.26% accuracy**. Gemini-2.5-Pro led on visual fill-in-the-blank questions with **84.00% accuracy**. The same board can call for very different kinds of reasoning.

## Motivation {#motivation}

### What can four connectors tell us?

Look at the board on the right in Figure 3. Four similar connectors line its lower edge. The labels beside them, the repeated groups of indicators above them and the traces leading toward a central chip all give clues about the board’s purpose.

![Three PCB editor screenshots. The board at right has four connectors along the lower edge and a central chip.](assets/board-screenshots.png "[Figure 3, p. 6](https://proceedings.iclr.cc/paper_files/paper/2026/file/051f3997af1dd65da8e14397b6a72f8e-Paper-Conference.pdf#page=6) · Three layouts from the benchmark, shown as a model sees them in a design editor.")

In the [worked example in Appendix C.5.3](https://proceedings.iclr.cc/paper_files/paper/2026/file/051f3997af1dd65da8e14397b6a72f8e-Paper-Conference.pdf#page=38), the project documentation identifies a gigabit Ethernet switch. GPT-5 recognized the switch but described it as a 10/100 Mbps device. GPT-5-nano interpreted the connectors as expansion ports on a development board. These answers illustrate two separate errors, misreading a specification and misidentifying the board itself.

## Benchmark {#method}

### Three tasks, three kinds of evidence

1. **Design knowledge.** We paired more than 1,800 open questions with single-choice variants, yielding about 3,700 text items. The pairs let us examine how well a model explains a rule when it must supply its own answer. We separate general principles from implementation details for both placement and routing.
2. **Reading a layout.** We paired images with 300 single-choice questions, 100 fill-in-the-blank items and 100 open questions. A model may need to identify a component, count visible features or follow a trace across the image.
3. **Understanding a board.** We collected 174 public projects from OSHWHub. Each project includes design files and documentation. We show the model a standalone editor screenshot and ask for a description of the board’s structure, function or intended use. We withhold the schematic and project description.

### How we built the questions

Domain experts organized design knowledge into a syllabus covering more than 25 topics. For each topic, we drafted questions and reference answers, standardized the annotations and asked experts to review the wording for ambiguity and technical accuracy.

![The question development pipeline moves from reference material through expert planning, generation, annotation and review.](assets/question-pipeline.png "[Figure 4, p. 6](https://proceedings.iclr.cc/paper_files/paper/2026/file/051f3997af1dd65da8e14397b6a72f8e-Paper-Conference.pdf#page=6) · Experts select the concepts to test and review each question before it enters the benchmark.")

## Experiments {#experiments}

### Where does model performance change?

We presented each item independently, with no worked examples. On text-only routing questions, GPT-5 selected the correct option on **99.16%** of general-principle items and **90.17%** of implementation items. That gap of 8.99 percentage points appears within a single question format. [Table 2](https://proceedings.iclr.cc/paper_files/paper/2026/file/051f3997af1dd65da8e14397b6a72f8e-Paper-Conference.pdf#page=8) gives the corresponding breakdown for placement.

The image tasks reveal a second pattern. Gemini-2.5-Pro scored 100% on the basic wiring-error subset, yet GPT-5 achieved the highest BERTScore for open-ended placement and routing answers. GPT-5-nano led both of those tasks when we used Sentence-BERT similarity instead.

![Table 3 compares nine models on visual choice questions, fill-in-the-blank items, wiring errors and open placement and routing questions.](assets/multimodal-results.png "[Table 3, p. 8](https://proceedings.iclr.cc/paper_files/paper/2026/file/051f3997af1dd65da8e14397b6a72f8e-Paper-Conference.pdf#page=8) · The first three columns report accuracy in percent. The last four measure how closely generated answers match references. Blue indicates the highest score in each column.")

### Reading a whole-board score

On full-board descriptions, [Table 4](https://proceedings.iclr.cc/paper_files/paper/2026/file/051f3997af1dd65da8e14397b6a72f8e-Paper-Conference.pdf#page=9) reports the highest BERTScore for Qwen3-VL-235B-A22B-thinking (0.8293) and the highest F1 for InternVL-3-78B (0.8849). A description can resemble the reference and still get the speed of a switch wrong. For engineering use, individual claims about components and specifications warrant a separate check against the design files.

## Resources {#resources}

The repository provides separate evaluation directories for [text questions](https://github.com/digailab/PCB-Bench/tree/main/Task1-Text-Text-QA_evaluation), [image questions](https://github.com/digailab/PCB-Bench/tree/main/Task2-Image-Text-QA_and_CQ_evaluation) and [board descriptions](https://github.com/digailab/PCB-Bench/tree/main/Task3-PCB_design_understanding). Each contains data, configuration files and a runner. To compare a new model, keep the task, prompt format and scoring metric fixed. [Appendix C.3](https://proceedings.iclr.cc/paper_files/paper/2026/file/051f3997af1dd65da8e14397b6a72f8e-Paper-Conference.pdf#page=20) gives the prompts used in our experiments.
