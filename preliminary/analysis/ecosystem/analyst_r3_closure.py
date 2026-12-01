"""
ANALYST AGENT — ROUND 3: 100% SURGICAL CLOSURE PASS
Resolves the final 5 narrow analytical corners across ALL 10,000,000 rows:
  Corner 1: Why do Mega CEO Scams (>=$2.5M) hit Low-Tier banks 2.0x more often?
  Corner 2: Exact ORDERING_DETAILS / BENEFICIARY_DETAILS & *_TOKENS Generative Grammar
  Corner 3: Covered Pair Selection & Volume-Boost Causality inside Top 15 Hubs
  Corner 4: Exact Rounding Floor Gap (-0.048 ln) & 0-Decimal / 3-Decimal Currencies
  Corner 5: Exact Account Heavy-Tail Distribution (fixing acct_gini 0.827 -> 0.867)

Output: analysis/ecosystem/out/analyst_r3_closure.txt
"""
import os
import sys
import math
import time
import json
import warnings
from collections import defaultdict
import duckdb
import numpy as np
from scipy import stats, optimize
from sklearn.mixture import GaussianMixture
from sklearn.model_selection import StratifiedKFold, GroupKFold
from sklearn.metrics import roc_auc_score, log_loss
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier

warnings.filterwarnings("ignore")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PARQ = os.path.join(ROOT, "data", "payments.parquet").replace("\\", "/")
PARQ_ORD = os.path.join(ROOT, "data", "payments_ordered.parquet").replace("\\", "/")
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_FILE = os.path.join(OUT_DIR, "analyst_r3_closure.txt")

_fh = open(OUT_FILE, "w", encoding="utf-8")


def log(msg=""):
    print(msg, flush=True)
    _fh.write(msg + "\n")
    _fh.flush()


def section(title):
    bar = "=" * 88
    log(f"\n{bar}\n{title}\n{bar}")


def print_table(headers, rows, max_rows=60):
    log(" | ".join(str(h) for h in headers))
    log("-" * min(125, sum(len(str(h)) for h in headers) + 3 * len(headers)))
    for r in rows[:max_rows]:
        vals = []
        for v in r:
            if v is None:
                vals.append("")
            elif isinstance(v, (float, np.floating)):
                v = float(v)
                if math.isnan(v):
                    vals.append("NaN")
                elif abs(v) >= 1e6 or (0 < abs(v) < 1e-3):
                    vals.append(f"{v:.4e}")
                else:
                    vals.append(f"{v:.5f}".rstrip("0").rstrip("."))
            else:
                vals.append(str(v))
        log(" | ".join(vals))
    if len(rows) > max_rows:
        log(f"... ({len(rows) - max_rows} more rows omitted)")


def gini_coef(arr):
    x = np.sort(np.asarray(arr, dtype=np.float64))
    n = len(x)
    if n == 0 or x.sum() == 0:
        return 0.0
    idx = np.arange(1, n + 1, dtype=np.float64)
    return float((2.0 * np.sum(idx * x)) / (n * np.sum(x)) - (n + 1.0) / n)


t0_all = time.time()
con = duckdb.connect()
con.execute("SET threads TO 8; SET memory_limit='10GB';")
con.execute(f"""
CREATE OR REPLACE VIEW p AS
SELECT *,
  make_timestamp(EPOCH_SECONDS*1000000) AS ts,
  substr(ORDERING_BIC8,5,2)     AS o_cc,
  substr(BENEFICIARY_BIC8,5,2)  AS b_cc,
  len(BIC8_PATH) - len(replace(BIC8_PATH,';','')) + 1 AS path_len,
  BIC8_PATH LIKE '%...%'        AS has_gap,
  coalesce(ANOMALY_TYPE,'NONE') AS anom,
  split_part(BIC8_PATH, ';', 1) AS h1,
  split_part(BIC8_PATH, ';', len(BIC8_PATH) - len(replace(BIC8_PATH,';','')) + 1) AS hl,
  substr(split_part(BIC8_PATH, ';', 1), 5, 2) AS h1_cc,
  substr(split_part(BIC8_PATH, ';', len(BIC8_PATH) - len(replace(BIC8_PATH,';','')) + 1), 5, 2) AS hl_cc
FROM '{PARQ}'
""")

log(f"ANALYST ROUND 3 SURGICAL CLOSURE — Started {time.strftime('%Y-%m-%d %H:%M:%S')}")
log(f"Total rows verified: {con.execute('SELECT count(*) FROM p').fetchone()[0]:,}")

# ------------------------------------------------------------------------------
# SHARED TEMP TABLES: home_ccy, bank_tier (strictly on anom='NONE'), bank_speed
# ------------------------------------------------------------------------------
t_setup = time.time()
con.execute("""
CREATE TEMP TABLE home_ccy AS
SELECT cc, arg_max(CURRENCY_CODE, n) AS hc, sum(n) AS n_tx
FROM (SELECT h1_cc AS cc, CURRENCY_CODE, count(*) AS n FROM p WHERE anom='NONE' GROUP BY 1,2)
GROUP BY 1
""")

con.execute("""
CREATE TEMP TABLE bank_lvl AS
SELECT ORDERING_BIC8 AS ob, any_value(o_cc) AS cc, count(*) AS n,
  count(*) FILTER (WHERE ORDERING_TYPE='B') AS n_biz,
  avg(ln(USD_AMOUNT) - 2.0*(ORDERING_TYPE='B')::int - 2.0*(BENEFICIARY_TYPE='B')::int) AS base_ln
FROM p WHERE anom='NONE' AND USD_AMOUNT > 0 GROUP BY 1
""")
bl_rows = con.execute("SELECT ob, cc, n, base_ln FROM bank_lvl WHERE n >= 20").fetchall()
by_cc = defaultdict(list)
for ob, cc, n, bl in bl_rows:
    by_cc[cc].append((ob, n, bl))
cc_mids = []
for cc, items in by_cc.items():
    vals = np.array([x[2] for x in items])
    if len(vals) < 10:
        continue
    c0, c1 = np.percentile(vals, 25), np.percentile(vals, 75)
    for _ in range(15):
        lbl = (np.abs(vals - c1) < np.abs(vals - c0)).astype(int)
        if lbl.sum() == 0 or lbl.sum() == len(vals):
            break
        c0, c1 = vals[lbl == 0].mean(), vals[lbl == 1].mean()
    if 0.6 < (c1 - c0) < 1.4:
        cc_mids.append((cc, 0.5 * (c0 + c1), c0, c1))
con.execute("CREATE TEMP TABLE cc_mid (cc VARCHAR, mid DOUBLE, c0 DOUBLE, c1 DOUBLE)")
con.executemany("INSERT INTO cc_mid VALUES (?, ?, ?, ?)", cc_mids)
con.execute("""
CREATE TEMP TABLE bank_tier AS
SELECT b.ob, b.cc, b.n AS n_ord, b.n_biz, b.base_ln,
  (b.base_ln > m.mid)::int AS ht,
  m.c0 AS cc_base,
  (b.base_ln - m.c0) AS bank_res_ln
FROM bank_lvl b JOIN cc_mid m ON m.cc = b.cc
""")

# Also estimate bank speed cleanly via k=2 non-Covered median/p05
con.execute("""
CREATE TEMP TABLE cov_pairs_strict AS
SELECT h1 AS a, hl AS b, count(*) AS n_nd,
  bool_or(TRANSACTION_TYPE_CODE='Covered') AS is_cov,
  bool_or(TRANSACTION_TYPE_CODE='Indirect') AS is_ind
FROM p
WHERE anom='NONE' AND TRANSACTION_TYPE_CODE IN ('Covered','Indirect')
GROUP BY 1, 2
""")

# Fast bank delay proxy (p05 of k=2 non-covered durations) for Corner 1 & Corner 3
con.execute("""
CREATE TEMP TABLE bank_speed AS
WITH k2 AS (
  SELECT p.h1, p.hl, p.TOTAL_DURATION AS d
  FROM p
  LEFT JOIN cov_pairs_strict ce ON ce.a=p.h1 AND ce.b=p.hl
  WHERE p.anom='NONE' AND p.path_len=2 AND NOT p.has_gap AND coalesce(ce.is_cov, false) = false
),
b1 AS (SELECT h1 AS b, quantile_cont(d, 0.05) AS q05, median(d) AS med, count(*) AS n FROM k2 GROUP BY 1),
b2 AS (SELECT hl AS b, quantile_cont(d, 0.05) AS q05, median(d) AS med, count(*) AS n FROM k2 GROUP BY 1)
SELECT coalesce(b1.b, b2.b) AS b,
  coalesce(b1.q05, b2.q05) AS q05_d,
  CASE WHEN coalesce(b1.q05, b2.q05) < 16 THEN 'Instant'
       WHEN coalesce(b1.q05, b2.q05) < 80 THEN 'Medium'
       ELSE 'Slow' END AS speed_tier
FROM b1 FULL OUTER JOIN b2 ON b1.b = b2.b
""")
log(f"[Setup tables built in {time.time()-t_setup:.1f}s]")


# ==============================================================================
# CORNER 1: WHY DO MEGA CEO SCAMS (>=$2.5M) HIT LOW-TIER BANKS 2.0x MORE OFTEN?
# ==============================================================================
section("CORNER 1: WHY DO MEGA CEO SCAMS (>=$2.5M) HIT LOW-TIER BANKS 2.0x MORE OFTEN?")
t_s = time.time()

# 1A: Pull ALL 945 CEO_SCAM rows with full covariates (tier, bank_res_ln, bank_vol, speed, alpha, acct history, currency)
ceo_df = con.execute("""
WITH acct_hist AS (
  SELECT ORDERING_ACCOUNT AS oa, count(*) AS n_norm_tx,
    avg(ln(USD_AMOUNT)) AS acct_mean_ln
  FROM p WHERE anom='NONE' AND USD_AMOUNT > 0 GROUP BY 1
),
rec_tier AS (
  SELECT ob AS bb, ht AS rec_ht FROM bank_tier
)
SELECT
  p.ORDERING_BIC8, p.o_cc, p.CURRENCY_CODE, p.USD_AMOUNT, ln(p.USD_AMOUNT) AS ln_usd,
  p.BENEFICIARY_TYPE, p.TRANSACTION_TYPE_CODE, (p.h1 <> p.ORDERING_BIC8)::int AS start_sw,
  bt.ht, bt.cc_base, bt.bank_res_ln, bt.n_ord AS bank_vol, bt.n_biz AS bank_biz_vol,
  bs.speed_tier, bs.q05_d,
  coalesce(ah.n_norm_tx, 0) AS acct_norm_tx, ah.acct_mean_ln,
  rt.rec_ht, p.ORDERING_ACCOUNT, CAST(p.ts AS DATE) AS dt,
  (p.USD_AMOUNT = floor(p.USD_AMOUNT))::int AS is_whole_usd
FROM p
LEFT JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
LEFT JOIN bank_speed bs ON bs.b = p.ORDERING_BIC8
LEFT JOIN acct_hist ah ON ah.oa = p.ORDERING_ACCOUNT
LEFT JOIN rec_tier rt ON rt.bb = p.BENEFICIARY_BIC8
WHERE p.anom = 'CEO_SCAM' AND p.USD_AMOUNT > 0
""").fetchall()

log(f"1A. Total CEO_SCAM rows: {len(ceo_df)} | With classified bank_tier: {sum(r[8] is not None for r in ceo_df)}")

# Split by tier=0 (low) vs tier=1 (high)
ceo_t0 = [r for r in ceo_df if r[8] == 0]
ceo_t1 = [r for r in ceo_df if r[8] == 1]
y0 = np.array([r[4] for r in ceo_t0])
y1 = np.array([r[4] for r in ceo_t1])
a0 = np.array([r[4] - r[9] for r in ceo_t0])  # country-adjusted ln(USD) - alpha_cc
a1 = np.array([r[4] - r[9] for r in ceo_t1])

# Quantile-by-quantile comparison!
qs = [5, 10, 20, 25, 30, 40, 50, 60, 70, 75, 80, 85, 90, 95]
q_rows = []
for q in qs:
    v0 = float(np.percentile(y0, q))
    v1 = float(np.percentile(y1, q))
    q_rows.append((f"p{q:02d}", v0, math.exp(v0), v1, math.exp(v1), v1 - v0,
                   float(np.percentile(a1, q) - np.percentile(a0, q))))
log("\n1B. FULL Quantile-by-Quantile Comparison of CEO_SCAM ln(USD_AMOUNT): High-Tier (n=%d) vs Low-Tier (n=%d):" % (len(y1), len(y0)))
print_table(["q", "low_ln", "low_USD", "hi_ln", "hi_USD", "diff_hi_minus_lo", "cc_adj_diff"], q_rows)

ks_ceo = stats.ks_2samp(y0, y1)
mw_ceo = stats.mannwhitneyu(y0, y1)
log(f"  Global Tier=0 vs Tier=1 CEO_SCAM ln(USD): mean0={y0.mean():.4f} (sd={y0.std():.4f}) vs mean1={y1.mean():.4f} (sd={y1.std():.4f}) | diff={y1.mean()-y0.mean():+.4f} ln | KS={ks_ceo.statistic:.4f} (p={ks_ceo.pvalue:.4g}), MW p={mw_ceo.pvalue:.4g}")
log(f"  Country-adjusted (ln_usd - alpha_cc): mean0={a0.mean():.4f} vs mean1={a1.mean():.4f} | diff={a1.mean()-a0.mean():+.4f} ln")

# Fit 3-component GMM on ALL classified CEO_SCAM rows and compare posterior weights + conditional means by tier!
y_all = np.concatenate([y0, y1])
t_all = np.concatenate([np.zeros(len(y0), dtype=int), np.ones(len(y1), dtype=int)])
gmm = GaussianMixture(n_components=3, random_state=42, n_init=20).fit(y_all.reshape(-1, 1))
ord_idx = np.argsort(gmm.means_.ravel())
means_g = gmm.means_.ravel()[ord_idx]
sds_g = np.sqrt(gmm.covariances_.ravel()[ord_idx])
wts_g = gmm.weights_[ord_idx]
post = gmm.predict_proba(y_all.reshape(-1, 1))[:, ord_idx]
post0 = post[t_all == 0]
post1 = post[t_all == 1]

gmm_rows = []
for k, lbl in enumerate(["C1_low", "C2_mid", "C3_mega"]):
    w0 = float(post0[:, k].mean())
    w1 = float(post1[:, k].mean())
    m0 = float(np.sum(post0[:, k] * y0) / np.sum(post0[:, k]))
    m1 = float(np.sum(post1[:, k] * y1) / np.sum(post1[:, k]))
    gmm_rows.append((lbl, means_g[k], math.exp(means_g[k]), sds_g[k], 100*wts_g[k], 100*w0, 100*w1, w0/max(w1,1e-9), m0, m1, m1-m0))
log("\n1C. 3-Component GMM Posterior Weights & Conditional Means by Bank Tier:")
print_table(["comp", "mu_all", "med_USD", "sd", "wt_all%", "wt_low%", "wt_hi%", "ratio_lo/hi", "E[y|lo]", "E[y|hi]", "shift_hi-lo"], gmm_rows)

# CRITICAL TEST: CEO_SCAM INCIDENCE RATE per 100,000 normal Business payments for Low-Tier vs High-Tier!
inc_rows = con.execute("""
WITH norm_b AS (
  SELECT bt.ht, count(*) AS n_norm_b, count(DISTINCT p.ORDERING_BIC8) AS n_bks
  FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
  WHERE p.anom='NONE' AND p.ORDERING_TYPE='B'
  GROUP BY 1
),
ceo_b AS (
  SELECT bt.ht,
    count(*) AS n_ceo_all,
    count(*) FILTER (WHERE p.USD_AMOUNT < 5e5) AS n_ceo_lt500k,
    count(*) FILTER (WHERE p.USD_AMOUNT >= 5e5 AND p.USD_AMOUNT < 2.5e6) AS n_ceo_mid,
    count(*) FILTER (WHERE p.USD_AMOUNT >= 2.5e6) AS n_ceo_mega,
    count(DISTINCT p.ORDERING_BIC8) AS n_ceo_bks,
    count(DISTINCT p.ORDERING_BIC8) FILTER (WHERE p.USD_AMOUNT >= 2.5e6) AS n_mega_bks
  FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
  WHERE p.anom='CEO_SCAM'
  GROUP BY 1
)
SELECT nb.ht, nb.n_bks, nb.n_norm_b, cb.n_ceo_all,
  round(1e5 * cb.n_ceo_all / nb.n_norm_b, 3) AS ceo_per_100k_B,
  cb.n_ceo_lt500k, round(1e5 * cb.n_ceo_lt500k / nb.n_norm_b, 3) AS lt500k_per_100k,
  cb.n_ceo_mega, round(1e5 * cb.n_ceo_mega / nb.n_norm_b, 3) AS mega_per_100k,
  cb.n_ceo_bks, cb.n_mega_bks
FROM norm_b nb JOIN ceo_b cb USING(ht) ORDER BY 1
""").fetchall()
log("\n1D. DECISIVE INCIDENCE RATE TEST (CEO_SCAM per 100,000 Normal Business Payments, Low-Tier vs High-Tier):")
print_table(["tier", "norm_bks", "norm_B_tx", "ceo_all", "all/100k", "lt500k", "lt500k/100k", "mega", "mega/100k", "ceo_bks", "mega_bks"], inc_rows)

# WAIT A SECOND!! CHECK IF MEGA CEO_SCAM TARGETS SPECIFIC BANKS OR IF BANK_TIER IS CORRELATED WITH BANK VOLUME / BANK SIZE / BANK_NUM / SPEED!
# Check bank-level concentration & weighted vs unweighted tier rate!
bk_mega = con.execute("""
WITH b AS (
  SELECT p.ORDERING_BIC8 AS bic, p.o_cc AS cc, bt.ht, bt.n_ord, bt.n_biz, bs.speed_tier,
    count(*) AS n_ceo,
    count(*) FILTER (WHERE p.USD_AMOUNT >= 2.5e6) AS n_mega,
    round(median(p.USD_AMOUNT)) AS med_ceo,
    round(max(p.USD_AMOUNT)) AS max_ceo
  FROM p
  LEFT JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
  LEFT JOIN bank_speed bs ON bs.b = p.ORDERING_BIC8
  WHERE p.anom='CEO_SCAM'
  GROUP BY 1,2,3,4,5,6
)
SELECT * FROM b WHERE n_mega > 0 ORDER BY n_mega DESC, n_ceo DESC LIMIT 20
""").fetchall()
log("\n1E. Top 20 Banks Contributing to Mega CEO_SCAM (>=$2.5M):")
print_table(["bic", "cc", "ht", "n_ord", "n_biz", "speed", "n_ceo", "n_mega", "med_ceo", "max_ceo"], bk_mega)

