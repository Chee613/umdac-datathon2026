"""
VALIDATOR AGENT — Round 1 Independent Adversarial Verification Suite
UMDAC Datathon 2026 — Swift Synthetic Cross-Border Payment Reverse-Engineering

Independently verifies ALL 11 rules (R1-01 .. R1-11) on ALL 10,000,000 rows,
runs Apr-Jun train -> Jul hold-out temporal validations, matched confounder controls,
and adversarial stress tests for every potential discrepancy or edge case.
"""
import os, sys, time, math, warnings
import duckdb
import numpy as np
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, log_loss
from sklearn.model_selection import StratifiedKFold, GroupKFold
from sklearn.mixture import GaussianMixture

warnings.filterwarnings("ignore")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PARQ = os.path.join(ROOT, "data", "payments.parquet").replace("\\", "/")
PARQ_ORD = os.path.join(ROOT, "data", "payments_ordered.parquet").replace("\\", "/")
OUT_PATH = os.path.join(ROOT, "analysis", "ecosystem", "out", "validator_r1.txt")
os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)

# Jul 1 2023 00:00:00 UTC
JUL_CUTOFF = 1688169600

out_f = open(OUT_PATH, "w", encoding="utf-8")

def log(msg=""):
    print(msg)
    out_f.write(msg + "\n")
    out_f.flush()

def ptable(headers, rows, max_rows=50):
    log(" | ".join(str(h) for h in headers))
    log("-" * min(120, max(30, sum(len(str(h)) + 3 for h in headers) + 20)))
    for r in rows[:max_rows]:
        vals = []
        for v in r:
            if v is None:
                vals.append("")
            elif isinstance(v, (float, np.floating)):
                if math.isnan(v):
                    vals.append("nan")
                elif abs(v) >= 1e5 or (0 < abs(v) < 1e-3):
                    vals.append(f"{v:.4e}")
                else:
                    vals.append(f"{v:.5f}".rstrip("0").rstrip("."))
            else:
                vals.append(str(v))
        log(" | ".join(vals))

T0 = time.time()
log(f"VALIDATOR R1 INDEPENDENT VERIFICATION — Started at {time.strftime('%Y-%m-%d %H:%M:%S')}")

con = duckdb.connect()
con.execute("SET threads TO 8; SET memory_limit='10GB';")
con.execute(f"""
CREATE OR REPLACE VIEW p AS
SELECT *,
  make_timestamp(EPOCH_SECONDS * 1000000) AS ts,
  substr(ORDERING_BIC8, 5, 2) AS o_cc,
  substr(BENEFICIARY_BIC8, 5, 2) AS b_cc,
  string_split(BIC8_PATH, ';') AS hops,
  len(string_split(BIC8_PATH, ';')) AS path_len,
  BIC8_PATH LIKE '%...%' AS has_gap,
  coalesce(ANOMALY_TYPE, 'NONE') AS anom,
  (EPOCH_SECONDS >= {JUL_CUTOFF}) AS is_jul
FROM '{PARQ}'
""")

n_total, n_train, n_jul = con.execute("""
SELECT count(*), sum(CASE WHEN NOT is_jul THEN 1 ELSE 0 END), sum(CASE WHEN is_jul THEN 1 ELSE 0 END)
FROM p
""").fetchone()
log(f"Total rows: {n_total:,} | Apr-Jun train: {n_train:,} ({100*n_train/n_total:.2f}%) | Jul holdout: {n_jul:,} ({100*n_jul/n_total:.2f}%)")

# Build independent country -> home currency table (from ordering country modal currency)
con.execute("""
CREATE OR REPLACE TEMP TABLE cc_home AS
WITH counts AS (
  SELECT o_cc AS cc, CURRENCY_CODE AS ccy, count(*) AS n
  FROM p WHERE anom = 'NONE'
  GROUP BY 1, 2
),
ranked AS (
  SELECT cc, ccy, n, sum(n) OVER (PARTITION BY cc) AS tot,
         row_number() OVER (PARTITION BY cc ORDER BY n DESC) AS rn
  FROM counts
)
SELECT cc, ccy AS home_ccy, n * 1.0 / tot AS purity, tot
FROM ranked WHERE rn = 1
""")
n_cc_home = con.execute("SELECT count(*), count(DISTINCT home_ccy), min(purity), median(purity) FROM cc_home").fetchone()
log(f"Independent cc_home table: {n_cc_home[0]} countries -> {n_cc_home[1]} home currencies (min purity={n_cc_home[2]:.4f}, med={n_cc_home[3]:.4f})")


# ==============================================================================
# V1: CURRENCY JURISDICTION CAUSAL DIRECTION & SELECTION FORMULA (R1-01, R1-02)
# ==============================================================================
t1 = time.time()
log("\n" + "="*80)
log("V1: INDEPENDENT VALIDATION OF R1-01 & R1-02 (CURRENCY JURISDICTION & VOTE FORMULA)")
log("="*80)

# 1A. Universal middle-bank imposition + Apr-Jun vs Jul temporal stability
con.execute("""
CREATE OR REPLACE TEMP TABLE k3_clean AS
SELECT
  p.CURRENCY_CODE AS ccy,
  p.is_jul,
  h1.home_ccy AS c1,
  h2.home_ccy AS c2,
  h3.home_ccy AS c3
FROM p
JOIN cc_home h1 ON substr(p.hops[1], 5, 2) = h1.cc
JOIN cc_home h2 ON substr(p.hops[2], 5, 2) = h2.cc
JOIN cc_home h3 ON substr(p.hops[3], 5, 2) = h3.cc
WHERE p.anom = 'NONE' AND p.path_len = 3 AND NOT p.has_gap
""")

cur_list = ['EUR', 'USD', 'GBP', 'CHF', 'SGD', 'CNY', 'JPY', 'AUD', 'KRW', 'UAH']
rows_1a = []
for X in cur_list:
    r = con.execute(f"""
    SELECT
      count(*) AS n_elig,
      100.0 * avg(CASE WHEN c2='{X}' THEN 1.0 ELSE 0.0 END) AS p_mid,
      100.0 * sum(CASE WHEN c2='{X}' AND ccy='{X}' THEN 1.0 ELSE 0.0 END) / nullif(sum(CASE WHEN ccy='{X}' THEN 1.0 ELSE 0.0 END), 0) AS p_mid_given_X,
      100.0 * sum(CASE WHEN c2='{X}' AND ccy='{X}' THEN 1.0 ELSE 0.0 END) / nullif(sum(CASE WHEN c2='{X}' THEN 1.0 ELSE 0.0 END), 0) AS p_X_given_mid,
      100.0 * sum(CASE WHEN c2!='{X}' AND ccy='{X}' THEN 1.0 ELSE 0.0 END) / nullif(sum(CASE WHEN c2!='{X}' THEN 1.0 ELSE 0.0 END), 0) AS p_X_given_notmid,
      100.0 * sum(CASE WHEN NOT is_jul AND c2='{X}' AND ccy='{X}' THEN 1.0 ELSE 0.0 END) / nullif(sum(CASE WHEN NOT is_jul AND c2='{X}' THEN 1.0 ELSE 0.0 END), 0) AS p_X_mid_train,
      100.0 * sum(CASE WHEN is_jul AND c2='{X}' AND ccy='{X}' THEN 1.0 ELSE 0.0 END) / nullif(sum(CASE WHEN is_jul AND c2='{X}' THEN 1.0 ELSE 0.0 END), 0) AS p_X_mid_jul
    FROM k3_clean
    WHERE c1 != '{X}' AND c3 != '{X}'
    """).fetchone()
    uplift = r[3] / r[4] if (r[4] and r[4] > 0) else np.nan
    rows_1a.append((X, r[0], r[1], r[2], r[3], r[4], uplift, r[5], r[6]))
log("\n1A. Universal Middle-Bank Imposition + Apr-Jun vs Jul Temporal Stability (path_len=3, no gap, c1!=X, c3!=X):")
ptable(["X", "n_elig", "P(mid)%", "P(mid|X)%", "P(X|mid)%", "P(X|!mid)%", "uplift", "Train_P(X|mid)%", "Jul_P(X|mid)%"], rows_1a)

# 1B. MATCHED Confounder-Controlled Gap Test (does '...' impose ANY currency when matched on (c1, c_last)?)
log("\n1B. MATCHED Confounder-Controlled Gap Test (vis_hops=2, matched on exact (c1, c_last) pairs with >=20 gap & >=20 no-gap tx):")
rows_1b = con.execute("""
WITH base AS (
  SELECT
    p.CURRENCY_CODE AS ccy,
    p.has_gap,
    h1.home_ccy AS c1,
    hl.home_ccy AS cl
  FROM p
  JOIN cc_home h1 ON substr(p.hops[1], 5, 2) = h1.cc
  JOIN cc_home hl ON substr(p.hops[len(p.hops)], 5, 2) = hl.cc
  WHERE p.anom = 'NONE'
    AND ( (NOT p.has_gap AND p.path_len = 2)
       OR (p.has_gap AND p.path_len = 3 AND p.hops[2] = '...') )
    AND h1.home_ccy != hl.home_ccy
),
by_pair AS (
  SELECT c1, cl,
    sum(CASE WHEN NOT has_gap THEN 1 ELSE 0 END) AS n0,
    sum(CASE WHEN has_gap THEN 1 ELSE 0 END) AS n1,
    avg(CASE WHEN NOT has_gap THEN (CASE WHEN ccy NOT IN (c1, cl) THEN 1.0 ELSE 0.0 END) END) AS p_ext0,
    avg(CASE WHEN has_gap THEN (CASE WHEN ccy NOT IN (c1, cl) THEN 1.0 ELSE 0.0 END) END) AS p_ext1,
    avg(CASE WHEN NOT has_gap THEN (CASE WHEN ccy = c1 THEN 1.0 ELSE 0.0 END) END) AS p_c1_0,
    avg(CASE WHEN has_gap THEN (CASE WHEN ccy = c1 THEN 1.0 ELSE 0.0 END) END) AS p_c1_1
  FROM base
  GROUP BY 1, 2
  HAVING n0 >= 20 AND n1 >= 20
)
SELECT
  count(*) AS n_matched_pairs,
  sum(n1) AS n_gap_tx,
  100.0 * sum(n1 * p_ext0) / sum(n1) AS matched_nogap_ext_pct,
  100.0 * sum(n1 * p_ext1) / sum(n1) AS gap_ext_pct,
  100.0 * sum(n1 * (p_ext1 - p_ext0)) / sum(n1) AS diff_ext_pp,
  100.0 * sum(n1 * p_c1_0) / sum(n1) AS matched_nogap_c1_pct,
  100.0 * sum(n1 * p_c1_1) / sum(n1) AS gap_c1_pct,
  100.0 * sqrt(sum(n1 * n1 * (p_ext0*(1-p_ext0)/n0 + p_ext1*(1-p_ext1)/n1))) / sum(n1) AS se_diff_pp
FROM by_pair
""").fetchone()
z_gap = rows_1b[4] / rows_1b[7] if rows_1b[7] > 0 else np.nan
log(f"  Matched (c1, cl) pairs: {rows_1b[0]:,} | Gap tx: {rows_1b[1]:,}")
log(f"  Matched No-Gap P(outside visible) = {rows_1b[2]:.4f}% vs Gap('...') = {rows_1b[3]:.4f}% | Diff = {rows_1b[4]:+.4f} pp (SE={rows_1b[7]:.4f} pp, z={z_gap:+.2f})")
log(f"  Matched No-Gap P(c1) = {rows_1b[5]:.4f}% vs Gap('...') = {rows_1b[6]:.4f}%")

# 1C. Systematic Position Symmetry Test across ALL (c1, X, Y) vs (c1, Y, X) triples
log("\n1C. Systematic Position Symmetry Test on k=3 (c1, X, Y) vs (c1, Y, X) across ALL triples with >=100 tx each:")
sym_rows = con.execute("""
WITH grp AS (
  SELECT c1, c2, c3, count(*) AS n,
         sum(CASE WHEN ccy = c2 THEN 1 ELSE 0 END) AS k_c2,
         sum(CASE WHEN ccy = c3 THEN 1 ELSE 0 END) AS k_c3
  FROM k3_clean
  WHERE c1 != c2 AND c1 != c3 AND c2 != c3
  GROUP BY 1, 2, 3
  HAVING count(*) >= 100
)
SELECT
  a.c1, a.c2 AS X, a.c3 AS Y,
  a.n AS n_XY, b.n AS n_YX,
  a.k_c2 * 1.0 / a.n AS pX_as_mid,
  b.k_c3 * 1.0 / b.n AS pX_as_last,
  b.k_c2 * 1.0 / b.n AS pY_as_mid,
  a.k_c3 * 1.0 / a.n AS pY_as_last
FROM grp a
JOIN grp b ON a.c1 = b.c1 AND a.c2 = b.c3 AND a.c3 = b.c2 AND a.c2 < a.c3
""").fetchall()
diffs, vars_ = [], []
for c1, X, Y, n1, n2, pxm, pxl, pym, pyl in sym_rows:
    # For X: mid - last
    d1 = pxm - pxl
    v1 = pxm*(1-pxm)/n1 + pxl*(1-pxl)/n2
    if v1 > 0:
        diffs.append(d1); vars_.append(v1)
    # For Y: mid - last
    d2 = pym - pyl
    v2 = pym*(1-pym)/n2 + pyl*(1-pyl)/n1
    if v2 > 0:
        diffs.append(d2); vars_.append(v2)
diffs = np.array(diffs); vars_ = np.array(vars_)
w = 1.0 / vars_
pooled_diff = np.sum(w * diffs) / np.sum(w)
pooled_se = math.sqrt(1.0 / np.sum(w))
z_sym = pooled_diff / pooled_se
log(f"  Tested {len(sym_rows)} ordered triple-pairs ({len(diffs)} currency-position comparisons)")
log(f"  Inverse-variance pooled (P_mid - P_last) = {100*pooled_diff:+.4f} pp (SE={100*pooled_se:.4f} pp, z={z_sym:+.2f})")
log(f"  Mean unweighted diff = {100*np.mean(diffs):+.4f} pp | Median diff = {100*np.median(diffs):+.4f} pp | Frac(mid > last) = {100*np.mean(diffs>0):.2f}%")

# 1D. Sender-Currency Weight Matrix: fix c2 in {EUR, USD, GBP}, check P(ccy=c2 | c1, c2) across c1!
log("\n1D. Sender-Currency Dependence Test (k=2 no gap): P(ccy=c2 | c1, c2) when c2 is FIXED to EUR, USD, or GBP:")
rows_1d = con.execute("""
WITH d2 AS (
  SELECT p.CURRENCY_CODE AS ccy, h1.home_ccy AS c1, h2.home_ccy AS c2
  FROM p
  JOIN cc_home h1 ON substr(p.hops[1], 5, 2) = h1.cc
  JOIN cc_home h2 ON substr(p.hops[2], 5, 2) = h2.cc
  WHERE p.anom = 'NONE' AND p.path_len = 2 AND NOT p.has_gap AND h1.home_ccy != h2.home_ccy
)
SELECT c1,
  count(*) AS n_all,
  100.0 * avg(CASE WHEN ccy=c1 THEN 1.0 ELSE 0.0 END) AS overall_pc1,
  100.0 * avg(CASE WHEN c2='EUR' THEN (CASE WHEN ccy='EUR' THEN 1.0 ELSE 0.0 END) END) AS p_EUR_when_c2_EUR,
  100.0 * avg(CASE WHEN c2='USD' THEN (CASE WHEN ccy='USD' THEN 1.0 ELSE 0.0 END) END) AS p_USD_when_c2_USD,
  100.0 * avg(CASE WHEN c2='GBP' THEN (CASE WHEN ccy='GBP' THEN 1.0 ELSE 0.0 END) END) AS p_GBP_when_c2_GBP,
  100.0 * avg(CASE WHEN c2 NOT IN ('EUR','USD') THEN (CASE WHEN ccy='EUR' THEN 1.0 ELSE 0.0 END) END) AS p_ext_EUR
FROM d2
WHERE c1 IN ('EUR','USD','GBP','CHF','CNY','JPY','SGD','AUD','CAD','SAR','AED','KRW','RUB')
GROUP BY 1
ORDER BY overall_pc1 DESC
""").fetchall()
ptable(["c1", "n_all", "overall_p(c1)%", "P(EUR|c2=EUR)%", "P(USD|c2=USD)%", "P(GBP|c2=GBP)%", "P(ext=EUR)%"], rows_1d)

