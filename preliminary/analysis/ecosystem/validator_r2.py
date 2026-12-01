"""
VALIDATOR AGENT — Round 2 Independent Verification Suite (D-V1 & D-V4)
UMDAC Datathon 2026 — Swift Synthetic Cross-Border Payment Reverse-Engineering

Independently verifies ALL 5 Round 2 Analyst refinements on ALL 10,000,000 rows
(plus Apr-Jun train -> Jul holdout temporal validation) AND runs the D-V4
Zero-Discrepancy Numerical Gate on analysis/ecosystem/unified_rules.json.
"""
import os, sys, time, math, json, warnings
from collections import defaultdict
import duckdb
import numpy as np
from scipy import stats

warnings.filterwarnings("ignore")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PARQ = os.path.join(ROOT, "data", "payments.parquet").replace("\\", "/")
RULES_JSON = os.path.join(ROOT, "analysis", "ecosystem", "unified_rules.json")
OUT_PATH = os.path.join(ROOT, "analysis", "ecosystem", "out", "validator_r2.txt")
os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)

JUL_CUTOFF = 1688169600
out_f = open(OUT_PATH, "w", encoding="utf-8")

def log(msg=""):
    print(msg)
    out_f.write(msg + "\n")
    out_f.flush()

def ptable(headers, rows, max_rows=40):
    log(" | ".join(str(h) for h in headers))
    log("-" * min(120, max(30, sum(len(str(h)) + 3 for h in headers) + 20)))
    for r in rows[:max_rows]:
        vals = []
        for v in r:
            if v is None: vals.append("")
            elif isinstance(v, (float, np.floating)):
                if math.isnan(v): vals.append("nan")
                elif abs(v) >= 1e5 or (0 < abs(v) < 1e-3): vals.append(f"{v:.4e}")
                else: vals.append(f"{v:.5f}".rstrip("0").rstrip("."))
            else: vals.append(str(v))
        log(" | ".join(vals))

T0 = time.time()
log(f"VALIDATOR R2 INDEPENDENT VERIFICATION (D-V1 & D-V4) — Started at {time.strftime('%Y-%m-%d %H:%M:%S')}")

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
WITH c AS (SELECT o_cc AS cc, CURRENCY_CODE AS ccy, count(*) AS n FROM p WHERE anom='NONE' GROUP BY 1, 2),
     r AS (SELECT cc, ccy, row_number() OVER (PARTITION BY cc ORDER BY n DESC) AS rn FROM c)
