# Corpus ledger · 2026-12-26

Exact URLs in fetch.sh, immutable content digests in SHA256SUMS. Read the license review before acquisition. No raw data, model weights, question text, query IDs or retrieval outputs are redistributed. Aggregate results only. All downloads are HTTPS with pinned digests. The original CMU endpoint failed DNS, so the Hotpot source is the public Parquet conversion.

| Input | Revision and slice | Documents / windows | Development questions / positive judgments | Held-out questions / positive judgments |
|---|---|---|---|---|
| HotpotQA | hotpotqa/hotpot_qa 1908d6afbbead072334abe2965f91bd2709910ab distractor validation first 250 | 2,477 / 3,151 | 50 / 100 | 200 / 400 |
| SciFact | BEIR scifact.zip dated 2021-04-20, all positive test qrels in queries file order | 5,183 / 13,237 | 50 / 60 | 250 / 279 |

The first 50 of each form the development partition. No fitting or judgment-based tuning. Unique IDs and disjoint query texts. Shared retrieval pool within each domain. Zero shared relevant Hotpot titles and seven shared relevant SciFact documents across splits. The 250 held scientific claims have 213 distinct support sets. Of those claims 232 have one judged source, 18 have multiple. SciFact is single-stage claim retrieval with unknown reasoning depth.

For Hotpot, collapse identical titles with identical sentences and reject conflicting bodies. Title, newline and concatenated sentences define the ingested record. There are 122 development and 491 held sentence annotations after mapping to non-whitespace character bounds. Every question has two target titles. No answers, query association or annotations enter the index. Pooling distractors is a bounded, question-conditioned corpus. Results are inapplicable to full-wiki retrieval. SciFact concatenates title, newline and abstract. Spans unavailable in this version. Unjudged documents count as nonrelevant.

An independent AI reviewer annotated salient names for the first 20 sorted Hotpot documents without extraction code. annotations.json contains 24 hex characters of SHA-256 per normalized surface in annotation order. Normalization strips periods and applies the same lexical splitting. Score exact sets per source. The first two labels form a designated co-mention except in rows 2, 3 and 10 without two distinct subjects. Additional co-mention scores enumerate all within-document pairs, reflecting name recovery only. The selection overrepresents numeric titles and military units. One annotator and no reconciliation, human verification or general NER claim.

Independent second pass on all 190 document pairs, with no engine output. Confirmed common referents for zero-based pairs (0,17) and (12,13), borderline national geography and disambiguation for (1,14) and (10,11), excluded from the semantic comparison. Separately test exact shared annotation hashes and whether each projected link used such a name. This small diagnostic is severely imbalanced. Report the confusion counts, including mistakes. No use in optimization.
