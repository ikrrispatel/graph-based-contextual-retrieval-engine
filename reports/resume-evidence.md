# Local engineering evidence

- Raised complete supporting-title retrieval@10 from 77.5% to 87.0% on 200 pooled HotpotQA questions by combining BM25, MiniLM and bounded personalized PageRank.
- Reduced median time for 50 development diffusion solves from 216.5 ms to 14.8 ms by vectorizing the induced graph kernel, with maximum absolute score change below 5e−17.
- Indexed 5,183 SciFact abstracts into 13,237 passages at 177 passages/s on one M4 Pro by batching CPU inference and committing SQLite snapshots.
- Quantified a five-point drop in complete sentence coverage at a 1,024-token budget by comparing diversity selection with rank order across 200 held-out questions.

Keywords include information retrieval, Python, BM25, inverted indexes, ONNX Runtime, MiniLM, graph traversal, personalized PageRank, reciprocal rank fusion, MMR, SQLite WAL, NumPy, pytest and paired bootstrap. Use the [study](study.md), [profile](profile.md) and [capacity run](scifact-capacity.json) for conditions. No production or independent replication claim.