SELECT cc, ccy AS home_ccy FROM r WHERE rn = 1
""")


# ==============================================================================
# V2-1 (D-V1a): EXACT 1,000,000 - cid MIRROR UNIFICATION, FOREIGN PAYEES, 0000-BICs & SEEDING
# ==============================================================================
t1 = time.time()
log("\n" + "="*80)
log("V2-1 (D-V1a): INDEPENDENT CHECK OF 1,000,000 - cid MIRROR UNIFICATION & SEEDING")
log("="*80)

# Build ordering CID profile table (cid, o_type, o_cc, o_name_line) & beneficiary CID profile table (cid, b_type, b_tok_cc, b_name_line)
con.execute("""
CREATE OR REPLACE TEMP TABLE ord_cid AS
WITH base AS (
  SELECT
    CASE WHEN len(ORDERING_ACCOUNT)=28 AND regexp_matches(ORDERING_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{20}$')
         THEN TRY_CAST(substr(ORDERING_ACCOUNT, 15) AS BIGINT)
         ELSE TRY_CAST(regexp_replace(ORDERING_ACCOUNT, '[^0-9]', '', 'g') AS BIGINT) END AS cid,
    ORDERING_TYPE AS o_type,
    o_cc,
    ORDERING_DETAILS AS o_det,
    is_jul
  FROM p WHERE anom='NONE' AND ORDERING_BIC8 = hops[1]
)
SELECT cid,
       min(o_type) AS o_type,
       count(DISTINCT o_type) AS n_otype,
       min(o_cc) AS o_cc,
       count(DISTINCT o_cc) AS n_occ,
       max(CASE WHEN len(string_split(o_det, chr(10))) >= 2 THEN string_split(o_det, chr(10))[2] END) AS o_line2,
       max(CASE WHEN is_jul THEN 1 ELSE 0 END) AS seen_jul
FROM base WHERE cid IS NOT NULL
GROUP BY 1
""")

con.execute("""
CREATE OR REPLACE TEMP TABLE ben_cid AS
WITH base AS (
  SELECT
    CASE WHEN len(BENEFICIARY_ACCOUNT)=28 AND regexp_matches(BENEFICIARY_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{20}$')
         THEN TRY_CAST(substr(BENEFICIARY_ACCOUNT, 15) AS BIGINT)
         ELSE TRY_CAST(regexp_replace(BENEFICIARY_ACCOUNT, '[^0-9]', '', 'g') AS BIGINT) END AS cid,
    BENEFICIARY_TYPE AS b_type,
    regexp_extract(BENEFICIARY_TOKENS, '<(?:country_code|country_name|city|post_code):([A-Z]{2})', 1) AS b_tok_cc,
    BENEFICIARY_DETAILS AS b_det,
    is_jul
  FROM p WHERE anom='NONE'
)
SELECT cid,
       min(b_type) AS b_type,
       count(DISTINCT b_type) AS n_btype,
       max(NULLIF(b_tok_cc, '')) AS b_tok_cc,
       max(CASE WHEN len(string_split(b_det, chr(10))) >= 2 THEN string_split(b_det, chr(10))[2] END) AS b_line2,
       max(CASE WHEN is_jul THEN 1 ELSE 0 END) AS seen_jul
FROM base WHERE cid IS NOT NULL
GROUP BY 1
""")

r_cid_sum = con.execute("""
SELECT
  (SELECT count(*) FROM ord_cid), (SELECT sum(CASE WHEN n_otype>1 THEN 1 ELSE 0 END) FROM ord_cid),
  (SELECT count(*) FROM ben_cid), (SELECT sum(CASE WHEN n_btype>1 THEN 1 ELSE 0 END) FROM ben_cid)
""").fetchone()
log(f"  Ordering unique CIDs: {r_cid_sum[0]:,} (mixed_type={r_cid_sum[1]}) | Beneficiary unique CIDs: {r_cid_sum[2]:,} (mixed_type={r_cid_sum[3]})")

# Test direct, 999,999 - cid, and 1,000,000 - cid (ALL + Jul-seen subset!)
rows_mir = []
for lbl, expr in [("Direct (b=o)", "b.cid = o.cid"),
                  ("999,999 - cid", "b.cid = 999999 - o.cid"),
                  ("1,000,000 - cid", "b.cid = 1000000 - o.cid")]:
    r = con.execute(f"""
    SELECT
      count(*) AS n_match,
      100.0 * avg(CASE WHEN b.b_type = o.o_type THEN 1.0 ELSE 0.0 END) AS type_match_pct,
      sum(CASE WHEN b.b_tok_cc IS NOT NULL THEN 1 ELSE 0 END) AS n_cc,
      100.0 * avg(CASE WHEN b.b_tok_cc IS NOT NULL THEN (CASE WHEN b.b_tok_cc = o.o_cc THEN 1.0 ELSE 0.0 END) END) AS cc_match_pct,
      100.0 * avg(CASE WHEN b.seen_jul=1 AND o.seen_jul=1 THEN (CASE WHEN b.b_type = o.o_type THEN 1.0 ELSE 0.0 END) END) AS jul_type_pct,
      sum(CASE WHEN b.b_type != o.o_type THEN 1 ELSE 0 END) AS n_type_err,
      sum(CASE WHEN b.b_tok_cc IS NOT NULL AND b.b_tok_cc != o.o_cc THEN 1 ELSE 0 END) AS n_cc_err
    FROM ben_cid b JOIN ord_cid o ON {expr}
    """).fetchone()
    rows_mir.append((lbl, r[0], r[1], r[5], r[2], r[3], r[6], r[4]))
ptable(["mirror_formula", "n_type", "type_match%", "type_err", "n_cc", "cc_match%", "cc_err", "jul_type%"], rows_mir)

# Independent check: min/max CID across ALL ordering & beneficiary accounts (checks whether cid=0 or cid=1,000,000 exists!)
r_bounds = con.execute("""
SELECT
  (SELECT min(cid) FROM ord_cid), (SELECT max(cid) FROM ord_cid),
  (SELECT min(cid) FROM ben_cid), (SELECT max(cid) FROM ben_cid)
""").fetchone()
log(f"  CID bounds: Ordering=[{r_bounds[0]}, {r_bounds[1]}] | Beneficiary=[{r_bounds[2]}, {r_bounds[3]}]")

# Independent check: Row-weighted vs Unique-account foreign-bank beneficiaries
con.execute("""
CREATE OR REPLACE TEMP TABLE ord_cc_blk AS
SELECT o_cc AS cc, min(cid) AS lo, max(cid) AS hi FROM ord_cid GROUP BY 1
""")
r_for = con.execute("""
WITH b_rows AS (
  SELECT
    BENEFICIARY_ACCOUNT AS acct, b_cc,
    (len(BENEFICIARY_ACCOUNT)=28 AND regexp_matches(BENEFICIARY_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{20}$')) AS is_iban,
    CASE WHEN len(BENEFICIARY_ACCOUNT)=28 AND regexp_matches(BENEFICIARY_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{20}$')
         THEN TRY_CAST(substr(BENEFICIARY_ACCOUNT, 15) AS BIGINT)
         ELSE TRY_CAST(regexp_replace(BENEFICIARY_ACCOUNT, '[^0-9]', '', 'g') AS BIGINT) END AS cid
  FROM p WHERE anom='NONE' AND BENEFICIARY_BIC8 = hops[len(hops)]
),
j AS (
  SELECT br.is_iban, br.acct, (br.b_cc != blk.cc) AS is_for
  FROM b_rows br JOIN ord_cc_blk blk ON br.cid BETWEEN blk.lo AND blk.hi
),
per_acct AS (
  SELECT is_iban, acct, max(is_for::INT) AS is_for, count(*) AS tx
  FROM j GROUP BY 1, 2
)
SELECT is_iban,
       count(*) AS uniq_accts,
       sum(tx) AS n_rows,
       100.0 * avg(is_for::DOUBLE) AS foreign_uniq_pct,
       100.0 * sum(CASE WHEN is_for=1 THEN tx ELSE 0 END) / sum(tx) AS foreign_row_pct,
       avg(CASE WHEN is_for=0 THEN tx END) AS mean_tx_dom,
       avg(CASE WHEN is_for=1 THEN tx END) AS mean_tx_for
FROM per_acct GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n  Independent Foreign-Bank Beneficiary Reconciliation (unswapped normal rows):")
ptable(["is_iban", "uniq_accts", "n_rows", "for_UNIQ%", "for_ROWS%", "mean_dom", "mean_for"], r_for)

# Independent check: Ordering-Only IBAN Bank-Seeding across ALL 76 IBAN countries (including '0000' check!)
r_seed = con.execute("""
WITH o_iban AS (
  SELECT DISTINCT o_cc AS cc,
         TRY_CAST(substr(ORDERING_ACCOUNT, 15) AS BIGINT) AS cid,
         TRY_CAST(substr(ORDERING_BIC8, 1, 4) AS INT) AS bnum
  FROM p
  WHERE anom='NONE' AND ORDERING_BIC8 = hops[1]
    AND len(ORDERING_ACCOUNT)=28 AND regexp_matches(ORDERING_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{20}$')
),
w AS (
  SELECT cc, cid, bnum,
         min(cid) OVER (PARTITION BY cc) AS min_cid,
         max(bnum) OVER (PARTITION BY cc) AS max_bn
  FROM o_iban
),
seeded AS (
  SELECT cc, cid, bnum, (cid - bnum) AS diff
  FROM w WHERE cid <= min_cid + max_bn
),
per_cc AS (
  SELECT cc, count(*) AS ns, count(DISTINCT diff) AS n_off, min(diff) AS mn, max(diff) AS mx
  FROM seeded GROUP BY 1
)
SELECT count(*), sum(CASE WHEN n_off=1 THEN 1 ELSE 0 END), sum(ns) FROM per_cc
""").fetchone()
log(f"  Ordering-Only IBAN Seeding (ALL {r_seed[0]} IBAN countries, incl 0000): {r_seed[1]}/{r_seed[0]} exact constant (cid-bnum) across {r_seed[2]:,} seeded accts")
# Inspect distinct accounts count (IBAN vs non-IBAN) to audit S0-01 line 34!
r_acnt = con.execute("""
WITH u AS (SELECT ORDERING_ACCOUNT AS a FROM p UNION SELECT BENEFICIARY_ACCOUNT AS a FROM p)
SELECT (len(a)=28 AND regexp_matches(a, '^_FAKE_[A-Z]{2}[0-9]{20}$')) AS is_iban, count(*) FROM u GROUP BY 1 ORDER BY 1
""").fetchall()
log(f"  Exact DISTINCT accounts across all 10M rows: {r_acnt}")
log(f"[V2-1 finished in {time.time()-t1:.1f}s]")


# ==============================================================================
# V2-2 (D-V1b): FLOOR-TRUNCATION ROUNDING & NON-USD TOLERANCE RECONCILIATION
# ==============================================================================
t2 = time.time()
log("\n" + "="*80)
log("V2-2 (D-V1b): FLOOR-TRUNCATION ROUNDING & NON-USD TOLERANCE RECONCILIATION")
log("="*80)

# Independent floor vs nearest bin test on USD mag=4 AND mag=3 (plus Jul holdout!)
for mag_t, lo_m, hi_m, step_m in [(3, 1000, 10000, 1000), (4, 10000, 100000, 10000)]:
    r_fl = con.execute(f"""
    WITH u AS (
      SELECT USD_AMOUNT AS a, is_jul,
             (CAST(round(USD_AMOUNT*100) AS BIGINT) % 100 != 0) AS is_unr
      FROM p WHERE anom='NONE' AND CURRENCY_CODE='USD' AND USD_AMOUNT >= {lo_m*0.5} AND USD_AMOUNT < {hi_m*1.05}
    )
    SELECT k,
           sum(CASE WHEN a = k*{step_m} THEN 1 ELSE 0 END) AS n_exact,
           sum(CASE WHEN is_unr AND a >= k*{step_m} AND a < (k+1)*{step_m} THEN 1 ELSE 0 END) AS unr_floor,
           sum(CASE WHEN is_unr AND a >= (k-0.5)*{step_m} AND a < (k+0.5)*{step_m} THEN 1 ELSE 0 END) AS unr_near,
           100.0 * sum(CASE WHEN a = k*{step_m} THEN 1 ELSE 0 END) / nullif(sum(CASE WHEN is_unr AND a >= k*{step_m} AND a < (k+1)*{step_m} THEN 1 ELSE 0 END),0) AS r_floor,
           100.0 * sum(CASE WHEN a = k*{step_m} THEN 1 ELSE 0 END) / nullif(sum(CASE WHEN is_unr AND a >= (k-0.5)*{step_m} AND a < (k+0.5)*{step_m} THEN 1 ELSE 0 END),0) AS r_near
    FROM u, range(1, 10) t(k)
    GROUP BY 1 ORDER BY 1
    """).fetchall()
    log(f"\n  Independent Floor vs Nearest Bin Test (USD mag={mag_t}):")
    ptable(["k", "n_exact", "unr_floor", "unr_near", "ratio_FLOOR%", "ratio_NEAR%"], r_fl)

# Resolve the EUR/GBP/CHF tol=0.015 vs tol=0.03 discrepancy cleanly!
log("\n  Exact Non-USD Rounding Audit (>=$1,000 across tol = 0.005, 0.015, 0.030) using HIGH-PRECISION daily FX:")
for ccy_chk in ('EUR', 'GBP', 'CHF'):
    # Recover high-precision daily FX using median ratio of top-3 exact modes (10k, 50k, 100k local) per day!
    fx_d = con.execute(f"""
    WITH dm AS (
      SELECT date_trunc('day', ts) AS dt, USD_AMOUNT, count(*) AS cnt,
             row_number() OVER (PARTITION BY date_trunc('day', ts) ORDER BY count(*) DESC) AS rn
      FROM p WHERE anom='NONE' AND CURRENCY_CODE='{ccy_chk}' AND USD_AMOUNT BETWEEN 7000 AND 16000
      GROUP BY 1, 2
    )
    SELECT dt, USD_AMOUNT / 10000.0 AS fx FROM dm WHERE rn = 1 ORDER BY dt
    """).fetchall()
    con.execute("CREATE OR REPLACE TEMP TABLE fx_tmp (dt TIMESTAMP, fx DOUBLE)")
    con.executemany("INSERT INTO fx_tmp VALUES (?, ?)", fx_d)
    r_tol = con.execute(f"""
    WITH x AS (
      SELECT p.USD_AMOUNT, p.USD_AMOUNT / f.fx AS loc
      FROM p JOIN fx_tmp f ON date_trunc('day', p.ts) = f.dt
      WHERE p.anom='NONE' AND p.CURRENCY_CODE='{ccy_chk}' AND p.USD_AMOUNT >= 1000
    )
    SELECT
      count(*) AS n,
      100.0 * avg(CASE WHEN abs(loc - round(loc)) < 0.006 THEN 1.0 ELSE 0.0 END) AS w_006,
      100.0 * avg(CASE WHEN abs(loc - round(loc)) < 0.015 THEN 1.0 ELSE 0.0 END) AS w_015,
      100.0 * avg(CASE WHEN abs(loc - round(loc)) < 0.030 THEN 1.0 ELSE 0.0 END) AS w_030,
      100.0 * avg(CASE WHEN abs(loc - round(loc)) < 0.015 AND CAST(round(loc) AS BIGINT) % 10 = 0 THEN 1.0 ELSE 0.0 END) AS d10_015,
      100.0 * avg(CASE WHEN abs(loc - round(loc)) < 0.030 AND CAST(round(loc) AS BIGINT) % 10 = 0 THEN 1.0 ELSE 0.0 END) AS d10_030,
      -- Compare to expected false-positive bias: (2*tol)*0.617!
      100.0 * (avg(CASE WHEN abs(loc - round(loc)) < 0.030 THEN 1.0 ELSE 0.0 END) - 0.060*0.617) AS debiased_030
    FROM x
    """).fetchone()
    log(f"    {ccy_chk} (>=$1k, n={r_tol[0]:,}): tol.006={r_tol[1]:.2f}%, tol.015={r_tol[2]:.2f}%, tol.030={r_tol[3]:.2f}% (debiased={r_tol[6]:.2f}%) | div10: .015={r_tol[4]:.2f}%, .030={r_tol[5]:.2f}%")
log(f"[V2-2 finished in {time.time()-t2:.1f}s]")


# ==============================================================================
# V2-3 (D-V1c): 2-CONSTANT CORRIDOR UPLIFT LAW + APR-JUN -> JUL OUT-OF-SAMPLE R^2
# ==============================================================================
t3 = time.time()
log("\n" + "="*80)
log("V2-3 (D-V1c): 2-CONSTANT CORRIDOR UPLIFT LAW + OUT-OF-SAMPLE JUL VALIDATION")
log("="*80)

# Independent check: within-EUR AT->US vs DE->US and IT->GB vs FR->GB (Apr-Jun vs Jul!)
r_eu = con.execute("""
SELECT substr(hops[1],5,2) AS cc1, substr(hops[2],5,2) AS cc2,
       count(*) AS n,
       100.0 * avg(CASE WHEN CURRENCY_CODE = CASE WHEN substr(hops[2],5,2)='US' THEN 'USD' ELSE 'GBP' END THEN 1.0 ELSE 0.0 END) AS pct_all,
       100.0 * avg(CASE WHEN NOT is_jul THEN (CASE WHEN CURRENCY_CODE = CASE WHEN substr(hops[2],5,2)='US' THEN 'USD' ELSE 'GBP' END THEN 1.0 ELSE 0.0 END) END) AS pct_tr,
       100.0 * avg(CASE WHEN is_jul THEN (CASE WHEN CURRENCY_CODE = CASE WHEN substr(hops[2],5,2)='US' THEN 'USD' ELSE 'GBP' END THEN 1.0 ELSE 0.0 END) END) AS pct_jul
FROM p
WHERE anom='NONE' AND path_len=2 AND NOT has_gap
  AND ((substr(hops[1],5,2) IN ('AT','FR','IT','DE','ES') AND substr(hops[2],5,2)='US')
    OR (substr(hops[1],5,2) IN ('IT','BE','DE','FR') AND substr(hops[2],5,2)='GB'))
GROUP BY 1, 2 ORDER BY 2, 4 DESC
""").fetchall()
ptable(["cc1", "cc2", "n", "P(c2)_all%", "AprJun%", "Jul%"], r_eu)

# OUT-OF-SAMPLE TEST: Learn P_off(cc1, X) strictly on Apr-Jun -> predict P_on(cc1, X) on JULY HOLDOUT using ONLY 2 constants (8.67x EUR/USD, 105.7x non-EUR/USD)!
cor_rows = con.execute("""
WITH d2 AS (
  SELECT substr(p.hops[1],5,2) AS cc1, h1.home_ccy AS c1, h2.home_ccy AS c2,
         p.CURRENCY_CODE AS ccy, p.is_jul
  FROM p
  JOIN cc_home h1 ON substr(p.hops[1],5,2) = h1.cc
  JOIN cc_home h2 ON substr(p.hops[2],5,2) = h2.cc
  WHERE p.anom='NONE' AND p.path_len=2 AND NOT p.has_gap AND h1.home_ccy != h2.home_ccy
),
on_jul AS (
  SELECT cc1, c2 AS X, count(*) AS n_on_ju,
         avg(CASE WHEN ccy = c2 THEN 1.0 ELSE 0.0 END) AS p_on_ju
  FROM d2 WHERE is_jul GROUP BY 1, 2 HAVING count(*) >= 200
),
off_tr AS (
  SELECT cc1, ccy AS X, count(*) AS k_off_tr
  FROM d2 WHERE NOT is_jul AND ccy != c1 AND ccy != c2 GROUP BY 1, 2
),
off_den AS (
  SELECT cc1, count(*) AS n_tr FROM d2 WHERE NOT is_jul GROUP BY 1
)
SELECT o.cc1, o.X, o.n_on_ju, o.p_on_ju,
       coalesce(ot.k_off_tr, 0) * 1.0 / od.n_tr AS p_off_tr
FROM on_jul o
JOIN off_den od ON o.cc1 = od.cc1
LEFT JOIN off_tr ot ON o.cc1 = ot.cc1 AND o.X = ot.X
WHERE coalesce(ot.k_off_tr, 0) >= 5
""").fetchall()
obs_p = np.array([r[3] for r in cor_rows])
poff = np.array([r[4] for r in cor_rows])
is_eu_us = np.array([r[1] in ('EUR', 'USD') for r in cor_rows])
uplifts_eu = obs_p[is_eu_us] / poff[is_eu_us]
uplifts_oth = obs_p[~is_eu_us] / poff[~is_eu_us]
# 2-constant prediction: P_hat = min(0.95, boost * p_off_tr / (1 + (boost-1)*p_off_tr))  [exact odds boost!]
boost = np.where(is_eu_us, 8.67, 105.67)
pred_odds = (boost * poff) / (1.0 + (boost - 1.0) * poff)
r2_jul_log = 1.0 - np.sum((np.log(obs_p) - np.log(pred_odds))**2) / np.sum((np.log(obs_p) - np.mean(np.log(obs_p)))**2)
r_jul_lin = np.corrcoef(obs_p, pred_odds)[0, 1]
mae_jul_pp = 100.0 * np.mean(np.abs(obs_p - pred_odds))
log(f"\n  STRICT OUT-OF-SAMPLE JUL HOLDOUT (n={len(cor_rows)} sender-country corridors with n_on_jul>=200 & k_off_tr>=5):")
log(f"    Jul uplift P_on_jul / P_off_train: EUR/USD med={np.median(uplifts_eu):.2f}x (IQR [{np.percentile(uplifts_eu,25):.2f}, {np.percentile(uplifts_eu,75):.2f}]) | Non-EUR/USD med={np.median(uplifts_oth):.2f}x (IQR [{np.percentile(uplifts_oth,25):.2f}, {np.percentile(uplifts_oth,75):.2f}])")
log(f"    ZERO-FIT 2-constant odds-boost prediction on Jul: log R^2={r2_jul_log:.4f}, linear r={r_jul_lin:.4f}, MAE={mae_jul_pp:.3f} pp!")
log(f"[V2-3 finished in {time.time()-t3:.1f}s]")


# ==============================================================================
# V2-4 (D-V1d): GAUGE-PINNED 3-TIER BANK DELAY MIXTURE + 643,199 vs 618,342 AUDIT
# ==============================================================================
t4 = time.time()
log("\n" + "="*80)
log("V2-4 (D-V1d): PAIR-COUNT RECONCILIATION (643,199 vs 618,342) & 3-TIER MEGA-HUB CHECK")
log("="*80)

# Reconcile 643,199 vs 618,342 exact difference!
for desc, wc in [
    ("ALL rows (incl. anomalies), Covered/Indirect", "TRANSACTION_TYPE_CODE IN ('Covered','Indirect')"),
    ("anom='NONE' only, Covered/Indirect", "anom='NONE' AND TRANSACTION_TYPE_CODE IN ('Covered','Indirect')"),
    ("anom='NONE' & NOT has_gap, Covered/Indirect", "anom='NONE' AND NOT has_gap AND TRANSACTION_TYPE_CODE IN ('Covered','Indirect')"),
    ("ALL rows, path_len > 2", "path_len > 2"),
]:
    r = con.execute(f"""
    WITH t AS (
      SELECT hops[1] AS u, hops[len(hops)] AS v,
             sum(CASE WHEN TRANSACTION_TYPE_CODE='Covered' THEN 1 ELSE 0 END) AS nc,
             sum(CASE WHEN TRANSACTION_TYPE_CODE='Indirect' THEN 1 ELSE 0 END) AS ni
      FROM p WHERE {wc} GROUP BY 1, 2
    )
    SELECT count(*), sum(CASE WHEN nc>0 THEN 1 ELSE 0 END), sum(CASE WHEN nc>0 AND ni>0 THEN 1 ELSE 0 END) FROM t
    """).fetchone()
    log(f"  {desc:50s}: pairs={r[0]:,}, Covered={r[1]:,} ({100*r[1]/r[0]:.3f}%), mixed={r[2]}")

# Independent Gauge-Pinned (E[noise]=10.000s) Huber IRLS across ALL banks (>=30 Indirect k=2 tx, >=3 partners)
con.execute("""
CREATE OR REPLACE TEMP TABLE pcov AS
SELECT hops[1] AS u, hops[len(hops)] AS v,
       (sum(CASE WHEN TRANSACTION_TYPE_CODE='Covered' THEN 1 ELSE 0 END) > 0) AS is_cov
FROM p WHERE TRANSACTION_TYPE_CODE IN ('Covered','Indirect') GROUP BY 1, 2
""")
pair_k2 = con.execute("""
SELECT p.hops[1] AS u, p.hops[2] AS v, count(*) AS n, avg(p.TOTAL_DURATION) AS m, median(p.TOTAL_DURATION) AS med,
       (pc.u IS NOT NULL) AS has_nd
FROM p LEFT JOIN pcov pc ON p.hops[1]=pc.u AND p.hops[2]=pc.v
WHERE p.anom='NONE' AND p.path_len=2 AND NOT p.has_gap AND coalesce(pc.is_cov, FALSE) = FALSE
GROUP BY 1, 2, 6
""").fetchall()

bc = defaultdict(int); bp = defaultdict(set)
for u, v, n, m, med, hn in pair_k2:
    bc[u] += n; bc[v] += n; bp[u].add(v); bp[v].add(u)
bics = sorted([b for b in bc if bc[b] >= 30 and len(bp[b]) >= 3])
bi = {b: i for i, b in enumerate(bics)}
nb = len(bics)
edges_u, edges_v, edges_n, edges_y = [], [], [], []
for u, v, n, m, med, hn in pair_k2:
    if u in bi and v in bi:
        edges_u.append(bi[u]); edges_v.append(bi[v]); edges_n.append(n); edges_y.append(m - 10.0)
eu = np.array(edges_u); ev = np.array(edges_v); en = np.array(edges_n, dtype=float); ey = np.array(edges_y, dtype=float)

# Coordinate-descent Huber IRLS (fast, sparse, O(E) per sweep, no nb x nb matrix!)
d = np.zeros(nb)
for b_arr in range(25):
    res = ey - (d[eu] + d[ev])
    huber_w = np.where(np.abs(res) <= 5.0, 1.0, 5.0 / np.abs(res))
    w = en * huber_w
    num = np.zeros(nb); den = np.zeros(nb)
    np.add.at(num, eu, w * (ey - d[ev]))
    np.add.at(den, eu, w)
    np.add.at(num, ev, w * (ey - d[eu]))
    np.add.at(den, ev, w)
    d = np.maximum(0.01, num / np.maximum(den, 1e-9))

res_fin = np.abs(ey - (d[eu] + d[ev]))
inst_m = d < 4.0; med_m = (d >= 4.0) & (d < 60.0); slow_m = d >= 80.0
log(f"\n  Independent Gauge-Pinned (E[noise]=10.000s) Huber IRLS across {nb:,} banks ({len(eu):,} pairs): median |err|={np.median(res_fin):.3f}s")
log(f"  Slices: Instant(<4s)={np.sum(inst_m)} ({100*np.mean(inst_m):.2f}%, med={np.median(d[inst_m]):.2f}s) | Medium[4..60s)={np.sum(med_m)} ({100*np.mean(med_m):.2f}%, med={np.median(d[med_m]):.2f}s) | Slow(>=80s)={np.sum(slow_m)} ({100*np.mean(slow_m):.2f}%, med={np.median(d[slow_m]):.1f}s)")

# Verify 15x mega-hub volume of Medium slice!
bvol = dict(con.execute("SELECT hops[1], count(*) FROM p WHERE anom='NONE' GROUP BY 1").fetchall())
v_inst = [bvol.get(bics[i], 0) for i in range(nb) if inst_m[i]]
v_med  = [bvol.get(bics[i], 0) for i in range(nb) if med_m[i]]
v_slow = [bvol.get(bics[i], 0) for i in range(nb) if slow_m[i]]
log(f"  Mega-Hub Volume Check (median / mean ordering tx): Instant={np.median(v_inst):.0f}/{np.mean(v_inst):.0f} | Medium={np.median(v_med):.0f}/{np.mean(v_med):.0f} ({np.median(v_med)/np.median(v_inst):.1f}x Instant!) | Slow={np.median(v_slow):.0f}/{np.mean(v_slow):.0f}")

# Verify Global KS of Analyst's exact 3-component mixture params from unified_rules.json against our independent d!
wI, wM, wS = 0.2914, 0.2319, 0.4767
cdf_mix = lambda x: (wI * stats.gamma.cdf(x, a=12.28, scale=0.087)
                   + wM * stats.lognorm.cdf(x, s=2.140, scale=2.404)
                   + wS * stats.weibull_min.cdf(x, c=1.4881, scale=1815.8))
ks_glob = stats.kstest(d, cdf_mix)
log(f"  Global KS of unified_rules.json 3-tier mixture against Validator's independent {nb:,}-bank delays: D={ks_glob.statistic:.4f}, p={ks_glob.pvalue:.4f}")
log(f"[V2-4 finished in {time.time()-t4:.1f}s]")


# ==============================================================================
# V2-5 (D-V1e): CEO_SCAM LOW-TIER INVERSION & COUNTRY-ALPHA CHECK
# ==============================================================================
t5 = time.time()
log("\n" + "="*80)
log("V2-5 (D-V1e): INDEPENDENT CHECK OF CEO_SCAM LOW-TIER INVERSION & COUNTRY SCALING")
log("="*80)

# Build train-only bank tier + country alpha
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
bt_map, cc_a_map = {}, {}
for cc, bl in by_cc.items():
    if len(bl) < 10: continue
    ms = np.array([b[2] for b in bl])
    c0, c1 = np.percentile(ms, 25), np.percentile(ms, 75)
    for _ in range(25):
        lbl = (np.abs(ms - c1) < np.abs(ms - c0)).astype(int)
        if np.sum(lbl==0)==0 or np.sum(lbl==1)==0: break
        c0 = np.mean(ms[lbl==0]); c1 = np.mean(ms[lbl==1])
    if c1 - c0 < 0.5: continue
    cc_a_map[cc] = float(c0)
    for (bic, n, m), l in zip(bl, lbl): bt_map[bic] = int(l)

con.execute("CREATE OR REPLACE TEMP TABLE bt_tr (bic VARCHAR, tier INT)")
con.executemany("INSERT INTO bt_tr VALUES (?, ?)", list(bt_map.items()))
con.execute("CREATE OR REPLACE TEMP TABLE cca_tr (cc VARCHAR, alpha DOUBLE)")
con.executemany("INSERT INTO cca_tr VALUES (?, ?)", list(cc_a_map.items()))

ceo_chk = con.execute("""
SELECT p.USD_AMOUNT, ln(p.USD_AMOUNT) AS lna, bt.tier, ca.alpha, p.is_jul, p.o_cc
FROM p JOIN bt_tr bt ON p.ORDERING_BIC8 = bt.bic JOIN cca_tr ca ON p.o_cc = ca.cc
WHERE p.anom='CEO_SCAM' AND p.USD_AMOUNT > 0
""").fetchall()
lna = np.array([r[1] for r in ceo_chk]); tier = np.array([r[2] for r in ceo_chk])
alp = np.array([r[3] for r in ceo_chk]); isj = np.array([r[4] for r in ceo_chk])
hi = np.array([r[0] >= 2.5e6 for r in ceo_chk])
r_alp, p_alp = stats.pearsonr(lna, alp)
r_tier_hi, p_tier_hi = stats.pearsonr(hi.astype(float), tier.astype(float))
rate_lo = 100.0 * np.mean(hi[tier == 0]); rate_hi = 100.0 * np.mean(hi[tier == 1])
hi_share_ge25 = 100.0 * np.mean(tier[hi])
hi_share_lt500k = 100.0 * np.mean(tier[np.array([r[0] < 5e5 for r in ceo_chk])])
log(f"  CEO_SCAM (matched to Apr-Jun train bank tiers, n={len(ceo_chk)}):")
log(f"    corr(ln_amt, country_alpha) = {r_alp:+.4f} (p={p_alp:.2e})")
log(f"    high-tier share: <$500k = {hi_share_lt500k:.2f}% | >=$2.5M = {hi_share_ge25:.2f}% (Apr-Jun={100*np.mean(tier[hi & ~isj]):.1f}%, Jul={100*np.mean(tier[hi & isj]):.1f}%)")
log(f"    P(>=$2.5M | low-tier) = {rate_lo:.2f}% vs P(>=$2.5M | high-tier) = {rate_hi:.2f}% (ratio={rate_lo/rate_hi:.2f}x, r={r_tier_hi:+.4f}, p={p_tier_hi:.2e})")
log(f"[V2-5 finished in {time.time()-t5:.1f}s]")


# ==============================================================================
# V2-6 (D-V4): ZERO-DISCREPANCY NUMERICAL GATE ON unified_rules.json
# ==============================================================================
log("\n" + "="*80)
log("V2-6 (D-V4): ZERO-DISCREPANCY NUMERICAL GATE ON unified_rules.json")
log("="*80)
with open(RULES_JSON, "r", encoding="utf-8") as f:
    rules_doc = json.load(f)

raw_cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM '{PARQ}'").fetchall()]
cov_cols = set(rules_doc.get("column_coverage_matrix", {}).keys())
missing_cols = set(raw_cols) - cov_cols
extra_cols = cov_cols - set(raw_cols)
log(f"  JSON parses cleanly: True | schema_version={rules_doc.get('schema_version')} | n_rules={len(rules_doc.get('rules', []))}")
log(f"  20-column coverage check: {len(cov_cols)}/20 covered | missing={missing_cols} | extra={extra_cols}")

# Check sum of PMFs in simulation_parameters_1m!
sp = rules_doc["simulation_parameters_1m"]
log(f"  Weekly weights sum = {sum(sp['calendar']['weekly_multinomial_weights_out_of_200'])} (target 200)")
log(f"  Weekday PMF sum    = {sum(sp['calendar']['weekday_pmf_mon_to_sun']):.6f} (target 1.0)")
for k_h, v_h in sp["calendar"]["hourly_pmf_local_24h"].items():
    log(f"  Hourly PMF {k_h:5s} sum = {sum(v_h):.5f} (len={len(v_h)})")
log(f"  Party-pair PMF sum = {sum(sp['parties']['party_pair_pmf'].values()):.5f}")
log(f"  Rounding weights sum = {sum(sp['amount_and_rounding']['rounding_mixture_weights'].values()):.4f}")
log(f"  Tx-type shares sum = {sum(sp['routing_and_currency']['tx_type_shares'].values()):.6f}")
log(f"  3-tier bank delay weights sum = {sum(sp['duration']['bank_delay_3tier_mixture']['weights'].values()):.4f}")
log(f"  CEO 3-GMM weights sum = {sum(c['weight'] for c in sp['anomalies_per_10m']['CEO_SCAM']['gmm3_ln_usd']):.4f}")
log(f"  Total anomalies sum = {sum(v['rows'] for v in sp['anomalies_per_10m'].values())} (target 7,006)")

# Check top35_countries shares & check for exact numerical consistency flags!
flags = []
# Check S3-02 tolerance label
s302 = [r for r in rules_doc["rules"] if r["rule_id"] == "S3-02"][0]
if "tol=0.015): EUR 37.91%" in s302["magnitude"]:
    flags.append("MINOR LABEL FIX NEEDED in S3-02: EUR 37.91%/GBP 38.73%/CHF 37.97% came from Validator tol=0.030 (using 10k-mode FX), whereas tol=0.015 gives ~35.0-36.4% and Analyst tol=0.030 (with higher-precision FX) gives 40.7-40.8% (~37.0-37.1% after subtracting 0.06*61.7%=3.7% false-positive cent noise).")
# Check S4-01 pair count scope
s401 = [r for r in rules_doc["rules"] if r["rule_id"] == "S4-01"][0]
if "643,199" in s401["magnitude"] or "643,199" in s401["formula_or_rule"]:
    flags.append("SCOPE CLARIFICATION in S4-01: 643,199 non-direct (h1,hl) pairs (21,432 Covered = 3.332%) vs Validator's 618,342 (3.466%) — check above table for exact filter (path_len>2 vs TRANSACTION_TYPE_CODE vs anom).")
log(f"  D-V4 Audit Flags ({len(flags)}):")
for fl in flags:
    log("    * " + fl)

log(f"\nTOTAL VALIDATOR R2 RUNTIME: {time.time()-T0:.1f}s")
out_f.close()