# 1E. Start-Swap & End-Swap Currency Attribution (ORDERING_BIC8 vs first_hop!)
log("\n1E. Start-Swap & End-Swap Currency Attribution (when ORDERING_BIC8 != h1 and home currencies differ):")
rows_1e_start = con.execute("""
SELECT
  count(*) AS n,
  100.0 * avg(CASE WHEN p.CURRENCY_CODE = ho.home_ccy THEN 1.0 ELSE 0.0 END) AS pct_ordering_bic,
  100.0 * avg(CASE WHEN p.CURRENCY_CODE = h1.home_ccy THEN 1.0 ELSE 0.0 END) AS pct_first_hop,
  100.0 * avg(CASE WHEN p.CURRENCY_CODE = hl.home_ccy THEN 1.0 ELSE 0.0 END) AS pct_last_hop
FROM p
JOIN cc_home ho ON p.o_cc = ho.cc
JOIN cc_home h1 ON substr(p.hops[1], 5, 2) = h1.cc
JOIN cc_home hl ON substr(p.hops[len(p.hops)], 5, 2) = hl.cc
WHERE p.anom = 'NONE' AND NOT p.has_gap
  AND p.ORDERING_BIC8 != p.hops[1]
  AND ho.home_ccy != h1.home_ccy AND ho.home_ccy != hl.home_ccy AND h1.home_ccy != hl.home_ccy
""").fetchone()
log(f"  START-SWAPPED (n={rows_1e_start[0]:,}, all 3 home ccys distinct): P(ORDERING_BIC8 ccy)={rows_1e_start[1]:.3f}% | P(first_hop ccy)={rows_1e_start[2]:.3f}% | P(last_hop ccy)={rows_1e_start[3]:.3f}%")

rows_1e_end = con.execute("""
SELECT
  count(*) AS n,
  100.0 * avg(CASE WHEN p.CURRENCY_CODE = hb.home_ccy THEN 1.0 ELSE 0.0 END) AS pct_benef_bic,
  100.0 * avg(CASE WHEN p.CURRENCY_CODE = hl.home_ccy THEN 1.0 ELSE 0.0 END) AS pct_last_hop,
  100.0 * avg(CASE WHEN p.CURRENCY_CODE = h1.home_ccy THEN 1.0 ELSE 0.0 END) AS pct_first_hop
FROM p
JOIN cc_home hb ON p.b_cc = hb.cc
JOIN cc_home h1 ON substr(p.hops[1], 5, 2) = h1.cc
JOIN cc_home hl ON substr(p.hops[len(p.hops)], 5, 2) = hl.cc
WHERE p.anom = 'NONE' AND NOT p.has_gap
  AND p.BENEFICIARY_BIC8 != p.hops[len(p.hops)]
  AND hb.home_ccy != hl.home_ccy AND hb.home_ccy != h1.home_ccy AND h1.home_ccy != hl.home_ccy
""").fetchone()
log(f"  END-SWAPPED   (n={rows_1e_end[0]:,}, all 3 home ccys distinct): P(BENEFICIARY_BIC8 ccy)={rows_1e_end[1]:.3f}% | P(last_hop ccy)={rows_1e_end[2]:.3f}% | P(first_hop ccy)={rows_1e_end[3]:.3f}%")
log(f"[V1 finished in {time.time()-t1:.1f}s]")


# ==============================================================================
# V2 & V3: COVERED EDGE ATTACHMENT, NOISE, 3 SPEED TIERS & SLOW-BANK LAW (R1-03, R1-04)
# ==============================================================================
t2 = time.time()
log("\n" + "="*80)
log("V2 & V3: INDEPENDENT VALIDATION OF R1-03 & R1-04 (COVERED DELAY, NOISE, TIERS, SLOW LAW)")
log("="*80)

# Build Covered pair table independently
con.execute("""
CREATE OR REPLACE TEMP TABLE pair_cov AS
SELECT
  ORDERING_BIC8 AS u,
  BENEFICIARY_BIC8 AS v,
  count(*) AS n_nd,
  sum(CASE WHEN TRANSACTION_TYPE_CODE = 'Covered' THEN 1 ELSE 0 END) AS n_cov,
  sum(CASE WHEN TRANSACTION_TYPE_CODE = 'Indirect' THEN 1 ELSE 0 END) AS n_ind,
  (sum(CASE WHEN TRANSACTION_TYPE_CODE = 'Covered' THEN 1 ELSE 0 END) > 0) AS is_cov
FROM p
WHERE anom = 'NONE' AND TRANSACTION_TYPE_CODE IN ('Covered', 'Indirect')
GROUP BY 1, 2
""")
cov_summary = con.execute("""
SELECT count(*), sum(CASE WHEN is_cov THEN 1 ELSE 0 END),
       sum(CASE WHEN n_cov > 0 AND n_ind > 0 THEN 1 ELSE 0 END)
FROM pair_cov
""").fetchone()
log(f"Pair Covered table: {cov_summary[0]:,} pairs with >=1 non-direct, {cov_summary[1]:,} Covered ({100*cov_summary[1]/cov_summary[0]:.3f}%), {cov_summary[2]} mixed")

# Independent bank speed table from Indirect-only direct payments (unswapped)
con.execute("""
CREATE OR REPLACE TEMP TABLE direct_clean AS
SELECT
  p.hops[1] AS u,
  p.hops[2] AS v,
  p.TOTAL_DURATION AS dur,
  p.is_jul,
  coalesce(pc.is_cov, FALSE) AS known_cov,
  (pc.u IS NOT NULL) AS has_nd
FROM p
LEFT JOIN pair_cov pc ON p.hops[1] = pc.u AND p.hops[2] = pc.v
WHERE p.anom = 'NONE' AND p.path_len = 2 AND NOT p.has_gap
  AND p.ORDERING_BIC8 = p.hops[1] AND p.BENEFICIARY_BIC8 = p.hops[2]
""")

# Classify bank speed using q05 on known-Indirect direct payments
con.execute("""
CREATE OR REPLACE TEMP TABLE bank_spd AS
WITH bank_durs AS (
  SELECT u AS bic, dur FROM direct_clean WHERE has_nd AND NOT known_cov
  UNION ALL
  SELECT v AS bic, dur FROM direct_clean WHERE has_nd AND NOT known_cov
)
SELECT
  bic,
  count(*) AS n_ind_dir,
  quantile_cont(dur, 0.05) AS q05,
  quantile_cont(dur, 0.50) AS q50,
  (quantile_cont(dur, 0.05) > 100) AS is_slow
FROM bank_durs
GROUP BY 1
HAVING count(*) >= 20
""")
spd_cnt = con.execute("SELECT is_slow, count(*) FROM bank_spd GROUP BY 1 ORDER BY 1").fetchall()
log(f"Bank speed table (>=20 known-Indirect direct tx): {spd_cnt}")

# V2A: Independent 3-hop all-fast Covered attachment test
log("\n2A. Independent 3-hop all-fast Covered attachment test (plus Jul-only holdout check):")
rows_2a = con.execute("""
SELECT
  coalesce(pAB.is_cov, FALSE) AS cov_AB,
  coalesce(pAX.is_cov, FALSE) AS cov_AX,
  coalesce(pXB.is_cov, FALSE) AS cov_XB,
  count(*) AS n_all,
  median(p.TOTAL_DURATION) AS med_all,
  avg(p.TOTAL_DURATION) AS mean_all,
  median(CASE WHEN p.is_jul THEN p.TOTAL_DURATION END) AS med_jul
FROM p
JOIN bank_spd s1 ON p.hops[1] = s1.bic AND NOT s1.is_slow
JOIN bank_spd s2 ON p.hops[2] = s2.bic AND NOT s2.is_slow
JOIN bank_spd s3 ON p.hops[3] = s3.bic AND NOT s3.is_slow
LEFT JOIN pair_cov pAB ON p.hops[1] = pAB.u AND p.hops[3] = pAB.v
LEFT JOIN pair_cov pAX ON p.hops[1] = pAX.u AND p.hops[2] = pAX.v
LEFT JOIN pair_cov pXB ON p.hops[2] = pXB.u AND p.hops[3] = pXB.v
WHERE p.anom = 'NONE' AND p.path_len = 3 AND NOT p.has_gap
  AND p.ORDERING_BIC8 = p.hops[1] AND p.BENEFICIARY_BIC8 = p.hops[3]
  AND pAB.u IS NOT NULL AND pAX.u IS NOT NULL AND pXB.u IS NOT NULL
GROUP BY 1, 2, 3
ORDER BY 1, 2, 3
""").fetchall()
ptable(["cov_AB", "cov_AX", "cov_XB", "n_all", "med_all", "mean_all", "med_jul"], rows_2a)

# V2B: DIRECT-ONLY PAIRS (n_nd = 0) — Do direct-only pairs ALSO have hidden Covered delays?!
log("\n2B. ADVERSARIAL CHECK: Fast-fast direct pairs with ZERO non-direct payments (has_nd=False, n_dir>=10):")
rows_2b = con.execute("""
WITH pair_stats AS (
  SELECT d.u, d.v, d.has_nd, d.known_cov,
         count(*) AS n, min(d.dur) AS pmin, median(d.dur) AS pmed, stddev_samp(d.dur) AS psd
  FROM direct_clean d
  JOIN bank_spd su ON d.u = su.bic AND NOT su.is_slow
  JOIN bank_spd sv ON d.v = sv.bic AND NOT sv.is_slow
  GROUP BY 1, 2, 3, 4
  HAVING count(*) >= 10
)
SELECT
  CASE WHEN NOT has_nd THEN 'Direct-Only (n_nd=0)'
       WHEN known_cov THEN 'Known Covered (n_nd>=1)'
       ELSE 'Known Indirect (n_nd>=1)' END AS grp,
  count(*) AS n_pairs,
  sum(CASE WHEN pmed > 80 THEN 1 ELSE 0 END) AS n_med_gt80,
  100.0 * avg(CASE WHEN pmed > 80 THEN 1.0 ELSE 0.0 END) AS pct_med_gt80,
  sum(CASE WHEN pmin > 80 THEN 1 ELSE 0 END) AS n_min_gt80,
  100.0 * avg(CASE WHEN pmin > 80 THEN 1.0 ELSE 0.0 END) AS pct_min_gt80,
  median(pmed) AS med_of_pmed,
  median(psd) AS med_within_sd
FROM pair_stats
GROUP BY 1
ORDER BY 1
""").fetchall()
ptable(["group", "n_pairs", "n_med>80", "pct_med>80%", "n_min>80", "pct_min>80%", "med(pmed)", "med(sd)"], rows_2b)

# V2C: CRITICAL CHECK FOR R1-04 MEDIUM TIER — Is the Medium (~10-20s) tier REAL or Direct-Only Covered Contamination?!
log("\n2C. ADVERSARIAL CHECK: Is the Medium (~10-20s) Fast-Bank Tier REAL or Direct-Only Covered Contamination?")
# Fit OLS ONLY on known-Indirect fast-fast pairs (has_nd=True AND NOT known_cov) AND ALSO filter pmed <= 80s!
pair_ols_data = con.execute("""
SELECT d.u, d.v,
       count(*) AS n,
       avg(d.dur) AS mean_dur,
       median(d.dur) AS med_dur,
       sum(CASE WHEN NOT d.is_jul THEN 1 ELSE 0 END) AS n_tr,
       avg(CASE WHEN NOT d.is_jul THEN d.dur END) AS mean_tr,
       sum(CASE WHEN d.is_jul THEN 1 ELSE 0 END) AS n_ju,
       avg(CASE WHEN d.is_jul THEN d.dur END) AS mean_ju
FROM direct_clean d
JOIN bank_spd su ON d.u = su.bic AND NOT su.is_slow
JOIN bank_spd sv ON d.v = sv.bic AND NOT sv.is_slow
WHERE d.has_nd AND NOT d.known_cov
GROUP BY 1, 2
HAVING count(*) >= 5
""").fetchall()

# Count bank degrees and solve weighted OLS (both full and Apr-Jun vs Jul)
from collections import defaultdict
bank_cnt = defaultdict(int)
for row in pair_ols_data:
    bank_cnt[row[0]] += row[2]
    bank_cnt[row[1]] += row[2]
fast_bics = sorted([b for b, c in bank_cnt.items() if c >= 200])
bic_idx = {b: i for i, b in enumerate(fast_bics)}
nb = len(fast_bics)

def solve_fast_ols(rows, col_n, col_mean, max_med=None):
    # Weighted least squares: d_u + d_v + mu_n = mean_dur
    # Normal equations: (A^T W A) x = A^T W y
    K = nb + 1
    ATA = np.zeros((K, K), dtype=np.float64)
    ATy = np.zeros(K, dtype=np.float64)
    used = 0
    for r in rows:
        u, v = r[0], r[1]
        if u not in bic_idx or v not in bic_idx:
            continue
        if max_med is not None and r[4] > max_med:
            continue
        w = r[col_n]
        y = r[col_mean]
        if w is None or y is None or w < 3:
            continue
        iu, iv = bic_idx[u], bic_idx[v]
        # add w * (e_u + e_v + e_c)(...)^T
        for a in (iu, iv, nb):
            ATy[a] += w * y
            for b in (iu, iv, nb):
                ATA[a, b] += w
        used += 1
    # Regularize tiny ridge to handle disconnected components
    ATA += np.eye(K) * 1e-6
    x = np.linalg.solve(ATA, ATy)
    return x[:nb], x[nb], used

d_full, mu_full, n_used = solve_fast_ols(pair_ols_data, 2, 3, max_med=None)
d_clean80, mu_clean80, n_used80 = solve_fast_ols(pair_ols_data, 2, 3, max_med=80.0)
d_tr, mu_tr, _ = solve_fast_ols(pair_ols_data, 5, 6, max_med=80.0)
d_ju, mu_ju, _ = solve_fast_ols(pair_ols_data, 7, 8, max_med=80.0)

r_tr_ju = np.corrcoef(d_tr, d_ju)[0, 1]
mae_tr_ju = np.mean(np.abs(d_tr - d_ju))
log(f"  Solved fast-bank OLS (nb={nb} banks with >=200 known-Indirect tx, {n_used:,} pairs; med<=80s: {n_used80:,} pairs):")
log(f"  Full: E[noise]={mu_full:.3f}s | Clean(med<=80): E[noise]={mu_clean80:.3f}s | Apr-Jun vs Jul bank delay corr r = {r_tr_ju:.5f}, MAE = {mae_tr_ju:.3f}s")
bins_str = []
edges = [0, 1, 2, 3, 5, 10, 20, 40, 60, 100, 999]
for a, b in zip(edges[:-1], edges[1:]):
    c = int(np.sum((d_clean80 >= a) & (d_clean80 < b)))
    bins_str.append(f"[{a}-{b}):{c}")
log("  Clean(med<=80) fast-bank histogram: " + ", ".join(bins_str))

