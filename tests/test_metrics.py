import pytest

from passageway.corpus import Query
from passageway.documents import Passage
from passageway.metrics import coverage, interval, metrics


def test_rank():
    m = metrics(["z", "a", "a", "b"], {"a", "b"})
    assert m["recall1"] == 0 and m["complete5"] == 1
    assert m["mrr"] == 0.5 and m["map"] == pytest.approx((0.5 + 2 / 3) / 2)
    assert m["precision5"] == 0.4 and 0 < m["ndcg5"] < 1
    assert metrics([], {"x"})["empty"] == 1
    assert interval([1, 2], [1, 2]) == [0, 0]
    assert interval([2, 2], [1, 1]) == [1, 1]


def test_evidence():
    q = Query("id", "q", {"d"}, [("d", 2, 6)])
    assert coverage([Passage("d", 1, 4, "abc")], q)["all_spans"] == 0
    assert coverage([Passage("d", 1, 6, "abcde")], q)["all_spans"] == 1
