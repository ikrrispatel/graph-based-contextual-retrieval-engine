# Passageway v0.1.0

Local evidence retrieval for plain text, Markdown and JSON. Build and update a SQLite index, inspect passage neighborhoods, compare 12 ranking strategies and pack source text under a WordPiece limit. The CLI returns exact offsets and source hashes alongside scores and witness paths.

[MIT license](../LICENSE) · [Reproduction](../docs/reproduce.md) · [Technical study](study.md) · [Full measurements](results.md) · [Review](review.md)

## Scope of the measurements

The experiment pools the first 250 HotpotQA distractor validation questions into 2,477 documents and 3,151 windows. SciFact uses 5,183 abstracts and 13,237 windows with 300 judged claims. Each corpus reserves the first 50 questions for development. Results cover 450 held-out queries. The graph sizes were 23,894 nodes and 38,220 edges for HotpotQA and 44,175 nodes and 107,254 edges for SciFact.

| Graph-aware hybrid | HotpotQA | SciFact |
|---|---:|---:|
| Ordinary recall@10 | 93.50% | 83.03% |
| Resident p50 / p95 / p99, ms | 3.37 / 4.85 / 5.44 | 7.18 / 10.43 / 11.73 |
| Initial build, passages/s | 285.28 | 177.12 |
| Index size, bytes | 8,556,544 | 37,957,632 |

Complete supporting-title recall@10 on HotpotQA requires both titles. Hybrid scored 77.5%, hybrid with personalized PageRank scored 87.0%, and weighted traversal scored 90.5%. The paired 95% interval for the 9.5-point diffusion gain over hybrid was +5.0 to +14.5 points. Vectorizing 50 development diffusion solves reduced median kernel time from 216.5 to 14.8 ms on one M4 Pro.

SciFact recall declined from 83.93% with hybrid. At 1,024 tokens, MMR retained every supporting sentence for 76.5% of HotpotQA questions versus 81.5% with rank order. Name precision and recall were 41.3% and 52.5% on 20 independently AI-annotated documents. Link accuracy remains limited. These experiments did not measure answer quality, logical reasoning, model costs or ProjectForge usage. No ProjectForge integration or dogfooding was performed. Pretrained weights and benchmark records must be obtained separately under their original terms.
