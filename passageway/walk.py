from math import log2
from random import Random

import numpy as np

from .graph import Graph

Adj = dict[int, dict[int, tuple[str, float]]]


def project(g: Graph, degree=48, fan=16, weighted=True, noise=0.0, drop=0.0) -> Adj:
    """Bound shared-entity fanout. Keep a single best witness per destination."""
    rng = Random(15)
    adj: Adj = {}
    for i, labels in enumerate(g.names):
        edges = dict(g.links.get(i, {}))
        for label in labels:
            group = g.entities[label]
            if len(group) > degree:
                continue
            w = 1 / log2(1 + len(group))
            if w < 0.17:
                continue
            for j in group:
                if i != j and w > edges.get(j, ("", 0))[1]:
                    edges[j] = ("entity:" + label, w)
        if noise and rng.random() < noise:
            j = rng.randrange(len(g.names))
            if j != i:
                edges[j] = ("perturbation", 0.85)
        adj[i] = {
            j: (name, w if weighted else 1.0)
            for j, (name, w) in sorted(edges.items(), key=lambda x: (-x[1][1], x[0]))[
                :fan
            ]
            if not drop or rng.random() >= drop
        }
    return adj


def expand(adj: Adj, seeds: dict[int, float], depth=2, limit=120):
    scores = dict(seeds)
    paths: dict[int, list[tuple[int, str, int]]] = {s: [] for s in seeds}
    frontier = set(seeds)
    for _ in range(depth):
        nxt = set()
        for i in sorted(frontier, key=lambda i: (-scores[i], i)):
            for j, (rel, w) in adj[i].items():
                if j in scores and j not in nxt:
                    continue
                if j not in scores and len(scores) >= limit:
                    continue
                candidate = scores[i] * 0.8 * w
                if candidate > scores.get(j, 0):
                    paths[j] = paths[i] + [(i, rel, j)]
                    scores[j] = candidate
                    nxt.add(j)
        frontier = nxt
    return scores, paths


def pagerank(
    adj: dict[int, dict[int, float]], seeds: dict[int, float], steps=200, tol=1e-9
):
    """Restart at seeds on sink visits. Stop by global L1 iterate difference."""
    if not seeds:
        return {}
    total = sum(seeds.values())
    if total <= 0 or any(s < 0 or i not in adj for i, s in seeds.items()):
        raise ValueError("invalid seeds")
    if len(adj) > 120:
        raise ValueError("diffusion limit")
    index = {i: n for n, i in enumerate(adj)}
    p = np.array([seeds.get(i, 0) / total for i in adj])
    # Column-stochastic kernel on the bounded induced graph only.
    kernel = np.zeros((len(adj), len(adj)))
    for i, edges in adj.items():
        if not edges:
            kernel[:, index[i]] = p
            continue
        weight = sum(edges.values())
        for j, w in edges.items():
            if w <= 0 or j not in index:
                raise ValueError("bad edge")
            kernel[index[j], index[i]] = w / weight
    kernel *= 0.85
    restart = 0.15 * p
    x = p
    for _ in range(steps):
        y = restart + kernel @ x
        if np.abs(x - y).sum() < tol:
            return dict(zip(index, y.tolist(), strict=True))
        x = y
    raise RuntimeError("PageRank failed to converge")
