"""Public study inputs only. Judgments never enter engine objects."""

import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path
from typing import NamedTuple


class Query(NamedTuple):
    key: str
    text: str
    gold: set[str]
    spans: list[tuple[str, int, int]]


def verified(name, root=Path("data")):
    sums = Path(__file__).resolve().parents[1] / "references/SHA256SUMS"
    expected = {
        Path(f).name: h for h, f in (x.split() for x in sums.read_text().splitlines())
    }
    if name not in expected:
        raise ValueError("unknown artifact")
    path = root / name
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 110000000:
        raise ValueError("unsafe input")
    blob = path.read_bytes()
    if hashlib.sha256(blob).hexdigest() != expected[name]:
        raise ValueError("artifact digest")
    return blob


def load(name):
    rows = []
    if name == "hotpot":
        import pyarrow.parquet as pq

        docs: dict[str, str] = {}
        data = (
            pq.read_table(io.BytesIO(verified("hotpot.parquet")))
            .slice(0, 250)
            .to_pylist()
        )
        for r in data:
            c = r["context"]
            pairs = dict(zip(c["title"], c["sentences"], strict=True))
            for title, sent in pairs.items():
                text = title + "\n" + "".join(sent)
                if docs.setdefault(title, text) != text:
                    raise ValueError("conflicting sources")
            s = r["supporting_facts"]
            spans = []
            for k, i in zip(s["title"], s["sent_id"], strict=True):
                line = pairs[k][i]
                start = len(k) + 1 + len("".join(pairs[k][:i]))
                spans.append(
                    (
                        k,
                        start + len(line) - len(line.lstrip()),
                        start + len(line.rstrip()),
                    )
                )
            rows.append(Query(r["id"], r["question"], set(s["title"]), spans))
    elif name == "scifact":
        with zipfile.ZipFile(io.BytesIO(verified("scifact.zip"))) as z:

            def read(key):
                return map(json.loads, z.read("scifact/" + key + ".jsonl").splitlines())

            docs = {r["_id"]: r["title"] + "\n" + r["text"] for r in read("corpus")}
            labels: dict[str, set[str]] = {}
            for row in csv.DictReader(
                z.read("scifact/qrels/test.tsv").decode().splitlines(), delimiter="\t"
            ):
                if int(row["score"]) > 0:
                    labels.setdefault(row["query-id"], set()).add(row["corpus-id"])
            rows = [
                Query(r["_id"], r["text"], labels[r["_id"]], [])
                for r in read("queries")
                if r["_id"] in labels
            ]
    else:
        raise ValueError(name)
    return dict(sorted(docs.items())), rows
