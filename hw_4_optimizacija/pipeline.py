"""Pipeline obrade senzorskih mjerenja (akcelerometar x, y, z).

Za svako mjerenje računa se intenzitet vektora sqrt(x² + y² + z²), a zatim
prosječan intenzitet i broj "udara" (intenzitet iznad praga).

  - slow_pipeline:     čisti Python, petlja red po red (polazna, spora verzija)
  - fast_pipeline:     NumPy vektorizacija, isti rezultat
  - chunked_pipeline:  veliki skup podataka koji se učitava u blokovima, sekvencijalno (NumPy)
  - dask_pipeline:     isti blokovi, paralelno pomoću Dask-a
"""
import math

import dask
import numpy as np

THRESHOLD = 2.5
CHUNK_ROWS = 1_000_000


def generate_data(n: int, seed: int = 42) -> np.ndarray:
    """n mjerenja oblika (n, 3), float64."""
    return np.random.default_rng(seed).normal(0.0, 1.0, size=(n, 3))


def magnitude(x: float, y: float, z: float) -> float:
    return math.sqrt(x * x + y * y + z * z)


def slow_pipeline(data, threshold: float = THRESHOLD) -> tuple[float, int]:
    total = 0.0
    hits = 0
    for row in data.tolist():
        m = magnitude(row[0], row[1], row[2])
        total += m
        if m > threshold:
            hits += 1
    return total / len(data), hits


def fast_pipeline(data: np.ndarray, threshold: float = THRESHOLD) -> tuple[float, int]:
    m = np.sqrt(np.einsum("ij,ij->i", data, data))
    return float(m.mean()), int(np.count_nonzero(m > threshold))


# ---- Veliki skup podataka: n_chunks blokova, nikad cio u memoriji ----

def load_chunk(i: int, rows: int = CHUNK_ROWS, seed: int = 42) -> np.ndarray:
    """Simulira učitavanje i-te particije (npr. i-tog fajla) velikog skupa."""
    return np.random.default_rng([seed, i]).normal(0.0, 1.0, size=(rows, 3))


def _block_stats(block: np.ndarray, threshold: float) -> tuple[float, int, int]:
    m = np.sqrt(np.einsum("ij,ij->i", block, block))
    return float(m.sum()), int(np.count_nonzero(m > threshold)), len(m)


def _combine(parts) -> tuple[float, int]:
    return sum(p[0] for p in parts) / sum(p[2] for p in parts), sum(p[1] for p in parts)


def chunked_pipeline(n_chunks: int, rows: int = CHUNK_ROWS, threshold: float = THRESHOLD) -> tuple[float, int]:
    return _combine([_block_stats(load_chunk(i, rows), threshold) for i in range(n_chunks)])


def dask_pipeline(n_chunks: int, rows: int = CHUNK_ROWS, threshold: float = THRESHOLD) -> tuple[float, int]:
    tasks = [dask.delayed(_block_stats)(dask.delayed(load_chunk)(i, rows), threshold) for i in range(n_chunks)]
    return _combine(dask.compute(*tasks, scheduler="threads"))
