import pytest

from passageway import capacity
from passageway.capacity import measure
from passageway.corpus import Query
from tests.test_store import Fake


def test_capacity(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").mkdir()
    docs = {str(i): "Paris France city" for i in range(100)}
    monkeypatch.setattr(
        capacity,
        "load",
        lambda name: (docs, [Query(str(i), "city", {"x"}, []) for i in range(50)]),
    )
    monkeypatch.setattr(capacity, "Encoder", Fake)
    m = measure("hotpot")
    assert m["stats"]["passages"] == 100 and m["storage_bytes"] > 0
    assert m["replace_refresh_ms"] >= m["replace_ms"] > 0
    with pytest.raises(ValueError):
        measure("hotpot")
