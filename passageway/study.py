"""Reproduce the registered retrieval comparisons. Emit aggregate scores only."""

import argparse
import hashlib
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter as clock

import numpy as np

from .context import choose
from .corpus import load
from .dense import Encoder
from .graph import Graph
from .integrity import check
from .metrics import coverage, interval, metrics
from .search import MODES, rank, unique
from .store import Document, Store
from .walk import project


def average(rows):
    return {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}


def evaluate(x, r, q):
    ids = list(unique(x, r))
    keys = [x.ps[i].key for i in ids]
    row = metrics(keys, q.gold)
    if q.spans:
        row.update(
            {
                k + "10": v
                for k, v in coverage([x.ps[i] for i in ids[:10]], q).items()
                if "span" in k
            }
        )
    return row


def context_row(x, r, q, budget, policy):
    start = clock()
    ids = choose(x, r, budget, policy)
    elapsed = 1000 * (clock() - start)
    ps = [x.ps[i] for i in ids]
    row = coverage(ps, q)
    cost = sum(x.costs[i] for i in ids)
    if cost > budget:
        raise ValueError("overflow")
    sim = x.vectors[ids] @ x.vectors[ids].T
    pairs = sim[np.triu_indices(len(ids), 1)]
    return {
        **row,
        "tokens": cost,
        "ms": elapsed,
        "duplicate_rate": 1 - len({p.text for p in ps}) / max(len(ps), 1)
        if ps
        else 0.0,
        "redundancy": float(pairs.mean()) if pairs.size else 0.0,
        "support_per_1k": row["recall"] * len(q.gold) * 1000 / max(1, cost),
    }


def compare(x, rows, enc, primary, contexts=True):
    scores = defaultdict(list)
    timings = defaultdict(list)
    packs = defaultdict(list)
    for n, q in enumerate(rows):
        for mode in MODES[n % len(MODES) :] + MODES[: n % len(MODES)]:
            start = clock()
            r = rank(x, q.text, mode, enc)
            timings[mode].append(1000 * (clock() - start))
            scores[mode].append(evaluate(x, r, q))
            if contexts and mode in ("hybrid", "combined"):
                for b in [512, 1024, 2048, 4096]:
                    for policy in ["raw", "rank", "mmr"]:
                        packs[f"{mode}-{policy}-{b}"].append(
                            context_row(x, r, q, b, policy)
                        )
    result = {}
    baseline = [s[primary] for s in scores["hybrid"]]
    for mode, data in scores.items():
        values = [s[primary] for s in data]
        diff = np.subtract(values, baseline)
        result[mode] = {
            **average(data),
            "ci_delta": interval(values, baseline),
            "wins": int(sum(diff > 0)),
            "losses": int(sum(diff < 0)),
            "ms": np.percentile(timings[mode], [50, 95, 99]).tolist(),
            "qps": 1000 / np.mean(timings[mode]),
        }
    return {
        "n": len(rows),
        "modes": result,
        "contexts": {k: average(v) for k, v in packs.items()},
    }


def ablate(x, rows, enc, docs):
    vectors = enc.embed([q.text for q in rows])
    out = {}

    def trial(label, view, **opts):
        data = [
            evaluate(view, rank(view, q.text, vector=v, **opts), q)
            for q, v in zip(rows, vectors, strict=True)
        ]
        out[label] = average(data)

    trial("default", x)
    for d in [0, 1, 3]:
        trial("depth" + str(d), x, depth=d)
    trial("k20", x, k=20)
    trial("k80", x, k=80)
    variants: list[tuple[str, dict]] = [
        ("uniform", {"weighted": False}),
        ("noise50", {"noise": 0.5}),
        ("drop50", {"drop": 0.5}),
        ("hubs", {"degree": 4}),
    ]
    for label, settings in variants:
        trial(label, x, adj=project(x.graph, **settings))
    trial("case", x, adj=project(Graph(x.ps, normalize=False)))
    for size, overlap in [(120, 0), (64, 0)]:
        with (
            TemporaryDirectory() as tmp,
            Store(Path(tmp) / "ablation", size, overlap) as db,
        ):
            db.update([Document(k, t) for k, t in docs.items()], enc)
            y = db.load()
            trial(f"windows{size}-0", y)
    return out


def labels(x):
    labels = json.loads(Path("references/annotations.json").read_text())
    tp = pred = gold = 0
    recovered = total = 0
    pairs = gt_pairs = found = 0
    for j, (k, row) in enumerate(zip(sorted(x.docs), labels)):

        def h(s):
            return hashlib.sha256(s.encode()).hexdigest()[:24]

        names = {h(n) for i in x.graph.documents[k] for n in x.graph.names[i]}
        want = set(row)
        tp += len(names & want)
        pred += len(names)
        gold += len(want)
        if j not in {2, 3, 10}:
            recovered += set(row[:2]) <= names
            total += 1
        pairs += len(list(combinations(names, 2)))
        gt_pairs += len(list(combinations(want, 2)))
        found += len(list(combinations(names & want, 2)))
    return {
        "n": len(labels),
        "tp": tp,
        "predicted": pred,
        "gold": gold,
        "precision": tp / pred,
        "recall": tp / gold,
        "selected_pair_hits": recovered,
        "selected_pairs": total,
        "co_mention_precision": found / pairs,
        "co_mention_recall": found / gt_pairs,
        "co_mention_counts": [found, pairs, gt_pairs],
    }


def run(name):
    docs, rows = load(name)
    enc = Encoder()
    with Store("data/" + name + "-measured.sqlite") as db:
        x = check(db, enc)
    if docs != {k: d.text for k, d in x.docs.items()}:
        raise ValueError("corpus drift")
    primary = "complete10" if name == "hotpot" else "recall10"
    dev, test = rows[:50], rows[50:]
    if {q.key for q in dev} & {q.key for q in test}:
        raise ValueError("split leakage")
    report = {
        "primary": primary,
        "judgments": sum(len(q.gold) for q in rows),
        "spans": sum(len(q.spans) for q in rows),
        "stats": x.graph.stats(),
    }
    report["development"] = compare(x, dev, enc, primary, False)
    report["held"] = compare(x, test, enc, primary)
    report["repeat"] = compare(x, list(reversed(test)), enc, primary, False)
    if name == "hotpot":
        report["labels"] = labels(x)
        report["ablation"] = ablate(x, test, enc, docs)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("corpus", choices=["hotpot", "scifact"])
    print(
        json.dumps(
            run(parser.parse_args().corpus), indent=2, sort_keys=True, allow_nan=False
        )
    )
