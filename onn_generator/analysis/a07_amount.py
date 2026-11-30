"""Phase 1 / Station 3: amount law ln(USD_raw) = alpha(cc_O) + b_tier*tier(bank_O) + 2*[O=B] + 2*[B=B] + N(0, s^2).
Estimates per-bank mean residuals, fits a 2-cluster (gap 1.0) model per ordering country, then
re-estimates the coefficients by OLS with country fixed effects. Tests ORDERING_BIC8 vs hops[1] as the
driver bank and the absence of a receiver-country effect. Writes out/amount.json."""
import json
import numpy as np, polars as pl
from _db import PQ, OUT

df = pl.scan_parquet(PQ).filter(pl.col("ANOMALY_TYPE").is_null()).select(
    pl.col("USD_AMOUNT").log().alias("y"), "ORDERING_BIC8", pl.col("BIC8_PATH").str.slice(0, 8).alias("h1"),
    (pl.col("ORDERING_TYPE") == "B").cast(pl.Int8).alias("bo"), (pl.col("BENEFICIARY_TYPE") == "B").cast(pl.Int8).alias("bb"),
    pl.col("BENEFICIARY_BIC8").str.slice(4, 2).alias("bcc")).collect()
df = df.with_columns((pl.col("y") - 2.0 * pl.col("bo") - 2.0 * pl.col("bb")).alias("r"))
print("rows", df.height, "raw sd of r: %.4f" % df["r"].std())


def bank_fit(col):
    g = df.group_by(col).agg(pl.col("r").mean().alias("m"), pl.len().alias("n"), pl.col("r").var().alias("v"))
    g = g.with_columns(pl.col(col).str.slice(4, 2).alias("cc"))
    out_alpha, tiers = {}, {}
    for (cc,), sub in g.group_by(["cc"]):
        m = sub["m"].to_numpy(); n = sub["n"].to_numpy(); s2 = 4.3 / n
        grid = np.linspace(m.min() - 1.5, m.max() + 0.5, 600)
        ll = [np.sum(np.logaddexp(-(m - a) ** 2 / (2 * s2), -(m - a - 1) ** 2 / (2 * s2))) for a in grid]
        a = grid[int(np.argmax(ll))]
        out_alpha[cc] = float(a)
        l0 = -(m - a) ** 2 / (2 * s2); l1 = -(m - a - 1) ** 2 / (2 * s2)
        post = 1 / (1 + np.exp(l0 - l1))
        for b, p, nn in zip(sub[col], post, n):
            tiers[b] = (float(p), int(nn))
    return out_alpha, tiers


alpha, tiers = bank_fit("ORDERING_BIC8")
p = np.array([v[0] for v in tiers.values()]); n = np.array([v[1] for v in tiers.values()])
print(f"banks {len(tiers)}; confident (p<.05 or >.95): {np.mean((p<.05)|(p>.95)):.3f}; high-tier share (n>=200): {np.mean(p[n>=200]>.5):.3f}")
# OLS with country FE using hard tiers
tier_map = pl.DataFrame({"ORDERING_BIC8": list(tiers), "tier": [1.0 if v[0] > .5 else 0.0 for v in tiers.values()]})
d = df.join(tier_map, on="ORDERING_BIC8").with_columns(pl.col("ORDERING_BIC8").str.slice(4, 2).alias("occ"))
d = d.with_columns((pl.col("y") - pl.col("y").mean().over("occ")).alias("yd"),
                   *[(pl.col(c).cast(pl.Float64) - pl.col(c).cast(pl.Float64).mean().over("occ")).alias(c + "_d") for c in ("tier", "bo", "bb")])
X = d.select("tier_d", "bo_d", "bb_d").to_numpy(); yv = d["yd"].to_numpy()
beta, *_ = np.linalg.lstsq(X, yv, rcond=None)
res = yv - X @ beta
print("OLS within-country: beta(tier, Bo, Bb) =", np.round(beta, 4), " residual sd %.4f" % res.std())
d = d.with_columns(pl.Series("res", res))
# receiver-country effect: mean residual by beneficiary bank country (top 15)
rc = d.group_by("bcc").agg(pl.col("res").mean().alias("m"), pl.len().alias("n")).sort("n", descending=True).head(15)
print("mean residual by beneficiary country (top15):", [(a, round(b, 3)) for a, b, _ in rc.iter_rows()])
# driver test on start-swapped rows: predict r with tier of ORDERING_BIC8 vs tier of hops[1]
sw = df.filter(pl.col("ORDERING_BIC8") != pl.col("h1")).join(tier_map, on="ORDERING_BIC8").join(
    tier_map.rename({"ORDERING_BIC8": "h1", "tier": "tier_h1"}), on="h1")
for c in ("tier", "tier_h1"):
    print(f"swapped rows: mean r by {c}:", sw.group_by(c).agg(pl.col("r").mean()).sort(c).to_dict(as_series=False))
json.dump({"alpha": alpha, "tier": {b: v[0] for b, v in tiers.items()}, "tier_n": {b: v[1] for b, v in tiers.items()},
           "beta": beta.tolist(), "res_sd": float(res.std())}, open(f"{OUT}/amount.json", "w"))
