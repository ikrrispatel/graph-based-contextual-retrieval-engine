"""Measure successful fresh builds only. Run each corpus in a fresh process."""

import json
import resource
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter as clock

from .context import package
from .corpus import load
from .dense import Encoder
from .graph import Graph
from .search import rank
from .store import Document, Store
from .walk import project


def measure(name):
    if name not in ("hotpot", "scifact"):
        raise ValueError("unknown corpus")
    docs, queries = load(name)
    batch = [Document(k, v) for k, v in docs.items()]
    start = clock()
    e = Encoder()
    init = clock() - start
    path = Path("data") / (name + "-measured.sqlite")
    if path.exists():
        raise ValueError("use clean data directory for build")
    start = clock()
    with Store(path) as db:
        db.update(batch, e)
        x = db.load()
    build = clock() - start
    size = path.stat().st_size
    t = clock()
    project(Graph(x.ps))
    graph = clock() - t
    start = clock()
    fresh = Encoder()
    with Store(path) as db:
        snap = db.load()
    package(snap, rank(snap, queries[0].text, "combined", fresh), fresh, 1024)
    cold = clock() - start
    del fresh, snap

    def query(row):
        return package(x, rank(x, row.text, "combined", e), e, 1024)["tokens"]

    throughput = {}
    for workers in [1, 2, 4]:
        with ThreadPoolExecutor(workers) as pool:
            start = clock()
            answers = list(pool.map(query, queries[:50]))
            throughput[workers] = 50 / (clock() - start)
            if workers == 1:
                expected = answers
            elif expected != answers:
                raise ValueError("parallel divergence")
    with tempfile.TemporaryDirectory() as tmp, Store(Path(tmp) / "delta") as db:
        sample = batch[:100]
        t = clock()
        db.update(sample, e)
        db.load()
        rebuild = clock() - t
        t = clock()
        db.update([Document(sample[0].key, sample[0].text + " Revision.")], e)
        delta = clock() - t
        db.load()
        refresh = clock() - t
    return {
        "stats": x.graph.stats(),
        "encoder_seconds": init,
        "build_seconds": build,
        "docs_s": len(docs) / build,
        "passages_s": len(x.ps) / build,
        "graph_passages_s": len(x.ps) / graph,
        "storage_bytes": size,
        "cold_ms": 1000 * cold,
        "qps": throughput,
        "rebuild100_ms": rebuild * 1000,
        "replace_ms": delta * 1000,
        "replace_refresh_ms": refresh * 1000,
        "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        * (1 if sys.platform == "darwin" else 1024),
        "over_limit": sum(c > 254 for c in x.costs),
    }


if __name__ == "__main__":
    print(json.dumps(measure(sys.argv[1]), indent=2))