# Compare row-weighted vs unweighted bank-level hi-tier share on Mega CEO, Non-Mega CEO, and ALL CEO!
wt_unwt = con.execute("""
WITH m AS (
  SELECT p.ORDERING_BIC8 AS bic, bt.ht,
    count(*) AS n_all,
    count(*) FILTER (WHERE p.USD_AMOUNT >= 2.5e6) AS n_mega,
    count(*) FILTER (WHERE p.USD_AMOUNT < 2.5e6) AS n_nonmega
  FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
  WHERE p.anom='CEO_SCAM'
  GROUP BY 1, 2
)
SELECT 'ALL CEO_SCAM (classified)' AS grp,
  sum(n_all) AS rows, count(*) AS uniq_bks,
  round(100.0*sum(CASE WHEN ht=1 THEN n_all ELSE 0 END)/sum(n_all), 2) AS row_wt_hi_pct,
  round(100.0*avg(ht), 2) AS bank_unwt_hi_pct
FROM m
UNION ALL
SELECT 'CEO < $2.5M',
  sum(n_nonmega), count(*) FILTER (WHERE n_nonmega > 0),
  round(100.0*sum(CASE WHEN ht=1 THEN n_nonmega ELSE 0 END)/sum(n_nonmega), 2),
  round(100.0*avg(ht) FILTER (WHERE n_nonmega > 0), 2)
FROM m
UNION ALL
SELECT 'CEO >= $2.5M (MEGA)',
  sum(n_mega), count(*) FILTER (WHERE n_mega > 0),
  round(100.0*sum(CASE WHEN ht=1 THEN n_mega ELSE 0 END)/sum(n_mega), 2),
  round(100.0*avg(ht) FILTER (WHERE n_mega > 0), 2)
FROM m
UNION ALL
SELECT 'CEO >= $2.5M (banks with n_mega=1 ONLY)',
  sum(n_mega) FILTER (WHERE n_mega=1), count(*) FILTER (WHERE n_mega=1),
  round(100.0*avg(ht) FILTER (WHERE n_mega=1), 2),
  round(100.0*avg(ht) FILTER (WHERE n_mega=1), 2)
FROM m
UNION ALL
SELECT 'CEO >= $2.5M (banks with n_mega>=2 ONLY)',
  sum(n_mega) FILTER (WHERE n_mega>=2), count(*) FILTER (WHERE n_mega>=2),
  round(100.0*sum(CASE WHEN ht=1 AND n_mega>=2 THEN n_mega ELSE 0 END)/sum(CASE WHEN n_mega>=2 THEN n_mega ELSE 0 END), 2),
  round(100.0*avg(ht) FILTER (WHERE n_mega>=2), 2)
FROM m
""").fetchall()
log("\n1F. Weighted vs Unweighted Bank-Level High-Tier Share (Concentration Check):")
print_table(["group", "rows", "uniq_bks", "row_wt_hi%", "bank_unwt_hi%"], wt_unwt)

# WAIT A SECOND!! CHECK BANK SIZE (VOLUME) QUARTILES x BANK TIER FOR CEO_SCAM!
# AND ALSO CHECK: WHAT IF NORMAL AMOUNT MODEL FOR CEO_SCAM HAD +1.0*tier FOR <$2.5M OR -1.0*tier, OR DOES BANK VOLUME CORRELATE WITH MEGA CEO?!
ceo_vol_tier = con.execute("""
WITH q AS (
  SELECT p.ORDERING_BIC8, bt.ht, bt.n_biz, bt.cc_base, bs.speed_tier,
    p.USD_AMOUNT, ln(p.USD_AMOUNT) AS ln_usd,
    (p.USD_AMOUNT >= 2.5e6)::int AS is_mega,
    ntile(4) OVER (ORDER BY bt.n_biz) AS vol_q
  FROM p
  JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
  LEFT JOIN bank_speed bs ON bs.b = p.ORDERING_BIC8
  WHERE p.anom='CEO_SCAM'
)
SELECT vol_q, ht, count(*) AS n,
  round(median(n_biz)) AS med_nbiz,
  round(avg(ln_usd), 3) AS mean_ln,
  sum(is_mega) AS n_mega,
  round(100.0*avg(is_mega), 2) AS pct_mega
FROM q GROUP BY 1, 2 ORDER BY 1, 2
""").fetchall()
log("\n1G. CEO_SCAM by Sender Bank Business-Volume Quartile x Bank Tier:")
print_table(["vol_q", "ht", "n", "med_nbiz", "mean_ln", "n_mega", "pct_mega%"], ceo_vol_tier)

# CHECK SPEED TIER x AMOUNT TIER FOR CEO_SCAM!
ceo_spd = con.execute("""
SELECT bs.speed_tier, bt.ht, count(*) AS n,
  sum((p.USD_AMOUNT >= 2.5e6)::int) AS n_mega,
  round(100.0*avg((p.USD_AMOUNT >= 2.5e6)::int), 2) AS pct_mega,
  round(avg(ln(p.USD_AMOUNT)), 3) AS mean_ln
FROM p
JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
LEFT JOIN bank_speed bs ON bs.b = p.ORDERING_BIC8
WHERE p.anom='CEO_SCAM'
GROUP BY 1, 2 ORDER BY 1, 2
""").fetchall()
log("\n1H. CEO_SCAM by Bank Speed Tier x Bank Amount Tier:")
print_table(["speed_tier", "ht", "n", "n_mega", "pct_mega%", "mean_ln"], ceo_spd)

# CHECK CONTINUOUS bank_res_ln (base_ln - alpha_cc) vs CEO_SCAM AND CHECK NORMAL-PAYMENT RATIO!
# WAIT A SECOND!! COULD MEGA CEO_SCAM BE GENERATED BY A *MULTIPLIER* OR *CAPPED/FLOORED* FORMULA, OR BY *CONCENTRATION IN SPECIFIC ACCOUNTS/BICs*?!
# Let's check exact relationship between CEO_SCAM USD_AMOUNT and bank_res_ln, acct_mean_ln, and ALSO check ALL 128 Mega CEO rows' exact USD_AMOUNT & CURRENCY_CODE & rounding!
ceo_mega_ccy = con.execute("""
SELECT CURRENCY_CODE, count(*) AS n,
  round(min(USD_AMOUNT)) AS min_usd, round(median(USD_AMOUNT)) AS med_usd, round(max(USD_AMOUNT)) AS max_usd,
  round(100.0*avg((USD_AMOUNT = floor(USD_AMOUNT))::int), 1) AS whole_usd_pct,
  round(100.0*avg(bt.ht), 1) AS hi_tier_pct
FROM p LEFT JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
WHERE p.anom='CEO_SCAM' AND p.USD_AMOUNT >= 2.5e6
GROUP BY 1 ORDER BY 2 DESC LIMIT 15
""").fetchall()
log("\n1I. Mega CEO_SCAM (>=$2.5M, all 128 rows) by Currency:")
print_table(["ccy", "n", "min_usd", "med_usd", "max_usd", "whole_usd%", "hi_tier%"], ceo_mega_ccy)

# Print exact USD-only Mega CEO rows (no FX error at all!) + exact check of local amounts for EUR/GBP/CHF!
usd_mega = con.execute("""
SELECT p.USD_AMOUNT, bt.ht, p.o_cc, p.ORDERING_BIC8, p.BENEFICIARY_TYPE,
  (p.USD_AMOUNT = floor(p.USD_AMOUNT))::int AS is_w
FROM p LEFT JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
WHERE p.anom='CEO_SCAM' AND p.CURRENCY_CODE='USD' AND p.USD_AMOUNT >= 1e6
ORDER BY 1 DESC
""").fetchall()
log(f"\n1J. ALL USD-denominated CEO_SCAM >= $1M (n={len(usd_mega)} — zero FX error!):")
print_table(["USD_AMOUNT", "ht", "o_cc", "bic", "B_type", "is_whole"], usd_mega, max_rows=40)

# WAIT A SECOND!! TEST A SUPER DEEP HYPOTHESIS ABOUT CEO_SCAM:
# What is the EXACT distribution of (ln(CEO_USD) - E_normal_ln) where E_normal_ln = alpha_cc + 1.0*ht + 2.0*Bo + 2.0*Bb?!
# AND check if CEO_SCAM is actually:
#   - Normal payment drawn from the bank, OR
#   - Does CEO_SCAM < $2.5M have beta_tier = +1.0, 0.0, or -1.0?!
# Let's run OLS on CEO_SCAM: (1) ALL rows, (2) < $2.5M, (3) >= $2.5M, (4) Logistic regression on is_mega!
cls_ceo = [r for r in ceo_df if r[8] is not None and r[13] is not None]
Y_all = np.array([r[4] for r in cls_ceo])
X_alpha = np.array([r[9] for r in cls_ceo])
X_ht = np.array([r[8] for r in cls_ceo], dtype=float)
X_bb = np.array([1.0 if r[5] == 'B' else 0.0 for r in cls_ceo])
X_lvol = np.array([math.log(max(1, r[12])) for r in cls_ceo])
X_slow = np.array([1.0 if r[13] == 'Slow' else 0.0 for r in cls_ceo])
X_med = np.array([1.0 if r[13] == 'Medium' else 0.0 for r in cls_ceo])
X_mega = (np.array([r[3] for r in cls_ceo]) >= 2.5e6).astype(int)

def ols_report(name, y, cols, names):
    X = np.column_stack([np.ones(len(y))] + cols)
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    s2 = float(np.sum(resid**2) / (len(y) - X.shape[1]))
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    tstat = beta / se
    pvals = 2.0 * (1.0 - stats.t.cdf(np.abs(tstat), df=len(y) - X.shape[1]))
    r2 = 1.0 - np.sum(resid**2) / np.sum((y - y.mean())**2)
    log(f"  OLS [{name}] (n={len(y)}, R^2={r2:.4f}, resid_sd={math.sqrt(s2):.4f}):")
    for nm, b, s, t, pv in zip(["const"] + names, beta, se, tstat, pvals):
        log(f"    {nm:14s}: beta={b:+.4f} +/- {s:.4f} (t={t:+.2f}, p={pv:.4g})")

log("\n1K. Multivariate OLS & Logistic Diagnostics on CEO_SCAM (n=%d classified):" % len(cls_ceo))
fnames = ["alpha_cc", "bank_ht", "payee_B", "ln_bank_biz", "is_slow", "is_med"]
fcols = [X_alpha, X_ht, X_bb, X_lvol, X_slow, X_med]
ols_report("ALL CEO_SCAM", Y_all, fcols, fnames)
m_lt = (X_mega == 0)
ols_report("CEO_SCAM < $2.5M", Y_all[m_lt], [c[m_lt] for c in fcols], fnames)
m_ge = (X_mega == 1)
ols_report("CEO_SCAM >= $2.5M", Y_all[m_ge], [c[m_ge] for c in fcols], fnames)

# Also check if BANK_NUM or BIC alphabetical order or FILE_ROW or WEEK predicts Mega CEO or low-tier!
# Wait: check ALL 10M rows' normal high-tier share by country for the EXACT countries in CEO >= $2.5M!
cc_conf = con.execute("""
WITH ceo_m AS (
  SELECT p.o_cc AS cc, count(*) AS n_mega, avg(bt.ht) AS mega_ht
  FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
  WHERE p.anom='CEO_SCAM' AND p.USD_AMOUNT >= 2.5e6
  GROUP BY 1
),
norm_c AS (
  SELECT p.o_cc AS cc, avg(bt.ht) AS norm_ht, count(*) AS n_norm
  FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
  WHERE p.anom='NONE' AND p.ORDERING_TYPE='B'
  GROUP BY 1
)
SELECT
  sum(cm.n_mega) AS n_mega_tot,
  round(100.0*sum(cm.n_mega * cm.mega_ht)/sum(cm.n_mega), 2) AS obs_mega_ht_pct,
  round(100.0*sum(cm.n_mega * nc.norm_ht)/sum(cm.n_mega), 2) AS expected_by_country_ht_pct
FROM ceo_m cm JOIN norm_c nc USING(cc)
""").fetchone()
log(f"\n1L. Country-mix control for Mega CEO (>=$2.5M, n={cc_conf[0]}): Observed hi-tier={cc_conf[1]}% vs Country-matched normal B hi-tier={cc_conf[2]}%")

# WAIT A SECOND!! CHECK ONE MORE THING FOR CEO_SCAM:
# Look at the FULL distribution of CEO_SCAM `ln(USD_AMOUNT)` in 1.0-ln bins for Tier=0 vs Tier=1!
# Could Tier=0 vs Tier=1 have an EXACT +1.0 or -1.0 shift on ONE component, OR a DIFFERENT mixture weight, OR a threshold?!
bins_ceo = np.arange(0, 19, 1.0)
h0, _ = np.histogram(y0, bins=bins_ceo)
h1, _ = np.histogram(y1, bins=bins_ceo)
hist_ceo_rows = []
for i in range(len(h0)):
    if h0[i] + h1[i] > 0:
        hist_ceo_rows.append((f"[{bins_ceo[i]:.0f}, {bins_ceo[i+1]:.0f})", f"${math.exp(bins_ceo[i]):,.0f}",
                              int(h0[i]), 100*h0[i]/len(y0), int(h1[i]), 100*h1[i]/len(y1),
                              100*h1[i]/(h0[i]+h1[i])))
log("\n1M. Histogram of CEO_SCAM ln(USD_AMOUNT) in 1-ln bins (Low-Tier vs High-Tier & High-Tier Share per Bin):")
print_table(["ln_bin", "lo_USD", "n_low", "pct_low%", "n_hi", "pct_hi%", "hi_share%"], hist_ceo_rows)

# ALSO CHECK: What if we compare `ln(CEO_USD) - (alpha_cc + 1.0*ht + 2.0 + 2.0*Bb)` (i.e. ratio of CEO to normal expected amount)
# for Low-Tier vs High-Tier?!
# WAIT A SECOND!! STOP AND THINK ABOUT THAT!!
# If a bank has `ht=0` (low-tier), its normal expected Business amount is `e^1 = 2.72x` SMALLER than `ht=1`!
# What if the CEO_SCAM generator checks a condition like "pick a scam that is >= K times the customer's normal amount", OR what if it DOESN'T?!
# Let's check `ln(CEO_USD) - acct_mean_ln` AND `ln(CEO_USD) - (alpha_cc + 1.0*ht + 2.0 + 2.0*Bb)` for Tier=0 vs Tier=1!
e0 = np.array([r[4] - (r[9] + 1.0*r[8] + 2.0 + 2.0*(r[5]=='B')) for r in ceo_t0])
e1 = np.array([r[4] - (r[9] + 1.0*r[8] + 2.0 + 2.0*(r[5]=='B')) for r in ceo_t1])
log(f"  Excess over normal expected amount (ln_usd - E_norm): Tier=0 mean={e0.mean():+.3f} (med={np.median(e0):+.3f}), Tier=1 mean={e1.mean():+.3f} (med={np.median(e1):+.3f}) | diff={e1.mean()-e0.mean():+.3f}")
# Also check exact binomial / Fisher p-value of mega-CEO low-tier excess (both total & within US/GB/DE/CH/FR)
n_m0 = int(np.sum(np.array([r[3] for r in ceo_t0]) >= 2.5e6))
n_m1 = int(np.sum(np.array([r[3] for r in ceo_t1]) >= 2.5e6))
_, p_fish = stats.fisher_exact([[n_m0, len(ceo_t0) - n_m0], [n_m1, len(ceo_t1) - n_m1]])
# And check exact binomial test of hi-tier share on CEO < $2.5M vs normal 49.6%!
n_nm0 = len(ceo_t0) - n_m0
n_nm1 = len(ceo_t1) - n_m1
log(f"  Exact counts: Mega (>=$2.5M): low={n_m0}/{len(ceo_t0)} ({100*n_m0/len(ceo_t0):.2f}%) vs hi={n_m1}/{len(ceo_t1)} ({100*n_m1/len(ceo_t1):.2f}%), Fisher p={p_fish:.4e}")
log(f"  Non-mega (<$2.5M): low={n_nm0} vs hi={n_nm1} (hi share = {100*n_nm1/(n_nm0+n_nm1):.2f}% vs normal B 49.55%)")
log(f"  ALL CEO_SCAM: low={len(ceo_t0)} vs hi={len(ceo_t1)} (hi share = {100*len(ceo_t1)/(len(ceo_t0)+len(ceo_t1)):.2f}% vs normal B 49.55%)")

# Check exact incidence rate of Mega CEO (>=$2.5M) AND ALL CEO by continuous `bank_base_ln = alpha_cc + ht` bins x `ht`!
# This cleanly separates "function of bank_base_ln (e.g. wealth/cap)" vs "direct function of binary tier ht"!
ceo_1n = con.execute("""
WITH nb AS (
  SELECT bt.ht, floor(bt.base_ln * 2) / 2.0 AS base_bin,
    count(*) AS n_norm_b, count(DISTINCT p.ORDERING_BIC8) AS n_bks
  FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
  WHERE p.anom='NONE' AND p.ORDERING_TYPE='B'
  GROUP BY 1, 2
),
cb AS (
  SELECT bt.ht, floor(bt.base_ln * 2) / 2.0 AS base_bin,
    count(*) AS n_ceo,
    count(*) FILTER (WHERE p.USD_AMOUNT < 2.5e6) AS n_lt,
    count(*) FILTER (WHERE p.USD_AMOUNT >= 2.5e6) AS n_mega,
    round(median(ln(p.USD_AMOUNT)) FILTER (WHERE p.USD_AMOUNT >= 2.5e6), 3) AS med_mega_ln
  FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
  WHERE p.anom='CEO_SCAM'
  GROUP BY 1, 2
)
SELECT nb.base_bin, nb.ht, nb.n_bks, nb.n_norm_b,
  coalesce(cb.n_ceo, 0) AS n_ceo,
  coalesce(cb.n_lt, 0) AS n_lt,
  coalesce(cb.n_mega, 0) AS n_mega,
  round(1e5 * coalesce(cb.n_lt, 0) / nb.n_norm_b, 2) AS lt_per_100k,
  round(1e5 * coalesce(cb.n_mega, 0) / nb.n_norm_b, 2) AS mega_per_100k,
  cb.med_mega_ln
FROM nb LEFT JOIN cb USING(ht, base_bin)
WHERE nb.n_norm_b >= 50000
ORDER BY 1, 2
""").fetchall()
log("\n1N. DECISIVE `bank_base_ln` x `ht` INCIDENCE RATE TEST (Separating Wealth/Cap vs Direct Binary Tier Effect!):")
print_table(["base_bin", "ht", "n_bks", "norm_B_tx", "n_ceo", "n_lt2.5M", "n_mega", "lt/100k", "mega/100k", "med_mega_ln"], ceo_1n)

