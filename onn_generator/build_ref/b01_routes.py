"""Station 0/4/5 world builder: banks, corridors, middle-hop pool, Covered set, swap pools, bank delays.

Reads data/payments.parquet (normal rows only unless stated) and writes build_ref/work/routes.npz.
Everything stored is an aggregate (counts per bank / per bank pair, solved delays), never a record.
"""
import os
import time

import numpy as np
import polars as pl
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import lsqr

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PQ = os.path.join(ROOT, "data", "payments.parquet")
WORK = os.path.join(os.path.dirname(__file__), "work")
os.makedirs(WORK, exist_ok=True)
t0 = time.time()

raw = pl.scan_parquet(PQ).select(
    pl.col("BIC8_PATH"), "ORDERING_BIC8", "BENEFICIARY_BIC8", "TRANSACTION_TYPE_CODE", "TOTAL_DURATION",
    pl.col("ANOMALY_TYPE").fill_null("").alias("a")).collect()
banks = sorted(set(raw["ORDERING_BIC8"].unique()) | set(raw["BENEFICIARY_BIC8"].unique()) |
               set(raw["BIC8_PATH"].str.split(";").explode().unique()) - {"..."})
bi = {b: i for i, b in enumerate(banks)}
NB = len(banks)
ccs = sorted(set(b[4:6] for b in banks))
cci = {c: i for i, c in enumerate(ccs)}
bank_cc = np.array([cci[b[4:6]] for b in banks], np.int16)
print(f"banks {NB}, countries {len(ccs)}  ({time.time()-t0:.0f}s)")

bmap = pl.DataFrame({"b": banks, "idx": np.arange(NB, dtype=np.int32)})


def to_idx(s: pl.Series) -> np.ndarray:
    return pl.DataFrame({"b": s}).join(bmap, on="b", how="left", maintain_order="left")["idx"].to_numpy()


df = raw.with_row_index("row").with_columns(pl.col("BIC8_PATH").str.split(";").alias("h"))
vis = df.select("row", "h").explode("h").filter(pl.col("h") != "...")
vis = vis.with_columns(pl.int_range(pl.len()).over("row").alias("pos"), pl.len().over("row").alias("k"))
vis = vis.join(bmap.rename({"b": "h"}), on="h", how="left", maintain_order="left")
first = vis.filter(pl.col("pos") == 0).select("row", pl.col("idx").alias("h1"), "k")
last = vis.filter(pl.col("pos") == pl.col("k") - 1).select("row", pl.col("idx").alias("hl"))
mid = vis.filter((pl.col("pos") > 0) & (pl.col("pos") < pl.col("k") - 1))
df = df.join(first, on="row").join(last, on="row").sort("row")
df = df.with_columns(pl.Series("ob", to_idx(df["ORDERING_BIC8"])), pl.Series("bb", to_idx(df["BENEFICIARY_BIC8"])))
normal = df.filter(pl.col("a") == "")
print(f"rows {df.height:,}, normal {normal.height:,} ({time.time()-t0:.0f}s)")

# ---- corridors (h1, hl) over normal rows ----
pairs = normal.group_by(["h1", "hl"]).agg(
    pl.len().alias("n"), (pl.col("TRANSACTION_TYPE_CODE") == "Covered").sum().alias("nc"),
    (pl.col("TRANSACTION_TYPE_CODE") == "Indirect").sum().alias("ni")).sort(["h1", "hl"])
assert pairs.filter((pl.col("nc") > 0) & (pl.col("ni") > 0)).height == 0, "Covered not deterministic on (h1,hl)"
keep = pairs.filter(pl.col("n") >= 2)
resid = pairs.filter(pl.col("n") == 1)
ep_h1 = keep["h1"].to_numpy().astype(np.int32)
ep_hl = keep["hl"].to_numpy().astype(np.int32)
ep_n = keep["n"].to_numpy().astype(np.int64)
ep_cov = (keep["nc"].to_numpy() > 0)
indptr = np.zeros(NB + 1, np.int64)
np.add.at(indptr, ep_h1 + 1, 1)
indptr = np.cumsum(indptr)
res_h1 = np.bincount(resid["h1"].to_numpy(), minlength=NB).astype(np.int64)
res_hl = np.bincount(resid["hl"].to_numpy(), minlength=NB).astype(np.int64)
print(f"corridor edges w>=2: {len(ep_n):,} carrying {ep_n.sum():,} rows; residual singletons {resid.height:,}")
# Covered propensity for residual (new) pairs: per-bank out/in Covered rates over non-direct pairs
nd = pairs.filter(pl.col("nc") + pl.col("ni") > 0)
cov_rate_glob = (nd["nc"] > 0).mean()
out_n = np.bincount(nd["h1"].to_numpy(), minlength=NB).astype(float)
out_c = np.bincount(nd["h1"].to_numpy(), weights=(nd["nc"] > 0).to_numpy().astype(float), minlength=NB)
in_n = np.bincount(nd["hl"].to_numpy(), minlength=NB).astype(float)
in_c = np.bincount(nd["hl"].to_numpy(), weights=(nd["nc"] > 0).to_numpy().astype(float), minlength=NB)
k0 = 20.0  # shrink to global rate
cov_out = (out_c + k0 * cov_rate_glob) / (out_n + k0)
cov_in = (in_c + k0 * cov_rate_glob) / (in_n + k0)
r_nd = resid.filter(pl.col("nc") + pl.col("ni") > 0)
pred = np.minimum(1, cov_out[r_nd["h1"].to_numpy()] * cov_in[r_nd["hl"].to_numpy()] / cov_rate_glob)
print(f"Covered rate on residual non-direct pairs: obs {(r_nd['nc'] > 0).mean():.4f}, propensity model {pred.mean():.4f}")
resid_cov_scale = float((r_nd["nc"] > 0).mean() / pred.mean())

