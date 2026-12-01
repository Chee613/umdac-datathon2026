"""v36: build ref/world_text_targets.json — row-share histograms of real ordering and beneficiary
text features (gen/text_calib.py bins), from rows that are in NEITHER scorer sample A nor B.

Only aggregate bin shares are stored (no strings, no accounts).

usage: python final/generator/build_ref/text_targets.py <generator_dir> [n_rows]
"""

from __future__ import annotations

import json
import os
import sys
import time

import numpy as np
import polars as pl

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PARQUET = os.path.join(ROOT, "data", "payments.parquet")
GEN_DIR = os.path.abspath(sys.argv[1])
N_POOL = int(sys.argv[2]) if len(sys.argv) > 2 else 2_000_000
sys.path.insert(0, GEN_DIR)
from gen import text_calib as TC  # noqa: E402

t0 = time.perf_counter()
lf = pl.scan_parquet(PARQUET)
total = lf.select(pl.len()).collect().item()
first = lf.select("EPOCH_SECONDS").head(1).collect().item()
assert first == 1685363344, f"data/payments.parquet is not the CSV-order conversion (first epoch {first})"

# Reproduce scorer/build_samples.py: rows of samples A and B are excluded
chosen = np.random.default_rng(20260401).choice(total, size=2_000_000, replace=False)
mask = np.ones(total, dtype=bool)
mask[chosen] = False
pool = np.flatnonzero(mask)
pick = np.sort(np.random.default_rng(777).choice(pool, size=N_POOL, replace=False))
print(f"pool {len(pool):,} rows, using {len(pick):,}", flush=True)

df = (lf.with_row_index("rid").filter(pl.col("rid").is_in(pl.Series(pick, dtype=pl.UInt32)))
      .select("ORDERING_DETAILS", "ORDERING_TOKENS", "BENEFICIARY_DETAILS", "BENEFICIARY_TOKENS").collect())
print(f"loaded in {time.perf_counter() - t0:.1f}s", flush=True)

out = {"n_rows": int(df.height), "n_bins": TC.N_BINS, "groups": TC.GROUPS}
for side in ("ORDERING", "BENEFICIARY"):
    vc = df.group_by(f"{side}_DETAILS", f"{side}_TOKENS").len().fill_null("")
    cnt = vc["len"].to_numpy().astype(np.float64)
    h = np.zeros(TC.N_BINS, dtype=np.float64)
    step = 200_000
    for lo in range(0, vc.height, step):
        part = vc.slice(lo, step)
        r, b = TC.bins_long(part[f"{side}_DETAILS"].to_list(), part[f"{side}_TOKENS"].to_list())
        h += np.bincount(b, weights=cnt[lo:lo + part.height][r], minlength=TC.N_BINS)
    out[side.lower()] = [round(float(x) / df.height, 9) for x in h]
    print(f"{side}: {vc.height:,} distinct texts in {time.perf_counter() - t0:.1f}s", flush=True)

dst = os.path.join(GEN_DIR, "ref", "world_text_targets.json")
with open(dst, "w", encoding="utf-8") as f:
    json.dump(out, f, separators=(",", ":"))
print(f"wrote {dst} ({os.path.getsize(dst):,} B)")
