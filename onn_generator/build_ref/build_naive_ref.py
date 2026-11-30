"""Phase 2: reference tables for the naive v0 generator (independent column marginals).
Reads data/payments.parquet, writes onn_generator/naive/ref/naive.npz (aggregates only: quantiles and
category counts; no records, no account or text strings)."""
import os
import numpy as np
import polars as pl

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PQ = os.path.join(ROOT, "data", "payments.parquet")
OUT = os.path.join(ROOT, "onn_generator", "naive", "ref", "naive.npz")

lf = pl.scan_parquet(PQ)
q = np.linspace(0, 1, 2001)
num = lf.select("EPOCH_SECONDS", "USD_AMOUNT", "TOTAL_DURATION").collect()
arrs = {
    "epoch_q": np.quantile(num["EPOCH_SECONDS"].to_numpy(), q).astype(np.int64),
    "lnusd_q": np.round(np.quantile(np.log(num["USD_AMOUNT"].to_numpy()), q), 4),
    "lndur_q": np.round(np.quantile(np.log1p(num["TOTAL_DURATION"].to_numpy().astype(float)), q), 4),
}
del num
cats = ["CURRENCY_CODE", "ORDERING_BIC8", "BENEFICIARY_BIC8", "CONTINUITY_QFLAG", "CURRENCY_CONVERSION_COUNT",
        "PARTICIPANT_COUNT", "TRANSACTION_TYPE_CODE", "ORDERING_TYPE", "BENEFICIARY_TYPE", "ANOMALY_TYPE"]
for c in cats:
    vc = lf.select(pl.col(c).cast(pl.String).fill_null("")).collect()[c].value_counts(sort=True)
    arrs[c + "_k"] = np.array(vc[c].to_list())
    arrs[c + "_n"] = vc["count"].to_numpy().astype(np.int64)
np.savez_compressed(OUT, **arrs)
print("wrote", OUT, os.path.getsize(OUT), "bytes")
