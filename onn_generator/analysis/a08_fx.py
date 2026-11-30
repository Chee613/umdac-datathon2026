"""Phase 1 / Station 6: recover the daily FX table r(c, UTC day) = local units per USD.

USD_AMOUNT = round(L / r, 2), and ~38% of local amounts L are round (integer, 1-3 significant figures,
{1,2.5,5,7.5} or {1,5} x 10^m). For a round L = g*10^m, log10(r) = log10(g) + m - log10(USD). Folding
log10(g) - log10(USD) into [0,1) for g in the 1-significant-figure digits gives a sharp spike at the
mantissa of log10(r) for every round row; non-round rows give a flat background. The data cannot
identify the power of 10 (scaling r and L by 10 changes nothing observable), so the decade comes from
approximate 2023 rate levels (DECADE_HINT); for currencies without a hint the rate is put in [1, 10).

Checks: daily step distribution vs U[-1.5%, +1.5%] (sd 0.866%), rate flips at UTC midnight (tested by
re-estimating with a +/-1h day boundary shift), and pegs drifting.
Writes out/fx.npz."""
import json
import numpy as np
import polars as pl
from _db import PQ, OUT

DAY0 = 1682812800 // 86400  # 2023-04-30 UTC (earliest UTC day reachable with +14h offsets)
ND = 93
# rough 2023 levels (units per USD) used ONLY to pick the power of ten
DECADE_HINT = {
    "EUR": .92, "GBP": .8, "CHF": .9, "JPY": 140, "CNY": 7.1, "HKD": 7.8, "SGD": 1.35, "AUD": 1.5, "CAD": 1.35,
    "SEK": 10.5, "NOK": 10.5, "DKK": 6.8, "INR": 82, "KRW": 1300, "RUB": 80, "BRL": 5, "MXN": 17.5, "ZAR": 18.5,
    "TRY": 22, "AED": 3.67, "SAR": 3.75, "QAR": 3.64, "KWD": .31, "BHD": .376, "OMR": .385, "ILS": 3.6, "PLN": 4.1,
    "CZK": 22, "HUF": 340, "RON": 4.5, "BGN": 1.8, "IDR": 15000, "MYR": 4.6, "THB": 35, "PHP": 56, "VND": 23500,
    "PKR": 285, "NGN": 600, "EGP": 30.9, "KES": 140, "ARS": 250, "CLP": 800, "COP": 4200, "PEN": 3.6, "UAH": 37,
    "KZT": 450, "NZD": 1.62, "TWD": 31, "ISK": 137, "LKR": 310, "BDT": 108, "MAD": 10, "TND": 3.1, "JOD": .709,
    "XOF": 605, "XAF": 605, "XPF": 110, "NPR": 132, "MNT": 3500, "GEL": 2.6, "AMD": 390, "AZN": 1.7, "BYN": 3,
    "UZS": 11500, "KGS": 88, "TJS": 11, "TMT": 3.5, "MDL": 18, "ALL": 98, "MKD": 56, "RSD": 108, "BAM": 1.8,
    "HRK": 6.9, "IRR": 42000, "IQD": 1310, "SYP": 2500, "LBP": 15000, "YER": 250, "AFN": 86, "MMK": 2100,
    "KHR": 4100, "LAK": 19000, "BND": 1.35, "MOP": 8, "MVR": 15.4, "BTN": 82, "MUR": 45, "SCR": 13.5, "MGA": 4400,
    "MZN": 64, "ZMW": 20, "BWP": 13, "NAD": 18.5, "LSL": 18.5, "SZL": 18.5, "AOA": 600, "GHS": 11.5, "XCD": 2.7,
    "TTD": 6.8, "JMD": 155, "BBD": 2, "BSD": 1, "BZD": 2, "BMD": 1, "KYD": .83, "AWG": 1.8, "ANG": 1.8, "HTG": 140,
    "DOP": 56, "GTQ": 7.8, "HNL": 24.6, "NIO": 36.5, "CRC": 540, "PAB": 1, "PYG": 7250, "UYU": 38.5, "BOB": 6.9,
    "VES": 27, "SRD": 37, "GYD": 210, "FJD": 2.2, "PGK": 3.6, "WST": 2.7, "TOP": 2.35, "VUV": 120, "SBD": 8.3,
    "ETB": 55, "TZS": 2350, "UGX": 3700, "RWF": 1130, "BIF": 2800, "DJF": 178, "SOS": 570, "SDG": 600, "SSP": 1000,
    "ERN": 15, "LYD": 4.8, "DZD": 136, "MRU": 35, "GMD": 60, "GNF": 8600, "SLL": 20000, "SLE": 20, "LRD": 170,
    "CVE": 101, "STN": 22.5, "CDF": 2300, "MWK": 1030, "ZWL": 1000, "KMF": 450, "FKP": .8, "GIP": .8, "SHP": .8,
    "SVC": 8.75, "CUP": 24, "KPW": 900, "BYR": 30000, "LTL": 3.2, "LVL": .65, "EEK": 14.4, "ZMK": 20000,
}

