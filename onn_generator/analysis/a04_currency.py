"""Phase 1 / Station 5: currency choice after the route.
Model (conditional Luce): P(c | h1cc, R) = W[h1cc,c] * m(c,R) / Z,
  R = home currencies of the visible hops, m = A if c in R, E if c in {EUR,USD} and not in R, else 1.
Fit W by Hunter's MM algorithm for fixed (A,E); grid A,E by log-likelihood. Checks the
conversion-count rule (already exact), currency driver (hops[1] vs ORDERING_BIC8) and fit quality."""
import json, math
import numpy as np, polars as pl
from _db import PQ, OUT

home = json.load(open(f"{OUT}/home_ccy_draft.json"))["home"]; home["ER"] = "ERN"
hm = pl.DataFrame({"cc": list(home), "hc": list(home.values())})
df = pl.scan_parquet(PQ).filter(pl.col("ANOMALY_TYPE").is_null()).select(
    "BIC8_PATH", "CURRENCY_CODE", pl.col("ORDERING_BIC8").str.slice(4, 2).alias("occ")).collect()
df = df.with_row_index("i").with_columns(pl.col("BIC8_PATH").str.slice(4, 2).alias("c1"))
ex = df.select("i", pl.col("BIC8_PATH").str.split(";").alias("h")).explode("h").filter(pl.col("h") != "...")
ex = ex.with_columns(pl.col("h").str.slice(4, 2).replace_strict(home).alias("hc"))
Rdf = ex.group_by("i").agg(pl.col("hc").first().alias("h1home"), pl.col("hc").unique().sort().str.join(",").alias("Rs"))
df = df.join(Rdf, on="i").with_columns(pl.col("occ").replace_strict(home).alias("ohome"))
del ex, Rdf
# driver check on start-swapped rows whose two homes differ
sw = df.filter((pl.col("c1") != pl.col("occ")) & (pl.col("h1home") != pl.col("ohome")))
print("start-swapped rows with different homes:", sw.height,
      " cur==h1 home: %.4f  cur==OBIC home: %.4f" % ((sw["CURRENCY_CODE"] == sw["h1home"]).mean(),
                                                     (sw["CURRENCY_CODE"] == sw["ohome"]).mean()))
print("overall cur == hops[1] home: %.5f" % (df["CURRENCY_CODE"] == df["h1home"]).mean())
g = df.group_by(
    ["c1", "Rs", "CURRENCY_CODE"]).len()
curs = sorted(set(g["CURRENCY_CODE"].unique()) | set(home.values()))
ci = {c: i for i, c in enumerate(curs)}
ccs = sorted(set(g["c1"].unique()))
cci = {c: i for i, c in enumerate(ccs)}
# context table: (country, R) -> count; observation table
ctx = g.group_by(["c1", "Rs"]).agg(pl.col("len").sum().alias("n"))
ctx_key = {(a, b): i for i, (a, b) in enumerate(zip(ctx["c1"], ctx["Rs"]))}
ctx_cc = np.array([cci[a] for a in ctx["c1"]])
ctx_n = ctx["n"].to_numpy().astype(float)
ctx_R = [[ci[x] for x in s.split(",")] for s in ctx["Rs"]]
NC, NK = len(ccs), len(curs)
Nobs = np.zeros((NC, NK))
obs_ctx = np.array([ctx_key[(a, b)] for a, b in zip(g["c1"], g["Rs"])])
obs_c = np.array([ci[c] for c in g["CURRENCY_CODE"]])
obs_n = g["len"].to_numpy().astype(float)
np.add.at(Nobs, (ctx_cc[obs_ctx], obs_c), obs_n)
# sparse R membership: (ctx, currency) pairs
r_ctx = np.concatenate([np.full(len(r), i) for i, r in enumerate(ctx_R)])
r_c = np.concatenate([np.array(r) for r in ctx_R])
EU = np.zeros(NK, bool); EU[ci["EUR"]] = EU[ci["USD"]] = True
eur, usd = ci["EUR"], ci["USD"]
eur_in = np.zeros(len(ctx_n), bool); usd_in = np.zeros(len(ctx_n), bool)
eur_in[r_ctx[r_c == eur]] = True; usd_in[r_ctx[r_c == usd]] = True
support = Nobs > 0


def Zfun(W, A, E):
    sR = np.bincount(r_ctx, W[ctx_cc[r_ctx], r_c], len(ctx_n))
    we = W[ctx_cc, eur] * ~eur_in + W[ctx_cc, usd] * ~usd_in
    return 1.0 + (A - 1.0) * sR + (E - 1.0) * we


def mval(A, E, ctx_idx, c):
    """multiplier for observation (ctx_idx, currency c)."""
    m = np.ones(len(c))
    inr = np.zeros(len(c), bool)
    key = set(zip(r_ctx.tolist(), r_c.tolist()))
    inr = np.array([(a, b) in key for a, b in zip(ctx_idx.tolist(), c.tolist())])
    m[inr] = A
    m[(~inr) & EU[c]] = E
    return m


