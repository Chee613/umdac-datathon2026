"""score_plus.py -- your score.py, unchanged, PLUS the checks it does not have (Zoey's side, 2026-11-30).

Put this file next to score.py (same folder, same cache/ samples) and run:
    python score_plus.py --target path/to/output.csv --name my_run
    python score_plus.py --target ... --name my_run --full-data ../../data/payments.parquet   # + 0-identical-rows check

What it reports
  A. Your Local Proxy Composite Score, computed by YOUR score.py (imported, not copied) -> same number as before.
  B. Extra checks your scorer does not measure, each as JS distance (base 2) vs orig_sample_a, next to the
     real-vs-real noise floor (orig_sample_b vs orig_sample_a). "excess" = max(0, value - floor):
       account graph  - accounts_in_both_roles   share of sender accounts that also receive (abs diff; real ~0.50)
                      - sender_degree            payments per sender account (log2 buckets, payment-weighted)
                      - receiver_degree          payments per receiver account (log2 buckets, payment-weighted)
                      - pair_multiplicity        payments per (sender, receiver) pair, capped at 20
                      - receivers_per_sender     distinct receivers per sender account (log2 buckets)
       text           - ORDERING_DETAILS / BENEFICIARY_DETAILS character frequency (every character)
  C. Extended score = 100 x (1 - distance) with distance =
       0.25 dist + 0.20 text + 0.25 Theil's U + 0.10 bank graph   (your 4 pillars, rescaled to 80%)
     + 0.20 x mean(excess of the 7 extra checks)                  (account graph + character mix)
     The 80/20 split is our choice, like your 30/25/30/15. Neither is the official formula (not published).
  D. Optional: number of output rows identical to ANY original row (needs --full-data; rule: must be 0).
"""
from __future__ import annotations

import argparse
import json
import os
import pickle
import time

import sys

import numpy as np
import polars as pl

# onn_generator copy: only change = import score.py from final_round/scorer (file itself not moved there)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "final_round", "scorer"))
import score as S   # the friend's scorer, unchanged (must sit in the same folder)

SAMPLE_B = os.path.join(S.SCRIPT_DIR, "cache", "orig_sample_b.parquet")
EXTRA_CACHE = os.path.join(S.SCRIPT_DIR, "cache", "extra_ref_cache_v1.pkl")
CHAR_SAMPLE = 200_000


def _log2_bucket(x: pl.Expr) -> pl.Expr:
    return pl.min_horizontal(x.cast(pl.Float64).log(2).floor().cast(pl.Int32), pl.lit(20))


def extra_profile(path: str) -> dict:
    lf = S.scan_dataset(path)
    acc = lf.select(o="ORDERING_ACCOUNT", b="BENEFICIARY_ACCOUNT").collect()
    snd = acc.group_by("o").len()
    rcv = acc.group_by("b").len()
    prs = acc.group_by("o", "b").len()
    rps = acc.group_by("o").agg(k=pl.col("b").n_unique())
    d = lambda df, k, w: dict(zip(df[k].to_list(), df[w].to_list()))
    out = {
        "sender_degree": d(snd.group_by(k=_log2_bucket(pl.col("len"))).agg(w=pl.col("len").sum()), "k", "w"),
        "receiver_degree": d(rcv.group_by(k=_log2_bucket(pl.col("len"))).agg(w=pl.col("len").sum()), "k", "w"),
        "pair_multiplicity": d(prs.group_by(k=pl.min_horizontal(pl.col("len"), pl.lit(20))).agg(w=pl.col("len").sum()), "k", "w"),
        "receivers_per_sender": d(rps.group_by(k=_log2_bucket(pl.col("k"))).agg(w=pl.len()), "k", "w"),
        "both_roles_share": float(snd["o"].is_in(rcv["b"].implode()).mean()),
    }
    for col in ("ORDERING_DETAILS", "BENEFICIARY_DETAILS"):
        s = lf.select(col).collect()[col].sample(n=CHAR_SAMPLE, seed=7)
        cc = s.str.split("").explode().value_counts()
        out[f"{col}_char_mix"] = dict(zip(cc[col].to_list(), cc["count"].to_list()))
    return out


def compare_extra(ref: dict, gen: dict) -> dict:
    res = {k: S.jsd_from_counter_dicts(ref[k], gen[k]) for k in
           ("sender_degree", "receiver_degree", "pair_multiplicity", "receivers_per_sender",
            "ORDERING_DETAILS_char_mix", "BENEFICIARY_DETAILS_char_mix")}
    res["accounts_in_both_roles"] = abs(ref["both_roles_share"] - gen["both_roles_share"])
    return res