# Check individual pairs of Medium-tier banks (d_clean80 in [10, 30]s) paired with Instant-tier banks (d_clean80 < 2.0s)!
med_bics = {fast_bics[i]: d_clean80[i] for i in range(nb) if 10.0 <= d_clean80[i] <= 30.0}
inst_bics = {fast_bics[i]: d_clean80[i] for i in range(nb) if 0.5 <= d_clean80[i] <= 2.0}
med_pair_res = []
inst_pair_res = []
for r in pair_ols_data:
    u, v, n, m, med = r[0], r[1], r[2], r[3], r[4]
    if n >= 20:
        if u in med_bics and v in inst_bics:
            med_pair_res.append(med - inst_bics[v] - 8.0) # med of Gamma(2,5) is ~8.4s
        elif v in med_bics and u in inst_bics:
            med_pair_res.append(med - inst_bics[u] - 8.0)
        elif u in inst_bics and v in inst_bics:
            inst_pair_res.append(med - inst_bics[u] - inst_bics[v])
log(f"  Direct pair-level verification of Medium-tier banks (n_med_banks={len(med_bics)}, n_inst_banks={len(inst_bics)}):")
log(f"    (Instant, Instant) pairs (n={len(inst_pair_res):,}): median(pair_med - d_u - d_v) = {np.median(inst_pair_res):.2f}s, p10={np.percentile(inst_pair_res,10):.2f}s, p90={np.percentile(inst_pair_res,90):.2f}s")
log(f"    (Medium, Instant)  pairs (n={len(med_pair_res):,}): median(pair_med - d_inst - 8s) = {np.median(med_pair_res):.2f}s, p10={np.percentile(med_pair_res,10):.2f}s, p90={np.percentile(med_pair_res,90):.2f}s, pct>8s={100*np.mean(np.array(med_pair_res)>8):.2f}%")

# V2D: SAME-EDGE CROSS-PATH IDENTITY PROOF & UNIFORM[0, 600] TEST + TEMPORAL STABILITY
log("\n2D. Same-Edge Cross-Path Identity Proof (direct u;v vs internal hop u;v;w or w;u;v) + U[0,600] KS + Temporal Stability:")
fast_map = {fast_bics[i]: float(d_clean80[i]) for i in range(nb)}
con.execute("CREATE OR REPLACE TEMP TABLE fast_delay (bic VARCHAR, d DOUBLE)")
con.executemany("INSERT INTO fast_delay VALUES (?, ?)", list(fast_map.items()))

cov_edges_dir = con.execute(f"""
SELECT
  d.u, d.v,
  count(*) AS n_dir,
  avg(d.dur) - fu.d - fv.d - {mu_clean80} AS d_edge_all,
  avg(CASE WHEN NOT d.is_jul THEN d.dur END) - fu.d - fv.d - {mu_clean80} AS d_edge_tr,
  avg(CASE WHEN d.is_jul THEN d.dur END) - fu.d - fv.d - {mu_clean80} AS d_edge_ju,
  sum(CASE WHEN NOT d.is_jul THEN 1 ELSE 0 END) AS n_tr,
  sum(CASE WHEN d.is_jul THEN 1 ELSE 0 END) AS n_ju
FROM direct_clean d
JOIN fast_delay fu ON d.u = fu.bic
JOIN fast_delay fv ON d.v = fv.bic
WHERE d.known_cov
GROUP BY 1, 2, fu.d, fv.d
HAVING count(*) >= 10
""").fetchall()
d_edges = np.array([r[3] for r in cov_edges_dir])
ks_u600 = stats.kstest(d_edges, "uniform", args=(0.0, 600.0))
tr_ju_pairs = [(r[4], r[5]) for r in cov_edges_dir if r[6] >= 5 and r[7] >= 5]
r_edge_tj = np.corrcoef([x[0] for x in tr_ju_pairs], [x[1] for x in tr_ju_pairs])[0, 1]
mae_edge_tj = np.mean([abs(x[0] - x[1]) for x in tr_ju_pairs])
log(f"  Covered fast-fast direct edges (n={len(d_edges):,}): min={np.min(d_edges):.1f}s, p05={np.percentile(d_edges,5):.1f}s, med={np.median(d_edges):.1f}s, mean={np.mean(d_edges):.1f}s, p95={np.percentile(d_edges,95):.1f}s, max={np.max(d_edges):.1f}s, std={np.std(d_edges):.1f}s (U[0,600] theory: mean=300, std=173.2)")
log(f"  KS test vs Uniform[0, 600s]: D={ks_u600.statistic:.5f}, p={ks_u600.pvalue:.5f}")
log(f"  Apr-Jun vs Jul temporal stability on {len(tr_ju_pairs):,} Covered edges: r={r_edge_tj:.6f}, MAE={mae_edge_tj:.2f}s")

# Cross-path identity: compare d_edge on direct (u;v) vs internal hop in 3-hop (u;v;w where (v,w) NOT cov, or w;u;v where (w,u) NOT cov)
dir_edge_dict = {(r[0], r[1]): r[3] for r in cov_edges_dir}
internal_edges = con.execute(f"""
WITH h3 AS (
  SELECT
    p.hops[1] AS a, p.hops[2] AS x, p.hops[3] AS b,
    p.TOTAL_DURATION AS dur,
    fa.d AS da, fx.d AS dx, fb.d AS db,
    coalesce(pAX.is_cov, FALSE) AS cAX,
    coalesce(pXB.is_cov, FALSE) AS cXB
  FROM p
  JOIN fast_delay fa ON p.hops[1] = fa.bic
  JOIN fast_delay fx ON p.hops[2] = fx.bic
  JOIN fast_delay fb ON p.hops[3] = fb.bic
  LEFT JOIN pair_cov pAX ON p.hops[1] = pAX.u AND p.hops[2] = pAX.v
  LEFT JOIN pair_cov pXB ON p.hops[2] = pXB.u AND p.hops[3] = pXB.v
  WHERE p.anom = 'NONE' AND p.path_len = 3 AND NOT p.has_gap
    AND ( (coalesce(pAX.is_cov, FALSE) AND NOT coalesce(pXB.is_cov, FALSE))
       OR (NOT coalesce(pAX.is_cov, FALSE) AND coalesce(pXB.is_cov, FALSE)) )
)
SELECT
  CASE WHEN cAX THEN a ELSE x END AS u,
  CASE WHEN cAX THEN x ELSE b END AS v,
  count(*) AS n_int,
  avg(dur - da - dx - fb_fix) AS d_edge_int
FROM (SELECT *, db AS fb_fix FROM h3)
GROUP BY 1, 2
HAVING count(*) >= 5
""").fetchall()
matched_x = []; matched_y = []
for u, v, n_int, d_int in internal_edges:
    if (u, v) in dir_edge_dict:
        matched_x.append(dir_edge_dict[(u, v)])
        matched_y.append(d_int - mu_clean80)
matched_x = np.array(matched_x); matched_y = np.array(matched_y)
r_cross = np.corrcoef(matched_x, matched_y)[0, 1]
mae_cross = np.mean(np.abs(matched_x - matched_y))
bias_cross = np.mean(matched_y - matched_x)
log(f"  SAME-EDGE CROSS-PATH IDENTITY PROOF (n={len(matched_x):,} Covered edges seen in BOTH direct k=2 and internal k=3):")
log(f"    Pearson r(direct, internal) = {r_cross:.6f} | MAE = {mae_cross:.2f}s | Mean bias (internal - direct) = {bias_cross:+.2f}s")

# V2E: Gap ('...') duration check on A;...;B (all-fast visible)
log("\n2E. Duration of Masked Hop ('...') on A;...;B (both visible endpoints fast):")
rows_2e = con.execute("""
SELECT
  coalesce(pc.is_cov, FALSE) AS cov_AB,
  count(*) AS n,
  quantile_cont(p.TOTAL_DURATION, 0.10) AS q10,
  median(p.TOTAL_DURATION) AS med,
  quantile_cont(p.TOTAL_DURATION, 0.90) AS q90,
  avg(p.TOTAL_DURATION) AS mean_dur
FROM p
JOIN bank_spd s1 ON p.hops[1] = s1.bic AND NOT s1.is_slow
JOIN bank_spd s3 ON p.hops[3] = s3.bic AND NOT s3.is_slow
LEFT JOIN pair_cov pc ON p.hops[1] = pc.u AND p.hops[3] = pc.v
WHERE p.anom = 'NONE' AND p.path_len = 3 AND p.hops[2] = '...'
GROUP BY 1 ORDER BY 1
""").fetchall()
ptable(["cov_AB", "n", "q10", "med", "q90", "mean_dur"], rows_2e)

# V3A: Within-pair SD on fixed (slow, fast) Indirect pairs vs (fast, fast) Indirect pairs!
log("\n3A. Within-Pair SD Check: Fixed (Slow, Fast) vs (Fast, Fast) Known-Indirect Direct Pairs (n>=20):")
rows_3a = con.execute("""
WITH ps AS (
  SELECT d.u, d.v, su.is_slow AS su_s, sv.is_slow AS sv_s,
         count(*) AS n, stddev_samp(d.dur) AS sd, median(d.dur) AS med
  FROM direct_clean d
  JOIN bank_spd su ON d.u = su.bic
  JOIN bank_spd sv ON d.v = sv.bic
  WHERE d.has_nd AND NOT d.known_cov
  GROUP BY 1, 2, 3, 4
  HAVING count(*) >= 20
)
SELECT
  CASE WHEN NOT su_s AND NOT sv_s THEN 'Fast-Fast'
       WHEN su_s AND sv_s THEN 'Slow-Slow'
       ELSE 'Slow-Fast' END AS pair_spd,
  count(*) AS n_pairs,
  median(sd) AS med_within_pair_sd,
  avg(sd) AS mean_within_pair_sd,
  quantile_cont(sd, 0.90) AS q90_within_pair_sd
FROM ps
GROUP BY 1 ORDER BY 1
""").fetchall()
ptable(["pair_speed", "n_pairs", "med_within_pair_sd", "mean_within_pair_sd", "q90_within_pair_sd"], rows_3a)

# V3B: Exact Discrete PMF Check of Per-Payment Noise vs round(Gamma(2, 5)) and floor(Gamma(2, 5))
log("\n3B. Exact Discrete PMF Check of Per-Payment Noise (fixed high-volume Fast-Fast Indirect pairs, n>=500):")
noise_vals = con.execute("""
WITH big_pairs AS (
  SELECT d.u, d.v, min(d.dur) AS base_min
  FROM direct_clean d
  JOIN bank_spd su ON d.u = su.bic AND NOT su.is_slow
  JOIN bank_spd sv ON d.v = sv.bic AND NOT sv.is_slow
  WHERE d.has_nd AND NOT d.known_cov
  GROUP BY 1, 2
  HAVING count(*) >= 500
)
SELECT (d.dur - bp.base_min) AS res
FROM direct_clean d
JOIN big_pairs bp ON d.u = bp.u AND d.v = bp.v
""").fetchnumpy()["res"]
noise_vals = noise_vals.astype(int)
log(f"  n={len(noise_vals):,}: mean={np.mean(noise_vals):.4f}s, std={np.std(noise_vals, ddof=1):.4f}s, skew={stats.skew(noise_vals):.4f}, kurt={stats.kurtosis(noise_vals):.4f}")
# Compare discrete PMF for k=0..40 against round(Gamma(2,5)) vs floor(Gamma(2,5))
obs_cnt = np.bincount(np.clip(noise_vals, 0, 41), minlength=42)
obs_p = obs_cnt / len(noise_vals)
# Theoretical round(Gamma(2,5)): P(k=0)=CDF(0.5), P(k)=CDF(k+0.5)-CDF(k-0.5)
g = stats.gamma(a=2.0, scale=5.0)
p_round = np.array([g.cdf(0.5)] + [g.cdf(k+0.5) - g.cdf(k-0.5) for k in range(1, 41)] + [1 - g.cdf(40.5)])
p_floor = np.array([g.cdf(k+1.0) - g.cdf(k) for k in range(0, 41)] + [1 - g.cdf(41.0)])
tv_round = 0.5 * np.sum(np.abs(obs_p - p_round))
tv_floor = 0.5 * np.sum(np.abs(obs_p - p_floor))
log(f"  Total Variation Distance (0..40+): vs round(Gamma(2,5)) = {tv_round:.5f} | vs floor(Gamma(2,5)) = {tv_floor:.5f}")
log("  First 10 integer bins [k: obs% vs round% vs floor%]: " +
    ", ".join(f"{k}:{100*obs_p[k]:.2f}/{100*p_round[k]:.2f}/{100*p_floor[k]:.2f}" for k in range(10)))

# V3C: Slow-Bank Distribution — PROPER LEFT-TRUNCATED MLE (X > 120s) to eliminate truncation bias!
log("\n3C. Slow-Bank Delay Distribution — Proper Left-Truncated MLE (X > 120s) to Test Weibull vs Gamma(2) Without Truncation Bias:")
slow_delays = con.execute(f"""
WITH raw AS (
  SELECT d.u AS slow_bic, d.dur - fv.d - {mu_clean80} AS est_d
  FROM direct_clean d
  JOIN bank_spd su ON d.u = su.bic AND su.is_slow
  JOIN fast_delay fv ON d.v = fv.bic
  WHERE d.has_nd AND NOT d.known_cov
  UNION ALL
  SELECT d.v AS slow_bic, d.dur - fu.d - {mu_clean80} AS est_d
  FROM direct_clean d
  JOIN bank_spd sv ON d.v = sv.bic AND sv.is_slow
  JOIN fast_delay fu ON d.u = fu.bic
  WHERE d.has_nd AND NOT d.known_cov
)
SELECT slow_bic, count(*) AS n, median(est_d) AS med_d, avg(est_d) AS mean_d
FROM raw
GROUP BY 1
HAVING count(*) >= 10
""").fetchall()
sd_arr = np.array([r[3] for r in slow_delays])
sd_trunc = sd_arr[sd_arr > 120.0]
log(f"  Slow banks with >=10 clean Indirect fast-partner tx: total={len(sd_arr):,}, >120s={len(sd_trunc):,}")
log(f"  Summary (>120s): mean={np.mean(sd_trunc):.2f}s, std={np.std(sd_trunc):.2f}s, med={np.median(sd_trunc):.2f}s, min={np.min(sd_trunc):.1f}s, max={np.max(sd_trunc):.1f}s")

from scipy.optimize import minimize
def fit_left_trunc(name, dist, x0, bounds, x, T=120.0, fixed_shape=None):
    def nll(params):
        if fixed_shape is not None:
            sc = params[0]
            args = (fixed_shape,)
            kw = {"loc": 0.0, "scale": sc}
        else:
            sh, sc = params
            args = (sh,)
            kw = {"loc": 0.0, "scale": sc}
        sf_T = dist.sf(T, *args, **kw)
        if sf_T <= 1e-12:
            return 1e12
        ll = np.sum(dist.logpdf(x, *args, **kw)) - len(x) * math.log(sf_T)
        return -ll
    res = minimize(nll, x0, bounds=bounds, method="L-BFGS-B")
    k_par = len(x0)
    ll = -res.fun
    aic = 2 * k_par - 2 * ll
    if fixed_shape is not None:
        args = (fixed_shape,); kw = {"loc": 0.0, "scale": res.x[0]}
        pstr = f"shape={fixed_shape} (fixed), scale={res.x[0]:.2f}s"
    else:
        args = (res.x[0],); kw = {"loc": 0.0, "scale": res.x[1]}
        pstr = f"shape={res.x[0]:.4f}, scale={res.x[1]:.2f}s"
    # Truncated CDF for KS
    sf_T = dist.sf(T, *args, **kw)
    cdf_T = 1.0 - sf_T
    tcdf = lambda v: (dist.cdf(v, *args, **kw) - cdf_T) / sf_T
    ks = stats.kstest(x, tcdf)
    return (name, ks.statistic, ks.pvalue, ll, aic, pstr)