df = pl.scan_parquet(PQ).filter(pl.col("ANOMALY_TYPE").is_null() & (pl.col("CURRENCY_CODE") != "USD")).select(
    "CURRENCY_CODE", "USD_AMOUNT", ((pl.col("EPOCH_SECONDS") // 86400) - DAY0).alias("day"),
    (((pl.col("EPOCH_SECONDS") + 3600) // 86400) - DAY0).alias("day_p1h"),
    (((pl.col("EPOCH_SECONDS") - 3600) // 86400) - DAY0).alias("day_m1h")).collect()
df = df.filter(pl.col("USD_AMOUNT") >= 50)
curs = df["CURRENCY_CODE"].value_counts(sort=True)
DIG = np.log10(np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 2.5, 7.5]))
NBIN = 100_000


def mantissa_peak(u: np.ndarray, prior: float | None = None, width: float = 0.01):
    """Return (refined mantissa of log10 r, support count, background count)."""
    x = (DIG[None, :] - np.log10(u)[:, None]) % 1.0
    h = np.bincount((x.ravel() * NBIN).astype(np.int64) % NBIN, minlength=NBIN).astype(float)
    hs = np.convolve(np.r_[h[-3:], h, h[:3]], np.ones(7), "valid")
    if prior is not None:
        c = (np.arange(NBIN) + 0.5) / NBIN
        hs = np.where(np.abs(((c - prior) + 0.5) % 1.0 - 0.5) <= width, hs, -1)
    i = int(np.argmax(hs))
    m0 = (i + 0.5) / NBIN
    dd = ((x - m0) + 0.5) % 1.0 - 0.5
    sel = np.abs(dd) < 3e-5
    if sel.sum() == 0:
        return m0, 0, 1
    m1 = (m0 + np.median(dd[sel])) % 1.0
    bg = x.size * 6e-5
    return m1, int(sel.sum()), bg


rates = np.full((len(curs) + 1, ND), np.nan)
names = []
quality = {}
for ci, (c, n) in enumerate(curs.iter_rows()):
    names.append(c)
    sub = df.filter(pl.col("CURRENCY_CODE") == c)
    per = {d: np.array(us) for d, us in sub.group_by("day").agg(pl.col("USD_AMOUNT")).iter_rows() if 0 <= d < ND}
    mts = np.full(ND, np.nan); sup = np.zeros(ND)
    # pass 1: confident unconstrained days
    for d, us in per.items():
        if len(us) >= 40:
            m, s, bg = mantissa_peak(us)
            if s >= max(10, 6 * bg):
                mts[d] = m; sup[d] = s
    # pass 2: constrained by nearest confident neighbour (random walk <= 1.5%/day ~ 0.0065 decades)
    for it in range(3):
        for d, us in per.items():
            if not np.isnan(mts[d]) or len(us) < 3:
                continue
            known = np.where(~np.isnan(mts))[0]
            if len(known) == 0:
                break
            j = known[np.argmin(np.abs(known - d))]
            m, s, bg = mantissa_peak(us, prior=mts[j], width=0.0066 * abs(d - j) + 0.001)
            if s >= max(2, 3 * bg):
                mts[d] = m; sup[d] = s
    good = ~np.isnan(mts)
    if good.sum() == 0:
        m, s, bg = mantissa_peak(sub["USD_AMOUNT"].to_numpy())
        mts[:] = m; good = np.ones(ND, bool)
    idx = np.arange(ND)
    # robust continuity filter: keep the largest-support day as anchor, then accept days whose mantissa is
    # within the random-walk band of the accepted neighbour, unwrapping relative to it
    order = np.argsort(-sup)
    acc = np.full(ND, np.nan)
    if good.any():
        a0 = int(order[0]) if sup[order[0]] > 0 else int(np.where(good)[0][0])
        acc[a0] = mts[a0]
        for _ in range(ND):
            changed = False
            for d in np.where(good & np.isnan(acc))[0]:
                kn = np.where(~np.isnan(acc))[0]
                j = kn[np.argmin(np.abs(kn - d))]
                diff = ((mts[d] - acc[j]) + 0.5) % 1.0 - 0.5
                if abs(diff) <= 0.0066 * abs(d - j) + 0.0008:
                    acc[d] = acc[j] + diff; changed = True
            if not changed:
                break
    keep = ~np.isnan(acc)
    if keep.sum() == 0:
        acc[:] = mts[0] if good.any() else 0.0; keep[:] = True
    lr = np.interp(idx, idx[keep], acc[keep])
    good = keep
    hint = DECADE_HINT.get(c)
    shift = np.round(np.log10(hint) - np.median(lr)) if hint is not None else -np.floor(np.median(lr))
    lr = lr + shift
    rates[ci] = 10 ** lr
    u_all = sub["USD_AMOUNT"].to_numpy(); d_all = sub["day"].to_numpy().clip(0, ND - 1)
    L = u_all * rates[ci][d_all]
    hit = float((np.abs(L - np.round(L)) <= 0.0051 * rates[ci][d_all] + 1e-12).mean())
    quality[c] = {"rows": int(n), "days_est": int(good.sum()), "int_hit": round(hit, 4),
                  "hint": hint, "rate_day0": float(rates[ci, 0])}
names.append("USD")
rates[-1] = 1.0
# daily step distribution on well-estimated big currencies
big = [i for i, c in enumerate(names[:-1]) if quality[c]["days_est"] >= ND - 3]
st = np.diff(np.log(rates[big]), axis=1).ravel()
st = np.expm1(st)
print(f"currencies {len(names)}; fully estimated (>= {ND-3} days): {len(big)}")
print(f"daily relative steps: sd {st.std()*100:.3f}% (U[-1.5,1.5]% -> 0.866%), min {st.min()*100:.2f}%, max {st.max()*100:.2f}%, "
      f"share |step|>1.6%: {(np.abs(st) > 0.016).mean():.4f}")
for c in ("EUR", "GBP", "JPY", "CHF", "HKD", "AED", "SAR", "QAR", "XOF"):
    if c in names:
        r = rates[names.index(c)]
        print(f"  {c}: day0 {r[0]:.5f}  min {r.min():.5f} max {r.max():.5f}  drift {(r.max()/r.min()-1)*100:.1f}%  days est {quality[c]['days_est']}")
# midnight test on EUR: count of rows whose USD*rate(day) is within tolerance of a round grid, for day vs shifted boundaries
e = df.filter(pl.col("CURRENCY_CODE") == "EUR")
re_ = rates[names.index("EUR")]
for col in ("day", "day_p1h", "day_m1h"):
    d = e[col].to_numpy().clip(0, ND - 1)
    L = e["USD_AMOUNT"].to_numpy() * re_[d]
    hit = np.abs(L - np.round(L)) <= 0.0051 * re_[d] + 1e-9
    print(f"  EUR integer-local hit rate with boundary {col}: {hit.mean():.4f}")
json.dump(quality, open(f"{OUT}/fx_quality.json", "w"), indent=1)
np.savez_compressed(f"{OUT}/fx.npz", names=np.array(names), rates=rates, day0=DAY0)
