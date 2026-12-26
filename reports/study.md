# When does a passage graph recover missing support?

## Experiment

The frozen plan predates implementation. The question is whether combining personalized diffusion with lexical and pretrained semantic retrieval improves complete support@10 on HotpotQA and recall@10 on SciFact, relative to lexical–semantic RRF. Hotpot's first 250 development questions produce a pooled 2,477-document distractor corpus. SciFact uses 5,183 abstracts and 300 judged claims. Set aside 50 questions per corpus for development. No tuning after inspection. Keep the same sources, judgments and per-channel top 40 across primary runs. Reranking can visit 120 graph nodes. Channels and feedback have different compute costs. See [data](../references/data.md) and [methods](../docs/architecture.md).

Collapse ranked passages by first occurrence of each source, score the first 20 unique sources or all available if fewer. Precision divides by requested k. Binary nDCG uses log2(rank+1), AP divides by all judged positives and MRR uses first hit within 20. Missing hits score zero. All-spans requires every annotated sentence to fit wholly in a selected passage from the correct source. At top 10 use one best window per source. Budgeted selection instead uses the 40 ranked passages before source collapse.

Rotate method order per query and repeat in reverse question order. Repeated retrieval quality matched within test tolerance. Resident latency includes required encoder inference, feedback, ranking and graph expansion, excludes index loading, scoring judgments and packaging. Compare paired mean deltas over 2,000 question resamples with seed 15. Percentile intervals are descriptive. Repeated sources and corpus construction introduce dependence. No familywise inference across exploratory variants. See [full tables](results.md), [subgroups](subgroups.json) and paired repeat timings in hotpot.json and scifact.json.

## Results

Hotpot complete title recall rose from 155/200 to 174/200, a 9.5 percentage point change with a paired 95% interval of +5.0 to +14.5 points. There were 21 wins and two losses. Full sentence containment rose from 150/200 to 169/200. The gain came from 170 bridge questions (73.53% to 84.71%). Both methods recovered both titles for all 30 comparison questions. MRR@20 barely changed, 0.8719 to 0.8717. Median resident time rose from 2.72 to 3.37 ms.

The secondary result differed. SciFact recall@10 changed from 83.93% to 83.03%, with six wins, nine losses and an interval of −3.63 to +1.77 points. Combined recall for single-source claims was 84.05% versus 69.81% for multiple-source claims. Resident median rose from 6.46 to 7.18 ms. This study provides no reliable evidence of a gain on scientific claims.

## What the extra machinery cost

- Weighted breadth-first paths without diffusion reached 90.5% complete Hotpot recall and 84.83% SciFact recall, ahead of the registered graph method on both point estimates. This exploratory observation requires fresh data before adopting a new primary method.
- On Hotpot, lexical feedback reached 80.5%, dense feedback 68%, graph alone 64.5%, graph plus lexical 80% and graph plus dense 77.5%. Graph-only had no seeds for 7 Hotpot and 70 SciFact held queries. They stayed in the denominator.
- Zero, one, two and three hops yielded 77.5%, 88.5%, 87% and 87% complete Hotpot recall. A stricter degree cap of four gave 88%. Uniform edge weights gave 85%. Case-sensitive extraction tied the default. Suppressing 50% of projected edges gave 83.5%. Adding one random neighbor with probability 0.5 per passage before pruning gave 86.5%. One deterministic perturbation seed does not characterize all poisoning.
- Changing per-channel k to 20 or 80 gave 85% and 88.5%. Removing overlap at 120 words gave 85%, while 64 words without overlap gave 85.5%. Batched query embeddings for these exploratory runs matched the primary complete score at default settings.
- Prefix projection reduced SciFact dense recall from 79.88% to 74.00% while median ranking moved from 2.10 to 2.05 ms. This is insufficient evidence for trading recall away. The 256-token encoder limit affected 80 SciFact windows and zero Hotpot windows. The lexical channel saw full windows.

## Evidence under budget

| WordPiece limit | Hotpot mean payload | Both titles, MMR | All sentences, MMR | All sentences, rank | SciFact recall, MMR |
|---:|---:|---:|---:|---:|---:|
| 512 | 498.3 | 54.5% | 53.0% | 52.5% | 65.26% |
| 1,024 | 1,009.4 | 78.5% | 76.5% | 81.5% | 75.26% |
| 2,048 | 2,033.1 | 92.0% | 90.5% | 92.5% | 82.73% |
| 4,096 | 4,000.2 | 97.5% | 97.5% | 97.5% | 87.03% |

At 1,024 Hotpot tokens, MMR reduced mean pairwise cosine from 0.328 to 0.290 but lost ten complete sentence sets relative to simple ranking. Support density fell from 1.81 to 1.77 judged titles per 1,000 payload tokens. Selection alone took 0.113 ms versus 0.032 ms. Density is the mean of per-query ratios. Exact text deduplication had little opportunity in this corpus. Prefer rank order for this workload when support preservation matters. No answer accuracy or cost claim follows.

## Relationship quality and limitations

The capitalized-name heuristic recovered 62 of 118 annotated surfaces across 20 documents from 150 proposals (41.3% precision, 52.5% recall). It recovered 112 of 368 within-document name pairs from 643 proposals and none of 17 designated pairs, often involving a numeric title. Projected links achieved one true positive, one false positive and one false negative among 188 decided pairs. No projected witness matched a shared annotated surface. Scores can improve through incidental lexical associations. A witness should prompt inspection, never establish the truth of a relationship.

This is an offline single-host evaluation. The annotation sample is small and biased, pretraining overlap is unknown, and long-context truncation, lexical imbalance, latency under other workloads and non-English extraction remain risks. No framework documents were indexed. A separate future validation would need sanitized data, new independent labels, explicit critical-policy recall and a fresh holdout.
