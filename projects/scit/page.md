## Overview {#overview}

**What would make a model change its answer from 13 to 19?** Alice has 7 red balls and 8 blue balls. She gives away 2 red balls and has 13 balls left. Now imagine another problem in which she ends up with 11 red balls. Can we transfer that information into the first computation, keep its 8 blue balls, and get 19?

We developed the **Suffix Cache Interchange Test (SCIT)** to trace a change like this through a language model. In our main CODI-GPT2 arithmetic checkpoint, replacing values stored during several latent reasoning steps was enough to transfer the new answer. Disrupting those same values also cost the model much of its ability to recover the original answer.

## Motivation {#motivation}

### What does a latent step leave behind?

A model that reasons silently can pass its current hidden vector to the next step. It also writes to an attention cache. Later steps use **keys** to decide which positions to consult and **values** to retrieve information from those positions.

Replacing an entire reasoning step changes several things at once. Even a successful transfer leaves open whether the model used an intermediate quantity, copied a familiar answer or relied on information stored when it first read the question. We built pairs of arithmetic problems with known intermediate quantities so we could test those explanations separately.

## Method {#method}

### Change one part of the computation

1. **Choose a source.** We pair the original problem with a source that supplies the required change. We also construct controls that share the final answer or part of the arithmetic while changing other details.
2. **Replace selected entries.** We copy the end of the latent cache, the entries written while reading the prompt, or the entire cache. Within each region we test keys, values and both together. We can also replace the current hidden vector independently.
3. **Check the answer.** A target win means the expected answer has the highest log probability among fixed candidates. We then let the model generate freely to check whether it actually produces that answer.
4. **Test necessity.** We take entries from a random problem with the same wording pattern and number range. We measure how often the original answer survives this substitution and compare the damage across regions.

![SCIT varies the source, cache positions, keys and values, and hidden state before testing candidate scores, generated answers and corruption.](assets/protocol.png "[Figure 1, p. 4](https://aclanthology.org/2026.findings-emnlp.846.pdf#page=4) · The same intervention protocol can identify a region, locate a change across tasks or leave the mechanism unresolved.")

We first require at least 80% accuracy on both source and recipient problems before intervention. To identify a specific region, we require at least 80% target wins there and at most 25% in the competing disjoint region. We use full-cache replacement as a reference.

## Experiments {#experiments}

### How much history matters?

In a [window-length experiment](https://aclanthology.org/2026.findings-emnlp.846.pdf#page=31) on 192 examples per setting, we replaced the current hidden vector and varied the number of cached positions copied with it. On CODI-GPT2, the hidden vector alone yielded 0% target wins. One position yielded 20.3%. With three or more positions, the rate reached **98.4% to 100%**.

![Four panels compare layer blocks, source controls, the length of the copied cache and the effect of random substitutions on two GPT-2 checkpoints.](assets/arithmetic.png "[Figure 2, p. 7](https://aclanthology.org/2026.findings-emnlp.846.pdf#page=7) · Panels A to C measure transfer to the new answer. Panel D measures preservation of the original answer.")

Copying late-layer values alone also worked in [free generation](https://aclanthology.org/2026.findings-emnlp.846.pdf#page=41). CODI-GPT2 produced the counterfactual answer 97.8% of the time on average across problems about balls, books and coins. With [random replacements](https://aclanthology.org/2026.findings-emnlp.846.pdf#page=24), the original answer won in 21.1% of 360 cases for late-layer values and 100% for late-layer keys.

### Does the result travel across models?

Our Sim-CoT reproduction retained the original answer in 60.6% of cases after value corruption. The drop fell short of our 50-percentage-point threshold for necessity. [Three additional CODI training seeds](https://aclanthology.org/2026.findings-emnlp.846.pdf#page=36) also passed the clean tests without isolating the same region. The full evidence for necessity and sufficiency applies to the main CODI-GPT2 checkpoint.

![Arithmetic transfer uses the latent cache in the tested 1B setting and the prompt cache in the tested 8B setting.](assets/segments.png "[Figure 3, p. 7](https://aclanthology.org/2026.findings-emnlp.846.pdf#page=7) · In the 8B arithmetic test, copying prompt entries transferred the answer at every step we examined.")

## Resources {#resources}

The [SCIT repository](https://github.com/YIDING4869/scit-emnlp-2026) includes the pair generator and intervention scripts. Start with `scripts/scit/generate_scit_arithmetic.py` to inspect the labels without loading a model. To run the interventions, point `configs/scit/` to your local models and adapters. The repository distributes the experiment code separately from the checkpoints.
