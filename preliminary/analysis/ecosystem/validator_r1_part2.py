"""
VALIDATOR AGENT — Round 1 Part 2 (Clean Covered-Pair Key, Rounded-Amount Mean Shift,
0000-Bank & Mirror Forensics, Station 7 Anomalies, Station 4 Temporal CV, FX Exceptions,
and Station 1 Exact Local-Time 13 ISO Weeks).
"""
import os, sys, time, math, warnings
from collections import defaultdict
import duckdb
import numpy as np
from scipy import stats
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, log_loss
from sklearn.model_selection import GroupKFold
from sklearn.mixture import GaussianMixture

warnings.filterwarnings("ignore")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PARQ = os.path.join(ROOT, "data", "payments.parquet").replace("\\", "/")
PARQ_ORD = os.path.join(ROOT, "data", "payments_ordered.parquet").replace("\\", "/")
OUT_PATH = os.path.join(ROOT, "analysis", "ecosystem", "out", "validator_r1_part2.txt")
os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)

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
log(f"VALIDATOR R1 PART 2 — Started at {time.strftime('%Y-%m-%d %H:%M:%S')}")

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

con.execute("""
CREATE OR REPLACE TEMP TABLE cc_home AS
WITH counts AS (
  SELECT o_cc AS cc, CURRENCY_CODE AS ccy, count(*) AS n
  FROM p WHERE anom = 'NONE' GROUP BY 1, 2
),
ranked AS (
  SELECT cc, ccy, n, row_number() OVER (PARTITION BY cc ORDER BY n DESC) AS rn FROM counts
)
SELECT cc, ccy AS home_ccy FROM ranked WHERE rn = 1
""")


# ==============================================================================
# PART A: CLEAN COVERED-PAIR KEY ((hops[1], hops[-1]) vs (ORDERING, BENEFICIARY))
# ==============================================================================
ta = time.time()
log("\n" + "="*80)
log("PART A: CLEAN COVERED-PAIR KEY, U[0,600] EXACT TEST, & MEDIUM-TIER VERIFICATION")
log("="*80)

# Compare mixed-pair counts under (ORDERING_BIC8, BENEFICIARY_BIC8) vs (hops[1], hops[-1])!
for label, u_expr, v_expr in [
    ("(ORDERING_BIC8, BENEFICIARY_BIC8)", "ORDERING_BIC8", "BENEFICIARY_BIC8"),
    ("(hops[1], hops[-1])", "hops[1]", "hops[len(hops)]"),
]:
    r = con.execute(f"""
    WITH t AS (
      SELECT {u_expr} AS u, {v_expr} AS v,
             sum(CASE WHEN TRANSACTION_TYPE_CODE='Covered' THEN 1 ELSE 0 END) AS nc,
             sum(CASE WHEN TRANSACTION_TYPE_CODE='Indirect' THEN 1 ELSE 0 END) AS ni
      FROM p WHERE anom='NONE' AND TRANSACTION_TYPE_CODE IN ('Covered','Indirect')
      GROUP BY 1, 2
    )
    SELECT count(*), sum(CASE WHEN nc>0 THEN 1 ELSE 0 END), sum(CASE WHEN nc>0 AND ni>0 THEN 1 ELSE 0 END)
    FROM t
    """).fetchone()
    log(f"  Pair key {label:35s}: pairs={r[0]:,}, Covered={r[1]:,} ({100*r[1]/r[0]:.3f}%), mixed={r[2]:,}")

# Build EXACT pair_cov on (hops[1], hops[-1])!
con.execute("""
CREATE OR REPLACE TEMP TABLE pair_cov AS
SELECT
  hops[1] AS u,
  hops[len(hops)] AS v,
  count(*) AS n_nd,
  (sum(CASE WHEN TRANSACTION_TYPE_CODE = 'Covered' THEN 1 ELSE 0 END) > 0) AS is_cov
FROM p
WHERE anom = 'NONE' AND TRANSACTION_TYPE_CODE IN ('Covered', 'Indirect')
GROUP BY 1, 2
""")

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
""")

con.execute("""
CREATE OR REPLACE TEMP TABLE bank_spd AS
WITH bd AS (
  SELECT u AS bic, dur FROM direct_clean WHERE has_nd AND NOT known_cov
  UNION ALL
  SELECT v AS bic, dur FROM direct_clean WHERE has_nd AND NOT known_cov
)
SELECT bic, count(*) AS n, quantile_cont(dur, 0.05) AS q05, (quantile_cont(dur, 0.05) > 100) AS is_slow
FROM bd GROUP BY 1 HAVING count(*) >= 20
""")

# Re-check 2A (3-hop all-fast Covered attachment) with EXACT (hops[1], hops[-1]) pair_cov!
log("\nA1. Exact 3-hop all-fast Covered attachment (using clean (h1, hl) pair_cov):")
r_a1 = con.execute("""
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
  AND pAB.u IS NOT NULL AND pAX.u IS NOT NULL AND pXB.u IS NOT NULL
GROUP BY 1, 2, 3 ORDER BY 1, 2, 3
""").fetchall()
ptable(["cov_AB", "cov_AX", "cov_XB", "n_all", "med_all", "mean_all", "med_jul"], r_a1)

# Re-check 2B (Direct-Only pairs n_nd=0) with EXACT pair_cov!
log("\nA2. Fast-fast direct pairs (n_dir>=10) with EXACT (h1, hl) pair_cov (checks hidden Covered direct-only edges!):")
r_a2 = con.execute("""
WITH ps AS (
  SELECT d.u, d.v, d.has_nd, d.known_cov,
         count(*) AS n, min(d.dur) AS pmin, median(d.dur) AS pmed, stddev_samp(d.dur) AS psd
  FROM direct_clean d
  JOIN bank_spd su ON d.u = su.bic AND NOT su.is_slow
  JOIN bank_spd sv ON d.v = sv.bic AND NOT sv.is_slow
  GROUP BY 1, 2, 3, 4 HAVING count(*) >= 10
)
SELECT
  CASE WHEN NOT has_nd THEN 'Direct-Only (n_nd=0)'
       WHEN known_cov THEN 'Known Covered (n_nd>=1)'
       ELSE 'Known Indirect (n_nd>=1)' END AS grp,
  count(*) AS n_pairs,
  sum(CASE WHEN pmed > 80 THEN 1 ELSE 0 END) AS n_med_gt80,
  100.0 * avg(CASE WHEN pmed > 80 THEN 1.0 ELSE 0.0 END) AS pct_med_gt80,
  median(pmed) AS med_of_pmed,
  median(psd) AS med_within_sd
FROM ps GROUP BY 1 ORDER BY 1
""").fetchall()
ptable(["group", "n_pairs", "n_med>80", "pct_med>80%", "med(pmed)", "med(sd)"], r_a2)

# Re-solve Fast-Bank OLS cleanly with EXACT (h1, hl) Indirect pairs AND check Medium-tier & U[0,600]!
pair_ols = con.execute("""
SELECT d.u, d.v, count(*) AS n, avg(d.dur) AS m, median(d.dur) AS med,
       sum(CASE WHEN NOT d.is_jul THEN 1 ELSE 0 END) AS n_tr, avg(CASE WHEN NOT d.is_jul THEN d.dur END) AS m_tr,
       sum(CASE WHEN d.is_jul THEN 1 ELSE 0 END) AS n_ju, avg(CASE WHEN d.is_jul THEN d.dur END) AS m_ju
