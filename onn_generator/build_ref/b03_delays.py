"""Station 5 builder: per-bank fixed delays and Covered-link delays.

Pass 1: weighted LS on 2-visible-hop normal rows of pairs known non-Covered (pair has an Indirect row).
Pass 2: banks still unknown -> median(dur - 10 - delay[partner]) over 2-hop rows whose partner is known
        and whose pair is not known-Covered.
Pass 3: banks still unknown -> median(dur - 10 - sum of known visible delays) over 3/4-hop rows where
        it is the only unknown bank and the row is Indirect.
Rest:   seeded draw from the empirical distribution of solved delays (no data for them).
Covered link delay: mean(dur - 10 - d_a - d_b) on Direct rows of the pair, clipped to [0, 600];
        pairs without Direct rows get a seeded U[0, 600] draw (the documented law).
Writes build_ref/work/delays.npz."""
import os
import time

import numpy as np
import polars as pl
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import lsqr

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PQ = os.path.join(ROOT, "data", "payments.parquet")
WORK = os.path.join(os.path.dirname(__file__), "work")
R = np.load(os.path.join(WORK, "routes.npz"), allow_pickle=True)
banks = R["banks"]; NB = len(banks)
bmap = pl.DataFrame({"h": banks, "idx": np.arange(NB, dtype=np.int32)})
t0 = time.time()
df = pl.scan_parquet(PQ).filter(pl.col("ANOMALY_TYPE").is_null()).select(
    "BIC8_PATH", "TRANSACTION_TYPE_CODE", pl.col("TOTAL_DURATION").alias("d")).collect().with_row_index("row")
vis = df.select("row", pl.col("BIC8_PATH").str.split(";").alias("h")).explode("h").filter(pl.col("h") != "...")
vis = vis.join(bmap, on="h", how="left", maintain_order="left")
g = vis.group_by("row", maintain_order=True).agg(pl.col("idx"))
df = df.join(g, on="row").with_columns(pl.col("idx").list.len().alias("k"), pl.col("idx").list.first().alias("h1"),
                                       pl.col("idx").list.last().alias("hl")).drop("BIC8_PATH")
pairs = df.group_by(["h1", "hl"]).agg((pl.col("TRANSACTION_TYPE_CODE") == "Covered").sum().alias("nc"),
                                      (pl.col("TRANSACTION_TYPE_CODE") == "Indirect").sum().alias("ni"))
df = df.join(pairs, on=["h1", "hl"], how="left")
print(f"loaded ({time.time()-t0:.0f}s)")

d2 = df.filter(pl.col("k") == 2)
agg = d2.filter(pl.col("ni") > 0).group_by(["h1", "hl"]).agg(pl.col("d").mean().alias("m"), pl.len().alias("n"))
a, b, m, n = (agg[c].to_numpy() for c in ("h1", "hl", "m", "n"))
w = np.sqrt(n.astype(float)); rr = np.arange(len(a))
A = csr_matrix((np.r_[w, w], (np.r_[rr, rr], np.r_[a, b])), shape=(len(a), NB))
delay = lsqr(A, w * (m - 10.0), atol=1e-12, btol=1e-12, iter_lim=50000)[0]
known = np.bincount(np.r_[a, b], minlength=NB) > 0
src = np.where(known, 1, 0)
print(f"pass 1: {known.sum()} banks")
# pass 2
x = d2.filter(pl.col("nc") == 0).select("h1", "hl", "d").to_numpy()
for it in range(3):
    add = {}
    for col_u, col_k in ((0, 1), (1, 0)):
        sel = (~known[x[:, col_u]]) & known[x[:, col_k]]
        if sel.any():
            t = pl.DataFrame({"u": x[sel, col_u], "r": x[sel, 2] - 10.0 - delay[x[sel, col_k]]})
            for u, med, cnt in t.group_by("u").agg(pl.col("r").median(), pl.len()).iter_rows():
                add.setdefault(u, []).append((med, cnt))
    for u, lst in add.items():
        delay[u] = sum(mm * c for mm, c in lst) / sum(c for _, c in lst)
        known[u] = True; src[u] = 2
print(f"pass 2: {known.sum()} banks")
# pass 3
d34 = df.filter((pl.col("k") >= 3) & (pl.col("k") <= 4) & (pl.col("TRANSACTION_TYPE_CODE") == "Indirect")).select("idx", "d")
idx_l = d34["idx"].to_list(); dd = d34["d"].to_numpy()
acc = {}
for lst, dv in zip(idx_l, dd):
    unk = [i for i in lst if not known[i]]
    if len(unk) == 1:
        acc.setdefault(unk[0], []).append(dv - 10.0 - sum(delay[i] for i in lst if known[i]))
for u, v in acc.items():
    delay[u] = float(np.median(v)); known[u] = True; src[u] = 3
print(f"pass 3: {known.sum()} banks")
rng = np.random.default_rng(20261204)
pool = delay[known]
delay[~known] = rng.choice(pool, (~known).sum())
delay = np.maximum(delay, 0.0)
# covered link delays
cov = pairs.filter(pl.col("nc") > 0)
cd = d2.filter(pl.col("nc") > 0).group_by(["h1", "hl"]).agg(pl.col("d").mean().alias("m"))
cov = cov.join(cd, on=["h1", "hl"], how="left")
ca = cov["h1"].to_numpy(); cb = cov["hl"].to_numpy(); cm = cov["m"].to_numpy()
link = cm - 10.0 - delay[ca] - delay[cb]
has = ~np.isnan(link)
link = np.where(has, np.clip(link, 0, 600), rng.uniform(0, 600, len(link)))
print(f"Covered links {len(link):,}: estimated {has.sum():,}, drawn {(~has).sum():,}; mean {link.mean():.1f}s")
# validation on 3/4-hop rows: predicted with adjacent Covered link delays
key = dict(zip((ca.astype(np.int64) * NB + cb).tolist(), link.tolist()))
sample = df.filter((pl.col("k") >= 3) & (pl.col("k") <= 4)).sample(300_000, seed=1)
res_no, res_yes = [], []
for lst, dv in zip(sample["idx"].to_list(), sample["d"].to_numpy()):
    base = 10.0 + sum(delay[i] for i in lst)
    adj = sum(key.get(lst[i] * NB + lst[i + 1], 0.0) for i in range(len(lst) - 1))
    res_no.append(dv - base); res_yes.append(dv - base - adj)
res_no = np.array(res_no); res_yes = np.array(res_yes)
print(f"3/4-hop residual without link delays: mean {res_no.mean():.1f} sd {res_no.std():.1f}; with adjacent Covered links: mean {res_yes.mean():.1f} sd {res_yes.std():.1f}")
np.savez_compressed(os.path.join(WORK, "delays.npz"), delay=delay, src=src, link_a=ca, link_b=cb, link=link, link_est=has)
print(f"wrote delays.npz ({time.time()-t0:.0f}s)")
