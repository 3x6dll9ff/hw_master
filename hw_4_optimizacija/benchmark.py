"""Profilisanje, mjerenje ubrzanja i Dask skaliranje.

Pokretanje (iz foldera hw_4_optimizacija):  python benchmark.py
Rezultati: results/profile_slow.txt, results/results.md, results/speedup.png
"""
import cProfile
import io
import math
import pstats
import timeit
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from pipeline import CHUNK_ROWS, chunked_pipeline, dask_pipeline, fast_pipeline, generate_data, slow_pipeline  # noqa: E402

OUT = Path(__file__).parent / "results"
SPEEDUP_SIZES = [100_000, 1_000_000, 3_000_000]
DASK_CHUNKS = [10, 50, 200]  # x 1M redova; 200M redova = 4.8 GB, nikad cio u memoriji


def best_time(fn, data, repeat: int) -> float:
    return min(timeit.repeat(lambda: fn(data), number=1, repeat=repeat))


def same(a, b) -> bool:
    return math.isclose(a[0], b[0], rel_tol=1e-9) and a[1] == b[1]


def profile_slow() -> str:
    data = generate_data(1_000_000)
    prof = cProfile.Profile()
    prof.runcall(slow_pipeline, data)
    buf = io.StringIO()
    pstats.Stats(prof, stream=buf).strip_dirs().sort_stats("tottime").print_stats(8)
    return buf.getvalue()


def main() -> None:
    OUT.mkdir(exist_ok=True)

    print("== cProfile: slow_pipeline, 1M redova ==")
    report = profile_slow()
    print(report)
    (OUT / "profile_slow.txt").write_text(report)

    print("== Python vs NumPy ==")
    rows1 = []
    for n in SPEEDUP_SIZES:
        data = generate_data(n)
        assert same(slow_pipeline(data), fast_pipeline(data)), "rezultati se razlikuju"
        t_slow = best_time(slow_pipeline, data, 3)
        t_fast = best_time(fast_pipeline, data, 5)
        rows1.append((n, t_slow, t_fast, t_slow / t_fast))
        print(f"n={n:>11,}  python={t_slow:8.3f}s  numpy={t_fast:8.4f}s  x{t_slow / t_fast:6.1f}")

    print("== NumPy po blokovima (sekvencijalno) vs Dask (paralelno) ==")
    rows2 = []
    for k in DASK_CHUNKS:
        assert same(chunked_pipeline(k), dask_pipeline(k)), "rezultati se razlikuju"
        t_np = best_time(chunked_pipeline, k, 2)
        t_dask = best_time(dask_pipeline, k, 2)
        n = k * CHUNK_ROWS
        rows2.append((n, t_np, t_dask, t_np / t_dask))
        print(f"n={n:>11,}  numpy={t_np:8.3f}s  dask={t_dask:8.3f}s  x{t_np / t_dask:6.2f}")

    md = ["| Broj redova | Čisti Python (s) | NumPy (s) | Ubrzanje |", "|---:|---:|---:|---:|"]
    md += [f"| {n:,} | {a:.3f} | {b:.4f} | **{s:.1f}x** |" for n, a, b, s in rows1]
    md += ["", "| Broj redova | NumPy po blokovima (s) | Dask (s) | Ubrzanje |", "|---:|---:|---:|---:|"]
    md += [f"| {n:,} | {a:.3f} | {b:.3f} | **{s:.2f}x** |" for n, a, b, s in rows2]
    (OUT / "results.md").write_text("\n".join(md) + "\n")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
    for ax, rows, labels, title in (
        (ax1, rows1, ("Čisti Python", "NumPy"), "Python → NumPy"),
        (ax2, rows2, ("NumPy po blokovima", "Dask"), "NumPy → Dask (veći skup)"),
    ):
        ns = [f"{r[0] / 1e6:g}M" for r in rows]
        x = range(len(rows))
        ax.bar([i - 0.2 for i in x], [r[1] for r in rows], 0.4, label=labels[0], color="#c0504d")
        ax.bar([i + 0.2 for i in x], [r[2] for r in rows], 0.4, label=labels[1], color="#4f81bd")
        for i, r in enumerate(rows):
            ax.text(i + 0.2, r[2], f"x{r[3]:.1f}", ha="center", va="bottom", fontsize=9)
        ax.set_xticks(list(x), ns)
        ax.set_xlabel("broj redova")
        ax.set_ylabel("vrijeme (s)")
        ax.set_title(title)
        ax.legend()
    fig.tight_layout()
    fig.savefig(OUT / "speedup.png", dpi=120)
    print(f"Sačuvano u {OUT}")


if __name__ == "__main__":
    main()