FROM direct_clean d
JOIN bank_spd su ON d.u = su.bic AND NOT su.is_slow
JOIN bank_spd sv ON d.v = sv.bic AND NOT sv.is_slow
WHERE d.has_nd AND NOT d.known_cov
GROUP BY 1, 2 HAVING count(*) >= 5
""").fetchall()

bcnt = defaultdict(int)
for r in pair_ols:
    bcnt[r[0]] += r[2]; bcnt[r[1]] += r[2]
fbics = sorted([b for b, c in bcnt.items() if c >= 200])
bidx = {b: i for i, b in enumerate(fbics)}
nb = len(fbics)

def solve_ols(rows, cn, cm, max_med=None):
    K = nb + 1
    ATA = np.zeros((K, K)); ATy = np.zeros(K)
    for r in rows:
        if r[0] not in bidx or r[1] not in bidx: continue
        if max_med is not None and r[4] > max_med: continue
        w, y = r[cn], r[cm]
        if w is None or y is None or w < 3: continue
        iu, iv = bidx[r[0]], bidx[r[1]]
        for a in (iu, iv, nb):
            ATy[a] += w * y
            for b in (iu, iv, nb): ATA[a, b] += w
    ATA += np.eye(K) * 1e-6
    x = np.linalg.solve(ATA, ATy)
    return x[:nb], x[nb]

d_all, mu_all = solve_ols(pair_ols, 2, 3, max_med=80.0)
d_tr, _ = solve_ols(pair_ols, 5, 6, max_med=80.0)
d_ju, _ = solve_ols(pair_ols, 7, 8, max_med=80.0)
log(f"\nA3. Clean Fast-Bank OLS (nb={nb}, exact (h1,hl) Indirect pairs, med<=80s):")
log(f"  E[noise]={mu_all:.4f}s (Gamma(2,5) theory=10.000s) | Apr-Jun vs Jul corr r={np.corrcoef(d_tr, d_ju)[0,1]:.6f}, MAE={np.mean(np.abs(d_tr - d_ju)):.3f}s")
edges = [0, 1, 2, 3, 5, 10, 20, 40, 60, 100, 999]
log("  Clean fast-bank histogram: " + ", ".join(f"[{a}-{b}):{int(np.sum((d_all>=a)&(d_all<b)))}" for a,b in zip(edges[:-1], edges[1:])))
log(f"  Quantiles [min, p05, p25, p50, p75, p95, max]: " + ", ".join(f"{np.percentile(d_all, q):.2f}" for q in [0, 5, 25, 50, 75, 95, 100]))

# Verify Medium-tier banks (d_all in [10, 30]s) directly against Instant-tier banks (<2s) on clean Indirect pairs!
med_b = {fbics[i]: d_all[i] for i in range(nb) if 10.0 <= d_all[i] <= 30.0}
inst_b = {fbics[i]: d_all[i] for i in range(nb) if 0.5 <= d_all[i] <= 2.0}
m_res, i_res = [], []
for r in pair_ols:
    u, v, n, m, med = r[0], r[1], r[2], r[3], r[4]
    if n >= 20:
        if u in med_b and v in inst_b: m_res.append(med - inst_b[v] - 8.4)
        elif v in med_b and u in inst_b: m_res.append(med - inst_b[u] - 8.4)
        elif u in inst_b and v in inst_b: i_res.append(med - inst_b[u] - inst_b[v])
log(f"  Pair-level Medium-tier proof (n_med_banks={len(med_b)}, n_inst_banks={len(inst_b)}):")
log(f"    (Instant, Instant) pairs (n={len(i_res):,}): med(pair_med - d_u - d_v) = {np.median(i_res):.2f}s [p10={np.percentile(i_res,10):.2f}, p90={np.percentile(i_res,90):.2f}] (Gamma(2,5) median=8.39s!)")
log(f"    (Medium, Instant)  pairs (n={len(m_res):,}): med(pair_med - d_inst - 8.4s) = {np.median(m_res):.2f}s [p10={np.percentile(m_res,10):.2f}, p90={np.percentile(m_res,90):.2f}], pct>8s={100*np.mean(np.array(m_res)>8):.2f}%")

# Exact U[0, 600s] KS test + Cross-path identity on CLEAN (h1, hl) Covered edges!
con.execute("CREATE OR REPLACE TEMP TABLE fast_delay (bic VARCHAR, d DOUBLE)")
con.executemany("INSERT INTO fast_delay VALUES (?, ?)", [(fbics[i], float(d_all[i])) for i in range(nb)])

cov_dir = con.execute(f"""
SELECT d.u, d.v, count(*) AS n,
       avg(d.dur) - fu.d - fv.d - {mu_all} AS de_all,
       avg(CASE WHEN NOT d.is_jul THEN d.dur END) - fu.d - fv.d - {mu_all} AS de_tr,
       avg(CASE WHEN d.is_jul THEN d.dur END) - fu.d - fv.d - {mu_all} AS de_ju,
       sum(CASE WHEN NOT d.is_jul THEN 1 ELSE 0 END) AS n_tr,
       sum(CASE WHEN d.is_jul THEN 1 ELSE 0 END) AS n_ju
FROM direct_clean d
JOIN fast_delay fu ON d.u = fu.bic
JOIN fast_delay fv ON d.v = fv.bic
WHERE d.known_cov
GROUP BY 1, 2, fu.d, fv.d HAVING count(*) >= 10
""").fetchall()
de = np.array([r[3] for r in cov_dir])
ks_u = stats.kstest(de, "uniform", args=(0.0, 600.0))
tj = [(r[4], r[5]) for r in cov_dir if r[6] >= 5 and r[7] >= 5]
log(f"\nA4. Exact Covered Edge Delay Distribution (CLEAN (h1,hl) key, n={len(de):,} fast-fast edges):")
log(f"  min={np.min(de):.2f}s, p05={np.percentile(de,5):.1f}s, med={np.median(de):.1f}s, mean={np.mean(de):.2f}s, p95={np.percentile(de,95):.1f}s, max={np.max(de):.2f}s, std={np.std(de):.2f}s (U[0,600] theory: mean=300.0, std=173.21)")
log(f"  KS vs Uniform[0, 600s]: D={ks_u.statistic:.5f}, p={ks_u.pvalue:.5f}")
log(f"  Apr-Jun vs Jul stability (n={len(tj):,} edges): r={np.corrcoef([x[0] for x in tj],[x[1] for x in tj])[0,1]:.6f}, MAE={np.mean([abs(x[0]-x[1]) for x in tj]):.2f}s")

dir_map = {(r[0], r[1]): r[3] for r in cov_dir}
int_edges = con.execute(f"""
WITH h3 AS (
  SELECT p.hops[1] AS a, p.hops[2] AS x, p.hops[3] AS b, p.TOTAL_DURATION AS dur,
         fa.d AS da, fx.d AS dx, fb.d AS db,
         coalesce(pAX.is_cov, FALSE) AS cAX, coalesce(pXB.is_cov, FALSE) AS cXB
  FROM p
  JOIN fast_delay fa ON p.hops[1] = fa.bic
  JOIN fast_delay fx ON p.hops[2] = fx.bic
  JOIN fast_delay fb ON p.hops[3] = fb.bic
  LEFT JOIN pair_cov pAX ON p.hops[1] = pAX.u AND p.hops[2] = pAX.v
  LEFT JOIN pair_cov pXB ON p.hops[2] = pXB.u AND p.hops[3] = pXB.v
  WHERE p.anom='NONE' AND p.path_len=3 AND NOT p.has_gap
    AND ( (coalesce(pAX.is_cov, FALSE) AND NOT coalesce(pXB.is_cov, FALSE))
       OR (NOT coalesce(pAX.is_cov, FALSE) AND coalesce(pXB.is_cov, FALSE)) )
)
SELECT CASE WHEN cAX THEN a ELSE x END AS u, CASE WHEN cAX THEN x ELSE b END AS v,
       count(*) AS n_int, avg(dur - da - dx - db) - {mu_all} AS de_int
FROM h3 GROUP BY 1, 2 HAVING count(*) >= 5
""").fetchall()
mx, my = [], []
for u, v, ni, di in int_edges:
    if (u, v) in dir_map:
        mx.append(dir_map[(u, v)]); my.append(di)
mx, my = np.array(mx), np.array(my)
log(f"  SAME-EDGE CROSS-PATH IDENTITY (clean key, n={len(mx):,} edges): r={np.corrcoef(mx,my)[0,1]:.6f}, MAE={np.mean(np.abs(mx-my)):.2f}s, mean_bias={np.mean(my-mx):+.2f}s")
log(f"[Part A finished in {time.time()-ta:.1f}s]")


# ==============================================================================
# PART B: WHY DID USD ROUNDED-WHOLE HAVE mean_eps = -0.1115?! (R1-05 / R1-06)
# ==============================================================================
tb = time.time()
log("\n" + "="*80)
log("PART B: SOLVING THE USD ROUNDED-WHOLE -0.1115 LN SHIFT (B vs C & FLOOR vs ROUND)")
log("="*80)

r_b1 = con.execute("""
SELECT ORDERING_TYPE, BENEFICIARY_TYPE,
       count(*) AS n,
       100.0 * avg(CASE WHEN CAST(round(USD_AMOUNT*100) AS BIGINT) % 100 = 0 THEN 1.0 ELSE 0.0 END) AS whole_pct,
       100.0 * avg(CASE WHEN CAST(round(USD_AMOUNT*100) AS BIGINT) % 1000 = 0 THEN 1.0 ELSE 0.0 END) AS div10_pct,
       median(USD_AMOUNT) AS med_usd
FROM p
WHERE anom='NONE' AND CURRENCY_CODE='USD'
GROUP BY 1, 2 ORDER BY 1, 2
""").fetchall()
log("\nB1. USD Rounding Rate by (ORDERING_TYPE, BENEFICIARY_TYPE):")
ptable(["O_type", "B_type", "n", "whole%", "div10%", "med_usd"], r_b1)

# Check if rounding pulls log-mean down via rounding direction (compare floor vs round on [10k, 100k) mantissa distribution!)
# Wait: check exact USD_AMOUNT distribution just below vs just above $10,000, $20,000, $50,000!
r_b2 = con.execute("""
SELECT
  CASE
    WHEN USD_AMOUNT >= 9000  AND USD_AMOUNT < 10000 THEN '[9k, 10k)'
    WHEN USD_AMOUNT = 10000                         THEN '=10k'
    WHEN USD_AMOUNT > 10000  AND USD_AMOUNT < 11000 THEN '(10k, 11k)'
    WHEN USD_AMOUNT >= 45000 AND USD_AMOUNT < 50000 THEN '[45k, 50k)'
    WHEN USD_AMOUNT = 50000                         THEN '=50k'
    WHEN USD_AMOUNT > 50000  AND USD_AMOUNT < 55000 THEN '(50k, 55k)'
  END AS bin,
  count(*) AS n,
  sum(CASE WHEN CAST(round(USD_AMOUNT*100) AS BIGINT) % 100 != 0 THEN 1 ELSE 0 END) AS n_cents,
  sum(CASE WHEN CAST(round(USD_AMOUNT*100) AS BIGINT) % 100 = 0 THEN 1 ELSE 0 END) AS n_whole
