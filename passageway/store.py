"""One writer per transaction. Readers materialize independent immutable-by-convention views."""

import hashlib
import json
import sqlite3
from contextlib import AbstractContextManager

import numpy as np

from .documents import Document, Passage, windows
from .graph import Graph, signals
from .lexical import BM25
from .walk import project


class Snapshot:
    def __init__(self, version, docs, ps, vectors, costs, edges):
        self.version, self.docs, self.ps = version, docs, ps
        self.vectors, self.costs = vectors, costs
        self.lex = BM25()
        for i, p in enumerate(ps):
            self.lex.put(i, p.text)
        self.graph = Graph(ps, edges)
        self.adj = project(self.graph)


class Store(AbstractContextManager):
    def __init__(self, path, size=120, overlap=16):
        if not 0 <= overlap < size <= 512:
            raise ValueError("window bounds")
        db = sqlite3.connect(path, timeout=15)
        self.db = db
        self.size, self.overlap = size, overlap
        try:
            self._initialize(db, size, overlap)
        except BaseException:
            db.close()
            raise

    @staticmethod
    def _initialize(db, size, overlap):
        db.executescript("""
  PRAGMA foreign_keys=ON;
  PRAGMA trusted_schema=OFF;
  PRAGMA journal_mode=WAL;
  CREATE TABLE IF NOT EXISTS options(id INTEGER PRIMARY KEY,version INTEGER,size INTEGER,overlap INTEGER,format TEXT);
  CREATE TABLE IF NOT EXISTS docs(k TEXT PRIMARY KEY,t TEXT,meta TEXT,h TEXT);
  CREATE TABLE IF NOT EXISTS parts(k TEXT REFERENCES docs ON DELETE CASCADE,a INTEGER,b INTEGER,cost INTEGER,signals TEXT,v BLOB,checksum TEXT,PRIMARY KEY(k,a));
  """)
        fmt = (size, overlap, "minilm-1110a243/v1")
        with db:
            if db.execute("SELECT 1 FROM options WHERE id=1").fetchone() is None:
                db.execute("INSERT OR IGNORE INTO options VALUES(1,0,?,?,?)", fmt)
            if (
                db.execute(
                    "SELECT size,overlap,format FROM options WHERE id=1"
                ).fetchone()
                != fmt
            ):
                raise ValueError("index settings mismatch")

    def __exit__(self, *exc):
        self.close()

    def close(self):
        self.db.close()

    def update(self, docs: list[Document], encoder, delete=()):
        if isinstance(delete, (str, bytes)):
            raise TypeError("expect collection")
        delete = tuple(delete)
        if len(docs) > 10000 or sum(len(d.text) for d in docs) > 16_000_000:
            raise ValueError("batch exceeds limits")
        keys = {d.key for d in docs}
        if len(keys) != len(docs) or keys.intersection(delete):
            raise ValueError("ambiguous update")
        db = self.db
        with db:
            db.execute("BEGIN IMMEDIATE")
            changed = False
            for k in delete:
                changed |= db.execute("DELETE FROM docs WHERE k=?", (k,)).rowcount > 0
            pending = []
            for d in docs:
                meta = json.dumps(d.meta, sort_keys=True)
                if db.execute(
                    "SELECT h,meta FROM docs WHERE k=?", (d.key,)
                ).fetchone() == (d.digest, meta):
                    continue
                changed = True
                db.execute("DELETE FROM docs WHERE k=?", (d.key,))
                db.execute(
                    "INSERT INTO docs VALUES(?,?,?,?)", (d.key, d.text, meta, d.digest)
                )
                pending.extend(windows(d, self.size, self.overlap))
                if len(pending) > 50000:
                    raise ValueError("too many passages")
            if (
                db.execute("SELECT count(*) FROM parts").fetchone()[0] + len(pending)
                > 50000
                or db.execute("SELECT coalesce(sum(length(t)),0) FROM docs").fetchone()[
                    0
                ]
                > 32_000_000
            ):
                raise ValueError("index exceeds limits")
            for i in range(0, len(pending), 512):
                group = pending[i : i + 512]
                vecs = encoder.embed([p.text for p in group])
                for p, v in zip(group, vecs, strict=True):
                    blob = v.astype("<f4").tobytes()
                    db.execute(
                        "INSERT INTO parts VALUES(?,?,?,?,?,?,?)",
                        (
                            p.key,
                            p.start,
                            p.end,
                            encoder.count(p.text),
                            json.dumps(signals(p)),
                            blob,
                            hashlib.sha256(blob).hexdigest(),
                        ),
                    )
            if changed:
                db.execute("UPDATE options SET version=version+1")
            return db.execute("SELECT version FROM options").fetchone()[0]

    def load(self) -> Snapshot:
        db = self.db
        with db:
            db.execute("BEGIN")
            version = db.execute("SELECT version FROM options").fetchone()[0]
            docs = {}
            for k, t, m, h in db.execute("SELECT * FROM docs ORDER BY k"):
                d = Document(k, t, json.loads(m))
                if d.digest != h:
                    raise ValueError("document checksum")
                docs[k] = d
            ps, vs, costs, edges = [], [], [], []
            for k, a, b, c, e, v, h in db.execute("SELECT * FROM parts ORDER BY k,a"):
                if len(v) != 1536 or hashlib.sha256(v).hexdigest() != h:
                    raise ValueError("vector checksum")
                if k not in docs or not 0 <= a < b <= len(docs[k].text):
                    raise ValueError("invalid offsets")
                ps.append(Passage(k, a, b, docs[k].text[a:b]))
                vs.append(np.frombuffer(v, dtype="<f4"))
                costs.append(c)
                if json.loads(e) != list(signals(ps[-1])):
                    raise ValueError("stale edges")
                edges.append(json.loads(e))
        return Snapshot(
            version,
            docs,
            ps,
            np.asarray(vs, dtype=np.float32).reshape(-1, 384),
            costs,
            edges,
        )
