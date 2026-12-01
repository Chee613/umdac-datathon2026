"""Build compact empirical marginal reference tables for the Phase 1 naive baseline.

Reads data/payments.parquet column-by-column using Polars (low RAM) and writes:
  - final/generator/submission/ref/naive_marginals.npz
  - final/generator/submission/ref/naive_tables.json

NEVER copies original account numbers or DETAILS/TOKENS strings.
"""

from __future__ import annotations

import gc
import json
import os
import time
import numpy as np
import polars as pl

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PARQUET_PATH = os.path.join(ROOT, "data", "payments.parquet")
REF_DIR = os.path.join(ROOT, "final", "generator", "submission", "ref")


def col_value_probs(lf: pl.LazyFrame, col: str, fill_null_empty: bool = False) -> tuple[list, list[float]]:
    expr = pl.col(col).fill_null("") if fill_null_empty else pl.col(col)
    vc = lf.select(expr.alias(col)).group_by(col).len(name="cnt").sort("cnt", descending=True).collect()
    vals = vc[col].to_list()
    cnts = vc["cnt"].to_numpy().astype(np.float64)
    probs = (cnts / cnts.sum()).tolist()
    return vals, probs


def main() -> None:
    t0 = time.perf_counter()
    os.makedirs(REF_DIR, exist_ok=True)
    lf = pl.scan_parquet(PARQUET_PATH)

    tables: dict = {}
    npz_arrays: dict[str, np.ndarray] = {}

    # 1. Numeric quantile grids (1001 points = 0.0% .. 100.0% step 0.1%)
    qs = np.linspace(0.0, 1.0, 1001)
    for col, use_log in [("EPOCH_SECONDS", False), ("USD_AMOUNT", True), ("TOTAL_DURATION", True)]:
        arr = lf.select(col).collect()[col].to_numpy().astype(np.float64)
        if use_log:
            q_vals = np.quantile(np.log(np.maximum(arr, 1e-4)), qs).astype(np.float64)
            npz_arrays[f"{col}_log_q"] = q_vals
        else:
            q_vals = np.quantile(arr, qs).astype(np.float64)
            npz_arrays[f"{col}_q"] = q_vals
        del arr
        gc.collect()
        print(f"  Extracted 1001 quantiles for {col}")

    # 2. Categorical empirical marginals (exact reference sets)
    for col in [
        "CURRENCY_CODE",
        "CONTINUITY_QFLAG",
        "CURRENCY_CONVERSION_COUNT",
        "PARTICIPANT_COUNT",
        "TRANSACTION_TYPE_CODE",
        "ORDERING_TYPE",
        "BENEFICIARY_TYPE",
        "ANOMALY_TYPE",
    ]:
        vals, probs = col_value_probs(lf, col, fill_null_empty=(col == "ANOMALY_TYPE"))
        tables[col] = {"values": vals, "probs": [round(p, 8) for p in probs]}
        print(f"  Extracted {col}: {len(vals)} distinct values")

    # 3. BIC8 tables (stored compactly in npz + string lists)
    for col in ["ORDERING_BIC8", "BENEFICIARY_BIC8"]:
        vals, probs = col_value_probs(lf, col)
        tables[col] = vals
        npz_arrays[f"{col}_probs"] = np.asarray(probs, dtype=np.float32)
        print(f"  Extracted {col}: {len(vals)} distinct BIC8s")

    # 4. Path hop count and ellipsis rate (empirical marginals only, independent of other cols)
    path_stats = (
        lf.select(
            hop_count=(pl.col("BIC8_PATH").str.count_matches(";") + 1).cast(pl.Int16),
            has_ellipsis=pl.col("BIC8_PATH").str.contains("...", literal=True),
        )
        .collect()
    )
    hc_vc = path_stats["hop_count"].value_counts(sort=True)
    hc_vals = hc_vc["hop_count"].to_list()
    hc_cnts = hc_vc["count"].to_numpy().astype(np.float64)
    tables["PATH_HOP_COUNT"] = {"values": hc_vals, "probs": [round(p, 8) for p in (hc_cnts / hc_cnts.sum()).tolist()]}
    tables["PATH_HAS_ELLIPSIS_RATE"] = round(float(path_stats["has_ellipsis"].mean()), 6)
    del path_stats
    gc.collect()

    # 5. Account structural marginals (IBAN rate + length distributions — NO real accounts!)
    for col in ["ORDERING_ACCOUNT", "BENEFICIARY_ACCOUNT"]:
        s = lf.select(col).collect()[col]
        stripped = s.str.strip_prefix("_FAKE_")
        is_iban = stripped.str.contains(r"^[A-Z]{2}[0-9]{2}")
        iban_rate = float(is_iban.mean())
        iban_len_vc = stripped.filter(is_iban).str.len_chars().value_counts(sort=True)
        non_len_vc = stripped.filter(~is_iban).str.len_chars().value_counts(sort=True)
        tables[f"{col}_STRUCT"] = {
            "iban_rate": round(iban_rate, 6),
            "iban_lens": iban_len_vc[col].to_list(),
            "iban_len_probs": [round(float(x), 6) for x in (iban_len_vc["count"].to_numpy() / iban_len_vc["count"].sum())],
            "non_lens": non_len_vc[col].to_list(),
            "non_len_probs": [round(float(x), 6) for x in (non_len_vc["count"].to_numpy() / non_len_vc["count"].sum())],
        }
        del s, stripped, is_iban
        gc.collect()
        print(f"  Extracted {col}_STRUCT: iban_rate={iban_rate:.4f}")

    npz_path = os.path.join(REF_DIR, "naive_marginals.npz")
    json_path = os.path.join(REF_DIR, "naive_tables.json")
    np.savez_compressed(npz_path, **npz_arrays)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(tables, f, separators=(",", ":"))

    npz_kb = os.path.getsize(npz_path) / 1024
    json_kb = os.path.getsize(json_path) / 1024
    print(f"\nSaved naive reference tables in {time.perf_counter() - t0:.1f}s:")
    print(f"  {npz_path}: {npz_kb:.1f} KB")
    print(f"  {json_path}: {json_kb:.1f} KB")
    print(f"  Total ref size: {npz_kb + json_kb:.1f} KB")


if __name__ == "__main__":
    main()
