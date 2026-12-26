from itertools import chain

import numpy as np

from .documents import windows
from .graph import Graph, signals
from .store import Snapshot, Store


def check(store: Store, encoder) -> Snapshot:
    if (
        store.db.execute("PRAGMA integrity_check").fetchone() != ("ok",)
        or store.db.execute("PRAGMA foreign_key_check").fetchone()
    ):
        raise ValueError("storage corruption")
    x = store.load()
    expected = list(
        chain.from_iterable(
            windows(d, store.size, store.overlap) for d in x.docs.values()
        )
    )
    if expected != x.ps or not np.allclose(
        np.linalg.norm(x.vectors, axis=1), 1, atol=1e-4
    ):
        raise ValueError("snapshot mismatch")
    graph = Graph(expected)
    if graph.links != x.graph.links:
        raise ValueError("citation mismatch")
    for i, p in enumerate(x.ps):
        if x.costs[i] != encoder.count(p.text) or signals(p)[0] != x.graph.names[i]:
            raise ValueError("stale derived data")
    return x