trunc_fits = [
    fit_left_trunc("Weibull(loc=0, trunc>120)", stats.weibull_min, [1.5, 1800.0], [(0.5, 5.0), (500, 5000)], sd_trunc),
    fit_left_trunc("Gamma(free, loc=0, trunc>120)", stats.gamma, [1.8, 900.0], [(0.5, 5.0), (200, 3000)], sd_trunc),
    fit_left_trunc("Gamma(k=2, loc=0, trunc>120)", stats.gamma, [815.0], [(200, 3000)], sd_trunc, fixed_shape=2.0),
    fit_left_trunc("LogNormal(loc=0, trunc>120)", stats.lognorm, [0.8, 1200.0], [(0.2, 3.0), (200, 4000)], sd_trunc),
]
ptable(["Truncated_Model", "KS_D", "KS_p", "LogLik", "AIC", "Params"], trunc_fits)
log(f"[V2 & V3 finished in {time.time()-t2:.1f}s]")


# ==============================================================================
# V4: ROUNDING ALGORITHM & NON-USD 38.3% vs 35.7% DISCREPANCY (R1-05)
# ==============================================================================
t4 = time.time()
log("\n" + "="*80)
log("V4: INDEPENDENT VALIDATION OF R1-05 (ROUNDING & NON-USD DISCREPANCY)")
log("="*80)

# 4A. USD rounding across mag=3, 4, 5 AND Apr-Jun vs Jul
log("\n4A. USD mag=4 disjoint divisor-density verification + Apr-Jun vs Jul stability:")
rows_4a = con.execute("""
WITH u4 AS (
  SELECT CAST(round(USD_AMOUNT * 100) AS BIGINT) AS c, is_jul
  FROM p
  WHERE anom = 'NONE' AND CURRENCY_CODE = 'USD'
    AND USD_AMOUNT >= 10000 AND USD_AMOUNT < 100000
),
cls AS (
  SELECT is_jul,
    CASE
      WHEN c % 100 != 0 THEN 'cents'
      WHEN (c/100) % 5 != 0 THEN 'w_not5'
      WHEN (c/100) % 10 != 0 AND (c/100) % 25 != 0 THEN '5_only'
      WHEN (c/100) % 25 != 0 AND (c/100) % 50 != 0 AND (c/100) % 100 != 0 THEN '10_only'
      WHEN (c/100) % 50 != 0 AND (c/100) % 250 != 0 THEN '25_only'
      WHEN (c/100) % 100 != 0 AND (c/100) % 250 != 0 THEN '50_only'
      WHEN (c/100) % 250 != 0 AND (c/100) % 500 != 0 AND (c/100) % 1000 != 0 THEN '100_only'
      WHEN (c/100) % 500 != 0 AND (c/100) % 1000 != 0 THEN '250_only'
      WHEN (c/100) % 1000 != 0 AND (c/100) % 2500 != 0 THEN '500_only'
      WHEN (c/100) % 2500 != 0 AND (c/100) % 5000 != 0 AND (c/100) % 10000 != 0 THEN '1000_only'
      WHEN (c/100) % 5000 != 0 THEN '2500_only'
      WHEN (c/100) % 10000 != 0 AND (c/100) % 25000 != 0 THEN '5000_only(ex25k)'
      WHEN (c/100) % 25000 = 0 AND (c/100) % 50000 != 0 THEN '25000_only(25k/75k)'
      WHEN (c/100) % 50000 = 0 THEN '50000'
      ELSE '10000_only(ex50k)'
    END AS bucket
  FROM u4
)
SELECT bucket,
       count(*) AS n,
       100.0 * count(*) / sum(count(*)) OVER () AS pct_all,
       100.0 * sum(CASE WHEN NOT is_jul THEN 1 ELSE 0 END) / sum(sum(CASE WHEN NOT is_jul THEN 1 ELSE 0 END)) OVER () AS pct_tr,
       100.0 * sum(CASE WHEN is_jul THEN 1 ELSE 0 END) / sum(sum(CASE WHEN is_jul THEN 1 ELSE 0 END)) OVER () AS pct_jul
FROM cls
GROUP BY 1 ORDER BY n DESC
""").fetchall()
ptable(["bucket", "n", "pct_all%", "pct_AprJun%", "pct_Jul%"], rows_4a)

# 4B. Resolve the EUR/GBP/CHF 38.30% vs 35.69% discrepancy!
# First recover exact daily FX rates for EUR, GBP, CHF, JPY, KRW from top repeated exact USD amounts
log("\n4B. Resolving Non-USD Rounding Discrepancy (Analyst JSON 38.30% vs txt 35.69%):")
for ccy_chk, big_local in [('EUR', 10000.0), ('GBP', 10000.0), ('CHF', 10000.0)]:
    # Find daily FX rate by finding the modal USD_AMOUNT per UTC date near expected big_local * rate
    # Even simpler & exact: take the most frequent USD_AMOUNT >= 5000 on each UTC date, check ratios across consecutive days,
    # OR find the single most frequent USD_AMOUNT per day that corresponds to 10,000 local units (since 1*10^4 is #1 mode!)
    fx_rows = con.execute(f"""
    WITH day_modes AS (
      SELECT
        date_trunc('day', ts) AS dt,
        USD_AMOUNT,
        count(*) AS cnt,
        row_number() OVER (PARTITION BY date_trunc('day', ts) ORDER BY count(*) DESC) AS rn
      FROM p
      WHERE anom = 'NONE' AND CURRENCY_CODE = '{ccy_chk}'
        AND USD_AMOUNT BETWEEN 7000 AND 16000
      GROUP BY 1, 2
    )
    SELECT dt, USD_AMOUNT / 10000.0 AS fx_rate, cnt
    FROM day_modes WHERE rn = 1
    ORDER BY dt
    """).fetchall()
    con.execute("CREATE OR REPLACE TEMP TABLE tmp_fx (dt TIMESTAMP, fx DOUBLE)")
    con.executemany("INSERT INTO tmp_fx VALUES (?, ?)", [(r[0], r[1]) for r in fx_rows])
    # Check whole% across ALL amounts vs USD_AMOUNT >= $100 (where $0.01 USD quantization doesn't destroy local cent check)
    # and across tolerances eps in {0.01, 0.02, 0.05}
    res_chk = con.execute(f"""
    WITH x AS (
      SELECT p.USD_AMOUNT, p.USD_AMOUNT / f.fx AS loc
      FROM p JOIN tmp_fx f ON date_trunc('day', p.ts) = f.dt
      WHERE p.anom = 'NONE' AND p.CURRENCY_CODE = '{ccy_chk}'
    )
    SELECT
      count(*) AS n_all,
      100.0 * avg(CASE WHEN abs(loc - round(loc)) < 0.015 THEN 1.0 ELSE 0.0 END) AS whole_tol015_all,
      100.0 * avg(CASE WHEN abs(loc - round(loc)) < 0.05  THEN 1.0 ELSE 0.0 END) AS whole_tol05_all,
      100.0 * avg(CASE WHEN USD_AMOUNT >= 100 THEN (CASE WHEN abs(loc - round(loc)) < 0.015 THEN 1.0 ELSE 0.0 END) END) AS whole_tol015_ge100,
      100.0 * avg(CASE WHEN USD_AMOUNT >= 100 THEN (CASE WHEN abs(loc - round(loc)) < 0.03  THEN 1.0 ELSE 0.0 END) END) AS whole_tol03_ge100,
      100.0 * avg(CASE WHEN USD_AMOUNT >= 1000 THEN (CASE WHEN abs(loc - round(loc)) < 0.03  THEN 1.0 ELSE 0.0 END) END) AS whole_tol03_ge1000,
      100.0 * avg(CASE WHEN USD_AMOUNT >= 1000 THEN (CASE WHEN abs(loc/10.0 - round(loc/10.0)) < 0.005 THEN 1.0 ELSE 0.0 END) END) AS div10_ge1000
    FROM x
    """).fetchone()
    log(f"  {ccy_chk} (days={len(fx_rows)}, n={res_chk[0]:,}): all(tol .015)={res_chk[1]:.2f}%, all(tol .05)={res_chk[2]:.2f}% | >=$100(tol .015)={res_chk[3]:.2f}%, >=$100(tol .03)={res_chk[4]:.2f}% | >=$1k(tol .03)={res_chk[5]:.2f}%, div10(>=$1k)={res_chk[6]:.2f}%")
log(f"[V4 finished in {time.time()-t4:.1f}s]")


# ==============================================================================
# V5: AMOUNT GENERATOR, SPLIT-SAMPLE BANK TIER, USD-UNROUNDED SIGMA & ICC (R1-06)
# ==============================================================================
t5 = time.time()
log("\n" + "="*80)
log("V5: INDEPENDENT VALIDATION OF R1-06 (SPLIT-SAMPLE TIER, USD-UNROUNDED SIGMA, ICC)")
log("="*80)

# Step 1: Classify bank tier strictly on APR-JUN TRAIN ONLY (no July leakage!)
# Use countries with >=10 banks having >=30 train tx; demean within country & party pair!
bank_train_rows = con.execute("""
WITH adj AS (
  SELECT o_cc, ORDERING_BIC8 AS bic,
         ln(USD_AMOUNT) - 2.0*(ORDERING_TYPE='B')::INT - 2.0*(BENEFICIARY_TYPE='B')::INT AS y_adj
  FROM p
  WHERE anom = 'NONE' AND NOT is_jul AND USD_AMOUNT > 0
)
SELECT o_cc, bic, count(*) AS n, avg(y_adj) AS m
FROM adj
GROUP BY 1, 2
HAVING count(*) >= 30
""").fetchall()

by_cc = defaultdict(list)
for cc, bic, n, m in bank_train_rows:
    by_cc[cc].append((bic, n, m))

bank_tier_tr = {}
cc_alpha_tr = {}
for cc, blist in by_cc.items():
    if len(blist) < 10:
        continue
    ms = np.array([b[2] for b in blist])
    # 1D 2-means clustering strictly on Apr-Jun train
    c0, c1 = np.percentile(ms, 25), np.percentile(ms, 75)
    for _ in range(25):
        lbl = (np.abs(ms - c1) < np.abs(ms - c0)).astype(int)
        if np.sum(lbl == 0) == 0 or np.sum(lbl == 1) == 0:
            break
        c0 = np.mean(ms[lbl == 0]); c1 = np.mean(ms[lbl == 1])
    if c1 - c0 < 0.5:
        continue
    cc_alpha_tr[cc] = float(c0)
    for (bic, n, m), l in zip(blist, lbl):
        bank_tier_tr[bic] = int(l)

con.execute("CREATE OR REPLACE TEMP TABLE bt_train (bic VARCHAR, tier INT)")
con.executemany("INSERT INTO bt_train VALUES (?, ?)", list(bank_tier_tr.items()))
con.execute("CREATE OR REPLACE TEMP TABLE cc_elig (cc VARCHAR)")
con.executemany("INSERT INTO cc_elig VALUES (?)", [(c,) for c in cc_alpha_tr.keys()])

log(f"Train-only (Apr-Jun) bank tier classified: {len(bank_tier_tr):,} banks across {len(cc_alpha_tr)} countries (high-tier frac = {100*np.mean(list(bank_tier_tr.values())):.2f}%)")

# Step 2: Fixed-Effects OLS on JULY HOLDOUT ONLY (zero in-sample clustering bias!)
def run_fe_ols(where_clause, label):
    # Within-country demeaning for [tier, Bo, Bb] -> exact OLS
    res = con.execute(f"""
    WITH base AS (
      SELECT p.o_cc,
             ln(p.USD_AMOUNT) AS y,
             bt.tier::DOUBLE AS x1,
             (p.ORDERING_TYPE='B')::DOUBLE AS x2,
             (p.BENEFICIARY_TYPE='B')::DOUBLE AS x3
      FROM p
      JOIN bt_train bt ON p.ORDERING_BIC8 = bt.bic
      JOIN cc_elig ce ON p.o_cc = ce.cc
      WHERE p.anom = 'NONE' AND p.USD_AMOUNT > 0 AND ({where_clause})
    ),
    dm AS (
      SELECT
        y - avg(y) OVER (PARTITION BY o_cc) AS dy,
        x1 - avg(x1) OVER (PARTITION BY o_cc) AS d1,
        x2 - avg(x2) OVER (PARTITION BY o_cc) AS d2,
        x3 - avg(x3) OVER (PARTITION BY o_cc) AS d3
      FROM base
    )
    SELECT
      count(*) AS n,
      sum(d1*d1), sum(d1*d2), sum(d1*d3),
      sum(d2*d2), sum(d2*d3), sum(d3*d3),
      sum(d1*dy), sum(d2*dy), sum(d3*dy),
      sum(dy*dy)
    FROM dm
    """).fetchone()
    n = res[0]
    XTX = np.array([[res[1], res[2], res[3]], [res[2], res[4], res[5]], [res[3], res[5], res[6]]])
    XTy = np.array([res[7], res[8], res[9]])
    beta = np.linalg.solve(XTX, XTy)
    rss = res[10] - beta @ XTy
    s2 = rss / (n - len(cc_alpha_tr) - 3)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(XTX)))
    log(f"  {label} (n={n:,}): beta_tier={beta[0]:.5f}±{se[0]:.5f} | beta_Bo={beta[1]:.5f}±{se[1]:.5f} | beta_Bb={beta[2]:.5f}±{se[2]:.5f} | resid_sd={math.sqrt(s2):.5f}")
    return beta, math.sqrt(s2)

log("\n5A. STRICTLY OUT-OF-SAMPLE Fixed-Effects OLS (bank tiers from Apr-Jun ONLY -> evaluated on Jul Holdout ONLY):")
run_fe_ols("NOT p.is_jul", "Apr-Jun Train ")
run_fe_ols("p.is_jul", "Jul Holdout   ")

# Step 3: ADVERSARIAL CHECK — Why is residual SD = 2.0258 instead of 2.0000?!
# Check USD-only UNROUNDED vs USD-only ROUNDED vs NON-USD!
log("\n5B. ADVERSARIAL CHECK: Residual SD Decomposition (USD-Unrounded vs USD-Rounded vs Non-USD) on Jul Holdout:")
rows_5b = con.execute("""
WITH base AS (
  SELECT
    p.o_cc,
    p.CURRENCY_CODE,
    p.USD_AMOUNT,
    (CAST(round(p.USD_AMOUNT*100) AS BIGINT) % 100 != 0) AS has_cents,
    ln(p.USD_AMOUNT) - 1.0*bt.tier - 2.0*(p.ORDERING_TYPE='B')::INT - 2.0*(p.BENEFICIARY_TYPE='B')::INT AS raw_r
  FROM p
  JOIN bt_train bt ON p.ORDERING_BIC8 = bt.bic
  JOIN cc_elig ce ON p.o_cc = ce.cc
  WHERE p.anom = 'NONE' AND p.is_jul AND p.USD_AMOUNT > 0
),
cc_m AS (
  SELECT o_cc, avg(raw_r) AS alpha FROM base GROUP BY 1
),
eps AS (
  SELECT
    CASE WHEN b.CURRENCY_CODE='USD' AND b.has_cents THEN '1_USD_unrounded'
         WHEN b.CURRENCY_CODE='USD' AND NOT b.has_cents THEN '2_USD_rounded_whole'
         ELSE '3_NonUSD_all' END AS grp,
    b.raw_r - m.alpha AS e
  FROM base b JOIN cc_m m ON b.o_cc = m.o_cc
)
SELECT grp, count(*) AS n, avg(e) AS mean_e, stddev_samp(e) AS sd_e,
       skewness(e) AS skew_e, kurtosis(e) AS kurt_e
FROM eps GROUP BY 1 ORDER BY 1
""").fetchall()
ptable(["segment", "n", "mean_eps", "sd_eps", "skew_eps", "excess_kurt"], rows_5b)

