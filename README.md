# Passageway

A local evidence retriever that lets you ask a measurable question. When do links between passages help recover **all** the evidence a question needs?

Passageway combines BM25, exact MiniLM similarity and a bounded graph of shared mentions, document structure and explicit references. It returns source text, Unicode offsets, hashes, rank contributions and witness paths under an explicit WordPiece budget. It runs without a generator or API key.

| Held-out measure | BM25 | Dense | Hybrid | Hybrid + PageRank | Hybrid + weighted paths |
|---|---:|---:|---:|---:|---:|
| Both HotpotQA titles in top 10, 200 questions | 74.5% | 66.0% | 77.5% | 87.0% | 90.5% |
| SciFact recall@10, 250 claims | 74.80% | 79.88% | 83.93% | 83.03% | 84.83% |

Graph diffusion improved complete Hotpot evidence retrieval and cost about 0.65 ms more per resident query at the median. On SciFact the estimated change was negative and uncertain. These are bounded local experiments. Read the [study](reports/study.md) and [full tables](reports/results.md) before applying the numbers.

## Local use

Run from this checkout on macOS or Linux with uv, Python 3.13, curl and shasum. Review the [artifact terms](references/LICENSE_REVIEW.md) first. The download includes noncommercial research inputs. For private indexing only, fetch the two model files specified in fetch.sh into data/ and skip the benchmark downloads. The loader verifies each file before use.

~~~sh
umask 077
uv sync --locked --no-build
./fetch.sh
mkdir -p example
printf '%s\n' 'The Aster archive is in Merrow. [[port.md]]' > example/archive.txt
printf '%s\n' '# Merrow' 'The port opens at sunrise.' > example/port.md
uv run --frozen python -m passageway put example archive.txt port.md
uv run --frozen python -m passageway graph --source archive.txt
uv run --frozen python -m passageway search 'Aster archive' --method combined --budget 512 --depth 2
uv run --frozen python -m passageway check
uv run --frozen python -m passageway delete port.md
~~~

Use a new directory for the synthetic example. Supply --db PATH before the command to choose a database. Put replaces a key atomically. UTF-8 text and Markdown use the filename. JSON accepts one record such as `{"key":"port","text":"Merrow","meta":{"edition":"2"}}`. Use a trusted directory and a separate database for each access group.

Methods include lex, dense, hybrid, weighted, graph, lexgraph, densegraph, combined, walk, approx, iterlex and iterdense. Context policies are raw, rank and mmr. Use rank when the diversity tradeoff is undesirable. Output is untrusted evidence. An entity link may be wrong. The token limit covers joined passage text only.

## Reproduction and review

- [Setup, experiments and report generation](docs/reproduce.md)
- [Architecture, ranking and graph algorithms](docs/architecture.md)
- [Data, splits and annotations](references/data.md) and [source comparison](references/REFERENCE_ANALYSIS.md)
- [Threat model](docs/threat-model.md), [independent review](reports/review.md) and [profiling](reports/profile.md)
- [Interview guide](docs/interview.md) and [measured resume claims](reports/resume-evidence.md)

Original implementation. No public reuse license has been granted for this candidate. The referenced software, datasets and pretrained model retain their own terms.