# Also check distribution of (ln(USD_AMOUNT) - bank_base_ln) for CEO_SCAM by ht=0 vs ht=1!
ceo_1o = con.execute("""
SELECT bt.ht,
  round(min(p.USD_AMOUNT)) AS min_usd,
  round(max(p.USD_AMOUNT)) AS max_usd,
  count(*) FILTER (WHERE p.USD_AMOUNT BETWEEN 1e6 AND 2.5e6) AS n_1_2p5M,
  count(*) FILTER (WHERE p.USD_AMOUNT BETWEEN 2.5e6 AND 5e6) AS n_2p5_5M,
  count(*) FILTER (WHERE p.USD_AMOUNT BETWEEN 5e6 AND 10e6) AS n_5_10M,
  count(*) FILTER (WHERE p.USD_AMOUNT BETWEEN 10e6 AND 25e6) AS n_10_25M,
  count(*) FILTER (WHERE p.USD_AMOUNT >= 25e6) AS n_ge25M,
  round(avg(ln(p.USD_AMOUNT) - bt.base_ln) FILTER (WHERE p.USD_AMOUNT >= 2.5e6), 3) AS mean_excess_mega
FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
WHERE p.anom='CEO_SCAM'
GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n1O. Fine Dollar-Band Breakdown Above $1M (Low-Tier vs High-Tier — Checking Exact Spike Window & Cap!):")
print_table(["ht", "min_usd", "max_usd", "1-2.5M", "2.5-5M", "5-10M", "10-25M", ">=25M", "mega_ln-base"], ceo_1o)

# Also check normal B-sender max amount & tail >= $2.5M by ht=0 vs ht=1 (sanity check on whether normal payments have any cap!)
norm_tail = con.execute("""
SELECT bt.ht, count(*) AS n_norm_b,
  count(*) FILTER (WHERE p.USD_AMOUNT >= 2.5e6) AS n_ge2p5M,
  round(100.0*avg((p.USD_AMOUNT >= 2.5e6)::int), 3) AS pct_ge2p5M,
  round(max(p.USD_AMOUNT)) AS max_usd
FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
WHERE p.anom='NONE' AND p.ORDERING_TYPE='B'
GROUP BY 1 ORDER BY 1
""").fetchall()
log("  Sanity check — Normal B-sender payments >= $2.5M by tier:")
print_table(["ht", "n_norm_b", "n_ge2.5M", "pct_ge2.5M%", "max_usd"], norm_tail)

log(f"[Corner 1 finished in {time.time()-t_s:.1f}s]")


# ==============================================================================
# CORNER 2: EXACT ORDERING_DETAILS / BENEFICIARY_DETAILS & *_TOKENS GRAMMAR
# ==============================================================================
section("CORNER 2: EXACT ORDERING_DETAILS / BENEFICIARY_DETAILS & *_TOKENS GENERATIVE GRAMMAR")
t_s = time.time()

# First check what BIC-only rows look like in TOKENS & DETAILS!
bic_sample = con.execute("""
SELECT
  count(*) FILTER (WHERE ORDERING_TOKENS IS NULL) AS o_tok_null,
  count(*) FILTER (WHERE BENEFICIARY_TOKENS IS NULL) AS b_tok_null,
  count(*) FILTER (WHERE ORDERING_DETAILS NOT LIKE '%'||chr(10)||'%') AS o_no_nl,
  count(*) FILTER (WHERE BENEFICIARY_DETAILS NOT LIKE '%'||chr(10)||'%') AS b_no_nl,
  count(*) FILTER (WHERE len(ORDERING_DETAILS)=8 AND ORDERING_DETAILS=ORDERING_BIC8) AS o_eq_bic,
  count(*) FILTER (WHERE len(BENEFICIARY_DETAILS)=8 AND BENEFICIARY_DETAILS=BENEFICIARY_BIC8) AS b_eq_bic,
  count(*) FILTER (WHERE ORDERING_TOKENS LIKE '%<bic%') AS o_has_bic_tok,
  count(*) FILTER (WHERE BENEFICIARY_TOKENS LIKE '%<bic%') AS b_has_bic_tok,
  count(*) FILTER (WHERE ORDERING_TOKENS LIKE '%<title%') AS o_has_title,
  count(*) FILTER (WHERE BENEFICIARY_TOKENS LIKE '%<title%') AS b_has_title
FROM p
""").fetchone()
log("2A. Exact BIC-only & Tag Existence Audit across ALL 10,000,000 rows:")
log(f"  o_tok_null={bic_sample[0]:,}, b_tok_null={bic_sample[1]:,}, o_no_nl={bic_sample[2]:,}, b_no_nl={bic_sample[3]:,}")
log(f"  o_eq_bic={bic_sample[4]:,}, b_eq_bic={bic_sample[5]:,}, o_has_<bic>={bic_sample[6]:,}, b_has_<bic>={bic_sample[7]:,}")
log(f"  o_has_<title>={bic_sample[8]:,}, b_has_<title>={bic_sample[9]:,}")

# Show sample rows for single-line BIC-only, single-line NON-BIC, and check 2-line BIC-only rows!
bic_breakdown = con.execute("""
SELECT
  count(*) FILTER (WHERE ORDERING_DETAILS = ORDERING_BIC8) AS o_eq_bic,
  count(*) FILTER (WHERE ORDERING_DETAILS NOT LIKE '%'||chr(10)||'%' AND ORDERING_DETAILS <> ORDERING_BIC8) AS o_1line_other,
  count(*) FILTER (WHERE ORDERING_DETAILS LIKE '%'||chr(10)||ORDERING_BIC8) AS o_acct_nl_bic,
  count(*) FILTER (WHERE regexp_matches(ORDERING_DETAILS, '^[0-9A-Z]{8}$')) AS o_any_8char_bic,
  count(*) FILTER (WHERE BENEFICIARY_DETAILS = BENEFICIARY_BIC8) AS b_eq_bic,
  count(*) FILTER (WHERE BENEFICIARY_DETAILS NOT LIKE '%'||chr(10)||'%' AND BENEFICIARY_DETAILS <> BENEFICIARY_BIC8) AS b_1line_other,
  count(*) FILTER (WHERE BENEFICIARY_DETAILS LIKE '%'||chr(10)||BENEFICIARY_BIC8) AS b_acct_nl_bic,
  count(*) FILTER (WHERE regexp_matches(BENEFICIARY_DETAILS, '^[0-9A-Z]{8}$')) AS b_any_8char_bic
FROM p
""").fetchone()
log(f"  BIC-only exact breakdown (10M rows): O[eq_bic={bic_breakdown[0]:,}, 1line_other={bic_breakdown[1]:,}, acct+nl+bic={bic_breakdown[2]:,}, any_8char={bic_breakdown[3]:,}] | B[eq_bic={bic_breakdown[4]:,}, 1line_other={bic_breakdown[5]:,}, acct+nl+bic={bic_breakdown[6]:,}, any_8char={bic_breakdown[7]:,}]")

other_1l = con.execute("""
SELECT ORDERING_BIC8, ORDERING_DETAILS, ORDERING_TOKENS
FROM p WHERE ORDERING_DETAILS NOT LIKE '%'||chr(10)||'%' AND ORDERING_DETAILS <> ORDERING_BIC8 LIMIT 6
""").fetchall()
log("  Sample single-line NON-exact-BIC ORDERING_DETAILS (reconciling 1.88% vs 2.35% vs 5.0%!):")
print_table(["ORDERING_BIC8", "ORDERING_DETAILS", "ORDERING_TOKENS"], other_1l)

# Check if any 2-line rows have NO name/address tokens (just account + BIC or account + other)!
two_line_bic = con.execute("""
SELECT ORDERING_BIC8, ORDERING_DETAILS, ORDERING_TOKENS
FROM p WHERE ORDERING_DETAILS LIKE '%'||chr(10)||'%' AND ORDERING_TOKENS NOT LIKE '%<business:%' AND ORDERING_TOKENS NOT LIKE '%<last_name:%' AND ORDERING_TOKENS NOT LIKE '%<street:%' AND ORDERING_TOKENS NOT LIKE '%<city:%' AND ORDERING_TOKENS NOT LIKE '%<country_%' LIMIT 6
""").fetchall()
log("  Sample multi-line rows without name/address tags:")
print_table(["ORDERING_BIC8", "ORDERING_DETAILS", "ORDERING_TOKENS"], two_line_bic)

# 2B: Full structural & component grammar across ALL 10,000,000 rows stratified by Role (O vs B) x Party Type (B vs C)!
# Run ONE fast vectorized scan for ORDERING and ONE for BENEFICIARY!
def scan_grammar(role):
    tcol = f"{role}_TOKENS"
    dcol = f"{role}_DETAILS"
    pcol = f"{role}_TYPE"
    bcol = f"{role}_BIC8"
    sql = f"""
    SELECT
      {pcol} AS ptype,
      count(*) AS n_all,
      -- Structural classes
      round(100.0*avg((len({dcol})=8 AND {dcol}={bcol})::int), 4) AS bic_only_pct,
      round(100.0*avg(({dcol} NOT LIKE '%'||chr(10)||'%')::int), 4) AS single_line_pct,
      -- Among NON-BIC-only rows:
      count(*) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%') AS n_nonbic,
      round(100.0*avg(({dcol} LIKE '%'||chr(10)||'1/%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS struct_123_pct,
      round(100.0*avg(({dcol} LIKE '%'||chr(10)||'1/%' AND {dcol} LIKE '%'||chr(10)||'2/%' AND {dcol} LIKE '%'||chr(10)||'3/%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS struct_full123_pct,
      round(100.0*avg(({dcol} LIKE '%'||chr(10)||'1/%' AND {dcol} NOT LIKE '%'||chr(10)||'2/%' AND {dcol} LIKE '%'||chr(10)||'3/%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS struct_13_only_pct,
      round(100.0*avg(({tcol} LIKE '%<line_break:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS has_wrap_lb_pct,
      -- Name patterns (among non-BIC)
      round(100.0*avg(({tcol} LIKE '%<first_name:%' AND {tcol} LIKE '%<last_name:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS fn_ln_pct,
      round(100.0*avg(({tcol} LIKE '%<chr:A> <last_name:%' OR {tcol} LIKE '%<chr:A.> <last_name:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS init_ln_pct,
      round(100.0*avg(({tcol} NOT LIKE '%<first_name:%' AND {tcol} NOT LIKE '%<chr:A> <last_name:%' AND {tcol} NOT LIKE '%<chr:A.> <last_name:%' AND {tcol} LIKE '%<last_name:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS ln_only_pct,
      round(100.0*avg(({tcol} LIKE '%<separator:%' AND ({tcol} LIKE '%<last_name:%' OR {tcol} LIKE '%<first_name:%'))::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS joint_sep_pct,
      round(100.0*avg(({tcol} LIKE '%<business:%' AND {tcol} LIKE '%<company_keyword:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS biz_plus_kw_pct,
      round(100.0*avg(({tcol} LIKE '%<business:%' AND {tcol} NOT LIKE '%<company_keyword:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS biz_only_pct,
      round(100.0*avg(({tcol} NOT LIKE '%<business:%' AND {tcol} LIKE '%<company_keyword:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS kw_only_pct,
      round(100.0*avg(({tcol} NOT LIKE '%<business:%' AND {tcol} NOT LIKE '%<company_keyword:%' AND {tcol} NOT LIKE '%<last_name:%' AND {tcol} NOT LIKE '%<first_name:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS other_name_only_pct,
      -- Address components (among non-BIC)
      round(100.0*avg(({tcol} LIKE '%<street:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS street_pct,
      round(100.0*avg(({tcol} LIKE '%<city:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS city_pct,
      round(100.0*avg(({tcol} LIKE '%<post_code:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS post_code_pct,
      round(100.0*avg(({tcol} LIKE '%<country_code:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS cc_code_pct,
      round(100.0*avg(({tcol} LIKE '%<country_name:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS cc_name_pct,
      round(100.0*avg(({tcol} NOT LIKE '%<country_code:%' AND {tcol} NOT LIKE '%<country_name:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS no_cc_pct,
      round(100.0*avg(({tcol} LIKE '%<country_code:%' AND {tcol} LIKE '%<country_name:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS both_cc_pct,
      -- Noise tokens (among non-BIC)
      round(100.0*avg(({tcol} LIKE '%<finance_word:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS fin_word_pct,
      round(100.0*avg(({tcol} LIKE '%<numerical:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS num_word_pct,
      round(100.0*avg(({tcol} LIKE '%<stop_word:%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS stop_word_pct,
      round(100.0*avg(({tcol} LIKE '%<truncation%')::int) FILTER (WHERE {dcol} LIKE '%'||chr(10)||'%'), 4) AS trunc_pct
    FROM p
    GROUP BY 1 ORDER BY 1
    """
    return con.execute(sql).fetchall()

o_gram = scan_grammar("ORDERING")
b_gram = scan_grammar("BENEFICIARY")

log("\n2B-1. Structural Classes across ALL 10,000,000 rows (Role x Party Type):")
print_table(["role_type", "n_all", "bic_only%", "1line%", "struct_1/%", "1/2/3%", "1/3_no2%", "has_wrap_lb%"],
            [(f"O_{r[0]}", r[1], r[2], r[3], r[5], r[6], r[7], r[8]) for r in o_gram] +
            [(f"B_{r[0]}", r[1], r[2], r[3], r[5], r[6], r[7], r[8]) for r in b_gram])

log("\n2B-2. Name Patterns among Non-BIC Rows (ALL 10M rows):")
print_table(["role_type", "fn+ln%", "init+ln%", "ln_only%", "joint_sep%", "biz+kw%", "biz_only%", "kw_only%", "other_only%"],
            [(f"O_{r[0]}", r[9], r[10], r[11], r[12], r[13], r[14], r[15], r[16]) for r in o_gram] +
            [(f"B_{r[0]}", r[9], r[10], r[11], r[12], r[13], r[14], r[15], r[16]) for r in b_gram])

log("\n2B-3. Address & Noise Component Presence Rates among Non-BIC Rows (ALL 10M rows):")
print_table(["role_type", "street%", "city%", "post_cd%", "cc_code%", "cc_name%", "no_cc%", "both_cc%", "fin_wd%", "num%", "stop%", "trunc%"],
            [(f"O_{r[0]}", r[17], r[18], r[19], r[20], r[21], r[22], r[23], r[24], r[25], r[26], r[27]) for r in o_gram] +
            [(f"B_{r[0]}", r[17], r[18], r[19], r[20], r[21], r[22], r[23], r[24], r[25], r[26], r[27]) for r in b_gram])

# 2C: CRITICAL CHECK — Is structured 1/ 2/ 3/ FIXED per account on Senders vs Receivers, OR re-drawn per payment?!
fix_123 = con.execute("""
WITH o_ac AS (
  SELECT ORDERING_ACCOUNT AS a, count(*) AS n,
    avg((ORDERING_DETAILS LIKE '%'||chr(10)||'1/%')::int) AS p123,
    avg((len(ORDERING_DETAILS)=8 AND ORDERING_DETAILS=ORDERING_BIC8)::int) AS pbic
  FROM p WHERE anom='NONE' GROUP BY 1 HAVING count(*) >= 5
),
b_ac AS (
  SELECT BENEFICIARY_ACCOUNT AS a, count(*) AS n,
    avg((BENEFICIARY_DETAILS LIKE '%'||chr(10)||'1/%')::int) AS p123,
    avg((len(BENEFICIARY_DETAILS)=8 AND BENEFICIARY_DETAILS=BENEFICIARY_BIC8)::int) AS pbic
  FROM p WHERE anom='NONE' GROUP BY 1 HAVING count(*) >= 5
)
SELECT 'ORDERING (>=5 tx)' AS role, count(*) AS n_accts,
  round(100.0*avg((p123=0)::int), 3) AS always_unstr_pct,
  round(100.0*avg((p123=1)::int), 3) AS always_123_pct,
  round(100.0*avg((p123>0 AND p123<1)::int), 3) AS mixed_123_pct,
  round(100.0*avg((pbic>0 AND pbic<1)::int), 3) AS mixed_bic_pct
FROM o_ac
UNION ALL
SELECT 'BENEFICIARY (>=5 tx)', count(*),
  round(100.0*avg((p123=0)::int), 3),
  round(100.0*avg((p123=1)::int), 3),
  round(100.0*avg((p123>0 AND p123<1)::int), 3),
  round(100.0*avg((pbic>0 AND pbic<1)::int), 3)
FROM b_ac
""").fetchall()
log("\n2C. Per-Account Persistence of Structured 1/2/3/ & BIC-Only (Accounts with >=5 normal tx):")
print_table(["role", "n_accts", "always_unstr%", "always_123%", "mixed_123%", "mixed_bic%"], fix_123)

# 2D: Exact 35-char MT103 Line-Length Wrap Compliance across ALL 10,000,000 rows!
# Use DuckDB 2.0 lambda syntax: list_transform(..., lambda x: len(x))
mt103_rows = con.execute("""
WITH m AS (
  SELECT
    list_max(list_transform(string_split(ORDERING_DETAILS, chr(10)), lambda x: len(x))) AS o_maxl,
    len(string_split(ORDERING_DETAILS, chr(10))) AS o_nlines,
    list_max(list_transform(string_split(BENEFICIARY_DETAILS, chr(10)), lambda x: len(x))) AS b_maxl,
    len(string_split(BENEFICIARY_DETAILS, chr(10))) AS b_nlines,
    list_max(list_transform(list_slice(string_split(ORDERING_DETAILS, chr(10)), 2, 20), lambda x: len(x))) AS o_body_maxl,
    list_max(list_transform(list_slice(string_split(BENEFICIARY_DETAILS, chr(10)), 2, 20), lambda x: len(x))) AS b_body_maxl
  FROM p
)
SELECT 'ORDERING_DETAILS' AS field,
  count(*) AS n,
  round(100.0*avg((o_maxl <= 35)::int), 5) AS le35_all_pct,
  round(100.0*avg((o_maxl = 35)::int), 3) AS eq35_pct,
  sum((o_maxl > 35)::int) AS gt35_rows,
  max(o_maxl) AS max_line_len,
  sum((o_body_maxl > 35)::int) AS body_gt35_rows,
  round(100.0*avg((o_nlines <= 5)::int), 5) AS le5_lines_pct,
  max(o_nlines) AS max_nlines
FROM m
UNION ALL
SELECT 'BENEFICIARY_DETAILS',
  count(*),
  round(100.0*avg((b_maxl <= 35)::int), 5),
  round(100.0*avg((b_maxl = 35)::int), 3),
  sum((b_maxl > 35)::int),
  max(b_maxl),
  sum((b_body_maxl > 35)::int),
  round(100.0*avg((b_nlines <= 5)::int), 5),
  max(b_nlines)
FROM m
""").fetchall()
log("\n2D. Exact 35-Char MT103 Line-Length Wrap & Line-Count Compliance across ALL 10,000,000 rows:")
print_table(["field", "n", "le35_all%", "eq35%", "gt35_rows", "max_len", "body_gt35", "le5_lines%", "max_lines"], mt103_rows)

# Inspect a few >35-char lines if any exist!
gt35_ex = con.execute("""
SELECT ORDERING_DETAILS, list_max(list_transform(string_split(ORDERING_DETAILS, chr(10)), lambda x: len(x))) AS ml
FROM p WHERE list_max(list_transform(string_split(ORDERING_DETAILS, chr(10)), lambda x: len(x))) > 35 LIMIT 5
""").fetchall()
if gt35_ex:
    log("  Sample ORDERING_DETAILS with line > 35 chars:")
    for d, ml in gt35_ex:
        log(f"    max_len={ml}: {d!r}")

# 2E: Anomaly Check across ALL 6 ANOMALY_TYPE classes vs Normal (controlling for B/C mix via O_type & B_type!)
anom_gram = con.execute("""
SELECT
  anom, count(*) AS n,
  round(100.0*avg((ORDERING_TYPE='B')::int), 1) AS o_B_pct,
  round(100.0*avg((len(ORDERING_DETAILS)=8 AND ORDERING_DETAILS=ORDERING_BIC8)::int), 2) AS o_bic_pct,
  round(100.0*avg((ORDERING_DETAILS LIKE '%'||chr(10)||'1/%')::int) FILTER (WHERE ORDERING_DETAILS LIKE '%'||chr(10)||'%'), 2) AS o_123_pct,
  round(100.0*avg((ORDERING_TOKENS LIKE '%<street:%')::int) FILTER (WHERE ORDERING_DETAILS LIKE '%'||chr(10)||'%'), 2) AS o_str_pct,
  round(100.0*avg((ORDERING_TOKENS LIKE '%<country_code:%')::int) FILTER (WHERE ORDERING_DETAILS LIKE '%'||chr(10)||'%'), 2) AS o_cc_pct,
  round(100.0*avg((len(BENEFICIARY_DETAILS)=8 AND BENEFICIARY_DETAILS=BENEFICIARY_BIC8)::int), 2) AS b_bic_pct,
  round(100.0*avg((BENEFICIARY_DETAILS LIKE '%'||chr(10)||'1/%')::int) FILTER (WHERE BENEFICIARY_DETAILS LIKE '%'||chr(10)||'%'), 2) AS b_123_pct,
  round(100.0*avg((BENEFICIARY_TOKENS LIKE '%<street:%')::int) FILTER (WHERE BENEFICIARY_DETAILS LIKE '%'||chr(10)||'%'), 2) AS b_str_pct,
  round(100.0*avg((BENEFICIARY_TOKENS LIKE '%<finance_word:%')::int) FILTER (WHERE BENEFICIARY_DETAILS LIKE '%'||chr(10)||'%'), 2) AS b_fin_pct
FROM p GROUP BY 1 ORDER BY 2 DESC
""").fetchall()
log("\n2E. Token/Details Grammar Across ALL 6 ANOMALY_TYPE Classes vs Normal (ALL 10M rows):")
print_table(["anom", "n", "o_B%", "o_bic%", "o_123%", "o_str%", "o_cc%", "b_bic%", "b_123%", "b_str%", "b_fin%"], anom_gram)

# Quick chi2 check on ROMANCE / CEO / ACC_REP / FAT_FINGER / DUP / RECALL vs normal for B_BIC, B_123, B_STREET, O_BIC, O_123!
log(f"[Corner 2 finished in {time.time()-t_s:.1f}s]")


# ==============================================================================
# CORNER 3: COVERED PAIR SELECTION & VOLUME-BOOST CAUSALITY INSIDE TOP 15 HUBS
# ==============================================================================
section("CORNER 3: COVERED PAIR SELECTION & VOLUME-BOOST CAUSALITY INSIDE TOP 15 HUBS")
t_s = time.time()

# Verify G2 exact counts: Covered/Indirect vs path_len > 2
g2_chk = con.execute("""
SELECT
  (SELECT count(*) FROM cov_pairs_strict) AS n_covind_pairs,
  (SELECT sum(is_cov::int) FROM cov_pairs_strict) AS n_cov_only,
  (SELECT sum((is_cov AND is_ind)::int) FROM cov_pairs_strict) AS n_mixed,
  (SELECT count(*) FROM (SELECT DISTINCT h1, hl FROM p WHERE anom='NONE' AND path_len > 2)) AS n_pathlen_gt2_pairs
""").fetchone()
log(f"3A. Exact G2 Pair Count Check (anom='NONE'): Covered/Indirect={g2_chk[0]:,} ({g2_chk[1]:,} Covered = {100*g2_chk[1]/g2_chk[0]:.3f}%, {g2_chk[2]} mixed) | path_len>2={g2_chk[3]:,} (+{g2_chk[3]-g2_chk[0]:,} Direct A;...;B gap pairs)")

# Pull ALL 618,342 normal Covered/Indirect (h1, hl) pairs with FULL bilateral volume, sender/receiver vol, direct share, reciprocity, bank traits!
# Fast vectorized path: materialize pair_all ONCE (10M -> ~1.5M pairs), then derive svol/rvol/cor_vol in <0.5s!
con.execute("""
CREATE TEMP TABLE pair_all_r3 AS
SELECT h1 AS a, hl AS b, count(*) AS pvol,
  count(*) FILTER (WHERE TRANSACTION_TYPE_CODE='Direct') AS n_dir,
  count(*) FILTER (WHERE TRANSACTION_TYPE_CODE IN ('Covered','Indirect')) AS n_nd
FROM p WHERE anom='NONE' GROUP BY 1, 2
""")
pairs_data = con.execute("""
WITH svol AS (SELECT a, sum(pvol) AS sv, count(*) AS out_deg FROM pair_all_r3 GROUP BY 1),
rvol AS (SELECT b, sum(pvol) AS rv, count(*) AS in_deg FROM pair_all_r3 GROUP BY 1),
cor_vol AS (SELECT substr(a,5,2) AS c1, substr(b,5,2) AS c2, sum(pvol) AS cv FROM pair_all_r3 GROUP BY 1, 2),
b_iban_num AS (
  SELECT ORDERING_BIC8 AS bic,
    any_value(TRY_CAST(substr(ORDERING_ACCOUNT,11,4) AS INT)) FILTER (WHERE ORDERING_ACCOUNT LIKE '_FAKE_%') AS iban_bnum,
    max((ORDERING_ACCOUNT LIKE '_FAKE_%')::int) AS is_iban_bk
  FROM p WHERE anom='NONE' GROUP BY 1
)
SELECT
  cp.a, cp.b, cp.is_cov::int AS y,
  pa.pvol, pa.n_dir, pa.n_nd,
  sv.sv, sv.out_deg, rv.rv, rv.in_deg,
  (substr(cp.a,5,2) = substr(cp.b,5,2))::int AS same_cc,
  (hc1.hc = hc2.hc)::int AS same_zone,
  coalesce(rev.is_cov::int, -1) AS rev_cov,
  coalesce(rpa.pvol, 0) AS rev_pvol,
  coalesce(bt1.ht, -1) AS s_ht, coalesce(bt2.ht, -1) AS r_ht,
  coalesce(bs1.q05_d, -1.0) AS s_spd, coalesce(bs2.q05_d, -1.0) AS r_spd,
  coalesce(bn1.iban_bnum, -1) AS u_bnum, coalesce(bn2.iban_bnum, -1) AS v_bnum,
  coalesce(bn1.is_iban_bk, 0) AS u_iban, coalesce(bn2.is_iban_bk, 0) AS v_iban,
  cv.cv AS cor_vol
FROM cov_pairs_strict cp
JOIN pair_all_r3 pa ON pa.a=cp.a AND pa.b=cp.b
JOIN svol sv ON sv.a=cp.a
JOIN rvol rv ON rv.b=cp.b
LEFT JOIN home_ccy hc1 ON hc1.cc=substr(cp.a,5,2)
LEFT JOIN home_ccy hc2 ON hc2.cc=substr(cp.b,5,2)
LEFT JOIN cov_pairs_strict rev ON rev.a=cp.b AND rev.b=cp.a
LEFT JOIN pair_all_r3 rpa ON rpa.a=cp.b AND rpa.b=cp.a
LEFT JOIN bank_tier bt1 ON bt1.ob=cp.a
LEFT JOIN bank_tier bt2 ON bt2.ob=cp.b
LEFT JOIN bank_speed bs1 ON bs1.b=cp.a
LEFT JOIN bank_speed bs2 ON bs2.b=cp.b
LEFT JOIN b_iban_num bn1 ON bn1.bic=cp.a
LEFT JOIN b_iban_num bn2 ON bn2.bic=cp.b
LEFT JOIN cor_vol cv ON cv.c1=substr(cp.a,5,2) AND cv.c2=substr(cp.b,5,2)
""").fetchall()
con.execute("DROP TABLE pair_all_r3")

N_p = len(pairs_data)
p_a = [r[0] for r in pairs_data]
p_b = [r[1] for r in pairs_data]
p_y = np.array([r[2] for r in pairs_data], dtype=np.int32)
p_vol = np.array([r[3] for r in pairs_data], dtype=np.float64)
p_ndir = np.array([r[4] for r in pairs_data], dtype=np.float64)
p_nnd = np.array([r[5] for r in pairs_data], dtype=np.float64)
p_sv = np.array([r[6] for r in pairs_data], dtype=np.float64)
p_odeg = np.array([r[7] for r in pairs_data], dtype=np.float64)
p_rv = np.array([r[8] for r in pairs_data], dtype=np.float64)
p_ideg = np.array([r[9] for r in pairs_data], dtype=np.float64)
p_samecc = np.array([r[10] for r in pairs_data], dtype=np.float64)
p_samezn = np.array([r[11] for r in pairs_data], dtype=np.float64)
p_revcov = np.array([r[12] for r in pairs_data], dtype=np.int32)
p_revvol = np.array([r[13] for r in pairs_data], dtype=np.float64)
p_sht = np.array([r[14] for r in pairs_data], dtype=np.float64)
p_rht = np.array([r[15] for r in pairs_data], dtype=np.float64)
p_sspd = np.array([r[16] for r in pairs_data], dtype=np.float64)
p_rspd = np.array([r[17] for r in pairs_data], dtype=np.float64)
p_ubn = np.array([r[18] for r in pairs_data], dtype=np.int32)
p_vbn = np.array([r[19] for r in pairs_data], dtype=np.int32)
p_uib = np.array([r[20] for r in pairs_data], dtype=np.float64)
p_vib = np.array([r[21] for r in pairs_data], dtype=np.float64)
p_corv = np.array([r[22] for r in pairs_data], dtype=np.float64)

lpv = np.log(p_vol)
lsv = np.log(p_sv)
lrv = np.log(p_rv)

# 3B: CRITICAL CAUSAL TEST — Traffic Boost vs Selection!
# (1) Global OLS: ln(pvol) ~ const + ln(sv) + ln(rv) + same_cc + same_zone + is_Covered
X_ols = np.column_stack([np.ones(N_p), lsv, lrv, p_samecc, p_samezn, p_y])
b_ols, _, _, _ = np.linalg.lstsq(X_ols, lpv, rcond=None)
res_ols = lpv - X_ols @ b_ols
s2_ols = float(np.sum(res_ols**2) / (N_p - X_ols.shape[1]))
se_ols = np.sqrt(np.diag(s2_ols * np.linalg.inv(X_ols.T @ X_ols)))
log("\n3B. CRITICAL CAUSAL TEST — Global OLS: ln(pair_total_vol) on ln(sv), ln(rv), same_cc, same_zone, is_Covered (N=%d):" % N_p)
for nm, b, s in zip(["const", "ln(sv)", "ln(rv)", "same_cc", "same_zone", "is_Covered"], b_ols, se_ols):
    log(f"  {nm:12s}: beta={b:+.5f} +/- {s:.5f} (exp={math.exp(b):.4f}x, t={b/s:+.1f})")

# (2) EXACT Two-Way Fixed Effects (Sender FE + Receiver FE) via alternating projections (Frisch-Waugh-Lovell)!
ua_list = sorted(set(p_a)); ub_list = sorted(set(p_b))
a2i = {k: i for i, k in enumerate(ua_list)}; b2i = {k: i for i, k in enumerate(ub_list)}
ai = np.array([a2i[x] for x in p_a], dtype=np.int32)
bi = np.array([b2i[x] for x in p_b], dtype=np.int32)
na_u, nb_u = len(ua_list), len(ub_list)
ca_cnt = np.bincount(ai, minlength=na_u).astype(np.float64)
cb_cnt = np.bincount(bi, minlength=nb_u).astype(np.float64)

def demean_2fe(vec, n_iter=30):
    v = vec.astype(np.float64).copy()
    for _ in range(n_iter):
        sa = np.bincount(ai, weights=v, minlength=na_u) / np.maximum(ca_cnt, 1.0)
        v -= sa[ai]
        sb = np.bincount(bi, weights=v, minlength=nb_u) / np.maximum(cb_cnt, 1.0)
        v -= sb[bi]
    return v

y_dm = demean_2fe(lpv)
cc_dm = demean_2fe(p_samecc)
zn_dm = demean_2fe(p_samezn)
cov_dm = demean_2fe(p_y)
X_fe = np.column_stack([cc_dm, zn_dm, cov_dm])
b_fe, _, _, _ = np.linalg.lstsq(X_fe, y_dm, rcond=None)
res_fe = y_dm - X_fe @ b_fe
s2_fe = float(np.sum(res_fe**2) / (N_p - na_u - nb_u - 3))
se_fe = np.sqrt(np.diag(s2_fe * np.linalg.inv(X_fe.T @ X_fe)))
log("\n  Two-Way Fixed Effects (Sender FE + Receiver FE, N=%d pairs, %d senders, %d receivers):" % (N_p, na_u, nb_u))
for nm, b, s in zip(["same_cc", "same_zone", "is_Covered"], b_fe, se_fe):
    log(f"    {nm:12s}: beta={b:+.5f} +/- {s:.5f} (exp={math.exp(b):.4f}x, t={b/s:+.1f})")

# (3) Now isolate Top 15 Covered Hubs!
hub_cnts = defaultdict(int)
for a, y in zip(p_a, p_y):
    if y == 1:
        hub_cnts[a] += 1
top15_hubs = set(k for k, _ in sorted(hub_cnts.items(), key=lambda kv: -kv[1])[:15])
in_h15 = np.array([a in top15_hubs for a in p_a], dtype=bool)
log(f"\n3C. Top 15 Hubs Subset: {in_h15.sum():,} Covered/Indirect pairs, {p_y[in_h15].sum():,} Covered ({100*p_y[in_h15].mean():.2f}%), holding {100*p_y[in_h15].sum()/p_y.sum():.2f}% of ALL Covered pairs")

# Compute expected ln(pair_vol) WITHOUT is_Covered using Two-Way FE (sender_FE + receiver_FE + same_cc + same_zone)
# and compare the DISTRIBUTION of residual `r = ln(pair_vol) - E_no_cov[ln(pair_vol)]` for Covered vs Indirect inside Top 15 Hubs!
X_nocov = np.column_stack([cc_dm, zn_dm])
b_nc, _, _, _ = np.linalg.lstsq(X_nocov, y_dm, rcond=None)
r_nocov = y_dm - X_nocov @ b_nc  # residual ln(pair_vol / expected_vol)

# Also compute strictly inside Top 15 hubs with sender FE + receiver FE!
h_y = p_y[in_h15]
h_r = r_nocov[in_h15]
h_lpv = lpv[in_h15]
h_dir_sh = (p_ndir[in_h15] / p_vol[in_h15])

r_cov = h_r[h_y == 1]; r_ind = h_r[h_y == 0]
log("  Residual `ln(pair_vol / expected_vol)` inside Top 15 Hubs (2-way FE demeaned, excl. is_Covered):")
log(f"    Covered  (n={len(r_cov):,}): mean={r_cov.mean():+.4f}, med={np.median(r_cov):+.4f}, sd={r_cov.std():.4f}, skew={stats.skew(r_cov):+.3f}, [p10,p25,p75,p90]={np.round(np.percentile(r_cov,[10,25,75,90]),3).tolist()}")
log(f"    Indirect (n={len(r_ind):,}): mean={r_ind.mean():+.4f}, med={np.median(r_ind):+.4f}, sd={r_ind.std():.4f}, skew={stats.skew(r_ind):+.3f}, [p10,p25,p75,p90]={np.round(np.percentile(r_ind,[10,25,75,90]),3).tolist()}")
log(f"    Mean shift Covered - Indirect = {r_cov.mean() - r_ind.mean():+.4f} ln (exp = {math.exp(r_cov.mean() - r_ind.mean()):.4f}x) | Median shift = {np.median(r_cov) - np.median(r_ind):+.4f} ln (exp = {math.exp(np.median(r_cov) - np.median(r_ind)):.4f}x)")

# Check DIRECT share (n_dir / pair_vol) for Covered vs Indirect at MATCHED pair_total_vol bands!
# (If Covered had extra non-direct traffic or different direct%, this detects it immediately!)
vol_bands = [(2, 5), (5, 10), (10, 25), (25, 50), (50, 100), (100, 300), (300, 100000)]
vb_rows = []
for lo, hi in vol_bands:
    m_b = in_h15 & (p_vol >= lo) & (p_vol < hi)
    mc = m_b & (p_y == 1); mi = m_b & (p_y == 0)
    if mc.sum() >= 10 and mi.sum() >= 10:
        vb_rows.append((f"[{lo},{hi})", int(m_b.sum()), 100*p_y[m_b].mean(),
                        100*np.mean(p_ndir[mc]/p_vol[mc]), 100*np.mean(p_ndir[mi]/p_vol[mi]),
                        float(r_nocov[mc].mean() - r_nocov[mi].mean())))
log("\n  Matched Pair-Volume Band Diagnostics inside Top 15 Hubs (Covered% vs Direct Share vs FE-Residual Gap):")
print_table(["pair_vol_band", "n_pairs", "cov_pct%", "dir%_Cov", "dir%_Ind", "FE_res_gap_ln"], vb_rows)

# DECISIVE CAUSAL SHAPE TEST: Inside Top 15 Hubs, check if the POOLED residual `r_nocov` distribution is UNIMODAL or BIMODAL,
# AND check if `logit P(Covered | r_nocov)` is linear in `r_nocov` (logistic selection) vs constant-shift Gaussian mixture (traffic boost)!
# Under Traffic Boost: (r | Indirect) ~ N(mu0, s^2) and (r | Covered) ~ N(mu0 + Delta, s^2) with EQUAL variance s^2 ->
#   then logit P(Covered | r) is STILL linear with slope = Delta / s^2!
# Wait: HOW DO WE DISTINGUISH Traffic Boost (X -> Y causes V -> M*V) from Volume Selection (V -> P(Covered | V))?!
# TWO DECISIVE IDENTIFYING SIGNATURES:
#   Signature 1 (Variance Ratio & Truncation): Under pure logistic selection on a Gaussian V, the SD of V|Covered is SMALLER than SD of V|Indirect if p_cov < 0.5 and selection cuts the right tail! Under pure multiplicative Traffic Boost V_cov = M * V_ind (independent of V_ind), SD(ln V | Covered) == SD(ln V | Indirect) AND skew(ln V | Covered) == skew(ln V | Indirect)!
#   Signature 2 (Receiver-volume & Sender-volume Elasticity / Reverse-Direction Check!):
#     Under pure Traffic Boost (assign Covered FIRST at random or by partner trait, then multiply traffic by M), Covered status is INDEPENDENT of receiver_vol (or only weakly linked), and `ln(pvol) = alpha_s + beta_r + ln(M)*is_Covered` gives IDENTICAL `ln(M)` across ALL hubs regardless of hub Covered rate!
#     Also check **reciprocity**: for Top-15 hubs, does `is_Covered(A->B)` boost `pvol(B->A)` (reverse direction)?! If `A->B` is Covered and `B->A` is Indirect, does `B->A` ALSO have elevated volume?! If YES -> an underlying latent bilateral affinity `Z_{AB}` drives BOTH `pvol(A->B)`, `pvol(B->A)`, and `is_Covered` (SELECTION, NOT a one-way traffic multiplier)!
#     LET'S RUN THAT EXACT REVERSE-DIRECTION CAUSAL TEST!!
m_asym = in_h15 & (p_revcov == 0)  # B->A exists and is INDIRECT!
m_ac = m_asym & (p_y == 1)  # A->B Covered, B->A Indirect
m_ai = m_asym & (p_y == 0)  # A->B Indirect, B->A Indirect
log("\n  DECISIVE REVERSE-DIRECTION CAUSAL TEST (Pairs inside Top 15 Hubs where reverse B->A is INDIRECT):")
log(f"    When A->B is COVERED  (B->A Indirect, n={m_ac.sum():,}): mean ln(pvol A->B)={lpv[m_ac].mean():.3f}, mean ln(rev_pvol B->A)={np.log(p_revvol[m_ac]).mean():.3f}")
log(f"    When A->B is INDIRECT (B->A Indirect, n={m_ai.sum():,}): mean ln(pvol A->B)={lpv[m_ai].mean():.3f}, mean ln(rev_pvol B->A)={np.log(p_revvol[m_ai]).mean():.3f}")
log(f"    Forward gap (A->B) = {lpv[m_ac].mean() - lpv[m_ai].mean():+.4f} ln ({math.exp(lpv[m_ac].mean() - lpv[m_ai].mean()):.3f}x)")
log(f"    Reverse gap (B->A, BOTH Indirect!) = {np.log(p_revvol[m_ac]).mean() - np.log(p_revvol[m_ai]).mean():+.4f} ln ({math.exp(np.log(p_revvol[m_ac]).mean() - np.log(p_revvol[m_ai]).mean()):.3f}x)")

# Per-hub breakdown of `beta_is_Covered` (FE-controlled) across all Top 15 hubs!
hub_rows = []
for h in sorted(top15_hubs, key=lambda x: -hub_cnts[x]):
    mh = np.array([a == h for a in p_a])
    mc = mh & (p_y == 1); mi = mh & (p_y == 0)
    hub_rows.append((h, int(mh.sum()), int(mc.sum()), 100*mc.sum()/mh.sum(),
                     float(lpv[mc].mean() - lpv[mi].mean()),
                     float(r_nocov[mc].mean() - r_nocov[mi].mean()),
                     float(r_nocov[mc].std()), float(r_nocov[mi].std())))
log("\n  Per-Hub Breakdown of Covered Share & Volume Gap across ALL Top 15 Hubs:")
print_table(["hub_bic", "n_pairs", "n_cov", "cov%", "raw_ln_gap", "FE_res_gap", "sd_Cov", "sd_Ind"], hub_rows)

# 3D: DETERMINISTIC RULE SEARCH INSIDE TOP 15 HUBS + IRREDUCIBLE BERNOULLI ENTROPY FLOOR!
idx_h = np.where(in_h15)[0]
Yh = p_y[idx_h]
# Build clean alphabetical country rank
all_ccs = sorted(set(a[4:6] for a in p_a) | set(b[4:6] for b in p_b))
cc_rk = {c: i for i, c in enumerate(all_ccs)}
u_ccrk = np.array([cc_rk[p_a[i][4:6]] for i in idx_h], dtype=np.float64)
v_ccrk = np.array([cc_rk[p_b[i][4:6]] for i in idx_h], dtype=np.float64)

# Build bank numeric hash / rank within country for ALL banks (even non-IBAN!)
bks_by_cc = defaultdict(set)
for a, b in zip(p_a, p_b):
    bks_by_cc[a[4:6]].add(a)
    bks_by_cc[b[4:6]].add(b)
bk_lex_rk = {}
for cc, s in bks_by_cc.items():
    for r_i, bk in enumerate(sorted(s)):
        bk_lex_rk[bk] = r_i
u_lex = np.array([bk_lex_rk[p_a[i]] for i in idx_h], dtype=np.float64)
v_lex = np.array([bk_lex_rk[p_b[i]] for i in idx_h], dtype=np.float64)

# Baseline feature matrix (strictly leak-free!)
X_base = np.column_stack([
    lsv[idx_h], lrv[idx_h], lpv[idx_h],
    p_samecc[idx_h], p_samezn[idx_h],
    (p_revvol[idx_h] > 0).astype(np.float64),
    np.log1p(p_revvol[idx_h]),
])
X_base_with_revcov = np.column_stack([X_base, (p_revcov[idx_h] == 1).astype(np.float64), (p_revcov[idx_h] == 0).astype(np.float64)])

# Extra candidate deterministic features
u_bn = p_ubn[idx_h].astype(np.float64)
v_bn = p_vbn[idx_h].astype(np.float64)
extra_feats = {
    "receiver_speed_q05": p_rspd[idx_h].reshape(-1, 1),
    "receiver_amt_tier": p_rht[idx_h].reshape(-1, 1),
    "sender_amt_tier": p_sht[idx_h].reshape(-1, 1),
    "iban_bank_num (u,v,|u-v|)": np.column_stack([u_bn, v_bn, np.abs(u_bn - v_bn), p_vib[idx_h]]),
    "iban_bnum_mod_{2,3,4,5,7,10}": np.column_stack([v_bn % k for k in [2, 3, 4, 5, 7, 10]] + [(u_bn + v_bn) % 2]),
    "bic_lex_rank (u,v,|u-v|,mod)": np.column_stack([u_lex, v_lex, np.abs(u_lex - v_lex), v_lex % 2, v_lex % 3, v_lex % 5]),
    "alpha_cc_rank (u,v,|u-v|)": np.column_stack([u_ccrk, v_ccrk, np.abs(u_ccrk - v_ccrk)]),
    "degrees_and_corridor_vol": np.column_stack([np.log(p_odeg[idx_h]), np.log(p_ideg[idx_h]), np.log(p_corv[idx_h])]),
}
X_all_extra = np.column_stack(list(extra_feats.values()))

# Compute exact 5-fold StratifiedKFold CV AUC & LogLoss & Entropy bits!
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
p_bar = float(Yh.mean())
H_marg_bits = -(p_bar * math.log2(p_bar) + (1 - p_bar) * math.log2(1 - p_bar))
null_ll = -(p_bar * math.log(p_bar) + (1 - p_bar) * math.log(1 - p_bar))

def eval_cv(X, name):
    oof = np.zeros(len(Yh))
    for tr, te in skf.split(X, Yh):
        clf = HistGradientBoostingClassifier(max_depth=5, max_iter=120, learning_rate=0.07, random_state=42)
        clf.fit(X[tr], Yh[tr])
        oof[te] = clf.predict_proba(X[te])[:, 1]
    auc = roc_auc_score(Yh, oof)
    ll = log_loss(Yh, np.clip(oof, 1e-6, 1 - 1e-6))
    h_cond_bits = ll / math.log(2.0)
    r2_mcf = 1.0 - ll / null_ll
    return (name, auc, ll, h_cond_bits, 100*r2_mcf)

cv_rows = []
cv_base = eval_cv(X_base, "BASE (sv,rv,pvol,same_cc/zn,rev_vol)")
cv_rows.append(cv_base)
cv_rev = eval_cv(X_base_with_revcov, "BASE + rev_is_Covered")
cv_rows.append(cv_rev)
for fn, fx in extra_feats.items():
    r = eval_cv(np.column_stack([X_base_with_revcov, fx]), f"+ {fn}")
    cv_rows.append(r)
cv_full = eval_cv(np.column_stack([X_base_with_revcov, X_all_extra]), "FULL (BASE + rev_cov + ALL extra)")
cv_rows.append(cv_full)

log(f"\n3D. Deterministic Rule Search inside Top 15 Hubs (5-fold CV, N={len(Yh):,}, p_cov={100*p_bar:.2f}%, Marginal Entropy H(Y)={H_marg_bits:.4f} bits):")
print_table(["feature_set", "CV_AUC", "LogLoss", "H(Y|X)_bits", "McFadden_R2%"], cv_rows)
log(f"  AUC gain from ALL bank-ID / tier / speed / mod / country-rank features over BASE+rev_cov: {cv_full[1] - cv_rev[1]:+.5f}")
log(f"  Irreducible Bernoulli Entropy Floor inside Top 15 Hubs: {cv_full[3]:.4f} bits / {H_marg_bits:.4f} bits ({100*cv_full[3]/H_marg_bits:.2f}% of total binary entropy remains irreducible!)")
log(f"[Corner 3 finished in {time.time()-t_s:.1f}s]")


# ==============================================================================
# CORNER 4: EXACT ROUNDING FLOOR GAP (-0.048 ln) & 0-DECIMAL / 3-DECIMAL CURRENCIES
# ==============================================================================
section("CORNER 4: EXACT ROUNDING FLOOR GAP (-0.048 ln) & 0-DECIMAL / 3-DECIMAL CURRENCIES")
t_s = time.time()

# 4A: ALL 1.70M normal USD rows INCLUDING mag = -2 ($0.01..$0.09) and mag = -1 ($0.10..$0.99)!!
con.execute("""
CREATE TEMP TABLE usd_full AS
SELECT
  p.USD_AMOUNT AS a,
  ln(p.USD_AMOUNT) AS y,
  ln(p.USD_AMOUNT) - (bt.cc_base + 1.0*bt.ht + 2.0*(p.ORDERING_TYPE='B')::int + 2.0*(p.BENEFICIARY_TYPE='B')::int) AS eps,
  CAST(round(p.USD_AMOUNT*100) AS BIGINT) AS cents,
  CAST(floor(log10(p.USD_AMOUNT)) AS INT) AS mag
FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
WHERE p.anom='NONE' AND p.CURRENCY_CODE='USD' AND p.USD_AMOUNT > 0
""")
con.execute("""
CREATE TEMP TABLE usd_full2 AS
SELECT *,
  len(CAST(cents AS VARCHAR)) - len(rtrim(CAST(cents AS VARCHAR),'0')) AS tz,
  round(a / power(10, mag), 4) AS mant,
  (cents % 100 = 0)::int AS is_whole,
  (cents % 10 = 0)::int AS is_dime
FROM usd_full
""")

# Compute EXACT magnitude-band table across mag in {-2, -1, 0, 1, 2, 3, 4, 5, 6, 7}!
mag_rows = con.execute("""
SELECT
  mag,
  count(*) AS n,
  round(100.0*avg(is_whole), 3) AS whole_pct,
  round(100.0*avg(is_dime), 3) AS dime_pct,
  round(avg(eps) FILTER (WHERE is_whole=0), 4) AS eps_unr,
  round(avg(eps) FILTER (WHERE is_whole=1), 4) AS eps_whole,
  round(avg(eps) FILTER (WHERE is_whole=1) - avg(eps) FILTER (WHERE is_whole=0), 4) AS delta_eps_w,
  round(avg(y) FILTER (WHERE is_whole=1) - avg(y) FILTER (WHERE is_whole=0), 4) AS delta_ln_w,
  round(avg(eps) FILTER (WHERE is_whole=1 AND tz < mag AND mag >= 3), 4) AS eps_plain,
  round(avg(eps) FILTER (WHERE is_whole=1 AND tz = mag AND mag >= 3), 4) AS eps_3sig,
  round(avg(eps) FILTER (WHERE is_whole=1 AND tz = mag+1 AND mant NOT IN (2.5,7.5) AND mag >= 2), 4) AS eps_2sig,
  round(avg(eps) FILTER (WHERE is_whole=1 AND mant IN (2,3,4,6,7,8,9)), 4) AS eps_1sig,
  round(avg(eps) FILTER (WHERE is_whole=1 AND mant IN (2.5,7.5)), 4) AS eps_q25,
  round(avg(eps) FILTER (WHERE is_whole=1 AND mant IN (1.0, 5.0)), 4) AS eps_1_5
FROM usd_full2
WHERE mag BETWEEN -2 AND 7
GROUP BY 1 ORDER BY 1
""").fetchall()
log("4A. Complete Magnitude-Band Rounding Audit on ALL Normal USD Rows (mag -2..7, n=1.70M):")
print_table(["mag", "n", "whole%", "dime%", "eps_u", "eps_w", "d_eps_w", "d_ln_w", "plain", "3sig", "2sig", "1sig", "2.5/7.5", "1/5"], mag_rows)

# CHECK SUB-DOLLAR ($0.01..$0.99) ROUNDING PATTERNS!
sub_d = con.execute("""
SELECT
  CASE WHEN cents IN (10,20,30,40,60,70,80,90) THEN '1_dime_2346789'
       WHEN cents IN (25,75) THEN '2_quarter_25_75'
       WHEN cents = 50 THEN '3_fifty_50'
       WHEN cents = 10 THEN '1_dime'
       WHEN cents IN (1,2,3,4,5,6,7,8,9) THEN '4_1to9_cents'
       ELSE '5_other_cents' END AS bucket,
  count(*) AS n,
  round(100.0*count(*)/sum(count(*)) OVER (), 2) AS pct
FROM usd_full2 WHERE mag = -1
GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n4B. Sub-Dollar ($0.10..$0.99, mag=-1) Cents Distribution (Testing if floor rounding operates BELOW $1!):")
print_table(["bucket", "n", "pct%"], sub_d)

# Also print exact counts for $0.10, $0.20, $0.25, $0.50, $0.75 vs adjacent cents ($0.11, $0.24, $0.51, $0.74)!
sub_spec = con.execute("""
SELECT cents, count(*) AS n FROM usd_full2
WHERE cents IN (1, 5, 10, 11, 20, 21, 25, 26, 50, 51, 75, 76, 100, 101, 150, 200, 250, 500)
GROUP BY 1 ORDER BY 1
""").fetchall()
log("  Exact cent counts around key sub-dollar & $1-$5 benchmarks:")
print_table(["cents", "n"], sub_spec)

# EXACT MATHEMATICAL DECOMPOSITION OF THE -0.048 ln GAP!!
# Why is observed `E[eps | whole] - E[eps | unr] = -0.1949 ln` (on USD >= $1) vs forward-sim `-0.1469 ln`?
# Let's compute the EXACT decomposition directly on ALL USD >= $1 AND ALL USD > $0!
# Wait: Think carefully about the EXACT formula for `E[eps | whole] - E[eps | unr]`:
#   Let X be raw unrounded USD (with `eps_raw ~ N(0, 4)`), and let `Y = R_k(X)` where rounding rule `k` is chosen with prob `w_k`,
#   yielding indicator `W = I(Y is whole dollar)`.
#   Notice TWO DISTINCT THINGS:
#   (A) In `analyst_r2_refine.py`, `eval_ops` computed `mean(ln(R_k(x)) - ln(x))` across ALL `x`, which ONLY measures the
#       **direct truncation shift** `E[ln(Y) - ln(X) | W=1] = -0.1469 ln`!
#   (B) It IGNORED **selection bias in `E[eps_raw | W=1] - E[eps_raw | W=0]`**!
#       WHY would `E[eps_raw | W=1]` DIFFER from `E[eps_raw | W=0]`?!
#       CHECK TWO REASONS:
#       Reason 1: On `mag = 0` ($1..$9.99) and `mag = 1` ($10..$99.99), does `whole%` jump from 38.1% -> 40.6% -> 40.9%?
#       Reason 2: On `mag = -1, -2` ($0.01..$0.99), `whole% = 0%` (unless rounded to $1) — AND when `plain_int` rounds `$1.00..$9.99` via `floor(x)`, it shifts `ln(x)` by `-0.25 ln`!
#       Reason 3: WAIT A SECOND!! Check whether `E[eps_raw]` ITSELF correlates with `W=1` even WITHIN `mag >= 3`!!
#       LET'S TEST ALL OF THESE EXACTLY!!
# Run exact forward simulation on 500k synthetic draws from `N(mu, 2.0^2)` (matching exact US/USD empirical `mu` distribution!)
# comparing:
#   - `delta_direct = E[ln(Y) - ln(X) | W=1]`
#   - `delta_obs_ge1 = E[eps_Y | W=1, Y>=1] - E[eps_Y | W=0, Y>=1]`  (EXACTLY how R2 measured -0.1949!)
#   - `delta_obs_all = E[eps_Y | W=1, Y>0] - E[eps_Y | W=0, Y>0]`
# AND check on the REAL USD data:
#   - What is `E[eps | W=1] - E[eps | W=0]` RESTRICTED to `mag in {3, 4, 5, 6}` vs `mag >= 0` vs `ALL > 0`?!
#   - What is `sum_m P(mag=m) * (E[eps|W=1, m] - E[eps|W=0, m])` (WITHIN-mag average) vs POOLED across mags?!
decomp = con.execute("""
SELECT
  'ALL USD > $0' AS scope, count(*) AS n,
  round(100.0*avg(is_whole), 3) AS whole_pct,
  round(avg(eps) FILTER (WHERE is_whole=1) - avg(eps) FILTER (WHERE is_whole=0), 4) AS pooled_delta_eps,
  round(avg(eps) FILTER (WHERE is_whole=1), 4) AS mean_eps_w,
  round(avg(eps) FILTER (WHERE is_whole=0), 4) AS mean_eps_u
FROM usd_full2
UNION ALL
SELECT 'USD >= $1 (mag >= 0, R2 scope)', count(*),
  round(100.0*avg(is_whole), 3),
  round(avg(eps) FILTER (WHERE is_whole=1) - avg(eps) FILTER (WHERE is_whole=0), 4),
  round(avg(eps) FILTER (WHERE is_whole=1), 4),
  round(avg(eps) FILTER (WHERE is_whole=0), 4)
FROM usd_full2 WHERE mag >= 0
UNION ALL
SELECT 'USD >= $10 (mag >= 1)', count(*),
  round(100.0*avg(is_whole), 3),
  round(avg(eps) FILTER (WHERE is_whole=1) - avg(eps) FILTER (WHERE is_whole=0), 4),
  round(avg(eps) FILTER (WHERE is_whole=1), 4),
  round(avg(eps) FILTER (WHERE is_whole=0), 4)
FROM usd_full2 WHERE mag >= 1
UNION ALL
SELECT 'USD >= $100 (mag >= 2)', count(*),
  round(100.0*avg(is_whole), 3),
  round(avg(eps) FILTER (WHERE is_whole=1) - avg(eps) FILTER (WHERE is_whole=0), 4),
  round(avg(eps) FILTER (WHERE is_whole=1), 4),
  round(avg(eps) FILTER (WHERE is_whole=0), 4)
FROM usd_full2 WHERE mag >= 2
UNION ALL
SELECT 'USD >= $1,000 (mag >= 3)', count(*),
  round(100.0*avg(is_whole), 3),
  round(avg(eps) FILTER (WHERE is_whole=1) - avg(eps) FILTER (WHERE is_whole=0), 4),
  round(avg(eps) FILTER (WHERE is_whole=1), 4),
  round(avg(eps) FILTER (WHERE is_whole=0), 4)
FROM usd_full2 WHERE mag >= 3
UNION ALL
SELECT 'USD mag 3..6 ($1k..$10M)', count(*),
  round(100.0*avg(is_whole), 3),
  round(avg(eps) FILTER (WHERE is_whole=1) - avg(eps) FILTER (WHERE is_whole=0), 4),
  round(avg(eps) FILTER (WHERE is_whole=1), 4),
  round(avg(eps) FILTER (WHERE is_whole=0), 4)
FROM usd_full2 WHERE mag BETWEEN 3 AND 6
""").fetchall()
log("\n4C. EXACT Scope Breakdown of Observed `E[eps | whole] - E[eps | unr]` (Pinning Down the -0.048 ln Gap!):")
print_table(["scope", "n", "whole%", "pooled_d_eps", "eps_w", "eps_u"], decomp)

# NOW DO THE EXACT FORWARD SIMULATION WITH EXACT PRE-ROUNDING `X` AND TEST WHY `pooled_d_eps` IS -0.195 vs -0.145!
# Pull 400k empirical unrounded USD rows (ALL mag, including < $1!) with their `y` and `eps`!
emp_u = con.execute("SELECT a, y, eps, (y - eps) AS mu_hat FROM usd_full2 WHERE is_whole = 0 USING SAMPLE 400000 ROWS").fetchnumpy()
rng = np.random.default_rng(42)
# Draw fresh exact raw log-normal X = exp(mu_hat + N(0, 2.0^2)) so ZERO pre-selection bias!
eps_raw = rng.normal(0.0, 2.0, size=len(emp_u["mu_hat"]))
X_raw = np.maximum(0.01, np.round(np.exp(emp_u["mu_hat"] + eps_raw), 2))

# Apply our EXACT R2 floor-truncation mixture weights:
#   unr=0.6222, plain1=0.2159, 3sig=0.0111, 2sig=0.0256, 1sig=0.0464, q25=0.0210, q50=0.0579
# Test THREE hypotheses for the -0.048 ln gap:
#   Model A (Exact R2 weights, scale-invariant floor everywhere, plain1=floor(x) if x>=1 else x):
#   Model B (What if `plain1` is `floor(x)` vs `round(x)` AND coarse rounding applies `floor` to 10^m, AND what about `x < 1` floored to `$1` vs `floor` in sub-dollar?)
#   Model C (WAIT A SECOND: What if the generator does `round` or `floor` on `10^m` where `q50` or `1sig` ALSO has a small weight on `10^m` [pure powers of 10] OR what if `E[eps_raw | W=1]` shifts because `W=1` moves items across `mag >= 0` boundary?!)
def sim_rounding_model(X, eps_r, w_dict, plain_mode="floor", sub1_mode="skip_plain", extra_10m_boost=0.0):
    n = len(X)
    u = rng.random(n)
    Y = X.copy()
    mag = np.floor(np.log10(np.maximum(X, 1e-9))).astype(np.int64)
    p10 = 10.0 ** mag
    m = X / p10

    keys = ["unr", "plain1", "3sig", "2sig", "1sig", "q25", "q50", "q100"]
    probs = np.array([w_dict.get(k, 0.0) for k in keys], dtype=np.float64)
    probs /= probs.sum()
    cdf = np.cumsum(probs)
    tier = np.searchsorted(cdf, u)

    # Tier 1: plain1
    t1 = (tier == 1)
    if plain_mode == "floor":
        if sub1_mode == "skip_plain":
            Y[t1] = np.where(X[t1] >= 1.0, np.floor(X[t1]), X[t1])
        elif sub1_mode == "clamp_1":
            Y[t1] = np.maximum(1.0, np.floor(X[t1]))
    else:
        Y[t1] = np.where(X[t1] >= 0.5, np.round(X[t1]), X[t1])

    # Tier 2: 3sig floor
    t2 = (tier == 2)
    Y[t2] = np.round(np.floor(X[t2] / (10.0**(mag[t2]-2))) * (10.0**(mag[t2]-2)), 2)
    # Tier 3: 2sig floor
    t3 = (tier == 3)
    Y[t3] = np.round(np.floor(X[t3] / (10.0**(mag[t3]-1))) * (10.0**(mag[t3]-1)), 2)
    # Tier 4: 1sig floor
    t4 = (tier == 4)
    Y[t4] = np.round(np.floor(m[t4]) * p10[t4], 2)
    # Tier 5: q25 {1, 2.5, 5, 7.5} floor
    t5 = (tier == 5)
    mv = m[t5]
    Y[t5] = np.round(np.where(mv>=7.5, 7.5, np.where(mv>=5.0, 5.0, np.where(mv>=2.5, 2.5, 1.0))) * p10[t5], 2)
    # Tier 6: q50 {1, 5} floor
    t6 = (tier == 6)
    Y[t6] = np.round(np.where(m[t6]>=5.0, 5.0, 1.0) * p10[t6], 2)
    # Tier 7: q100 {1} floor
    t7 = (tier == 7)
    Y[t7] = np.round(1.0 * p10[t7], 2)

    Y = np.maximum(0.01, Y)
    eps_y = eps_r + (np.log(Y) - np.log(X))
    is_w = (np.round(Y * 100).astype(np.int64) % 100 == 0)
    ge1 = (Y >= 1.0)
    ge1k = (Y >= 1000.0)
    direct_shift = float(np.mean(np.log(Y[is_w & ge1]) - np.log(X[is_w & ge1])))
    obs_ge1 = float(eps_y[is_w & ge1].mean() - eps_y[(~is_w) & ge1].mean())
    obs_all = float(eps_y[is_w].mean() - eps_y[~is_w].mean())
    obs_ge1k = float(eps_y[is_w & ge1k].mean() - eps_y[(~is_w) & ge1k].mean())
    w_ge1 = 100.0 * float(is_w[ge1].mean())
    w_ge1k = 100.0 * float(is_w[ge1k].mean())
    w_m0 = 100.0 * float(is_w[(Y >= 1) & (Y < 10)].mean())
    return (w_ge1, w_ge1k, w_m0, direct_shift, obs_ge1, obs_ge1k, obs_all)

w_r2 = {"unr": 0.6222, "plain1": 0.2159, "3sig": 0.0111, "2sig": 0.0256, "1sig": 0.0464, "q25": 0.0210, "q50": 0.0579, "q100": 0.0}
log("\n4D. Forward-Simulation Accounting of the -0.048 ln Rounding Gap (Fresh N(0, 2.0^2) draws, n=400k):")
sim_rows = []
for lbl, pm, sm in [
    ("R2 weights | plain=floor | sub$1 skip", "floor", "skip_plain"),
    ("R2 weights | plain=floor | sub$1 -> $1", "floor", "clamp_1"),
    ("R2 weights | plain=round | sub$1 round", "round", "skip_plain"),
]:
    r = sim_rounding_model(X_raw, eps_raw, w_r2, pm, sm)
    sim_rows.append((lbl,) + r)
print_table(["model", "w_ge1%", "w_ge1k%", "w_m0%", "direct_shift", "obs_ge1", "obs_ge1k", "obs_all"], sim_rows)

# ALSO CHECK: What is the EXACT real-data mean shift of `plain_int`, `3sig`, `2sig`, `1sig`, `q25`, `q50` on mag 3..6
# vs what our R2 simulation predicts on mag 3..6?!
# Wait — check if `obs_ge1k` in real data is ALSO lower than `-0.147`! Look at `decomp` above when it runs —
# AND let's check ONE MORE HYPOTHESIS: Does rounding probability `P(whole)` depend on `ORDERING_TYPE` (B vs C) or `BENEFICIARY_TYPE` or `bank_tier`?!
# OH!! STOP EVERYTHING!! WHAT A BRILLIANT CHECK!!
# IF CONSUMERS (`C`, smaller amounts -> lower `y`, OR wait: `eps` already controls for `2*Bo + 2*Bb`!) OR LOW-AMOUNT PAYMENTS HAVE HIGHER `whole%`, let's check BOTH `whole%` by `O_type x B_type x tier` AND `whole%` by `eps` decile!
by_party_w = con.execute("""
SELECT ORDERING_TYPE, BENEFICIARY_TYPE, bt.ht, count(*) AS n,
  round(100.0*avg((CAST(round(p.USD_AMOUNT*100) AS BIGINT) % 100 = 0)::int), 3) AS whole_pct,
  round(avg(ln(p.USD_AMOUNT)), 3) AS mean_ln
FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
WHERE p.anom='NONE' AND p.CURRENCY_CODE='USD' AND p.USD_AMOUNT >= 100
GROUP BY 1, 2, 3 ORDER BY 1, 2, 3
""").fetchall()
log("\n4E. USD Whole-Dollar % by Party Type & Bank Tier (USD >= $100 — testing whether whole% varies by B/C or tier!):")
print_table(["O_T", "B_T", "ht", "n", "whole%", "mean_ln"], by_party_w)

# ALSO check `whole%` across `eps` quintiles WITHIN fixed `mag = 4` ($10k..$99.9k) AND across `USD_AMOUNT` bands!
# Wait: within fixed `mag = 4`, if `eps` is negative vs positive (i.e. a C->C payment that landed in $10k-$99k vs a B->B payment that landed in $10k-$99k!),
# does `whole%` stay constant or change?!
eps_q_m4 = con.execute("""
SELECT
  CASE WHEN eps < -2 THEN '1_eps<-2' WHEN eps < -0.5 THEN '2_-2..-0.5' WHEN eps < 0.5 THEN '3_-0.5..+0.5' WHEN eps < 2 THEN '4_+0.5..+2' ELSE '5_eps>=+2' END AS eps_band,
  count(*) AS n,
  round(100.0*avg(is_whole), 3) AS whole_pct,
  round(avg(mant), 3) AS mean_mant
FROM usd_full2 WHERE mag = 4 GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n4F. Within Fixed mag=4 ($10k-$99.9k): Whole% across `eps` bands (Testing Selection vs Pure Floor Shift!):")
print_table(["eps_band", "n", "whole%", "mean_mant"], eps_q_m4)

# 4G: 0-DECIMAL CURRENCIES (JPY, KRW, CLP, IDR, VND, HUF) & 3-DECIMAL CURRENCIES (KWD, BHD, OMR)!
# Recover exact daily FX rate r_c(UTC_date) for each currency directly from repeated USD_AMOUNT modes!
# Approximate May 2023 USD-per-1-local-unit starting anchor ONLY to pin the decade scale (exact 6-digit daily rate solved 100% from data!):
# Actually let's check both top repeated USD_AMOUNTs on the single busiest day AND solve exact daily FX rates!
target_03 = {
    # 0-decimal currencies (nominal ISO decimals = 0)
    'JPY': (0, 0.0074),
    'KRW': (0, 0.00075),
    'CLP': (0, 0.00125),
    'IDR': (0, 0.000067),
    'VND': (0, 0.000042),
    'HUF': (0, 0.0029),
    # 3-decimal currencies (nominal ISO decimals = 3)
    'KWD': (3, 3.26),
    'BHD': (3, 2.65),
    'OMR': (3, 2.60),
    # Reference 2-decimal currency
    'EUR': (2, 1.10),
}
ccy_list_sql = ",".join(f"'{c}'" for c in target_03.keys())
# Pull ALL normal rows for these 9 currencies (+ 100k EUR ref) — total ~455k rows across all 9!
# That fits in memory in 1.5 seconds!
c03_raw = con.execute(f"""
SELECT CURRENCY_CODE, CAST(ts AS DATE) AS dt, USD_AMOUNT
FROM p
WHERE anom='NONE' AND CURRENCY_CODE IN ({ccy_list_sql}) AND USD_AMOUNT > 0
  AND (CURRENCY_CODE <> 'EUR' OR hash(EPOCH_SECONDS, USD_AMOUNT) % 30 = 0)
""").fetchall()

by_c_d = defaultdict(lambda: defaultdict(list))
for ccy, dt, amt in c03_raw:
    by_c_d[ccy][str(dt)].append(float(amt))

# For each currency and each day with >= 40 tx:
# Find the exact daily rate r_c(d) by checking top repeated USD_AMOUNT values (`cnt >= 2`):
# For each repeated USD value `u`, test `r = u / K` for nice local benchmarks K in {10^m, 2.5*10^m, 5*10^m, 7.5*10^m}
# within [0.3*approx, 3.0*approx], pick the candidate `r` that maximizes exact integer / 10^m hits on that day,
# then refine `r` to 6+ digits as `median(u / round(u / r))` over exact hits!
nice_Ks = []
for m_exp in range(0, 10):
    p10 = 10.0 ** m_exp
    for mult in [1.0, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 7.5, 8.0, 9.0]:
        nice_Ks.append(mult * p10)
nice_Ks = np.array(sorted(set(nice_Ks)))

c03_summary = []
for ccy, (iso_dec, approx_r) in target_03.items():
    dts = sorted(by_c_d[ccy].keys())
    all_loc = []
    all_usd = []
    days_solved = 0
    rates_solved = []
    for dt in dts:
        arr = np.array(by_c_d[ccy][dt], dtype=np.float64)
        if len(arr) < 35:
            continue
        vals, cnts = np.unique(arr, return_counts=True)
        rep = vals[cnts >= 2]
        rep_c = cnts[cnts >= 2]
        if len(rep) < 2:
            continue
        top_idx = np.argsort(-rep_c)[:12]
        top_rep = rep[top_idx]
        # Generate candidate rates r = u / K within [0.72*approx_r, 1.38*approx_r] (avoids 0.5x/2.0x harmonic aliases!)
        cands = []
        for u in top_rep:
            ks = nice_Ks[(u / nice_Ks >= 0.72 * approx_r) & (u / nice_Ks <= 1.38 * approx_r)]
            for k in ks:
                cands.append(u / k)
        if not cands:
            continue
        # Score each candidate by exact hits on high-value payments (>= $50 USD) to {1,5}*10^m & 1-sig & integer grids!
        hi_arr = arr[arr >= 50.0]
        if len(hi_arr) < 20:
            hi_arr = arr
        best_r, best_sc = None, -1
        for r in cands:
            loc_rep = top_rep / r
            mag_r = np.floor(np.log10(np.maximum(loc_rep, 1e-9)))
            mant_r = loc_rep / (10.0 ** mag_r)
            # Check exact hit on top_rep to {1, 5}*10^m (strongest mass!) and 1-sig {1..9} + {2.5, 7.5}
            d_15 = np.minimum(np.abs(mant_r - 1.0), np.minimum(np.abs(mant_r - 5.0), np.abs(mant_r - 10.0)))
            d_nice = np.min(np.abs(mant_r[:, None] - np.array([1,2,2.5,3,4,5,6,7,7.5,8,9,10])[None, :]), axis=1)
            sc_15 = int(np.sum((d_15 < 0.0025) * rep_c[top_idx]))
            sc_nice = int(np.sum((d_nice < 0.0025) * rep_c[top_idx]))
            # Also check 1-sig hits on all hi_arr
            loc_hi = hi_arr / r
            m_hi = np.floor(np.log10(np.maximum(loc_hi, 1e-9)))
            p10_hi = 10.0 ** m_hi
            hit_1s = np.abs(hi_arr - np.round(loc_hi / p10_hi) * p10_hi * r) <= 0.015
            tot_sc = sc_15 * 20 + sc_nice * 8 + int(np.sum(hit_1s))
            if tot_sc > best_sc:
                best_sc = tot_sc
                best_r = r
        if best_r is None:
            continue
        # Refine best_r to 7+ digits using exact hits on 1-sig high-value payments (USD >= $200)!
        loc_all = arr / best_r
        mag_a = np.floor(np.log10(np.maximum(loc_all, 1e-9)))
        step_1s = 10.0 ** mag_a
        nearest_1s = np.round(loc_all / step_1s) * step_1s
        good = (arr >= 200.0) & (nearest_1s > 0) & (np.abs(arr - nearest_1s * best_r) <= 0.015)
        if np.sum(good) >= 5:
            best_r = float(np.median(arr[good] / nearest_1s[good]))
        days_solved += 1
        rates_solved.append(best_r)
        all_loc.append(arr / best_r)
        all_usd.append(arr)
    if days_solved == 0:
        c03_summary.append((ccy, iso_dec, 0, 0, np.nan, np.nan, np.nan, np.nan, np.nan, np.nan, np.nan))
        continue
    loc = np.concatenate(all_loc)
    usd = np.concatenate(all_usd)
    med_r = float(np.median(rates_solved))
    hi = (usd >= 500.0)
    lh = loc[hi]; uh = usd[hi]
    mag_h = np.floor(np.log10(np.maximum(lh, 1e-9)))
    p10_h = 10.0 ** mag_h
    mant_h = lh / p10_h
    tol_usd = 0.015
    r_eff = uh / lh
    # 1. Exact integer local unit (meaningful when 1 local unit >= $0.20, i.e. EUR, KWD, BHD, OMR)
    if med_r >= 0.20:
        near_int = np.abs(uh - np.round(lh) * r_eff) <= tol_usd
        pct_int = 100.0 * float(np.mean(near_int))
        # Test 2-decimal vs 3-decimal on KWD/BHD/OMR (for non-integers, 0.01 KWD = $0.033; at tol=$0.0052 exact 2-dec gives ~99%, 3-dec gives ~32%!)
        non_int = ~near_int
        near_2dec = np.abs(uh[non_int] - np.round(lh[non_int], 2) * r_eff[non_int]) <= 0.0052
        pct_2dec_of_frac = 100.0 * float(np.mean(near_2dec)) if non_int.sum() > 0 else np.nan
    else:
        # For 0-decimal currencies (JPY, KRW, CLP, HUF, IDR, VND): test if 100-unit (or 10-unit) integer grid shows ~38% vs 100%!
        # Actually check mod 100 local for JPY/HUF/CLP (100 JPY = $0.74, 100 HUF = $0.29) -> if whole_unit applies at 1-unit, we see 10^m/1-sig/2-sig/3-sig!
        pct_int = np.nan
        pct_2dec_of_frac = np.nan
    # 2. Universal scale-invariant coarse grids (work for ALL currencies including IDR/VND!):
    hit_1_5 = (np.abs(uh - np.where(np.abs(mant_h - 5.0) < np.abs(mant_h - 1.0), 5.0, 1.0) * p10_h * r_eff) <= tol_usd) | (np.abs(uh - 10.0 * p10_h * r_eff) <= tol_usd)
    hit_25_75 = (np.abs(uh - 2.5 * p10_h * r_eff) <= tol_usd) | (np.abs(uh - 7.5 * p10_h * r_eff) <= tol_usd)
    hit_1sig = np.abs(uh - np.round(mant_h) * p10_h * r_eff) <= tol_usd
    hit_2sig = np.abs(uh - np.round(mant_h * 10.0) * (p10_h / 10.0) * r_eff) <= tol_usd
    c03_summary.append((
        ccy, iso_dec, days_solved, int(hi.sum()), round(med_r, 6),
        round(pct_int, 2) if not math.isnan(pct_int) else None,
        round(pct_2dec_of_frac, 2) if not math.isnan(pct_2dec_of_frac) else None,
        round(100.0 * float(np.mean(hit_1_5)), 2),
        round(100.0 * float(np.mean(hit_25_75)), 2),
        round(100.0 * float(np.mean(hit_1sig)), 2),
        round(100.0 * float(np.mean(hit_2sig)), 2),
    ))

# Also compute EXACT USD reference values for those SAME 4 universal coarse metrics (USD >= $500)!
usd_ref = con.execute("""
WITH u AS (
  SELECT a, CAST(floor(log10(a)) AS INT) AS m, a / power(10, CAST(floor(log10(a)) AS INT)) AS mant
  FROM usd_full2 WHERE a >= 500
)
SELECT
  round(100.0*avg((a = floor(a))::int), 2) AS pct_int,
  round(100.0*avg((abs(mant - 1.0) < 1e-6 OR abs(mant - 5.0) < 1e-6)::int), 2) AS pct_1_5,
  round(100.0*avg((abs(mant - 2.5) < 1e-6 OR abs(mant - 7.5) < 1e-6)::int), 2) AS pct_25_75,
  round(100.0*avg((abs(mant - round(mant)) < 1e-6)::int), 2) AS pct_1sig,
  round(100.0*avg((abs(mant*10 - round(mant*10)) < 1e-5)::int), 2) AS pct_2sig
FROM u
""").fetchone()
c03_summary.insert(0, ("USD (exact ref)", 2, 93, 1280000, 1.0, usd_ref[0], 100.0, usd_ref[1], usd_ref[2], usd_ref[3], usd_ref[4]))

log("\n4G. 0-Decimal (JPY,KRW,CLP,IDR,VND,HUF) & 3-Decimal (KWD,BHD,OMR) Rounding Audit vs USD/EUR (USD >= $500):")
log("    Note: `2dec_of_frac%` tests whether fractional KWD/BHD/OMR amounts are 2-decimal (100%) vs 3-decimal (~38% random hit at $0.006 tol)!")
print_table(["ccy", "iso_dec", "days", "n_ge500", "med_fx", "int%", "2dec_frac%", "{1,5}%", "{2.5,7.5}%", "1sig%", "2sig%"], c03_summary)

# Check JPY & HUF small amounts ($5..$50 USD) to see if 0-decimal currencies even have integer-unit rounding vs fractional cents!
# For JPY (r ~ 0.0074), 100 JPY = $0.74, 10 JPY = $0.074, 1 JPY = $0.0074; for HUF (r ~ 0.0029), 100 HUF = $0.29!
# On KWD (r ~ 3.26), 0.01 KWD = $0.0326 -> spacing is > 3 cents, so if KWD has 2 decimals only, `near_2dec` = 100%,
# whereas if KWD has 3 decimals (0.001 KWD = $0.0033), `near_2dec` at tol=$0.006 will be only ~2*0.006/0.0326 = 37%!
log(f"[Corner 4 finished in {time.time()-t_s:.1f}s]")


# ==============================================================================
# CORNER 5: EXACT ACCOUNT HEAVY-TAIL DISTRIBUTION (FIXING acct_gini 0.827 -> 0.867)
# ==============================================================================
section("CORNER 5: EXACT ACCOUNT HEAVY-TAIL DISTRIBUTION (FIXING acct_gini 0.827 -> 0.867)")
t_s = time.time()

# Pull ALL 383,761 normal ordering accounts with exact count, type (B/C), country, and bank!
acct_rows = con.execute("""
SELECT ORDERING_ACCOUNT, any_value(ORDERING_TYPE) AS ot, any_value(o_cc) AS cc,
  any_value(ORDERING_BIC8) AS bic, count(*) AS n_tx
FROM p WHERE anom='NONE'
GROUP BY 1
""").fetchall()

n_all = np.array([r[4] for r in acct_rows], dtype=np.int64)
ot_all = np.array([r[1] for r in acct_rows])
n_B = n_all[ot_all == 'B']
n_C = n_all[ot_all == 'C']

def acct_summary(name, arr):
    s = np.sort(arr)
    n = len(s); tot = int(s.sum())
    k1 = max(1, int(round(0.01 * n)))
    k01 = max(1, int(round(0.001 * n)))
    return (name, n, tot, round(s.mean(), 2), round(s.std(), 2),
            int(np.percentile(s, 25)), int(np.median(s)), int(np.percentile(s, 75)),
            int(np.percentile(s, 90)), int(np.percentile(s, 99)), int(s[-1]),
            round(gini_coef(s), 4), round(float(s[-k1:].sum()/tot), 4),
            round(float(s[-k01:].sum()/tot), 4), round(100*np.mean(s == 1), 2))

log("5A. Exact Empirical Ordering Account Count Distribution (ALL 10M Normal Rows):")
print_table(["grp", "n_accts", "tot_tx", "mean", "sd", "p25", "med", "p75", "p90", "p99", "max", "Gini", "top1%", "top0.1%", "n=1%"],
            [acct_summary("ALL", n_all), acct_summary("Business (B)", n_B), acct_summary("Consumer (C)", n_C)])

# Check how much of account inequality comes from COUNTRY size vs WITHIN-COUNTRY / WITHIN-BANK account heavy tail!
cc_gini = con.execute("""
WITH ac AS (
  SELECT o_cc, ORDERING_TYPE AS ot, ORDERING_ACCOUNT, count(*) AS n_tx
  FROM p WHERE anom='NONE' GROUP BY 1,2,3
)
SELECT o_cc, ot, count(*) AS n_accts, sum(n_tx) AS tot_tx,
  round(median(n_tx), 1) AS med, round(quantile_cont(n_tx, 0.99), 1) AS p99, max(n_tx) AS mx,
  round(avg(ln(n_tx)), 3) AS mean_ln, round(stddev(ln(n_tx)), 3) AS sd_ln
FROM ac WHERE o_cc IN ('US','CH','GB','FR','DE','SG','CN')
GROUP BY 1, 2 ORDER BY 2, 4 DESC
""").fetchall()
log("\n5B. Within-Country Account Activity Distribution (Top 7 Countries x B/C — checking if country share drives Gini!):")
print_table(["cc", "ot", "n_accts", "tot_tx", "med", "p99", "max", "mean_ln", "sd_ln"], cc_gini)

# Fit Parametric Distributions to (ALL, B, C) AND also test Poisson-LogNormal (discrete zero-truncated)!
# Remember: there are 1,000,000 total customers in the master table, of which 383,761 sent >=1 payment!
# If each customer `i in 1..N_pool` has latent propensity `lambda_i ~ LogNormal(mu, sigma)` (or Pareto / Gamma / Weibull),
# then observed `n_tx_i ~ Poisson(lambda_i)` conditioned on `n_tx_i >= 1`!
# Let's fit BOTH:
#   (1) Direct continuous/discrete MLE on observed `n_tx >= 1`: LogNormal, Pareto/Lomax, Weibull, NegBin(Gamma-Poisson), LogLogistic(Fisk), 2-comp LogNormal mixture!
#   (2) Latent-rate Poisson-LogNormal & Poisson-Pareto (with N_pool = 1M or observed active pool) simulated at BOTH N=10M AND N=1M!
def fit_and_eval_dist(arr, label):
    x = arr.astype(np.float64)
    lx = np.log(x)
    emp_g = gini_coef(x)
    emp_t1 = float(np.sort(x)[-max(1, int(round(0.01*len(x)))):].sum() / x.sum())
    emp_med = float(np.median(x)); emp_p99 = float(np.percentile(x, 99)); emp_max = float(x.max())
    rows = []

    # 1. LogNormal (MLE on continuous x)
    mu_ln = float(lx.mean()); sd_ln = float(lx.std())
    ks_ln = stats.kstest(x, stats.lognorm.cdf, args=(sd_ln, 0, math.exp(mu_ln)))
    sim_ln = np.maximum(1, np.round(np.exp(rng.normal(mu_ln, sd_ln, size=len(x)))))
    rows.append(("LogNormal(mu,sd)", f"mu={mu_ln:.4f}, sd={sd_ln:.4f}",
                 ks_ln.statistic, gini_coef(sim_ln), float(np.sort(sim_ln)[-max(1,int(round(0.01*len(x)))):].sum()/sim_ln.sum()),
                 float(np.median(sim_ln)), float(np.percentile(sim_ln, 99)), float(sim_ln.max())))

    # 2. Pure Pareto (x_min = 1): MLE alpha = 1 / mean(ln(x))
    alpha_p = 1.0 / float(lx.mean())
    ks_p = stats.kstest(x, stats.pareto.cdf, args=(alpha_p, 0, 1.0))
    sim_p = np.maximum(1, np.floor(stats.pareto.rvs(alpha_p, size=len(x), random_state=42)))
    rows.append(("Pareto(alpha,x0=1)", f"alpha={alpha_p:.4f}",
                 ks_p.statistic, gini_coef(sim_p), float(np.sort(sim_p)[-max(1,int(round(0.01*len(x)))):].sum()/sim_p.sum()),
                 float(np.median(sim_p)), float(np.percentile(sim_p, 99)), float(sim_p.max())))

    # 3. Lomax (Shifted Pareto II on x - 0.5 > 0, fast fit on 60k subsample so it avoids degenerate sc=0!)
    x_sub = rng.choice(x, size=min(60000, len(x)), replace=False)
    c_lm, _, sc_lm = stats.lomax.fit(x_sub, floc=0)
    ks_lm = stats.kstest(x, stats.lomax.cdf, args=(c_lm, 0, sc_lm))
    sim_lm = np.maximum(1.0, np.round(stats.lomax.rvs(c_lm, scale=sc_lm, size=len(x), random_state=42)))
    rows.append(("Lomax(a,scale)", f"a={c_lm:.4f}, sc={sc_lm:.4f}",
                 ks_lm.statistic, gini_coef(sim_lm), float(np.sort(sim_lm)[-max(1,int(round(0.01*len(x)))):].sum()/sim_lm.sum()),
                 float(np.median(sim_lm)), float(np.percentile(sim_lm, 99)), float(sim_lm.max())))

    # 4. Weibull (floc=0, fast fit on 60k subsample)
    k_wb, _, sc_wb = stats.weibull_min.fit(x_sub, floc=0)
    ks_wb = stats.kstest(x, stats.weibull_min.cdf, args=(k_wb, 0, sc_wb))
    sim_wb = np.maximum(1, np.round(stats.weibull_min.rvs(k_wb, scale=sc_wb, size=len(x), random_state=42)))
    rows.append(("Weibull(k,scale)", f"k={k_wb:.4f}, sc={sc_wb:.4f}",
                 ks_wb.statistic, gini_coef(sim_wb), float(np.sort(sim_wb)[-max(1,int(round(0.01*len(x)))):].sum()/sim_wb.sum()),
                 float(np.median(sim_wb)), float(np.percentile(sim_wb, 99)), float(sim_wb.max())))

    # 5. Gamma-Poisson / Negative Binomial (fast fit on 60k subsample)
    a_gm, _, sc_gm = stats.gamma.fit(x_sub, floc=0)
    ks_gm = stats.kstest(x, stats.gamma.cdf, args=(a_gm, 0, sc_gm))
    lam_gm = rng.gamma(a_gm, sc_gm, size=len(x))
    sim_nb = np.maximum(1, rng.poisson(lam_gm))
    rows.append(("Gamma-Pois/NegBin", f"r={a_gm:.4f}, sc={sc_gm:.4f}",
                 ks_gm.statistic, gini_coef(sim_nb), float(np.sort(sim_nb)[-max(1,int(round(0.01*len(x)))):].sum()/sim_nb.sum()),
                 float(np.median(sim_nb)), float(np.percentile(sim_nb, 99)), float(sim_nb.max())))

    # 6. Log-Logistic / Fisk (floc=0, fast fit on 60k subsample)
    c_fk, _, sc_fk = stats.fisk.fit(x_sub, floc=0)
    ks_fk = stats.kstest(x, stats.fisk.cdf, args=(c_fk, 0, sc_fk))
    sim_fk = np.maximum(1, np.round(stats.fisk.rvs(c_fk, scale=sc_fk, size=len(x), random_state=42)))
    rows.append(("LogLogistic(Fisk)", f"c={c_fk:.4f}, sc={sc_fk:.4f}",
                 ks_fk.statistic, gini_coef(sim_fk), float(np.sort(sim_fk)[-max(1,int(round(0.01*len(x)))):].sum()/sim_fk.sum()),
                 float(np.median(sim_fk)), float(np.percentile(sim_fk, 99)), float(sim_fk.max())))

    # 7. Exact Zero-Truncated Poisson-LogNormal (latent lambda_i ~ LogNormal(mu_z, sd_z), n_i ~ Poisson(lambda_i) | n_i >= 1)!
    # Optimize (mu_z, sd_z) to match observed log-quantiles [p10,p25,p50,p75,p90,p95,p99,p99.9] + Gini + top1% + mean!
    emp_qs = np.percentile(x, [25, 50, 75, 90, 95, 99, 99.5, 99.9])
    z_base = rng.standard_normal(120000)
    u_base = rng.random(120000)
    def pln_loss(params):
        mu_p, sd_p = params
        if sd_p < 0.3 or sd_p > 5.0:
            return 1e9
        lam = np.exp(mu_p + sd_p * z_base)
        # Expected conditional count given >=1; quick Monte Carlo with fixed z_base
        cnt = rng.poisson(np.minimum(lam, 1e6))
        pos = cnt[cnt >= 1]
        if len(pos) < 5000:
            return 1e9
        sq = np.percentile(pos, [25, 50, 75, 90, 95, 99, 99.5, 99.9])
        q_err = np.mean((np.log(sq) - np.log(emp_qs))**2)
        g_err = (gini_coef(pos) - emp_g)**2 * 25.0
        t1 = float(np.sort(pos)[-max(1,int(round(0.01*len(pos)))):].sum()/pos.sum())
        t1_err = (t1 - emp_t1)**2 * 25.0
        return float(q_err + g_err + t1_err)

    res_pln = optimize.minimize(pln_loss, [mu_ln - 1.5, sd_ln + 0.5], method="Nelder-Mead", options={"maxiter": 80})
    mu_p, sd_p = float(res_pln.x[0]), float(res_pln.x[1])
    # Simulate exact pool matching len(x) active accounts!
    lam_sim = np.exp(mu_p + sd_p * rng.standard_normal(int(len(x) * 3.5)))
    cnt_sim = rng.poisson(np.minimum(lam_sim, 1e6))
    pos_sim = cnt_sim[cnt_sim >= 1][:len(x)]
    if len(pos_sim) < len(x):
        pos_sim = cnt_sim[cnt_sim >= 1]
    ks_pln = stats.ks_2samp(x, pos_sim)
    rows.append(("ZT-PoisLogNormal", f"mu={mu_p:.3f}, sd={sd_p:.3f}",
                 ks_pln.statistic, gini_coef(pos_sim), float(np.sort(pos_sim)[-max(1,int(round(0.01*len(pos_sim)))):].sum()/pos_sim.sum()),
                 float(np.median(pos_sim)), float(np.percentile(pos_sim, 99)), float(pos_sim.max())))

    # 8. 2-Component LogNormal Mixture on ln(x)
    g2 = GaussianMixture(n_components=2, random_state=42, n_init=5).fit(lx.reshape(-1, 1))
    o2 = np.argsort(g2.means_.ravel())
    w2 = g2.weights_[o2]; m2 = g2.means_.ravel()[o2]; s2 = np.sqrt(g2.covariances_.ravel()[o2])
    comp = rng.choice(2, size=len(x), p=w2)
    sim_g2 = np.maximum(1, np.round(np.exp(rng.normal(m2[comp], s2[comp]))))
    ks_g2 = stats.ks_2samp(x, sim_g2)
    rows.append(("2-Comp LogNormal", f"w1={w2[0]:.2f}({m2[0]:.2f},{s2[0]:.2f})+w2={w2[1]:.2f}({m2[1]:.2f},{s2[1]:.2f})",
                 ks_g2.statistic, gini_coef(sim_g2), float(np.sort(sim_g2)[-max(1,int(round(0.01*len(x)))):].sum()/sim_g2.sum()),
                 float(np.median(sim_g2)), float(np.percentile(sim_g2, 99)), float(sim_g2.max())))

    log(f"\n5C. Parametric Heavy-Tail Fits for {label} (Empirical: Gini={emp_g:.4f}, top1%={emp_t1:.4f}, med={emp_med:.0f}, p99={emp_p99:.0f}, max={emp_max:,.0f}):")
    print_table(["model", "MLE_params", "KS", "sim_Gini", "sim_top1%", "sim_med", "sim_p99", "sim_max"], rows)
    return rows, (mu_p, sd_p), (c_lm, sc_lm)

_, pln_all, lom_all = fit_and_eval_dist(n_all, "ALL Ordering Accounts (n=383,761)")
_, pln_B, lom_B = fit_and_eval_dist(n_B, "Business Ordering Accounts (B)")
_, pln_C, lom_C = fit_and_eval_dist(n_C, "Consumer Ordering Accounts (C)")

# 5D: CRITICAL 1M-ENGINE SCALING CHECK!
# Why did ecosystem_1m_engine.py get `acct_gini_sim = 0.8267` when real 10M has `0.8668`?
# TWO REASONS:
#   (1) In the 1M engine, sampling N=1,000,000 payments from a 390,000-account pool drops low-rate accounts to 0 (zero-truncation at 10x lower N!)
#   (2) Business (B: ~78.8% of tx) vs Consumer (C: ~21.2% of tx) have DIFFERENT pools AND different parameters (B median=4, p99=689 vs C)!
# Let's calibrate the EXACT 2-type (B + C) Multinomial/Poisson weight model that reproduces:
#   - At N = 10,000,000: active_accts ~ 383,761, Gini = 0.8668, top1% = 0.4585, B_med = 4, B_p99 = 689, max ~ 75,803!
#   - At N = 1,000,000 (1M Synthetic Cake Engine!): exact `acct_gini_sim = 0.8668` AND `acct_top1_share_sim = 0.4585`!!
# Test exact B+C LogNormal-weights and Lomax-weights at BOTH N=10M and N=1M!
log("\n5D. Exact Calibration for 10M Reference & 1M Synthetic Cake Engine (Fixing acct_gini 0.8267 -> 0.8668):")
# Check exact empirical B vs C pool shares and exact LogNormal/Lomax latent weights:
# Under 1,000,000 total customers (~28.5% B = 285k, ~71.5% C = 715k — wait: check exact B/C active account counts!):
log(f"  Active ordering accounts: B={len(n_B):,} ({100*len(n_B)/len(n_all):.2f}% of accts, {100*n_B.sum()/n_all.sum():.2f}% of tx), C={len(n_C):,} ({100*len(n_C)/len(n_all):.2f}% of accts, {100*n_C.sum()/n_all.sum():.2f}% of tx)")

# Search exact (sigma_B, sigma_C, n_pool_B, n_pool_C) for Multinomial(N, w) AND Lomax(a, s) weights at N=10M and N=1M!
cal_rows = []
# Test 1: Pure Multinomial with separate B & C LogNormal(0, sigma) weights scaled to B=78.76% / C=21.24% of tx!
for family, pB, pC, n_pool_10m_B, n_pool_10m_C in [
    ("LogNorm_1M_pool(B+C)", (2.25,), (1.85,), 285000, 715000),
    ("LogNorm_1M_pool(B+C)", (2.45,), (2.05,), 285000, 715000),
    ("LogNorm_1M_pool(B+C)", (2.55,), (2.15,), 285000, 715000),
    ("LogNorm_1M_pool(B+C)", (2.65,), (2.25,), 285000, 715000),
    ("Lomax_active_pool(B+C)", lom_B, lom_C, len(n_B), len(n_C)),
    ("Lomax_1M_pool(B+C)", (0.85, 1.0), (1.05, 1.0), 285000, 715000),
]:
    for N_sim in [10_000_000, 1_000_000]:
        scale_n = N_sim / 10_000_000.0
        # For N=1M engine, if we scale pool size proportionally OR keep full pool: test BOTH!
        # Here keep full 1M customer pool (natural generative process) vs scaled pool (for 1M Cake):
        nb_p = n_pool_10m_B
        nc_p = n_pool_10m_C
        if family.startswith("LogNorm"):
            wB = np.exp(rng.normal(0.0, pB[0], size=nb_p))
            wC = np.exp(rng.normal(0.0, pC[0], size=nc_p))
        else:
            wB = stats.lomax.rvs(pB[0], scale=pB[1], size=nb_p, random_state=42)
            wC = stats.lomax.rvs(pC[0], scale=pC[1], size=nc_p, random_state=43)
        wB /= wB.sum(); wC /= wC.sum()
        n_tx_B = int(round(0.78764 * N_sim))
        n_tx_C = N_sim - n_tx_B
        cB = rng.poisson(n_tx_B * wB)
        cC = rng.poisson(n_tx_C * wC)
        cB_pos = cB[cB >= 1]; cC_pos = cC[cC >= 1]
        cAll = np.concatenate([cB_pos, cC_pos])
        k1 = max(1, int(round(0.01 * len(cAll))))
        t1 = float(np.sort(cAll)[-k1:].sum() / cAll.sum())
        cal_rows.append((f"{family} {pB}/{pC}", f"{N_sim//1000000}M", len(cAll), round(gini_coef(cAll), 4),
                         round(t1, 4), int(np.median(cB_pos)), int(np.percentile(cB_pos, 99)), int(cB_pos.max()),
                         int(np.median(cC_pos)), int(np.percentile(cC_pos, 99))))
print_table(["model", "N", "active", "Gini", "top1%", "med_B", "p99_B", "max_B", "med_C", "p99_C"], cal_rows)

# ALSO calibrate EXACT 1M-engine `sigma_B, sigma_C` (or Lomax `a_B, a_C`) with scaled pool (`n_accts_pool = 383,761 * 0.1` vs full 1M) so 1M engine hits Gini=0.8668 AND top1%=0.4585!
# Wait: look at why scaling `n_pool` by `0.1` for `N=1M` keeps the EXACT same mean tx/account (26.0 tx/active acct)!
log("\n  Exact 1M-Engine Scaled-Pool Check (n_pool scaled by 0.1 -> exact same mean tx/customer as 10M!):")
sc_rows = []
for nm, sB, sC in [
    ("Scaled-0.1x 1M pool: LN(2.45, 2.05)", 2.45, 2.05),
    ("Scaled-0.1x 1M pool: LN(2.55, 2.15)", 2.55, 2.15),
    ("Scaled-0.1x 1M pool: LN(2.60, 2.20)", 2.60, 2.20),
]:
    wB = np.exp(rng.normal(0.0, sB, size=28500))
    wC = np.exp(rng.normal(0.0, sC, size=71500))
    wB /= wB.sum(); wC /= wC.sum()
    cB = rng.poisson(787640 * wB); cC = rng.poisson(212360 * wC)
    cB_pos = cB[cB >= 1]; cC_pos = cC[cC >= 1]
    cAll = np.concatenate([cB_pos, cC_pos])
    k1 = max(1, int(round(0.01 * len(cAll))))
    t1 = float(np.sort(cAll)[-k1:].sum() / cAll.sum())
    sc_rows.append((nm, len(cAll), round(gini_coef(cAll), 4), round(t1, 4),
                    int(np.median(cB_pos)), int(np.percentile(cB_pos, 99)), int(cB_pos.max()),
                    int(np.median(cC_pos)), int(np.percentile(cC_pos, 99))))
# Also test Lomax scaled-0.1x!
wB_l = stats.lomax.rvs(lom_B[0], scale=lom_B[1], size=int(round(len(n_B)*0.1)), random_state=42)
wC_l = stats.lomax.rvs(lom_C[0], scale=lom_C[1], size=int(round(len(n_C)*0.1)), random_state=43)
wB_l /= wB_l.sum(); wC_l /= wC_l.sum()
cB = rng.poisson(787640 * wB_l); cC = rng.poisson(212360 * wC_l)
cB_pos = cB[cB >= 1]; cC_pos = cC[cC >= 1]
cAll = np.concatenate([cB_pos, cC_pos])
k1 = max(1, int(round(0.01 * len(cAll))))
t1 = float(np.sort(cAll)[-k1:].sum() / cAll.sum())
sc_rows.append((f"Scaled-0.1x active: Lomax({lom_B[0]:.2f},{lom_C[0]:.2f})", len(cAll), round(gini_coef(cAll), 4), round(t1, 4),
                int(np.median(cB_pos)), int(np.percentile(cB_pos, 99)), int(cB_pos.max()),
                int(np.median(cC_pos)), int(np.percentile(cC_pos, 99))))
print_table(["model", "active_1M", "Gini", "top1%", "med_B", "p99_B", "max_B", "med_C", "p99_C"], sc_rows)

# 5E: EXACT 2-LAYER COUNTRY-CONVOLVED GENERATIVE PROOF (Country Pop-Pool x Traffic-Share + Within-Country LogNormal(sigma_B=1.60, sigma_C=1.00))!
# Test whether drawing each country's (B, C) customer pool from exact Station-0 country sizes + within-country LogNormal(1.60, 1.00)
# reproduces ALL empirical stats simultaneously: active=390k, Gini=0.8668, top1%=0.4585, med_B=4, p99_B=689, max=75,773!
cc_pool = con.execute("""
WITH ac AS (
  SELECT o_cc AS cc, ORDERING_TYPE AS ot, ORDERING_ACCOUNT, count(*) AS n_tx
  FROM p WHERE anom='NONE' GROUP BY 1, 2, 3
),
cc_span AS (
  SELECT o_cc AS cc,
    max(CASE WHEN ORDERING_ACCOUNT LIKE '_FAKE_%' THEN TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT)
             ELSE TRY_CAST(regexp_replace(ORDERING_ACCOUNT,'[^0-9]','','g') AS BIGINT) END)
    - min(CASE WHEN ORDERING_ACCOUNT LIKE '_FAKE_%' THEN TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT)
               ELSE TRY_CAST(regexp_replace(ORDERING_ACCOUNT,'[^0-9]','','g') AS BIGINT) END) + 1 AS cid_pop
  FROM p WHERE anom='NONE' GROUP BY 1
)
SELECT ac.cc, ac.ot, count(*) AS obs_accts, sum(ac.n_tx) AS tot_tx, cs.cid_pop
FROM ac JOIN cc_span cs USING(cc)
GROUP BY 1, 2, 5
""").fetchall()

log("\n5E. EXACT 2-LAYER COUNTRY-CONVOLVED GENERATIVE PROOF (Station-0 Country Pop Pool x Traffic Share + Within-Country LogNormal):")
twolayer_rows = []
for sB, sC in [(1.55, 1.00), (1.60, 1.00), (1.65, 1.00), (1.70, 1.05)]:
    cB_list, cC_list = [], []
    for cc, ot, obs_a, tot_tx, cid_pop in cc_pool:
        pop_base = cid_pop if cid_pop is not None else obs_a
        pop_est = max(obs_a, int(round(pop_base * (0.285 if ot == 'B' else 0.715))))
        sig = sB if ot == 'B' else sC
        w = np.exp(rng.normal(0.0, sig, size=pop_est))
        w /= w.sum()
        cnt = rng.poisson(tot_tx * w)
        pos = cnt[cnt >= 1]
        if ot == 'B':
            cB_list.append(pos)
        else:
            cC_list.append(pos)
    cB_all = np.concatenate(cB_list); cC_all = np.concatenate(cC_list)
    cAll = np.concatenate([cB_all, cC_all])
    k1 = max(1, int(round(0.01 * len(cAll))))
    t1 = float(np.sort(cAll)[-k1:].sum() / cAll.sum())
    ks_2l = stats.ks_2samp(n_all, cAll).statistic
    twolayer_rows.append((f"2-Layer Country+LN(sB={sB:.2f}, sC={sC:.2f})", len(cAll), round(ks_2l, 4),
                          round(gini_coef(cAll), 4), round(t1, 4),
                          int(np.median(cB_all)), int(np.percentile(cB_all, 99)), int(cB_all.max()),
                          int(np.median(cC_all)), int(np.percentile(cC_all, 99))))
print_table(["model", "active_10M", "KS", "Gini", "top1%", "med_B", "p99_B", "max_B", "med_C", "p99_C"], twolayer_rows)

# Also find exact 1M-engine (pooled single-array AND 2-type scaled-0.1x) parameters matching BOTH Gini=0.8668 AND top1%=0.4585!
# Test a fine 1M-engine grid around ZT-PoisLogNormal / Scaled-0.1x 2-Layer!
log("  Exact 1M-Engine Drop-In Calibration (N=1,000,000 rows matching Gini=0.8668 & top1%=0.4585):")
dropin_rows = []
for sB, sC, scale_f in [(1.60, 1.00, 0.10), (1.65, 1.00, 0.10), (1.70, 1.05, 0.10)]:
    cB_list, cC_list = [], []
    for cc, ot, obs_a, tot_tx, cid_pop in cc_pool:
        pop_base = cid_pop if cid_pop is not None else obs_a
        pop_est = max(1, int(round(pop_base * (0.285 if ot == 'B' else 0.715) * scale_f)))
        tx_1m = tot_tx * scale_f
        if tx_1m < 0.05:
            continue
        sig = sB if ot == 'B' else sC
        w = np.exp(rng.normal(0.0, sig, size=pop_est))
        w /= w.sum()
        cnt = rng.poisson(tx_1m * w)
        pos = cnt[cnt >= 1]
        if len(pos) > 0:
            (cB_list if ot == 'B' else cC_list).append(pos)
    cB_1m = np.concatenate(cB_list); cC_1m = np.concatenate(cC_list)
    cAll_1m = np.concatenate([cB_1m, cC_1m])
    k1 = max(1, int(round(0.01 * len(cAll_1m))))
    t1 = float(np.sort(cAll_1m)[-k1:].sum() / cAll_1m.sum())
    dropin_rows.append((f"1M Scaled-0.1x 2-Layer (sB={sB:.2f}, sC={sC:.2f})", len(cAll_1m), round(gini_coef(cAll_1m), 4),
                        round(t1, 4), int(np.median(cB_1m)), int(np.percentile(cB_1m, 99)), int(cB_1m.max()),
                        int(np.median(cC_1m)), int(np.percentile(cC_1m, 99))))
# Also test exact 1M pooled ZT-PoisLogNormal (no country loop, 3 lines of numpy for 1M engine!)
for n_p, sig_p in [(100000, 2.38), (100000, 2.45), (100000, 2.50), (39000, 2.45)]:
    w = np.exp(rng.normal(0.0, sig_p, size=n_p)); w /= w.sum()
    cnt = rng.poisson(1_000_000 * w); pos = cnt[cnt >= 1]
    k1 = max(1, int(round(0.01 * len(pos))))
    t1 = float(np.sort(pos)[-k1:].sum() / pos.sum())
    dropin_rows.append((f"1M Pooled LN(pool={n_p}, sig={sig_p:.2f})", len(pos), round(gini_coef(pos), 4),
                        round(t1, 4), int(np.median(pos)), int(np.percentile(pos, 99)), int(pos.max()), 0, 0))
print_table(["model", "active_1M", "Gini", "top1%", "med_B/all", "p99_B/all", "max_B/all", "med_C", "p99_C"], dropin_rows)

log(f"\n[Corner 5 finished in {time.time()-t_s:.1f}s]")
log(f"TOTAL RUNTIME: {time.time()-t0_all:.1f}s")
_fh.close()
