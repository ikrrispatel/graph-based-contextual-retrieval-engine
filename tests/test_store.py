import numpy as np

from passageway.store import Document, Store


class Fake:
    def embed(self, texts):
        return np.tile(np.eye(1, 384, dtype="f"), (len(texts), 1))

    def count(self, text):
        return len(text.split())


def test_store(tmp_path):
    db = tmp_path / "index"
    a = Document("x", "Paris and London")
    with Store(db) as s:
        assert s.update([a], Fake()) == 1
        assert s.update([a], Fake()) == 1
        assert s.update([Document("y", "London")], Fake()) == 2
    with Store(db) as s:
        x = s.load()
        assert len(x.ps) == 2 and x.lex.rank("Paris")
        s.update([Document("x", "Rome")], Fake(), ["y"])
        x = s.load()
        assert (
            x.version == 3 and x.vectors.shape == (1, 384) and not x.lex.rank("Paris")
        )
        assert "london" not in x.graph.entities
        s.update([], Fake(), ["x"])
        assert not s.load().ps
