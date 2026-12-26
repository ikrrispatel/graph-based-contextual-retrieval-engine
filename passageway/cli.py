import argparse
import json
from pathlib import Path
from time import perf_counter

from .context import package
from .dense import Encoder
from .documents import read
from .integrity import check
from .search import MODES, rank
from .store import Store


def run(argv=None, factory=Encoder):
    cli = argparse.ArgumentParser(prog="passageway")
    cli.add_argument("--db", type=Path, default=Path("index.sqlite"))
    cmd = cli.add_subparsers(dest="action", required=True)
    add = cmd.add_parser("put")
    add.add_argument("directory", type=Path)
    add.add_argument("names", nargs="+")
    cmd.add_parser("delete").add_argument("names", nargs="+")
    cmd.add_parser("check")
    cmd.add_parser("graph").add_argument("--source")
    search = cmd.add_parser("search")
    search.add_argument("query")
    search.add_argument("--method", choices=MODES, default="combined")
    search.add_argument("--budget", type=int, default=1024)
    search.add_argument("--policy", choices=["mmr", "rank", "raw"], default="mmr")
    search.add_argument("--depth", type=int, default=2)
    opts = cli.parse_args(argv)
    if opts.db.is_symlink() or (opts.action != "put" and not opts.db.is_file()):
        raise ValueError("invalid index path")
    with Store(opts.db) as db:
        if opts.action == "put":
            if len(opts.names) > 256:
                raise ValueError("batch too large")
            response = {
                "version": db.update(
                    [read(opts.directory, n) for n in opts.names], factory()
                )
            }
        elif opts.action == "delete":
            response = {"version": db.update([], None, opts.names)}
        elif opts.action == "check":
            response = {"version": check(db, factory()).version, "ok": True}
        elif opts.action == "graph":
            x = db.load()
            response = x.graph.stats()
            response["neighbors"] = [
                (x.ps[i].start, name, w, x.ps[j].key, x.ps[j].start)
                for i in x.graph.documents.get(opts.source, [])
                for j, (name, w) in x.adj[i].items()
            ][:100]
        else:
            enc = factory()
            x = db.load()
            start = perf_counter()
            response = package(
                x,
                rank(x, opts.query, opts.method, enc, depth=opts.depth),
                enc,
                opts.budget,
                opts.policy,
            )
            response["resident_ms"] = (perf_counter() - start) * 1000
        print(json.dumps(response, allow_nan=False))
