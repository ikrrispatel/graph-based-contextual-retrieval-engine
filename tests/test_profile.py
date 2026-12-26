import json
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    "name,n,passages", [("hotpot", 2477, 3151), ("scifact", 5183, 13237)]
)
def test_report(name, n, passages):
    report = json.loads(Path(f"reports/{name}-capacity.json").read_text())
    assert report["stats"]["documents"] == n and report["stats"]["passages"] == passages
    assert report["docs_s"] == pytest.approx(n / report["build_seconds"])
    assert report["passages_s"] == pytest.approx(passages / report["build_seconds"])
    assert (
        report["storage_bytes"] > passages * 384 * 4 and min(report["qps"].values()) > 0
    )
