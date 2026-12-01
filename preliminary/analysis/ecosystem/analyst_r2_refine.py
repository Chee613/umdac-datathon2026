"""
ANALYST AGENT — ROUND 2 REFINEMENT & UNIFIED SPECIFICATION EXTRACTION
Resolves all 5 Round 2 Validator/Cross-Checker directives (D-A1..D-A5) on ALL 10,000,000 rows
and extracts exact empirical parameters for unified_rules.json & the 1M Synthetic Cake Engine.
Output saved to: analysis/ecosystem/out/analyst_r2_refine.txt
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

warnings.filterwarnings("ignore")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PARQ = os.path.join(ROOT, "data", "payments.parquet").replace("\\", "/")
PARQ_ORD = os.path.join(ROOT, "data", "payments_ordered.parquet").replace("\\", "/")
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_FILE = os.path.join(OUT_DIR, "analyst_r2_refine.txt")

_fh = open(OUT_FILE, "w", encoding="utf-8")

def log(msg=""):
    print(msg, flush=True)
    _fh.write(msg + "\n")
    _fh.flush()

def section(title):
    bar = "=" * 84
    log(f"\n{bar}\n{title}\n{bar}")

def print_table(headers, rows, max_rows=60):
    log(" | ".join(str(h) for h in headers))
    log("-" * min(115, sum(len(str(h)) for h in headers) + 3 * len(headers)))
    for r in rows[:max_rows]:
        vals = []
        for v in r:
            if v is None:
                vals.append("")
            elif isinstance(v, float):
                if abs(v) >= 1e5 or (0 < abs(v) < 1e-3):
                    vals.append(f"{v:.4e}")
                else:
                    vals.append(f"{v:.5f}".rstrip("0").rstrip("."))
            else:
                vals.append(str(v))
        log(" | ".join(vals))
    if len(rows) > max_rows:
        log(f"... ({len(rows) - max_rows} more rows omitted)")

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

log(f"ANALYST R2 REFINEMENT RUN — Started at {time.strftime('%Y-%m-%d %H:%M:%S')}")
log(f"Total rows: {con.execute('SELECT count(*) FROM p').fetchone()[0]:,}")

# Country -> Home currency map
con.execute("""
CREATE TEMP TABLE home_ccy AS
SELECT cc, arg_max(CURRENCY_CODE, n) AS hc, sum(n) AS n_tx
FROM (SELECT h1_cc AS cc, CURRENCY_CODE, count(*) AS n FROM p WHERE anom='NONE' GROUP BY 1,2)
GROUP BY 1
""")

# ==============================================================================
# D-A1: STATION 0/2 UNIFICATION — MIRROR PROFILE, 0-INDEXED SEEDING, 0000 BICs
# ==============================================================================
section("D-A1: STATION 0/2 UNIFICATION (Mirror Profile, 0000-BICs, Ordering-Only Seeding, Foreign Payees)")
t_s = time.time()

# 1. Decode ALL Ordering accounts -> (cid, o_type, o_cc, o_name_token)
con.execute("""
CREATE TEMP TABLE ord_cids AS
SELECT
  CASE WHEN regexp_matches(ORDERING_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')
       THEN TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT)
       ELSE TRY_CAST(regexp_replace(ORDERING_ACCOUNT,'[^0-9]','','g') AS BIGINT) END AS cid,
  any_value(ORDERING_TYPE) AS o_type,
  count(DISTINCT ORDERING_TYPE) AS n_otypes,
  any_value(o_cc) AS o_cc,
  count(DISTINCT o_cc) AS n_occs,
  any_value(split_part(ORDERING_DETAILS, chr(10), 2)) AS o_line2,
  count(*) AS n_tx
