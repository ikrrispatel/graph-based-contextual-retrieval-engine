import pytest, concurrent.futures
from passageway.store import Store, Document
from passageway.integrity import check
from tests.test_store import Fake


def test_rollback_and_views(tmp_path):
    path = tmp_path / "index"
    with Store(path) as a, Store(path) as b:
        a.update([Document("x", "Paris")], Fake())

        class Failure(Fake):
            def embed(self, ts):
                assert b.load().ps[0].text == "Paris"
                raise InterruptedError()

        with pytest.raises(InterruptedError):
            a.update([Document("x", "Rome")], Failure())
        assert a.load().version == 1
        with concurrent.futures.ThreadPoolExecutor(3) as pool:

            def write(i):
                with Store(path) as writer:
                    return writer.update([Document(str(i), "London")], Fake())

            assert sorted(pool.map(write, range(3))) == [2, 3, 4]
        assert check(b, Fake()).version == 4
    with Store(path) as s:
        with s.db:
            s.db.execute("delete from parts")
        with pytest.raises(ValueError):
            check(s, Fake())


def test_reopen(tmp_path):
    p = tmp_path / "demo"
    with Store(p) as s:
        s.update([Document("x", "Paris")], Fake())
        s.db.execute("begin immediate")
        s.db.execute("delete from docs")
    with Store(p) as s:
        assert check(s, Fake()).ps
        with s.db:
            s.db.execute("update parts set v=x'00'")
        with pytest.raises(ValueError):
            s.load()