FROM p
WHERE anom='NONE' AND CURRENCY_CODE='USD'
  AND ((USD_AMOUNT >= 9000 AND USD_AMOUNT < 11000) OR (USD_AMOUNT >= 45000 AND USD_AMOUNT < 55000))
GROUP BY 1 ORDER BY 1
""").fetchall()
log("\nB2. Density Around $10,000 and $50,000 (Testing Round vs Floor & Why Rounded Mean is -0.11 ln Lower):")
ptable(["bin", "n_total", "n_cents", "n_whole"], r_b2)

# Check mean_eps for USD whole vs cents WITHIN (ORDERING_TYPE, BENEFICIARY_TYPE) AND WITHIN mag=4!
r_b3 = con.execute("""
WITH u AS (
  SELECT ORDERING_TYPE, BENEFICIARY_TYPE, USD_AMOUNT,
         (CAST(round(USD_AMOUNT*100) AS BIGINT) % 100 = 0) AS is_whole,
         ln(USD_AMOUNT) - 2.0*(ORDERING_TYPE='B')::INT - 2.0*(BENEFICIARY_TYPE='B')::INT AS y_adj
  FROM p WHERE anom='NONE' AND CURRENCY_CODE='USD' AND o_cc='US' AND USD_AMOUNT > 0
)
SELECT ORDERING_TYPE, BENEFICIARY_TYPE, is_whole, count(*) AS n, avg(y_adj) AS mean_y, stddev_samp(y_adj) AS sd_y
FROM u GROUP BY 1, 2, 3 ORDER BY 1, 2, 3
""").fetchall()
log("\nB3. US-USD mean(ln(USD) - 2Bo - 2Bb) & SD by Party Pair x is_whole:")
ptable(["O", "B", "is_whole", "n", "mean_y", "sd_y"], r_b3)
log(f"[Part B finished in {time.time()-tb:.1f}s]")


# ==============================================================================
# PART C: 0000-BANKS, CLEAN NON-IBAN BLOCKS, MIRROR EXCEPTIONS & 76-IBAN SEEDING (R1-07)
# ==============================================================================
tc = time.time()
log("\n" + "="*80)
log("PART C: CLEAN NON-IBAN BLOCKS, 0000-BANK FORENSICS, MIRROR EXCEPTIONS & 76-IBAN SEEDING")
log("="*80)

# C1. What are '0000' banks?!
r_c1 = con.execute("""
SELECT
  (substr(ORDERING_BIC8,1,4) = '0000') AS o_is_0000,
  (substr(BENEFICIARY_BIC8,1,4) = '0000') AS b_is_0000,
  count(*) AS n_tx,
  count(DISTINCT CASE WHEN substr(ORDERING_BIC8,1,4)='0000' THEN ORDERING_BIC8 END) AS n_o0000_bics,
  count(DISTINCT CASE WHEN substr(BENEFICIARY_BIC8,1,4)='0000' THEN BENEFICIARY_BIC8 END) AS n_b0000_bics
FROM p GROUP BY 1, 2 ORDER BY 1, 2
""").fetchall()
log("\nC1. What are '0000' BICs?! Traffic breakdown:")
ptable(["o_0000", "b_0000", "n_tx", "n_o0000_bics", "n_b0000_bics"], r_c1)

# Inspect how many rows have start_swap / end_swap when BIC starts with 0000!
r_c1b = con.execute("""
SELECT
  'ORDERING_0000' AS role, count(*) AS n,
  100.0 * avg(CASE WHEN ORDERING_BIC8 = hops[1] THEN 1.0 ELSE 0.0 END) AS pct_unswapped,
  count(DISTINCT o_cc) AS n_cc,
  count(DISTINCT ORDERING_ACCOUNT) AS n_accts
FROM p WHERE substr(ORDERING_BIC8,1,4) = '0000'
UNION ALL
SELECT
  'BENEF_0000' AS role, count(*) AS n,
  100.0 * avg(CASE WHEN BENEFICIARY_BIC8 = hops[len(hops)] THEN 1.0 ELSE 0.0 END) AS pct_unswapped,
  count(DISTINCT b_cc) AS n_cc,
  count(DISTINCT BENEFICIARY_ACCOUNT) AS n_accts