FROM p WHERE anom='NONE'
GROUP BY 1
""")

# 2. Decode ALL Beneficiary accounts -> (cid, b_type, b_tok_cc, b_name_line, n_banks, n_tx)
con.execute("""
CREATE TEMP TABLE ben_cids AS
SELECT
  CASE WHEN regexp_matches(BENEFICIARY_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')
       THEN TRY_CAST(substr(BENEFICIARY_ACCOUNT,15) AS BIGINT)
       ELSE TRY_CAST(regexp_replace(BENEFICIARY_ACCOUNT,'[^0-9]','','g') AS BIGINT) END AS cid,
  any_value(BENEFICIARY_TYPE) AS b_type,
  count(DISTINCT BENEFICIARY_TYPE) AS n_btypes,
  any_value(regexp_extract(BENEFICIARY_TOKENS, '<(?:country_code|country_name|city|post_code):([A-Z]{2})', 1)) FILTER (WHERE BENEFICIARY_TOKENS IS NOT NULL AND regexp_extract(BENEFICIARY_TOKENS, '<(?:country_code|country_name|city|post_code):([A-Z]{2})', 1) <> '') AS b_tok_cc,
  any_value(split_part(BENEFICIARY_DETAILS, chr(10), 2)) FILTER (WHERE BENEFICIARY_DETAILS LIKE '%'||chr(10)||'%') AS b_line2,
  count(DISTINCT BENEFICIARY_BIC8) AS n_banks,
  count(DISTINCT b_cc) AS n_bank_ccs,
  count(*) AS n_tx
FROM p WHERE anom='NONE'
GROUP BY 1
""")

# 1A: Check consistency of o_type & b_type per cid, AND test THE KILLER MIRROR-TYPE HYPOTHESIS:
#   Direct: b_type(cid) == o_type(cid)
#   Mirror: b_type(cid) == o_type(999,999 - cid) !!
res_da1a = con.execute("""
SELECT
  'Ordering unique CIDs' AS metric, count(*) AS n, sum((n_otypes>1)::int) AS mixed_type, sum((n_occs>1)::int) AS multi_cc, NULL AS match_pct FROM ord_cids
UNION ALL
SELECT
  'Beneficiary unique CIDs', count(*), sum((n_btypes>1)::int), sum((n_bank_ccs>1)::int), NULL FROM ben_cids
UNION ALL
SELECT
  'Direct join: b_type(cid) == o_type(cid)', count(*), NULL, NULL,
  round(100.0*avg((b.b_type = o.o_type)::int), 4)
FROM ben_cids b JOIN ord_cids o ON o.cid = b.cid
UNION ALL
SELECT
  'MIRROR join (999,999-cid): b_type == o_type', count(*), NULL, NULL,
  round(100.0*avg((b.b_type = o.o_type)::int), 4)
FROM ben_cids b JOIN ord_cids o ON o.cid = (999999 - b.cid)
UNION ALL
SELECT
  'EXACT MIRROR (1,000,000-cid): b_type == o_type', count(*), NULL, NULL,
  round(100.0*avg((b.b_type = o.o_type)::int), 4)
FROM ben_cids b JOIN ord_cids o ON o.cid = (1000000 - b.cid)
UNION ALL
SELECT
  'EXACT MIRROR (1,000,000-cid): b_tok_cc == o_cc', count(*), NULL, NULL,
  round(100.0*avg((b.b_tok_cc = o.o_cc)::int), 4)
FROM ben_cids b JOIN ord_cids o ON o.cid = (1000000 - b.cid)
WHERE b.b_tok_cc IS NOT NULL AND b.b_tok_cc <> ''
""").fetchall()
log("\n1A. MIRROR-PROFILE UNIFICATION TEST (Direct vs 999,999-cid vs EXACT 1,000,000-cid across ALL 10M rows):")
print_table(["metric","n","mixed_type","multi_cc","match_pct%"], res_da1a)

# 1B: Check NAME match between ben_cids(cid) and ord_cids(1,000,000 - cid) vs ord_cids(999,999 - cid) vs ord_cids(cid)!
res_da1b = con.execute("""
WITH clean_o AS (
  SELECT cid, o_type, o_cc, o_line2,
    upper(regexp_extract(regexp_replace(o_line2, '^1/', ''), '([A-Za-z]{3,})', 1)) AS w1
  FROM ord_cids WHERE o_line2 IS NOT NULL AND o_line2 <> ''
),
clean_b AS (
  SELECT cid, b_type, b_tok_cc, b_line2,
    upper(regexp_extract(regexp_replace(b_line2, '^1/', ''), '([A-Za-z]{3,})', 1)) AS w1
  FROM ben_cids WHERE b_line2 IS NOT NULL AND b_line2 <> ''
)
SELECT 'Direct (b.cid == o.cid)' AS test, count(*) AS n,
  round(100.0*avg((b.w1 = o.w1)::int), 4) AS first_word_match_pct,
  round(100.0*avg((contains(upper(b.b_line2), o.w1) AND len(o.w1)>=4)::int), 4) AS substr_match_pct
FROM clean_b b JOIN clean_o o ON o.cid = b.cid WHERE o.w1 <> '' AND b.w1 <> ''
UNION ALL
SELECT 'Shifted Mirror (999,999 - o.cid)', count(*),
  round(100.0*avg((b.w1 = o.w1)::int), 4),
  round(100.0*avg((contains(upper(b.b_line2), o.w1) AND len(o.w1)>=4)::int), 4)
FROM clean_b b JOIN clean_o o ON o.cid = (999999 - b.cid) WHERE o.w1 <> '' AND b.w1 <> ''
UNION ALL
SELECT 'EXACT MIRROR (1,000,000 - o.cid)', count(*),
  round(100.0*avg((b.w1 = o.w1)::int), 4),
  round(100.0*avg((contains(upper(b.b_line2), o.w1) AND len(o.w1)>=4)::int), 4)
FROM clean_b b JOIN clean_o o ON o.cid = (1000000 - b.cid) WHERE o.w1 <> '' AND b.w1 <> ''
""").fetchall()
log("\n1B. NAME-LINE UNIFICATION TEST (Direct vs 999,999-cid vs EXACT 1,000,000-cid):")
print_table(["test","n","first_word_match%","substr_match%"], res_da1b)

# Print 10 concrete EXACT mirror pairs (o_cid vs b_cid = 1,000,000 - o_cid)
mir_ex = con.execute("""
SELECT o.cid, o.o_type, o.o_cc, substr(o.o_line2,1,32), b.cid, b.b_type, b.b_tok_cc, substr(b.b_line2,1,32)
FROM ord_cids o JOIN ben_cids b ON b.cid = (1000000 - o.cid)
WHERE o.o_line2 IS NOT NULL AND b.b_line2 IS NOT NULL AND len(o.o_line2)>5 AND len(b.b_line2)>5
LIMIT 10
""").fetchall()
log("  10 concrete EXACT Mirror-Profile pairs (o_cid vs b_cid = 1,000,000 - o_cid):")
print_table(["o_cid","o_T","o_cc","o_line2","b_cid","b_T","b_tok_cc","b_line2"], mir_ex)

# Also check if MIRROR holds on 999,998 - cid or 1,000,000 - cid just in case of off-by-1!
off_test = con.execute("""
SELECT '999,998 - cid' AS formula, count(*) AS n, round(100.0*avg((b.b_type=o.o_type)::int), 3) AS type_match_pct FROM ben_cids b JOIN ord_cids o ON o.cid = (999998 - b.cid)
UNION ALL
SELECT '999,999 - cid', count(*), round(100.0*avg((b.b_type=o.o_type)::int), 3) FROM ben_cids b JOIN ord_cids o ON o.cid = (999999 - b.cid)
UNION ALL
SELECT '1,000,000 - cid', count(*), round(100.0*avg((b.b_type=o.o_type)::int), 3) FROM ben_cids b JOIN ord_cids o ON o.cid = (1000000 - b.cid)
""").fetchall()
log("  Off-by-1 mirror formula check:")
print_table(["formula","n","type_match%"], off_test)

# 1C: Reconcile ROW-WEIGHTED (~1/3) vs UNIQUE-ACCOUNT (79-91%) foreign-bank beneficiary shares!
con.execute("""
CREATE TEMP TABLE ord_blocks AS
SELECT o_cc AS cc, min(cid) AS lo, max(cid) AS hi, count(*) AS n_ord_cids
FROM ord_cids GROUP BY 1
""")
res_da1c = con.execute("""
WITH ben_tx AS (
  SELECT
    BENEFICIARY_ACCOUNT AS acct,
    b_cc,
    regexp_matches(BENEFICIARY_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$') AS is_iban,
    CASE WHEN regexp_matches(BENEFICIARY_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')
         THEN TRY_CAST(substr(BENEFICIARY_ACCOUNT,15) AS BIGINT)
         ELSE TRY_CAST(regexp_replace(BENEFICIARY_ACCOUNT,'[^0-9]','','g') AS BIGINT) END AS cid,
    count(*) AS n_tx
  FROM p WHERE anom='NONE' GROUP BY 1,2,3,4
),
j AS (
  SELECT bt.*, ob.cc AS cid_home_cc, (bt.b_cc = ob.cc) AS is_domestic
  FROM ben_tx bt LEFT JOIN ord_blocks ob ON bt.cid BETWEEN ob.lo AND ob.hi
)
SELECT
  is_iban,
  count(*) AS n_unique_accts,
  sum(n_tx) AS n_rows,
  round(100.0*avg((NOT is_domestic)::int) FILTER (WHERE cid_home_cc IS NOT NULL), 3) AS pct_foreign_UNIQUE_ACCTS,
  round(100.0*sum(CASE WHEN NOT is_domestic THEN n_tx ELSE 0 END)*1.0 / sum(CASE WHEN cid_home_cc IS NOT NULL THEN n_tx ELSE 0 END), 3) AS pct_foreign_ROW_WEIGHTED,
  round(avg(n_tx) FILTER (WHERE is_domestic), 2) AS mean_tx_domestic_acct,
  round(avg(n_tx) FILTER (WHERE NOT is_domestic), 2) AS mean_tx_foreign_acct,
  round(100.0*avg((n_tx=1)::int) FILTER (WHERE is_domestic), 2) AS pct_1off_domestic,
  round(100.0*avg((n_tx=1)::int) FILTER (WHERE NOT is_domestic), 2) AS pct_1off_foreign
FROM j GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n1C. Foreign-Bank Beneficiary Reconciliation (Unique-Account vs Row-Weighted):")
print_table(["is_iban","uniq_accts","n_rows","foreign_UNIQ%","foreign_ROWS%","mean_tx_dom","mean_tx_for","1off_dom%","1off_for%"], res_da1c)

# 1D: Audit the 195 '0000XXXX' BICs AND test 0-indexed ORDERING-ONLY bank seeding across ALL 76 IBAN countries!
res_da1d = con.execute("""
WITH b0 AS (
  SELECT ORDERING_BIC8 AS bic, o_cc AS cc, count(*) AS n_ord,
    any_value(regexp_matches(ORDERING_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')) AS is_iban,
    any_value(CASE WHEN regexp_matches(ORDERING_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$') THEN substr(ORDERING_ACCOUNT,11,4) END) AS iban_bnum
  FROM p WHERE ORDERING_BIC8 LIKE '0000%' GROUP BY 1,2
)
SELECT count(*) AS n_0000_bics, count(DISTINCT cc) AS n_ccs, sum(n_ord) AS ord_rows,
  sum(is_iban::int) AS n_iban_0000, count(DISTINCT iban_bnum) AS dist_iban_bnums, min(iban_bnum) AS mn_bn, max(iban_bnum) AS mx_bn
FROM b0
""").fetchall()
log("\n1D. Audit of '0000XXXX' BICs (ordering role):")
print_table(["n_0000_bics","n_ccs","ord_rows","n_iban_0000","dist_iban_bnums","min_bn","max_bn"], res_da1d)

# Also check total rows where 0000XXXX appears as ordering OR beneficiary OR in BIC8_PATH
n_0000_any = con.execute("SELECT count(*) FROM p WHERE ORDERING_BIC8 LIKE '0000%' OR BENEFICIARY_BIC8 LIKE '0000%'").fetchone()[0]
log(f"  Total rows with '0000%' as ORDERING or BENEFICIARY BIC8: {n_0000_any:,}")

# Ordering-only bank seeding test across ALL 76 IBAN countries!
seed_rows = con.execute("""
WITH ib AS (
  SELECT DISTINCT
    o_cc AS cc,
    TRY_CAST(substr(ORDERING_ACCOUNT, 11, 4) AS INT) AS bank_num,
    TRY_CAST(substr(ORDERING_ACCOUNT, 15) AS BIGINT) AS cid
  FROM p
  WHERE anom='NONE' AND regexp_matches(ORDERING_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')
),
cc_s AS (
  SELECT cc, min(cid) AS min_cid, min(bank_num) AS min_bn, max(bank_num) AS max_bn, count(DISTINCT bank_num) AS n_bks
  FROM ib GROUP BY 1
),
first_z AS (
  -- Take lowest cid per bank_num within the seeding zone [min_cid .. min_cid + max_bn]
  SELECT ib.cc, ib.bank_num, ib.cid, (ib.cid - ib.bank_num) AS diff,
    lag(ib.bank_num) OVER (PARTITION BY ib.cc ORDER BY ib.cid) AS prev_bn
  FROM ib JOIN cc_s s USING(cc)
  WHERE ib.cid <= s.min_cid + (s.max_bn - s.min_bn)
),
cc_eval AS (
  SELECT cc, count(*) AS n_seed_accts, count(DISTINCT diff) AS n_distinct_offsets,
    min(diff) AS min_off, max(diff) AS max_off,
    avg((bank_num > prev_bn)::int) FILTER (WHERE prev_bn IS NOT NULL) AS strict_inc_rate
  FROM first_z GROUP BY 1
)
SELECT
  count(*) AS total_iban_ccs,
  sum((n_distinct_offsets = 1)::int) AS exact_const_offset_ccs,
  sum((strict_inc_rate = 1.0 OR n_seed_accts = 1)::int) AS exact_strict_inc_ccs,
  sum(n_seed_accts) AS total_seed_accts
FROM cc_eval
""").fetchall()
log("  Ordering-Only IBAN Bank-Seeding Check across ALL 76 IBAN countries (cid - bank_num == constant):")
print_table(["total_iban_ccs","exact_const_offset_ccs","exact_strict_inc_ccs","total_seed_accts"], seed_rows)

# Inspect any IBAN countries where n_distinct_offsets > 1 (if any!)
non_const = con.execute("""
WITH ib AS (
  SELECT DISTINCT o_cc AS cc, TRY_CAST(substr(ORDERING_ACCOUNT,11,4) AS INT) AS bn, TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT) AS cid
  FROM p WHERE anom='NONE' AND regexp_matches(ORDERING_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')
),
cc_s AS (SELECT cc, min(cid) AS min_cid, min(bn) AS min_bn, max(bn) AS max_bn FROM ib GROUP BY 1),
fz AS (SELECT ib.cc, ib.bn, ib.cid, (ib.cid - ib.bn) AS diff FROM ib JOIN cc_s s USING(cc) WHERE ib.cid <= s.min_cid + (s.max_bn - s.min_bn))
SELECT cc, count(*) AS n, count(DISTINCT diff) AS n_off, min(diff) AS mn, max(diff) AS mx
FROM fz GROUP BY 1 HAVING count(DISTINCT diff) > 1 ORDER BY 2 DESC LIMIT 10
""").fetchall()
if non_const:
    log("  IBAN countries with >1 offset in ordering-only seeding zone:")
    print_table(["cc","n","n_off","min_diff","max_diff"], non_const)
else:
    log("  ZERO exceptions: 100.00% of IBAN countries have exact constant (cid - bank_num) on ordering-only accounts!")

con.execute("DROP TABLE ord_cids; DROP TABLE ben_cids; DROP TABLE ord_blocks;")
log(f"[D-A1 finished in {time.time()-t_s:.1f}s]")

# ==============================================================================
# D-A2: STATION 3 ROUNDING DOWNWARD SHIFT (-0.183 ln) & EXACT SUB-WEIGHTS
# ==============================================================================
section("D-A2: STATION 3 ROUNDING DOWNWARD SHIFT (-0.183 ln) & EXACT SUB-WEIGHTS")
t_s = time.time()

# Build bank tiers first (needed for eps control in D-A2 & D-A5!)
con.execute("""
CREATE TEMP TABLE bank_lvl AS
SELECT ORDERING_BIC8 AS ob, any_value(o_cc) AS cc, count(*) AS n,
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
    if len(vals) < 10: continue
    c0, c1 = np.percentile(vals, 25), np.percentile(vals, 75)
    for _ in range(15):
        lbl = (np.abs(vals - c1) < np.abs(vals - c0)).astype(int)
        if lbl.sum() == 0 or lbl.sum() == len(vals): break
        c0, c1 = vals[lbl == 0].mean(), vals[lbl == 1].mean()
    if 0.6 < (c1 - c0) < 1.4:
        cc_mids.append((cc, 0.5*(c0+c1), c0))
con.execute("CREATE TEMP TABLE cc_mid (cc VARCHAR, mid DOUBLE, c0 DOUBLE)")
con.executemany("INSERT INTO cc_mid VALUES (?, ?, ?)", cc_mids)
con.execute("""
CREATE TEMP TABLE bank_tier AS
SELECT b.ob, b.cc, (b.base_ln > m.mid)::int AS ht, m.c0 AS cc_base
FROM bank_lvl b JOIN cc_mid m ON m.cc=b.cc
""")

# Pull ALL normal USD payments >= $1 with exact expected ln(amount) = alpha_US + 1*ht + 2*Bo + 2*Bb!
con.execute("""
CREATE TEMP TABLE usd_all AS
SELECT
  p.USD_AMOUNT AS a,
  ln(p.USD_AMOUNT) AS y,
  ln(p.USD_AMOUNT) - (bt.cc_base + 1.0*bt.ht + 2.0*(p.ORDERING_TYPE='B')::int + 2.0*(p.BENEFICIARY_TYPE='B')::int) AS eps,
  CAST(round(p.USD_AMOUNT*100) AS BIGINT) AS cents,
  CAST(floor(log10(p.USD_AMOUNT)) AS INT) AS mag
FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
WHERE p.anom='NONE' AND p.CURRENCY_CODE='USD' AND p.USD_AMOUNT >= 1
""")
con.execute("""
CREATE TEMP TABLE usd_f AS
SELECT *,
  len(CAST(cents AS VARCHAR)) - len(rtrim(CAST(cents AS VARCHAR),'0')) AS tz,
  round(a / power(10, mag), 4) AS mant,
  ln(a) - mag * ln(10.0) AS mant_ln
FROM usd_all
""")

# 2A: Check mean_eps AND mean(mant_ln) across ALL rounding sub-tiers on mag 3..6 ($1,000 - $9,999,999)!
rows_2a = con.execute("""
SELECT
  CASE
    WHEN tz < 2 THEN '0_unrounded (cents)'
    WHEN tz < mag THEN '1_plain_whole_dollar'
    WHEN tz = mag THEN '2_3sig_10^(m-2)'
    WHEN tz = mag+1 AND mant NOT IN (2.5, 7.5) THEN '3_2sig_10^(m-1)_other'
    WHEN mant IN (2.5, 7.5) THEN '4_quarter_2.5_7.5'
    WHEN mant IN (2,3,4,6,7,8,9) THEN '5_1sig_other(2..9)'
    WHEN mant = 5.0 THEN '6_five_5.0'
    WHEN mant = 1.0 THEN '7_one_1.0'
    ELSE 'other'
  END AS tier,
  count(*) AS n,
  round(100.0*count(*)/sum(count(*)) OVER (), 3) AS pct,
  round(avg(eps), 4) AS mean_eps,
  round(stddev(eps), 4) AS sd_eps,
  round(avg(mant_ln), 4) AS mean_mant_ln,
  round(avg(mag), 3) AS mean_mag
FROM usd_f WHERE mag BETWEEN 3 AND 6
GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n2A. Mean residual eps & mant_ln by exact rounding tier (USD mag 3..6, n=1.32M):")
print_table(["tier","n","pct%","mean_eps","sd_eps","mean_mant_ln","mean_mag"], rows_2a)

# 2B: Check the DECISIVE FLOOR vs NEAREST-ROUNDING test!
# On mag=3 ($1,000..$9,999) & mag=4 ($10,000..$99,999), compute the EXACT ratio of each integer mantissa 1,2,3,4,5,6,7,8,9
# AND compare the continuous unrounded distribution's INTEGRAL over:
#   - FLOOR bins:   [1,2)->1, [2,3)->2, ..., [9,10)->9
#   - NEAREST bins: [0.5,1.5)->1, [1.5,2.5)->2, ..., [8.5,9.5)->9
# Notice: at m=2 vs m=9, FLOOR gives [2,3) vs [9,10), NEAREST gives [1.5,2.5) vs [8.5,9.5)!
# EVEN BETTER: Look at 2-sig mantissas (1.0, 1.1, 1.2, ..., 9.9) and compare 1.1 vs 1.2 vs ... vs 9.9 AND 1.0 vs 1.1!
# AND check plain whole dollars vs unrounded on mag=0 ($1..$9.99) where floor(x) shifts [1.00, 1.99]->1.00 (-0.30 ln!) vs round(x) [0.50,1.49]->1.00!
rows_2b = con.execute("""
SELECT mag,
  count(*) FILTER (WHERE tz<2) AS n_unr,
  round(avg(mant_ln) FILTER (WHERE tz<2), 4) AS unr_mant_ln,
  round(avg(mant_ln) FILTER (WHERE tz=2 AND a%10<>0), 4) AS plain_w_mant_ln,
  round(avg(mant_ln) FILTER (WHERE tz>=2), 4) AS all_w_mant_ln,
  round(avg(eps) FILTER (WHERE tz<2), 4) AS unr_eps,
  round(avg(eps) FILTER (WHERE tz>=2), 4) AS all_w_eps,
  round(avg(eps) FILTER (WHERE tz=2 AND a%10<>0), 4) AS plain_w_eps,
  round(100.0*avg((tz>=2)::int), 2) AS whole_pct
FROM usd_f WHERE mag BETWEEN 0 AND 7 GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n2B. Decade-by-decade comparison (mag 0..7): unrounded vs plain-whole vs all-whole (mean_mant_ln and mean_eps):")
print_table(["mag","n_unr","unr_mln","plw_mln","allw_mln","unr_eps","allw_eps","plw_eps","whole%"], rows_2b)

# 2C: TEST FLOOR vs ROUND directly on mag=0 ($1..$9.99) integer counts {1, 2, 3, 4, 5, 6, 7, 8, 9}!
# Also check $0.01..$0.99 (cents < 100) to see if rounded-to-integer produces $0 or $1!
rows_2c_small = con.execute("""
SELECT CAST(floor(USD_AMOUNT) AS INT) AS d_int,
  count(*) FILTER (WHERE USD_AMOUNT = floor(USD_AMOUNT)) AS n_exact_int,
  count(*) FILTER (WHERE USD_AMOUNT <> floor(USD_AMOUNT)) AS n_with_cents
FROM p WHERE anom='NONE' AND CURRENCY_CODE='USD' AND USD_AMOUNT < 10
GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n2C. Exact integer vs fractional counts for USD < $10 (decisive floor vs round test at $0, $1, $2..$9):")
print_table(["dollar_int","n_exact_int","n_with_cents"], rows_2c_small)

# Check minimum USD_AMOUNT in dataset!
min_usd = con.execute("SELECT min(USD_AMOUNT), count(*) FILTER (WHERE USD_AMOUNT=0), count(*) FILTER (WHERE USD_AMOUNT=0.01), count(*) FILTER (WHERE USD_AMOUNT=1.0) FROM p WHERE anom='NONE' AND CURRENCY_CODE='USD'").fetchone()
log(f"  USD min={min_usd[0]}, count(==0)={min_usd[1]}, count(==0.01)={min_usd[2]}, count(==1.0)={min_usd[3]}")

# 2D: Check 1-sig-fig & nice-number counts on mag=4 ($10k-$99.9k) against FLOOR vs ROUND forward simulation!
# Pull empirical unrounded USD sample (n=200k) directly from usd_f (exact true pre-rounding distribution!)
unr_usd = con.execute("SELECT a, eps FROM usd_f WHERE tz < 2 USING SAMPLE 300000 ROWS").fetchnumpy()
x_unr = unr_usd["a"]
eps_unr = unr_usd["eps"]

# Observe exact USD target summary across ALL mag >= 0 (1.70M rows):
# 1) Whole% overall, 2) mean_eps(whole) - mean_eps(unr), 3) sd_eps(whole) vs sd_eps(unr),
# 4) mag=4 exact disjoint bucket shares (15 buckets), 5) mag=3..6 mantissa shares!
obs_usd_glob = con.execute("""
SELECT
  avg((tz>=2)::int) AS whole_rate,
  avg(eps) FILTER (WHERE tz>=2) - avg(eps) FILTER (WHERE tz<2) AS delta_eps_w,
  stddev(eps) FILTER (WHERE tz>=2) AS sd_w,
  stddev(eps) FILTER (WHERE tz<2) AS sd_u
FROM usd_f
""").fetchone()
log(f"\n2D. Observed global USD rounding shifts (n=1.70M): whole%={100*obs_usd_glob[0]:.3f}%, delta_eps(whole-unr)={obs_usd_glob[1]:+.4f} ln, sd_whole={obs_usd_glob[2]:.4f}, sd_unr={obs_usd_glob[3]:.4f}")

# Check exact mantissa distribution on mag=4 for ALL 100 two-digit mantissas (1.0..9.9) AND 2.5/7.5!
m4_obs = con.execute("""
WITH m4 AS (
  SELECT CAST(round(a) AS BIGINT) AS d, (tz>=2) AS is_w, tz
  FROM usd_f WHERE mag = 4
)
SELECT
  count(*) AS n,
  sum((NOT is_w)::int) AS b_cents,
  sum((is_w AND d % 100 <> 0)::int) AS b_plain1,
  sum((is_w AND d % 100 = 0 AND d % 1000 <> 0)::int) AS b_3sig,
  sum((is_w AND d % 1000 = 0 AND d % 10000 <> 0 AND d NOT IN (25000,75000))::int) AS b_2sig,
  sum((is_w AND d IN (25000,75000))::int) AS b_25_75,
  sum((is_w AND d IN (20000,30000,40000,60000,70000,80000,90000))::int) AS b_1sig_other,
  sum((is_w AND d = 50000)::int) AS b_50k,
  sum((is_w AND d = 10000)::int) AS b_10k
FROM m4
""").fetchone()
m4_names = ["cents","plain1","3sig","2sig_ex2575","25k_75k","1sig_2346789","50k","10k"]
m4_obs_pct = np.array([m4_obs[i+1]/m4_obs[0] for i in range(8)])
log("  Observed mag=4 8-bucket shares (%): " + ", ".join(f"{n}={100*v:.3f}%" for n, v in zip(m4_names, m4_obs_pct)))

# Test 3 exact rounding operator families on x_unr (n=300,000 exact draws from empirical unrounded USD):
#   Family 1: NEAREST-ROUNDING (`round(x / g) * g`)
#   Family 2: FLOOR / TRUNCATION (`floor(x / g) * g`, keeping `10^mag` when floor gives 0)
#   Family 3: LOG-SPACE / SIGNIFICANT-DIGIT TRUNCATION (`trunc` to k sig figs, and nice-snap DOWN to {1, 2.5, 5, 7.5}*10^m or {1, 5}*10^m or {1}*10^m!)
# Let's simulate EACH basis operator `j` on x_unr and inspect:
#   (a) its exact 8-bucket vector on mag=4, AND
#   (b) its EXACT induced `delta_eps = mean(ln(op(x)) - ln(x))`!!
def eval_ops(x, eps_orig, mode):
    mag = np.floor(np.log10(x)).astype(np.int64)
    p10 = 10.0 ** mag
    ops = {}
    ops["unr"] = x.copy()
    if mode == "nearest":
        ops["plain1"] = np.maximum(1.0, np.round(x))
        ops["3sig"]   = np.round(x / (10.0**(mag-2))) * (10.0**(mag-2))
        ops["2sig"]   = np.round(x / (10.0**(mag-1))) * (10.0**(mag-1))
        ops["1sig"]   = np.round(x / p10) * p10
        ops["q25"]    = np.round(x / (2.5 * p10)) * (2.5 * p10)
        ops["q50"]    = np.round(x / (5.0 * p10)) * (5.0 * p10)
        ops["q100"]   = np.where(x >= 5.0 * p10, 10.0 * p10, p10)
    elif mode == "floor":
        ops["plain1"] = np.maximum(1.0, np.floor(x))
        ops["3sig"]   = np.floor(x / (10.0**(mag-2))) * (10.0**(mag-2))
        ops["2sig"]   = np.floor(x / (10.0**(mag-1))) * (10.0**(mag-1))
        ops["1sig"]   = np.floor(x / p10) * p10
        # Snap DOWN to {1, 2.5, 5, 7.5}*10^m, {1, 5}*10^m, {1}*10^m:
        m = x / p10
        ops["q25"]    = np.where(m>=7.5, 7.5, np.where(m>=5.0, 5.0, np.where(m>=2.5, 2.5, 1.0))) * p10
        ops["q50"]    = np.where(m>=5.0, 5.0, 1.0) * p10
        ops["q100"]   = 1.0 * p10
    elif mode == "log_nearest":
        # Nearest in LOG10 space! (geometric midpoint: sqrt(1*5)=2.236, sqrt(5*10)=7.071, etc.)
        ops["plain1"] = np.maximum(1.0, np.round(x))
        ops["3sig"]   = np.round(x / (10.0**(mag-2))) * (10.0**(mag-2))
        ops["2sig"]   = np.round(x / (10.0**(mag-1))) * (10.0**(mag-1))
        ops["1sig"]   = np.round(x / p10) * p10
        m = x / p10
        ops["q25"]    = np.where(m < math.sqrt(2.5), 1.0, np.where(m < math.sqrt(12.5), 2.5, np.where(m < math.sqrt(37.5), 5.0, np.where(m < math.sqrt(75.0), 7.5, 10.0)))) * p10
        ops["q50"]    = np.where(m < math.sqrt(5.0), 1.0, np.where(m < math.sqrt(50.0), 5.0, 10.0)) * p10
        ops["q100"]   = np.where(m < math.sqrt(10.0), 1.0, 10.0) * p10
    elif mode == "mixed_floor_nice":
        # Nearest for plain1/3sig/2sig/1sig, FLOOR for nice-numbers {1, 2.5, 5, 7.5} / {1, 5} / {1}
        ops["plain1"] = np.maximum(1.0, np.round(x))
        ops["3sig"]   = np.round(x / (10.0**(mag-2))) * (10.0**(mag-2))
        ops["2sig"]   = np.round(x / (10.0**(mag-1))) * (10.0**(mag-1))
        ops["1sig"]   = np.round(x / p10) * p10
        m = x / p10
        ops["q25"]    = np.where(m>=7.5, 7.5, np.where(m>=5.0, 5.0, np.where(m>=2.5, 2.5, 1.0))) * p10
        ops["q50"]    = np.where(m>=5.0, 5.0, 1.0) * p10
        ops["q100"]   = 1.0 * p10

    op_keys = ["unr","plain1","3sig","2sig","1sig","q25","q50","q100"]
    # Build 8x8 basis matrix on resulting mag==4!
    M = np.zeros((8, 8))
    shifts = {}
    for j, k in enumerate(op_keys):
        y = ops[k]
        shifts[k] = float(np.mean(np.log(y) - np.log(x)))
        in4 = (y >= 10000) & (y < 100000)
        y4 = y[in4]
        is_w = np.abs(y4 - np.round(y4)) < 1e-6
        d4 = np.round(y4).astype(np.int64)
        # Normalize by total count in x_unr (or in4 count) -> use fraction of ALL x_unr landing in mag4 bucket i, then normalize at mixture level!
        # Simpler: normalize column j by len(y4) (exact conditional distribution given landing in mag=4)
        M[0, j] = np.mean(~is_w)
        M[1, j] = np.mean(is_w & (d4 % 100 != 0))
        M[2, j] = np.mean(is_w & (d4 % 100 == 0) & (d4 % 1000 != 0))
        M[3, j] = np.mean(is_w & (d4 % 1000 == 0) & (d4 % 10000 != 0) & ~np.isin(d4, [25000, 75000]))
        M[4, j] = np.mean(is_w & np.isin(d4, [25000, 75000]))
        M[5, j] = np.mean(is_w & np.isin(d4, [20000, 30000, 40000, 60000, 70000, 80000, 90000]))
        M[6, j] = np.mean(is_w & (d4 == 50000))
        M[7, j] = np.mean(is_w & (d4 == 10000))
    # Solve NNLS weights w >= 0 summing to 1 matching m4_obs_pct!
    w, _ = optimize.nnls(M, m4_obs_pct)
    w /= w.sum()
    pred = M @ w
    # Predicted overall delta_eps(whole - unr) and sd_whole!
    w_whole = w[1:] / w[1:].sum()
    # Sample mixture
    rng = np.random.default_rng(7)
    choice = rng.choice(np.arange(1, 8), size=len(x), p=w_whole)
    y_mix = np.zeros_like(x)
    for idx_j in range(1, 8):
        sel = (choice == idx_j)
        y_mix[sel] = ops[op_keys[idx_j]][sel]
    pred_delta_eps = float(np.mean(np.log(y_mix) - np.log(x)))
    pred_sd_w = float(np.std(eps_orig + np.log(y_mix) - np.log(x)))
    l1_err = float(np.sum(np.abs(pred - m4_obs_pct)))
    log(f"\n  Operator family = {mode}:")
    log(f"    Individual mean ln-shifts: " + ", ".join(f"{k}={shifts[k]:+.3f}" for k in op_keys[1:]))
    log(f"    NNLS weights: " + ", ".join(f"{k}={100*wv:.2f}%" for k, wv in zip(op_keys, w)))
    log(f"    mag=4 L1 bucket error = {100*l1_err:.3f} pp | pred delta_eps(whole-unr) = {pred_delta_eps:+.4f} ln (OBS: {obs_usd_glob[1]:+.4f} ln) | pred sd_whole = {pred_sd_w:.4f} (OBS: {obs_usd_glob[2]:.4f})")
    return w, pred_delta_eps, pred_sd_w

log("\n2E. Forward-Simulation Operator Competition (Nearest vs Floor vs Log-Nearest vs Mixed-Floor-Nice):")
for mode in ["nearest", "floor", "log_nearest", "mixed_floor_nice"]:
    eval_ops(x_unr, eps_unr, mode)

# 2F: ALSO TEST whether the -0.183 ln shift comes from `floor` on 10^k OR from `magnitude-dependent p_round` OR from `trunc(x)`!
# Specifically check: on mag=4, compare ratio of count(20k) / count(90k) for 1-sig vs ratio of unrounded integral over [20k,30k)/[90k,100k) (FLOOR) vs [15k,25k)/[85k,95k) (NEAREST)!
rows_2f = con.execute("""
WITH m4 AS (SELECT a, tz, CAST(round(a) AS BIGINT) AS d FROM usd_f WHERE mag = 4)
SELECT d/10000 AS lead_digit,
  count(*) FILTER (WHERE tz>=6 AND d%10000=0) AS n_exact_10k,
  count(*) FILTER (WHERE tz<2 AND a >= d_lo_fl AND a < d_hi_fl) AS unr_floor_bin
FROM (
  SELECT a, tz, d, floor(a/10000)*10000 AS d_lo_fl, (floor(a/10000)+1)*10000 AS d_hi_fl FROM m4
) GROUP BY 1 ORDER BY 1
""").fetchall()
# Cleaner exact bin comparison on USD mag=4!
rows_2f_clean = con.execute("""
WITH u AS (SELECT a FROM usd_f WHERE tz<2 AND a BETWEEN 5000 AND 105000),
r AS (SELECT CAST(round(a) AS BIGINT) AS d FROM usd_f WHERE mag=4 AND tz>=6 AND CAST(round(a) AS BIGINT)%10000=0),
digs AS (SELECT unnest([1,2,3,4,5,6,7,8,9]) AS k)
SELECT k,
  (SELECT count(*) FROM r WHERE d = k*10000) AS n_1sig,
  (SELECT count(*) FROM u WHERE a >= k*10000 AND a < (k+1)*10000) AS unr_FLOOR_bin,
  (SELECT count(*) FROM u WHERE a >= (k-0.5)*10000 AND a < (k+0.5)*10000) AS unr_NEAREST_bin
FROM digs ORDER BY 1
""").fetchall()
log("\n2F. Decisive Floor vs Nearest bin test on USD mag=4 ($10k..$90k) — compare ratios k=2..9 (excl 1 & 5):")
t2f = []
for k, n1, nf, nn in rows_2f_clean:
    t2f.append((k, n1, nf, nn, round(100.0*n1/nf, 3) if nf else 0, round(100.0*n1/nn, 3) if nn else 0))
print_table(["digit_k","n_exact_k0000","unr_FLOOR[k,k+1)","unr_NEAR[k-.5,k+.5)","ratio_to_FLOOR%","ratio_to_NEAR%"], t2f)

# 2G: Standardized Section 9C Non-USD rounding check on >=$1,000 (tol=0.03) so script & JSON match 100%!
log("\n2G. Standardized Non-USD Rounding Verification (>=$1,000, tol=0.03 in local currency):")
res_2g = []
for ccy, denom, lo, hi in [("EUR",100000,105000,126000),("GBP",100000,115000,145000),("CHF",100000,100000,140000)]:
    con.execute(f"""
    CREATE OR REPLACE TEMP TABLE fx_std AS
    SELECT dt, mode(r) AS rate FROM (
      SELECT CAST(ts AS DATE) AS dt, round(USD_AMOUNT/{denom}.0, 9) AS r
      FROM p WHERE anom='NONE' AND CURRENCY_CODE='{ccy}' AND USD_AMOUNT BETWEEN {lo} AND {hi}
    ) GROUP BY 1
    """)
    rc = con.execute(f"""
    WITH x AS (
      SELECT p.USD_AMOUNT / f.rate AS own
      FROM p JOIN fx_std f ON f.dt = CAST(p.ts AS DATE)
      WHERE p.anom='NONE' AND p.CURRENCY_CODE='{ccy}' AND p.USD_AMOUNT >= 1000
    )
    SELECT '{ccy}', count(*),
      round(100.0*avg((abs(own - round(own)) < 0.03)::int), 2) AS whole_pct,
      round(100.0*avg((abs(own/10 - round(own/10)) < 0.003)::int), 2) AS div10_pct,
      round(100.0*avg((abs(own/100 - round(own/100)) < 0.0003)::int), 2) AS div100_pct
    FROM x
    """).fetchone()
    res_2g.append(rc)
print_table(["ccy","n(>=$1k)","whole%","div10%","div100%"], res_2g)

con.execute("DROP TABLE usd_all; DROP TABLE usd_f;")
log(f"[D-A2 finished in {time.time()-t_s:.1f}s]")

# ==============================================================================
# D-A3: STATION 5 CURRENCY CORRIDOR INTERACTIONS
# ==============================================================================
section("D-A3: STATION 5 CURRENCY CORRIDOR INTERACTIONS (Resolving 7.5x Rank-1 Violation)")
t_s = time.time()

# Build direct (k=2, no gap, c1 != c2) corridor table on all 10M rows!
con.execute("""
CREATE TEMP TABLE dir_ccy AS
SELECT
  p.h1_cc AS cc1, p.hl_cc AS cc2,
  h1m.hc AS c1, h2m.hc AS c2,
  p.CURRENCY_CODE AS ccy
FROM p
JOIN home_ccy h1m ON h1m.cc = p.h1_cc
JOIN home_ccy h2m ON h2m.cc = p.hl_cc
WHERE p.anom='NONE' AND p.path_len=2 AND NOT p.has_gap
""")

# 3A: Test within-EUR sender countries (DE, FR, IT, ES, NL, BE, AT, FI, IE) -> USD & GBP!
# Does currency preference depend on SENDER COUNTRY (cc1) or ONLY SENDER CURRENCY (c1)?!
rows_3a = con.execute("""
SELECT cc1, count(*) AS n_to_usd,
  round(100.0*avg((ccy='USD')::int), 3) AS p_usd_when_c2_usd
FROM dir_ccy
WHERE c1='EUR' AND c2='USD' AND cc1 IN ('DE','FR','IT','ES','NL','BE','AT','FI','IE','LU')
GROUP BY 1 ORDER BY 3 DESC
""").fetchall()
log("\n3A. Within-EUR Sender-Country Test: P(ccy=USD | cc1->US, k=2) — is preference per COUNTRY or per CURRENCY?")
print_table(["eu_cc1","n_to_US","P(USD)%"], rows_3a)

rows_3a2 = con.execute("""
SELECT cc1, count(*) AS n_to_gbp,
  round(100.0*avg((ccy='GBP')::int), 3) AS p_gbp_when_c2_gbp
FROM dir_ccy
WHERE c1='EUR' AND c2='GBP' AND cc1 IN ('DE','FR','IT','ES','NL','BE','AT','FI','IE','LU')
GROUP BY 1 ORDER BY 3 DESC
""").fetchall()
log("  Within-EUR Sender-Country Test: P(ccy=GBP | cc1->GB, k=2):")
print_table(["eu_cc1","n_to_GB","P(GBP)%"], rows_3a2)

# 3B: THE KILLER CORRIDOR TEST: Compare P(ccy=c2 | c1, c2 on route) vs P(ccy=c2 | c1, c2 NOT on route [external!])!
# If each sender currency c1 has an intrinsic external preference vector Q(c1, X) and being on-route simply multiplies Q(c1, X) by a CONSTANT uplift factor M!
top10 = ['EUR','USD','GBP','CHF','CNY','SGD','JPY','AUD','CAD','RUB']
rows_3b = con.execute(f"""
WITH on_r AS (
  SELECT c1, c2 AS X, count(*) AS n_on, avg((ccy=c2)::int) AS p_on
  FROM dir_ccy WHERE c1 <> c2 AND c1 IN ({','.join(f"'{c}'" for c in top10)}) AND c2 IN ({','.join(f"'{c}'" for c in top10)})
  GROUP BY 1,2
),
off_r AS (
  SELECT d.c1, x.X, count(*) AS n_off, avg((d.ccy=x.X)::int) AS p_off
  FROM dir_ccy d CROSS JOIN (SELECT unnest({top10}) AS X) x
  WHERE d.c1 <> d.c2 AND d.c1 <> x.X AND d.c2 <> x.X
    AND d.c1 IN ({','.join(f"'{c}'" for c in top10)})
  GROUP BY 1,2
)
SELECT o.c1, o.X, o.n_on,
  round(100.0*o.p_on, 3) AS p_on_pct,
  round(100.0*f.p_off, 4) AS p_off_pct,
  round(o.p_on / NULLIF(f.p_off, 0), 2) AS uplift_ratio
FROM on_r o JOIN off_r f ON f.c1=o.c1 AND f.X=o.X
WHERE o.n_on >= 5000 AND o.X IN ('EUR','USD','GBP','CHF','CNY')
ORDER BY o.c1, o.X
""").fetchall()
log("\n3B. Corridor On-Route P(X|c1,X) vs Off-Route External P(X|c1,X not on route) & Uplift Ratio:")
print_table(["c1","X","n_on","P_on%","P_off%","uplift(on/off)"], rows_3b, max_rows=55)

# 3C: Check correlation between log(P_on(c1, X)) and log(P_off(c1, X)) across ALL (c1, X) pairs with n_on >= 1000!
all_3c = con.execute("""
WITH top20 AS (SELECT hc FROM home_ccy GROUP BY 1 ORDER BY sum(n_tx) DESC LIMIT 20),
on_r AS (
  SELECT c1, c2 AS X, count(*) AS n_on, avg((ccy=c2)::int) AS p_on
  FROM dir_ccy WHERE c1 <> c2 AND c1 IN (SELECT hc FROM top20) AND c2 IN (SELECT hc FROM top20)
  GROUP BY 1,2 HAVING count(*) >= 1000
),
off_r AS (
  SELECT d.c1, x.hc AS X, count(*) AS n_off, avg((d.ccy=x.hc)::int) AS p_off
  FROM dir_ccy d CROSS JOIN top20 x
  WHERE d.c1 <> d.c2 AND d.c1 <> x.hc AND d.c2 <> x.hc AND d.c1 IN (SELECT hc FROM top20)
  GROUP BY 1,2
)
SELECT o.c1, o.X, o.n_on, o.p_on, f.p_off
FROM on_r o JOIN off_r f ON f.c1=o.c1 AND f.X=o.X
WHERE o.p_on > 0 AND f.p_off > 0
""").fetchall()
p_on_arr = np.array([r[3] for r in all_3c])
p_off_arr = np.array([r[4] for r in all_3c])
ratios = p_on_arr / p_off_arr
r_log = np.corrcoef(np.log(p_on_arr), np.log(p_off_arr))[0,1]
# Compare R^2 of log(p_on) explained by: (a) rank-1 scalar X FE + c1 FE vs (b) log(p_off(c1, X))!
c1_u = sorted(list({r[0] for r in all_3c})); x_u = sorted(list({r[1] for r in all_3c}))
X_r1 = np.zeros((len(all_3c), len(c1_u) + len(x_u)))
for i, r in enumerate(all_3c):
    X_r1[i, c1_u.index(r[0])] = 1.0
    X_r1[i, len(c1_u) + x_u.index(r[1])] = 1.0
y_log = np.log(p_on_arr)
coef_r1, *_ = np.linalg.lstsq(X_r1, y_log, rcond=None)
r2_r1 = 1.0 - np.sum((y_log - X_r1 @ coef_r1)**2) / np.sum((y_log - y_log.mean())**2)
# Linear regression of log(p_on) on log(p_off) alone (ONLY 2 params!)
slope_po, int_po = np.polyfit(np.log(p_off_arr), y_log, 1)
r2_po = 1.0 - np.sum((y_log - (slope_po * np.log(p_off_arr) + int_po))**2) / np.sum((y_log - y_log.mean())**2)
# Also check uplift ratio for EUR/USD vs non-EUR/USD!
is_eu = np.array([r[1] in ('EUR','USD') for r in all_3c])
log(f"\n3C. Model Comparison across {len(all_3c)} Top-20 Currency Corridors (n_on >= 1,000):")
log(f"  Rank-1 additive model (c1 FE + X FE, 40 params): R^2(log P_on) = {r2_r1:.4f}")
log(f"  Single-slope P_off model (log P_on = {slope_po:.4f}*log P_off + {int_po:.4f}, 2 params!): R^2 = {r2_po:.4f}, r = {r_log:.4f}")
log(f"  Uplift P_on / P_off: EUR/USD median = {np.median(ratios[is_eu]):.2f}x (IQR [{np.percentile(ratios[is_eu],25):.2f}, {np.percentile(ratios[is_eu],75):.2f}]); Non-EUR/USD median = {np.median(ratios[~is_eu]):.2f}x (IQR [{np.percentile(ratios[~is_eu],25):.2f}, {np.percentile(ratios[~is_eu],75):.2f}])")

# ALSO test if P(ccy = X | c1, c2) is related to BILATERAL TRAFFIC VOLUME share of (c1, X) out of c1's total traffic!
cor_vol = con.execute("""
WITH tot AS (SELECT c1, count(*) AS n_tot FROM dir_ccy GROUP BY 1),
pair_v AS (SELECT c1, c2 AS X, count(*) AS n_pair, avg((ccy=c2)::int) AS p_on FROM dir_ccy WHERE c1<>c2 GROUP BY 1,2 HAVING count(*)>=1000)
SELECT pv.c1, pv.X, pv.n_pair*1.0/t.n_tot AS trade_share, pv.p_on
FROM pair_v pv JOIN tot t USING(c1)
WHERE pv.p_on > 0
""").fetchall()
ts_arr = np.array([r[2] for r in cor_vol]); po_arr = np.array([r[3] for r in cor_vol])
log(f"  Correlation of log(P_on(c1,X)) with log(bilateral trade_share(c1->X)) across {len(cor_vol)} corridors: r = {np.corrcoef(np.log(ts_arr), np.log(po_arr))[0,1]:.4f}")

# Check bank-level vs country-level currency heterogeneity inside DE->US and IT->GB!
bk_het = con.execute("""
WITH b AS (
  SELECT h1_cc AS cc1, h1, count(*) AS n, avg((CURRENCY_CODE='USD')::int) AS p_usd
  FROM p WHERE anom='NONE' AND path_len=2 AND NOT has_gap AND h1_cc IN ('DE','AT','FR','IT') AND hl_cc='US'
  GROUP BY 1,2 HAVING count(*) >= 200
)
SELECT cc1, count(*) AS n_bks, round(100*min(p_usd),2) AS min_p, round(100*quantile_cont(p_usd,0.25),2) AS q25,
  round(100*median(p_usd),2) AS med_p, round(100*quantile_cont(p_usd,0.75),2) AS q75, round(100*max(p_usd),2) AS max_p,
  round(100*stddev(p_usd),2) AS sd_across_banks
FROM b GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n3D. Within-Country Across-Bank Heterogeneity for EU->US P(ccy=USD) (banks with >=200 direct tx to US):")
print_table(["cc1","n_bks","min%","q25%","med%","q75%","max%","sd%"], bk_het)

con.execute("DROP TABLE dir_ccy")
log(f"[D-A3 finished in {time.time()-t_s:.1f}s]")

# ==============================================================================
# D-A4: STATION 5 JOINT 3-TIER BANK DELAY MIXTURE (GAUGE-PINNED E[noise]=10.0s)
# ==============================================================================
section("D-A4: STATION 5 JOINT 3-TIER BANK DELAY MIXTURE (All ~5,400 Banks, E[noise]=10.000s Pinned)")
t_s = time.time()

# Step 1: Exact Covered edges strictly keyed on (h1, hl) across ALL 10M rows!
con.execute("""
CREATE TEMP TABLE cov_edges AS
SELECT h1 AS a, hl AS b, count(*) AS n_nd, bool_or(TRANSACTION_TYPE_CODE='Covered') AS is_cov
FROM p WHERE anom='NONE' AND path_len >= 3
GROUP BY 1, 2
""")
cov_cnt = con.execute("SELECT count(*), sum(is_cov::int), sum((is_cov AND NOT is_cov)::int) FROM cov_edges").fetchone()
log(f"4A. Strict (h1, hl) non-direct pairs: {cov_cnt[0]:,} total, {cov_cnt[1]:,} Covered ({100*cov_cnt[1]/cov_cnt[0]:.3f}%)")

# Step 2: Pull ALL clean k=2 Indirect-only pairs (excluding known Covered edges on (h1, hl))!
# Use robust Huber IRLS on ALL pairs with n >= 5 (with E[noise] PINNED to exact 10.000s!)
# Notice: if a direct-only (n_nd=0) pair happens to be a hidden Covered edge (+0..600s), Huber IRLS automatically downweights it!
pair_k2 = con.execute("""
SELECT p.h1, p.hl, count(*) AS n, avg(p.TOTAL_DURATION) AS mean_d, median(p.TOTAL_DURATION) AS med_d,
  (ce.n_nd IS NOT NULL) AS known_indirect
FROM p
LEFT JOIN cov_edges ce ON ce.a=p.h1 AND ce.b=p.hl
WHERE p.anom='NONE' AND p.path_len=2 AND NOT p.has_gap AND coalesce(ce.is_cov, false) = false
GROUP BY 1, 2, 6
HAVING count(*) >= 5
""").fetchall()

# Build bank index across ALL banks appearing in >= 30 total k=2 Indirect-only tx (or >= 5 distinct partners)
bank_tx = defaultdict(int); bank_deg = defaultdict(int)
for a, b, n, md, med, ki in pair_k2:
    bank_tx[a] += n; bank_tx[b] += n
    bank_deg[a] += 1; bank_deg[b] += 1
all_bks = sorted([b for b in bank_tx if bank_tx[b] >= 30 and bank_deg[b] >= 3])
b2i = {b: i for i, b in enumerate(all_bks)}
nb = len(all_bks)

edges = [(b2i[a], b2i[b], float(n), float(md), bool(ki)) for a, b, n, md, med, ki in pair_k2 if a in b2i and b in b2i]
ei = np.array([e[0] for e in edges], dtype=np.int32)
ej = np.array([e[1] for e in edges], dtype=np.int32)
en = np.array([e[2] for e in edges], dtype=np.float64)
ey = np.array([e[3] for e in edges], dtype=np.float64)
eki = np.array([e[4] for e in edges], dtype=bool)
log(f"4B. Joint bank-delay solver: {nb:,} banks (>=30 tx & >=3 partners), {len(edges):,} Indirect-only k=2 pairs (known_ind={eki.sum():,}, direct_only={(~eki).sum():,})")

# Initialize d_b cleanly: 0.5 * weighted median of (ey - 10.0) per bank -> then 120 iterations of Huber IRLS (delta=15s)
# with E[noise] = 10.000s STRICTLY PINNED (breaking gauge freedom!) and clamping d_b >= 0!
# Wait: on known-indirect pairs give full weight; on direct-only pairs (~5.8% hidden Covered!) use asymmetric Huber (downweight large POSITIVE residuals > +15s sharply to weight 0!)
MU_NOISE = 10.0
d_est = np.full(nb, 100.0, dtype=np.float64)
# Better init: 5th percentile of (ey - 10) per bank
d_min_init = np.full(nb, 1e9)
np.minimum.at(d_min_init, ei, np.maximum(0.0, ey - MU_NOISE))
np.minimum.at(d_min_init, ej, np.maximum(0.0, ey - MU_NOISE))
d_est = np.where(d_min_init < 1e8, 0.5 * d_min_init, 10.0)

for it in range(150):
    res = ey - (MU_NOISE + d_est[ei] + d_est[ej])
    # Robust Huber weights; after warmup (it >= 25), aggressively downweight hidden Covered direct-only outliers (res > 20s)
    w_rob = np.where(np.abs(res) <= 10.0, 1.0, 10.0 / (np.abs(res) + 1e-6))
    if it >= 25:
        w_rob = np.where((~eki) & (res > 25.0), 0.001, w_rob)
    w = en * w_rob
    num = np.zeros(nb); den = np.zeros(nb)
    np.add.at(num, ei, w * (ey - MU_NOISE - d_est[ej]))
    np.add.at(den, ei, w)
    np.add.at(num, ej, w * (ey - MU_NOISE - d_est[ei]))
    np.add.at(den, ej, w)
    upd = np.where(den > 0, np.maximum(0.0, num / np.maximum(den, 1e-9)), d_est)
    d_est = 0.5 * d_est + 0.5 * upd

# Evaluate fit on known-indirect pairs!
res_ki = ey[eki] - (MU_NOISE + d_est[ei[eki]] + d_est[ej[eki]])
log(f"  Gauge-pinned Huber IRLS (E[noise]=10.000s): known-indirect pair MAE = {np.median(np.abs(res_ki)):.3f}s (median |err|), weighted RMSE = {np.sqrt(np.sum(en[eki]*res_ki**2)/np.sum(en[eki])):.3f}s")
log(f"  Direct-only pairs flagged as hidden Covered (res > 50s): {np.sum((~eki) & ((ey - (MU_NOISE + d_est[ei] + d_est[ej])) > 50.0)):,} / {(~eki).sum():,} ({100*np.mean((ey[~eki] - (MU_NOISE + d_est[ei[~eki]] + d_est[ej[~eki]])) > 50.0):.2f}%)")

# Inspect COMPLETE histogram of ALL nb bank delays across fine log/linear bins!
bins_full = [0, 0.5, 1, 2, 3, 5, 8, 12, 16, 20, 30, 50, 80, 120, 200, 400, 800, 1500, 3000, 8000]
hc, _ = np.histogram(d_est, bins=bins_full)
log("\n4C. Complete Bank Delay Histogram across ALL {:,} Banks (Gauge-Pinned E[noise]=10.000s):".format(nb))
print_table(["bin_sec","n_banks","pct%"], [(f"[{bins_full[i]}, {bins_full[i+1]})", int(hc[i]), round(100*hc[i]/nb, 2)) for i in range(len(hc))])

# Fit EXACT 3-COMPONENT MIXTURE via EM over ALL nb banks!
# Component 1 (Instant): Normal/Gamma/Uniform around ~1.4s (let's fit Gamma(a1, scale1) OR Normal(m1, s1))
# Component 2 (Medium): Gamma(a2, scale2) vs Weibull vs LogNormal vs Normal around ~12-18s
# Component 3 (Slow): Weibull(k3, scale3) around ~1800s!
# First inspect clean slices: [0..4s), [4..60s), [80..8000s) to initialize EM accurately!
c1_init = d_est[d_est < 4.0]
c2_init = d_est[(d_est >= 4.0) & (d_est < 60.0)]
c3_init = d_est[d_est >= 80.0]
log(f"\n4D. Raw slice diagnostics:")
log(f"  Instant (<4s):    n={len(c1_init):4d} ({100*len(c1_init)/nb:5.2f}%), mean={c1_init.mean():.3f}s, med={np.median(c1_init):.3f}s, sd={c1_init.std():.3f}s, [p05,p95]=[{np.percentile(c1_init,5):.2f}, {np.percentile(c1_init,95):.2f}]")
log(f"  Medium [4..60s):  n={len(c2_init):4d} ({100*len(c2_init)/nb:5.2f}%), mean={c2_init.mean():.3f}s, med={np.median(c2_init):.3f}s, sd={c2_init.std():.3f}s, [p05,p95]=[{np.percentile(c2_init,5):.2f}, {np.percentile(c2_init,95):.2f}]")
log(f"  Slow (>=80s):     n={len(c3_init):4d} ({100*len(c3_init)/nb:5.2f}%), mean={c3_init.mean():.1f}s, med={np.median(c3_init):.1f}s, sd={c3_init.std():.1f}s, [p05,p95]=[{np.percentile(c3_init,5):.1f}, {np.percentile(c3_init,95):.1f}]")

# Test candidate distributions on Medium slice [4..60s) first!
log("  Candidate fits on Medium slice [4..60s):")
for nm, dist, kw in [
    ("Gamma(free)", stats.gamma, {"floc":0}),
    ("Gamma(k=2)", stats.gamma, {"fa":2, "floc":0}),
    ("Weibull(loc=0)", stats.weibull_min, {"floc":0}),
    ("LogNormal(loc=0)", stats.lognorm, {"floc":0}),
    ("Normal", stats.norm, {}),
]:
    pr = dist.fit(c2_init, **kw)
    ksd, ksp = stats.kstest(c2_init, dist.cdf, args=pr)
    ll = float(np.sum(dist.logpdf(c2_init, *pr)))
    log(f"    {nm:18s}: params={[round(float(z),3) for z in pr]} | KS={ksd:.4f} (p={ksp:.4g}) | LL={ll:.1f}")

# Joint 3-component MLE over ALL nb banks (no cutoff!):
#   w1 * Gamma(a1, sc1) + w2 * Weibull(k2, sc2) + w3 * Weibull(k3, sc3)  (and compare with Gamma(2, sc2) for Medium!)
x_pos = np.maximum(d_est, 0.05)

def fit_3comp_em(x, med_family="gamma"):
    # Initialize responsibilities from slices
    w = np.array([len(c1_init)/len(x), len(c2_init)/len(x), len(c3_init)/len(x)])
    # Initial params
    p1 = (4.0, 0.35)      # Gamma(a1, sc1) ~ mean 1.4s
    p2 = (3.5, 4.0) if med_family == "gamma" else (2.0, 15.0)
    p3 = (1.45, 1800.0)   # Weibull(k3, sc3)
    for _ in range(40):
        l1 = w[0] * stats.gamma.pdf(x, p1[0], loc=0, scale=p1[1])
        if med_family == "gamma":
            l2 = w[1] * stats.gamma.pdf(x, p2[0], loc=0, scale=p2[1])
        elif med_family == "weibull":
            l2 = w[1] * stats.weibull_min.pdf(x, p2[0], loc=0, scale=p2[1])
        else:
            l2 = w[1] * stats.lognorm.pdf(x, p2[0], loc=0, scale=p2[1])
        l3 = w[2] * stats.weibull_min.pdf(x, p3[0], loc=0, scale=p3[1])
        tot = l1 + l2 + l3 + 1e-300
        r1, r2, r3 = l1/tot, l2/tot, l3/tot
        w = np.array([r1.mean(), r2.mean(), r3.mean()])
        # Weighted MLE updates via scipy minimize
        def wfit_gamma(r):
            m = np.sum(r*x)/np.sum(r); v = np.sum(r*(x-m)**2)/np.sum(r)
            a0 = max(0.3, m*m/max(v, 1e-4))
            res = optimize.minimize(lambda t: -np.sum(r*stats.gamma.logpdf(x, np.exp(t[0]), loc=0, scale=np.exp(t[1]))),
                                    [math.log(a0), math.log(max(m/a0, 1e-3))], method="Nelder-Mead")
            return (float(np.exp(res.x[0])), float(np.exp(res.x[1])))
        def wfit_weib(r, k0, s0):
            res = optimize.minimize(lambda t: -np.sum(r*stats.weibull_min.logpdf(x, np.exp(t[0]), loc=0, scale=np.exp(t[1]))),
                                    [math.log(k0), math.log(s0)], method="Nelder-Mead")
            return (float(np.exp(res.x[0])), float(np.exp(res.x[1])))
        def wfit_ln(r):
            lx = np.log(x)
            mu = np.sum(r*lx)/np.sum(r)
            sd = math.sqrt(max(1e-4, np.sum(r*(lx-mu)**2)/np.sum(r)))
            return (sd, math.exp(mu))
        p1 = wfit_gamma(r1)
        if med_family == "gamma": p2 = wfit_gamma(r2)
        elif med_family == "weibull": p2 = wfit_weib(r2, p2[0], p2[1])
        else: p2 = wfit_ln(r2)
        p3 = wfit_weib(r3, p3[0], p3[1])
    # Final LL and global KS!
    def mix_cdf(z):
        c1 = stats.gamma.cdf(z, p1[0], loc=0, scale=p1[1])
        c2 = (stats.gamma.cdf(z, p2[0], loc=0, scale=p2[1]) if med_family=="gamma"
              else stats.weibull_min.cdf(z, p2[0], loc=0, scale=p2[1]) if med_family=="weibull"
              else stats.lognorm.cdf(z, p2[0], loc=0, scale=p2[1]))
        c3 = stats.weibull_min.cdf(z, p3[0], loc=0, scale=p3[1])
        return w[0]*c1 + w[1]*c2 + w[2]*c3
    l1 = w[0]*stats.gamma.pdf(x, p1[0], loc=0, scale=p1[1])
    l2 = w[1]*(stats.gamma.pdf(x, p2[0], loc=0, scale=p2[1]) if med_family=="gamma"
               else stats.weibull_min.pdf(x, p2[0], loc=0, scale=p2[1]) if med_family=="weibull"
               else stats.lognorm.pdf(x, p2[0], loc=0, scale=p2[1]))
    l3 = w[2]*stats.weibull_min.pdf(x, p3[0], loc=0, scale=p3[1])
    ll = float(np.sum(np.log(l1 + l2 + l3 + 1e-300)))
    ksd, ksp = stats.kstest(x, mix_cdf)
    return w, p1, p2, p3, ll, ksd, ksp

log("\n4E. Joint 3-Component Mixture MLE across ALL {:,} Banks (NO 100s cutoff!):".format(nb))
best_mix = None
for mf in ["gamma", "weibull", "lognorm"]:
    w, p1, p2, p3, ll, ksd, ksp = fit_3comp_em(x_pos, mf)
    log(f"  Medium={mf:8s}: weights=[{100*w[0]:.2f}%, {100*w[1]:.2f}%, {100*w[2]:.2f}%] | Inst Gamma({p1[0]:.2f}, sc={p1[1]:.3f}, mean={p1[0]*p1[1]:.2f}s) | Med ({p2[0]:.3f}, {p2[1]:.3f}) | Slow Weib(k={p3[0]:.4f}, sc={p3[1]:.1f}s) | LL={ll:.1f} | Global KS={ksd:.4f} (p={ksp:.4g})")
    if best_mix is None or ll > best_mix[5]:
        best_mix = (mf, w, p1, p2, p3, ll, ksd, ksp)

# Check correlation of the 3 speed tiers with bank size, bank tier, and Covered hub status!
con.execute("CREATE TEMP TABLE bank_delay_all (b VARCHAR, d_est DOUBLE, speed_tier VARCHAR)")
tier_rows = [(all_bks[i], float(d_est[i]), "Instant" if d_est[i]<4 else ("Medium" if d_est[i]<60 else "Slow")) for i in range(nb)]
con.executemany("INSERT INTO bank_delay_all VALUES (?, ?, ?)", tier_rows)

rows_4f = con.execute("""
WITH hub15 AS (SELECT a AS b FROM cov_edges WHERE is_cov GROUP BY 1 ORDER BY count(*) DESC LIMIT 15),
vol AS (SELECT h1 AS b, count(*) AS n_tx FROM p WHERE anom='NONE' GROUP BY 1)
SELECT bd.speed_tier, count(*) AS n_banks,
  round(100.0*count(*)/sum(count(*)) OVER (), 2) AS pct_banks,
  round(median(v.n_tx)) AS med_tx, round(avg(v.n_tx)) AS mean_tx,
  round(100.0*avg(bt.ht), 2) AS pct_high_tier_amt,
  sum((h.b IS NOT NULL)::int) AS n_top15_cov_hubs
FROM bank_delay_all bd
LEFT JOIN vol v USING(b)
LEFT JOIN bank_tier bt ON bt.ob = bd.b
LEFT JOIN hub15 h USING(b)
GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n4F. 3 Bank Speed Tiers vs Volume, Amount Tier, and Top-15 Covered Hubs:")
print_table(["speed_tier","n_banks","pct%","med_tx","mean_tx","hi_amt_tier%","top15_hubs"], rows_4f)

con.execute("DROP TABLE cov_edges; DROP TABLE bank_delay_all;")
log(f"[D-A4 finished in {time.time()-t_s:.1f}s]")

# ==============================================================================
# D-A5: STATION 7 CEO_SCAM LOW-TIER BANK ANOMALY DIAGNOSIS
# ==============================================================================
section("D-A5: STATION 7 CEO_SCAM LOW-TIER BANK ANOMALY DIAGNOSIS")
t_s = time.time()

# Inspect ALL 945 CEO_SCAM rows joined with sender bank_tier, country alpha, bank volume, and sender usual amount!
rows_5a = con.execute("""
SELECT bt.ht AS sender_bank_tier, count(*) AS n,
  round(median(p.USD_AMOUNT)) AS med_usd,
  round(quantile_cont(p.USD_AMOUNT, 0.25)) AS q25,
  round(quantile_cont(p.USD_AMOUNT, 0.75)) AS q75,
  round(quantile_cont(p.USD_AMOUNT, 0.90)) AS q90,
  round(avg(ln(p.USD_AMOUNT)), 4) AS mean_ln,
  round(stddev(ln(p.USD_AMOUNT)), 4) AS sd_ln,
  round(100.0*avg((p.USD_AMOUNT >= 2.5e6)::int), 2) AS pct_ge_2p5M,
  round(100.0*avg((p.USD_AMOUNT >= 1e6)::int), 2) AS pct_ge_1M,
  round(avg(bt.cc_base), 3) AS mean_cc_alpha
FROM p LEFT JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
WHERE p.anom='CEO_SCAM' AND p.USD_AMOUNT > 0
GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n5A. CEO_SCAM amount distribution by sender bank tier (0=low, 1=high, NULL=small country):")
print_table(["tier","n","med_usd","q25","q75","q90","mean_ln","sd_ln","ge2.5M%","ge1M%","cc_alpha"], rows_5a)

# Check WITHIN EACH MAJOR COUNTRY (US, GB, DE, FR, CH, CN, JP, SG, HK, IT, ES, NL)!
rows_5b = con.execute("""
SELECT p.o_cc, bt.ht AS tier, count(*) AS n,
  round(median(p.USD_AMOUNT)) AS med_usd,
  round(avg(ln(p.USD_AMOUNT)), 3) AS mean_ln,
  sum((p.USD_AMOUNT >= 2.5e6)::int) AS n_ge2p5M,
  round(100.0*avg((p.USD_AMOUNT >= 2.5e6)::int), 1) AS pct_ge2p5M
FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
WHERE p.anom='CEO_SCAM' AND p.o_cc IN ('US','GB','DE','FR','CH','CN','IT','ES','NL','CA','AU','SG')
GROUP BY 1,2 ORDER BY 1,2
""").fetchall()
log("\n5B. CEO_SCAM within-country breakdown by sender bank tier:")
print_table(["cc","tier","n","med_usd","mean_ln","n_ge2.5M","pct_ge2.5M%"], rows_5b, max_rows=30)

# Check WHICH BANKS / SENDER ACCOUNTS / MULE ACCOUNTS appear in the CEO >=$2.5M cluster!
rows_5c = con.execute("""
SELECT p.ORDERING_BIC8, p.o_cc, bt.ht AS tier, count(*) AS n_ceo_hi,
  round(median(p.USD_AMOUNT)) AS med_usd, count(DISTINCT p.ORDERING_ACCOUNT) AS dist_senders
FROM p LEFT JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
WHERE p.anom='CEO_SCAM' AND p.USD_AMOUNT >= 2.5e6
GROUP BY 1,2,3 ORDER BY 4 DESC LIMIT 20
""").fetchall()
log("\n5C. Top 20 ordering banks in CEO_SCAM >= $2.5M cluster (checking concentration vs uniform low-tier bias):")
print_table(["bic","cc","tier","n_hi","med_usd","dist_senders"], rows_5c)

# WAIT A SECOND! Check if bank_tier in CEO_SCAM is correlated with sender_volume (bank size) OR if CEO_SCAM normal baseline of those SAME banks was high-tier!
# Compare: for CEO_SCAM vs NORMAL Business payments (ORDERING_TYPE='B'), what % of PAYMENTS come from high-tier banks?!
rows_5d = con.execute("""
SELECT 'Normal B-sender payments' AS grp, count(*) AS n, round(100.0*avg(bt.ht), 2) AS pct_hi_tier, round(avg(ln(p.USD_AMOUNT)),3) AS mean_ln
FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8 WHERE p.anom='NONE' AND p.ORDERING_TYPE='B'
UNION ALL
SELECT 'CEO_SCAM ALL', count(*), round(100.0*avg(bt.ht), 2), round(avg(ln(p.USD_AMOUNT)),3)
FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8 WHERE p.anom='CEO_SCAM'
UNION ALL
SELECT 'CEO_SCAM < $10k', count(*), round(100.0*avg(bt.ht), 2), round(avg(ln(p.USD_AMOUNT)),3)
FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8 WHERE p.anom='CEO_SCAM' AND p.USD_AMOUNT < 1e4
UNION ALL
SELECT 'CEO_SCAM $10k-$500k', count(*), round(100.0*avg(bt.ht), 2), round(avg(ln(p.USD_AMOUNT)),3)
FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8 WHERE p.anom='CEO_SCAM' AND p.USD_AMOUNT BETWEEN 1e4 AND 5e5
UNION ALL
SELECT 'CEO_SCAM $500k-$2.5M', count(*), round(100.0*avg(bt.ht), 2), round(avg(ln(p.USD_AMOUNT)),3)
FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8 WHERE p.anom='CEO_SCAM' AND p.USD_AMOUNT BETWEEN 5e5 AND 2.5e6
UNION ALL
SELECT 'CEO_SCAM >= $2.5M', count(*), round(100.0*avg(bt.ht), 2), round(avg(ln(p.USD_AMOUNT)),3)
FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8 WHERE p.anom='CEO_SCAM' AND p.USD_AMOUNT >= 2.5e6
""").fetchall()
log("\n5D. High-tier bank share across CEO_SCAM amount bands vs Normal B-sender payments:")
print_table(["group","n","pct_hi_tier%","mean_ln"], rows_5d)

# ALSO CHECK: What is the correlation of ln(CEO_USD) with country alpha_cc AND bank tier AND sender usual amount AND sender bank volume?!
ceo_reg = con.execute("""
WITH bvol AS (SELECT ORDERING_BIC8 AS ob, count(*) AS n_b FROM p WHERE anom='NONE' GROUP BY 1),
bslow AS (SELECT h1 AS ob, (quantile_cont(TOTAL_DURATION,0.05)>100)::int AS is_slow FROM p WHERE anom='NONE' AND path_len=2 GROUP BY 1)
SELECT ln(p.USD_AMOUNT) AS y, bt.cc_base AS alpha, bt.ht, ln(bv.n_b) AS ln_bvol, coalesce(bs.is_slow,-1) AS slow,
  (p.BENEFICIARY_TYPE='B')::int AS is_Bb, p.o_cc, (p.USD_AMOUNT >= 2.5e6)::int AS is_hi
FROM p
JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
JOIN bvol bv ON bv.ob = p.ORDERING_BIC8
LEFT JOIN bslow bs ON bs.ob = p.ORDERING_BIC8
WHERE p.anom='CEO_SCAM' AND p.USD_AMOUNT > 0
""").fetchnumpy()
y_c = ceo_reg["y"]
for name, col in [("country_alpha", ceo_reg["alpha"]), ("bank_tier", ceo_reg["ht"]), ("ln_bank_vol", ceo_reg["ln_bvol"]), ("bank_slow", ceo_reg["slow"]), ("payee_is_B", ceo_reg["is_Bb"])]:
    v = col >= -0.5 if name == "bank_slow" else np.ones(len(y_c), dtype=bool)
    r, pv = stats.pearsonr(y_c[v], col[v])
    r_hi, pv_hi = stats.pearsonr(ceo_reg["is_hi"][v], col[v])
    log(f"  CEO corr with {name:14s}: r(ln_amt)={r:+.4f} (p={pv:.4g}) | r(>=2.5M)={r_hi:+.4f} (p={pv_hi:.4g})")

# CHECK IF HIGH-CLUSTER CEO_SCAM HAS A SPECIFIC RELATIONSHIP WITH BANK SPEED OR BANK SIZE OR WEEK OR FILE_ROW!
ceo_hi_extra = con.execute("""
WITH bvol AS (SELECT ORDERING_BIC8 AS ob, count(*) AS n_b FROM p WHERE anom='NONE' GROUP BY 1),
bslow AS (SELECT h1 AS ob, (quantile_cont(TOTAL_DURATION,0.05)>100)::int AS is_slow FROM p WHERE anom='NONE' AND path_len=2 GROUP BY 1)
SELECT (p.USD_AMOUNT >= 2.5e6)::int AS is_hi, count(*) AS n,
  round(avg(bt.ht), 3) AS hi_tier,
  round(avg(bs.is_slow), 3) AS slow_bank,
  round(median(bv.n_b)) AS med_bank_vol,
  round(avg(bt.cc_base), 3) AS mean_alpha,
  round(100.0*avg((p.TRANSACTION_TYPE_CODE='Direct')::int), 1) AS direct_pct,
  round(100.0*avg((p.ORDERING_ACCOUNT = p.BENEFICIARY_ACCOUNT)::int), 1) AS self_pct,
  round(avg(p.EPOCH_SECONDS)) AS mean_ep
FROM p
JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
JOIN bvol bv ON bv.ob = p.ORDERING_BIC8
LEFT JOIN bslow bs ON bs.ob = p.ORDERING_BIC8
WHERE p.anom='CEO_SCAM'
GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n5E. CEO_SCAM >= $2.5M vs < $2.5M full covariate comparison:")
print_table(["is_hi","n","hi_tier","slow_bk","med_bvol","mean_alpha","dir%","self%","mean_ep"], ceo_hi_extra)

# CHECK: In normal traffic, do high-tier banks have HIGHER or LOWER volume? (Could bank_tier be confounded by bank size in CEO_SCAM?!)
bt_vol = con.execute("""
WITH bvol AS (SELECT ORDERING_BIC8 AS ob, count(*) AS n_b, count(*) FILTER (WHERE ORDERING_TYPE='B') AS n_b_biz FROM p WHERE anom='NONE' GROUP BY 1)
SELECT bt.ht, count(*) AS n_banks, sum(bv.n_b) AS tot_tx, round(avg(bv.n_b),1) AS mean_tx, round(median(bv.n_b)) AS med_tx,
  sum(bv.n_b_biz) AS biz_tx
FROM bank_tier bt JOIN bvol bv USING(ob) GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n5F. Normal bank volume by bank_tier (checking whether low-tier banks differ in volume):")
print_table(["tier","n_banks","tot_tx","mean_tx","med_tx","biz_tx"], bt_vol)

# CHECK: How are CEO_SCAM amounts distributed when normalized by country_alpha? Or is the ~$5.5M cluster FIXED in USD regardless of country/bank?!
ceo_5g = con.execute("""
SELECT
  CASE WHEN bt.cc_base < 5.0 THEN '1_low_alpha(<5)' WHEN bt.cc_base < 6.0 THEN '2_mid_alpha(5-6)' ELSE '3_high_alpha(>=6)' END AS wealth_band,
  count(*) AS n,
  round(median(p.USD_AMOUNT)) AS med_usd,
  round(100.0*avg((p.USD_AMOUNT >= 2.5e6)::int), 1) AS pct_ge2p5M,
  round(median(p.USD_AMOUNT) FILTER (WHERE p.USD_AMOUNT >= 2.5e6)) AS med_hi_cluster
FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
WHERE p.anom='CEO_SCAM' GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n5G. CEO_SCAM by sender country wealth (alpha_cc):")
print_table(["wealth_band","n","med_usd","pct_ge2.5M%","med_hi_cluster"], ceo_5g)

# CHECK THE EXACT REMAINING MYSTERY: Look at the 110 CEO >= $2.5M rows' sender banks — how many distinct banks vs repeated banks? And check if CEO_SCAM's OWN huge amount biased our bank_tier classification? NO, bank_tier used anom='NONE' ONLY!
# Wait: check whether CEO_SCAM >= $2.5M happens on SPECIFIC days, weeks, or FILE_ROW ranges!
ceo_5h = con.execute(f"""
SELECT (USD_AMOUNT >= 2.5e6)::int AS is_hi, count(*) AS n,
  round(min(FILE_ROW)/1e6, 3) AS min_frM, round(median(FILE_ROW)/1e6, 3) AS med_frM, round(max(FILE_ROW)/1e6, 3) AS max_frM,
  count(DISTINCT ORDERING_BIC8) AS dist_bics, count(DISTINCT ORDERING_ACCOUNT) AS dist_senders
FROM '{PARQ_ORD}' WHERE ANOMALY_TYPE='CEO_SCAM' GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n5H. CEO_SCAM >= $2.5M file position & bank/sender uniqueness:")
print_table(["is_hi","n","min_frM","med_frM","max_frM","dist_bics","dist_senders"], ceo_5h)

# Check if the low-tier excess in CEO >= $2.5M holds on BOTH Apr-Jun AND Jul holdout!
ceo_5i = con.execute("""
SELECT (extract('month' FROM p.ts) = 7)::int AS is_jul, (p.USD_AMOUNT >= 2.5e6)::int AS is_hi,
  count(*) AS n, round(100.0*avg(bt.ht), 1) AS pct_hi_tier
FROM p JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
WHERE p.anom='CEO_SCAM' GROUP BY 1,2 ORDER BY 1,2
""").fetchall()
log("  CEO_SCAM high-tier% by Apr-Jun vs Jul holdout:")
print_table(["is_jul","is_hi","n","pct_hi_tier%"], ceo_5i)

log(f"[D-A5 finished in {time.time()-t_s:.1f}s]")

# ==============================================================================
# D-A6: EXACT EMPIRICAL REFERENCE TABLES FOR THE 1M SYNTHETIC CAKE ENGINE
# ==============================================================================
section("D-A6: EXACT EMPIRICAL REFERENCE PARAMETERS FOR 1M SYNTHETIC CAKE ENGINE")
t_s = time.time()

# 6A: Exact party-pair probabilities (all normal rows)
pp_rows = con.execute("""
SELECT ORDERING_TYPE, BENEFICIARY_TYPE, count(*) AS n, round(count(*)*1.0/sum(count(*)) OVER (), 6) AS prob
FROM p WHERE anom='NONE' GROUP BY 1,2 ORDER BY 1,2
""").fetchall()
log("\n6A. Exact Party-Pair Probabilities (anom='NONE'):")
print_table(["O_type","B_type","n","prob"], pp_rows)

# 6B: Exact anomaly counts & rates (all 10M rows)
an_rows = con.execute("""
SELECT anom, count(*) AS n, round(1e6*count(*)/10000000.0, 2) AS per_1M
FROM p GROUP BY 1 ORDER BY 2 DESC
""").fetchall()
log("\n6B. Exact Anomaly Counts & Rates per 1,000,000 rows:")
print_table(["anom","n_10M","per_1M"], an_rows)

# 6C: Exact Romance sequence parameters (inter-payment time gap & log-residual SD around 1.5x line!)
rom_rows = con.execute(f"""
SELECT FILE_ROW, EPOCH_SECONDS, ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT
FROM '{PARQ_ORD}' WHERE ANOMALY_TYPE='ROMANCE_SCAM' ORDER BY FILE_ROW
""").fetchall()
r_blocks = []
cur = [rom_rows[0]]
for r in rom_rows[1:]:
    if r[0] == cur[-1][0] + 1 and r[2] == cur[-1][2]:
        cur.append(r)
    else:
        r_blocks.append(cur); cur = [r]
r_blocks.append(cur)
r_lens = [len(b) for b in r_blocks]
r_dt = []; r_res = []; r_starts = []
for b in r_blocks:
    ts = [x[1] for x in b]; amts = [x[4] for x in b]
    r_starts.append(math.log(amts[0]))
    for i in range(1, len(ts)):
        r_dt.append(ts[i] - ts[i-1])
    # Fit anchored line: ln(amt_k) = a0 + k * ln(1.5) + e_k
    ks = np.arange(len(amts))
    ln_a = np.log(amts)
    a0 = np.mean(ln_a - ks * math.log(1.5))
    r_res.extend(list(ln_a - (a0 + ks * math.log(1.5))))
r_dt = np.array(r_dt); r_res = np.array(r_res); r_starts = np.array(r_starts)
log(f"\n6C. Exact ROMANCE_SCAM generative parameters ({len(r_blocks)} blocks, {len(rom_rows)} rows):")
log(f"  Lengths count: { {k: r_lens.count(k) for k in sorted(set(r_lens))} }")
log(f"  Start ln(USD_AMOUNT): mean={r_starts.mean():.4f} (med=${math.exp(np.median(r_starts)):,.1f}), sd={r_starts.std():.4f}")
log(f"  Anchored-line residual e_k (around a0 + k*ln(1.5)): sd={r_res.std():.4f} (dof-adjusted ~{r_res.std()*math.sqrt(len(r_res)/(len(r_res)-len(r_blocks))):.4f})")
log(f"  Inter-payment dt (sec, n={len(r_dt)}): min={r_dt.min()}, p10={np.percentile(r_dt,10):.1f}, med={np.median(r_dt):.1f}, mean={r_dt.mean():.1f}, p90={np.percentile(r_dt,90):.1f}, max={r_dt.max()}")
log(f"  File-row span: [{min(r[0] for r in rom_rows):,}, {max(r[0] for r in rom_rows):,}] ({100*max(r[0] for r in rom_rows)/1e7:.3f}% of file)")

# 6D: Exact top-35 country parameters (share of normal tx, home_ccy, alpha_cc, inferred Jan UTC offset)
top35_cc = con.execute("""
WITH tx AS (SELECT o_cc AS cc, count(*) AS n FROM p WHERE anom='NONE' GROUP BY 1),
tot AS (SELECT sum(n) AS tn FROM tx)
SELECT tx.cc, tx.n, round(tx.n*1.0/tot.tn, 6) AS share, hc.hc, round(cm.c0, 4) AS alpha_low_cc
FROM tx, tot
LEFT JOIN home_ccy hc ON hc.cc = tx.cc
LEFT JOIN cc_mid cm ON cm.cc = tx.cc
ORDER BY tx.n DESC LIMIT 35
""").fetchall()
log("\n6D. Top 35 Ordering Countries (share, home_ccy, alpha_low_cc):")
print_table(["cc","n_tx","share","home_ccy","alpha_low"], top35_cc, max_rows=35)
log(f"  Top 35 countries cumulative traffic share: {100*sum(r[2] for r in top35_cc):.2f}%")

# 6E: Exact 6 x 24-hour discrete local-time PMFs (normalized to sum=1.000000) for unified_rules.json!
con.execute("CREATE TEMP TABLE tz_clean (cc VARCHAR, off_m INT)")
con.executemany("INSERT INTO tz_clean VALUES (?, ?)", [
    ('GB',0),('IE',0),('PT',0),
    ('DE',60),('FR',60),('IT',60),('ES',60),('NL',60),('BE',60),('CH',60),('AT',60),('SE',60),('NO',60),('DK',60),('PL',60),('CZ',60),
    ('FI',120),('GR',120),('RO',120),('ZA',120),
    ('SA',180),('TR',180),('AE',240),('IN',330),
    ('SG',480),('HK',480),('CN',480),('MY',480),('TW',480),('PH',480),
    ('JP',540),('KR',540),('AU',660),
])
pmf_rows = con.execute("""
WITH x AS (
  SELECT
    CASE WHEN extract('isodow' FROM make_timestamp((p.EPOCH_SECONDS + t.off_m*60)*1000000)) <= 5 THEN 'WD'
         WHEN extract('isodow' FROM make_timestamp((p.EPOCH_SECONDS + t.off_m*60)*1000000)) = 6 THEN 'SAT'
         ELSE 'SUN' END AS dtype,
    p.ORDERING_TYPE AS ot,
    CAST(extract('hour' FROM make_timestamp((p.EPOCH_SECONDS + t.off_m*60)*1000000)) AS INT) AS hr
  FROM p JOIN tz_clean t ON t.cc = p.h1_cc
  WHERE p.anom='NONE'
),
g AS (SELECT dtype, ot, hr, count(*) AS n FROM x GROUP BY 1,2,3)
SELECT dtype, ot, hr, round(n*1.0 / sum(n) OVER (PARTITION BY dtype, ot), 6) AS prob
FROM g ORDER BY 1,2,3
""").fetchall()
pmf_dict = defaultdict(lambda: [0.0]*24)
for dt, ot, hr, pr in pmf_rows:
    pmf_dict[f"{dt}_{ot}"][hr] = float(pr)
log("\n6E. Exact 24-hour discrete local-time PMFs (33 unambiguous countries incl. IN+5.5 & AU+11):")
for k in ["WD_B","WD_C","SAT_B","SAT_C","SUN_B","SUN_C"]:
    log(f"  {k}: {[round(v, 5) for v in pmf_dict[k]]}")

# 6F: Exact Start/End swap rates & path_len + gap counts across all 10M normal rows!
sw_rows = con.execute("""
SELECT
  round(100.0*avg((h1 <> ORDERING_BIC8)::int), 4) AS start_swap_pct,
  round(100.0*avg((hl <> BENEFICIARY_BIC8)::int), 4) AS end_swap_pct,
  round(100.0*avg((h1 <> ORDERING_BIC8 AND hl <> BENEFICIARY_BIC8)::int), 4) AS both_swap_pct,
  round(100.0*avg((TRANSACTION_TYPE_CODE='Direct')::int), 4) AS direct_pct,
  round(100.0*avg((TRANSACTION_TYPE_CODE='Indirect')::int), 4) AS indirect_pct,
  round(100.0*avg((TRANSACTION_TYPE_CODE='Covered')::int), 4) AS covered_pct,
  round(100.0*avg(has_gap::int), 4) AS has_gap_pct
FROM p WHERE anom='NONE'
""").fetchall()
log("\n6F. Exact Swap & Route Type Shares (all normal rows):")
print_table(["start_sw%","end_sw%","both_sw%","direct%","indirect%","covered%","has_gap%"], sw_rows)

# Export compact machine-readable empirical pack to scratch json inside out/ (optional helper) — wait: rules say we only write analyst_*.py, out/analyst_*.txt, and unified_rules.json! So we do NOT write any extra files outside those exact paths!
log(f"\n[D-A6 finished in {time.time()-t_s:.1f}s]")
log(f"TOTAL RUNTIME: {time.time()-t0_all:.1f}s")
_fh.close()
