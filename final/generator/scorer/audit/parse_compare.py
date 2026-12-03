"""How do Polars and pandas read each file? Compare dtypes, nulls, empty strings and value sets.
Usage: python parse_compare.py ORIGINAL.csv GENERATED.csv [n_rows]
"""
import sys

import pandas as pd
import polars as pl

a, b = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 300000

LOW_CARD = ["CURRENCY_CODE", "CONTINUITY_QFLAG", "CURRENCY_CONVERSION_COUNT", "PARTICIPANT_COUNT",
            "TRANSACTION_TYPE_CODE", "ORDERING_TYPE", "BENEFICIARY_TYPE", "ANOMALY_TYPE"]

print("=== polars read_csv (defaults) ===")
da = pl.read_csv(a, n_rows=n)
db = pl.read_csv(b, n_rows=n)
if "DISCLAIMER" in da.columns:
    da = da.drop("DISCLAIMER")
print("columns equal:", da.columns == db.columns)
for c in db.columns:
    sa, sb = da[c], db[c]
    ea = int((sa == "").sum()) if sa.dtype == pl.String else 0
    eb = int((sb == "").sum()) if sb.dtype == pl.String else 0
    flag = "" if (sa.dtype == sb.dtype and (sa.null_count() > 0) == (sb.null_count() > 0) and (ea > 0) == (eb > 0)) else "   <-- DIFFERENT"
    print(f"{c:28s} dtype {str(sa.dtype):8s}/{str(sb.dtype):8s} nulls {sa.null_count():7d}/{sb.null_count():7d} empty {ea:7d}/{eb:7d}{flag}")

print("\n=== low-card value sets (polars) ===")
for c in LOW_CARD:
    va = set(da[c].unique().to_list())
    vb = set(db[c].unique().to_list())
    if va != vb:
        print(f"{c}: only original {sorted(map(repr, va - vb))[:10]}  only generated {sorted(map(repr, vb - va))[:10]}")
    else:
        print(f"{c}: same {len(va)} values")

print("\n=== pandas read_csv (defaults) ===")
pa = pd.read_csv(a, nrows=n)
pb = pd.read_csv(b, nrows=n)
if "DISCLAIMER" in pa.columns:
    pa = pa.drop(columns=["DISCLAIMER"])
for c in pb.columns:
    flag = "" if (pa[c].dtype == pb[c].dtype and (pa[c].isna().any() == pb[c].isna().any())) else "   <-- DIFFERENT"
    print(f"{c:28s} dtype {str(pa[c].dtype):8s}/{str(pb[c].dtype):8s} NaN {int(pa[c].isna().sum()):7d}/{int(pb[c].isna().sum()):7d}{flag}")
for c in LOW_CARD:
    va = set(map(str, pa[c].unique()))
    vb = set(map(str, pb[c].unique()))
    if va != vb:
        print(f"pandas {c}: only original {sorted(va - vb)[:10]}  only generated {sorted(vb - va)[:10]}")
