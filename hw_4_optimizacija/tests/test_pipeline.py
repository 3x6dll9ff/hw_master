import math

import numpy as np
import pytest

from pipeline import chunked_pipeline, dask_pipeline, fast_pipeline, generate_data, load_chunk, slow_pipeline


def close(a, b) -> bool:
    return math.isclose(a[0], b[0], rel_tol=1e-9) and a[1] == b[1]


@pytest.mark.parametrize("n", [1, 10, 10_001])
def test_numpy_matches_python(n):
    data = generate_data(n, seed=n)
    assert close(fast_pipeline(data), slow_pipeline(data))


def test_known_values():
    data = np.array([[3.0, 4.0, 0.0], [1.0, 0.0, 0.0]])  # intenziteti 5 i 1
    assert slow_pipeline(data) == (3.0, 1)
    assert fast_pipeline(data) == (3.0, 1)


def test_chunked_and_dask_match_single_array():
    whole = np.concatenate([load_chunk(i, rows=5_000) for i in range(7)])
    expected = slow_pipeline(whole)
    assert close(chunked_pipeline(7, rows=5_000), expected)
    assert close(dask_pipeline(7, rows=5_000), expected)
