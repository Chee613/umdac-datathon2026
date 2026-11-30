"""Station 7 builder: anomaly parameters (aggregates only).
- mule pool: per mule account (bank index, B flag, scam-row count) -- 1,068 anonymous units
- ROMANCE: anchor ln(a0) = ln(USD_j) - j*ln(1.5) per block (mean/sd), within-block noise sd, gap mean
- CEO: 3-component Gaussian mixture on ln(USD) (EM)
Writes build_ref/work/anomaly_params.json."""
import json
import os

import numpy as np
import polars as pl

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PQ = os.path.join(ROOT, "data", "payments.parquet")
WORK = os.path.join(os.path.dirname(__file__), "work")
R = np.load(os.path.join(WORK, "routes.npz"), allow_pickle=True)
bi = {b: i for i, b in enumerate(R["banks"].tolist())}
df = pl.scan_parquet(PQ).with_row_index("pos").filter(pl.col("ANOMALY_TYPE").is_not_null()).collect()
out = {}
sc = df.filter(pl.col("ANOMALY_TYPE").is_in(["ROMANCE_SCAM", "CEO_SCAM", "ACCOUNT_REPLACEMENT_SCAM"]))
m = sc.group_by("BENEFICIARY_ACCOUNT").agg(pl.col("BENEFICIARY_BIC8").first(), (pl.col("BENEFICIARY_TYPE").first() == "B").alias("B"), pl.len())
out["mule_bank"] = [bi[b] for b in m["BENEFICIARY_BIC8"]]
out["mule_B"] = [int(x) for x in m["B"]]
out["mule_n"] = [int(x) for x in m["len"]]
# romance
ro = df.filter(pl.col("ANOMALY_TYPE") == "ROMANCE_SCAM")
pos = ro["pos"].to_numpy(); bid = np.cumsum(np.r_[True, np.diff(pos) != 1])
ro = ro.with_columns(pl.Series("bid", bid)).sort(["bid", "EPOCH_SECONDS"])
ro = ro.with_columns(pl.int_range(pl.len()).over("bid").alias("j"))
anc = np.log(ro["USD_AMOUNT"].to_numpy()) - ro["j"].to_numpy() * np.log(1.5)
ro = ro.with_columns(pl.Series("anc", anc))
blk = ro.group_by("bid").agg(pl.col("anc").mean().alias("mu"), (pl.col("anc") - pl.col("anc").mean()).alias("dev"))
dev = np.concatenate(blk["dev"].to_list())
k = ro.group_by("bid").len()["len"].to_numpy()
corr = np.sqrt((k / np.maximum(k - 1, 1)).mean())
out["romance_anchor_mean"] = float(blk["mu"].mean())
out["romance_anchor_sd"] = float(np.sqrt(max(blk["mu"].var() - (dev.var() * corr**2) / k.mean(), 1e-6)))
out["romance_noise_sd"] = float(dev.std() * corr)
gaps = np.diff(ro["EPOCH_SECONDS"].to_numpy())[(ro["bid"] == ro["bid"].shift(1)).fill_null(False).to_numpy()[1:]]
out["romance_gap_mean"] = float(gaps.mean())
# CEO GMM on ln USD
x = np.log(df.filter(pl.col("ANOMALY_TYPE") == "CEO_SCAM")["USD_AMOUNT"].to_numpy())
w = np.array([.2, .6, .2]); mu = np.array([5.8, 10.0, 15.5]); sd = np.array([1.0, 1.5, 1.0])
for _ in range(500):
    p = w * np.exp(-(x[:, None] - mu) ** 2 / (2 * sd ** 2)) / sd
    p /= p.sum(1, keepdims=True)
    w = p.mean(0); mu = (p * x[:, None]).sum(0) / p.sum(0)
    sd = np.sqrt((p * (x[:, None] - mu) ** 2).sum(0) / p.sum(0))
out["ceo_w"] = w.tolist(); out["ceo_mu"] = mu.tolist(); out["ceo_sd"] = sd.tolist()
# romance victims: sender-country distribution (customer-level, population-like: IN/CN/US/BR/ID ...)
out["romance_occ"] = {c: int(n) for c, n in ro.group_by(pl.col("ORDERING_BIC8").str.slice(4, 2)).len().iter_rows()}
blk_first = ro.group_by("bid").agg(pl.col("ORDERING_ACCOUNT").first())
normal_o = pl.scan_parquet(PQ).filter(pl.col("ANOMALY_TYPE").is_null()).select("ORDERING_ACCOUNT").unique().collect()
out["romance_new_acct"] = float(1 - blk_first.join(normal_o, on="ORDERING_ACCOUNT").height / blk_first.height)
out["ff_k"] = [-2, 1, 2, 3, 4]
out["dup_window_s"] = 7200
print(json.dumps({k: (v if not isinstance(v, list) or len(v) < 10 else f"[{len(v)} values]") for k, v in out.items()}, indent=1))
print("CEO component medians USD:", np.round(np.exp(mu)).tolist())
json.dump(out, open(os.path.join(WORK, "anomaly_params.json"), "w"))
