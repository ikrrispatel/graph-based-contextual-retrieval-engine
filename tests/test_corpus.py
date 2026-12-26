from pathlib import Path

import pytest

from passageway.corpus import load, verified


def test_bad_digest(tmp_path):
    (tmp_path / "scifact.zip").write_bytes(b"oops")
    with pytest.raises(ValueError):
        verified("scifact.zip", tmp_path)


@pytest.mark.skipif(
    not Path("data/hotpot.parquet").exists(), reason="download with fetch.sh"
)
@pytest.mark.parametrize("name,n,q", [("hotpot", 2477, 250), ("scifact", 5183, 300)])
def test_data(name, n, q):
    docs, rows = load(name)
    assert len(docs) == n and len(rows) == q
    assert len({r.key for r in rows}) == q
    assert all(r.gold and r.gold <= docs.keys() for r in rows)
    assert all(0 <= a < b <= len(docs[k]) for r in rows for k, a, b in r.spans)
    print(name, sum(len(x.gold) for x in rows), sum(len(x.spans) for x in rows))
