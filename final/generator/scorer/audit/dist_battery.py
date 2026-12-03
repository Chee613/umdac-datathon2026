"""Per-column distribution battery against the full 10M original.

For every column and several binning choices, computes the Jensen-Shannon distance (base 2) of
  real : a real 1M sample vs the full 10M   (the floor any generator can expect)
  gen  : each generated file vs the full 10M
and prints the excess (gen - real), sorted, so the columns that are really off stand out no matter which
binning the official grader uses.
Usage: python dist_battery.py OUT.json REAL_SAMPLE.parquet GEN1.csv [GEN2.csv ...]
"""
import json
import sys
from pathlib import Path

import numpy as np
import polars as pl
from scipy.spatial.distance import jensenshannon

ROOT = Path(__file__).resolve().parents[4]  # repo root
FULL = str(ROOT / "data" / "payments.parquet")
SAMPLE_A = str(ROOT / "final_round" / "scorer" / "cache" / "ordered" / "orig_sample_a.parquet")
COLS = ["EPOCH_SECONDS", "CURRENCY_CODE", "USD_AMOUNT", "ORDERING_BIC8", "BENEFICIARY_BIC8", "BIC8_PATH",
        "TOTAL_DURATION", "CONTINUITY_QFLAG", "CURRENCY_CONVERSION_COUNT", "PARTICIPANT_COUNT",
        "TRANSACTION_TYPE_CODE", "ORDERING_ACCOUNT", "BENEFICIARY_ACCOUNT", "ORDERING_DETAILS", "ORDERING_TOKENS",
        "BENEFICIARY_DETAILS", "BENEFICIARY_TOKENS", "ORDERING_TYPE", "BENEFICIARY_TYPE", "ANOMALY_TYPE"]
NUM = ["EPOCH_SECONDS", "USD_AMOUNT", "TOTAL_DURATION"]
INT_EXACT = ["CURRENCY_CONVERSION_COUNT", "PARTICIPANT_COUNT"]
CAT = ["CURRENCY_CODE", "ORDERING_BIC8", "BENEFICIARY_BIC8", "CONTINUITY_QFLAG", "TRANSACTION_TYPE_CODE",
       "ORDERING_TYPE", "BENEFICIARY_TYPE", "ANOMALY_TYPE"]
HIGH = ["BIC8_PATH", "ORDERING_ACCOUNT", "BENEFICIARY_ACCOUNT"]
TEXT = ["ORDERING_DETAILS", "ORDERING_TOKENS", "BENEFICIARY_DETAILS", "BENEFICIARY_TOKENS"]


def jsd(p, q):
    p = np.asarray(p, float)
    q = np.asarray(q, float)
    if p.sum() == 0 or q.sum() == 0:
        return 1.0
    v = jensenshannon(p / p.sum(), q / q.sum(), base=2)
    return 0.0 if np.isnan(v) else float(v)


def counts_jsd(ref: pl.Series, gen: pl.Series, top=None):
    """JS distance between value counts; nulls are a category of their own."""
    rc = (ref.fill_null("<NULL>") if ref.dtype == pl.String else ref).rename("v")
    gc_ = (gen.fill_null("<NULL>") if gen.dtype == pl.String else gen).rename("v")
    r = rc.value_counts(sort=True)
    g = gc_.value_counts()
    name = r.columns[0]
    r = r.rename({"count": "r"})
    g = g.rename({"count": "g"})
    if top is not None:
        keep = r.head(top)[name]
        r_other = r["r"].sum() - r.head(top)["r"].sum()
        g_in = g.filter(pl.col(name).is_in(keep.implode()))
        g_other = g["g"].sum() - g_in["g"].sum()
        m = r.head(top).join(g_in, on=name, how="left").fill_null(0)
        return jsd(np.append(m["r"].to_numpy(), r_other), np.append(m["g"].to_numpy(), g_other))
    m = r.join(g, on=name, how="full", coalesce=True).fill_null(0)
    return jsd(m["r"].to_numpy(), m["g"].to_numpy())


def hist_jsd(ref, gen, edges):
    r = np.histogram(np.clip(ref, edges[0], edges[-1]), bins=edges)[0]
    g = np.histogram(np.clip(gen, edges[0], edges[-1]), bins=edges)[0]
    return jsd(r, g)


