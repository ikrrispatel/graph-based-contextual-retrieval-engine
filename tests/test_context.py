import pytest

from passageway.context import choose, package
from passageway.search import rank
from passageway.store import Document, Store
from tests.test_store import Fake


def test_pack(tmp_path):
    with Store(tmp_path / "d") as s:
        s.update(
            [Document("a", "cat dog"), Document("b", "cat dog"), Document("c", "cat")],
            Fake(),
        )
        x = s.load()
        r = rank(x, "cat", "lex")
        assert len(choose(x, r, 8)) == 2
        assert len(choose(x, r, 8, "raw")) == 3
        assert not choose(x, r, 0)
        report = package(x, r, Fake(), 3)
        assert report["tokens"] == 3 and report["evidence"][0]["source"] == "c"
        x.docs["c"] = Document("c", "dog")
        with pytest.raises(ValueError):
            package(x, r, Fake(), 3)


def test_snapshot_identity(tmp_path):
    with Store(tmp_path / "test") as s:
        s.update(
            [Document("a", "query Citation"), Document("b", "Citation elsewhere")],
            Fake(),
        )
        x = s.load()
        r = rank(x, "query", "lexgraph")
        with pytest.raises(ValueError):
            choose(s.load(), r, 32)
        assert r.paths[1][0][1] == "entity:citation"
