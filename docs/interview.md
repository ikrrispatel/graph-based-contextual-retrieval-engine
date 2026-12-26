# Interview guide

**What was engineered independently?** The index, BM25, co-mention projection, BFS, personalized power iteration, fusion, budget selector, provenance, SQLite mutation logic and scoring functions. MiniLM supplies pretrained language representations. ONNX Runtime executes inference, NumPy supplies numerical kernels and SQLite supplies transactions. NetworkX and FTS5 are test oracles.

**Why score complete evidence?** With two required titles, returning just one earns 50% recall and fails the complete-set test. A correct title can still point at the wrong passage. Check mapped sentence offsets separately.

**What makes the comparison fair?** Freeze the same corpus and candidate cutoffs before scoring, isolate labels, time each method with its own required inference, keep empty results and compare paired questions. Graph search consumes extra work. The per-channel cap controls candidate lists, not FLOPs.

**What failed?** A projected relationship called Citation could impersonate an explicit edge. A result could also refer to another snapshot with the same numeric version. Explain how the regression tests first reproduced both and why an object identity check works only within a process.

**Where is the performance boundary?** Normalizing a small matrix accelerated the PageRank kernel. A full corpus matrix would grow quadratically. Startup and rehydration still dominate CLI timing. Write deltas skip unchanged embeddings while a new reader reconstructs its view.

**What would you deploy next?** First validate weighted paths on an untouched corpus. Measure human-reviewed entity links and compare a stricter entity linker. Preserve the simple hybrid baseline for domains where the gain remains uncertain. Never infer answer generation from source retrieval.
