## Overview {#overview}

**How can an agent remember where you first met the person who shaped your career?** One conversation might name the person. Another, months earlier, might mention the place. HeLa-Mem learns a link between those two memories each time the agent recalls them together.

On LoCoMo’s temporal questions, GPT-4o-mini reached **47.29 F1** with HeLa-Mem and 41.58 with MemoryOS. Across question types, HeLa-Mem used about **1,010 context tokens** per query, compared with 2,000 for MemoryOS.

## Motivation {#motivation}

### The answer lies in a different conversation

In our case study, the user once mentioned meeting Dr. Sarah at a conference on adoption support. Many turns later, they explained that she had encouraged them to pursue a career in counseling. A question about who influenced their career points directly to the later exchange. A question about *where they met* also requires the earlier one.

The two exchanges had surfaced together in previous sessions. We used that history as a retrieval signal. In the example below, the passage about the first meeting had a similarity score of just 0.35. The learned association contributed another 0.36, bringing its score to 0.71 and returning it to the context.

![A question about career advice retrieves turn 89. Following a learned link also retrieves turn 15, which names the conference.](assets/recall.png "[Figure 5, ACL 2026](https://aclanthology.org/2026.acl-long.625.pdf#page=8) · The two retrieval paths connect a person with the place of the first meeting. The scores are specific to this example.")

## Method {#method}

### Two kinds of memory

We keep individual experiences in an **episodic graph**. Each conversation turn becomes a node with the original text, speaker, timestamp, keywords and an embedding. A separate **semantic store** holds facts and preferences distilled from related turns. Evidence links take each record back to the conversations that support it.

![An episodic graph feeds a reflective agent, which distills facts into a separate store. Both stores supply context for the next response.](assets/architecture.png "[Figure 3, ACL 2026](https://aclanthology.org/2026.acl-long.625.pdf#page=3) · How we connect episodes, consolidate knowledge and retrieve evidence for a response.")

### How recall changes the graph

1. **Connect adjacent turns.** A new turn starts with a weak link to its neighbor, giving the agent a local history before it has learned longer-range associations.
2. **Reinforce shared recall.** When two memories enter the same retrieval set, their edge receives an increment. Unused connections gradually decay. This Hebbian update lets distant episodes become close neighbors in the graph.
3. **Consolidate recurring patterns.** When the sum of a node’s edge weights crosses a threshold, a reflective agent reads the node and its strongest neighbors. It extracts reusable knowledge and preserves dates and supporting evidence.
4. **Retire inactive episodes.** A memory becomes eligible for removal only when its connections are weak, it has been dormant long enough and it has no recent accesses. A strong association can keep an old episode available.

### How the agent answers a new question

We first rank turns by embedding similarity and keyword overlap, taking their age into account. High-scoring turns then pass some of their activation to neighbors through the weighted edges. The agent keeps the strongest direct matches and adds highly activated neighbors that the first ranking missed. It combines these episodes with relevant semantic records to generate an answer.

## Experiments {#experiments}

### Which questions benefit?

We evaluated four language models on [LoCoMo](https://snap-research.github.io/locomo/), a benchmark of conversations averaging about 300 turns. The main comparison covers multi-hop, temporal, open-domain and single-hop questions. We report F1 and BLEU-1 for answer quality and token length for the amount of context supplied.

On GPT-4o-mini, HeLa-Mem improved F1 over MemoryOS across all four categories. Temporal F1 increased by **5.71 points**. On GPT-4o, temporal F1 also improved, from 43.57 to 50.79, while MemoryOS retained a small advantage on multi-hop questions, 40.23 to 39.12.

![LoCoMo F1, BLEU-1 and input token counts by method for GPT-4o-mini, GPT-4o, Qwen2.5-14B and Qwen2.5-3B.](assets/locomo.png "[Table 1, ACL 2026](https://aclanthology.org/2026.acl-long.625.pdf#page=7) · Higher F1 and BLEU-1 indicate better answers. Lower token counts indicate less context. A dagger marks baselines we reproduced.")

### What changes when we remove a component?

In a separate GPT-4o-mini ablation, removing the reflective agent produced the largest drop in multi-hop F1. Disabling spreading activation also reduced the score. The effect of forgetting was small over conversations of this length.

| Memory configuration | Multi-hop F1 | Temporal F1 |
| --- | ---: | ---: |
| Full HeLa-Mem | 36.04 | 46.23 |
| Without forgetting | 36.71 | 46.50 |
| Without spreading activation | 33.88 | 44.36 |
| Without the reflective agent | 30.17 | 42.19 |

These comparisons use the full system from [Table 3](https://aclanthology.org/2026.acl-long.625.pdf#page=7) as the reference for each ablation.

### Longer conversations

On the 500-item LongMemEval-S benchmark, we retrieved 15 episodes and five semantic records per question. With GPT-4o-mini as both the answering model and the judge, HeLa-Mem achieved **65.40% accuracy**, compared with 62.60% for A-MEM. [Appendix D](https://aclanthology.org/2026.acl-long.625.pdf#page=12) reports the breakdown by task.

## Reproduction {#resources}

The [code repository](https://github.com/ReinerBRO/HeLa-Mem) separates memory construction from evaluation. For LoCoMo, place the conversations in `data/locomo10.json` and follow the repository setup instructions. Then run the two scripts in order.

```bash
bash scripts/encode_locomo.sh
bash scripts/eval_locomo.sh
```

The default LoCoMo evaluation uses ten episodic memories and five semantic records. When inspecting a miss, check whether the relevant turns have been retrieved together before. New conversations offer fewer opportunities to learn these links. If the agent retrieves an incorrect distilled fact, the evidence links let you check the source turns.
