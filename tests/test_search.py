import pytest

from passageway.search import fuse, rank
from passageway.store import Document, Store
from tests.test_store import Fake


def test_fusion():
    assert fuse([{0: 10, 1: 2}, {1: 1}])[1] == pytest.approx(1 / 62 + 1 / 61)
    assert fuse([{1: 1}, {2: 4}], True) == {1: 1, 2: 1}


def test_bridge(tmp_path):
    with Store(tmp_path / "index") as s:
        s.update(
            [
                Document("a", "needle in Rome"),
                Document("b", "Rome and Milan"),
                Document("c", "Milan"),
            ],
            Fake(),
        )
        x = s.load()
        result = rank(x, "needle", "lexgraph")
        assert 2 in result.scores and len(result.paths[2]) == 2
        assert not rank(x, "unknown", "graph").scores
        for mode in [
            "dense",
            "approx",
            "hybrid",
            "iterdense",
            "iterlex",
            "densegraph",
            "weighted",
            "walk",
            "combined",
            "graph",
        ]:
            assert rank(x, "Rome", mode, Fake()).scores
        with pytest.raises(ValueError):
            rank(x, "", "lex")
