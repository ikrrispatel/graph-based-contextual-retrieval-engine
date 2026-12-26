"""Pure scoring functions. No retrieval imports and no answer generation."""

from math import log2

import numpy as np


def metrics(keys, gold):
    if not gold:
        raise ValueError("unjudged")
    ids = list(dict.fromkeys(keys))[:20]
    hits = [r for r, key in enumerate(ids, 1) if key in gold]
    row = {
        "mrr": 1 / hits[0] if hits else 0.0,
        "map": sum(j / r for j, r in enumerate(hits, 1)) / len(gold),
        "empty": float(not ids),
    }
    for k in (1, 5, 10, 20):
        found = [r for r in hits if r <= k]
        row[f"recall{k}"] = len(found) / len(gold)
        row[f"precision{k}"] = len(found) / k
        row[f"complete{k}"] = float(len(found) == len(gold))
        row[f"ndcg{k}"] = sum(1 / log2(1 + r) for r in found) / sum(
            1 / log2(2 + r) for r in range(min(k, len(gold)))
        )
    return row


def coverage(ps, q):
    hits = len(q.gold.intersection(p.key for p in ps))
    row = {"recall": hits / len(q.gold), "complete": float(hits == len(q.gold))}
    if q.spans:
        good = sum(
            any(p.key == key and p.start <= a and p.end >= b for p in ps)
            for key, a, b in q.spans
        )
        row.update(spans=good / len(q.spans), all_spans=float(good == len(q.spans)))
    return row


def interval(a, b):
    if len(a) != len(b) or not len(a):
        raise ValueError("unpaired")
    delta = np.subtract(a, b)
    rng = np.random.default_rng(15)
    return np.percentile(
        rng.choice(delta, (2000, len(delta))).mean(axis=1), [2.5, 97.5]
    ).tolist()
