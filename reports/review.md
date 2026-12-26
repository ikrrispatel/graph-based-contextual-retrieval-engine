# Independent review and resolution

Two independent, read-only AI reviews plus a separate blinded annotation pass, 2026-12-26. The owner subsequently reviewed the implementation and results and [approved publication](../.projectforge/review.json). The reviewers did not independently reproduce the complete performance experiment.

| Scope and evidence | Resolution and verification |
|---|---|
| High • numeric result IDs could be paired with a different database or a different view at the same generation. | M25 binds the exact snapshot, checked before packaging or source scoring. Reproduced the previous false acceptance, then ran test_snapshot_identity. |
| High • inferred mentions named Citation could appear as explicit citations. The initial isolation count also ignored incoming links. | M25 prefixes projected mention labels with entity: and computes degree on the incidence graph. Structural document membership means every passage has a neighbor. Separate counts report no detected mentions. |
| Deletion generators were consumed in the conflict check. Slicing silently clamped invalid offsets and a stale absent citation could become active later. New readers acquired a write lock at open. | M26 materializes deletion keys, checks source bounds and both signal arrays, and skips default insertion for initialized indexes. All three failing regression cases passed, including corrupted SQLite rows. A new connection reads the previous snapshot during an interrupted replacement. |
| Input file symlink substitution between path inspection and open. | M10 no-follow descriptor and regular file checks. Simulated swap failed before the fix and is now rejected. |
| Review of package and data rights. | Audit upstream source and content separately. Keep data, model and all indexes out of Git. No inferred public licensing for original code. |
| No primary judgment leakage identified. Question bootstrap understates possible dependence from repeated SciFact targets. Document-level name pairs cannot establish link correctness. | Added subgroups, shared-target caveat and independent projected link test in subgroups.json. The small sample gives one true positive, one false positive, one false negative, 185 negatives correctly rejected and two ambiguous pairs excluded. No predicted edge used a shared annotated name as its actual witness. Do not use this graph as a factual oracle. |
| Throughput harness checks token totals across workers. | Also compare full synthetic evidence packages at four workers. Real concurrency figures remain a small read-only replay. |
| Resource warning from the FTS comparator and failed-open handling. | Close test DB and close failed initialization, reject incompatible format, rerun with coverage. Full fixture ablation exercise added. |

No open critical or high-priority findings in the reviewed scope. The bounded design still assumes trusted local storage and a single principal. See the threat model. No production, independent replication or external deployment claim.

## Replayed validation

Python 3.13.18, pytest with pytest-cov over passageway and branch recording. 52 tests passed including real-data and encoder contracts, 826/921 statements and 290/348 branches (87.94% combined). Ruff format, Ruff check and mypy --check-untyped-defs passageway passed. The full benchmark processes are separate from coverage. Report generation is byte checked. AgentShield checks the instruction file only. Semgrep initially could not load the sandbox certificate store. Repeating the same local rules with system trust access succeeded. Docker unavailable, no service or container dependency. No optional framework dogfooding.

Both fresh post-limit builds reproduced all ordered docs and parts rows exactly, including embeddings and graph signals. Capacity and replay JSON files preserve both runs. Neither timing series is a guarantee on other machines.
