## Overview {#overview}

**How do you search for a person before you know their name?** A question about Beyoncé can lead to a documentary producer and, eventually, to a biography. Each document supplies a clue that changes what we should look for next.

We built Ψ-RAG to follow those clues. It organizes passages from many documents into a single tree and lets a language model decide when to search again. Across six question-answering benchmarks, the version with summaries averaged **62.77 F1**, compared with **55.41** for HippoRAG 2.

## Motivation {#motivation}

### From a singer to a producer

Consider the [worked example in Table 11](https://raw.githubusercontent.com/mlresearch/v306/main/assets/zhao26bk/zhao26bk.pdf#page=26). The question asks who married the producer of a documentary about a musician who influenced Beyoncé.

1. A passage identifies **Michael Jackson** as a major influence on Beyoncé.
2. A second passage credits **David Gest** as the producer of *Michael Jackson: The Life of an Icon*.
3. The agent now has a name to search for. A new query about Gest’s spouse retrieves a passage that identifies **Liza Minnelli**.

The first search found evidence for the first two steps. The second search supplied the missing link. The passage about Minnelli mentions Gest, yet contains few of the words in the original question.

### When one topic dominates the collection

An index can lose a clue before anyone asks a question. A clustering algorithm that favors groups of similar size can mix a small topic into a larger one. The resulting summary may give a search engine little reason to follow that branch.

We tested this effect by combining 50 sports articles with five articles from another topic. In each of the three mixtures below, Ψ-RAG kept more of the smaller topic’s branches distinct.

![Sports articles dominate three collections. The paths for business, entertainment and technology overlap less with sports in the lower row.](assets/imbalanced-corpus.png "[Figure 5, p. 6](https://raw.githubusercontent.com/mlresearch/v306/main/assets/zhao26bk/zhao26bk.pdf#page=6) · Red crosses mark nodes from the dominant topic that share a parent with a smaller topic. Compare RAPTOR above with Ψ-RAG below.")

## Method {#method}

### Build the tree once

We split documents into passages, encode each passage as a vector, and rank pairs by similarity. Two unassigned passages form a new group. If one passage already belongs to a group, we can attach the other directly to that group. When two branches meet at different depths, we connect them at a level that keeps their leaves equally far from the root.

This **merge and collapse** procedure lets related passages group together across document boundaries. We split oversized groups to keep their contents within the language model’s context window. Each internal node then receives a short summary or a set of key phrases. The original passages remain at the leaves.

![The index groups passages into a tree. At query time the agent can request more evidence or produce an answer.](assets/tree-retrieval.png "[Figure 2, p. 3](https://raw.githubusercontent.com/mlresearch/v306/main/assets/zhao26bk/zhao26bk.pdf#page=3) · The left panel shows how we index a collection. The right panel follows a factual question and a request for a document summary.")

### Follow the evidence at query time

We search from the root down, choosing promising branches by the similarity of their vectors to the query. In parallel, BM25 searches the original passages for exact terms such as David Gest. In our question-answering experiments, we reranked ten candidates from each search and gave the agent the best five passages.

The agent reads the evidence alongside the original question. It can answer, write a more specific query, or report that the evidence is insufficient when its search budget runs out.

## Experiments {#experiments}

### Where does the gain come from?

We evaluated two single-hop and four multi-hop datasets. On **MultiHop-RAG**, the summary variant scored 56.23 F1, compared with 19.36 for HippoRAG 2. On **HotpotQA**, HippoRAG 2 held a narrow lead, 75.40 to 74.59. The six-dataset average therefore hides substantial variation in how much each task benefits.

![Exact match and F1 on NQ, PopQA, HotpotQA, 2Wiki, MuSiQue and MultiHop-RAG, with a separate average for each metric.](assets/qa-results.png "[Table 2, p. 7](https://raw.githubusercontent.com/mlresearch/v306/main/assets/zhao26bk/zhao26bk.pdf#page=7) · The final two rows use summaries and key phrases, respectively. Bold marks the highest score in each column.")

### Does rewriting the query help?

In the version with key phrases, we removed the instruction to add context to follow-up queries. On MuSiQue, F1 dropped from **47.83 to 45.82**. On MultiHop-RAG, it fell by just 0.15 points. [Table 5](https://raw.githubusercontent.com/mlresearch/v306/main/assets/zhao26bk/zhao26bk.pdf#page=8) shows how this change affected the four multi-hop datasets.

## Resources {#resources}

The [code repository](https://github.com/Newiz430/Psi-RAG) includes benchmark configurations, saved outputs and instructions for indexing a new collection. The [MuSiQue preset](https://github.com/Newiz430/Psi-RAG/blob/main/conf/musique_summary.py) runs with `python main.py --config musique_summary` after setup.

To generate fresh answers, enable `force_qa_from_scratch` and use the [released indexes](https://huggingface.co/Newiz430/Psi-RAG). Set `force_index_from_scratch` as well to rebuild the tree. The [paper’s Appendix C](https://raw.githubusercontent.com/mlresearch/v306/main/assets/zhao26bk/zhao26bk.pdf#page=22) specifies model choices, retrieval budgets and prompts.
