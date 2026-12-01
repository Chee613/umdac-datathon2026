"""Build two disjoint deterministic 1,000,000-row random samples from data/payments.parquet.

Uses chunked Parquet slicing + Polars streaming sink_parquet so peak RAM stays < 400 MB.
- orig_sample_a.parquet: primary evaluation reference (ground truth)
- orig_sample_b.parquet: independent second sample ("perfect generator" noise floor)

Never shipped in submission ZIP (lives under final/generator/scorer/cache/).
"""

from __future__ import annotations

import gc
import os
import shutil
import time
import numpy as np
import polars as pl

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PARQUET_PATH = os.path.join(ROOT, "data", "payments.parquet")
CACHE_DIR = os.path.join(os.path.dirname(__file__), "cache")
SAMPLE_A_PATH = os.path.join(CACHE_DIR, "orig_sample_a.parquet")
SAMPLE_B_PATH = os.path.join(CACHE_DIR, "orig_sample_b.parquet")

SEED = 20260401
SAMPLE_SIZE = 1_000_000
CHUNK_SIZE = 500_000


def build_samples(force: bool = False) -> tuple[str, str]:
    os.makedirs(CACHE_DIR, exist_ok=True)
    if not force and os.path.exists(SAMPLE_A_PATH) and os.path.exists(SAMPLE_B_PATH):
        print(f"Cached samples already exist:\n  {SAMPLE_A_PATH}\n  {SAMPLE_B_PATH}")
        return SAMPLE_A_PATH, SAMPLE_B_PATH

    t0 = time.perf_counter()
    total_rows = pl.scan_parquet(PARQUET_PATH).select(pl.len()).collect().item()
    print(f"Source parquet rows: {total_rows:,}")
    assert total_rows >= 2 * SAMPLE_SIZE, "Need at least 2M rows for disjoint 1M samples"

    rng = np.random.default_rng(SEED)
    chosen = rng.choice(total_rows, size=2 * SAMPLE_SIZE, replace=False)
    idx_a = np.sort(chosen[:SAMPLE_SIZE])
    idx_b = np.sort(chosen[SAMPLE_SIZE:])

    tmp_a_dir = os.path.join(CACHE_DIR, "_tmp_a")
    tmp_b_dir = os.path.join(CACHE_DIR, "_tmp_b")
    for d in (tmp_a_dir, tmp_b_dir):
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)

    lf = pl.scan_parquet(PARQUET_PATH)
    n_chunks = (total_rows + CHUNK_SIZE - 1) // CHUNK_SIZE
    pa_idx = 0
    pb_idx = 0

    for c_i in range(n_chunks):
        start = c_i * CHUNK_SIZE
        end = min(total_rows, start + CHUNK_SIZE)

        # Slice matching sorted indices for this chunk
        la = int(np.searchsorted(idx_a, start, side="left"))
        ra = int(np.searchsorted(idx_a, end, side="left"))
        lb = int(np.searchsorted(idx_b, start, side="left"))
        rb = int(np.searchsorted(idx_b, end, side="left"))

        rel_a = idx_a[la:ra] - start
        rel_b = idx_b[lb:rb] - start

        chunk_df = (
            lf.slice(start, end - start)
            .with_columns(pl.col("ANOMALY_TYPE").fill_null(""))
            .collect()
        )

        if len(rel_a) > 0:
            chunk_df[rel_a].write_parquet(
                os.path.join(tmp_a_dir, f"part_{pa_idx:03d}.parquet"),
                compression="zstd",
            )
            pa_idx += 1
        if len(rel_b) > 0:
            chunk_df[rel_b].write_parquet(
                os.path.join(tmp_b_dir, f"part_{pb_idx:03d}.parquet"),
                compression="zstd",
            )
            pb_idx += 1

        del chunk_df
        gc.collect()
        if (c_i + 1) % 5 == 0 or c_i == n_chunks - 1:
            print(f"  Processed chunk {c_i + 1}/{n_chunks} ({end:,}/{total_rows:,} rows) at {time.perf_counter() - t0:.1f}s")

    for label, tmp_dir, out_path in [
        ("sample_a", tmp_a_dir, SAMPLE_A_PATH),
        ("sample_b", tmp_b_dir, SAMPLE_B_PATH),
    ]:
        ts = time.perf_counter()
        pl.scan_parquet(os.path.join(tmp_dir, "part_*.parquet")).sink_parquet(
            out_path,
            compression="zstd",
            row_group_size=100_000,
        )
        shutil.rmtree(tmp_dir)
        n_written = pl.scan_parquet(out_path).select(pl.len()).collect().item()
        mb = os.path.getsize(out_path) / (1024 * 1024)
        print(f"Wrote {label}: {n_written:,} rows, {mb:.1f} MB in {time.perf_counter() - ts:.1f}s")

    print(f"Total build_samples time: {time.perf_counter() - t0:.1f}s")
    return SAMPLE_A_PATH, SAMPLE_B_PATH


if __name__ == "__main__":
    build_samples(force=False)
