import json
from pathlib import Path

import pytest

from passageway.corpus import Query
from passageway.report import render
from passageway.search import MODES
from passageway.store import Document, Store
from passageway.study import average, compare
from tests.test_store import Fake


def test_fixture(tmp_path):
    with Store(tmp_path / "db") as s:
        s.update([Document("x", "Paris"), Document("y", "London")], Fake())
        x = s.load()
    q = Query("1", "Paris", {"x"}, [("x", 0, 5)])
    a = compare(x, [q], Fake(), "complete10")
    assert a["modes"]["lex"]["all_spans10"] == 1
    assert a["contexts"]["combined-rank-512"]["tokens"] == 2
    b = compare(x, [q._replace(gold={"y"})], Fake(), "complete10")
    assert b["modes"]["lex"]["recall1"] == 0
    assert average([{"a": 0}, {"a": 1}]) == {"a": 0.5}


@pytest.mark.parametrize("name,n", [("hotpot", 200), ("scifact", 250)])
def test_evidence(name, n):
    data = json.loads(Path("reports/" + name + ".json").read_text())
    assert data["development"]["n"] == 50
    assert data["held"]["n"] == data["repeat"]["n"] == n
    assert set(data["held"]["modes"]) == set(MODES)
    for k, row in data["held"]["modes"].items():
        for key in [
            "recall1",
            "recall5",
            "recall10",
            "recall20",
            "ndcg10",
            "complete10",
            "mrr",
            "map",
        ]:
            assert 0 <= row[key] <= 1 and row[key] == pytest.approx(
                data["repeat"]["modes"][k][key]
            )
        assert row["ms"] == sorted(row["ms"])
    for key, row in data["held"]["contexts"].items():
        assert row["tokens"] <= int(key.split("-")[-1])
    if name == "hotpot":
        assert data["labels"]["n"] == 20
        assert data["ablation"]["default"]["complete10"] == pytest.approx(
            data["held"]["modes"]["combined"]["complete10"]
        )


def test_render(capsys):
    render()
    assert Path("reports/results.md").read_text() == capsys.readouterr().out


def test_parallel_packages(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    from passageway.context import package
    from passageway.search import rank

    with Store(tmp_path / "parallel") as s:
        s.update(
            [Document(str(i), "London and Paris " + str(i)) for i in range(32)], Fake()
        )
        x = s.load()

    def query(i):
        return package(x, rank(x, "Paris " + str(i), "combined", Fake()), Fake(), 64)

    expected = list(map(query, range(30)))
    with ThreadPoolExecutor(4) as pool:
        assert list(pool.map(query, range(30))) == expected


def test_all_ablations_on_fixture(tmp_path):
    from passageway.study import ablate

    docs = {"a": "Paris", "b": "Rome"}
    rows = [Query("id", "Paris", {"a"}, [])]
    with Store(tmp_path / "test") as db:
        db.update([Document(k, v) for k, v in docs.items()], Fake())
        result = ablate(db.load(), rows, Fake(), docs)
    assert len(result) == 13 and all(row["recall10"] == 1 for row in result.values())
