"""Exploratory subgroup, stress and independently labeled edge checks."""

import hashlib
import io
import json
from itertools import combinations
from pathlib import Path

import pyarrow.parquet as pq

from .corpus import load, verified
from .dense import Encoder
from .search import rank
from .store import Store
from .study import average, evaluate


def audit(x):
    keys = sorted(x.docs)[:20]
    labels = json.loads(Path("references/annotations.json").read_text())
    predicted = set()
    named = set()
    surface = set()
    for a, b in combinations(range(20), 2):
        common = set(labels[a]) & set(labels[b])
        if common:
            surface.add((a, b))
        for left, right in [(a, b), (b, a)]:
            for i in x.graph.documents[keys[left]]:
                for j, (label, w) in x.adj[i].items():
                    if not label.startswith("entity:") or x.ps[j].key != keys[right]:
                        continue
                    predicted.add((a, b))
                    if hashlib.sha256(label[7:].encode()).hexdigest()[:24] in common:
                        named.add((a, b))
    positive = {(0, 17), (12, 13)}
    borderline = {(1, 14), (10, 11)}
    scored = predicted - borderline
    return {
        "predicted": sorted(predicted),
        "surface": sorted(surface),
        "verified_witness": sorted(named),
        "positive": sorted(positive),
        "ambiguous": sorted(borderline),
        "tp": len(scored & positive),
        "fp": len(scored - positive),
        "fn": len(positive - scored),
        "tn": 190 - len(borderline) - len(scored | positive),
    }


def diagnose():
    enc = Encoder()
    out = {}
    types = (
        pq.read_table(io.BytesIO(verified("hotpot.parquet")), columns=["type"])
        .column(0)
        .to_pylist()[50:250]
    )
    for name in ("hotpot", "scifact"):
        with Store("data/" + name + "-measured.sqlite") as db:
            x = db.load()
        if name == "hotpot":
            out["links"] = audit(x)
        rows = load(name)[1][50:]
        groups = (
            types
            if name == "hotpot"
            else ["one-source" if len(q.gold) == 1 else "multiple-source" for q in rows]
        )
        for group in sorted(set(groups)):
            subset = [q for q, g in zip(rows, groups, strict=True) if g == group]
            out[group] = {"n": len(subset)}
            for mode in ("lex", "dense", "hybrid", "combined", "walk"):
                out[group][mode] = average(
                    [evaluate(x, rank(x, q.text, mode, enc), q) for q in subset]
                )
    return out


if __name__ == "__main__":
    print(json.dumps(diagnose(), indent=2))