def text_metrics(s: pl.Series) -> dict:
    s = s.fill_null("")
    return {
        "char_len": s.str.len_chars(),
        "line_count": s.str.count_matches("\n", literal=True) + 1,
        "word_count": s.str.count_matches(r"\S+"),
        "digit_count": s.str.count_matches(r"[0-9]"),
        "letter_count": s.str.count_matches(r"[A-Za-z]"),
        "space_count": s.str.count_matches(" ", literal=True),
        "punct_count": s.str.count_matches(r"[^\sA-Za-z0-9]"),
        "upper_count": s.str.count_matches(r"[A-Z]"),
        "nonascii_count": s.str.count_matches(r"[^\x00-\x7F]"),
    }


def battery(full: pl.DataFrame, other: pl.DataFrame) -> dict:
    out = {}
    for c in NUM:
        f = full[c].cast(pl.Float64).to_numpy()
        o = other[c].cast(pl.Float64).to_numpy()
        lo, hi = f.min(), f.max()
        for nb in (10, 20, 50, 100):
            out[f"{c}|uniform{nb}"] = hist_jsd(f, o, np.linspace(lo, hi, nb + 1))
            qe = np.unique(np.quantile(f, np.linspace(0, 1, nb + 1)))
            out[f"{c}|quantile{nb}"] = hist_jsd(f, o, qe)
        if c != "EPOCH_SECONDS":
            lf = np.log10(np.maximum(f, 1e-2))
            lo_ = np.log10(np.maximum(o, 1e-2))
            for nb in (20, 50, 100):
                out[f"{c}|log{nb}"] = hist_jsd(lf, lo_, np.linspace(lf.min(), lf.max(), nb + 1))
        out[f"{c}|exact_top1000"] = counts_jsd(full[c], other[c], top=1000)
    for c in INT_EXACT:
        out[f"{c}|exact"] = counts_jsd(full[c], other[c])
    for c in CAT:
        out[f"{c}|exact"] = counts_jsd(full[c], other[c])
        out[f"{c}|top50"] = counts_jsd(full[c], other[c], top=50)
    for c in HIGH:
        out[f"{c}|top200"] = counts_jsd(full[c], other[c], top=200)
        out[f"{c}|len"] = counts_jsd(full[c].str.len_chars(), other[c].str.len_chars())
        for k in (50, 1000, 5000):
            out[f"{c}|top{k}"] = counts_jsd(full[c], other[c], top=k)
    for c in TEXT:
        mf = text_metrics(full[c])
        mo = text_metrics(other[c])
        for k in mf:
            out[f"{c}|{k}"] = counts_jsd(mf[k], mo[k])
    return out


def load(path, cols):
    if path.endswith(".parquet"):
        return pl.read_parquet(path, columns=cols)
    return pl.read_csv(path, columns=cols, infer_schema_length=10000,
                       schema_overrides={"ORDERING_ACCOUNT": pl.String, "BENEFICIARY_ACCOUNT": pl.String})


if __name__ == "__main__":
    out_json, real_path, gens = sys.argv[1], sys.argv[2], sys.argv[3:]
    results = {"real": {}}
    for g in gens:
        results[g] = {}
    groups = [NUM, INT_EXACT + CAT, HIGH, TEXT[:2], TEXT[2:]]
    for grp in groups:
        # text columns: 10M of free text does not fit in memory, so use real sample A as the reference
        full = load(SAMPLE_A if grp[0] in TEXT else FULL, grp)
        real = load(real_path, grp)
        sub = {"real": real}
        for g in gens:
            sub[g] = load(g, grp)
        # same dtypes as the full data
        for k, df in sub.items():
            sub[k] = df.with_columns([df[c].cast(full[c].dtype, strict=False) for c in grp])
        # restrict the battery to this group's columns
        for k, df in sub.items():
            saved = (NUM[:], INT_EXACT[:], CAT[:], HIGH[:], TEXT[:])
            NUM[:] = [c for c in saved[0] if c in grp]
            INT_EXACT[:] = [c for c in saved[1] if c in grp]
            CAT[:] = [c for c in saved[2] if c in grp]
            HIGH[:] = [c for c in saved[3] if c in grp]
            TEXT[:] = [c for c in saved[4] if c in grp]
            r = battery(full, df)
            NUM[:], INT_EXACT[:], CAT[:], HIGH[:], TEXT[:] = saved
            results[k].update(r)
            print(k, "done", grp, flush=True)
        del full, sub
    json.dump(results, open(out_json, "w"), indent=1)
    keys = list(results["real"].keys())
    for g in gens:
        print(f"\n##### {g}")
        rows = sorted(((results[g][k] - results["real"][k], k) for k in keys), reverse=True)
        for e, k in rows:
            print(f"{k:45s} real {results['real'][k]:.5f}  gen {results[g][k]:.5f}  excess {e:+.5f}")
