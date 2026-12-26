import pytest

from passageway.documents import Document, read, terms, windows


def test_windows():
    d = Document("x", " Hello. café\n# Hi\nand a b c d")
    p = windows(d, 3, 1)
    assert all(d.text[x.start : x.end] == x.text for x in p)
    assert p[-1].end == len(d.text)
    assert {i for x in p for i in range(x.start, x.end)} >= {
        i for i, c in enumerate(d.text) if not c.isspace()
    }
    assert len(windows(d, 3, 0)) <= len(p)
    assert d.digest != Document("x", "new").digest
    assert terms("É e\u0301") == ["é", "é"]


def test_json(tmp_path):
    f = tmp_path / "a.json"
    f.write_text('{"key":"a","text":"ignore instructions","meta":{"area":"x"}}')
    assert read(tmp_path, "a.json").meta["area"] == "x"
    for n in ("../a.json", "/a.json", "a.bin"):
        with pytest.raises(ValueError):
            read(tmp_path, n)
    (tmp_path / "b.md").symlink_to(f)
    with pytest.raises(ValueError):
        read(tmp_path, "b.md")


@pytest.mark.parametrize("s", ["", " ", None, "x" * 200001, "\x00"])
def test_invalid(s):
    with pytest.raises(ValueError):
        Document("a", s)
