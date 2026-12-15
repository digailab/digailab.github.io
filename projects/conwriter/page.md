## Overview {#overview}

**Lin hands Mei the only key to the archive. How does Lin unlock the door the next morning?** A reader might expect Mei to return the key first. A language model can skip that step and describe Lin turning the lock.

We built ConWriter to catch contradictions while a story is still taking shape. It tracks what changes in each scene, checks the draft against the story so far and revises the sentences involved in a conflict. The entire process runs at generation time without training the underlying model.

## Motivation {#motivation}

### Remembering an event and using its consequences

An outline might say that Lin visits the archive at dawn. A summary might faithfully record yesterday’s handoff. Both are useful, yet neither tells the writer what has to happen before Lin can open the door. The handoff changed who holds the key, and the next scene depends on that change.

In this example, one misplaced sentence can affect many later scenes. Once the story says Lin entered, the next chapter can describe documents Lin found inside. Repairing the entry scene early preserves the writer’s options for how the discovery unfolds.

## Method {#method}

### What must stay true, and what can change?

We keep the premise, world rules, stable character traits and style instructions in **static memory**. The archive has one key. **Dynamic memory** records who holds it, along with events, relationships, dates and unresolved plot threads. For each planned scene, ConWriter retrieves the relevant facts from both stores.

![A scene plan draws on two memories. A language model drafts the scene, checkers identify conflicts and only an accepted scene updates memory.](assets/scenes.png "[Figure 2, p. 3](https://aclanthology.org/2026.findings-emnlp.359.pdf#page=3) · Follow the lower return path to see how an accepted change becomes part of the next scene’s context.")

### How a scene earns a place in memory

1. **Plan the transition.** We specify what must already hold, what must change and which outcomes would contradict the story. A return scene starts with Mei holding the key and ends with Lin holding it. The single key cannot stay in both pockets.
2. **Draft and check.** The model writes under those constraints. We extract events and entities from the draft, then check the proposed changes against memory. The checker also looks for shifts in characterization, chronology and style.
3. **Focus the review.** Token probabilities, when available, help identify sentences worth closer inspection. Otherwise we use word variation and punctuation as rough signals. High uncertainty can prompt extra checks. A blocking violation triggers repair.
4. **Revise and verify.** The model rewrites the affected sentences while preserving surrounding details. If a blocking conflict remains after the allowed retries, we reject the scene and leave memory unchanged.

## Experiments {#experiments}

### How often do contradictions surface?

We selected the first five prompts from each of four [ConStory-Bench](https://huggingface.co/datasets/jayden8888/ConStory-Bench) tasks, giving 20 cases. The tasks cover continuation, writing from a premise, expanding an outline and filling the gap between a given beginning and ending. Stories had to reach at least 3,000, 6,000 or 12,000 words.

ConStory-Checker used o4-mini to identify conflicting passages. We measured **consistency error density (CED)** as detected errors per 10,000 words in each story, then averaged across stories. At the 12,000-word minimum, mean CED across three models was **0.1738** with ConWriter, **0.3566** with direct generation and **0.3692** with DOME.

![Average consistency error density for Qwen3.5-Plus, DeepSeek-V4-Flash and GPT-5.4-nano at three minimum lengths.](assets/density.png "[Table 3, p. 15](https://aclanthology.org/2026.findings-emnlp.359.pdf#page=15) · Lower values indicate fewer detected errors per 10,000 words. At 3K, direct generation and ConWriter tied on GPT-5.4-nano.")

### Which checks matter?

With DeepSeek-V4-Flash at 3K, removing dynamic memory raised CED from **0.1335** to **0.7499**. Structured validation mattered especially when filling a missing middle. Removing it raised CED on that task from 0.0000 to 1.4995. The variants also produced different story lengths, shown alongside the scores below.

![Ablations compare average story length and CED after removing dynamic memory, structured validation or uncertainty monitoring.](assets/ablation.png "[Table 2, p. 7](https://aclanthology.org/2026.findings-emnlp.359.pdf#page=7) · The shaded row shows the full system. Each row below removes one component.")

The extra checks cost model calls. On five continuation prompts, DeepSeek-V4-Flash averaged 53.2 calls per story with ConWriter and 20.6 with direct generation. [Table 4](https://aclanthology.org/2026.findings-emnlp.359.pdf#page=17) also reports token use and output length.

## Resources {#resources}

Try the [single-prompt example](https://github.com/jindongli-Ai/ConWriter/blob/main/scripts/run_conwriter.py) in the [ConWriter repository](https://github.com/jindongli-Ai/ConWriter). The [default configuration](https://github.com/jindongli-Ai/ConWriter/blob/main/ConWriter/config/default.yaml) uses a deterministic fallback. Enable the language model there to generate prose. The [benchmark repository](https://github.com/Picrew/ConStory-Bench) provides the separate evaluation tools.
