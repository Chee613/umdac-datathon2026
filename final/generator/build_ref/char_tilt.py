"""v37: build ref/world_char_tilt.json — per-character pool tilt that moves the generator's DETAILS
letter and digit mix toward the real one.

Real counts come from 2M rows that are in NEITHER scorer sample A nor B (same pool as text_targets.py);
generated counts come from a baseline run of the generator. For each character c (A-Z, 0-9) the tilt is
log(real share / generated share), shares taken within its class (letters or digits) over both DETAILS
columns. The generator weights each Faker pool item by exp(k * sum of its characters' tilts) when it
picks the per-country pools; strings themselves are never edited. Only 36 numbers are stored.

usage: python final/generator/build_ref/char_tilt.py <generator_dir> <baseline_output.csv> [k]
"""

from __future__ import annotations

import json
import math
import os
import sys
import time

import numpy as np
import polars as pl

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PARQUET = os.path.join(ROOT, "data", "payments.parquet")
GEN_DIR = os.path.abspath(sys.argv[1])
BASE_CSV = os.path.abspath(sys.argv[2])
K = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
COLS = ("ORDERING_DETAILS", "BENEFICIARY_DETAILS")
LETTERS = [chr(c) for c in range(ord("A"), ord("Z") + 1)]
DIGITS = [str(d) for d in range(10)]
CACHE = os.path.join(os.path.dirname(__file__), ".char_tilt_real.json")


def char_counts(df: pl.DataFrame) -> dict[str, dict[str, float]]:
    out = {}
    for c in COLS:
        row = df.select([pl.col(c).str.count_matches(ch, literal=True).sum().alias(ch)
                         for ch in LETTERS + DIGITS]).row(0, named=True)
        out[c] = {k: float(v) for k, v in row.items()}
    return out


t0 = time.perf_counter()
if os.path.exists(CACHE):
    with open(CACHE, encoding="utf-8") as f:
        real = json.load(f)
else:
    lf = pl.scan_parquet(PARQUET)
    total = lf.select(pl.len()).collect().item()
    first = lf.select("EPOCH_SECONDS").head(1).collect().item()
    assert first == 1685363344, f"data/payments.parquet is not the CSV-order conversion (first epoch {first})"
    chosen = np.random.default_rng(20260401).choice(total, size=2_000_000, replace=False)
    mask = np.ones(total, dtype=bool)
    mask[chosen] = False
    pool = np.flatnonzero(mask)
    pick = np.sort(np.random.default_rng(777).choice(pool, size=2_000_000, replace=False))
    df = (lf.with_row_index("rid").filter(pl.col("rid").is_in(pl.Series(pick, dtype=pl.UInt32)))
          .select(*COLS).collect().fill_null(""))
    real = char_counts(df)
    with open(CACHE, "w", encoding="utf-8") as f:
        json.dump(real, f)
print(f"real counts ready in {time.perf_counter() - t0:.1f}s", flush=True)

gen = char_counts(pl.read_csv(BASE_CSV, columns=list(COLS), infer_schema=False).fill_null(""))

out = {"k": K}
for side, col in (("O", "ORDERING_DETAILS"), ("B", "BENEFICIARY_DETAILS")):
    r_c, g_c = real[col], gen[col]
    tilt = {}
    for cls in (LETTERS, DIGITS):
        rs = sum(r_c[c] for c in cls)
        gs = sum(g_c[c] for c in cls)
        for c in cls:
            tilt[c] = round(math.log(max(r_c[c], 1.0) / rs) - math.log(max(g_c[c], 1.0) / gs), 5)
    out[side] = tilt
    big = sorted(tilt.items(), key=lambda kv: -abs(kv[1]))[:10]
    print(f"{side} largest tilts:", ", ".join(f"{c}={v:+.3f}" for c, v in big))

dst = os.path.join(GEN_DIR, "ref", "world_char_tilt.json")
with open(dst, "w", encoding="utf-8") as f:
    json.dump(out, f, separators=(",", ":"))
print(f"wrote {dst} ({os.path.getsize(dst):,} B)")