def ref_and_floor(ref_path: str) -> tuple[dict, dict, dict]:
    stat = (os.path.abspath(ref_path), os.path.getsize(ref_path), int(os.path.getmtime(ref_path)))
    if os.path.exists(EXTRA_CACHE):
        with open(EXTRA_CACHE, "rb") as f:
            c = pickle.load(f)
        if c.get("stat") == stat:
            return c["ref"], c["floor"], c["b"]
    print("[score_plus] building extra reference profile + real-vs-real noise floor (once) ...", flush=True)
    ref = extra_profile(ref_path)
    b = extra_profile(SAMPLE_B)
    floor = compare_extra(ref, b)
    with open(EXTRA_CACHE, "wb") as f:
        pickle.dump({"stat": stat, "ref": ref, "floor": floor, "b": b}, f)
    return ref, floor, b


def identical_rows(target: str, full_data: str) -> int:
    def keyed(lf: pl.LazyFrame) -> pl.LazyFrame:
        cols = [pl.col(c).cast(S.CSV_SCHEMA[c]) for c in S.EXPECTED_COLS]
        return lf.select(cols).with_columns(pl.col("ANOMALY_TYPE").fill_null("")) \
                 .select(h=pl.struct(S.EXPECTED_COLS).hash(seed=11))
    full = keyed(pl.scan_parquet(full_data)).collect()
    gen = keyed(S.scan_dataset(target)).collect()
    cand = gen.join(full.unique(), on="h", how="semi")
    return cand.height   # hash matches (64-bit; a false match is astronomically unlikely)


def main() -> None:
    ap = argparse.ArgumentParser(description="Friend's score.py + account-graph / character-mix / identical-row checks.")
    ap.add_argument("--target", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--ref", default=S.DEFAULT_REF)
    ap.add_argument("--out-dir", default=S.DEFAULT_OUT_DIR)
    ap.add_argument("--full-data", default=None, help="Original 10M parquet (optional) for the identical-row check.")
    a = ap.parse_args()
    t0 = time.perf_counter()

    # A. friend's scorer, unchanged
    ref_prof, spec = S.load_or_extract_ref(a.ref)
    gen_prof, _ = S.extract_dataset_profile(a.target, ref_spec=spec)
    rep = S.compare_profiles(ref_prof, gen_prof, run_name=a.name, target_path=a.target)

    # B. extra checks with noise floor
    ref_x, floor, _ = ref_and_floor(a.ref)
    gen_x = extra_profile(a.target)
    val = compare_extra(ref_x, gen_x)
    rows = [{"check": k, "value": val[k], "noise_floor": floor[k], "excess": max(0.0, val[k] - floor[k])} for k in val]
    extra_mean = float(np.mean([r["excess"] for r in rows]))

    # C. extended score
    p = rep["pillars"]
    base = 0.30 * p["dist_jsd_mean"] + 0.25 * p["text_jsd_mean"] + 0.30 * p["theils_u_20x20_mae"] + 0.15 * p["graph_dist_mean"]
    ext_dist = 0.8 * base + 0.2 * extra_mean

    # D. identical rows
    ident = identical_rows(a.target, a.full_data) if a.full_data else None

    out = {"name": a.name, "target": a.target, "friend_score_100": rep["composite_score_100"],
           "extended_score_100": 100 * (1 - ext_dist), "friend_pillars": p, "extra_checks": rows,
           "extra_mean_excess": extra_mean, "both_roles_share": {"real": ref_x["both_roles_share"], "generated": gen_x["both_roles_share"]},
           "identical_rows_vs_full_data": ident, "runtime_s": round(time.perf_counter() - t0, 1)}
    os.makedirs(a.out_dir, exist_ok=True)
    with open(os.path.join(a.out_dir, f"{a.name}_plus.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, default=float)
    md = [f"# score_plus: `{a.name}`", "",
          f"- **Your Local Proxy Score (score.py, unchanged): {out['friend_score_100']:.2f} / 100**",
          f"- **Extended score (+ account graph + character mix, 80/20): {out['extended_score_100']:.2f} / 100**",
          f"- Sender accounts that also receive: generated {gen_x['both_roles_share']:.1%} vs real {ref_x['both_roles_share']:.1%}",
          f"- Rows identical to an original row: {'not checked (use --full-data)' if ident is None else f'{ident:,}'}", "",
          "## Extra checks (lower = better; noise floor = real sample B vs real sample A)",
          "| check | value | noise floor | excess |", "|---|---:|---:|---:|"]
    md += [f"| {r['check']} | {r['value']:.4f} | {r['noise_floor']:.4f} | {r['excess']:.4f} |" for r in rows]
    md += ["", f"Mean excess of the extra checks: {extra_mean:.4f}. Weights are a design choice; the official formula is not published."]
    with open(os.path.join(a.out_dir, f"{a.name}_plus.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md[:6]))
    print(f"  extra mean excess: {extra_mean:.4f}  ({out['runtime_s']:.0f}s)")


if __name__ == "__main__":
    main()