# Step 4: Also check ALL-10M USD-unrounded vs USD-rounded AND check if there is residual BANK random effect inside (cc, tier)!
log("\n5C. Within-Bank Variance Component (is there any residual per-bank SD beyond 1.0*tier?) & Account ICC on Jul Holdout:")
bank_re = con.execute("""
WITH base AS (
  SELECT
    p.o_cc, p.ORDERING_BIC8 AS bic, bt.tier,
    ln(p.USD_AMOUNT) - 1.0*bt.tier - 2.0*(p.ORDERING_TYPE='B')::INT - 2.0*(p.BENEFICIARY_TYPE='B')::INT AS r
  FROM p
  JOIN bt_train bt ON p.ORDERING_BIC8 = bt.bic
  JOIN cc_elig ce ON p.o_cc = ce.cc
  WHERE p.anom = 'NONE' AND p.is_jul AND p.CURRENCY_CODE = 'USD'
    AND (CAST(round(p.USD_AMOUNT*100) AS BIGINT) % 100 != 0)
),
cc_m AS (SELECT o_cc, avg(r) AS a FROM base GROUP BY 1),
e AS (SELECT b.bic, b.r - m.a AS eps FROM base b JOIN cc_m m ON b.o_cc = m.o_cc),
agg AS (SELECT bic, count(*) AS ni, avg(eps) AS mi, var_samp(eps) AS vi FROM e GROUP BY 1 HAVING count(*) >= 20)
SELECT count(*) AS n_banks, sum(ni) AS n_tx,
       sqrt(sum((ni-1)*vi) / sum(ni-1)) AS within_bank_sd,
       sqrt(greatest(0, (sum(ni*mi*mi) - (sum(ni*mi)*sum(ni*mi)/sum(ni)))/(count(*)-1) - (sum((ni-1)*vi)/sum(ni-1)))
            / ((sum(ni) - sum(ni*ni)/sum(ni))/(count(*)-1))) AS between_bank_re_sd
FROM agg
""").fetchone()
log(f"  USD-unrounded Jul holdout bank RE check (n_banks={bank_re[0]}, n_tx={bank_re[1]:,}): within-bank SD={bank_re[2]:.5f}, between-bank residual RE SD={bank_re[3]:.5f}")

# Account ICC (exact one-way random effects ANOVA on accounts with >=5 tx AND >=50 tx)
for min_tx in (5, 50):
    icc_r = con.execute(f"""
    WITH base AS (
      SELECT
        p.o_cc, p.ORDERING_ACCOUNT AS acct,
        ln(p.USD_AMOUNT) - 1.0*bt.tier - 2.0*(p.ORDERING_TYPE='B')::INT - 2.0*(p.BENEFICIARY_TYPE='B')::INT AS r
      FROM p
      JOIN bt_train bt ON p.ORDERING_BIC8 = bt.bic
      JOIN cc_elig ce ON p.o_cc = ce.cc
      WHERE p.anom = 'NONE' AND p.USD_AMOUNT > 0
    ),
    cc_m AS (SELECT o_cc, avg(r) AS a FROM base GROUP BY 1),
    e AS (SELECT b.acct, b.r - m.a AS eps FROM base b JOIN cc_m m ON b.o_cc = m.o_cc),
    agg AS (SELECT acct, count(*) AS ni, avg(eps) AS mi, var_samp(eps) AS vi FROM e GROUP BY 1 HAVING count(*) >= {min_tx})
    SELECT
      count(*) AS k, sum(ni) AS N,
      sum((ni-1)*vi) / sum(ni-1) AS msw,
      (sum(ni*mi*mi) - (sum(ni*mi)*sum(ni*mi)/sum(ni))) / (count(*) - 1) AS msb,
      (sum(ni) - sum(ni*ni)/sum(ni)) / (count(*) - 1) AS n0
    FROM agg
    """).fetchone()
    k, N, msw, msb, n0 = icc_r
    sig2_b = max(0.0, (msb - msw) / n0)
    icc = sig2_b / (sig2_b + msw)
    log(f"  Account ANOVA (min_tx>={min_tx}, k={k:,}, N={N:,}): MSW={msw:.5f} (within SD={math.sqrt(msw):.5f}), MSB={msb:.5f}, n0={n0:.2f} -> true_RE_SD={math.sqrt(sig2_b):.5f}, ICC={icc:.6f}")

# Receiver bank tier & country null on Jul holdout
rec_chk = con.execute("""
WITH base AS (
  SELECT p.o_cc, p.b_cc, bt_r.tier AS r_tier,
         ln(p.USD_AMOUNT) - 1.0*bt_o.tier - 2.0*(p.ORDERING_TYPE='B')::INT - 2.0*(p.BENEFICIARY_TYPE='B')::INT AS r
  FROM p
  JOIN bt_train bt_o ON p.ORDERING_BIC8 = bt_o.bic
  JOIN bt_train bt_r ON p.BENEFICIARY_BIC8 = bt_r.bic
  JOIN cc_elig ce ON p.o_cc = ce.cc
  WHERE p.anom = 'NONE' AND p.is_jul AND p.USD_AMOUNT > 0
),
cc_m AS (SELECT o_cc, avg(r) AS a FROM base GROUP BY 1),
e AS (SELECT b.r_tier, b.r - m.a AS eps FROM base b JOIN cc_m m ON b.o_cc = m.o_cc)
SELECT
  avg(CASE WHEN r_tier=1 THEN eps END) - avg(CASE WHEN r_tier=0 THEN eps END) AS diff,
  sqrt(var_samp(CASE WHEN r_tier=1 THEN eps END)/sum(CASE WHEN r_tier=1 THEN 1 ELSE 0 END) +
       var_samp(CASE WHEN r_tier=0 THEN eps END)/sum(CASE WHEN r_tier=0 THEN 1 ELSE 0 END)) AS se,
  count(*) AS n
FROM e
""").fetchone()
log(f"  Receiver bank tier (Jul holdout, n={rec_chk[2]:,}): diff={rec_chk[0]:+.5f} ln (SE={rec_chk[1]:.5f}, t={rec_chk[0]/rec_chk[1]:+.2f})")
log(f"[V5 finished in {time.time()-t5:.1f}s]")


# ==============================================================================
# V6: NON-IBAN DECODING, UNIVERSAL MIRROR RULE & BANK SEEDING (R1-07)
# ==============================================================================
t6 = time.time()
log("\n" + "="*80)
log("V6: INDEPENDENT VALIDATION OF R1-07 (ALL 227 COUNTRIES NON-IBAN, MIRROR EXCEPTIONS, SEEDING)")
log("="*80)

# 6A. Decode ALL distinct accounts across ALL countries (IBAN + non-IBAN)
con.execute("""
CREATE OR REPLACE TEMP TABLE all_accts AS
WITH u AS (
  SELECT ORDERING_ACCOUNT AS acct, ORDERING_BIC8 AS bic, o_cc AS cc FROM p
  UNION
  SELECT BENEFICIARY_ACCOUNT AS acct, BENEFICIARY_BIC8 AS bic, b_cc AS cc FROM p
)
SELECT
  acct, bic, cc,
  (len(acct) = 28 AND regexp_matches(acct, '^_FAKE_[A-Z]{2}[0-9]{20}$')) AS is_iban,
  CASE
    WHEN len(acct) = 28 AND regexp_matches(acct, '^_FAKE_[A-Z]{2}[0-9]{20}$')
      THEN TRY_CAST(substr(acct, 15) AS BIGINT)
    ELSE TRY_CAST(regexp_replace(acct, '[^0-9]', '', 'g') AS BIGINT)
  END AS cid
FROM u
""")

