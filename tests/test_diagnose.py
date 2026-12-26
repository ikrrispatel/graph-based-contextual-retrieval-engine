import json
from pathlib import Path

from passageway.diagnose import audit
from passageway.store import Document, Store
from tests.test_store import Fake


def test_pairs(tmp_path):
    with Store(tmp_path / "test") as s:
        s.update(
            [
                Document(str(i).zfill(2), "Rome" if i in [0, 17] else "none")
                for i in range(20)
            ],
            Fake(),
        )
        out = audit(s.load())
        assert out["tp"] == 1 and out["predicted"] == [(0, 17)]


def test_counts():
    result = json.loads(Path("reports/subgroups.json").read_text())
    links = result["links"]
    assert sum(links[k] for k in ["tp", "fp", "fn", "tn"]) == 188
    assert result["bridge"]["n"] + result["comparison"]["n"] == 200
    assert result["one-source"]["n"] + result["multiple-source"]["n"] == 250