# ---- middle-hop pool and hop count / hidden links ----
mid_n = np.bincount(mid.join(df.select("row", "a"), on="row").filter(pl.col("a") == "")["idx"].to_numpy(), minlength=NB)
print(f"middle-hop pool: {(mid_n > 0).sum():,} banks, {mid_n.sum():,} hops")
segs = normal.select(pl.col("BIC8_PATH").str.replace_all(r"[0-9A-Z]{8}", "V").str.split("V")).explode("BIC8_PATH")
seg_len = segs.filter(pl.col("BIC8_PATH").str.len_chars() > 0)["BIC8_PATH"].str.count_matches(r"\.\.\.").to_numpy()
links = segs.filter(pl.col("BIC8_PATH").str.len_chars() > 0).height
hid = np.bincount(seg_len, minlength=8)
print("per-link hidden count distribution:", hid[:7].tolist(), " P(hidden) = %.5f" % (1 - hid[0] / hid.sum()))
k_hist = np.bincount(normal["k"].to_numpy(), minlength=30)

# ---- swaps (normal rows) ----
ss = normal.filter(pl.col("ob") != pl.col("h1"))
es = normal.filter(pl.col("bb") != pl.col("hl"))
p_ss = ss.height / normal.height
p_es = es.height / normal.height
sw_o = np.bincount(ss["ob"].to_numpy(), minlength=NB).astype(np.int64)
sw_b = np.bincount(es["bb"].to_numpy(), minlength=NB).astype(np.int64)
both = normal.filter((pl.col("ob") != pl.col("h1")) & (pl.col("bb") != pl.col("hl"))).height / normal.height
print(f"start swap {p_ss:.5f}, end swap {p_es:.5f}, both {both:.5f} (indep. {p_ss*p_es:.5f})")

# ---- bank delays: Direct rows (2 visible hops), pairs not Covered ----
cov_set = set(zip(pairs.filter(pl.col("nc") > 0)["h1"].to_list(), pairs.filter(pl.col("nc") > 0)["hl"].to_list()))
d2 = normal.filter(pl.col("k") == 2).group_by(["h1", "hl"]).agg(
    pl.col("TOTAL_DURATION").mean().alias("m"), pl.len().alias("n"))
d2 = d2.with_columns(pl.struct(["h1", "hl"]).map_elements(lambda s: (s["h1"], s["hl"]) in cov_set,
                                                          return_dtype=pl.Boolean).alias("cov"))
d2n = d2.filter(~pl.col("cov"))
a = d2n["h1"].to_numpy(); b = d2n["hl"].to_numpy(); m = d2n["m"].to_numpy(); n = d2n["n"].to_numpy().astype(float)
NOISE_MEAN = 10.0
w = np.sqrt(n)
rows = np.arange(len(a))
A = csr_matrix((np.r_[w, w], (np.r_[rows, rows], np.r_[a, b])), shape=(len(a), NB))
sol = lsqr(A, w * (m - NOISE_MEAN), atol=1e-10, btol=1e-10, iter_lim=20000)
delay = sol[0]
obs_cnt = np.bincount(np.r_[a, b], weights=np.r_[n, n], minlength=NB)
resid_ls = m - NOISE_MEAN - delay[a] - delay[b]
print(f"delay LS: {(obs_cnt > 0).sum()} banks identified; weighted residual sd {np.sqrt(np.average(resid_ls**2, weights=n)):.2f}s")
# Covered link delays from Direct rows on Covered pairs
d2c = d2.filter(pl.col("cov"))
ca = d2c["h1"].to_numpy(); cb = d2c["hl"].to_numpy()
link = d2c["m"].to_numpy() - NOISE_MEAN - delay[ca] - delay[cb]
print(f"Covered pairs with Direct rows: {len(link):,}; link delay est. quantiles {np.round(np.quantile(link, [0, .05, .5, .95, 1]), 1)}")
# noise check on rows of uncovered direct pairs (single rows) -> residual distribution
np.savez_compressed(
    os.path.join(WORK, "routes.npz"),
    banks=np.array(banks), ccs=np.array(ccs), bank_cc=bank_cc,
    ep_indptr=indptr, ep_hl=ep_hl, ep_n=ep_n, ep_cov=ep_cov,
    res_h1=res_h1, res_hl=res_hl, cov_out=cov_out, cov_in=cov_in, cov_rate_glob=cov_rate_glob,
    resid_cov_scale=resid_cov_scale, mid_n=mid_n, hid=hid, k_hist=k_hist,
    p_ss=p_ss, p_es=p_es, sw_o=sw_o, sw_b=sw_b,
    delay=delay, delay_obs=obs_cnt, link_a=ca, link_b=cb, link_delay=link, link_n=d2c["n"].to_numpy(),
    n_normal=normal.height)
print(f"wrote routes.npz ({time.time()-t0:.0f}s)")
