"""Phase 1 / Station 5: duration law TOTAL_DURATION = round(sum visible bank delays + sum Covered link
delays on visible adjacent links + Gamma(2,5)).
Step 1: solve per-bank delays by weighted LS on 2-visible-hop rows of pairs KNOWN to be non-Covered
(the pair has >=1 Indirect row), so hidden Covered links on Direct-only pairs cannot bias banks.
Step 2: residual noise distribution vs round(Gamma(2,5)); within-pair SD.
Step 3: Covered link delays (pairs with Direct rows): should lie in U[0,600].
Step 4: k>=3 check -- predicted vs observed with/without adjacent-Covered-link delays and with the
endpoint Covered delay (should NOT be added for k>=3).
Writes out/duration.npz."""
import numpy as np, polars as pl
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import lsqr
import os
W = os.path.join(os.path.dirname(__file__), "..", "build_ref", "work", "routes.npz")
from _db import PQ, OUT

R = np.load(W, allow_pickle=True)
banks = R["banks"]; NB = len(banks)
bmap = pl.DataFrame({"b": banks, "idx": np.arange(NB, dtype=np.int32)})
df = pl.scan_parquet(PQ).filter(pl.col("ANOMALY_TYPE").is_null()).select(
    "BIC8_PATH", "TRANSACTION_TYPE_CODE", pl.col("TOTAL_DURATION").alias("d")).collect().with_row_index("row")
vis = df.select("row", pl.col("BIC8_PATH").str.split(";").alias("h")).explode("h").filter(pl.col("h") != "...")
vis = vis.join(bmap.rename({"b": "h"}), on="h", how="left", maintain_order="left")
g = vis.group_by("row", maintain_order=True).agg(pl.col("idx"))
df = df.join(g, on="row").with_columns(pl.col("idx").list.len().alias("k"),
                                       pl.col("idx").list.first().alias("h1"), pl.col("idx").list.last().alias("hl"))
pairs = df.group_by(["h1", "hl"]).agg((pl.col("TRANSACTION_TYPE_CODE") == "Covered").sum().alias("nc"),
                                      (pl.col("TRANSACTION_TYPE_CODE") == "Indirect").sum().alias("ni"))
known_nc = pairs.filter(pl.col("ni") > 0).select("h1", "hl", pl.lit(True).alias("noncov"))
known_c = pairs.filter(pl.col("nc") > 0).select("h1", "hl", pl.lit(True).alias("cov"))
d2 = df.filter(pl.col("k") == 2).join(known_nc, on=["h1", "hl"], how="left").join(known_c, on=["h1", "hl"], how="left")
agg = d2.filter(pl.col("noncov").is_not_null()).group_by(["h1", "hl"]).agg(pl.col("d").mean().alias("m"), pl.len().alias("n"))
a, b, m, n = (agg[c].to_numpy() for c in ("h1", "hl", "m", "n"))
w = np.sqrt(n.astype(float)); rr = np.arange(len(a))
A = csr_matrix((np.r_[w, w], (np.r_[rr, rr], np.r_[a, b])), shape=(len(a), NB))
delay = lsqr(A, w * (m - 10.0), atol=1e-12, btol=1e-12, iter_lim=50000)[0]
ident = np.bincount(np.r_[a, b], weights=np.r_[n, n], minlength=NB)
row = d2.filter(pl.col("noncov").is_not_null())
res = row["d"].to_numpy() - delay[row["h1"].to_numpy()] - delay[row["hl"].to_numpy()]
print(f"banks identified {np.sum(ident>0)}; row residual (should be Gamma(2,5)): mean {res.mean():.2f} sd {res.std():.2f}")
qs = [0.01, .1, .25, .5, .75, .9, .99]
gam = np.round(np.random.default_rng(0).gamma(2, 5, 2_000_000))
print("  residual quantiles", np.round(np.quantile(res, qs), 1), "\n  round(Gamma(2,5))  ", np.quantile(gam, qs))
within = row.with_columns(pl.Series("res", res)).group_by(["h1", "hl"]).agg(pl.col("res").std().alias("s"), pl.len().alias("n")).filter(pl.col("n") >= 5)
print(f"  within-pair SD (pairs n>=5): median {within['s'].median():.2f}")
# Direct-only pairs (status unknown): residual pair means
unk = d2.filter(pl.col("noncov").is_null() & pl.col("cov").is_null()).group_by(["h1", "hl"]).agg(pl.col("d").mean().alias("m"), pl.len().alias("n"))
ur = unk["m"].to_numpy() - 10 - delay[unk["h1"].to_numpy()] - delay[unk["hl"].to_numpy()]
big = (ur > 30) & (unk["n"].to_numpy() >= 3)
print(f"Direct-only pairs: {unk.height:,}; share with mean residual > 30s (n>=3): {big.sum() / (unk['n'].to_numpy() >= 3).sum():.4f}")
kc = d2.filter(pl.col("cov").is_not_null()).group_by(["h1", "hl"]).agg(pl.col("d").mean().alias("m"), pl.len().alias("n"))
link = kc["m"].to_numpy() - 10 - delay[kc["h1"].to_numpy()] - delay[kc["hl"].to_numpy()]
print(f"Covered pairs with Direct rows: {kc.height:,}; link delay quantiles {np.round(np.quantile(link, [0, .01, .05, .25, .5, .75, .95, .99, 1]), 1)}")
# k>=3 rows: add delays of all visible banks; compare
k3 = df.filter((pl.col("k") >= 3) & (pl.col("k") <= 4))
idx = k3["idx"].to_list()
pred = np.array([delay[i].sum() for i in idx]) + 10.0
r3 = k3["d"].to_numpy() - pred
tt = k3["TRANSACTION_TYPE_CODE"].to_numpy()
for t in ("Indirect", "Covered"):
    s = tt == t
    print(f"k=3..4 {t}: residual median {np.median(r3[s]):.1f}, mean {r3[s].mean():.1f}, sd {r3[s].std():.1f}  (n={s.sum():,})")
np.savez_compressed(f"{OUT}/duration.npz", delay=delay, ident=ident, link_a=kc["h1"].to_numpy(), link_b=kc["hl"].to_numpy(),
                    link=link, link_n=kc["n"].to_numpy())
