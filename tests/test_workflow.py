import re
from pathlib import Path

import yaml


def test_action_pins():
    w = yaml.safe_load(Path(".github/workflows/check.yml").read_text())
    assert w["permissions"] == {"contents": "read"}
    steps = w["jobs"]["contracts"]["steps"]
    pins = [s["uses"] for s in steps if "uses" in s]
    assert len(pins) == 2 and all(
        re.fullmatch(r"[A-Za-z0-9/-]+@[0-9a-f]{40}", pin) for pin in pins
    )
    assert steps[0]["with"]["persist-credentials"] is False
