"""Phase 1 / Station 7: anomaly mechanisms, on the CSV-ordered parquet (row order = file order).
Checks sender/receiver types, mule pool, block structure (ROMANCE, DUPLICATE), amount escalation,
copied route/duration, rounding, swaps, CEO amount mixture. Writes out/anomalies.json."""
import json
import numpy as np
import polars as pl
from _db import PQ, OUT

df = pl.scan_parquet(PQ).with_row_index("pos").filter(pl.col("ANOMALY_TYPE").is_not_null()).collect()
res = {}
mule_rows = df.filter(pl.col("ANOMALY_TYPE").is_in(["ROMANCE_SCAM", "CEO_SCAM", "ACCOUNT_REPLACEMENT_SCAM"]))
mules = mule_rows.group_by("BENEFICIARY_ACCOUNT").agg(pl.len(), pl.col("BENEFICIARY_TYPE").first())
res["mule_pool"] = {"distinct": mules.height, "B_share": float((mules["BENEFICIARY_TYPE"] == "B").mean()),
                    "max_rows": int(mules["len"].max())}
allb = pl.scan_parquet(PQ).filter(pl.col("ANOMALY_TYPE").is_null()).select("BENEFICIARY_ACCOUNT").unique().collect()
res["mule_pool"]["also_in_normal_traffic"] = int(mules.join(allb, on="BENEFICIARY_ACCOUNT").height)
for a in df["ANOMALY_TYPE"].unique().sort():
    s = df.filter(pl.col("ANOMALY_TYPE") == a)
    h = s["BIC8_PATH"].str.split(";")
    r = {"rows": s.height,
         "OT_B": float((s["ORDERING_TYPE"] == "B").mean()), "BT_B": float((s["BENEFICIARY_TYPE"] == "B").mean()),
         "start_swap": float((h.list.first() != s["ORDERING_BIC8"]).mean()),
         "end_swap": float((h.list.last() != s["BENEFICIARY_BIC8"]).mean()),
         "usd_whole_share_USDccy": float((((s.filter(pl.col("CURRENCY_CODE") == "USD")["USD_AMOUNT"] * 100).round() % 100) == 0).mean())
         if (s["CURRENCY_CODE"] == "USD").any() else None,
         "ln_usd_q": np.round(np.quantile(np.log(s["USD_AMOUNT"].to_numpy()), [.05, .25, .5, .75, .95]), 3).tolist()}
    # contiguous blocks in file order
    pos = s["pos"].to_numpy()
    brk = np.r_[True, np.diff(pos) != 1]
    bid = np.cumsum(brk)
    sizes = np.bincount(bid)[1:]
    r["blocks"] = int(len(sizes))
    r["block_size_hist"] = {int(k): int(v) for k, v in zip(*np.unique(sizes, return_counts=True))}
    r["first_pos_share"] = float(pos.min() / 1e7)
    r["last_pos_share"] = float(pos.max() / 1e7)
    if a in ("ROMANCE_SCAM", "DUPLICATE_PAYMENT"):
        s2 = s.with_columns(pl.Series("bid", bid))
        g = s2.group_by("bid").agg(pl.col("BIC8_PATH").n_unique().alias("np"), pl.col("TOTAL_DURATION").n_unique().alias("nd"),
                                   pl.col("USD_AMOUNT").n_unique().alias("na"), pl.col("ORDERING_ACCOUNT").n_unique().alias("noa"),
                                   pl.col("BENEFICIARY_ACCOUNT").n_unique().alias("nba"), pl.col("CURRENCY_CODE").n_unique().alias("nc"),
                                   (pl.col("EPOCH_SECONDS").max() - pl.col("EPOCH_SECONDS").min()).alias("span"), pl.len().alias("k"),
                                   pl.col("ORDERING_DETAILS").n_unique().alias("nod"), pl.col("BENEFICIARY_DETAILS").n_unique().alias("nbd"))
        r["within_block_identical"] = {c: float((g[c] == 1).mean()) for c in ("np", "nd", "na", "noa", "nba", "nc", "nod", "nbd")}
        r["span_s_by_k"] = {int(k): float(v) for k, v in g.group_by("k").agg(pl.col("span").mean()).sort("k").iter_rows()}
        if a == "ROMANCE_SCAM":
            s3 = s2.sort(["bid", "EPOCH_SECONDS"])
            ratio = (s3["USD_AMOUNT"] / s3["USD_AMOUNT"].shift(1)).to_numpy()
            same = (s3["bid"] == s3["bid"].shift(1)).fill_null(False).to_numpy().astype(bool)
            lr = np.log(ratio[same])
            r["log_step_ratio"] = {"mean": float(lr.mean()), "sd": float(lr.std()), "median_ratio": float(np.exp(np.median(lr)))}
            gaps = np.diff(s3["EPOCH_SECONDS"].to_numpy())[same[1:]]
            r["time_gap_s_q"] = np.quantile(gaps, [.1, .5, .9]).tolist()
    res[a] = r
# CEO amount mixture (log10 USD clusters)
ceo = np.log10(df.filter(pl.col("ANOMALY_TYPE") == "CEO_SCAM")["USD_AMOUNT"].to_numpy())
res["CEO_SCAM"]["log10_hist"] = np.histogram(ceo, bins=np.arange(0, 9.5, 0.5))[0].tolist()
print(json.dumps(res, indent=1))
json.dump(res, open(f"{OUT}/anomalies.json", "w"), indent=1)
