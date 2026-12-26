from pathlib import Path

import numpy as np
import pytest

from passageway.dense import Encoder, nearest


def test_similarity():
    x = np.eye(3, dtype=np.float32)
    assert list(nearest(x, x[2], 2)) == [2, 0]
    assert list(nearest(x, x[1], 1, True)) == [1]


@pytest.mark.skipif(not Path("data/model.onnx").is_file(), reason="run fetch.sh")
def test_model():
    enc = Encoder()
    assert enc.count("test " * 600) == 600
    x = enc.embed(["A short test.", "test " * 500, "a puppy"])
    assert x.shape == (3, 384)
    assert np.allclose(np.linalg.norm(x, axis=1), 1)
    assert np.allclose(x[0], enc.embed(["A short test."])[0], atol=2e-6)
    assert x[0, :4] / x[0, 0] == pytest.approx(
        np.array([0.09339496, 0.401392, 0.21109647, 0.37618604]) / 0.09339496, rel=0.001
    )
    assert next(iter(nearest(x, x[1]))) == 1
