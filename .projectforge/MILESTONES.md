# Engineering milestone plan

Complete this plan after scope classification and before implementation. The
runtime lifecycle is `planned` -> `in_progress` -> `implemented` -> `validated`
-> `committed` -> `verified`. Select only milestones justified by this
project's actual scope; do not create work to fill a contribution target.

| ID | Milestone | Applicable | Dependencies | Applicability rationale | Validation command/evidence | Commit | Status | Commit rationale |
|---|---|---|---|---|---|---|---|---|
| M01 | Design and source audit | yes |  | 15 pinned references, upstream rights and a frozen comparison | test "$(grep -c github.com references/REFERENCE_ANALYSIS.md)" = 15 passed and staged diff checked | `a2cc4b2d34c44971b0dad69d8533f7cafe169f1a` | verified |  |
| M08 | Text runtime preflight | yes | M01 | audited lock, CPU and tokenizer probe, model digest | uv lock --check --offline && shasum -a 256 -c references/SHA256SUMS && ! grep -qi pillow uv.lock passed and staged diff checked | `3605fbf4d896edf04cd2928c17eee48433bac58b` | verified |  |
| M02 | Benchmark sources | yes | M08 | hash and validate splits, qrels and support spans | python -m pytest -q tests/test_corpus.py passed and staged diff checked | `c5a4106c4e14c680836b0a0fab9088c825370537` | verified |  |
| M03 | Documents and windows | yes | M02 | reject unsafe inputs, preserve offsets and overlapping coverage | python -m pytest -q tests/test_documents.py passed and staged diff checked | `aacddf19fb028f8eeb5436e3d7af43eac9b05371` | verified |  |
| M04 | Term postings | yes | M03 | hand-scored BM25 and update parity | python -m pytest -q tests/test_lexical.py passed and staged diff checked | `75a8db3866debd9a59d5ea0d3ad8451dfd9f4699` | verified |  |
| M05 | Dense encoding | yes | M04 | actual model, cosine and reference output | python -m pytest -q tests/test_dense.py passed and staged diff checked | `9230faa2576109d6489c9312393a07d56de1375a` | verified |  |
| M09 | Entity graph | yes | M05 | alias and typed edges with provenance checks | python -m pytest -q tests/test_graph.py passed and staged diff checked | `b91f84894757f64b75aa42b95849e75a5baafbc3` | verified |  |
| M13 | Traversal and diffusion | yes | M09 | NetworkX parity, cycles, dangling nodes and bounds | python -m pytest -q tests/test_walk.py passed and staged diff checked | `a1d8b70004b840b74648ba73524dfcd6b656a8f8` | verified |  |
| M06 | Transactional storage | yes | M13 | SQLite restart, insertion, replacement and deletion | python -m pytest -q tests/test_store.py passed and staged diff checked | `1b45f599caeda593c0488c1edcaea10b61e37b97` | verified |  |
| M14 | Snapshot recovery | yes | M06 | rollback, consistency and concurrent reader tests | python -m pytest -q tests/test_integrity.py passed and staged diff checked | `5cc066706958c02becfc8f34cffbb36fd847a6e9` | verified |  |
| M23 | Hybrid search | yes | M14 | rank fusion, iterative baselines and bridge evidence | python -m pytest -q tests/test_search.py passed and staged diff checked | `a7ca5a1447f29accef09aa39edec6e59951c3ea9` | verified |  |
| M24 | Context and attribution | yes | M23 | token cap, MMR, offset and duplicate checks | python -m pytest -q tests/test_context.py passed and staged diff checked | `d665c14ca4e0259840ae6680e9b93b7f3bac88b2` | verified |  |
| M12 | CLI integration | yes | M24 | file import to ranked evidence and mutation | python -m pytest -q tests/test_cli.py && python -m pytest -q passed and staged diff checked | `054708785180c29e07ce47db5a924112eca833ba` | verified |  |
| M25 | Snapshot and relation identity | yes | M24 | Read-only review found ambiguous witnesses and index confusion | python -m pytest -q tests/test_context.py tests/test_walk.py tests/test_graph.py passed and staged diff checked | `23902d9db73181ad2aec4eb9a174ae7ecb7dc35a` | verified |  |
| M11 | Evaluation contracts | yes | M12 | metric fixtures, paired bootstrap, label isolation | python -m pytest -q tests/test_metrics.py passed and staged diff checked | `c16aec227425a23b5d8943c38e47da1e1f4655f8` | verified |  |
| M26 | Consistency under mutation | yes | M14 | Review found consumed deletes, offset corruption and reader contention | python -m pytest -q tests/test_integrity.py tests/test_store.py passed and staged diff checked | `10ce46e69e8ef59541b8c33cf4a0c561516599c7` | verified |  |
| M15 | Profiling and capacity | yes | M11 | cold and resident timing, throughput, resource and mutation observations | python -m pytest -q tests/test_walk.py tests/test_capacity.py tests/test_profile.py passed and staged diff checked | `90bc66a2423723b2280ed37764b7429c58db7b15` | verified |  |
| M16 | Matched experiments | yes | M15 | real benchmark, context, ablations and independent labels | python -m pytest -q tests/test_study.py tests/test_metrics.py tests/test_diagnose.py && python -m mypy --check-untyped-defs passageway passed and staged diff checked | `ff7877e89cc4097ca358d7e3751bbfd254ecdb47` | verified |  |
| M10 | Threat controls | yes | M16 | malicious inputs, scanning and dependency review | python -m pytest -q tests/test_security.py tests/test_integrity.py && gitleaks git --redact --no-banner passed and staged diff checked | `afe97e2c3536d31a2918358ff00e4f9d1b7ffe79` | verified |  |
| M20 | Continuous integration | yes | M10 | least privilege workflow and frozen replay | uv sync --locked --offline --no-build && ruff format --check . && ruff check . && mypy --check-untyped-defs passageway && python -m pytest -q passed and staged diff checked | `6d3451ebfd000ff26aa3da351cf7254dfce8b4e7` | verified |  |
| M21 | Independent review | yes | M20 | report findings and run regression suite after fixes | python -m pytest -q --cov=passageway --cov-branch && ruff check . && mypy --check-untyped-defs passageway passed and staged diff checked | `d53a79146b5afd9ae21fc66808e7b10a648d8fe6` | verified |  |
| M19 | Research and operator guide | yes | M21 | reproduce tables, limitations, interview and resume | python -m pytest -q tests/test_study.py && python -m passageway --help >/dev/null && test -s reports/resume-evidence.md passed and staged diff checked | `80490bc5289cfb8e1ef3e809749a92c10cc4f5ed` | verified |  |
| M22 | Release preparation | yes | M19 | manifest and local validation, human decision pending | python3 ../../scripts/validate_quality_manifest.py . --stage portfolio && python -m pytest -q && ruff check . && ruff format --check . passed and staged diff checked | `2eafea7fa78031b86767778fca1cf0ce8306c924` | verified |  |
| M07 | Network API | no | | Local command line only | | | not_applicable | |
| M17 | Frontend | no | | Local command line only | | | not_applicable | |
| M18 | Browser validation | no | | Local command line only | | | not_applicable | |

## Commit contract

Use `scripts/milestone_checkpoint.py` for each lifecycle transition. It writes
`.projectforge/MILESTONE_EVENTS.jsonl`, updates this ledger, and records a
status handoff. The command never creates a Git commit: commit the validated
implementation, then record `committed` with the actual hash immediately.

Each verified row must name one coherent non-empty commit and link to focused
validation evidence. A commit may cover multiple rows only when the changes are
technically inseparable and independently explainable; record `shared: ...` or
`inseparable: ...` in the final column and provide implementation paths during
the `implemented` checkpoint. Never split trivial edits, create empty commits,
backdate work, or commit a milestone whose required validation is absent.

## Session handoff

Update `.projectforge/STATUS.md` after each committed milestone with the phase,
validation result, commit, remaining blockers, and next milestone. Update
`.projectforge/DECISIONS.md` when the milestone changes architecture, scope,
dependencies, or risk.
