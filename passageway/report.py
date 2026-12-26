"""Render Markdown from saved machine evidence without downloads."""

import json
from pathlib import Path


def table(title, rows, columns):
    print(f"\n### {title}\n")
    print("Metric group | " + " | ".join(columns))
    print("---|" + "|".join(["---:"] * len(columns)))
    for k, v in rows.items():
        print(k + " | " + " | ".join(format(v[c], ".4f") for c in columns))


def render():
    print(
        "# Retrieval evidence\n\nFractions on held-out queries. MRR and MAP are truncated at 20. Times in milliseconds. Context selection excludes evidence serialization. Full settings and second runs are in the JSON files."
    )
    for name in ["hotpot", "scifact"]:
        data = json.loads(Path("reports/" + name + ".json").read_text())
        run = data["held"]
        print(f"\n## {name} · {run['n']} questions")
        rows = run["modes"]
        table(
            "Source retrieval",
            rows,
            [
                "recall1",
                "recall5",
                "recall10",
                "recall20",
                "precision10",
                "mrr",
                "map",
                "ndcg10",
                "complete10",
            ]
            + (["all_spans10"] if name == "hotpot" else []),
        )
        perf = {}
        for k, r in rows.items():
            perf[k] = dict(
                zip(
                    [
                        "p50",
                        "p95",
                        "p99",
                        "repeat p50",
                        "QPS",
                        "Δ lower",
                        "Δ upper",
                        "wins",
                        "losses",
                    ],
                    [
                        *r["ms"],
                        data["repeat"]["modes"][k]["ms"][0],
                        r["qps"],
                        *r["ci_delta"],
                        r["wins"],
                        r["losses"],
                    ],
                    strict=True,
                )
            )
        table(
            "Resident ranking and paired 95% intervals for "
            + data["primary"]
            + " relative to hybrid",
            perf,
            list(perf["lex"]),
        )
        table(
            "Selected context",
            run["contexts"],
            ["tokens", "recall", "complete"]
            + (["spans", "all_spans"] if name == "hotpot" else [])
            + ["redundancy", "support_per_1k", "ms"],
        )
        if "ablation" in data:
            table(
                "Exploratory changes to combined",
                data["ablation"],
                ["recall10", "complete10", "all_spans10", "mrr", "ndcg10"],
            )
            print("\n### Independent AI annotation\n")
            for key, value in data["labels"].items():
                print(f"- {key} = {value}")


if __name__ == "__main__":
    render()