OBS_IN_R = None


def fit(A, E, iters=60, W0=None):
    global OBS_IN_R
    if OBS_IN_R is None:
        key = set(zip(r_ctx.tolist(), r_c.tolist()))
        OBS_IN_R = np.array([(a, b) in key for a, b in zip(obs_ctx.tolist(), obs_c.tolist())])
    W = np.where(support, Nobs + 1e-9, 0.0) if W0 is None else W0.copy()
    W /= W.sum(1, keepdims=True)
    fl_r = ctx_cc[r_ctx] * NK + r_c
    fl_e = ctx_cc * NK + eur
    fl_u = ctx_cc * NK + usd
    for _ in range(iters):
        Z = Zfun(W, A, E)
        u = ctx_n / Z
        base = np.bincount(ctx_cc, u, NC)[:, None]
        add = np.bincount(fl_r, (A - 1.0) * u[r_ctx], NC * NK)
        add += np.bincount(fl_e, (E - 1.0) * u * ~eur_in, NC * NK)
        add += np.bincount(fl_u, (E - 1.0) * u * ~usd_in, NC * NK)
        denom = base + add.reshape(NC, NK)
        W = np.where(support, Nobs / np.maximum(denom, 1e-300), 0.0)
        W /= W.sum(1, keepdims=True)
    Z = Zfun(W, A, E)
    m = np.where(OBS_IN_R, A, np.where(EU[obs_c], E, 1.0))
    p = W[ctx_cc[obs_ctx], obs_c] * m / Z[obs_ctx]
    return W, float((obs_n * np.log(p)).sum())


best = None
import time
for A in (30, 60, 100, 200, 400):
    for E in (2, 4, 8, 12, 20):
        t0 = time.time()
        W, ll = fit(A, E, 60)
        if best is None or ll > best[0]:
            best = (ll, A, E)
        print(f"A={A:4d} E={E:3d}  LL={ll:,.0f}  ({time.time()-t0:.1f}s)", flush=True)
ll, A, E = best
for A2 in np.linspace(A * 0.75, A * 1.3, 6):
    for E2 in np.linspace(E * 0.6, E * 1.5, 6):
        W, l2 = fit(A2, E2, 60)
        if l2 > best[0]:
            best = (l2, A2, E2)
ll, A, E = best
W, ll = fit(A, E, 200)
print(f"best A={A:.1f} E={E:.2f} LL={ll:,.0f}")
# fit quality checks via simulation of expectation per context (only for the home currency and a few currencies)
Z = Zfun(W, A, E)
h1home_idx = np.array([ci[home[c]] for c in ctx["c1"]])
key = set(zip(r_ctx.tolist(), r_c.tolist()))
home_in = np.array([(i, h) in key for i, h in enumerate(h1home_idx.tolist())])
mh = np.where(home_in, A, np.where(EU[h1home_idx], E, 1.0))
pred_home = W[ctx_cc, h1home_idx] * mh / Z * ctx_n
obs_home = np.zeros(len(ctx_n)); msk = obs_c == h1home_idx[obs_ctx]
np.add.at(obs_home, obs_ctx[msk], obs_n[msk])
k = np.array([len(s.split(",")) for s in ctx["Rs"]])
for kk in range(1, 6):
    s_ = k == kk
    print(f" distinct-home-count={kk}: rows {ctx_n[s_].sum():,.0f} P(h1 home) obs {obs_home[s_].sum()/ctx_n[s_].sum():.4f} pred {pred_home[s_].sum()/ctx_n[s_].sum():.4f}")
pc_obs = np.bincount(ctx_cc, obs_home, NC); pc_pred = np.bincount(ctx_cc, pred_home, NC); pc_n = np.bincount(ctx_cc, ctx_n, NC)
big = np.argsort(-pc_n)[:15]
print("per-country home rate obs/pred (top 15):", [(ccs[i], round(pc_obs[i]/pc_n[i], 4), round(pc_pred[i]/pc_n[i], 4)) for i in big])
err = np.abs(pc_obs - pc_pred) / pc_n
print("max per-country |home rate err| (n>=1000): %.4f" % float(err[pc_n >= 1000].max()))
# predicted currency marginal: sum over ctx of n * W*m/Z  for all currencies
pred_c = np.zeros(NK)
for cidx in range(NK):
    inr = np.zeros(len(ctx_n), bool); inr[r_ctx[r_c == cidx]] = True
    m = np.where(inr, A, E if EU[cidx] else 1.0)
    pred_c[cidx] = (W[ctx_cc, cidx] * m / Z * ctx_n).sum()
obs_cnt = np.bincount(obs_c, obs_n, NK)
from scipy.spatial.distance import jensenshannon
print("currency marginal JSD (model expectation vs data): %.5f" % jensenshannon(pred_c, obs_cnt, base=2))
json.dump({"A": A, "E": E, "curs": curs, "ccs": ccs, "W": W.tolist(), "home": home},
          open(f"{OUT}/currency_fit.json", "w"))
