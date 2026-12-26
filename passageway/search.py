from collections import defaultdict
from typing import NamedTuple

import numpy as np

from .dense import nearest
from .graph import mentions
from .lexical import top
from .store import Snapshot
from .walk import expand, pagerank

MODES = (
    "lex",
    "dense",
    "approx",
    "hybrid",
    "weighted",
    "graph",
    "lexgraph",
    "densegraph",
    "combined",
    "walk",
    "iterlex",
    "iterdense",
)


class Result(NamedTuple):
    snapshot: Snapshot
    scores: dict[int, float]
    channels: dict[str, dict[int, float]]
    paths: dict[int, list[tuple[int, str, int]]]


def fuse(channels, weighted=False):
    scores: dict[int, float] = defaultdict(float)
    for row in channels:
        if not row:
            continue
        lo, hi = min(row.values()), max(row.values())
        for r, (i, s) in enumerate(row.items(), 1):
            scores[i] += (
                ((s - lo) / (hi - lo) if hi != lo else 1.0)
                if weighted
                else 1 / (60 + r)
            )
    return top(scores, len(scores))


def rank(
    x: Snapshot,
    q: str,
    mode="combined",
    encoder=None,
    k=40,
    vector=None,
    depth=2,
    adj=None,
) -> Result:
    if (
        not q.strip()
        or len(q) > 4096
        or mode not in MODES
        or not 1 <= k <= 200
        or not 0 <= depth <= 3
    ):
        raise ValueError("query or budget")
    channels = {}
    paths = {}
    if mode not in ("dense", "approx", "densegraph", "iterdense", "graph"):
        channels["lex"] = x.lex.rank(q, k)
    if mode not in ("lex", "graph", "lexgraph", "iterlex"):
        v = encoder.embed([q])[0] if vector is None else vector
        channels["dense"] = nearest(x.vectors, v, k, mode == "approx")
    if mode == "iterlex" and channels["lex"]:
        i = next(iter(channels["lex"]))
        channels["feedback"] = x.lex.rank(q + " " + x.ps[i].text[:256], k)
    if mode == "iterdense" and channels["dense"]:
        u = v + x.vectors[next(iter(channels["dense"]))]
        channels["feedback"] = nearest(x.vectors, u / np.linalg.norm(u), k)
    if mode in ("graph", "lexgraph", "densegraph", "combined", "walk"):
        if mode == "graph":
            matched: dict[int, float] = defaultdict(float)
            for label in sorted(mentions(q, x.graph.normalize)):
                ids = x.graph.entities.get(label, [])
                if len(ids) <= 48:
                    for i in ids:
                        matched[i] += 1 / len(ids)
            initial = top(matched, k)
        else:
            initial = fuse(channels.values())
        seeds = {i: 1 / (r + 1) for r, i in enumerate(list(initial)[:6])}
        edges = x.adj if adj is None else adj
        values, paths = expand(edges, seeds, depth)
        if mode != "walk":
            induced = {
                i: {j: w for j, (_, w) in edges[i].items() if j in values}
                for i in values
            }
            values = pagerank(induced, seeds)
        channels["path" if mode == "walk" else "ppr"] = top(values, k)
    scores = (
        next(iter(channels.values()))
        if len(channels) == 1
        else top(fuse(channels.values(), mode == "weighted"), k)
    )
    return Result(x, scores, channels, paths)


def unique(x, result):
    if result.snapshot is not x:
        raise ValueError("wrong snapshot")
    seen = set()
    for i in result.scores:
        key = x.ps[i].key
        if key not in seen:
            seen.add(key)
            yield i
