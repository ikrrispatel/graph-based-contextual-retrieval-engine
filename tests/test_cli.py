import json

import pytest

from passageway.cli import run
from tests.test_store import Fake


def test_cli(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    for name, text in [("one.txt", "Paris and London"), ("two.md", "London and Rome")]:
        (tmp_path / name).write_text(text)

    def call(*args):
        run(list(args), Fake)
        return json.loads(capsys.readouterr().out)

    assert call("put", ".", "one.txt", "two.md")["version"] == 1
    assert call("graph", "--source", "one.txt")["neighbors"]
    assert call("check")["ok"]
    a = call("search", "Paris", "--method", "lexgraph")
    assert a["evidence"][1]["witness"]
    assert call("delete", "two.md")["version"] == 2
    assert len(call("search", "Paris")["evidence"]) == 1
    with pytest.raises(ValueError):
        call("put", ".", "../abc.txt")
