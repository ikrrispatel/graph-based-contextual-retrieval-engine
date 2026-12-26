import math
import sqlite3

import pytest

from passageway.lexical import BM25


def test_score():
    b = BM25()
    con = sqlite3.connect(":memory:")
    con.execute("create virtual table docs using fts5(content)")
    for i, s in enumerate(["x x y", "x y", "y", "z z", "z y"]):
        b.put(i, s)
        con.execute("insert into docs(rowid,content) values (?,?)", (i, s))
    score = b.rank("x x")
    assert score[0] == pytest.approx(math.log(2.4) * 4.4 / 3.65)
    # FTS5 uses log odds, our variant uses log(1 + odds).
    assert {
        i: s * math.log(1.4) / math.log(2.4) for i, s in score.items()
    } == pytest.approx(
        dict(con.execute("select rowid,-bm25(docs) from docs where docs match 'x'"))
    )
    con.close()
    b.put(0, "y")
    assert list(b.rank("x")) == [1]
    b.drop(1)
    assert "x" not in b.post and not b.rank("x")
    assert b.total == 6
