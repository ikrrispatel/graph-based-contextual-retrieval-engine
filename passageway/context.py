import numpy as np

from .search import Result
from .store import Snapshot


def choose(x: Snapshot, r: Result, budget: int, policy="mmr") -> list[int]:
    if r.snapshot is not x:
        raise ValueError("wrong snapshot")
    if policy not in ("mmr", "rank", "raw") or not 0 <= budget <= 100000:
        raise ValueError("budget or policy")
    ids = list(r.scores)
    if not ids:
        return []
    relevance = 1 / (1 + np.arange(len(ids)) * 0.12)
    vectors = x.vectors[ids]
    redundancy = np.zeros(len(ids))
    remaining = list(range(len(ids)))
    selected = []
    seen = set()
    while remaining:
        good = [
            j
            for j in remaining
            if x.costs[ids[j]] <= budget
            and (policy == "raw" or x.ps[ids[j]].text not in seen)
        ]
        if not good:
            break
        j = (
            max(good, key=lambda j: relevance[j] - 0.35 * redundancy[j])
            if policy == "mmr"
            else good[0]
        )
        i = ids[j]
        remaining.remove(j)
        seen.add(x.ps[i].text)
        selected.append(i)
        budget -= x.costs[i]
        if policy == "mmr":
            redundancy = np.maximum(redundancy, vectors @ vectors[j])
    return selected


def package(x: Snapshot, r: Result, encoder, budget: int, policy="mmr"):
    evidence = []
    for i in choose(x, r, budget, policy):
        p = x.ps[i]
        d = x.docs[p.key]
        if p.text != d.text[p.start : p.end] or encoder.count(p.text) != x.costs[i]:
            raise ValueError("stale citation")
        path = [
            {
                "origin": x.ps[a].key,
                "start": x.ps[a].start,
                "relation": label,
                "destination": x.ps[b].key,
                "target_start": x.ps[b].start,
            }
            for a, label, b in r.paths.get(i, [])
        ]
        methods = {
            m: {"score": row[i], "rank": list(row).index(i) + 1}
            for m, row in r.channels.items()
            if i in row
        }
        evidence.append(
            {
                "source": p.key,
                "start": p.start,
                "end": p.end,
                "text": p.text,
                "metadata": d.meta,
                "sha256": d.digest,
                "score": r.scores[i],
                "methods": methods,
                "witness": path,
                "tokens": x.costs[i],
            }
        )
    tokens = encoder.count("\n\n".join(e["text"] for e in evidence))
    if tokens > budget or tokens != sum(e["tokens"] for e in evidence):
        raise ValueError("token mismatch")
    return {
        "version": x.version,
        "tokens": tokens,
        "budget": budget,
        "evidence": evidence,
    }