FROM p WHERE substr(BENEFICIARY_BIC8,1,4) = '0000'
""").fetchall()
ptable(["role", "n", "pct_unswapped%", "n_cc", "n_accts"], r_c1b)

# C2. CLEAN Account Universe (NORMAL + UNSWAPPED ONLY: ORDERING_BIC8=hops[1], BENEFICIARY_BIC8=hops[-1])!
con.execute("""
CREATE OR REPLACE TEMP TABLE clean_accts AS
WITH u AS (
  SELECT ORDERING_ACCOUNT AS acct, ORDERING_BIC8 AS bic, o_cc AS cc
  FROM p WHERE anom='NONE' AND NOT has_gap AND ORDERING_BIC8 = hops[1]
  UNION
  SELECT BENEFICIARY_ACCOUNT AS acct, BENEFICIARY_BIC8 AS bic, b_cc AS cc
  FROM p WHERE anom='NONE' AND NOT has_gap AND BENEFICIARY_BIC8 = hops[len(hops)]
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

# Check country-block disjointness & alphabetical ordering on CLEAN unswapped normal accounts!
r_c2 = con.execute("""
WITH blk AS (
  SELECT cc, count(*) AS n, min(cid) AS lo, max(cid) AS hi
  FROM clean_accts WHERE cid BETWEEN 0 AND 999999
  GROUP BY 1
),
ord AS (
  SELECT cc, n, lo, hi,
         lag(hi) OVER (ORDER BY lo) AS prev_hi,
         lag(cc) OVER (ORDER BY lo) AS prev_cc
  FROM blk
)
SELECT count(*) AS n_cc,
       sum(CASE WHEN prev_hi IS NOT NULL AND lo <= prev_hi THEN 1 ELSE 0 END) AS n_overlaps,
       sum(CASE WHEN prev_cc IS NOT NULL AND cc < prev_cc THEN 1 ELSE 0 END) AS n_alpha_inv
FROM ord
""").fetchone()
log(f"\nC2. CLEAN (normal + unswapped) country-block check across ALL {r_c2[0]} countries: overlaps={r_c2[1]}, alpha_inversions={r_c2[2]}")

# Check if ANY country STILL overlaps and print them!
r_c2_ov = con.execute("""
WITH blk AS (
  SELECT cc, count(*) AS n, min(cid) AS lo, max(cid) AS hi,
         quantile_cont(cid, 0.01) AS q01, quantile_cont(cid, 0.99) AS q99
  FROM clean_accts WHERE cid BETWEEN 0 AND 999999
  GROUP BY 1
),
ord AS (
  SELECT cc, n, lo, hi, q01, q99,
         lag(cc) OVER (ORDER BY q01) AS prev_cc,
         lag(hi) OVER (ORDER BY q01) AS prev_hi,
         lag(q99) OVER (ORDER BY q01) AS prev_q99
  FROM blk
)
SELECT prev_cc, cc, n, lo, hi, prev_hi, q01, prev_q99
FROM ord WHERE prev_hi IS NOT NULL AND lo <= prev_hi
LIMIT 15
""").fetchall()
if r_c2_ov:
    log(f"  Sample overlapping blocks (total printed={len(r_c2_ov)}):")
    ptable(["prev_cc", "cc", "n", "lo", "hi", "prev_hi", "q01", "prev_q99"], r_c2_ov)

# Check why `0000` banks had accounts from OTHER countries' cid ranges!
r_c2_0000 = con.execute("""
SELECT substr(bic,1,4)='0000' AS is_0000, is_iban, count(*) AS n_accts, count(DISTINCT bic) AS n_bics, count(DISTINCT cc) AS n_cc
FROM clean_accts GROUP BY 1, 2 ORDER BY 1, 2
""").fetchall()
log("\n  Clean accounts split by is_0000 x is_iban:")
ptable(["is_0000", "is_iban", "n_accts", "n_bics", "n_cc"], r_c2_0000)

# Now check country blocks EXCLUDING '0000' banks!
r_c2_no0 = con.execute("""
WITH blk AS (
  SELECT cc, count(*) AS n, min(cid) AS lo, max(cid) AS hi
  FROM clean_accts WHERE substr(bic,1,4) != '0000' AND cid BETWEEN 0 AND 999999
  GROUP BY 1
),
ord AS (
  SELECT cc, n, lo, hi,
         lag(hi) OVER (ORDER BY lo) AS prev_hi,
         lag(cc) OVER (ORDER BY lo) AS prev_cc
  FROM blk
)
SELECT count(*) AS n_cc,
       sum(CASE WHEN prev_hi IS NOT NULL AND lo <= prev_hi THEN 1 ELSE 0 END) AS n_overlaps,
       sum(CASE WHEN prev_cc IS NOT NULL AND cc < prev_cc THEN 1 ELSE 0 END) AS n_alpha_inv
FROM ord
""").fetchone()
log(f"  EXCLUDING '0000' banks: {r_c2_no0[0]} countries -> overlaps={r_c2_no0[1]}, alpha_inversions={r_c2_no0[2]}!!")

# Check non-IBAN template consistency EXCLUDING '0000' banks vs INCLUDING '0000' banks!
r_c2_tmpl = con.execute("""
WITH t AS (
  SELECT (substr(bic,1,4)='0000') AS is_0000, bic,
         regexp_replace(acct, '[0-9]', 'D', 'g') AS tmpl
  FROM clean_accts WHERE NOT is_iban
  GROUP BY 1, 2, 3
),
cnt AS (SELECT is_0000, bic, count(*) AS nt FROM t GROUP BY 1, 2)
SELECT is_0000, count(*) AS n_bics,
       sum(CASE WHEN nt=1 THEN 1 ELSE 0 END) AS single_tmpl,
       100.0 * avg(CASE WHEN nt=1 THEN 1.0 ELSE 0.0 END) AS pct_single,
       max(nt) AS max_nt
FROM cnt GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n  Non-IBAN bank template consistency (split by is_0000):")
ptable(["is_0000", "n_bics", "single_tmpl", "pct_single%", "max_nt"], r_c2_tmpl)

# C3. EXACT Mirror-Rule Check using DISJOINT clean non-0000 country blocks!
con.execute("""
CREATE OR REPLACE TEMP TABLE cc_blk_clean AS
SELECT cc, min(cid) AS lo, max(cid) AS hi
FROM clean_accts
WHERE substr(bic,1,4) != '0000' AND cid BETWEEN 0 AND 999999
GROUP BY 1
""")
# Also check if any country ONLY has 0000 banks
n_blk = con.execute("SELECT count(*) FROM cc_blk_clean").fetchone()[0]
log(f"\nC3. Exact Mirror-Rule Check using {n_blk} clean non-0000 disjoint country blocks:")
r_c3 = con.execute("""
WITH payees AS (
  SELECT DISTINCT
    BENEFICIARY_ACCOUNT AS acct,
    regexp_extract(BENEFICIARY_TOKENS, '<(?:country_code|country_name|city|post_code):([A-Z]{2})', 1) AS tok_cc
  FROM p
  WHERE anom = 'NONE'
),
dec AS (
  SELECT acct, tok_cc,
    (len(acct) = 28 AND regexp_matches(acct, '^_FAKE_[A-Z]{2}[0-9]{20}$')) AS is_iban,
    CASE
      WHEN len(acct) = 28 AND regexp_matches(acct, '^_FAKE_[A-Z]{2}[0-9]{20}$')
        THEN TRY_CAST(substr(acct, 15) AS BIGINT)
      ELSE TRY_CAST(regexp_replace(acct, '[^0-9]', '', 'g') AS BIGINT)
    END AS cid
  FROM payees WHERE tok_cc != ''
),
m AS (
  SELECT d.is_iban, d.acct, d.cid, (999999 - d.cid) AS mcid, d.tok_cc, b.cc AS mir_cc
  FROM dec d
  LEFT JOIN cc_blk_clean b ON (999999 - d.cid) BETWEEN b.lo AND b.hi
)
SELECT is_iban, count(*) AS n_tot,
       sum(CASE WHEN mir_cc IS NOT NULL THEN 1 ELSE 0 END) AS n_in_blk,
       100.0 * avg(CASE WHEN mir_cc IS NOT NULL THEN (CASE WHEN tok_cc = mir_cc THEN 1.0 ELSE 0.0 END) END) AS mir_match_pct,
       sum(CASE WHEN mir_cc IS NOT NULL AND tok_cc != mir_cc THEN 1 ELSE 0 END) AS n_mismatch
FROM m GROUP BY 1 ORDER BY 1
""").fetchall()
ptable(["is_iban", "n_tot", "n_in_blk", "mir_match%", "n_mismatch"], r_c3)

# Inspect 10 mirror-rule mismatches!
r_c3_ex = con.execute("""
WITH payees AS (
  SELECT DISTINCT
    BENEFICIARY_ACCOUNT AS acct,
    regexp_extract(BENEFICIARY_TOKENS, '<(?:country_code|country_name|city|post_code):([A-Z]{2})', 1) AS tok_cc
  FROM p WHERE anom = 'NONE'
),
dec AS (
  SELECT acct, tok_cc,
    CASE WHEN len(acct) = 28 AND regexp_matches(acct, '^_FAKE_[A-Z]{2}[0-9]{20}$')
      THEN TRY_CAST(substr(acct, 15) AS BIGINT)
      ELSE TRY_CAST(regexp_replace(acct, '[^0-9]', '', 'g') AS BIGINT) END AS cid
  FROM payees WHERE tok_cc != ''
)
SELECT d.acct, d.cid, (999999 - d.cid) AS mcid, b.cc AS mir_cc, d.tok_cc, b.lo, b.hi
FROM dec d JOIN cc_blk_clean b ON (999999 - d.cid) BETWEEN b.lo AND b.hi
WHERE d.tok_cc != b.cc
LIMIT 12
""").fetchall()
log("  Sample Mirror-Rule Mismatches (checking why ~0.013% don't match):")
ptable(["acct", "cid", "mcid", "mir_cc", "tok_cc", "blk_lo", "blk_hi"], r_c3_ex)

# C4. Bank-Seeding Exact Constant-Offset Verification across ALL 76 IBAN countries (clean non-0000)!
r_c4 = con.execute("""
WITH iban_b AS (
  SELECT cc, cid, CAST(substr(bic, 1, 4) AS INT) AS bnum,
         max(CAST(substr(bic, 1, 4) AS INT)) OVER (PARTITION BY cc) AS max_bn,
         min(cid) OVER (PARTITION BY cc) AS min_cid
  FROM clean_accts WHERE is_iban AND substr(bic,1,4) != '0000'
),
seeded AS (
  SELECT cc, cid, bnum, (cid - bnum) AS off_val
  FROM iban_b WHERE cid < min_cid + max_bn
),
per_cc AS (
  SELECT cc, count(*) AS n_s, count(DISTINCT off_val) AS n_dist
  FROM seeded GROUP BY 1
)
SELECT count(*) AS n_iban_cc,
       sum(CASE WHEN n_dist = 1 THEN 1 ELSE 0 END) AS exact_const_cc,
       sum(n_s) AS tot_seeded,
       max(n_dist) AS max_dist
FROM per_cc
""").fetchone()
log(f"\nC4. Bank-Seeding Constant-Offset across ALL {r_c4[0]} IBAN countries: {r_c4[1]}/{r_c4[0]} ({100*r_c4[1]/r_c4[0]:.2f}%) exact constant (cid - bank_num) over {r_c4[2]:,} seeded accts (max_dist={r_c4[3]})")
log(f"[Part C finished in {time.time()-tc:.1f}s]")


# ==============================================================================
# PART D: STATION 7 ANOMALY FORENSICS (R1-08)
# ==============================================================================
td = time.time()
log("\n" + "="*80)
log("PART D: INDEPENDENT VALIDATION OF R1-08 (MULES, DUPLICATE, FAT-FINGER, CEO, RECALL)")
log("="*80)

# Build Apr-Jun bank tier table for Fat-Finger & CEO checks
bt_rows = con.execute("""
WITH adj AS (
  SELECT o_cc, ORDERING_BIC8 AS bic,
         ln(USD_AMOUNT) - 2.0*(ORDERING_TYPE='B')::INT - 2.0*(BENEFICIARY_TYPE='B')::INT AS y_adj
  FROM p WHERE anom='NONE' AND NOT is_jul AND USD_AMOUNT > 0
)
SELECT o_cc, bic, count(*) AS n, avg(y_adj) AS m FROM adj GROUP BY 1, 2 HAVING count(*) >= 30
""").fetchall()
by_cc = defaultdict(list)
for cc, bic, n, m in bt_rows: by_cc[cc].append((bic, n, m))
bt_map = {}
for cc, blist in by_cc.items():
    if len(blist) < 10: continue
    ms = np.array([b[2] for b in blist])
    c0, c1 = np.percentile(ms, 25), np.percentile(ms, 75)
    for _ in range(25):
        lbl = (np.abs(ms - c1) < np.abs(ms - c0)).astype(int)
        if np.sum(lbl==0)==0 or np.sum(lbl==1)==0: break
        c0 = np.mean(ms[lbl==0]); c1 = np.mean(ms[lbl==1])
    if c1 - c0 < 0.5: continue
    for (bic, n, m), l in zip(blist, lbl): bt_map[bic] = int(l)
con.execute("CREATE OR REPLACE TEMP TABLE bt_train (bic VARCHAR, tier INT)")
con.executemany("INSERT INTO bt_train VALUES (?, ?)", list(bt_map.items()))

# D1. Mule Pool
r_d1 = con.execute("""
WITH mules AS (
  SELECT DISTINCT BENEFICIARY_ACCOUNT AS acct, BENEFICIARY_TYPE AS btype
  FROM p WHERE anom IN ('ROMANCE_SCAM', 'CEO_SCAM', 'ACCOUNT_REPLACEMENT_SCAM')
),
na AS (
  SELECT DISTINCT BENEFICIARY_ACCOUNT AS acct FROM p WHERE anom='NONE'
  UNION SELECT DISTINCT ORDERING_ACCOUNT AS acct FROM p WHERE anom='NONE'
)
SELECT count(DISTINCT m.acct), count(*) - count(DISTINCT m.acct),
       100.0 * avg(CASE WHEN m.btype='B' THEN 1.0 ELSE 0.0 END),
       sum(CASE WHEN na.acct IS NOT NULL THEN 1 ELSE 0 END)
FROM mules m LEFT JOIN na ON m.acct = na.acct
""").fetchone()
log(f"\nD1. Mule Pool: {r_d1[0]} unique accounts, {r_d1[1]} mixed B/C, {r_d1[2]:.2f}% B / {100-r_d1[2]:.2f}% C, {r_d1[3]} also in normal traffic")

# D2. DUPLICATE_PAYMENT Exact Order-Statistic Timing Check!
log("\nD2. DUPLICATE_PAYMENT Order-Statistic Timing Check:")
dup_rows = con.execute(f"""
SELECT ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT, BIC8_PATH, TOTAL_DURATION, ORDERING_TYPE, EPOCH_SECONDS
FROM '{PARQ_ORD}' WHERE ANOMALY_TYPE = 'DUPLICATE_PAYMENT'
ORDER BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, EPOCH_SECONDS
""").fetchall()
blocks, cur = [], []
for r in dup_rows:
    if cur and (r[0] != cur[-1][0] or r[1] != cur[-1][1] or r[6] - cur[-1][6] > 10000):
        blocks.append(cur); cur = [r]
    else:
        cur.append(r)
if cur: blocks.append(cur)

by_k = defaultdict(list)
id_a = id_p = id_d = 0
bs, cs = [], []
for blk in blocks:
    ts = sorted([x[6] for x in blk]); sp = ts[-1] - ts[0]
    by_k[len(blk)].append(sp)
    (bs if blk[0][5]=='B' else cs).append(sp)
    if len({x[2] for x in blk}) == 1: id_a += 1
    if len({x[3] for x in blk}) == 1: id_p += 1
    if len({x[4] for x in blk}) == 1: id_d += 1
mw = stats.mannwhitneyu(bs, cs)
log(f"  Rows={len(dup_rows)}, blocks={len(blocks)} | Identical: amt={id_a}/{len(blocks)}, path={id_p}/{len(blocks)}, dur={id_d}/{len(blocks)}")
log(f"  B (n={len(bs)}, med={np.median(bs):.1f}s) vs C (n={len(cs)}, med={np.median(cs):.1f}s): MW p={mw.pvalue:.4f}")
r_d2 = []
for k in sorted(by_k.keys()):
    sp = np.array(by_k[k])
    ks_iid = stats.kstest(sp / 7200.0, "beta", args=(k - 1, 2))
    ks_t0  = stats.kstest(sp / 7200.0, "beta", args=(k - 1, 1))
    r_d2.append((k, len(sp), np.mean(sp), np.median(sp), np.max(sp), 7200*(k-1)/(k+1), ks_iid.pvalue, 7200*(k-1)/k, ks_t0.pvalue))
ptable(["k", "n_blk", "obs_mean", "obs_med", "obs_max", "E_iid_U", "KS_p_iidU", "E_t0+U", "KS_p_t0+U"], r_d2)

# D3. FAT_FINGER_MISTAKE Deep Audit (Solving USD tz=2 Mystery!)
log("\nD3. FAT_FINGER_MISTAKE Deep Audit (Exact Station-3 Residual + USD tz=2 Mystery):")
ff_rows = con.execute("""
WITH cc_a AS (
  SELECT p.o_cc, avg(ln(p.USD_AMOUNT) - 1.0*bt.tier - 2.0*(p.ORDERING_TYPE='B')::INT - 2.0*(p.BENEFICIARY_TYPE='B')::INT) AS alpha
  FROM p JOIN bt_train bt ON p.ORDERING_BIC8 = bt.bic
  WHERE p.anom='NONE' AND p.USD_AMOUNT > 0 GROUP BY 1
)
SELECT p.CURRENCY_CODE, p.USD_AMOUNT,
       (ln(p.USD_AMOUNT) - (ca.alpha + 1.0*bt.tier + 2.0*(p.ORDERING_TYPE='B')::INT + 2.0*(p.BENEFICIARY_TYPE='B')::INT)) / ln(10.0) AS dl
FROM p JOIN bt_train bt ON p.ORDERING_BIC8 = bt.bic JOIN cc_a ca ON p.o_cc = ca.o_cc
WHERE p.anom='FAT_FINGER_MISTAKE' AND p.USD_AMOUNT > 0
""").fetchall()
dl_all = np.array([r[2] for r in ff_rows])
ks_g = np.array([-3, -2, -1, 0, 1, 2, 3, 4], dtype=float)
sig = 2.0258 / math.log(10.0)
w_em = np.ones(len(ks_g)) / len(ks_g)
for _ in range(300):
    lik = np.exp(-0.5 * ((dl_all[:, None] - ks_g[None, :]) / sig) ** 2) * w_em[None, :]
    w_em = np.mean(lik / np.sum(lik, axis=1, keepdims=True), axis=0)
log(f"  Station-3-model EM on n={len(dl_all)} fat-finger rows:")
log("    " + " | ".join(f"k={int(k):+d}: {100*w:.2f}%" for k, w in zip(ks_g, w_em)))

def tz_cents(amt):
    c = int(round(amt * 100))
    if c == 0: return 0
    tz = 0
    while c % 10 == 0: c //= 10; tz += 1
    return tz

usd_ff = [(r[1], r[2], tz_cents(r[1])) for r in ff_rows if r[0] == 'USD']
log(f"  USD fat-finger (n={len(usd_ff)}): tz breakdown + mean d_log10:")
for t in range(6):
    sub = [x for x in usd_ff if (x[2] == t if t < 5 else x[2] >= 5)]
    lbl = f"tz={t}" if t < 5 else "tz>=5"
    log(f"    {lbl:5s}: n={len(sub):3d} ({100*len(sub)/len(usd_ff):5.2f}%) | med_amt=${np.median([x[0] for x in sub]):12,.2f} | mean_dl={np.mean([x[1] for x in sub]):+.2f}")

# CHECK: What if FAT_FINGER multiplies BEFORE rounding vs AFTER rounding?!
# Look at tz=2 amounts with dl > 0 vs dl < 0! If tz=2 came from plain integer rounding AFTER multiplying by 10^k,
# then tz=2 would happen EVEN for k=+3 and k=+4 (e.g. $54,283,197.00)! Look at line 667-668 of analyst_r1_frontier.txt!!
# Line 667 (k_est=3): tz2=22.6%!! Line 668 (k_est=4): tz2=4.3%, tz3=27.7%, tz4=53.2%!!
# Let's check actual largest USD fat-finger amounts with tz=2 and tz=3!
usd_ff_all = con.execute("SELECT USD_AMOUNT FROM p WHERE anom='FAT_FINGER_MISTAKE' AND CURRENCY_CODE='USD' ORDER BY USD_AMOUNT DESC").fetchnumpy()["USD_AMOUNT"]
tz2_hi = [x for x in usd_ff_all if tz_cents(x) == 2 and x >= 1e5][:12]
tz3_hi = [x for x in usd_ff_all if tz_cents(x) == 3 and x >= 1e6][:12]
tz4_hi = [x for x in usd_ff_all if tz_cents(x) == 4 and x >= 1e7][:12]
log(f"  Largest USD fat-finger with tz=2 (whole, not div10): {[f'{x:,.2f}' for x in tz2_hi]}")
log(f"  Largest USD fat-finger with tz=3 (div10, not div100): {[f'{x:,.2f}' for x in tz3_hi]}")
log(f"  Largest USD fat-finger with tz=4 (div100, not div1000): {[f'{x:,.2f}' for x in tz4_hi]}")

# D4. CEO_SCAM Deep Audit — Testing our Low-Tier Slicing Artifact Hypothesis!!
log("\nD4. CEO_SCAM Deep Audit (Testing Low-Tier Bank Anomaly Across ALL Bands Without Upper Cap!):")
ceo_rows = con.execute("""
SELECT p.USD_AMOUNT, ln(p.USD_AMOUNT) AS ln_u, bt.tier, p.o_cc, p.ORDERING_BIC8
FROM p LEFT JOIN bt_train bt ON p.ORDERING_BIC8 = bt.bic
WHERE p.anom='CEO_SCAM' AND p.USD_AMOUNT > 0
""").fetchall()
ln_c = np.array([r[1] for r in ceo_rows]).reshape(-1, 1)
for nc in (1, 2, 3):
    gm = GaussianMixture(n_components=nc, n_init=20, random_state=42).fit(ln_c)
    o = np.argsort(gm.means_.ravel())
    cs_str = ", ".join(f"w={gm.weights_[i]:.3f}/med=${math.exp(gm.means_[i,0]):,.0f}/sd={math.sqrt(gm.covariances_[i,0,0]):.2f}" for i in o)
    log(f"  {nc}-comp GMM (n={len(ln_c)}): BIC={gm.bic(ln_c):.1f} | {cs_str}")

ceo_t = [r for r in ceo_rows if r[2] is not None]
bands = [(0, 1e3, "<$1k"), (1e3, 1e5, "$1k-$100k"), (1e5, 1e6, "$100k-$1M"), (1e6, 2.5e6, "$1M-$2.5M"),
         (2.5e6, 12e6, "$2.5M-$12M"), (12e6, 50e6, "$12M-$50M"), (50e6, 1e12, ">$50M"), (2.5e6, 1e12, "ALL >=$2.5M")]
r_d4 = []
for lo, hi, lbl in bands:
    sub = [r for r in ceo_t if lo <= r[0] < hi]
    n0 = sum(1 for r in sub if r[2] == 0); n1 = sum(1 for r in sub if r[2] == 1)
    r_d4.append((lbl, len(sub), n0, n1, 100.0*n1/len(sub) if sub else np.nan))
ptable(["USD_band", "n", "low_tier", "high_tier", "hi_tier%"], r_d4)

# Also check mean/median ln(USD) for CEO_SCAM by bank_tier overall, AND check if CEO_SCAM >= $2.5M is a FIXED USD target or bank-tier-dependent!
t0_amts = [r[0] for r in ceo_t if r[2] == 0]; t1_amts = [r[0] for r in ceo_t if r[2] == 1]
log(f"  CEO_SCAM overall: low_tier n={len(t0_amts)} (med=${np.median(t0_amts):,.0f}, q90=${np.percentile(t0_amts,90):,.0f}, max=${np.max(t0_amts):,.0f})")
log(f"  CEO_SCAM overall: hi_tier  n={len(t1_amts)} (med=${np.median(t1_amts):,.0f}, q90=${np.percentile(t1_amts,90):,.0f}, max=${np.max(t1_amts):,.0f})")

# D5. CUSTOMER_RECALL CSV-Order Neighbor & Reverse-Match Check!
log("\nD5. CUSTOMER_RECALL CSV-Order Neighbor & Reverse-Payment Check:")
rec_nbr = con.execute(f"""
WITH ord AS (
  SELECT row_number() OVER () AS rn, coalesce(ANOMALY_TYPE,'NONE') AS anom,
         ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT
  FROM '{PARQ_ORD}'
),
rec AS (SELECT * FROM ord WHERE anom='CUSTOMER_RECALL')
SELECT count(*),
       sum(CASE WHEN o1.ORDERING_ACCOUNT=r.ORDERING_ACCOUNT THEN 1 ELSE 0 END),
       sum(CASE WHEN o2.ORDERING_ACCOUNT=r.ORDERING_ACCOUNT THEN 1 ELSE 0 END),
       sum(CASE WHEN o1.USD_AMOUNT=r.USD_AMOUNT THEN 1 ELSE 0 END),
       sum(CASE WHEN o2.USD_AMOUNT=r.USD_AMOUNT THEN 1 ELSE 0 END),
       sum(CASE WHEN o2.ORDERING_ACCOUNT=r.BENEFICIARY_ACCOUNT AND o2.BENEFICIARY_ACCOUNT=r.ORDERING_ACCOUNT THEN 1 ELSE 0 END)
FROM rec r LEFT JOIN ord o1 ON o1.rn=r.rn-1 LEFT JOIN ord o2 ON o2.rn=r.rn+1
""").fetchone()
rec_rev = con.execute("""
WITH rec AS (SELECT ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT FROM p WHERE anom='CUSTOMER_RECALL')
SELECT count(*) FROM rec r JOIN p
  ON p.ORDERING_ACCOUNT=r.BENEFICIARY_ACCOUNT AND p.BENEFICIARY_ACCOUNT=r.ORDERING_ACCOUNT AND abs(p.USD_AMOUNT-r.USD_AMOUNT)<0.01
""").fetchone()[0]
log(f"  Recall n={rec_nbr[0]} | CSV neighbors: prev_sender={rec_nbr[1]}, next_sender={rec_nbr[2]}, prev_amt={rec_nbr[3]}, next_amt={rec_nbr[4]}, next_rev={rec_nbr[5]} | Global exact reverse match={rec_rev}")
log(f"[Part D finished in {time.time()-td:.1f}s]")


# ==============================================================================
# PART E: COVERED PAIR ASSIGNMENT — TEMPORAL & GROUP-BY-SENDER CV (R1-09, CLEAN KEY)
# ==============================================================================
te = time.time()
log("\n" + "="*80)
log("PART E: INDEPENDENT VALIDATION OF R1-09 (CLEAN (h1,hl) KEY, TEMPORAL & GROUP-BY-SENDER CV)")
log("="*80)

pf = con.execute("""
WITH bv AS (SELECT hops[1] AS bic, count(*) AS s_vol, count(DISTINCT hops[len(hops)]) AS s_deg FROM p WHERE anom='NONE' GROUP BY 1),
     rv AS (SELECT hops[len(hops)] AS bic, count(*) AS r_vol, count(DISTINCT hops[1]) AS r_deg FROM p WHERE anom='NONE' GROUP BY 1),
     pa AS (
       SELECT hops[1] AS u, hops[len(hops)] AS v, count(*) AS tot_vol,
              sum(CASE WHEN TRANSACTION_TYPE_CODE='Covered' THEN 1 ELSE 0 END) AS n_cov,
              sum(CASE WHEN NOT is_jul AND TRANSACTION_TYPE_CODE IN ('Covered','Indirect') THEN 1 ELSE 0 END) AS n_nd_tr,
              sum(CASE WHEN is_jul AND TRANSACTION_TYPE_CODE IN ('Covered','Indirect') THEN 1 ELSE 0 END) AS n_nd_ju,
              (substr(hops[1],5,2) = substr(hops[len(hops)],5,2))::INT AS same_cc
       FROM p WHERE anom='NONE'
       GROUP BY 1, 2
       HAVING sum(CASE WHEN TRANSACTION_TYPE_CODE IN ('Covered','Indirect') THEN 1 ELSE 0 END) >= 1
     )
SELECT pa.u, pa.v, (pa.n_cov > 0)::INT AS y, (pa.n_nd_tr=0 AND pa.n_nd_ju>0)::INT AS is_ju_new,
       ln(pa.tot_vol+1.0), ln(coalesce(bv.s_vol,1)+1.0), ln(coalesce(bv.s_deg,1)+1.0),
       ln(coalesce(rv.r_vol,1)+1.0), ln(coalesce(rv.r_deg,1)+1.0),
       coalesce(su.is_slow::INT, -1), coalesce(sv.is_slow::INT, -1),
       pa.same_cc, (hu.home_ccy = hv.home_ccy)::INT
FROM pa
LEFT JOIN bv ON pa.u = bv.bic LEFT JOIN rv ON pa.v = rv.bic
LEFT JOIN bank_spd su ON pa.u = su.bic LEFT JOIN bank_spd sv ON pa.v = sv.bic
LEFT JOIN cc_home hu ON substr(pa.u,5,2) = hu.cc LEFT JOIN cc_home hv ON substr(pa.v,5,2) = hv.cc
""").fetchall()

s_arr = np.array([r[0] for r in pf])
y_c = np.array([r[2] for r in pf])
ju_m = np.array([r[3] for r in pf]) == 1
tr_m = ~ju_m
X_exo = np.array([[r[5], r[6], r[7], r[8], r[9], r[10], r[11], r[12]] for r in pf], dtype=np.float64)
X_all = np.column_stack([X_exo, np.array([r[4] for r in pf], dtype=np.float64)])

prior = np.mean(y_c[tr_m])
ss = defaultdict(float); sc = defaultdict(float)
for s, y in zip(s_arr[tr_m], y_c[tr_m]): ss[s] += y; sc[s] += 1.0
sr = np.array([(ss[s] + 5.0*prior)/(sc[s] + 5.0) for s in s_arr])
X_exo_s = np.column_stack([X_exo, sr])
X_all_s = np.column_stack([X_all, sr])

m1 = HistGradientBoostingClassifier(max_depth=6, random_state=42).fit(X_exo_s[tr_m], y_c[tr_m])
p1 = m1.predict_proba(X_exo_s[ju_m])[:, 1]
m2 = HistGradientBoostingClassifier(max_depth=6, random_state=42).fit(X_all_s[tr_m], y_c[tr_m])
p2 = m2.predict_proba(X_all_s[ju_m])[:, 1]
nll_te = log_loss(y_c[ju_m], np.full(np.sum(ju_m), np.mean(y_c[ju_m])))
log(f"  Clean (h1,hl) pairs={len(y_c):,} (Cov={np.sum(y_c):,}, {100*np.mean(y_c):.3f}%) | Train={np.sum(tr_m):,} | NEW Jul-only={np.sum(ju_m):,} (Cov={100*np.mean(y_c[ju_m]):.3f}%)")
log(f"  Temporal Holdout (NEW Jul pairs): Exog+SenderRate GBDT AUC={roc_auc_score(y_c[ju_m], p1):.4f} (R2={1 - log_loss(y_c[ju_m], p1)/nll_te:.4f})")
log(f"  Temporal Holdout (NEW Jul pairs): Full(+PairVol)  GBDT AUC={roc_auc_score(y_c[ju_m], p2):.4f} (R2={1 - log_loss(y_c[ju_m], p2)/nll_te:.4f})")

gkf = GroupKFold(n_splits=5)
oof_g = np.zeros(len(y_c))
for ti, vi in gkf.split(X_all, y_c, groups=s_arr):
    oof_g[vi] = HistGradientBoostingClassifier(max_depth=6, random_state=42).fit(X_all[ti], y_c[ti]).predict_proba(X_all[vi])[:, 1]
nll_all = log_loss(y_c, np.full(len(y_c), np.mean(y_c)))
log(f"  GroupKFold-by-Sender (UNSEEN senders): Full GBDT AUC={roc_auc_score(y_c, oof_g):.4f} (R2={1 - log_loss(y_c, oof_g)/nll_all:.4f})")
log(f"[Part E finished in {time.time()-te:.1f}s]")


# ==============================================================================
# PART F: FX ENGINE & 2 EUR ROLLOVER EXCEPTIONS (R1-10)
# ==============================================================================
tf = time.time()
log("\n" + "="*80)
log("PART F: INDEPENDENT VALIDATION OF R1-10 (FX WALK, 2 EUR EXCEPTIONS & EXTRA PEGS)")
log("="*80)

eur_fx = con.execute("""
WITH dm AS (
  SELECT date_trunc('day', ts) AS dt, USD_AMOUNT, count(*) AS cnt,
         row_number() OVER (PARTITION BY date_trunc('day', ts) ORDER BY count(*) DESC) AS rn
  FROM p WHERE anom='NONE' AND CURRENCY_CODE='EUR' AND USD_AMOUNT BETWEEN 8000 AND 14000
  GROUP BY 1, 2
)
SELECT dt, USD_AMOUNT / 10000.0 AS rate FROM dm WHERE rn = 1 ORDER BY dt
""").fetchall()
eur_steps = [(eur_fx[i][0], eur_fx[i-1][1], eur_fx[i][1], eur_fx[i][1]/eur_fx[i-1][1] - 1.0) for i in range(1, len(eur_fx))]
st_e = np.array([s[3] for s in eur_steps])
ks_e = stats.kstest(st_e, "uniform", args=(-0.015, 0.030))
log(f"  EUR daily steps (n={len(st_e)}): min={100*np.min(st_e):.3f}%, max={100*np.max(st_e):.3f}%, sd={100*np.std(st_e):.4f}%, KS vs U[-1.5%,1.5%]: D={ks_e.statistic:.4f}, p={ks_e.pvalue:.4f}")

big_d = [s for s in eur_steps if abs(s[3]) > 0.008]
con.execute("CREATE OR REPLACE TEMP TABLE eur_big (dt TIMESTAMP, prev_r DOUBLE, cur_r DOUBLE, step DOUBLE)")
con.executemany("INSERT INTO eur_big VALUES (?, ?, ?, ?)", big_d)

r_f1 = con.execute("""
WITH win AS (
  SELECT p.ts, (p.EPOCH_SECONDS - epoch(b.dt)) AS sec, p.USD_AMOUNT, p.anom,
         abs(p.USD_AMOUNT / b.prev_r - round(p.USD_AMOUNT / b.prev_r / 100.0)*100.0) AS ep,
         abs(p.USD_AMOUNT / b.cur_r  - round(p.USD_AMOUNT / b.cur_r  / 100.0)*100.0) AS ec
  FROM p JOIN eur_big b ON p.EPOCH_SECONDS BETWEEN epoch(b.dt) - 7200 AND epoch(b.dt) + 7200
  WHERE p.CURRENCY_CODE='EUR' AND p.USD_AMOUNT >= 500
)
SELECT (sec >= 0) AS after_mid,
       sum(CASE WHEN ep < 0.05 AND ec >= 0.5 THEN 1 ELSE 0 END) AS match_prev,
       sum(CASE WHEN ec < 0.05 AND ep >= 0.5 THEN 1 ELSE 0 END) AS match_cur
FROM win GROUP BY 1 ORDER BY 1
""").fetchall()
log(f"  EUR big-step rollover counts (n_days={len(big_d)}):")
ptable(["after_mid", "match_prev", "match_cur"], r_f1)

r_f2 = con.execute("""
WITH win AS (
  SELECT p.ts, (p.EPOCH_SECONDS - epoch(b.dt)) AS sec, p.USD_AMOUNT, p.anom, p.ORDERING_BIC8,
         p.USD_AMOUNT / b.prev_r AS lp, p.USD_AMOUNT / b.cur_r AS lc,
         abs(p.USD_AMOUNT / b.prev_r - round(p.USD_AMOUNT / b.prev_r / 100.0)*100.0) AS ep,
         abs(p.USD_AMOUNT / b.cur_r  - round(p.USD_AMOUNT / b.cur_r  / 100.0)*100.0) AS ec
  FROM p JOIN eur_big b ON p.EPOCH_SECONDS BETWEEN epoch(b.dt) - 7200 AND epoch(b.dt) + 7200
  WHERE p.CURRENCY_CODE='EUR' AND p.USD_AMOUNT >= 500
)
SELECT ts, sec, USD_AMOUNT, anom, ORDERING_BIC8, lp, lc
FROM win
WHERE (sec < 0 AND ec < 0.05 AND ep >= 0.5) OR (sec >= 0 AND ep < 0.05 AND ec >= 0.5)
LIMIT 15
""").fetchall()
log(f"  Forensic inspection of rollover exceptions ({len(r_f2)} rows):")
ptable(["ts", "sec_from_mid", "USD_AMOUNT", "anom", "ORDERING_BIC8", "loc_prev", "loc_cur"], r_f2)

# Extra pegged currencies
peg_rows = []
for ccy_p, lo_u, hi_u, unit in [('HKD', 1000, 1800, 10000.0), ('AED', 2000, 3500, 10000.0), ('SAR', 2000, 3500, 10000.0),
                                ('QAR', 2000, 3500, 10000.0), ('KWD', 20000, 45000, 10000.0), ('XOF', 10, 30, 10000.0)]:
    fxp = con.execute(f"""
    WITH dm AS (
      SELECT date_trunc('day', ts) AS dt, USD_AMOUNT, count(*) AS cnt,
             row_number() OVER (PARTITION BY date_trunc('day', ts) ORDER BY count(*) DESC) AS rn
      FROM p WHERE anom='NONE' AND CURRENCY_CODE='{ccy_p}' AND USD_AMOUNT BETWEEN {lo_u} AND {hi_u}
      GROUP BY 1, 2 HAVING count(*) >= 3
    )
    SELECT dt, USD_AMOUNT / {unit} AS r FROM dm WHERE rn = 1 ORDER BY dt
    """).fetchall()
    steps = []
    for i in range(1, len(fxp)):
        if (fxp[i][0] - fxp[i-1][0]).days == 1:
            st = fxp[i][1] / fxp[i-1][1] - 1.0
            if abs(st) < 0.05: steps.append(st)
    if len(steps) >= 15:
        st = np.array(steps)
        ks = stats.kstest(st, "uniform", args=(-0.015, 0.030))
        rates = [x[1] for x in fxp]
        peg_rows.append((ccy_p, len(fxp), len(st), 100*np.min(st), 100*np.max(st), 100*np.std(st), ks.pvalue, 100*(max(rates)/min(rates)-1)))
log("\n  Extra pegged currencies check:")
ptable(["ccy", "days", "1d_steps", "min%", "max%", "sd%", "KS_U_p", "90d_range%"], peg_rows)
log(f"[Part F finished in {time.time()-tf:.1f}s]")


# ==============================================================================
# PART G: EXACT LOCAL-TIME 13 ISO WEEKS, START-SWAP TZ & INTRA-HOUR (R1-11)
# ==============================================================================
tg = time.time()
log("\n" + "="*80)
log("PART G: INDEPENDENT VALIDATION OF R1-11 (EXACT LOCAL 13 ISO WEEKS, START-SWAP TZ, INTRA-HOUR)")
log("="*80)

# Infer January UTC offset (in 0.5-hour steps!! Testing -11.0 to +14.0 by 0.5h!) for ALL 228 countries!
# Build 336 half-hour weekly bins (168 * 2) for GB (UTC+0)!
gb_336 = con.execute("""
SELECT ((extract('isodow' FROM ts)::INT - 1)*48 + extract('hour' FROM ts)::INT * 2 + (extract('minute' FROM ts)::INT >= 30)::INT) AS b,
       count(*)::DOUBLE AS n
FROM p WHERE anom='NONE' AND substr(hops[1],5,2)='GB' GROUP BY 1
""").fetchall()
v_gb = np.zeros(336)
for b, n in gb_336: v_gb[b] = n
v_gb /= np.sum(v_gb)

cc_336_rows = con.execute("""
SELECT substr(hops[1],5,2) AS cc,
       ((extract('isodow' FROM ts)::INT - 1)*48 + extract('hour' FROM ts)::INT * 2 + (extract('minute' FROM ts)::INT >= 30)::INT) AS b,
       count(*)::DOUBLE AS n
FROM p WHERE anom='NONE' GROUP BY 1, 2
""").fetchall()
cc_336 = defaultdict(lambda: np.zeros(336))
for cc, b, n in cc_336_rows: cc_336[cc][b] = n

cc_tz_sec = {}
for cc, vec in cc_336.items():
    if np.sum(vec) < 20:
        cc_tz_sec[cc] = 0; continue
    best_off, best_r = 0, -2.0
    for half_h in range(-22, 29): # -11.0h to +14.0h in 0.5h steps
        r = np.corrcoef(np.roll(vec, half_h), v_gb)[0, 1]
        if r > best_r:
            best_r = r; best_off = half_h * 1800
    cc_tz_sec[cc] = best_off

top15 = sorted(cc_336.keys(), key=lambda c: -np.sum(cc_336[c]))[:15]
log("  Inferred half-hour January UTC offsets (top 15 + IN/IR): " +
    ", ".join(f"{c}:UTC{cc_tz_sec[c]/3600:+.1f}" for c in top15 + [x for x in ('IN','IR','NP','AU') if x not in top15 and x in cc_tz_sec]))

con.execute("CREATE OR REPLACE TEMP TABLE cc_tz_tbl (cc VARCHAR, tz_s INT)")
con.executemany("INSERT INTO cc_tz_tbl VALUES (?, ?)", list(cc_tz_sec.items()))

log("\nG1. EXACT 13 ISO WEEKLY COUNTS IN LOCAL JANUARY TIME (ALL 10,000,000 rows):")
wk_loc = con.execute("""
WITH loc AS (
  SELECT p.anom, make_timestamp((p.EPOCH_SECONDS + coalesce(t.tz_s, 0)) * 1000000) AS lts
  FROM p LEFT JOIN cc_tz_tbl t ON substr(p.hops[1],5,2) = t.cc
)
SELECT date_trunc('week', lts) AS local_mon,
       count(*) AS n_all,
       count(*) / 50000.0 AS units_50k,
       CAST(round(count(*) / 50000.0) * 50000 AS BIGINT) AS target_50k,
       count(*) - CAST(round(count(*) / 50000.0) * 50000 AS BIGINT) AS diff_rows
FROM loc GROUP BY 1 ORDER BY 1
""").fetchall()
ptable(["local_iso_mon", "n_all", "units_50k", "target_50k", "diff_rows"], wk_loc)

# Boundary check!
ob = con.execute("""
WITH loc AS (
  SELECT substr(p.hops[1],5,2) AS cc, p.anom, coalesce(t.tz_s,0) AS tz_s,
         make_timestamp((p.EPOCH_SECONDS + coalesce(t.tz_s, 0)) * 1000000) AS lts
  FROM p LEFT JOIN cc_tz_tbl t ON substr(p.hops[1],5,2) = t.cc
)
SELECT CASE WHEN lts < TIMESTAMP '2023-05-01 00:00:00' THEN 'BEFORE_MAY1'
            WHEN lts >= TIMESTAMP '2023-07-31 00:00:00' THEN 'AFTER_JUL30'
            ELSE 'IN_13_WEEKS' END AS bkt,
       count(*) AS n, count(DISTINCT cc) AS n_cc,
       sum(CASE WHEN anom='DUPLICATE_PAYMENT' THEN 1 ELSE 0 END) AS n_dup
FROM loc GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n  Local-time boundary check (half-hour offsets):")
ptable(["bucket", "n_rows", "n_cc", "n_dup"], ob)

ob_cc = con.execute("""
WITH loc AS (
  SELECT substr(p.hops[1],5,2) AS cc, coalesce(t.tz_s,0)/3600.0 AS tz_h,
         make_timestamp((p.EPOCH_SECONDS + coalesce(t.tz_s, 0)) * 1000000) AS lts
  FROM p LEFT JOIN cc_tz_tbl t ON substr(p.hops[1],5,2) = t.cc
)
SELECT cc, tz_h,
       sum(CASE WHEN lts < TIMESTAMP '2023-05-01 00:00:00' THEN 1 ELSE 0 END) AS n_bef,
       sum(CASE WHEN lts >= TIMESTAMP '2023-07-31 00:00:00' THEN 1 ELSE 0 END) AS n_aft
FROM loc WHERE lts < TIMESTAMP '2023-05-01 00:00:00' OR lts >= TIMESTAMP '2023-07-31 00:00:00'
GROUP BY 1, 2 ORDER BY (n_bef + n_aft) DESC LIMIT 12
""").fetchall()
log("  Top countries with out-of-window rows (multi-TZ check!):")
ptable(["cc", "tz_h", "n_before_May1", "n_after_Jul30"], ob_cc)

# G2. Start-Swap Timezone Attribution (ORDERING_BIC8 vs first_hop!)
sw_tz = con.execute("""
WITH sw AS (
  SELECT
    extract('hour' FROM make_timestamp((p.EPOCH_SECONDS + to_.tz_s)*1000000))::INT AS hr_o,
    extract('hour' FROM make_timestamp((p.EPOCH_SECONDS + th1.tz_s)*1000000))::INT AS hr_h1,
    extract('isodow' FROM make_timestamp((p.EPOCH_SECONDS + to_.tz_s)*1000000))::INT AS dow_o,
    extract('isodow' FROM make_timestamp((p.EPOCH_SECONDS + th1.tz_s)*1000000))::INT AS dow_h1
  FROM p
  JOIN cc_tz_tbl to_ ON p.o_cc = to_.cc
  JOIN cc_tz_tbl th1 ON substr(p.hops[1],5,2) = th1.cc
  WHERE p.anom='NONE' AND NOT p.has_gap AND p.ORDERING_BIC8 != p.hops[1]
    AND abs(to_.tz_s - th1.tz_s) >= 18000
)
SELECT count(*) AS n,
       100.0 * avg(CASE WHEN dow_o=6 THEN 1.0 ELSE 0.0 END) AS sat_o,
       100.0 * avg(CASE WHEN dow_h1=6 THEN 1.0 ELSE 0.0 END) AS sat_h1,
       100.0 * avg(CASE WHEN dow_o<=5 AND hr_o=6 THEN 1.0 ELSE 0.0 END) / nullif(avg(CASE WHEN dow_o<=5 THEN 1.0 ELSE 0.0 END),0),
       100.0 * avg(CASE WHEN dow_o<=5 AND hr_o=7 THEN 1.0 ELSE 0.0 END) / nullif(avg(CASE WHEN dow_o<=5 THEN 1.0 ELSE 0.0 END),0),
       100.0 * avg(CASE WHEN dow_h1<=5 AND hr_h1=6 THEN 1.0 ELSE 0.0 END) / nullif(avg(CASE WHEN dow_h1<=5 THEN 1.0 ELSE 0.0 END),0),
       100.0 * avg(CASE WHEN dow_h1<=5 AND hr_h1=7 THEN 1.0 ELSE 0.0 END) / nullif(avg(CASE WHEN dow_h1<=5 THEN 1.0 ELSE 0.0 END),0)
FROM sw
""").fetchone()
log(f"\nG2. Cross-TZ Start-Swapped Timezone Attribution (n={sw_tz[0]:,}, |tz_o - tz_h1| >= 5h):")
log(f"  Using ORDERING_BIC8 tz: Sat% = {sw_tz[1]:.3f}% (target 3.50%) | WD hr6->hr7 = {sw_tz[3]:.3f}% -> {sw_tz[4]:.3f}% ({sw_tz[4]/sw_tz[3]:.2f}x)")
log(f"  Using FIRST_HOP     tz: Sat% = {sw_tz[2]:.3f}% (target 3.50%) | WD hr6->hr7 = {sw_tz[5]:.3f}% -> {sw_tz[6]:.3f}% ({sw_tz[6]/sw_tz[5]:.2f}x)")

# G3. Intra-hour uniformity & Apr-Jun vs Jul 24h PMF stability!
mb = np.array([r[1] for r in con.execute("SELECT extract('minute' FROM ts)::INT, count(*) FROM p WHERE anom='NONE' GROUP BY 1 ORDER BY 1").fetchall()])
sb = np.array([r[1] for r in con.execute("SELECT extract('second' FROM ts)::INT, count(*) FROM p WHERE anom='NONE' GROUP BY 1 ORDER BY 1").fetchall()])
cm, cs = stats.chisquare(mb), stats.chisquare(sb)
log(f"\nG3. Intra-Hour Uniformity (all normal rows, n={np.sum(mb):,}):")
log(f"  Minute (0..59): min={np.min(mb):,}, max={np.max(mb):,}, chi2={cm.statistic:.2f} (p={cm.pvalue:.4f})")
log(f"  Second (0..59): min={np.min(sb):,}, max={np.max(sb):,}, chi2={cs.statistic:.2f} (p={cs.pvalue:.4f})")

hr_st = con.execute("""
WITH loc AS (
  SELECT p.is_jul,
         extract('hour' FROM make_timestamp((p.EPOCH_SECONDS + t.tz_s)*1000000))::INT AS lhr,
         extract('isodow' FROM make_timestamp((p.EPOCH_SECONDS + t.tz_s)*1000000))::INT AS ldow
  FROM p JOIN cc_tz_tbl t ON substr(p.hops[1],5,2) = t.cc
  WHERE p.anom='NONE' AND substr(p.hops[1],5,2) IN ('GB','DE','FR','NL','CH','SG','JP')
)
SELECT lhr,
       100.0 * sum(CASE WHEN NOT is_jul THEN 1 ELSE 0 END) / sum(sum(CASE WHEN NOT is_jul THEN 1 ELSE 0 END)) OVER () AS pct_tr,
       100.0 * sum(CASE WHEN is_jul THEN 1 ELSE 0 END) / sum(sum(CASE WHEN is_jul THEN 1 ELSE 0 END)) OVER () AS pct_ju
FROM loc WHERE ldow BETWEEN 1 AND 5 GROUP BY 1 ORDER BY 1
""").fetchall()
dhr = [abs(r[1] - r[2]) for r in hr_st]
log(f"  Apr-Jun vs Jul 24h Weekday PMF (7 clean single-TZ countries): max |diff|={max(dhr):.4f} pp, mean |diff|={np.mean(dhr):.4f} pp")
log(f"\n[Part G finished in {time.time()-tg:.1f}s]")
log(f"TOTAL PART 2 RUNTIME: {time.time()-T0:.1f}s")
out_f.close()