r6a = con.execute("""
SELECT
  is_iban,
  count(*) AS n_accts,
  count(DISTINCT cc) AS n_cc,
  sum(CASE WHEN cid IS NOT NULL AND cid BETWEEN 0 AND 999999 THEN 1 ELSE 0 END) AS n_valid_cid,
  100.0 * avg(CASE WHEN cid IS NOT NULL AND cid BETWEEN 0 AND 999999 THEN 1.0 ELSE 0.0 END) AS pct_valid,
  min(cid) AS min_cid, max(cid) AS max_cid
FROM all_accts
GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n6A. Universal 0..999,999 Decoding Across ALL 2.79M Accounts (ALL Countries):")
ptable(["is_iban", "n_accts", "n_cc", "n_valid_cid", "pct_valid%", "min_cid", "max_cid"], r6a)

# Check if country cid blocks are 100% disjoint & alphabetically ordered across ALL countries!
r6b_overlap = con.execute("""
WITH blk AS (
  SELECT cc, is_iban, count(*) AS n, min(cid) AS lo, max(cid) AS hi
  FROM all_accts WHERE cid BETWEEN 0 AND 999999
  GROUP BY 1, 2
),
ord AS (
  SELECT cc, is_iban, n, lo, hi,
         lag(hi) OVER (ORDER BY lo) AS prev_hi,
         lag(cc) OVER (ORDER BY lo) AS prev_cc
  FROM blk
)
SELECT
  count(*) AS n_cc_blocks,
  sum(CASE WHEN prev_hi IS NOT NULL AND lo <= prev_hi THEN 1 ELSE 0 END) AS n_overlaps,
  sum(CASE WHEN prev_cc IS NOT NULL AND cc < prev_cc THEN 1 ELSE 0 END) AS n_alpha_inversions
FROM ord
""").fetchone()
log(f"  Global country-block check: {r6b_overlap[0]} (cc, is_iban) blocks | overlaps={r6b_overlap[1]} | alphabetical inversions={r6b_overlap[2]}")

# Inspect the 2 non-IBAN banks with >1 template!
r6_2tmpl = con.execute("""
WITH tmpl AS (
  SELECT bic, regexp_replace(acct, '[0-9]', 'D', 'g') AS t, count(*) AS n, min(acct) AS ex
  FROM all_accts WHERE NOT is_iban
  GROUP BY 1, 2
),
multi AS (
  SELECT bic, count(*) AS nt FROM tmpl GROUP BY 1 HAVING count(*) > 1
)
SELECT t.bic, t.t, t.n, t.ex
FROM tmpl t JOIN multi m ON t.bic = m.bic
ORDER BY 1, 3 DESC
""").fetchall()
log(f"\n6B. Inspecting non-IBAN banks with >1 template ({len(r6_2tmpl)} rows):")
ptable(["bic", "template", "n_accts", "example"], r6_2tmpl, max_rows=20)

# 6C. Inspect the 0.013% Mirror-Rule Non-Matches!
log("\n6C. Mirror-Rule Verification + Forensic Inspection of Non-Matches:")
con.execute("""
CREATE OR REPLACE TEMP TABLE cc_cid_blk AS
SELECT cc, min(cid) AS lo, max(cid) AS hi
FROM all_accts WHERE cid BETWEEN 0 AND 999999
GROUP BY 1
""")
r6c = con.execute("""
WITH payees AS (
  SELECT DISTINCT
    BENEFICIARY_ACCOUNT AS acct,
    b_cc,
    regexp_extract(BENEFICIARY_TOKENS, '<(?:country_code|country_name|city|post_code):([A-Z]{2})', 1) AS tok_cc
  FROM p
  WHERE anom = 'NONE'
),
joined AS (
  SELECT payees.acct, payees.b_cc, payees.tok_cc, a.is_iban, a.cid, (999999 - a.cid) AS mcid,
         mb.cc AS mir_cc
  FROM payees
  JOIN all_accts a ON payees.acct = a.acct AND payees.b_cc = a.cc
  LEFT JOIN cc_cid_blk mb ON (999999 - a.cid) BETWEEN mb.lo AND mb.hi
  WHERE payees.tok_cc != ''
)
SELECT is_iban,
       count(*) AS n_tot,
       sum(CASE WHEN mir_cc IS NOT NULL THEN 1 ELSE 0 END) AS n_in_blk,
       100.0 * avg(CASE WHEN mir_cc IS NOT NULL THEN (CASE WHEN tok_cc = mir_cc THEN 1.0 ELSE 0.0 END) END) AS mir_match_pct,
       sum(CASE WHEN mir_cc IS NOT NULL AND tok_cc != mir_cc THEN 1 ELSE 0 END) AS n_mismatch
FROM joined GROUP BY 1 ORDER BY 1
""").fetchall()
ptable(["is_iban", "n_tot", "n_in_blk", "mir_match%", "n_mismatch"], r6c)

# Print 10 sample mismatches to see what they are!
r6c_ex = con.execute("""
WITH payees AS (
  SELECT DISTINCT
    BENEFICIARY_ACCOUNT AS acct, b_cc,
    regexp_extract(BENEFICIARY_TOKENS, '<(?:country_code|country_name|city|post_code):([A-Z]{2})', 1) AS tok_cc
  FROM p WHERE anom = 'NONE'
)
SELECT payees.b_cc, a.cid, (999999 - a.cid) AS mcid, mb.cc AS mir_cc, payees.tok_cc
FROM payees
JOIN all_accts a ON payees.acct = a.acct AND payees.b_cc = a.cc
JOIN cc_cid_blk mb ON (999999 - a.cid) BETWEEN mb.lo AND mb.hi
WHERE payees.tok_cc != '' AND payees.tok_cc != mb.cc
LIMIT 12
""").fetchall()
log("  Sample Mirror-Rule Mismatches:")
ptable(["b_cc", "cid", "mcid", "mir_cc", "tok_cc"], r6c_ex)

# 6D. Bank-Seeding Constant-Offset Verification across ALL 76 IBAN countries!
log("\n6D. Bank-Seeding Exact Constant-Offset Check (cid - bank_num == const) across ALL 76 IBAN countries:")
r6d = con.execute("""
WITH iban_b AS (
  SELECT cc, cid, CAST(substr(bic, 1, 4) AS INT) AS bnum,
         max(CAST(substr(bic, 1, 4) AS INT)) OVER (PARTITION BY cc) AS max_bn,
         min(cid) OVER (PARTITION BY cc) AS min_cid
  FROM all_accts WHERE is_iban
),
seeded AS (
  SELECT cc, cid, bnum, (cid - bnum) AS offset_val
  FROM iban_b
  WHERE cid < min_cid + max_bn
),
per_cc AS (
  SELECT cc, count(*) AS n_seeded, count(DISTINCT offset_val) AS n_dist_offsets,
         min(offset_val) AS min_off, max(offset_val) AS max_off
  FROM seeded GROUP BY 1
)
SELECT
  count(*) AS n_iban_cc,
  sum(CASE WHEN n_dist_offsets = 1 THEN 1 ELSE 0 END) AS exact_const_offset_cc,
  sum(n_seeded) AS total_seeded_accts,
  max(n_dist_offsets) AS max_dist_offsets
FROM per_cc
""").fetchone()
log(f"  ALL {r6d[0]} IBAN countries: {r6d[1]}/{r6d[0]} ({100*r6d[1]/r6d[0]:.2f}%) have EXACTLY ONE constant (cid - bank_num) across all {r6d[2]:,} seeded accounts (max distinct offsets = {r6d[3]})!")
log(f"[V6 finished in {time.time()-t6:.1f}s]")


# ==============================================================================
# V7: STATION 7 ANOMALY FORENSICS (R1-08)
# ==============================================================================
t7 = time.time()
log("\n" + "="*80)
log("V7: INDEPENDENT VALIDATION OF R1-08 (MULE POOL, DUPLICATE, FAT-FINGER, CEO, RECALL)")
log("="*80)

# 7A. Mule Pool Check
r7a = con.execute("""
WITH mules AS (
  SELECT DISTINCT BENEFICIARY_ACCOUNT AS acct, BENEFICIARY_TYPE AS btype
  FROM p WHERE anom IN ('ROMANCE_SCAM', 'CEO_SCAM', 'ACCOUNT_REPLACEMENT_SCAM')
),
norm_accts AS (
  SELECT DISTINCT BENEFICIARY_ACCOUNT AS acct FROM p WHERE anom = 'NONE'
  UNION
  SELECT DISTINCT ORDERING_ACCOUNT AS acct FROM p WHERE anom = 'NONE'
)
SELECT
  count(DISTINCT m.acct) AS n_mules,
  count(*) - count(DISTINCT m.acct) AS n_mixed_type,
  100.0 * avg(CASE WHEN m.btype='B' THEN 1.0 ELSE 0.0 END) AS pct_B,
  sum(CASE WHEN na.acct IS NOT NULL THEN 1 ELSE 0 END) AS also_in_normal
FROM mules m LEFT JOIN norm_accts na ON m.acct = na.acct
""").fetchone()
log(f"\n7A. Mule Pool: {r7a[0]} unique accounts, {r7a[1]} mixed B/C, {r7a[2]:.2f}% B / {100-r7a[2]:.2f}% C, {r7a[3]} also in normal traffic.")

# 7B. DUPLICATE_PAYMENT Exact Order-Statistic Timing Check!
log("\n7B. DUPLICATE_PAYMENT Order-Statistic Timing Check (i.i.d. U[a, a+7200] vs t0 + U[0, 7200]):")
dup_rows = con.execute(f"""
SELECT ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT, BIC8_PATH, TOTAL_DURATION, ORDERING_TYPE, EPOCH_SECONDS
FROM '{PARQ_ORD}'
WHERE ANOMALY_TYPE = 'DUPLICATE_PAYMENT'
ORDER BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, EPOCH_SECONDS
""").fetchall()
# Group into blocks separated by > 10,000s (within same sender/receiver)
blocks = []
cur = []
for r in dup_rows:
    if cur and (r[0] != cur[-1][0] or r[1] != cur[-1][1] or r[6] - cur[-1][6] > 10000):
        blocks.append(cur); cur = [r]
    else:
        cur.append(r)
if cur:
    blocks.append(cur)

by_k = defaultdict(list)
ident_amt = ident_path = ident_dur = 0
b_spans, c_spans = [], []
for blk in blocks:
    k = len(blk)
    ts = sorted([x[6] for x in blk])
    span = ts[-1] - ts[0]
    by_k[k].append(span)
    if blk[0][5] == 'B': b_spans.append(span)
    else: c_spans.append(span)
    if len({x[2] for x in blk}) == 1: ident_amt += 1
    if len({x[3] for x in blk}) == 1: ident_path += 1
    if len({x[4] for x in blk}) == 1: ident_dur += 1

mw_bc = stats.mannwhitneyu(b_spans, c_spans)
log(f"  Total duplicate rows={len(dup_rows)}, blocks={len(blocks)} | 100% identical: amt={ident_amt}/{len(blocks)}, path={ident_path}/{len(blocks)}, dur={ident_dur}/{len(blocks)}")
log(f"  Business (n={len(b_spans)}, med={np.median(b_spans):.1f}s) vs Consumer (n={len(c_spans)}, med={np.median(c_spans):.1f}s): MW p={mw_bc.pvalue:.4f}")
rows_7b = []
for k in sorted(by_k.keys()):
    sp = np.array(by_k[k])
    # Under k i.i.d. U[0, 7200], range R = max - min ~ 7200 * Beta(k-1, 2), mean = 7200*(k-1)/(k+1)
    # Under t0 + (k-1) i.i.d. U[0, 7200], span S = max of (k-1) U[0,7200] ~ 7200 * Beta(k-1, 1), mean = 7200*(k-1)/k
    ks_iid = stats.kstest(sp / 7200.0, "beta", args=(k - 1, 2))
    ks_t0  = stats.kstest(sp / 7200.0, "beta", args=(k - 1, 1))
    rows_7b.append((k, len(sp), np.mean(sp), np.median(sp), np.max(sp), 7200*(k-1)/(k+1), ks_iid.pvalue, 7200*(k-1)/k, ks_t0.pvalue))
ptable(["k", "n_blk", "obs_mean", "obs_med", "obs_max", "E_iid_U", "KS_p_iidU", "E_t0+U", "KS_p_t0+U"], rows_7b)

# 7C. FAT_FINGER_MISTAKE Deep Audit — Solve the USD tz=2 (26.58%) Mystery!
log("\n7C. FAT_FINGER_MISTAKE Deep Audit (Exact Model Residual + Solving the USD tz=2 Mystery):")
ff_rows = con.execute("""
WITH cc_a AS (
  SELECT p.o_cc, avg(ln(p.USD_AMOUNT) - 1.0*bt.tier - 2.0*(p.ORDERING_TYPE='B')::INT - 2.0*(p.BENEFICIARY_TYPE='B')::INT) AS alpha
  FROM p JOIN bt_train bt ON p.ORDERING_BIC8 = bt.bic
  WHERE p.anom = 'NONE' AND p.USD_AMOUNT > 0
  GROUP BY 1
)
SELECT
  p.CURRENCY_CODE,
  p.USD_AMOUNT,
  (ln(p.USD_AMOUNT) - (ca.alpha + 1.0*bt.tier + 2.0*(p.ORDERING_TYPE='B')::INT + 2.0*(p.BENEFICIARY_TYPE='B')::INT)) / ln(10.0) AS d_log10
FROM p
JOIN bt_train bt ON p.ORDERING_BIC8 = bt.bic
JOIN cc_a ca ON p.o_cc = ca.o_cc
WHERE p.anom = 'FAT_FINGER_MISTAKE' AND p.USD_AMOUNT > 0
""").fetchall()
d_log10_all = np.array([r[2] for r in ff_rows])
# EM on exact model residuals (known sigma = 2.0258 / ln(10) = 0.8798)
ks_grid = np.array([-3, -2, -1, 0, 1, 2, 3, 4], dtype=float)
sig = 2.0258 / math.log(10.0)
w_em = np.ones(len(ks_grid)) / len(ks_grid)
for _ in range(300):
    lik = np.exp(-0.5 * ((d_log10_all[:, None] - ks_grid[None, :]) / sig) ** 2) * w_em[None, :]
    resp = lik / np.sum(lik, axis=1, keepdims=True)
    w_em = np.mean(resp, axis=0)
log(f"  Exact Station-3-model EM on n={len(d_log10_all)} fat-finger rows (fixed sig={sig:.4f}):")
log("    " + " | ".join(f"k={int(k):+d}: {100*w:.2f}%" for k, w in zip(ks_grid, w_em)))

# Inspect USD fat-finger amounts directly! Specifically check tz=2 rows (whole dollars NOT divisible by 10!)
usd_ff = [(r[1], r[2]) for r in ff_rows if r[0] == 'USD']
def trailing_zeros_cents(amt):
    c = int(round(amt * 100))
    if c == 0: return 0
    tz = 0
    while c % 10 == 0:
        c //= 10; tz += 1
    return tz

tz_list = [(amt, dl, trailing_zeros_cents(amt)) for amt, dl in usd_ff]
log(f"  USD fat-finger n={len(tz_list)}: tz breakdown:")
for tz_v in range(6):
    sub = [x for x in tz_list if (x[2] == tz_v if tz_v < 5 else x[2] >= 5)]
    lbl = f"tz={tz_v}" if tz_v < 5 else "tz>=5"
    dls = [x[1] for x in sub]
    amts = [x[0] for x in sub]
    log(f"    {lbl:5s}: n={len(sub):3d} ({100*len(sub)/len(tz_list):5.2f}%) | med_amt=${np.median(amts):12,.2f} | mean_dlog10={np.mean(dls):+.2f} | med_dlog10={np.median(dls):+.2f}")

# Check ALL USD fat-finger rows (including ones outside bt_train) for exact digit patterns (e.g. .00 vs .X0 vs .XY)
usd_ff_all = con.execute("""
SELECT USD_AMOUNT FROM p WHERE anom = 'FAT_FINGER_MISTAKE' AND CURRENCY_CODE = 'USD'
""").fetchnumpy()["USD_AMOUNT"]
tz_all = np.array([trailing_zeros_cents(x) for x in usd_ff_all])
# Check specifically how many USD fat-finger rows have >=3 trailing zeros vs exact whole dollars vs decimal shifts
# Wait: what if FAT_FINGER multiplies BEFORE rounding on some rows, OR rounds to integer after shifting?!
# Check last 2 integer digits of tz=2 rows! If they came from cents * 100, their last 2 digits are uniform 01..99 (non-zero mod 10)!
tz2_amts = [int(round(x)) for x, tz in zip(usd_ff_all, tz_all) if tz == 2]
log(f"  All USD fat-finger n={len(usd_ff_all)}: tz0={100*np.mean(tz_all==0):.2f}%, tz1={100*np.mean(tz_all==1):.2f}%, tz2={100*np.mean(tz_all==2):.2f}%, tz3={100*np.mean(tz_all==3):.2f}%, tz4={100*np.mean(tz_all==4):.2f}%, tz5+={100*np.mean(tz_all>=5):.2f}%")
log(f"  Sample 15 USD fat-finger amounts with tz=2 (whole dollars not div by 10): {sorted(tz2_amts)[:8]} ... {sorted(tz2_amts)[-7:]}")
# Also check exact distribution of d_log10 for USD-only fat-finger vs non-USD fat-finger!
nonusd_dlog = np.array([r[2] for r in ff_rows if r[0] != 'USD'])
usd_dlog = np.array([r[2] for r in ff_rows if r[0] == 'USD'])
log(f"  d_log10 mean/med: USD (n={len(usd_dlog)}) mean={np.mean(usd_dlog):+.3f}, med={np.median(usd_dlog):+.3f} | Non-USD (n={len(nonusd_dlog)}) mean={np.mean(nonusd_dlog):+.3f}, med={np.median(nonusd_dlog):+.3f}")

# 7D. CEO_SCAM Deep Audit — Testing our Low-Tier Slicing Artifact Hypothesis!!
log("\n7D. CEO_SCAM Deep Audit — Testing Low-Tier Bank Anomaly (Is [$2.5M-$12M] a Slicing Artifact or Real?):")
ceo_rows = con.execute("""
WITH cc_a AS (
  SELECT p.o_cc, avg(ln(p.USD_AMOUNT) - 1.0*bt.tier - 2.0*(p.ORDERING_TYPE='B')::INT - 2.0*(p.BENEFICIARY_TYPE='B')::INT) AS alpha
  FROM p JOIN bt_train bt ON p.ORDERING_BIC8 = bt.bic
  WHERE p.anom = 'NONE' AND p.USD_AMOUNT > 0
  GROUP BY 1
)
SELECT
  p.USD_AMOUNT,
  ln(p.USD_AMOUNT) AS ln_usd,
  bt.tier,
  p.BENEFICIARY_TYPE,
  p.o_cc,
  ca.alpha,
  ln(p.USD_AMOUNT) - (ca.alpha + 1.0*bt.tier + 2.0 + 2.0*(p.BENEFICIARY_TYPE='B')::INT) AS eps_norm
FROM p
LEFT JOIN bt_train bt ON p.ORDERING_BIC8 = bt.bic
LEFT JOIN cc_a ca ON p.o_cc = ca.o_cc
WHERE p.anom = 'CEO_SCAM' AND p.USD_AMOUNT > 0
""").fetchall()
ln_ceo = np.array([r[1] for r in ceo_rows]).reshape(-1, 1)
for nc in (1, 2, 3):
    gm = GaussianMixture(n_components=nc, n_init=20, random_state=42).fit(ln_ceo)
    order = np.argsort(gm.means_.ravel())
    comps = ", ".join(f"w={gm.weights_[i]:.3f}/med=${math.exp(gm.means_[i,0]):,.0f}/sd={math.sqrt(gm.covariances_[i,0,0]):.2f}" for i in order)
    log(f"  {nc}-comp GMM (n={len(ln_ceo)}): BIC={gm.bic(ln_ceo):.1f} | {comps}")

# Slice CEO_SCAM across USD bands SEPARATELY by bank_tier = 0 vs 1 (with NO upper cap!)
ceo_with_tier = [r for r in ceo_rows if r[2] is not None]
bands = [(0, 1e3, "<$1k"), (1e3, 1e5, "$1k-$100k"), (1e5, 1e6, "$100k-$1M"), (1e6, 2.5e6, "$1M-$2.5M"),
         (2.5e6, 12e6, "$2.5M-$12M"), (12e6, 1e12, ">$12M"), (2.5e6, 1e12, "ALL >=$2.5M")]
rows_7d = []
for lo, hi, lbl in bands:
    sub = [r for r in ceo_with_tier if lo <= r[0] < hi]
    n0 = sum(1 for r in sub if r[2] == 0)
    n1 = sum(1 for r in sub if r[2] == 1)
    pct1 = 100.0 * n1 / len(sub) if sub else np.nan
    rows_7d.append((lbl, len(sub), n0, n1, pct1))
log("  CEO_SCAM High-Tier Bank % across ALL Amount Bands (Testing Slicing Artifact above $12M!):")
ptable(["USD_band", "n", "n_low_tier", "n_high_tier", "pct_high_tier%"], rows_7d)

# Also check CEO_SCAM > $2.5M by country & bank to see if concentrated in specific countries/banks!
ceo_hi_cc = con.execute("""
SELECT p.o_cc, count(*) AS n,
       100.0 * avg(bt.tier::DOUBLE) AS hi_tier_pct,
       median(p.USD_AMOUNT) AS med_usd
FROM p JOIN bt_train bt ON p.ORDERING_BIC8 = bt.bic
WHERE p.anom = 'CEO_SCAM' AND p.USD_AMOUNT >= 2500000
GROUP BY 1 ORDER BY n DESC LIMIT 10
""").fetchall()
log("  Top 10 countries in CEO_SCAM >= $2.5M:")
ptable(["o_cc", "n", "hi_tier%", "med_usd"], ceo_hi_cc)

# 7E. CUSTOMER_RECALL Deep Audit + Ordered Neighbor Check in payments_ordered.parquet!
log("\n7E. CUSTOMER_RECALL Verification + CSV-Order Neighbor Check (payments_ordered.parquet):")
rec_nbr = con.execute(f"""
WITH ord AS (
  SELECT row_number() OVER () AS rn,
         coalesce(ANOMALY_TYPE,'NONE') AS anom,
         ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT, EPOCH_SECONDS
  FROM '{PARQ_ORD}'
),
rec AS (SELECT * FROM ord WHERE anom = 'CUSTOMER_RECALL')
SELECT
  count(*) AS n_recall,
  sum(CASE WHEN o_prev.ORDERING_ACCOUNT = r.ORDERING_ACCOUNT THEN 1 ELSE 0 END) AS prev_same_sender,
  sum(CASE WHEN o_next.ORDERING_ACCOUNT = r.ORDERING_ACCOUNT THEN 1 ELSE 0 END) AS next_same_sender,
  sum(CASE WHEN o_prev.USD_AMOUNT = r.USD_AMOUNT THEN 1 ELSE 0 END) AS prev_same_amt,
  sum(CASE WHEN o_next.USD_AMOUNT = r.USD_AMOUNT THEN 1 ELSE 0 END) AS next_same_amt,
  sum(CASE WHEN o_next.ORDERING_ACCOUNT = r.BENEFICIARY_ACCOUNT AND o_next.BENEFICIARY_ACCOUNT = r.ORDERING_ACCOUNT THEN 1 ELSE 0 END) AS next_reversed
FROM rec r
LEFT JOIN ord o_prev ON o_prev.rn = r.rn - 1
LEFT JOIN ord o_next ON o_next.rn = r.rn + 1
""").fetchone()
log(f"  Recall n={rec_nbr[0]} | CSV-order neighbors: prev_same_sender={rec_nbr[1]}, next_same_sender={rec_nbr[2]}, prev_same_amt={rec_nbr[3]}, next_same_amt={rec_nbr[4]}, next_reversed={rec_nbr[5]}")
# Also check if any recall has a matching reverse payment anywhere in the 10M rows!
rec_rev = con.execute("""
WITH rec AS (
  SELECT ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT, EPOCH_SECONDS
  FROM p WHERE anom = 'CUSTOMER_RECALL'
)
SELECT count(*) AS n_matched_reverse
FROM rec r
JOIN p ON p.ORDERING_ACCOUNT = r.BENEFICIARY_ACCOUNT
      AND p.BENEFICIARY_ACCOUNT = r.ORDERING_ACCOUNT
      AND abs(p.USD_AMOUNT - r.USD_AMOUNT) < 0.01
""").fetchone()[0]
log(f"  Exact reverse-payment match anywhere in 10M rows for CUSTOMER_RECALL: {rec_rev}")
log(f"[V7 finished in {time.time()-t7:.1f}s]")


# ==============================================================================
# V8: COVERED PAIR ASSIGNMENT — TEMPORAL & GROUP-BY-SENDER VALIDATION (R1-09)
# ==============================================================================
t8 = time.time()
log("\n" + "="*80)
log("V8: INDEPENDENT VALIDATION OF R1-09 (COVERED PAIR TEMPORAL & GROUP-BY-SENDER CV)")
log("="*80)

# Build pair dataset split by Apr-Jun vs Jul (only pairs with >=1 non-direct)
pair_feat = con.execute("""
WITH bank_vol AS (
  SELECT ORDERING_BIC8 AS bic, count(*) AS s_vol, count(DISTINCT BENEFICIARY_BIC8) AS s_deg
  FROM p WHERE anom='NONE' GROUP BY 1
),
rec_vol AS (
  SELECT BENEFICIARY_BIC8 AS bic, count(*) AS r_vol, count(DISTINCT ORDERING_BIC8) AS r_deg
  FROM p WHERE anom='NONE' GROUP BY 1
),
pair_all AS (
  SELECT
    ORDERING_BIC8 AS u, BENEFICIARY_BIC8 AS v,
    count(*) AS tot_vol,
    sum(CASE WHEN TRANSACTION_TYPE_CODE IN ('Covered','Indirect') THEN 1 ELSE 0 END) AS n_nd,
    sum(CASE WHEN TRANSACTION_TYPE_CODE = 'Covered' THEN 1 ELSE 0 END) AS n_cov,
    sum(CASE WHEN NOT is_jul AND TRANSACTION_TYPE_CODE IN ('Covered','Indirect') THEN 1 ELSE 0 END) AS n_nd_tr,
    sum(CASE WHEN is_jul AND TRANSACTION_TYPE_CODE IN ('Covered','Indirect') THEN 1 ELSE 0 END) AS n_nd_ju,
    (substr(ORDERING_BIC8,5,2) = substr(BENEFICIARY_BIC8,5,2))::INT AS same_cc
  FROM p WHERE anom='NONE'
  GROUP BY 1, 2
  HAVING sum(CASE WHEN TRANSACTION_TYPE_CODE IN ('Covered','Indirect') THEN 1 ELSE 0 END) >= 1
)
SELECT
  pa.u, pa.v,
  (pa.n_cov > 0)::INT AS y,
  (pa.n_nd_tr = 0 AND pa.n_nd_ju > 0)::INT AS is_jul_only_pair,
  ln(pa.tot_vol + 1.0) AS log_pvol,
  ln(coalesce(bv.s_vol, 1) + 1.0) AS log_svol,
  ln(coalesce(bv.s_deg, 1) + 1.0) AS log_sdeg,
  ln(coalesce(rv.r_vol, 1) + 1.0) AS log_rvol,
  ln(coalesce(rv.r_deg, 1) + 1.0) AS log_rdeg,
  coalesce(su.is_slow::INT, -1) AS s_slow,
  coalesce(sv.is_slow::INT, -1) AS r_slow,
  pa.same_cc,
  (hu.home_ccy = hv.home_ccy)::INT AS same_zone
FROM pair_all pa
LEFT JOIN bank_vol bv ON pa.u = bv.bic
LEFT JOIN rec_vol rv ON pa.v = rv.bic
LEFT JOIN bank_spd su ON pa.u = su.bic
LEFT JOIN bank_spd sv ON pa.v = sv.bic
LEFT JOIN cc_home hu ON substr(pa.u, 5, 2) = hu.cc
LEFT JOIN cc_home hv ON substr(pa.v, 5, 2) = hv.cc
""").fetchall()

senders = np.array([r[0] for r in pair_feat])
y_cov = np.array([r[2] for r in pair_feat])
is_ju_new = np.array([r[3] for r in pair_feat])
X_exo = np.array([[r[5], r[6], r[7], r[8], r[9], r[10], r[11], r[12]] for r in pair_feat], dtype=np.float64)
X_all = np.column_stack([X_exo, np.array([r[4] for r in pair_feat], dtype=np.float64)])

# 1) Temporal validation: Train on Apr-Jun pairs (n_nd_tr > 0), predict on NEW Jul-only pairs (n_nd_tr == 0)!
tr_mask = (is_ju_new == 0)
te_mask = (is_ju_new == 1)
# Compute sender Covered rate STRICTLY on Apr-Jun train pairs (smoothed)
prior = np.mean(y_cov[tr_mask])
s_sum = defaultdict(float); s_cnt = defaultdict(float)
for s, y in zip(senders[tr_mask], y_cov[tr_mask]):
    s_sum[s] += y; s_cnt[s] += 1.0
s_rate = np.array([(s_sum[s] + 5.0 * prior) / (s_cnt[s] + 5.0) for s in senders])
X_exo_s = np.column_stack([X_exo, s_rate])
X_all_s = np.column_stack([X_all, s_rate])

clf_exo = HistGradientBoostingClassifier(max_depth=6, random_state=42).fit(X_exo_s[tr_mask], y_cov[tr_mask])
p_exo_te = clf_exo.predict_proba(X_exo_s[te_mask])[:, 1]
clf_all = HistGradientBoostingClassifier(max_depth=6, random_state=42).fit(X_all_s[tr_mask], y_cov[tr_mask])
p_all_te = clf_all.predict_proba(X_all_s[te_mask])[:, 1]

null_ll_te = log_loss(y_cov[te_mask], np.full(np.sum(te_mask), np.mean(y_cov[te_mask])))
log(f"  Total pairs={len(y_cov):,} (Cov={np.sum(y_cov):,}, {100*np.mean(y_cov):.3f}%) | Train(Apr-Jun)={np.sum(tr_mask):,} | NEW Jul-only pairs={np.sum(te_mask):,} (Cov={100*np.mean(y_cov[te_mask]):.3f}%)")
log(f"  Temporal Holdout (NEW Jul pairs): Exogenous+SenderRate GBDT AUC={roc_auc_score(y_cov[te_mask], p_exo_te):.4f} (McFadden R2={1 - log_loss(y_cov[te_mask], p_exo_te)/null_ll_te:.4f})")
log(f"  Temporal Holdout (NEW Jul pairs): Full(+PairVol)       GBDT AUC={roc_auc_score(y_cov[te_mask], p_all_te):.4f} (McFadden R2={1 - log_loss(y_cov[te_mask], p_all_te)/null_ll_te:.4f})")

# 2) GroupKFold by SENDER (5-fold): How predictable is Covered for completely UNSEEN senders?
gkf = GroupKFold(n_splits=5)
oof_grp = np.zeros(len(y_cov))
for tr_i, te_i in gkf.split(X_all, y_cov, groups=senders):
    m = HistGradientBoostingClassifier(max_depth=6, random_state=42).fit(X_all[tr_i], y_cov[tr_i])
    oof_grp[te_i] = m.predict_proba(X_all[te_i])[:, 1]
null_ll_all = log_loss(y_cov, np.full(len(y_cov), np.mean(y_cov)))
log(f"  GroupKFold-by-Sender (UNSEEN senders, no sender propensity): Full GBDT AUC={roc_auc_score(y_cov, oof_grp):.4f} (McFadden R2={1 - log_loss(y_cov, oof_grp)/null_ll_all:.4f})")
log(f"[V8 finished in {time.time()-t8:.1f}s]")


# ==============================================================================
# V9: FX ENGINE — U[-1.5%, +1.5%], PEGGED CURRENCIES & 2 EUR EXCEPTIONS (R1-10)
# ==============================================================================
t9 = time.time()
log("\n" + "="*80)
log("V9: INDEPENDENT VALIDATION OF R1-10 (FX WALK, PEGS, & 2 EUR ROLLOVER EXCEPTIONS)")
log("="*80)

# Recover EUR exact daily FX walk independently and inspect the 2 EUR pre-midnight CUR_rate exceptions!
eur_fx = con.execute("""
WITH dm AS (
  SELECT date_trunc('day', ts) AS dt, USD_AMOUNT, count(*) AS cnt,
         row_number() OVER (PARTITION BY date_trunc('day', ts) ORDER BY count(*) DESC) AS rn
  FROM p WHERE anom='NONE' AND CURRENCY_CODE='EUR' AND USD_AMOUNT BETWEEN 8000 AND 14000
  GROUP BY 1, 2
)
SELECT dt, USD_AMOUNT / 10000.0 AS rate FROM dm WHERE rn = 1 ORDER BY dt
""").fetchall()
eur_steps = [(eur_fx[i][0], eur_fx[i-1][1], eur_fx[i][1], (eur_fx[i][1]/eur_fx[i-1][1] - 1.0)) for i in range(1, len(eur_fx))]
st_arr = np.array([s[3] for s in eur_steps])
ks_eur = stats.kstest(st_arr, "uniform", args=(-0.015, 0.030))
log(f"  EUR daily steps (n={len(st_arr)}): min={100*np.min(st_arr):.3f}%, max={100*np.max(st_arr):.3f}%, sd={100*np.std(st_arr):.4f}% (U theory 0.8660%), KS vs U[-1.5%,1.5%]: D={ks_eur.statistic:.4f}, p={ks_eur.pvalue:.4f}")

# Inspect exact pre-midnight EUR exceptions on big-step days (|step| > 0.8%)!
big_days = [(s[0], s[1], s[2], s[3]) for s in eur_steps if abs(s[3]) > 0.008]
con.execute("CREATE OR REPLACE TEMP TABLE eur_big (dt TIMESTAMP, prev_r DOUBLE, cur_r DOUBLE, step DOUBLE)")
con.executemany("INSERT INTO eur_big VALUES (?, ?, ?, ?)", big_days)
eur_exc = con.execute("""
WITH win AS (
  SELECT p.EPOCH_SECONDS, p.ts, p.USD_AMOUNT, p.anom, p.ORDERING_BIC8, p.BIC8_PATH,
         epoch(b.dt) AS mid_ep, (p.EPOCH_SECONDS - epoch(b.dt)) AS sec_from_mid,
         b.prev_r, b.cur_r,
         abs(p.USD_AMOUNT / b.prev_r - round(p.USD_AMOUNT / b.prev_r / 100.0) * 100.0) AS err_prev,
         abs(p.USD_AMOUNT / b.cur_r  - round(p.USD_AMOUNT / b.cur_r  / 100.0) * 100.0) AS err_cur
  FROM p JOIN eur_big b ON p.EPOCH_SECONDS BETWEEN epoch(b.dt) - 7200 AND epoch(b.dt) + 7200
  WHERE p.CURRENCY_CODE = 'EUR' AND p.USD_AMOUNT >= 500
)
SELECT
  (sec_from_mid >= 0) AS after_mid,
  sum(CASE WHEN err_prev < 0.05 AND err_cur >= 0.5 THEN 1 ELSE 0 END) AS match_prev,
  sum(CASE WHEN err_cur  < 0.05 AND err_prev >= 0.5 THEN 1 ELSE 0 END) AS match_cur
FROM win GROUP BY 1 ORDER BY 1
""").fetchall()
log(f"  EUR big-step rollover counts (n_days={len(big_days)}, ALL rows incl. anomalies):")
ptable(["after_mid", "match_prev", "match_cur"], eur_exc)

# Print ANY pre-midnight CUR_rate matches (or post-midnight PREV_rate matches)!
eur_bad = con.execute("""
WITH win AS (
  SELECT p.EPOCH_SECONDS, p.ts, p.USD_AMOUNT, p.anom, p.ORDERING_BIC8,
         (p.EPOCH_SECONDS - epoch(b.dt)) AS sec_from_mid,
         p.USD_AMOUNT / b.prev_r AS loc_prev,
         p.USD_AMOUNT / b.cur_r  AS loc_cur,
         abs(p.USD_AMOUNT / b.prev_r - round(p.USD_AMOUNT / b.prev_r / 100.0) * 100.0) AS err_prev,
         abs(p.USD_AMOUNT / b.cur_r  - round(p.USD_AMOUNT / b.cur_r  / 100.0) * 100.0) AS err_cur
  FROM p JOIN eur_big b ON p.EPOCH_SECONDS BETWEEN epoch(b.dt) - 7200 AND epoch(b.dt) + 7200
  WHERE p.CURRENCY_CODE = 'EUR' AND p.USD_AMOUNT >= 500
)
SELECT ts, sec_from_mid, USD_AMOUNT, anom, ORDERING_BIC8, loc_prev, loc_cur
FROM win
WHERE (sec_from_mid < 0 AND err_cur < 0.05 AND err_prev >= 0.5)
   OR (sec_from_mid >= 0 AND err_prev < 0.05 AND err_cur >= 0.5)
LIMIT 15
""").fetchall()
log(f"  Forensic inspection of rollover exceptions ({len(eur_bad)} rows):")
ptable(["ts", "sec_from_mid", "USD_AMOUNT", "anom", "ORDERING_BIC8", "loc_prev", "loc_cur"], eur_bad)

# Extra pegged currencies check: QAR, OMR, BHD, KWD, XOF (plus HKD, AED, SAR)
log("\n  Independent peg-breaking check across additional pegged currencies (HKD, AED, SAR, QAR, KWD, XOF):")
peg_rows = []
for ccy_p, lo_u, hi_u, unit in [('HKD', 1000, 1800, 10000.0), ('AED', 2000, 3500, 10000.0), ('SAR', 2000, 3500, 10000.0),
                                ('QAR', 2000, 3500, 10000.0), ('KWD', 20000, 45000, 10000.0), ('XOF', 10, 30, 10000.0)]:
    # Recover daily modal ratio using top repeated USD_AMOUNT in [lo_u, hi_u]
    fxp = con.execute(f"""
    WITH dm AS (
      SELECT date_trunc('day', ts) AS dt, USD_AMOUNT, count(*) AS cnt,
             row_number() OVER (PARTITION BY date_trunc('day', ts) ORDER BY count(*) DESC) AS rn
      FROM p WHERE anom='NONE' AND CURRENCY_CODE='{ccy_p}' AND USD_AMOUNT BETWEEN {lo_u} AND {hi_u}
      GROUP BY 1, 2
      HAVING count(*) >= 3
    )
    SELECT dt, USD_AMOUNT / {unit} AS r FROM dm WHERE rn = 1 ORDER BY dt
    """).fetchall()
    if len(fxp) >= 20:
        # Filter consecutive 1-day steps
        steps = []
        for i in range(1, len(fxp)):
            if (fxp[i][0] - fxp[i-1][0]).days == 1:
                st = fxp[i][1] / fxp[i-1][1] - 1.0
                if abs(st) < 0.05: # avoid mode jump
                    steps.append(st)
        if len(steps) >= 15:
            st = np.array(steps)
            ks = stats.kstest(st, "uniform", args=(-0.015, 0.030))
            rates = [x[1] for x in fxp]
            rng = 100.0 * (max(rates) / min(rates) - 1.0)
            peg_rows.append((ccy_p, len(fxp), len(st), 100*np.min(st), 100*np.max(st), 100*np.std(st), ks.pvalue, rng))
ptable(["ccy", "days", "1d_steps", "min%", "max%", "sd%", "KS_U_p", "90d_range%"], peg_rows)
log(f"[V9 finished in {time.time()-t9:.1f}s]")


# ==============================================================================
# V10: LOCAL-TIME CALENDAR, EXACT 13 ISO WEEKS IN LOCAL TIME & START-SWAP TZ (R1-11)
# ==============================================================================
t10 = time.time()
log("\n" + "="*80)
log("V10: INDEPENDENT VALIDATION OF R1-11 (LOCAL-TIME 13 ISO WEEKS, START-SWAP TZ, INTRA-HOUR)")
log("="*80)

# Step 1: Independently infer the exact January UTC offset (in hours, testing -11..+14 in 0.5h steps!)
# for ALL countries with >= 200 payments by matching their UTC hourly profile against GB (UTC+0) weekday profile!
gb_prof = con.execute("""
SELECT extract('hour' FROM ts)::INT AS hr, count(*)::DOUBLE AS n
FROM p
WHERE anom='NONE' AND substr(hops[1], 5, 2) = 'GB'
  AND extract('isodow' FROM ts) BETWEEN 1 AND 5
GROUP BY 1 ORDER BY 1
""").fetchall()
gb_vec = np.array([r[1] for r in gb_prof]); gb_vec /= np.sum(gb_vec)

# Get UTC 24-hour weekday profile per first-hop country
cc_hr = con.execute("""
SELECT substr(hops[1], 5, 2) AS cc,
       extract('hour' FROM ts)::INT AS hr,
       count(*)::DOUBLE AS n
FROM p
WHERE anom='NONE'
GROUP BY 1, 2
""").fetchall()
cc_vecs = defaultdict(lambda: np.zeros(24))
for cc, hr, n in cc_hr:
    cc_vecs[cc][hr] += n

# Also test integer offsets -11..+13 by checking Saturday dip alignment + hourly correlation!
# Even better: get UTC (isodow, hour) = 168-hour weekly profile for GB and match ALL 228 countries against GB's 168-hour profile!
gb_168 = con.execute("""
SELECT ((extract('isodow' FROM ts)::INT - 1) * 24 + extract('hour' FROM ts)::INT) AS wh, count(*)::DOUBLE AS n
FROM p WHERE anom='NONE' AND substr(hops[1], 5, 2) = 'GB'
GROUP BY 1 ORDER BY 1
""").fetchall()
v_gb168 = np.zeros(168)
for wh, n in gb_168: v_gb168[wh] = n
v_gb168 /= np.sum(v_gb168)

cc_168_rows = con.execute("""
SELECT substr(hops[1], 5, 2) AS cc,
       ((extract('isodow' FROM ts)::INT - 1) * 24 + extract('hour' FROM ts)::INT) AS wh,
       count(*)::DOUBLE AS n
FROM p WHERE anom='NONE'
GROUP BY 1, 2
""").fetchall()
cc_168 = defaultdict(lambda: np.zeros(168))
for cc, wh, n in cc_168_rows:
    cc_168[cc][wh] = n

cc_tz = {}
for cc, vec in cc_168.items():
    if np.sum(vec) < 20:
        cc_tz[cc] = 0
        continue
    best_off, best_r = 0, -2.0
    for off in range(-11, 14):
        # If local = utc + off, then local wh = (utc_wh + off) % 168 => shifted[l] = vec[(l - off)%168]
        shifted = np.roll(vec, off)
        r = np.corrcoef(shifted, v_gb168)[0, 1]
        if r > best_r:
            best_r = r; best_off = off
    cc_tz[cc] = best_off

# Check top 15 inferred offsets!
top_ccs = sorted(cc_168.keys(), key=lambda c: -np.sum(cc_168[c]))[:15]
log("  Inferred January UTC offsets (top 15 countries): " + ", ".join(f"{c}:UTC{cc_tz[c]:+d}" for c in top_ccs))

con.execute("CREATE OR REPLACE TEMP TABLE cc_tz_tbl (cc VARCHAR, tz_h INT)")
con.executemany("INSERT INTO cc_tz_tbl VALUES (?, ?)", list(cc_tz.items()))

# CRITICAL TEST: Compute the 13 ISO weekly counts in LOCAL JANUARY TIME across ALL 10,000,000 rows!
log("\n10A. CRITICAL VERIFICATION — Exact 13 ISO Weekly Counts in LOCAL JANUARY TIME (ALL 10,000,000 rows):")
wk_local = con.execute("""
WITH loc AS (
  SELECT
    p.anom,
    make_timestamp((p.EPOCH_SECONDS + coalesce(t.tz_h, 0) * 3600) * 1000000) AS lts
  FROM p LEFT JOIN cc_tz_tbl t ON substr(p.hops[1], 5, 2) = t.cc
)
SELECT
  date_trunc('week', lts) AS local_mon,
  count(*) AS n_all,
  count(*) / 50000.0 AS units_50k,
  round(count(*) / 50000.0) * 50000 AS exact_target,
  count(*) - CAST(round(count(*) / 50000.0) * 50000 AS BIGINT) AS diff_from_exact
FROM loc
GROUP BY 1 ORDER BY 1
""").fetchall()
ptable(["local_iso_mon", "n_all", "units_50k", "exact_50k_target", "diff_rows"], wk_local)

# Check how many rows fall OUTSIDE [2023-05-01 00:00:00, 2023-07-30 23:59:59] in local time, and which countries they belong to!
out_bounds = con.execute("""
WITH loc AS (
  SELECT substr(p.hops[1], 5, 2) AS cc, p.anom, coalesce(t.tz_h, 0) AS tz_h,
         make_timestamp((p.EPOCH_SECONDS + coalesce(t.tz_h, 0) * 3600) * 1000000) AS lts
  FROM p LEFT JOIN cc_tz_tbl t ON substr(p.hops[1], 5, 2) = t.cc
)
SELECT
  CASE WHEN lts < TIMESTAMP '2023-05-01 00:00:00' THEN 'BEFORE_MAY1'
       WHEN lts >= TIMESTAMP '2023-07-31 00:00:00' THEN 'AFTER_JUL30'
       ELSE 'IN_13_WEEKS' END AS bucket,
  count(*) AS n,
  count(DISTINCT cc) AS n_cc,
  sum(CASE WHEN anom='DUPLICATE_PAYMENT' THEN 1 ELSE 0 END) AS n_dup
FROM loc GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n  Local-time boundary check (inferred integer-hour offsets):")
ptable(["bucket", "n_rows", "n_cc", "n_dup"], out_bounds)

# Print top 10 countries with BEFORE_MAY1 or AFTER_JUL30 rows (likely half-hour TZ like IN=+5.5, IR=+3.5, or multi-TZ countries like US/RU/AU/CA!)
out_cc = con.execute("""
WITH loc AS (
  SELECT substr(p.hops[1], 5, 2) AS cc, coalesce(t.tz_h, 0) AS tz_h,
         make_timestamp((p.EPOCH_SECONDS + coalesce(t.tz_h, 0) * 3600) * 1000000) AS lts
  FROM p LEFT JOIN cc_tz_tbl t ON substr(p.hops[1], 5, 2) = t.cc
)
SELECT cc, tz_h,
       sum(CASE WHEN lts < TIMESTAMP '2023-05-01 00:00:00' THEN 1 ELSE 0 END) AS n_before,
       sum(CASE WHEN lts >= TIMESTAMP '2023-07-31 00:00:00' THEN 1 ELSE 0 END) AS n_after
FROM loc
WHERE lts < TIMESTAMP '2023-05-01 00:00:00' OR lts >= TIMESTAMP '2023-07-31 00:00:00'
GROUP BY 1, 2 ORDER BY (n_before + n_after) DESC LIMIT 12
""").fetchall()
log("  Top countries with out-of-window rows (checks half-hour TZ / multi-TZ / DST):")
ptable(["cc", "inferred_tz_h", "n_before_May1", "n_after_Jul30"], out_cc)

# 10B. ADVERSARIAL TEST: Start-Swap Timezone Attribution (ORDERING_BIC8 vs first_hop!)
log("\n10B. ADVERSARIAL TEST: Start-Swap Timezone Attribution (when ORDERING_BIC8 != h1 and |tz_o - tz_h1| >= 5h):")
sw_tz = con.execute("""
WITH sw AS (
  SELECT
    p.EPOCH_SECONDS,
    to_.tz_h AS tz_o,
    th1.tz_h AS tz_h1,
    extract('hour' FROM make_timestamp((p.EPOCH_SECONDS + to_.tz_h * 3600) * 1000000))::INT AS hr_o,
    extract('hour' FROM make_timestamp((p.EPOCH_SECONDS + th1.tz_h * 3600) * 1000000))::INT AS hr_h1,
    extract('isodow' FROM make_timestamp((p.EPOCH_SECONDS + to_.tz_h * 3600) * 1000000))::INT AS dow_o,
    extract('isodow' FROM make_timestamp((p.EPOCH_SECONDS + th1.tz_h * 3600) * 1000000))::INT AS dow_h1
  FROM p
  JOIN cc_tz_tbl to_ ON p.o_cc = to_.cc
  JOIN cc_tz_tbl th1 ON substr(p.hops[1], 5, 2) = th1.cc
  WHERE p.anom = 'NONE' AND NOT p.has_gap
    AND p.ORDERING_BIC8 != p.hops[1]
    AND abs(to_.tz_h - th1.tz_h) >= 5
)
SELECT
  count(*) AS n,
  100.0 * avg(CASE WHEN dow_o = 6 THEN 1.0 ELSE 0.0 END) AS sat_pct_by_ORDERING,
  100.0 * avg(CASE WHEN dow_h1 = 6 THEN 1.0 ELSE 0.0 END) AS sat_pct_by_FIRST_HOP,
  100.0 * avg(CASE WHEN dow_o <= 5 AND hr_o = 6 THEN 1.0 ELSE 0.0 END) / nullif(avg(CASE WHEN dow_o <= 5 THEN 1.0 ELSE 0.0 END),0) AS hr6_ORDERING,
  100.0 * avg(CASE WHEN dow_o <= 5 AND hr_o = 7 THEN 1.0 ELSE 0.0 END) / nullif(avg(CASE WHEN dow_o <= 5 THEN 1.0 ELSE 0.0 END),0) AS hr7_ORDERING,
  100.0 * avg(CASE WHEN dow_h1 <= 5 AND hr_h1 = 6 THEN 1.0 ELSE 0.0 END) / nullif(avg(CASE WHEN dow_h1 <= 5 THEN 1.0 ELSE 0.0 END),0) AS hr6_FIRST_HOP,
  100.0 * avg(CASE WHEN dow_h1 <= 5 AND hr_h1 = 7 THEN 1.0 ELSE 0.0 END) / nullif(avg(CASE WHEN dow_h1 <= 5 THEN 1.0 ELSE 0.0 END),0) AS hr7_FIRST_HOP
FROM sw
""").fetchone()
log(f"  Cross-TZ start-swapped (n={sw_tz[0]:,}, |tz_o - tz_h1| >= 5h):")
log(f"    Using ORDERING_BIC8 tz: Sat% = {sw_tz[1]:.3f}% (target 3.50%) | WD hr6->hr7 cliff = {sw_tz[3]:.3f}% -> {sw_tz[4]:.3f}% (ratio {sw_tz[4]/sw_tz[3]:.2f}x)")
log(f"    Using FIRST_HOP     tz: Sat% = {sw_tz[2]:.3f}% (target 3.50%) | WD hr6->hr7 cliff = {sw_tz[5]:.3f}% -> {sw_tz[6]:.3f}% (ratio {sw_tz[6]/sw_tz[5]:.2f}x)")

# 10C. Intra-hour Uniform{0..3599} Check + Apr-Jun vs Jul 24-hour PMF stability!
log("\n10C. Intra-Hour Uniformity (60 min bins & 60 sec bins) + Apr-Jun vs Jul 24-Hour PMF Stability:")
min_bins = con.execute("""
SELECT extract('minute' FROM ts)::INT AS m, count(*) AS n
FROM p WHERE anom='NONE' GROUP BY 1 ORDER BY 1
""").fetchall()
sec_bins = con.execute("""
SELECT extract('second' FROM ts)::INT AS s, count(*) AS n
FROM p WHERE anom='NONE' GROUP BY 1 ORDER BY 1
""").fetchall()
m_arr = np.array([r[1] for r in min_bins])
s_arr = np.array([r[1] for r in sec_bins])
chi_m = stats.chisquare(m_arr)
chi_s = stats.chisquare(s_arr)
log(f"  Minute (0..59) uniformity (n={np.sum(m_arr):,}): min={np.min(m_arr):,}, max={np.max(m_arr):,}, chi2={chi_m.statistic:.2f} (p={chi_m.pvalue:.4f})")
log(f"  Second (0..59) uniformity (n={np.sum(s_arr):,}): min={np.min(s_arr):,}, max={np.max(s_arr):,}, chi2={chi_s.statistic:.2f} (p={chi_s.pvalue:.4f})")

# Apr-Jun vs Jul weekday 24h PMF comparison on GB/DE/SG/JP (clean single-offset countries)
hr_stab = con.execute("""
WITH loc AS (
  SELECT p.is_jul,
         extract('hour' FROM make_timestamp((p.EPOCH_SECONDS + t.tz_h * 3600) * 1000000))::INT AS lhr,
         extract('isodow' FROM make_timestamp((p.EPOCH_SECONDS + t.tz_h * 3600) * 1000000))::INT AS ldow
  FROM p JOIN cc_tz_tbl t ON substr(p.hops[1], 5, 2) = t.cc
  WHERE p.anom='NONE' AND substr(p.hops[1], 5, 2) IN ('GB','DE','FR','NL','CH','SG','JP')
)
SELECT lhr,
       100.0 * sum(CASE WHEN NOT is_jul THEN 1 ELSE 0 END) / sum(sum(CASE WHEN NOT is_jul THEN 1 ELSE 0 END)) OVER () AS pct_tr,
       100.0 * sum(CASE WHEN is_jul THEN 1 ELSE 0 END) / sum(sum(CASE WHEN is_jul THEN 1 ELSE 0 END)) OVER () AS pct_ju
FROM loc WHERE ldow BETWEEN 1 AND 5
GROUP BY 1 ORDER BY 1
""").fetchall()
diffs_hr = [abs(r[1] - r[2]) for r in hr_stab]
log(f"  Apr-Jun vs Jul 24h Weekday PMF (7 clean single-TZ countries): max |diff| = {max(diffs_hr):.4f} pp, mean |diff| = {np.mean(diffs_hr):.4f} pp")

log(f"\n[V10 finished in {time.time()-t10:.1f}s]")
log(f"TOTAL VALIDATOR R1 RUNTIME: {time.time()-T0:.1f}s")
out_f.close()
