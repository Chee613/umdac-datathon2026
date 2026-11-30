"""Phase 1 / Station 1: verify the local-January-clock rule.
- UTC offset = January offset of the hops[1] country's main tz (pytz.country_timezones[cc][0]), no DST
- all rows inside 2023-05-01 00:00 .. 2023-07-30 23:59:59 local
- ISO week weights q/200, weekday weights, hour step curves (weekday/Sat/Sun x B/C)
- hops[1] tz vs ORDERING_BIC8 tz on start-swapped cross-tz rows
Writes out/clock.json (offsets, week/weekday/hour tables) for build_ref."""
import json, datetime as dt
import numpy as np, polars as pl, pytz
from _db import PQ, OUT

def jan_offset(cc):
    try:
        tz = pytz.timezone(pytz.country_timezones[cc][0])
    except Exception:
        return None
    return tz.utcoffset(dt.datetime(2023, 1, 15, 12)).total_seconds() / 3600

df = pl.scan_parquet(PQ).select(
    pl.col("EPOCH_SECONDS").alias("t"),
    pl.col("BIC8_PATH").str.slice(4, 2).alias("h1cc"),
    pl.col("ORDERING_BIC8").str.slice(4, 2).alias("occ"),
    pl.col("ORDERING_TYPE").alias("ot"),
    pl.col("ANOMALY_TYPE").fill_null("").alias("a"),
).collect()
ccs = sorted(set(df["h1cc"].unique()) | set(df["occ"].unique()))
off = {}
missing = []
for cc in ccs:
    o = jan_offset(cc)
    if o is None:
        missing.append(cc)
    off[cc] = o
print("countries", len(ccs), "pytz missing:", missing)

# data-implied bounds per h1 country
b = df.group_by("h1cc").agg(pl.len().alias("n"), pl.col("t").min().alias("mn"), pl.col("t").max().alias("mx"))
T0, T1 = 1682899200, 1690761600  # 2023-05-01, 2023-07-31 UTC
bad = []
for cc, n, mn, mx in b.iter_rows():
    lo, hi = (T0 - mn) / 3600, (T1 - 1 - mx) / 3600   # offset must be in [lo, hi]... local=t+off in window
    o = off.get(cc)
    # local = t + o*3600 must satisfy T0 <= local <= T1-1  ->  o >= (T0-mn)/3600 and o <= (T1-1-mx)/3600
    if o is None or o < lo - 1e-9 or o > hi + 1e-9:
        bad.append((cc, n, o, round(lo, 3), round(hi, 3)))
print("countries where pytz Jan offset violates the local window:", bad)
for cc, n, o, lo, hi in bad:
    # take the offset in quarter hours inside [lo, hi] closest to midpoint
    cands = [k / 4 for k in range(-48, 57) if lo - 1e-9 <= k / 4 <= hi + 1e-9]
    if cands:
        off[cc] = min(cands, key=lambda x: abs(x - (lo + hi) / 2)) if o is None else min(cands, key=lambda x: abs(x - o))
for cc in ccs:
    if off[cc] is None:
        off[cc] = 0.0
offs = pl.DataFrame({"cc": list(off), "off": [off[k] for k in off]})
df = df.join(offs, left_on="h1cc", right_on="cc", how="left").join(
    offs.rename({"off": "ooff"}), left_on="occ", right_on="cc", how="left")
df = df.with_columns((pl.col("t") + (pl.col("off") * 3600).cast(pl.Int64)).alias("loc"),
                     (pl.col("t") + (pl.col("ooff") * 3600).cast(pl.Int64)).alias("oloc"))
inwin = ((df["loc"] >= T0) & (df["loc"] < T1)).mean()
print(f"rows inside local window with hops[1] offset: {inwin:.7f}")
d = df.with_columns(
    pl.from_epoch("loc", time_unit="s").alias("L"), pl.from_epoch("oloc", time_unit="s").alias("OL"))
d = d.with_columns(pl.col("L").dt.week().alias("wk"), pl.col("L").dt.weekday().alias("wd"),
                   pl.col("L").dt.hour().alias("hr"), pl.col("OL").dt.weekday().alias("owd"),
                   pl.col("OL").dt.hour().alias("ohr"))
wk = d.group_by("wk").len().sort("wk")
q = np.array([15, 10, 10, 17, 17, 15, 17, 24, 19, 10, 12, 15, 19]) / 200
print("week shares vs q/200:")
w = wk["len"].to_numpy() / len(d)
print(np.round(np.c_[wk["wk"].to_numpy(), w, q], 4))
wd = d.group_by("wd").len().sort("wd")
print("weekday shares Mon..Sun:", np.round(wd["len"].to_numpy() / len(d) * 100, 2))
# hour curves
d = d.with_columns(pl.when(pl.col("wd") <= 5).then(0).when(pl.col("wd") == 6).then(1).otherwise(2).alias("dt"))
hc = d.filter(pl.col("a") == "").group_by(["dt", "ot", "hr"]).len().sort(["dt", "ot", "hr"])
curves = {}
for (dty, ot), g in hc.group_by(["dt", "ot"], maintain_order=True):
    v = np.zeros(24); v[g["hr"].to_numpy()] = g["len"].to_numpy()
    curves[f"{dty}{ot}"] = (v / v.sum()).tolist()
    print(dty, ot, "06->07 jump", round(v[7] / v[6], 3), np.round(v / v.sum() * 100, 2).tolist())
# hops[1] vs ORDERING_BIC8 clock on start-swapped rows with different offsets
sw = d.filter((pl.col("h1cc") != pl.col("occ")) & (pl.col("off") != pl.col("ooff")))
print("cross-tz swapped rows:", sw.height)
for lab, wcol, hcol in (("hops[1] tz", "wd", "hr"), ("ORDERING_BIC8 tz", "owd", "ohr")):
    sat = (sw[wcol] == 6).mean()
    h = sw.group_by(hcol).len().sort(hcol)["len"].to_numpy()
    print(f"  {lab}: Saturday share {sat:.4f}, 06->07 jump {h[7]/h[6]:.3f}")
json.dump({"offset_h": off, "week_share": w.tolist(), "weekday_share": (wd["len"].to_numpy() / len(d)).tolist(),
           "hour_curves": curves, "pytz_bad": [list(x) for x in bad]}, open(f"{OUT}/clock.json", "w"), indent=1)
