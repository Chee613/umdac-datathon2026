"""Phase 1 / Station 3: resolve the coarse-rounding conflict (floor vs linear-nearest vs the
team's {1,5} cut-points 2.75/7.5) on USD-currency rows, where local amount == USD_AMOUNT exactly.

Method: the ~62% unrounded rows (cents != 00) give the smooth density f of raw amounts. For a rounding
rule, the expected count at grid value v is N_tier * F(preimage(v)). We fit tier shares for each rule by
least squares on the counts of grid values and compare the fit (chi-square) across rules."""
import json, math
import numpy as np, polars as pl
from _db import PQ, OUT

x = pl.scan_parquet(PQ).filter((pl.col("CURRENCY_CODE") == "USD") & pl.col("ANOMALY_TYPE").is_null()).select(
    "USD_AMOUNT").collect()["USD_AMOUNT"].to_numpy()
cents = np.round(x * 100).astype(np.int64)
N = len(x)
whole = cents % 100 == 0
print(f"USD-currency normal rows: {N:,}; whole-dollar share {whole.mean():.4f}")
# density of raw amounts from unrounded rows, in fine log bins; unrounded share among all = 1-P(whole)
raw = x[~whole]
lo, hi = -2.0, 10.0
nb = 12000
edges = np.linspace(lo, hi, nb + 1)
h, _ = np.histogram(np.log10(raw), edges)
cdf = np.concatenate([[0.0], np.cumsum(h)]) / len(raw)


def F(a, b):
    """P(a <= raw < b) under the smooth raw density (raw amounts in dollars)."""
    a = np.clip(np.log10(np.maximum(a, 1e-9)), lo, hi); b = np.clip(np.log10(np.maximum(b, 1e-9)), lo, hi)
    ia = (a - lo) / (hi - lo) * nb; ib = (b - lo) / (hi - lo) * nb
    return np.interp(ib, np.arange(nb + 1), cdf) - np.interp(ia, np.arange(nb + 1), cdf)


vals, cnt = np.unique(cents[whole] // 100, return_counts=True)
cnt_map = dict(zip(vals.tolist(), cnt.tolist()))


def grid_sets(v):
    """Which coarse grids contain integer v (>0)."""
    if v <= 0:
        return set()
    m = 10 ** int(math.floor(math.log10(v)))
    mant = v / m
    s = set()
    if abs(mant - round(mant)) < 1e-9: s.add("s1")
    if abs(mant * 10 - round(mant * 10)) < 1e-9: s.add("s2")
    if abs(mant * 100 - round(mant * 100)) < 1e-9: s.add("s3")
    if any(abs(mant - g) < 1e-9 for g in (1, 2.5, 5, 7.5)): s.add("q4")
    if any(abs(mant - g) < 1e-9 for g in (1, 5)): s.add("q2")
    return s


def preimage(v, grid, rule):
    """Interval [a,b) of raw amounts mapped to v under grid/rule."""
    m = 10 ** int(math.floor(math.log10(v))); mant = v / m
    if grid in ("s1", "s2", "s3"):
        step = {"s1": 1, "s2": 0.1, "s3": 0.01}[grid] * m
        if rule == "floor":
            return v, v + step
        if mant == 1 and grid != "s3":  # nearest: lower neighbour is in previous decade with finer step
            return v - step / 20 if grid == "s1" else v - step / 20, v + step / 2
        return v - step / 2, v + step / 2
    G = [1, 2.5, 5, 7.5, 10] if grid == "q4" else [1, 5, 10]
    i = min(range(len(G)), key=lambda j: abs(G[j] - mant))
    if rule == "floor":
        return v, (G[i + 1]) * m
    if rule == "nearest":
        lo_ = (G[i - 1] + G[i]) / 2 * m if i > 0 else (0.75 + 1) / 2 * m if grid == "q4" else (0.5 + 1) / 2 * m
        if i == 0:  # previous decade's top grid value is 7.5 (q4) or 5 (q2); 10 of prev decade == this 1
            prevtop = 7.5 if grid == "q4" else 5
            lo_ = (prevtop / 10 + 1) / 2 * m
        hi_ = (G[i] + G[i + 1]) / 2 * m
        return lo_, hi_
    if rule == "team":  # {1,5}: [1..2.75)->1, [2.75..7.5)->5, [7.5..10)->10 ; q4 linear-nearest
        if grid == "q2":
            if i == 0: return 0.75 * m, 2.75 * m
            return 2.75 * m, 7.5 * m
        return preimage(v, grid, "nearest")


def design(rule, vmin=20, vmax=2_000_000):
    """Expected counts per integer v for unit tier mass, for each tier, plus plain-integer tier."""
    vs = [v for v in cnt_map if vmin <= v <= vmax]
    tiers = ["int", "s3", "s2", "s1", "q4", "q2"]
    X = np.zeros((len(vs), len(tiers)))
    for r, v in enumerate(vs):
        X[r, 0] = F(v - 0.5, v + 0.5)
        gs = grid_sets(v)
        for t in tiers[1:]:
            if t in gs:
                a, b = preimage(v, t, rule)
                X[r, tiers.index(t)] = F(a, b)
    y = np.array([cnt_map[v] for v in vs], float)
    return vs, tiers, X, y


from scipy.optimize import minimize


def poisson_fit(X, y):
    def f(c):
        p = X @ c + 1e-9
        return float(np.sum(p - y * np.log(p))), X.T @ (1 - y / p)
    c0 = np.full(X.shape[1], y.sum() / X.sum() / X.shape[1])
    r = minimize(f, c0, jac=True, method="L-BFGS-B", bounds=[(0, None)] * X.shape[1])
    return r.x
res = {}
for rule in ("floor", "nearest", "team"):
    vs, tiers, X, y = design(rule)
    coef = poisson_fit(X, y)
    pred = X @ coef
    chi2 = float((((y - pred) ** 2) / np.maximum(pred, 1)).sum())
    dev = float(2 * np.sum(np.where(y > 0, y * np.log(np.maximum(y, 1e-9) / pred), 0) - (y - pred)))
    print(f"   Poisson deviance {dev:,.0f} on {len(y)} grid values")
    shares = coef / N
    res[rule] = {"chi2": chi2, "shares": dict(zip(tiers, shares.round(4).tolist()))}
    print(f"rule={rule:8s} chi2={chi2:,.0f}  tier shares of all rows: {res[rule]['shares']}  sum={shares.sum():.4f}")
    # show {1,5} decade [100,1000) detail
    for v in (100, 250, 500, 750, 1000, 2500, 5000):
        if v in vs:
            r = vs.index(v); print(f"    v={v:6d} obs={int(y[r]):7d} pred={pred[r]:9.0f}")
print("unrounded share (cents!=00) of USD normal rows: %.4f" % (~whole).mean())
json.dump(res, open(f"{OUT}/rounding.json", "w"), indent=1)

# class-level diagnostics for the best rule
best = min(res, key=lambda k: res[k]["chi2"])
vs, tiers, X, y = design(best); coef = poisson_fit(X, y); pred = X @ coef
cls = {}
for i, v in enumerate(vs):
    k = ",".join(sorted(grid_sets(v))) or "int"
    cls.setdefault(k, [0, 0]); cls[k][0] += y[i]; cls[k][1] += pred[i]
print("best rule:", best, {k: (int(a), int(b)) for k, (a, b) in cls.items()})
