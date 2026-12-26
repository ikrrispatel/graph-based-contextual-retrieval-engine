# Diffusion profile on M4 Pro

cProfile on 50 development Hotpot queries, combined and 1,024 token packaging, found 355 ms cumulative in PageRank compared with 152 ms in ONNX run and 81 ms in BM25 rank. Profile instrumentation distorts absolute times. Isolate the kernel with profile_diffusion.py, using six lexical seeds for each development question. Run three passes in one resident process before and after the change, holding neighborhoods fixed. For the old function use the parent revision's passageway/walk.py.

| Implementation | 50 solves, milliseconds |
|---|---|
| Python sparse loop | 236.07, 216.47, 216.08 |
| Bounded matrix | 15.19, 14.75, 14.66 |

Maximum absolute score difference 4.17e-17. Keep the corpus adjacency sparse and cap diffusion at 120 nodes (115,200 bytes for the float64 kernel). NetworkX remains a separate correctness oracle. These are kernel measurements only.

Capacity command includes WAL commit and a fresh resident view in build time. Graph-only rate rebuilds incidence and projection from passage strings. The cold measurement initializes a new encoder, reads SQLite and serves a 1,024-token package, after imports with OS cache potentially warm. Resident rates include query encoding, retrieval and evidence construction on 50 development questions with 1, 2 and 4 threads. RSS is the whole process high-water mark including input parsing, duplicate views and encoder startup. Storage excludes external weights. Compare replacement in a 100-document subset against building 100 documents, including a separate resident refresh cost. All numbers describe one host and no remote service.

Hyperfine 2.0.0, one warmup and five new CLI processes using a synthetic timing probe on the same Hotpot corpus, gave 471.7 ms mean with 5.1 ms sample SD. See process-start.json. This includes imports and JSON output. Other host load, including ongoing indexing, was uncontrolled.
