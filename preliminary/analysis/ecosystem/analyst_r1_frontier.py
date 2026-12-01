"""
ANALYST AGENT — ROUND 1 FRONTIER INVESTIGATION
Full 10,000,000-row reverse-engineering of the 10 highest-value open/partial questions.
Outputs saved to: analysis/ecosystem/out/analyst_r1_frontier.txt
"""
import os
import sys
import math
import time
import warnings
import duckdb
import numpy as np
from scipy import stats, optimize
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.metrics import roc_auc_score, log_loss
from sklearn.mixture import GaussianMixture

warnings.filterwarnings("ignore")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PARQ = os.path.join(ROOT, "data", "payments.parquet").replace("\\", "/")
PARQ_ORD = os.path.join(ROOT, "data", "payments_ordered.parquet").replace("\\", "/")
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_FILE = os.path.join(OUT_DIR, "analyst_r1_frontier.txt")

_out_fh = open(OUT_FILE, "w", encoding="utf-8")

def log(msg=""):
    print(msg, flush=True)
    _out_fh.write(msg + "\n")
    _out_fh.flush()

def section(title):
    bar = "=" * 80
    log(f"\n{bar}\n{title}\n{bar}")

def print_table(headers, rows, max_rows=60):
    log(" | ".join(str(h) for h in headers))
    log("-" * min(110, sum(len(str(h)) for h in headers) + 3 * len(headers)))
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

t0_global = time.time()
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
  split_part(BIC8_PATH, ';', 1) AS first_hop,
  substr(split_part(BIC8_PATH, ';', 1), 5, 2) AS first_cc
FROM '{PARQ}'
""")

con.execute(f"""
CREATE OR REPLACE VIEW po AS
SELECT *,
  make_timestamp(EPOCH_SECONDS*1000000) AS ts,
  substr(ORDERING_BIC8,5,2)     AS o_cc,
  substr(BENEFICIARY_BIC8,5,2)  AS b_cc,
  len(BIC8_PATH) - len(replace(BIC8_PATH,';','')) + 1 AS path_len,
  BIC8_PATH LIKE '%...%'        AS has_gap,
  coalesce(ANOMALY_TYPE,'NONE') AS anom
FROM '{PARQ_ORD}'
""")

log(f"ANALYST R1 FRONTIER RUN — Started at {time.strftime('%Y-%m-%d %H:%M:%S')}")
n_total = con.execute("SELECT count(*) FROM p").fetchone()[0]
log(f"Total rows in payments.parquet: {n_total:,}")

# Helper table: Country -> Home Currency (modal currency when country is first_hop)
con.execute("""
CREATE TEMP TABLE home_ccy AS
SELECT cc, arg_max(CURRENCY_CODE, n) AS hc, max(n)*1.0/sum(n) AS purity, sum(n) AS n_tx
FROM (SELECT first_cc AS cc, CURRENCY_CODE, count(*) AS n FROM p WHERE anom='NONE' GROUP BY 1,2)
GROUP BY 1
""")
hc_rows = con.execute("SELECT count(*), min(purity), median(purity), count(DISTINCT hc) FROM home_ccy").fetchone()
log(f"Home currency mapping: {hc_rows[0]} countries -> {hc_rows[3]} distinct home currencies (min purity={hc_rows[1]:.4f}, median={hc_rows[2]:.4f})")

# ==============================================================================
# SECTION 1 & 2: CAUSAL DIRECTION OF CURRENCY JURISDICTION & EXACT CURRENCY FORMULA
# ==============================================================================
section("SECTION 1: CAUSAL DIRECTION OF CURRENCY JURISDICTION (Hyp A vs Hyp B)")
t_s = time.time()

# Build clean multi-hop table (no gaps, no swaps, normal)
# Extract hops array and their home currencies in DuckDB
con.execute("""
CREATE TEMP TABLE route_ccy AS
SELECT
  path_len,
  has_gap,
  CURRENCY_CODE AS ccy,
  split_part(BIC8_PATH, ';', 1) AS h1,
  CASE WHEN path_len>=2 THEN split_part(BIC8_PATH, ';', path_len) END AS h_last,
  h1_map.hc AS c1,
  h2_map.hc AS c2,
  h3_map.hc AS c3,
  h4_map.hc AS c4,
  h5_map.hc AS c5,
  hl_map.hc AS c_last,
  substr(split_part(BIC8_PATH, ';', 1), 5, 2) AS cc1,
  substr(split_part(BIC8_PATH, ';', path_len), 5, 2) AS cc_last,
  CASE WHEN path_len>=3 THEN substr(split_part(BIC8_PATH, ';', 2), 5, 2) END AS cc2,
  CASE WHEN path_len>=4 THEN substr(split_part(BIC8_PATH, ';', 3), 5, 2) END AS cc3,
  CASE WHEN path_len>=5 THEN substr(split_part(BIC8_PATH, ';', 4), 5, 2) END AS cc4
FROM p
LEFT JOIN home_ccy h1_map ON h1_map.cc = substr(split_part(BIC8_PATH, ';', 1), 5, 2)
LEFT JOIN home_ccy h2_map ON h2_map.cc = CASE WHEN path_len>=2 THEN substr(split_part(BIC8_PATH, ';', 2), 5, 2) END
LEFT JOIN home_ccy h3_map ON h3_map.cc = CASE WHEN path_len>=3 THEN substr(split_part(BIC8_PATH, ';', 3), 5, 2) END
LEFT JOIN home_ccy h4_map ON h4_map.cc = CASE WHEN path_len>=4 THEN substr(split_part(BIC8_PATH, ';', 4), 5, 2) END
LEFT JOIN home_ccy h5_map ON h5_map.cc = CASE WHEN path_len>=5 THEN substr(split_part(BIC8_PATH, ';', 5), 5, 2) END
LEFT JOIN home_ccy hl_map ON hl_map.cc = substr(split_part(BIC8_PATH, ';', path_len), 5, 2)
WHERE anom='NONE' AND path_len BETWEEN 2 AND 5
""")

# 1A: Overall intermediary bank currency-zone share vs non-US / non-EU endpoint routes
rows = con.execute("""
WITH mid AS (
  SELECT ccy, c1, c_last, path_len,
    (path_len=3 AND c2='USD') OR (path_len=4 AND (c2='USD' OR c3='USD')) OR (path_len=5 AND (c2='USD' OR c3='USD' OR c4='USD')) AS has_us_mid,
    (path_len=3 AND c2='EUR') OR (path_len=4 AND (c2='EUR' OR c3='EUR')) OR (path_len=5 AND (c2='EUR' OR c3='EUR' OR c4='EUR')) AS has_eu_mid
  FROM route_ccy WHERE NOT has_gap AND path_len>=3
)
SELECT
  'USD (neither endpoint USD)' AS test,
  count(*) AS n_total,
  sum((has_us_mid)::int) AS n_with_mid,
  round(100.0*avg((has_us_mid)::int), 3) AS pct_has_mid_overall,
  round(100.0*avg((has_us_mid)::int) FILTER (WHERE ccy='USD'), 3) AS pct_has_mid_given_ccy,
  round(100.0*avg((has_us_mid)::int) FILTER (WHERE ccy<>'USD'), 3) AS pct_has_mid_given_other_ccy,
  round(100.0*avg((ccy='USD')::int) FILTER (WHERE has_us_mid), 3) AS pct_ccy_given_has_mid,
  round(100.0*avg((ccy='USD')::int) FILTER (WHERE NOT has_us_mid), 3) AS pct_ccy_given_no_mid
FROM mid WHERE c1<>'USD' AND c_last<>'USD'
UNION ALL
SELECT
  'EUR (neither endpoint EUR)' AS test,
  count(*),
  sum((has_eu_mid)::int),
  round(100.0*avg((has_eu_mid)::int), 3),
  round(100.0*avg((has_eu_mid)::int) FILTER (WHERE ccy='EUR'), 3),
  round(100.0*avg((has_eu_mid)::int) FILTER (WHERE ccy<>'EUR'), 3),
  round(100.0*avg((ccy='EUR')::int) FILTER (WHERE has_eu_mid), 3),
  round(100.0*avg((ccy='EUR')::int) FILTER (WHERE NOT has_eu_mid), 3)
FROM mid WHERE c1<>'EUR' AND c_last<>'EUR'
""").fetchall()
log("\n1A. USD & EUR causal symmetry check (non-gap, path_len 3-5, neither endpoint in zone):")
print_table(["test","n_total","n_with_mid","P(mid)%","P(mid|ccy)%","P(mid|!ccy)%","P(ccy|mid)%","P(ccy|!mid)%"], rows)

# 1B: UNIVERSAL TEST ACROSS TOP 15 CURRENCIES (THE KILLER CAUSAL DISCRIMINATOR)
# If Hyp B (route picked first, then middle bank imposes its currency) is true,
# THEN EVEN MINOR NON-CLEARING CURRENCIES (CHF, JPY, CAD, AUD, SEK, SGD, CNY, HKD, INR, PLN)
# will show massive P(X mid | ccy=X) AND similar P(ccy=X | X mid)!!
top_ccys = [r[0] for r in con.execute("""
SELECT hc FROM home_ccy GROUP BY 1 ORDER BY sum(n_tx) DESC LIMIT 15
""").fetchall()]
log("\n1B. Universal Middle-Bank Imposition Test across Top 15 Currencies (path_len=3, no gap, c1!=X, c3!=X):")
res_1b = []
for X in top_ccys:
    r = con.execute(f"""
    SELECT
      '{X}' AS ccy_X,
      count(*) AS n_elig,
      count(*) FILTER (WHERE c2='{X}') AS n_X_mid,
      count(*) FILTER (WHERE ccy='{X}') AS n_ccy_X,
      round(100.0*avg((c2='{X}')::int), 3) AS p_mid_all,
      round(100.0*avg((c2='{X}')::int) FILTER (WHERE ccy='{X}'), 3) AS p_mid_given_X,
      round(100.0*avg((c2='{X}')::int) FILTER (WHERE ccy<>'{X}'), 3) AS p_mid_given_notX,
      round(100.0*avg((ccy='{X}')::int) FILTER (WHERE c2='{X}'), 3) AS p_X_given_mid,
      round(100.0*avg((ccy='{X}')::int) FILTER (WHERE c2<>'{X}'), 4) AS p_X_given_nomid
    FROM route_ccy
    WHERE NOT has_gap AND path_len=3 AND c1<>'{X}' AND c3<>'{X}'
    """).fetchone()
    res_1b.append(r)
print_table(["X","n_elig","n_X_mid","n_ccy_X","P(mid)%","P(mid|X)%","P(mid|!X)%","P(X|mid)%","P(X|!mid)%"], res_1b)

# 1C: Check US/EUR intermediary bank share vs overall bank-size share (are US middle banks over-represented on ALL payments vs only USD?)
# Also check path_len distribution when ccy=USD (neither endpoint USD) vs ccy=c1!
rows_1c = con.execute("""
SELECT
  path_len,
  count(*) AS n_all,
  round(100.0*count(*)/sum(count(*)) OVER (), 3) AS pct_all,
  count(*) FILTER (WHERE ccy='USD') AS n_usd,
  round(100.0*count(*) FILTER (WHERE ccy='USD') / NULLIF(sum(count(*) FILTER (WHERE ccy='USD')) OVER (), 0), 3) AS pct_usd,
  count(*) FILTER (WHERE ccy='EUR') AS n_eur,
  round(100.0*count(*) FILTER (WHERE ccy='EUR') / NULLIF(sum(count(*) FILTER (WHERE ccy='EUR')) OVER (), 0), 3) AS pct_eur,
  count(*) FILTER (WHERE ccy=c1) AS n_c1,
  round(100.0*count(*) FILTER (WHERE ccy=c1) / NULLIF(sum(count(*) FILTER (WHERE ccy=c1)) OVER (), 0), 3) AS pct_c1,
  round(100.0*avg((ccy=c1)::int), 3) AS p_ccy_eq_c1,
  round(100.0*avg((ccy='USD')::int), 3) AS p_ccy_usd
FROM route_ccy
WHERE NOT has_gap AND c1 NOT IN ('USD','EUR') AND c_last NOT IN ('USD','EUR')
GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n1C. Path length distribution for non-USD/non-EUR endpoint pairs (no gap) — testing if longer routes dilute c1 & boost USD/EUR:")
print_table(["path_len","n_all","pct_all","n_usd","pct_usd","n_eur","pct_eur","n_c1","pct_c1","P(ccy=c1)%","P(ccy=USD)%"], rows_1c)

# 1D: Compare US middle-bank share on non-US endpoints against overall US share as middle bank AND as ordering/beneficiary bank
rows_1d = con.execute("""
SELECT 'middle_bank_on_nonUS_endpoints (all ccy)' AS scope,
  round(100.0*avg((c2='USD')::int), 3) AS us_share_pct, count(*) AS n
FROM route_ccy WHERE NOT has_gap AND path_len=3 AND c1<>'USD' AND c3<>'USD'
UNION ALL
SELECT 'middle_bank_on_nonUS_endpoints (non-USD ccy)',
  round(100.0*avg((c2='USD')::int), 3), count(*)
FROM route_ccy WHERE NOT has_gap AND path_len=3 AND c1<>'USD' AND c3<>'USD' AND ccy<>'USD'
UNION ALL
SELECT 'middle_bank_overall (all path_len=3)',
  round(100.0*avg((c2='USD')::int), 3), count(*)
FROM route_ccy WHERE NOT has_gap AND path_len=3
UNION ALL
SELECT 'ordering_bank_overall (all normal)',
  round(100.0*avg((c1='USD')::int), 3), count(*)
FROM route_ccy
UNION ALL
SELECT 'beneficiary_bank_overall (all normal)',
  round(100.0*avg((c_last='USD')::int), 3), count(*)
FROM route_ccy
""").fetchall()
log("\n1D. US share as middle bank vs ordering/beneficiary bank:")
print_table(["scope","us_share_pct","n"], rows_1d)

# 1E: Check P(ccy NOT in visible hops) for has_gap=True vs has_gap=False on 2-visible-hop vs 3-visible-hop routes!
rows_1e = con.execute("""
WITH v AS (
  SELECT
    has_gap,
    path_len,
    -- visible hops count
    path_len - (len(BIC8_PATH) - len(replace(BIC8_PATH, '...', ''))) / 3 AS vis_hops,
    CURRENCY_CODE AS ccy,
    h1.hc AS c1,
    hl.hc AS cl,
    h2.hc AS c2,
    h3.hc AS c3
  FROM p
  LEFT JOIN home_ccy h1 ON h1.cc = substr(split_part(BIC8_PATH,';',1),5,2)
  LEFT JOIN home_ccy hl ON hl.cc = substr(split_part(BIC8_PATH,';',path_len),5,2)
  LEFT JOIN home_ccy h2 ON h2.cc = CASE WHEN path_len>=3 AND split_part(BIC8_PATH,';',2)<>'...' THEN substr(split_part(BIC8_PATH,';',2),5,2) END
  LEFT JOIN home_ccy h3 ON h3.cc = CASE WHEN path_len>=4 AND split_part(BIC8_PATH,';',3)<>'...' THEN substr(split_part(BIC8_PATH,';',3),5,2) END
  WHERE anom='NONE' AND path_len BETWEEN 2 AND 4
)
SELECT
  vis_hops, has_gap, path_len, count(*) AS n,
  round(100.0*avg((ccy=c1)::int), 3) AS pct_c1,
  round(100.0*avg((ccy=cl AND ccy<>c1)::int), 3) AS pct_cl_only,
  round(100.0*avg((ccy NOT IN (c1, cl) AND (c2 IS NULL OR ccy<>c2) AND (c3 IS NULL OR ccy<>c3))::int), 3) AS pct_outside_visible
FROM v
WHERE vis_hops IN (2, 3) AND c1<>cl
GROUP BY 1,2,3 ORDER BY 1,2,3
""").fetchall()
log("\n1E. Does a hidden bank ('...') also impose its currency? (Comparing vis_hops=2 with/without gap, c1!=cl):")
print_table(["vis_hops","has_gap","path_len","n","pct_c1","pct_cl_only","pct_outside_visible"], rows_1e)

# ==============================================================================
# SECTION 2: EXACT CURRENCY SELECTION FORMULA (Station 5)
# ==============================================================================
section("SECTION 2: EXACT CURRENCY SELECTION FORMULA (Station 5)")

# 2A: All-distinct-currency routes (no ambiguity about which hop owns the currency!)
rows_2a = con.execute("""
SELECT 2 AS k, count(*) AS n,
  round(100.0*avg((ccy=c1)::int), 4) AS p_h1,
  NULL AS p_h2, NULL AS p_h3, NULL AS p_h4,
  round(100.0*avg((ccy=c2)::int), 4) AS p_last,
  round(100.0*avg((ccy NOT IN (c1,c2))::int), 4) AS p_ext,
  round(100.0*avg((ccy NOT IN (c1,c2) AND ccy='USD')::int), 4) AS p_ext_usd,
  round(100.0*avg((ccy NOT IN (c1,c2) AND ccy='EUR')::int), 4) AS p_ext_eur
FROM route_ccy WHERE NOT has_gap AND path_len=2 AND c1<>c2
UNION ALL
SELECT 3, count(*),
  round(100.0*avg((ccy=c1)::int), 4),
  round(100.0*avg((ccy=c2)::int), 4),
  NULL, NULL,
  round(100.0*avg((ccy=c3)::int), 4),
  round(100.0*avg((ccy NOT IN (c1,c2,c3))::int), 4),
  round(100.0*avg((ccy NOT IN (c1,c2,c3) AND ccy='USD')::int), 4),
  round(100.0*avg((ccy NOT IN (c1,c2,c3) AND ccy='EUR')::int), 4)
FROM route_ccy WHERE NOT has_gap AND path_len=3 AND c1<>c2 AND c1<>c3 AND c2<>c3
UNION ALL
SELECT 4, count(*),
  round(100.0*avg((ccy=c1)::int), 4),
  round(100.0*avg((ccy=c2)::int), 4),
  round(100.0*avg((ccy=c3)::int), 4),
  NULL,
  round(100.0*avg((ccy=c4)::int), 4),
  round(100.0*avg((ccy NOT IN (c1,c2,c3,c4))::int), 4),
  round(100.0*avg((ccy NOT IN (c1,c2,c3,c4) AND ccy='USD')::int), 4),
  round(100.0*avg((ccy NOT IN (c1,c2,c3,c4) AND ccy='EUR')::int), 4)
FROM route_ccy WHERE NOT has_gap AND path_len=4 AND c1<>c2 AND c1<>c3 AND c1<>c4 AND c2<>c3 AND c2<>c4 AND c3<>c4
UNION ALL
SELECT 5, count(*),
  round(100.0*avg((ccy=c1)::int), 4),
  round(100.0*avg((ccy=c2)::int), 4),
  round(100.0*avg((ccy=c3)::int), 4),
  round(100.0*avg((ccy=c4)::int), 4),
  round(100.0*avg((ccy=c5)::int), 4),
  round(100.0*avg((ccy NOT IN (c1,c2,c3,c4,c5))::int), 4),
  round(100.0*avg((ccy NOT IN (c1,c2,c3,c4,c5) AND ccy='USD')::int), 4),
  round(100.0*avg((ccy NOT IN (c1,c2,c3,c4,c5) AND ccy='EUR')::int), 4)
FROM route_ccy WHERE NOT has_gap AND path_len=5
  AND c1<>c2 AND c1<>c3 AND c1<>c4 AND c1<>c5 AND c2<>c3 AND c2<>c4 AND c2<>c5 AND c3<>c4 AND c3<>c5 AND c4<>c5
""").fetchall()
log("\n2A. Exact currency share by hop position on all-distinct-currency routes (no gap):")
print_table(["k","n","p_h1%","p_h2%","p_h3%","p_h4%","p_last%","p_ext%","p_ext_USD%","p_ext_EUR%"], rows_2a)

# 2B: External currency breakdown on k=2 (c1 != c2, ccy not in {c1, c2})
rows_2b = con.execute("""
SELECT ccy, count(*) AS n, round(100.0*count(*)/sum(count(*)) OVER (), 3) AS pct
FROM route_ccy
WHERE NOT has_gap AND path_len=2 AND c1<>c2 AND ccy NOT IN (c1, c2)
GROUP BY 1 ORDER BY 2 DESC LIMIT 15
""").fetchall()
log("\n2B. External (off-route) currencies on Direct (k=2, c1!=c2) routes:")
print_table(["ccy","n","pct_of_ext%"], rows_2b)

# 2C: Does c1=c2 (same currency zone direct) still have external vehicle currency at the same rate?
rows_2c = con.execute("""
SELECT (c1=c2) AS same_zone, count(*) AS n,
  round(100.0*avg((ccy=c1)::int), 4) AS pct_c1,
  round(100.0*avg((ccy=c2 AND ccy<>c1)::int), 4) AS pct_c2_only,
  round(100.0*avg((ccy NOT IN (c1,c2))::int), 4) AS pct_ext,
  round(100.0*avg((ccy='USD' AND c1<>'USD' AND c2<>'USD')::int), 4) AS pct_ext_usd
FROM route_ccy WHERE NOT has_gap AND path_len=2 GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n2C. Direct (k=2) same-zone vs cross-zone currency shares:")
print_table(["same_zone","n","pct_c1%","pct_c2_only%","pct_ext%","pct_ext_USD%"], rows_2c)

# 2D: On Direct (k=2, c1!=c2), how does P(ccy=c2) depend on WHICH currency c1 and c2 are?
rows_2d = con.execute("""
SELECT c2 AS last_ccy, count(*) AS n,
  round(100.0*avg((ccy=c1)::int), 3) AS pct_c1,
  round(100.0*avg((ccy=c2)::int), 3) AS pct_c2,
  round(100.0*avg((ccy NOT IN (c1,c2))::int), 3) AS pct_ext
FROM route_ccy
WHERE NOT has_gap AND path_len=2 AND c1<>c2
GROUP BY 1 HAVING count(*)>=50000 ORDER BY 4 DESC LIMIT 15
""").fetchall()
log("\n2D. Direct (k=2, c1!=c2): P(ccy=c2) by beneficiary currency c2 (testing currency strength):")
print_table(["c2","n","pct_c1%","pct_c2%","pct_ext%"], rows_2d)

rows_2e = con.execute("""
SELECT c1 AS first_ccy, count(*) AS n,
  round(100.0*avg((ccy=c1)::int), 3) AS pct_c1,
  round(100.0*avg((ccy=c2)::int), 3) AS pct_c2,
  round(100.0*avg((ccy NOT IN (c1,c2))::int), 3) AS pct_ext
FROM route_ccy
WHERE NOT has_gap AND path_len=2 AND c1<>c2
GROUP BY 1 HAVING count(*)>=50000 ORDER BY 3 DESC LIMIT 15
""").fetchall()
log("\n2E. Direct (k=2, c1!=c2): P(ccy=c1) by sender currency c1 (testing currency strength):")
print_table(["c1","n","pct_c1%","pct_c2%","pct_ext%"], rows_2e)

# 2F: Test exact model on k=2,3,4,5: is P(ccy=hop_j) EQUAL for middle hops vs last hop,
# or does last hop have higher weight than middle hop?
# Check k=3 (all distinct, c1=EUR, c2 in {USD,GBP,CHF,JPY}, c3 in {USD,GBP,CHF,JPY}) symmetric swap of (c2, c3)!
rows_2f = con.execute("""
SELECT c1, c2, c3, count(*) AS n,
  round(100.0*avg((ccy=c1)::int), 2) AS p_c1,
  round(100.0*avg((ccy=c2)::int), 2) AS p_c2,
  round(100.0*avg((ccy=c3)::int), 2) AS p_c3,
  round(100.0*avg((ccy NOT IN (c1,c2,c3))::int), 2) AS p_ext
FROM route_ccy
WHERE NOT has_gap AND path_len=3
  AND ((c1='GBP' AND c2='USD' AND c3='EUR') OR (c1='GBP' AND c2='EUR' AND c3='USD')
    OR (c1='JPY' AND c2='USD' AND c3='GBP') OR (c1='JPY' AND c2='GBP' AND c3='USD')
    OR (c1='EUR' AND c2='CHF' AND c3='GBP') OR (c1='EUR' AND c2='GBP' AND c3='CHF')
    OR (c1='USD' AND c2='EUR' AND c3='JPY') OR (c1='USD' AND c2='JPY' AND c3='EUR'))
GROUP BY 1,2,3 ORDER BY 1,2,3
""").fetchall()
log("\n2F. Position symmetry test on k=3 (swapping middle hop c2 and last hop c3):")
print_table(["c1","c2","c3","n","p_c1%","p_c2%","p_c3%","p_ext%"], rows_2f)

con.execute("DROP TABLE route_ccy")
log(f"[Sections 1-2 finished in {time.time()-t_s:.1f}s]")

# ==============================================================================
# SECTION 3: COVERED EXTRA DELAY ATTACHMENT & EXACT DURATION MODEL (Station 5)
# ==============================================================================
section("SECTION 3: COVERED EXTRA DELAY ATTACHMENT & EXACT DURATION MODEL")
t_s = time.time()

# Identify Covered-type bank pairs (clean endpoints, no gaps, >=1 non-direct payment)
con.execute("""
CREATE TEMP TABLE clean_p AS
SELECT
  ORDERING_BIC8 AS ob,
  BENEFICIARY_BIC8 AS bb,
  split_part(BIC8_PATH, ';', 1) AS h1,
  split_part(BIC8_PATH, ';', path_len) AS hl,
  CASE WHEN path_len=3 THEN split_part(BIC8_PATH, ';', 2) END AS h2,
  path_len, has_gap, TRANSACTION_TYPE_CODE AS tt, TOTAL_DURATION AS dur, anom
FROM p WHERE anom='NONE'
""")

con.execute("""
CREATE TEMP TABLE pair_cov AS
SELECT h1 AS a, hl AS b,
  count(*) FILTER (WHERE path_len>=3) AS n_nd,
  bool_or(tt='Covered') AS is_cov,
  bool_or(tt='Indirect') AS is_ind
FROM clean_p
WHERE NOT has_gap AND h1=ob AND hl=bb
GROUP BY 1, 2
HAVING count(*) FILTER (WHERE path_len>=3) >= 1
""")
n_pairs_cov = con.execute("SELECT count(*), sum(is_cov::int), sum((is_cov AND is_ind)::int) FROM pair_cov").fetchone()
log(f"3.0 Pair Covered classification: {n_pairs_cov[0]:,} pairs with >=1 non-direct, {n_pairs_cov[1]:,} Covered, {n_pairs_cov[2]} mixed")

# Identify fast vs slow banks cleanly from Direct Indirect-type pairs (to avoid Covered contamination!)
con.execute("""
CREATE TEMP TABLE bank_speed AS
SELECT b, quantile_cont(dur, 0.05) AS q05, quantile_cont(dur, 0.05) > 100 AS is_slow, count(*) AS n
FROM (
  SELECT c.h1 AS b, c.dur FROM clean_p c LEFT JOIN pair_cov pc ON pc.a=c.h1 AND pc.b=c.hl
  WHERE c.path_len=2 AND NOT c.has_gap AND c.h1=c.ob AND c.hl=c.bb AND coalesce(pc.is_cov, false)=false
  UNION ALL
  SELECT c.hl AS b, c.dur FROM clean_p c LEFT JOIN pair_cov pc ON pc.a=c.h1 AND pc.b=c.hl
  WHERE c.path_len=2 AND NOT c.has_gap AND c.h1=c.ob AND c.hl=c.bb AND coalesce(pc.is_cov, false)=false
)
GROUP BY 1 HAVING count(*) >= 30
""")
bs_cnt = con.execute("SELECT is_slow, count(*) FROM bank_speed GROUP BY 1 ORDER BY 1").fetchall()
log(f"Bank speed classification (from Indirect-only direct payments, n>=30): {bs_cnt}")

# 3A: Direct fast-fast pairs: Covered-type vs Indirect-type! And check within-pair stddev!
rows_3a = con.execute("""
WITH ff_dir AS (
  SELECT c.h1, c.hl, coalesce(pc.is_cov, false) AS pair_is_cov, c.dur
  FROM clean_p c
  JOIN bank_speed s1 ON s1.b=c.h1 AND NOT s1.is_slow
  JOIN bank_speed s2 ON s2.b=c.hl AND NOT s2.is_slow
  LEFT JOIN pair_cov pc ON pc.a=c.h1 AND pc.b=c.hl
  WHERE c.path_len=2 AND NOT c.has_gap AND c.h1=c.ob AND c.hl=c.bb AND pc.n_nd IS NOT NULL
),
per_pair AS (
  SELECT h1, hl, pair_is_cov, count(*) AS n, median(dur) AS med_dur, min(dur) AS min_dur, stddev(dur) AS sd_dur
  FROM ff_dir GROUP BY 1,2,3 HAVING count(*) >= 20
)
SELECT pair_is_cov, count(*) AS n_pairs,
  round(median(min_dur), 2) AS med_of_pair_min,
  round(median(med_dur), 2) AS med_of_pair_med,
  round(quantile_cont(med_dur, 0.90), 2) AS q90_pair_med,
  round(median(sd_dur), 2) AS med_within_pair_sd,
  round(quantile_cont(sd_dur, 0.90), 2) AS q90_within_pair_sd
FROM per_pair GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n3A. Direct (A->B) fast-fast pairs: Covered-type vs Indirect-type (is extra delay FIXED per pair?):")
print_table(["pair_is_cov","n_pairs","med_pair_min","med_pair_med","q90_pair_med","med_within_sd","q90_within_sd"], rows_3a)

# 3B: 3-hop (A->X->B) all-fast routes: test whether Covered extra delay attaches to endpoint (A,B) OR adjacent hops (A,X)/(X,B)!
rows_3b = con.execute("""
WITH ff3 AS (
  SELECT
    c.h1, c.h2, c.hl, c.tt, c.dur,
    coalesce(p_ab.is_cov, false) AS cov_AB,
    coalesce(p_ax.is_cov, false) AS cov_AX,
    coalesce(p_xb.is_cov, false) AS cov_XB
  FROM clean_p c
  JOIN bank_speed s1 ON s1.b=c.h1 AND NOT s1.is_slow
  JOIN bank_speed s2 ON s2.b=c.h2 AND NOT s2.is_slow
  JOIN bank_speed s3 ON s3.b=c.hl AND NOT s3.is_slow
  LEFT JOIN pair_cov p_ab ON p_ab.a=c.h1 AND p_ab.b=c.hl
  LEFT JOIN pair_cov p_ax ON p_ax.a=c.h1 AND p_ax.b=c.h2
  LEFT JOIN pair_cov p_xb ON p_xb.a=c.h2 AND p_xb.b=c.hl
  WHERE c.path_len=3 AND NOT c.has_gap AND c.h1=c.ob AND c.hl=c.bb
    AND p_ab.n_nd IS NOT NULL AND p_ax.n_nd IS NOT NULL AND p_xb.n_nd IS NOT NULL
)
SELECT cov_AB, cov_AX, cov_XB, count(*) AS n,
  round(quantile_cont(dur, 0.10), 1) AS q10,
  round(median(dur), 1) AS med,
  round(quantile_cont(dur, 0.90), 1) AS q90,
  round(avg(dur), 1) AS mean_dur
FROM ff3 GROUP BY 1,2,3 ORDER BY 1,2,3
""").fetchall()
log("\n3B. 3-hop (A->X->B) all-fast routes: Covered delay attachment test (cov_AB vs cov_AX vs cov_XB):")
print_table(["cov_AB","cov_AX","cov_XB","n","q10","med","q90","mean"], rows_3b)

# 3C: Check start-swapped / end-swapped direct fast-fast payments: does Covered delay follow (ob, bb) or (h1, hl)?
rows_3c = con.execute("""
WITH sw AS (
  SELECT
    (c.h1<>c.ob) AS start_sw, (c.hl<>c.bb) AS end_sw,
    coalesce(p_ob.is_cov, false) AS cov_ob_bb,
    coalesce(p_hl.is_cov, false) AS cov_h1_hl,
    c.dur
  FROM clean_p c
  JOIN bank_speed s1 ON s1.b=c.h1 AND NOT s1.is_slow
  JOIN bank_speed s2 ON s2.b=c.hl AND NOT s2.is_slow
  LEFT JOIN pair_cov p_ob ON p_ob.a=c.ob AND p_ob.b=c.bb
  LEFT JOIN pair_cov p_hl ON p_hl.a=c.h1 AND p_hl.b=c.hl
  WHERE c.path_len=2 AND NOT c.has_gap AND (c.h1<>c.ob OR c.hl<>c.bb)
    AND p_ob.n_nd IS NOT NULL AND p_hl.n_nd IS NOT NULL
)
SELECT cov_ob_bb, cov_h1_hl, count(*) AS n,
  round(median(dur), 1) AS med, round(avg(dur), 1) AS mean_dur
FROM sw GROUP BY 1,2 ORDER BY 1,2
""").fetchall()
log("\n3C. Swapped direct fast-fast routes: does Covered extra delay follow (ORDERING, BENEFICIARY) or (first_hop, last_hop)?")
print_table(["cov_ob_bb","cov_h1_hl","n","med","mean"], rows_3c)

# 3D: Exact distribution of per-payment noise on high-volume fixed all-fast Indirect-type routes (k=2, 3, 4)
log("\n3D. Per-payment noise distribution (subtracting exact route minimum on high-volume fixed fast routes, Indirect-only):")
for k_len in [2, 3, 4]:
    if k_len == 2:
        sql_noise = """
        WITH r AS (
          SELECT c.h1 || ';' || c.hl AS route, c.dur
          FROM clean_p c
          JOIN bank_speed s1 ON s1.b=c.h1 AND NOT s1.is_slow
          JOIN bank_speed s2 ON s2.b=c.hl AND NOT s2.is_slow
          LEFT JOIN pair_cov pc ON pc.a=c.h1 AND pc.b=c.hl
          WHERE c.path_len=2 AND NOT c.has_gap AND c.h1=c.ob AND c.hl=c.bb AND coalesce(pc.is_cov,false)=false
        ),
        big AS (SELECT route, min(dur) AS mn, count(*) AS cnt FROM r GROUP BY 1 HAVING count(*)>=500)
        SELECT r.dur - big.mn AS eps FROM r JOIN big USING(route)
        """
    elif k_len == 3:
        sql_noise = """
        WITH r AS (
          SELECT c.h1 || ';' || c.h2 || ';' || c.hl AS route, c.dur
          FROM clean_p c
          JOIN bank_speed s1 ON s1.b=c.h1 AND NOT s1.is_slow
          JOIN bank_speed s2 ON s2.b=c.h2 AND NOT s2.is_slow
          JOIN bank_speed s3 ON s3.b=c.hl AND NOT s3.is_slow
          LEFT JOIN pair_cov p1 ON p1.a=c.h1 AND p1.b=c.hl
          LEFT JOIN pair_cov p2 ON p2.a=c.h1 AND p2.b=c.h2
          LEFT JOIN pair_cov p3 ON p3.a=c.h2 AND p3.b=c.hl
          WHERE c.path_len=3 AND NOT c.has_gap AND c.h1=c.ob AND c.hl=c.bb
            AND coalesce(p1.is_cov,false)=false AND coalesce(p2.is_cov,false)=false AND coalesce(p3.is_cov,false)=false
        ),
        big AS (SELECT route, min(dur) AS mn, count(*) AS cnt FROM r GROUP BY 1 HAVING count(*)>=30)
        SELECT r.dur - big.mn AS eps FROM r JOIN big USING(route)
        """
    else:
        sql_noise = """
        WITH r AS (
          SELECT BIC8_PATH AS route, TOTAL_DURATION AS dur
          FROM p
          JOIN bank_speed s1 ON s1.b=split_part(BIC8_PATH,';',1) AND NOT s1.is_slow
          JOIN bank_speed s2 ON s2.b=split_part(BIC8_PATH,';',2) AND NOT s2.is_slow
          JOIN bank_speed s3 ON s3.b=split_part(BIC8_PATH,';',3) AND NOT s3.is_slow
          JOIN bank_speed s4 ON s4.b=split_part(BIC8_PATH,';',4) AND NOT s4.is_slow
          LEFT JOIN pair_cov p12 ON p12.a=split_part(BIC8_PATH,';',1) AND p12.b=split_part(BIC8_PATH,';',2)
          LEFT JOIN pair_cov p23 ON p23.a=split_part(BIC8_PATH,';',2) AND p23.b=split_part(BIC8_PATH,';',3)
          LEFT JOIN pair_cov p34 ON p34.a=split_part(BIC8_PATH,';',3) AND p34.b=split_part(BIC8_PATH,';',4)
          WHERE anom='NONE' AND path_len=4 AND NOT has_gap AND TRANSACTION_TYPE_CODE='Indirect'
            AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',4)=BENEFICIARY_BIC8
            AND coalesce(p12.is_cov,false)=false AND coalesce(p23.is_cov,false)=false AND coalesce(p34.is_cov,false)=false
        ),
        big AS (SELECT route, min(dur) AS mn, count(*) AS cnt FROM r GROUP BY 1 HAVING count(*)>=10)
        SELECT r.dur - big.mn AS eps FROM r JOIN big USING(route)
        """
    arr = con.execute(sql_noise).fetchnumpy()["eps"].astype(np.float64)
    arr_pos = arr[arr > 0]
    if len(arr_pos) > 200000:
        rng = np.random.default_rng(42)
        arr_fit = rng.choice(arr_pos, 200000, replace=False)
    else:
        arr_fit = arr_pos
    log(f"  k={k_len}: n={len(arr):,}, mean={arr.mean():.4f}s, std={arr.std():.4f}s, med={np.median(arr):.4f}s, skew={stats.skew(arr):.4f}, kurt={stats.kurtosis(arr):.4f}")
    if k_len == 2:
        # Fit Gamma(free), Gamma(k=2, scale=5), Exponential, LogNormal, Weibull, Normal on arr_fit
        g_a, g_loc, g_sc = stats.gamma.fit(arr_fit, floc=0)
        e_loc, e_sc = stats.expon.fit(arr_fit, floc=0)
        ln_s, ln_loc, ln_sc = stats.lognorm.fit(arr_fit, floc=0)
        w_c, w_loc, w_sc = stats.weibull_min.fit(arr_fit, floc=0)
        n_m, n_s = stats.norm.fit(arr_fit)
        # Note: TOTAL_DURATION is integer seconds! So test discrete-rounded CDF KS as well as continuous
        is_int = np.all(arr_fit == np.floor(arr_fit))
        log(f"  (TOTAL_DURATION integer? {is_int}; continuous MLE fits on n={len(arr_fit):,} positive residuals):")
        for name, dist, params in [
            (f"Gamma(k={g_a:.4f}, scale={g_sc:.4f})", stats.gamma, (g_a, 0, g_sc)),
            (f"Gamma(k=2, scale=5.0 fixed)", stats.gamma, (2.0, 0, 5.0)),
            (f"Gamma(k=2, scale={arr_fit.mean()/2:.4f})", stats.gamma, (2.0, 0, arr_fit.mean()/2)),
            (f"Exponential(scale={e_sc:.4f})", stats.expon, (0, e_sc)),
            (f"Weibull(c={w_c:.4f}, scale={w_sc:.4f})", stats.weibull_min, (w_c, 0, w_sc)),
            (f"LogNormal(s={ln_s:.4f}, scale={ln_sc:.4f})", stats.lognorm, (ln_s, 0, ln_sc)),
            (f"Normal(mu={n_m:.4f}, sd={n_s:.4f})", stats.norm, (n_m, n_s)),
        ]:
            ks_d, ks_p = stats.kstest(arr_fit, dist.cdf, args=params)
            ll = np.sum(dist.logpdf(arr_fit, *params))
            log(f"    {name:42s} | KS={ks_d:.5f} | avg_LL={ll/len(arr_fit):.5f}")

# 3E: Solve exact per-bank delays for FAST banks via iterative OLS on fast-fast Indirect-type pairs!
# Using mean(dur) - E[noise] where E[noise] ~ 10.0s (or let's solve intercept freely!)
ff_pairs = con.execute("""
SELECT c.h1, c.hl, count(*) AS n, avg(c.dur) AS mean_dur, min(c.dur) AS min_dur
FROM clean_p c
JOIN bank_speed s1 ON s1.b=c.h1 AND NOT s1.is_slow
JOIN bank_speed s2 ON s2.b=c.hl AND NOT s2.is_slow
LEFT JOIN pair_cov pc ON pc.a=c.h1 AND pc.b=c.hl
WHERE c.path_len=2 AND NOT c.has_gap AND c.h1=c.ob AND c.hl=c.bb AND coalesce(pc.is_cov,false)=false
GROUP BY 1,2 HAVING count(*) >= 10
""").fetchall()
banks_f = sorted(list({r[0] for r in ff_pairs} | {r[1] for r in ff_pairs}))
b2i = {b: i for i, b in enumerate(banks_f)}
nf = len(banks_f)
# Weighted iterative alternating minimization: mean_dur_{ij} ~ mu_noise + d_i + d_j
# Wait: mu_noise and sum(d_i) are collinear if we only use k=2!
# Use k=2 AND k=3 all-fast Indirect pairs to separately identify mu_noise AND mean(d_fast)!!
ff3_pairs = con.execute("""
SELECT c.h1, c.h2, c.hl, count(*) AS n, avg(c.dur) AS mean_dur, min(c.dur) AS min_dur
FROM clean_p c
JOIN bank_speed s1 ON s1.b=c.h1 AND NOT s1.is_slow
JOIN bank_speed s2 ON s2.b=c.h2 AND NOT s2.is_slow
JOIN bank_speed s3 ON s3.b=c.hl AND NOT s3.is_slow
LEFT JOIN pair_cov p1 ON p1.a=c.h1 AND p1.b=c.hl
LEFT JOIN pair_cov p2 ON p2.a=c.h1 AND p2.b=c.h2
LEFT JOIN pair_cov p3 ON p3.a=c.h2 AND p3.b=c.hl
WHERE c.path_len=3 AND NOT c.has_gap AND c.h1=c.ob AND c.hl=c.bb
  AND coalesce(p1.is_cov,false)=false AND coalesce(p2.is_cov,false)=false AND coalesce(p3.is_cov,false)=false
GROUP BY 1,2,3 HAVING count(*) >= 5
""").fetchall()
# Simple exact estimate of mean(d_fast) and mu_noise from k=2,3,4 all-fast Indirect means:
k_means = con.execute("""
SELECT path_len, count(*) AS n, avg(dur) AS mean_dur, median(dur) AS med_dur, quantile_cont(dur, 0.05) AS q05
FROM (
  SELECT c.path_len, c.dur FROM clean_p c
  JOIN bank_speed s1 ON s1.b=c.h1 AND NOT s1.is_slow
  JOIN bank_speed s2 ON s2.b=c.hl AND NOT s2.is_slow
  LEFT JOIN pair_cov pc ON pc.a=c.h1 AND pc.b=c.hl
  WHERE c.path_len=2 AND NOT c.has_gap AND c.h1=c.ob AND c.hl=c.bb AND coalesce(pc.is_cov,false)=false
  UNION ALL
  SELECT c.path_len, c.dur FROM clean_p c
  JOIN bank_speed s1 ON s1.b=c.h1 AND NOT s1.is_slow
  JOIN bank_speed s2 ON s2.b=c.h2 AND NOT s2.is_slow
  JOIN bank_speed s3 ON s3.b=c.hl AND NOT s3.is_slow
  LEFT JOIN pair_cov p1 ON p1.a=c.h1 AND p1.b=c.hl
  LEFT JOIN pair_cov p2 ON p2.a=c.h1 AND p2.b=c.h2
  LEFT JOIN pair_cov p3 ON p3.a=c.h2 AND p3.b=c.hl
  WHERE c.path_len=3 AND NOT c.has_gap AND c.h1=c.ob AND c.hl=c.bb
    AND coalesce(p1.is_cov,false)=false AND coalesce(p2.is_cov,false)=false AND coalesce(p3.is_cov,false)=false
  UNION ALL
  SELECT path_len, TOTAL_DURATION FROM p
  JOIN bank_speed s1 ON s1.b=split_part(BIC8_PATH,';',1) AND NOT s1.is_slow
  JOIN bank_speed s2 ON s2.b=split_part(BIC8_PATH,';',2) AND NOT s2.is_slow
  JOIN bank_speed s3 ON s3.b=split_part(BIC8_PATH,';',3) AND NOT s3.is_slow
  JOIN bank_speed s4 ON s4.b=split_part(BIC8_PATH,';',4) AND NOT s4.is_slow
  LEFT JOIN pair_cov p12 ON p12.a=split_part(BIC8_PATH,';',1) AND p12.b=split_part(BIC8_PATH,';',2)
  LEFT JOIN pair_cov p23 ON p23.a=split_part(BIC8_PATH,';',2) AND p23.b=split_part(BIC8_PATH,';',3)
  LEFT JOIN pair_cov p34 ON p34.a=split_part(BIC8_PATH,';',3) AND p34.b=split_part(BIC8_PATH,';',4)
  WHERE anom='NONE' AND path_len=4 AND NOT has_gap AND TRANSACTION_TYPE_CODE='Indirect'
    AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',4)=BENEFICIARY_BIC8
    AND coalesce(p12.is_cov,false)=false AND coalesce(p23.is_cov,false)=false AND coalesce(p34.is_cov,false)=false
) GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n3E. All-fast Indirect-only durations by path_len (identifies E[d_fast] and E[noise]):")
print_table(["path_len","n","mean_dur","med_dur","q05"], k_means)
if len(k_means) >= 2:
    slope_fast = k_means[1][2] - k_means[0][2]
    intercept_noise = k_means[0][2] - 2 * slope_fast
    log(f"  => Linear decomposition (k=2 vs k=3): E[d_fast] = {slope_fast:.4f}s, E[noise] = {intercept_noise:.4f}s")
    if len(k_means) >= 3:
        slope_34 = k_means[2][2] - k_means[1][2]
        log(f"  => Check k=3 vs k=4: E[d_fast] = {slope_34:.4f}s")

# Iterative Gauss-Seidel OLS for individual fast-bank delays using k=2 & k=3 combined with mu_noise = intercept_noise
# Actually better: solve jointly for (mu_noise, d_1..d_nf) using weighted least squares via coordinate descent!
d_fast = np.full(nf, slope_fast, dtype=np.float64)
mu_n = intercept_noise
# Index edges
e2_i = np.array([b2i[r[0]] for r in ff_pairs], dtype=np.int32)
e2_j = np.array([b2i[r[1]] for r in ff_pairs], dtype=np.int32)
e2_w = np.array([r[2] for r in ff_pairs], dtype=np.float64)
e2_y = np.array([r[3] for r in ff_pairs], dtype=np.float64)
e3_list = [(b2i[r[0]], b2i[r[1]], b2i[r[2]], r[3], r[4]) for r in ff3_pairs if r[0] in b2i and r[1] in b2i and r[2] in b2i]
e3_i = np.array([x[0] for x in e3_list], dtype=np.int32)
e3_j = np.array([x[1] for x in e3_list], dtype=np.int32)
e3_k = np.array([x[2] for x in e3_list], dtype=np.int32)
e3_w = np.array([x[3] for x in e3_list], dtype=np.float64)
e3_y = np.array([x[4] for x in e3_list], dtype=np.float64)

deg_w = np.zeros(nf)
np.add.at(deg_w, e2_i, e2_w); np.add.at(deg_w, e2_j, e2_w)
np.add.at(deg_w, e3_i, e3_w); np.add.at(deg_w, e3_j, e3_w); np.add.at(deg_w, e3_k, e3_w)

for it in range(80):
    # Update mu_n
    r2 = e2_y - d_fast[e2_i] - d_fast[e2_j]
    r3 = e3_y - d_fast[e3_i] - d_fast[e3_j] - d_fast[e3_k]
    mu_n = (np.sum(e2_w * r2) + np.sum(e3_w * r3)) / (np.sum(e2_w) + np.sum(e3_w))
    # Update d_fast (Jacobi damped)
    num = np.zeros(nf)
    np.add.at(num, e2_i, e2_w * (e2_y - mu_n - d_fast[e2_j]))
    np.add.at(num, e2_j, e2_w * (e2_y - mu_n - d_fast[e2_i]))
    np.add.at(num, e3_i, e3_w * (e3_y - mu_n - d_fast[e3_j] - d_fast[e3_k]))
    np.add.at(num, e3_j, e3_w * (e3_y - mu_n - d_fast[e3_i] - d_fast[e3_k]))
    np.add.at(num, e3_k, e3_w * (e3_y - mu_n - d_fast[e3_i] - d_fast[e3_j]))
    mask = deg_w > 0
    d_fast[mask] = 0.5 * d_fast[mask] + 0.5 * (num[mask] / deg_w[mask])

# Evaluate fit on well-observed fast banks (deg_w >= 200)
good_f = deg_w >= 200
df_good = d_fast[good_f]
# Residual RMSE of pair means
pred2 = mu_n + d_fast[e2_i] + d_fast[e2_j]
w_rmse2 = np.sqrt(np.sum(e2_w * (e2_y - pred2)**2) / np.sum(e2_w))
log(f"\n3F. Joint OLS fast-bank delays (n_banks={good_f.sum()} with >=200 tx; weighted pair-mean RMSE={w_rmse2:.3f}s):")
log(f"  Jointly solved E[noise] = {mu_n:.4f}s")
log(f"  Fast-bank delay quantiles [min, p05, p25, p50, p75, p95, max]: " +
    ", ".join(f"{x:.3f}" for x in np.quantile(df_good, [0, 0.05, 0.25, 0.5, 0.75, 0.95, 1.0])))
log(f"  Fast-bank delay mean={df_good.mean():.4f}s, std={df_good.std():.4f}s, skew={stats.skew(df_good):.4f}, kurt={stats.kurtosis(df_good):.4f}")
bins_f = [0, 1, 2, 3, 5, 10, 20, 40, 60, 100]
hc_f, _ = np.histogram(df_good, bins=bins_f)
log("  Fast-bank delay histogram [sec bins]: " + ", ".join(f"[{bins_f[i]}-{bins_f[i+1]}):{hc_f[i]}" for i in range(len(hc_f))))
# Fit candidate distributions to fast-bank delays (positive)
df_pos = df_good[df_good > 0]
for name, dist, kw in [
    ("Uniform", stats.uniform, {}),
    ("Gamma(free)", stats.gamma, {"floc": 0}),
    ("Gamma(k=2)", stats.gamma, {"fa": 2, "floc": 0}),
    ("Exponential", stats.expon, {"floc": 0}),
    ("Normal", stats.norm, {}),
    ("LogNormal", stats.lognorm, {"floc": 0}),
]:
    params = dist.fit(df_pos, **kw)
    ks_d, ks_p = stats.kstest(df_pos, dist.cdf, args=params)
    ll = np.sum(dist.logpdf(df_pos, *params))
    log(f"    Fast-bank {name:14s}: params={[round(p,4) for p in params]} | KS={ks_d:.4f} (p={ks_p:.4g}) | avg_LL={ll/len(df_pos):.4f}")

# 3G: Ultra-clean SLOW-BANK delays using ONLY Indirect-type (slow, fast) & (fast, slow) direct pairs,
# subtracting the exact OLS delay of each fast partner + mu_n!
fast_delay_map = dict(zip(banks_f, d_fast))
con.execute("CREATE TEMP TABLE fast_d (b VARCHAR, df DOUBLE)")
con.executemany("INSERT INTO fast_d VALUES (?, ?)", [(b, float(d)) for b, d in fast_delay_map.items()])

slow_rows = con.execute(f"""
WITH sf AS (
  SELECT c.h1 AS sb, c.dur - fd.df - {mu_n} AS est_d
  FROM clean_p c
  JOIN bank_speed s1 ON s1.b=c.h1 AND s1.is_slow
  JOIN fast_d fd ON fd.b=c.hl
  LEFT JOIN pair_cov pc ON pc.a=c.h1 AND pc.b=c.hl
  WHERE c.path_len=2 AND NOT c.has_gap AND c.h1=c.ob AND c.hl=c.bb AND coalesce(pc.is_cov,false)=false
  UNION ALL
  SELECT c.hl AS sb, c.dur - fd.df - {mu_n} AS est_d
  FROM clean_p c
  JOIN fast_d fd ON fd.b=c.h1
  JOIN bank_speed s2 ON s2.b=c.hl AND s2.is_slow
  LEFT JOIN pair_cov pc ON pc.a=c.h1 AND pc.b=c.hl
  WHERE c.path_len=2 AND NOT c.has_gap AND c.h1=c.ob AND c.hl=c.bb AND coalesce(pc.is_cov,false)=false
)
SELECT sb, count(*) AS n, avg(est_d) AS mean_d, median(est_d) AS med_d, stddev(est_d) AS sd_d
FROM sf GROUP BY 1 HAVING count(*) >= 30
""").fetchall()
sd_arr = np.array([r[2] for r in slow_rows if r[2] > 0], dtype=np.float64)
sd_within = np.median([r[4] for r in slow_rows if r[4] is not None])
log(f"\n3G. Ultra-clean SLOW-BANK delays (Indirect-only, fast-partner subtracted; n_banks={len(sd_arr)}, median within-bank sd={sd_within:.2f}s):")
log(f"  Quantiles [min, p05, p25, p50, p75, p95, max] (sec): " +
    ", ".join(f"{x:.1f}" for x in np.quantile(sd_arr, [0, 0.05, 0.25, 0.5, 0.75, 0.95, 1.0])))
log(f"  Mean={sd_arr.mean():.2f}s ({sd_arr.mean()/60:.3f}m), std={sd_arr.std():.2f}s ({sd_arr.std()/60:.3f}m), skew={stats.skew(sd_arr):.4f}, kurt={stats.kurtosis(sd_arr):.4f}")
log(f"  5% KS critical value = {1.36/math.sqrt(len(sd_arr)):.4f}")

# Fit 8 candidate distributions to slow-bank delays!
cands = [
    ("Gamma(free, loc=0)", stats.gamma, {"floc": 0}),
    ("Gamma(free, free loc)", stats.gamma, {}),
    ("Gamma(k=2, loc=0)", stats.gamma, {"fa": 2, "floc": 0}),
    ("Weibull(loc=0)", stats.weibull_min, {"floc": 0}),
    ("Weibull(free loc)", stats.weibull_min, {}),
    ("LogNormal(loc=0)", stats.lognorm, {"floc": 0}),
    ("Rayleigh(loc=0)", stats.rayleigh, {"floc": 0}),
    ("Rayleigh(free loc)", stats.rayleigh, {}),
    ("TruncNorm(0, inf)", stats.truncnorm, {}),
    ("Beta(free)", stats.beta, {}),
    ("Triangular(free)", stats.triang, {}),
    ("Normal", stats.norm, {}),
]
fit_rows = []
for name, dist, kw in cands:
    try:
        if name == "TruncNorm(0, inf)":
            # Fit truncated normal at 0 via MLE
            def nll_tn(theta):
                mu, sig = theta
                if sig <= 1: return 1e12
                a_b = (0 - mu) / sig
                return -np.sum(stats.truncnorm.logpdf(sd_arr, a_b, np.inf, loc=mu, scale=sig))
            res = optimize.minimize(nll_tn, [sd_arr.mean(), sd_arr.std()], method="Nelder-Mead")
            mu_tn, sig_tn = res.x
            a_b = (0 - mu_tn) / sig_tn
            params = (a_b, np.inf, mu_tn, sig_tn)
        else:
            params = dist.fit(sd_arr, **kw)
        ks_d, ks_p = stats.kstest(sd_arr, dist.cdf, args=params)
        ll = float(np.sum(dist.logpdf(sd_arr, *params)))
        k_p = len(params) - len(kw)
        aic = 2 * k_p - 2 * ll
        p_str = ", ".join(f"{x:.3f}" if abs(x) < 1e4 else f"{x:.1f}" for x in params)
        fit_rows.append((name, ks_d, ks_p, ll, aic, p_str))
    except Exception as e:
        fit_rows.append((name, 9.99, 0.0, -1e9, 1e9, str(e)))
fit_rows.sort(key=lambda x: x[1])
print_table(["Distribution","KS","KS_p","LogLik","AIC","Params"], fit_rows)

# Check if slow-bank delays have a hard minimum or maximum!
log(f"  Smallest 10 slow banks (sec): {[round(x,1) for x in np.sort(sd_arr)[:10]]}")
log(f"  Largest 10 slow banks (sec): {[round(x,1) for x in np.sort(sd_arr)[-10:]]}")

con.execute("DROP TABLE clean_p; DROP TABLE fast_d;")
log(f"[Section 3 finished in {time.time()-t_s:.1f}s]")

# ==============================================================================
# SECTION 4: EXACT ROUNDING ALGORITHM (V2 Grid-Snap Test)
# ==============================================================================
section("SECTION 4: EXACT ROUNDING ALGORITHM (V2 Grid-Snap Test)")
t_s = time.time()

# 4A: All normal USD payments >= $100 (so 3 sig figs never hit cents)
con.execute("""
CREATE TEMP TABLE usd_n AS
SELECT
  USD_AMOUNT AS a,
  CAST(round(USD_AMOUNT*100) AS BIGINT) AS cents,
  CAST(floor(log10(USD_AMOUNT)) AS INT) AS mag
FROM p WHERE anom='NONE' AND CURRENCY_CODE='USD' AND USD_AMOUNT >= 1
""")
con.execute("""
CREATE TEMP TABLE usd_r AS
SELECT *,
  len(CAST(cents AS VARCHAR)) - len(rtrim(CAST(cents AS VARCHAR), '0')) AS tz,
  len(rtrim(CAST(cents AS VARCHAR), '0')) AS sig,
  round(a / power(10, mag), 4) AS mant
FROM usd_n
""")

rows_4a = con.execute("""
SELECT
  count(*) AS n,
  round(100.0*avg((tz=0)::int), 4) AS pct_cent_nz,
  round(100.0*avg((tz=1)::int), 4) AS pct_tenth_only,
  round(100.0*avg((tz>=2)::int), 4) AS pct_whole,
  round(100.0*avg((tz=2)::int), 4) AS pct_whole_not10,
  round(100.0*avg((tz>=3)::int), 4) AS pct_mult10,
  round(100.0*avg((tz>=4)::int), 4) AS pct_mult100
FROM usd_r WHERE mag >= 3
""").fetchall()
log("\n4A. USD normal payments (mag >= 3, i.e., >=$1,000): trailing zero breakdown:")
print_table(["n","tz=0(cents)%","tz=1(.X0)%","tz>=2(whole)%","tz=2%","tz>=3(x10)%","tz>=4(x100)%"], rows_4a)

# 4B: Look at exact mantissas on [1000, 10^7) where tz >= mag (i.e. at most 2 sig figs or multiples of 0.5*10^(mag-1))
# Specifically check multiples of 0.1*10^mag (2 sig figs) AND 0.05*10^mag (1.25, 1.5, 2.5, 7.5...)
rows_4b = con.execute("""
SELECT mant, count(*) AS n, round(100.0*count(*)/sum(count(*)) OVER (), 3) AS pct_of_2sig
FROM usd_r
WHERE mag BETWEEN 3 AND 6 AND tz >= mag + 1
GROUP BY 1 ORDER BY 2 DESC LIMIT 35
""").fetchall()
log("\n4B. Top 35 mantissas among USD payments (mag 3..6) rounded to >=2 sig figs (tz >= mag+1):")
print_table(["mantissa","n","pct%"], rows_4b)

# 4C: Check exact counts for multiples of 0.5 (1.0, 1.5, 2.0, 2.5, ..., 9.5) vs non-0.5 two-digit mantissas (1.1, 1.2, ...)
rows_4c = con.execute("""
WITH m AS (
  SELECT mant, count(*) AS n
  FROM usd_r WHERE mag BETWEEN 3 AND 6 AND tz >= mag + 1
  GROUP BY 1
)
SELECT
  CASE
    WHEN mant IN (1.0, 5.0) THEN '1.0 or 5.0'
    WHEN mant IN (2.5, 7.5) THEN '2.5 or 7.5'
    WHEN mant IN (2.0, 3.0, 4.0, 6.0, 7.0, 8.0, 9.0) THEN 'other integer (2,3,4,6,7,8,9)'
    WHEN mant IN (1.5, 3.5, 4.5, 5.5, 6.5, 8.5, 9.5) THEN 'other .5 (1.5,3.5,4.5,5.5,6.5,8.5,9.5)'
    ELSE 'other 2-sig (X.1,X.2,...)'
  END AS grp,
  count(*) AS n_mantissas,
  sum(n) AS total_tx,
  round(avg(n), 1) AS mean_per_mantissa,
  round(100.0*sum(n)/sum(sum(n)) OVER (), 3) AS pct_of_2sig
FROM m GROUP BY 1 ORDER BY 4 DESC
""").fetchall()
log("\n4C. Mantissa group structure (mag 3..6, tz >= mag+1) — testing 1/2.5/5/10 grid:")
print_table(["group","n_mant","total_tx","mean_per_mant","pct%"], rows_4c)

# 4D: ALSO check 3-sig mantissas (mag 4..6, tz = mag, i.e. X.YZ): do .X5 or .25/.75 spike there too?!
rows_4d = con.execute("""
SELECT
  CAST(round(mant*100) AS INT) % 100 AS last2,
  count(*) AS n
FROM usd_r
WHERE mag BETWEEN 4 AND 6 AND tz = mag
GROUP BY 1 ORDER BY 2 DESC LIMIT 20
""").fetchall()
log("\n4D. Top 20 fractional parts (.YZ) among 3-sig-fig USD payments (mag 4..6, tz = mag):")
print_table([".YZ","n"], rows_4d)

# 4E: Check exact divisor grid (absolute USD multiples vs relative-to-magnitude multiples!)
# Test: does rounding depend on MAGNITUDE (relative sig-figs / 1,2.5,5*10^k) OR fixed dollar grids (nearest 1, 5, 10, 25, 50, 100, 250, 500, 1000, ...)?
rows_4e = con.execute("""
SELECT mag, count(*) AS n,
  round(100.0*avg((tz>=2)::int), 2) AS p_whole,
  round(100.0*avg((a % 5 = 0)::int), 2) AS p_div5,
  round(100.0*avg((a % 10 = 0)::int), 2) AS p_div10,
  round(100.0*avg((a % 25 = 0)::int), 2) AS p_div25,
  round(100.0*avg((a % 50 = 0)::int), 2) AS p_div50,
  round(100.0*avg((a % 100 = 0)::int), 2) AS p_div100,
  round(100.0*avg((a % 250 = 0)::int), 2) AS p_div250,
  round(100.0*avg((a % 500 = 0)::int), 2) AS p_div500,
  round(100.0*avg((a % 1000 = 0)::int), 2) AS p_div1000,
  round(100.0*avg((a % 5000 = 0)::int), 2) AS p_div5000
FROM usd_r WHERE mag BETWEEN 0 AND 7 GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n4E. Divisibility by fixed dollar steps across magnitudes 10^0 .. 10^7:")
print_table(["mag","n","whole%","%5","%10","%25","%50","%100","%250","%500","%1000","%5000"], rows_4e)

# 4F: Check relative-to-magnitude divisibility: a / 10^(mag-2) divisible by 1, 5, 10, 25, 50, 100, 250, 500!
rows_4f = con.execute("""
WITH q AS (
  SELECT mag,
    a / power(10, mag - 2) AS scaled  -- in [100, 1000)
  FROM usd_r WHERE mag BETWEEN 2 AND 7 AND tz >= 2
)
SELECT mag, count(*) AS n_whole,
  round(100.0*avg((abs(scaled - round(scaled)) < 1e-6)::int), 2) AS p_rel_1,
  round(100.0*avg((abs(scaled/5 - round(scaled/5)) < 1e-6)::int), 2) AS p_rel_5,
  round(100.0*avg((abs(scaled/10 - round(scaled/10)) < 1e-6)::int), 2) AS p_rel_10,
  round(100.0*avg((abs(scaled/25 - round(scaled/25)) < 1e-6)::int), 2) AS p_rel_25,
  round(100.0*avg((abs(scaled/50 - round(scaled/50)) < 1e-6)::int), 2) AS p_rel_50,
  round(100.0*avg((abs(scaled/100 - round(scaled/100)) < 1e-6)::int), 2) AS p_rel_100,
  round(100.0*avg((abs(scaled/250 - round(scaled/250)) < 1e-6)::int), 2) AS p_rel_250,
  round(100.0*avg((abs(scaled/500 - round(scaled/500)) < 1e-6)::int), 2) AS p_rel_500
FROM q GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n4F. Relative-to-magnitude grid (among whole-dollar USD, scaled = a / 10^(mag-2) in [100,1000)):")
print_table(["mag","n_whole","rel_1(3sig)%","rel_5%","rel_10(2sig)%","rel_25%","rel_50%","rel_100(1sig)%","rel_250%","rel_500%"], rows_4f)

# 4G: Exact decomposition of excess mass on USD mag 4..6!
# If unrounded has prob (1-p_r), plain whole-dollar has p_whole_only, 3sig has p3, 2sig has p2, 1sig has p1,
# AND grid-snaps (2.5*10^k, 5*10^k, 10^k) — solve exact probabilities of each rounding mode!
# Check exact ratios between multiples of 1000 vs 500 vs 250 vs 100 vs 50 vs 25 vs 10 vs 5 vs 1 within mag=4 ($10,000-$99,999)!
rows_4g = con.execute("""
WITH m4 AS (
  SELECT CAST(round(a*100) AS BIGINT) AS c, CAST(round(a) AS BIGINT) AS d, (tz>=2) AS is_w
  FROM usd_r WHERE mag = 4
)
SELECT
  count(*) AS n,
  sum((NOT is_w)::int) AS n_cents,
  sum((is_w AND d % 5 <> 0)::int) AS n_w_not5,
  sum((is_w AND d % 5 = 0 AND d % 10 <> 0)::int) AS n_5only,
  sum((is_w AND d % 10 = 0 AND d % 25 <> 0 AND d % 50 <> 0)::int) AS n_10only,
  sum((is_w AND d % 25 = 0 AND d % 50 <> 0)::int) AS n_25only,
  sum((is_w AND d % 50 = 0 AND d % 100 <> 0)::int) AS n_50only,
  sum((is_w AND d % 100 = 0 AND d % 250 <> 0 AND d % 500 <> 0)::int) AS n_100only,
  sum((is_w AND d % 250 = 0 AND d % 500 <> 0)::int) AS n_250only,
  sum((is_w AND d % 500 = 0 AND d % 1000 <> 0)::int) AS n_500only,
  sum((is_w AND d % 1000 = 0 AND d % 2500 <> 0 AND d % 5000 <> 0)::int) AS n_1000only,
  sum((is_w AND d % 2500 = 0 AND d % 5000 <> 0)::int) AS n_2500only,
  sum((is_w AND d % 5000 = 0 AND d % 10000 <> 0 AND d % 25000 <> 0)::int) AS n_5000only,
  sum((is_w AND d % 10000 = 0 AND d % 25000 <> 0 AND d % 50000 <> 0)::int) AS n_10000only,
  sum((is_w AND d % 25000 = 0 AND d % 50000 <> 0)::int) AS n_25000only,
  sum((is_w AND d % 50000 = 0)::int) AS n_50000
FROM m4
""").fetchone()
cols_4g = ["n","cents","w_not5","5_only","10_only","25_only","50_only","100_only","250_only","500_only","1000_only","2500_only","5000_only(ex25k)","10000_only(ex50k)","25000_only(25k/75k)","50000"]
log("\n4G. Exact divisor partition for USD mag=4 ($10,000-$99,999):")
print_table(["bucket","count","pct_total%","density_per_grid_pt"], [
    (cols_4g[i], rows_4g[i], round(100.0*rows_4g[i]/rows_4g[0], 4),
     round(rows_4g[i]/denom, 2) if denom else None)
    for i, denom in [
        (1, 8910000), (2, 72000), (3, 9000), (4, 7200), (5, 1800), (6, 900),
        (7, 720), (8, 180), (9, 90), (10, 72), (11, 18), (12, 7), (13, 8), (14, 2), (15, 1)
    ]
])

con.execute("DROP TABLE usd_n; DROP TABLE usd_r;")
log(f"[Section 4 USD part finished in {time.time()-t_s:.1f}s — non-USD/JPY check will follow Section 9 FX recovery!]")

# ==============================================================================
# SECTION 5: EXACT AMOUNT RESIDUAL DISTRIBUTION & CONFOUNDERS (Station 3)
# ==============================================================================
section("SECTION 5: EXACT AMOUNT RESIDUAL DISTRIBUTION & CONFOUNDERS (Station 3)")
t_s = time.time()

# Compute per-sending-bank base log-amount = avg(ln(USD_AMOUNT) - 2*is_B_o - 2*is_B_b)
con.execute("""
CREATE TEMP TABLE bank_lvl AS
SELECT
  ORDERING_BIC8 AS ob,
  any_value(o_cc) AS cc,
  count(*) AS n,
  avg(ln(USD_AMOUNT) - 2.0*(ORDERING_TYPE='B')::int - 2.0*(BENEFICIARY_TYPE='B')::int) AS base_ln
FROM p WHERE anom='NONE' AND USD_AMOUNT > 0
GROUP BY 1
""")
# Country median base_ln -> split each bank into high_tier (base_ln > cc_mid) vs low_tier
# Better: per country with >=2 banks, find exact midpoint between low and high cluster via 2-means!
bl_rows = con.execute("SELECT ob, cc, n, base_ln FROM bank_lvl WHERE n >= 20").fetchall()
from collections import defaultdict
by_cc = defaultdict(list)
for ob, cc, n, bl in bl_rows:
    by_cc[cc].append((ob, n, bl))

bank_tier_rows = []
cc_gaps = []
for cc, items in by_cc.items():
    vals = np.array([x[2] for x in items])
    if len(vals) < 2:
        continue
    # 1D 2-means initialized at p25 and p75
    c0, c1 = np.percentile(vals, 25), np.percentile(vals, 75)
    for _ in range(15):
        lbl = (np.abs(vals - c1) < np.abs(vals - c0)).astype(int)
        if lbl.sum() == 0 or lbl.sum() == len(vals):
            break
        c0 = vals[lbl == 0].mean()
        c1 = vals[lbl == 1].mean()
    gap = c1 - c0
    if len(vals) >= 10 and 0.6 < gap < 1.4:
        cc_gaps.append((cc, len(vals), c0, c1, gap, float(lbl.mean())))
    # Assign all banks in this country (even n<20 via threshold mid=(c0+c1)/2)
    mid = 0.5 * (c0 + c1)
    for ob, n, bl in items:
        bank_tier_rows.append((ob, cc, 1 if bl > mid else 0, c0, gap))

cc_gaps.sort(key=lambda x: -x[1])
gaps_arr = np.array([x[4] for x in cc_gaps])
frac_arr = np.array([x[5] for x in cc_gaps])
log(f"\n5A. Bank tier gap & split across {len(cc_gaps)} countries (>=10 banks with >=20 tx):")
log(f"  Gap (high - low, ln units): mean={gaps_arr.mean():.5f} (SE={gaps_arr.std()/math.sqrt(len(gaps_arr)):.5f}), median={np.median(gaps_arr):.5f}, exp(mean)={math.exp(gaps_arr.mean()):.5f}")
log(f"  High-tier fraction: mean={frac_arr.mean():.5f} (SE={frac_arr.std()/math.sqrt(len(frac_arr)):.5f}), pooled={sum(x[1]*x[5] for x in cc_gaps)/sum(x[1] for x in cc_gaps):.5f}")
print_table(["cc","n_banks","c_low","c_high","gap_ln","high_frac"], cc_gaps[:15])

# Assign tier to ALL banks using country midpoints
con.execute("CREATE TEMP TABLE cc_mid (cc VARCHAR, mid DOUBLE, c0 DOUBLE)")
con.executemany("INSERT INTO cc_mid VALUES (?, ?, ?)", [(x[0], 0.5*(x[2]+x[3]), x[2]) for x in cc_gaps])
con.execute("""
CREATE TEMP TABLE bank_tier AS
SELECT b.ob, b.cc, (b.base_ln > m.mid)::int AS high_tier, m.c0 AS cc_base
FROM bank_lvl b JOIN cc_mid m ON m.cc=b.cc
""")

# Fit exact OLS on ALL ~9.99M rows in those countries (which covers >99% of volume!)
# Compute exact regression coefficients beta_tier, beta_Bo, beta_Bb via DuckDB sufficient statistics!
# First demean within country (o_cc) so country fixed effects are absorbed exactly!
con.execute("""
CREATE TEMP TABLE amt_fe AS
SELECT
  p.ORDERING_BIC8 AS ob, p.BENEFICIARY_BIC8 AS bb,
  p.o_cc, p.b_cc, p.ORDERING_ACCOUNT AS o_acct,
  ln(p.USD_AMOUNT) AS y,
  bt.high_tier AS ht_o,
  coalesce(bt_b.high_tier, -1) AS ht_b,
  (p.ORDERING_TYPE='B')::int AS bo,
  (p.BENEFICIARY_TYPE='B')::int AS bb_t,
  (p.first_hop <> p.ORDERING_BIC8)::int AS start_sw,
  (split_part(p.BIC8_PATH,';',p.path_len) <> p.BENEFICIARY_BIC8)::int AS end_sw,
  p.path_len, p.TRANSACTION_TYPE_CODE AS tt, p.CURRENCY_CODE AS ccy,
  extract('dow' FROM p.ts) AS dow
FROM p
JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
LEFT JOIN bank_tier bt_b ON bt_b.ob = p.BENEFICIARY_BIC8
WHERE p.anom='NONE' AND p.USD_AMOUNT > 0
""")

# Exact fixed-effects OLS: demean y, ht_o, bo, bb_t by o_cc
con.execute("""
CREATE TEMP TABLE cc_means AS
SELECT o_cc, count(*) AS n, avg(y) AS my, avg(ht_o) AS m_ht, avg(bo) AS m_bo, avg(bb_t) AS m_bb
FROM amt_fe GROUP BY 1
""")
# Solve 3x3 normal equations X'X beta = X'y exactly on ALL ~9.9M rows!
ss = con.execute("""
WITH d AS (
  SELECT
    a.y - m.my AS dy,
    a.ht_o - m.m_ht AS x1,
    a.bo - m.m_bo AS x2,
    a.bb_t - m.m_bb AS x3
  FROM amt_fe a JOIN cc_means m USING(o_cc)
)
SELECT
  count(*) AS n,
  sum(x1*x1), sum(x1*x2), sum(x1*x3), sum(x1*dy),
  sum(x2*x2), sum(x2*x3), sum(x2*dy),
  sum(x3*x3), sum(x3*dy),
  sum(dy*dy)
FROM d
""").fetchone()
n_fe = ss[0]
XtX = np.array([[ss[1], ss[2], ss[3]], [ss[2], ss[5], ss[6]], [ss[3], ss[6], ss[8]]], dtype=np.float64)
Xty = np.array([ss[4], ss[7], ss[9]], dtype=np.float64)
beta = np.linalg.solve(XtX, Xty)
sse = ss[10] - beta @ Xty
r2_within = 1.0 - sse / ss[10]
s2 = sse / (n_fe - 3 - len(cc_gaps))
se_beta = np.sqrt(np.diag(s2 * np.linalg.inv(XtX)))
log(f"\n5B. Exact Fixed-Effects OLS on {n_fe:,} normal rows (absorbing {len(cc_gaps)} country FEs):")
log(f"  beta_high_tier = {beta[0]:.6f} (SE={se_beta[0]:.6f})  [exact 1.0000 -> exp={math.exp(beta[0]):.5f}]")
log(f"  beta_B_order   = {beta[1]:.6f} (SE={se_beta[1]:.6f})  [exact 2.0000 -> exp={math.exp(beta[1]):.5f}]")
log(f"  beta_B_benef   = {beta[2]:.6f} (SE={se_beta[2]:.6f})  [exact 2.0000 -> exp={math.exp(beta[2]):.5f}]")
log(f"  Within-country R^2 = {r2_within:.6f}, Residual std = {math.sqrt(s2):.6f}")

# Compute exact residual eps = y - (alpha_cc + 1.0*ht_o + 2.0*bo + 2.0*bb_t) where alpha_cc = mean(y - 1*ht_o - 2*bo - 2*bb_t)
con.execute("""
CREATE TEMP TABLE cc_alpha AS
SELECT o_cc, avg(y - 1.0*ht_o - 2.0*bo - 2.0*bb_t) AS alpha
FROM amt_fe GROUP BY 1
""")
con.execute("""
CREATE TEMP TABLE amt_eps AS
SELECT a.*, (a.y - ca.alpha - 1.0*a.ht_o - 2.0*a.bo - 2.0*a.bb_t) AS eps
FROM amt_fe a JOIN cc_alpha ca USING(o_cc)
""")

# Residual distribution moments & quantiles on ALL rows
eps_stats = con.execute("""
SELECT count(*), avg(eps), stddev(eps), skewness(eps), kurtosis(eps),
  min(eps), quantile_cont(eps, [0.0001, 0.001, 0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99, 0.999, 0.9999]), max(eps)
FROM amt_eps
""").fetchone()
log(f"\n5C. Exact Residual Distribution (eps = ln(USD) - alpha_cc - 1*tier - 2*Bo - 2*Bb) on n={eps_stats[0]:,}:")
log(f"  mean={eps_stats[1]:.6f}, std={eps_stats[2]:.6f}, skew={eps_stats[3]:.6f}, excess_kurt={eps_stats[4]:.6f}")
log(f"  min={eps_stats[5]:.4f}, max={eps_stats[7]:.4f}")
log(f"  quantiles [0.01%,0.1%,1%,5%,25%,50%,75%,95%,99%,99.9%,99.99%]: {[round(x,4) for x in eps_stats[6]]}")

# KS test vs Normal(0, sigma) and vs Student-t on a 500k random sample
eps_samp = con.execute("SELECT eps FROM amt_eps USING SAMPLE 500000 ROWS").fetchnumpy()["eps"]
ks_norm = stats.kstest(eps_samp, stats.norm.cdf, args=(eps_samp.mean(), eps_samp.std()))
t_df, t_loc, t_sc = stats.t.fit(eps_samp[:100000])
ks_t = stats.kstest(eps_samp, stats.t.cdf, args=(t_df, t_loc, t_sc))
log(f"  KS vs Normal(0, {eps_samp.std():.4f}): D={ks_norm.statistic:.5f} (p={ks_norm.pvalue:.4g})")
log(f"  KS vs Student-t(df={t_df:.2f}, sc={t_sc:.4f}): D={ks_t.statistic:.5f} (p={ks_t.pvalue:.4g})")

# Variance decomposition: per-account random effect vs within-account noise!
acct_var = con.execute("""
WITH a AS (
  SELECT o_acct, count(*) AS n, avg(eps) AS m_eps, var_samp(eps) AS v_eps
  FROM amt_eps GROUP BY 1 HAVING count(*) >= 5
)
SELECT
  count(*) AS n_accts,
  sum(n) AS n_tx,
  round(sqrt(sum((n-1)*v_eps) / sum(n-1)), 5) AS within_acct_sd,
  round(sqrt(var_samp(m_eps)), 5) AS between_acct_mean_sd,
  round(sqrt(greatest(0, var_samp(m_eps) - avg(v_eps/n))), 5) AS true_acct_re_sd
FROM a
""").fetchone()
log(f"\n5D. Per-account variance decomposition (accounts with >=5 tx, n_accts={acct_var[0]:,}, n_tx={acct_var[1]:,}):")
log(f"  Within-account SD (sigma_payment)  = {acct_var[2]:.5f}")
log(f"  Between-account raw SD             = {acct_var[3]:.5f}")
log(f"  True account random-effect SD      = {acct_var[4]:.5f}")
icc = (acct_var[4]**2) / (acct_var[4]**2 + acct_var[2]**2)
log(f"  Intraclass Correlation (ICC)       = {icc:.5f}  (total SD = {math.sqrt(acct_var[4]**2 + acct_var[2]**2):.5f})")

# Confounder tests on eps!
log("\n5E. Confounder tests on eps (exact mean differences across ALL ~9.9M rows):")
# Receiver bank tier
r_htb = con.execute("SELECT ht_b, count(*), avg(eps), stddev(eps) FROM amt_eps WHERE ht_b IN (0,1) GROUP BY 1 ORDER BY 1").fetchall()
if len(r_htb) == 2:
    diff_htb = r_htb[1][2] - r_htb[0][2]
    se_htb = math.sqrt(r_htb[0][3]**2/r_htb[0][1] + r_htb[1][3]**2/r_htb[1][1])
    log(f"  Receiver bank tier (high - low): diff = {diff_htb:+.6f} ln (SE={se_htb:.6f}, t={diff_htb/se_htb:+.2f})")

# Receiver country R^2 and top/bottom 5 countries
r_bcc = con.execute("""
WITH g AS (SELECT b_cc, count(*) AS n, avg(eps) AS m FROM amt_eps GROUP BY 1 HAVING count(*)>=10000)
SELECT count(*), sum(n*m*m)/sum(n), min(m), max(m) FROM g
""").fetchone()
tot_var = eps_stats[2]**2
log(f"  Receiver country (n_cc={r_bcc[0]} with >=10k tx): R^2 = {r_bcc[1]/tot_var:.6f}, min_mean={r_bcc[2]:+.5f}, max_mean={r_bcc[3]:+.5f}")

# Other confounders: start_sw, end_sw, Covered vs Indirect, path_len, sender slow vs fast
for col_name, sql_c in [
    ("start_swap", "SELECT start_sw, count(*), avg(eps), stddev(eps) FROM amt_eps GROUP BY 1 ORDER BY 1"),
    ("end_swap", "SELECT end_sw, count(*), avg(eps), stddev(eps) FROM amt_eps GROUP BY 1 ORDER BY 1"),
    ("tx_type", "SELECT tt, count(*), avg(eps), stddev(eps) FROM amt_eps GROUP BY 1 ORDER BY 1"),
    ("sender_slow", "SELECT bs.is_slow::int, count(*), avg(a.eps), stddev(a.eps) FROM amt_eps a JOIN bank_speed bs ON bs.b=a.ob GROUP BY 1 ORDER BY 1"),
    ("path_len", "SELECT path_len, count(*), avg(eps), stddev(eps) FROM amt_eps WHERE path_len<=5 GROUP BY 1 ORDER BY 1"),
]:
    rr = con.execute(sql_c).fetchall()
    summary = "; ".join(f"{r[0]}: {r[2]:+.5f} (n={r[1]:,})" for r in rr)
    log(f"  {col_name:12s} -> {summary}")

# Check if exact residual std differs by party type (C->C, C->B, B->C, B->B)
r_pt = con.execute("SELECT bo, bb_t, count(*), avg(eps), stddev(eps), skewness(eps) FROM amt_eps GROUP BY 1,2 ORDER BY 1,2").fetchall()
log("\n5F. Residual mean & std by party pair (bo, bb_t):")
print_table(["is_B_o","is_B_b","n","mean_eps","std_eps","skew_eps"], r_pt)

con.execute("DROP TABLE amt_fe; DROP TABLE amt_eps; DROP TABLE cc_means;")
log(f"[Section 5 finished in {time.time()-t_s:.1f}s]")

# ==============================================================================
# SECTION 6: NON-IBAN ACCOUNTS & FULL CUSTOMER UNIVERSE DECODING (Station 0 & 2)
# ==============================================================================
section("SECTION 6: NON-IBAN ACCOUNTS & FULL CUSTOMER UNIVERSE DECODING")
t_s = time.time()

# 6A: Classify ALL distinct accounts (ordering + beneficiary) by format pattern!
rows_6a = con.execute("""
WITH accts AS (
  SELECT ORDERING_ACCOUNT AS acct, o_cc AS cc FROM p GROUP BY 1,2
  UNION
  SELECT BENEFICIARY_ACCOUNT AS acct, b_cc AS cc FROM p GROUP BY 1,2
)
SELECT
  CASE
    WHEN regexp_matches(acct, '^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$') THEN 'IBAN_std (_FAKE_CCddBBBB<cust>)'
    WHEN regexp_matches(acct, '^_FAKE_[A-Z]{2}[0-9]+$') THEN 'FAKE_CC_digits'
    WHEN regexp_matches(acct, '^_FAKE_[0-9]+$') THEN 'FAKE_digits_only'
    WHEN regexp_matches(acct, '^_FAKE_') THEN 'FAKE_other'
    ELSE 'NO_FAKE_prefix'
  END AS fmt,
  count(*) AS n_accts,
  count(DISTINCT cc) AS n_cc,
  min(len(acct)) AS min_len,
  max(len(acct)) AS max_len,
  any_value(acct) AS sample1
FROM accts GROUP BY 1 ORDER BY 2 DESC
""").fetchall()
log("\n6A. Complete account format taxonomy across all distinct ordering + beneficiary accounts:")
print_table(["format","n_accts","n_cc","min_len","max_len","sample1"], rows_6a)

# 6B: Inspect sample non-IBAN accounts for top 15 non-IBAN countries!
rows_6b = con.execute("""
WITH non_iban AS (
  SELECT ORDERING_ACCOUNT AS acct, o_cc AS cc, ORDERING_BIC8 AS bic
  FROM p
  WHERE NOT regexp_matches(ORDERING_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')
  GROUP BY 1,2,3
)
SELECT cc, count(*) AS n_accts,
  min(len(acct)) AS min_l, max(len(acct)) AS max_l,
  min(acct) AS min_acct, max(acct) AS max_acct,
  any_value(bic) AS sample_bic
FROM non_iban GROUP BY 1 ORDER BY 2 DESC LIMIT 20
""").fetchall()
log("\n6B. Top 20 non-IBAN countries: lengths and min/max account strings:")
print_table(["cc","n_accts","min_l","max_l","min_acct","max_acct","sample_bic"], rows_6b)

# Print 5 concrete examples each for US, CN, JP, SG, HK, AU, CA, KR, IN
log("\n6C. Concrete non-IBAN account examples (account, bic, last_digits):")
rows_6c = con.execute("""
WITH x AS (
  SELECT o_cc, ORDERING_ACCOUNT AS acct, ORDERING_BIC8 AS bic,
    row_number() OVER (PARTITION BY o_cc ORDER BY ORDERING_ACCOUNT) AS rn
  FROM (SELECT DISTINCT o_cc, ORDERING_ACCOUNT, ORDERING_BIC8 FROM p WHERE o_cc IN ('US','CN','JP','SG','HK','AU','CA','KR','IN','MY'))
)
SELECT o_cc, acct, bic FROM x WHERE rn <= 3 ORDER BY 1, 2
""").fetchall()
print_table(["cc","account","bic"], rows_6c, max_rows=35)

# 6D: Test whether stripping ALL non-digits from non-IBAN accounts recovers the EXACT 0..999,999 global alphabetical customer ID!
rows_6d = con.execute("""
WITH a AS (
  SELECT DISTINCT o_cc AS cc, ORDERING_ACCOUNT AS acct,
    regexp_matches(ORDERING_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$') AS is_iban,
    CASE
      WHEN regexp_matches(ORDERING_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')
        THEN TRY_CAST(substr(ORDERING_ACCOUNT, 15) AS BIGINT)
      ELSE TRY_CAST(regexp_replace(ORDERING_ACCOUNT, '[^0-9]', '', 'g') AS BIGINT)
    END AS cid
  FROM p WHERE anom='NONE'
)
SELECT cc,
  any_value(CASE WHEN is_iban THEN 'IBAN' ELSE 'NON_IBAN' END) AS kind,
  count(*) AS n_accts,
  count(*) FILTER (WHERE cid BETWEEN 0 AND 999999) AS in_1M,
  min(cid) AS min_cid, max(cid) AS max_cid
FROM a
WHERE cc IN ('AR','AU','BR','CA','CH','CN','DE','ES','FR','GB','HK','IN','IT','JP','KR','MX','MY','NL','SG','US','ZA')
GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n6D. Global 0..999,999 Customer ID Decoding (IBAN substr(15) vs NON-IBAN strip non-digits):")
print_table(["cc","kind","n_accts","in_0_999999","min_cid","max_cid"], rows_6d, max_rows=30)

# Inspect beneficiary details & tokens format
sample_ft = con.execute("""
SELECT b_cc, BENEFICIARY_ACCOUNT, BENEFICIARY_DETAILS, BENEFICIARY_TOKENS
FROM p WHERE b_cc IN ('US','CN','JP','AU','DE') AND BENEFICIARY_TOKENS IS NOT NULL LIMIT 10
""").fetchall()
log("\n6E. Sample beneficiary accounts + details + tokens (for mirror rule test on non-IBAN):")
for r in sample_ft:
    log(f"  cc={r[0]} | acct={r[1]} | tokens={r[3]} | text={repr(r[2][:70] if r[2] else '')}")

# Build complete country-block table across ALL countries using exact decoded cid (IBAN + non-IBAN stripped digits!)
rows_6f = con.execute("""
WITH blk AS (
  SELECT o_cc AS cc,
    min(CASE WHEN regexp_matches(ORDERING_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')
             THEN TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT)
             ELSE TRY_CAST(regexp_replace(ORDERING_ACCOUNT,'[^0-9]','','g') AS BIGINT) END) AS lo,
    max(CASE WHEN regexp_matches(ORDERING_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')
             THEN TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT)
             ELSE TRY_CAST(regexp_replace(ORDERING_ACCOUNT,'[^0-9]','','g') AS BIGINT) END) AS hi
  FROM p WHERE anom='NONE'
  GROUP BY 1 HAVING count(DISTINCT ORDERING_ACCOUNT) >= 20
),
rec AS (
  SELECT DISTINCT
    BENEFICIARY_ACCOUNT AS acct,
    b_cc,
    regexp_matches(BENEFICIARY_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$') AS is_iban,
    CASE WHEN regexp_matches(BENEFICIARY_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')
         THEN TRY_CAST(substr(BENEFICIARY_ACCOUNT,15) AS BIGINT)
         ELSE TRY_CAST(regexp_replace(BENEFICIARY_ACCOUNT,'[^0-9]','','g') AS BIGINT) END AS cid,
    regexp_extract(BENEFICIARY_TOKENS, '<(?:country_code|country_name|city|post_code):([A-Z]{2})', 1) AS tok_cc
  FROM p WHERE anom='NONE' AND BENEFICIARY_TOKENS IS NOT NULL
)
SELECT
  is_iban,
  count(*) FILTER (WHERE tok_cc <> '') AS n_with_tok_cc,
  count(*) FILTER (WHERE tok_cc <> '' AND b_mir.cc IS NOT NULL) AS n_in_mir_blk,
  round(100.0*avg((b_mir.cc = tok_cc)::int) FILTER (WHERE tok_cc <> '' AND b_mir.cc IS NOT NULL), 3) AS mirror_match_pct,
  round(100.0*avg((b_cc = tok_cc)::int) FILTER (WHERE tok_cc <> ''), 3) AS bank_cc_match_pct
FROM rec
LEFT JOIN blk b_mir ON (999999 - rec.cid) BETWEEN b_mir.lo AND b_mir.hi
GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n6F. Mirror rule (999,999 - decoded_cid -> address country in TOKENS) on IBAN vs NON-IBAN payees:")
print_table(["is_iban","n_with_tok_cc","n_in_mir_blk","mirror_match%","bank_cc_match%"], rows_6f)

# Also check if non-IBAN format template is fixed per bank!
rows_6f2 = con.execute("""
WITH nb AS (
  SELECT DISTINCT ORDERING_BIC8 AS bic, ORDERING_ACCOUNT AS acct,
    regexp_replace(substr(ORDERING_ACCOUNT, 7), '[0-9]', 'D', 'g') AS tmpl
  FROM p WHERE anom='NONE' AND NOT regexp_matches(ORDERING_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')
),
bk AS (SELECT bic, count(DISTINCT tmpl) AS n_tmpls, count(*) AS n_accts FROM nb GROUP BY 1 HAVING count(*) >= 5)
SELECT count(*) AS n_noniban_banks, sum((n_tmpls=1)::int) AS single_tmpl_banks,
  round(100.0*avg((n_tmpls=1)::int), 2) AS pct_single_tmpl, max(n_tmpls) AS max_tmpls
FROM bk
""").fetchall()
log("\n6F2. Non-IBAN obfuscation template consistency per bank (replacing digits with 'D'):")
print_table(["n_noniban_banks","single_tmpl_banks","pct_single_tmpl%","max_tmpls"], rows_6f2)

# 6G: Resolve the "first customers = one per bank" discrepancy (Tab 25: 62.6-77.9% vs Junonn: 99.1%)!
rows_6g = con.execute("""
WITH ib AS (
  SELECT DISTINCT
    o_cc AS cc,
    TRY_CAST(substr(ORDERING_ACCOUNT, 11, 4) AS INT) AS bank_num,
    TRY_CAST(substr(ORDERING_ACCOUNT, 15) AS BIGINT) AS cust_id,
    ORDERING_BIC8 AS bic
  FROM p
  WHERE anom='NONE' AND regexp_matches(ORDERING_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')
    AND o_cc IN ('DE','FR','GB','ES','IT','NL')
),
stats_cc AS (
  SELECT cc, min(cust_id) AS min_cid, max(bank_num) AS max_bn, count(DISTINCT bank_num) AS n_bks
  FROM ib GROUP BY 1
),
first_blk AS (
  SELECT ib.cc, ib.cust_id, ib.bank_num, (ib.cust_id - s.min_cid + 1) AS offset_cid, s.max_bn, s.n_bks,
    lag(ib.bank_num) OVER (PARTITION BY ib.cc ORDER BY ib.cust_id) AS prev_bn
  FROM ib JOIN stats_cc s USING(cc)
  WHERE ib.cust_id < s.min_cid + s.max_bn
)
SELECT cc, any_value(n_bks) AS n_banks, any_value(max_bn) AS max_bank_num,
  count(*) AS n_accts_in_first_zone,
  count(DISTINCT cust_id) AS n_distinct_cids,
  round(100.0*avg((bank_num = offset_cid)::int), 2) AS exact_eq_offset_pct,
  round(100.0*avg((bank_num >= prev_bn)::int) FILTER (WHERE prev_bn IS NOT NULL), 2) AS monotone_nondec_pct,
  round(100.0*avg((bank_num > prev_bn)::int) FILTER (WHERE prev_bn IS NOT NULL), 2) AS strictly_inc_pct
FROM first_blk GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n6G. Resolving 'first customers = one per bank' (Tab 25 62.6-77.9% vs Junonn 99.1%):")
print_table(["cc","n_bks","max_bn","n_accts_1st","n_dist_cid","eq_offset%","monotone%","strict_inc%"], rows_6g)

# Inspect first 15 accounts of DE to see exact mechanism!
de_first = con.execute("""
SELECT DISTINCT
  TRY_CAST(substr(ORDERING_ACCOUNT, 15) AS BIGINT) AS cid,
  TRY_CAST(substr(ORDERING_ACCOUNT, 11, 4) AS INT) AS bnum,
  ORDERING_BIC8 AS bic, ORDERING_TYPE AS typ
FROM p
WHERE o_cc='DE' AND regexp_matches(ORDERING_ACCOUNT, '^_FAKE_DE[0-9]{2}[0-9]{4}[0-9]+$')
ORDER BY 1 LIMIT 20
""").fetchall()
log("  First 20 DE accounts (cid, bank_num, bic, type):")
print_table(["cid","bnum","bic","type"], de_first)

log(f"[Section 6 finished in {time.time()-t_s:.1f}s]")

# ==============================================================================
# SECTION 7: SHARED MULE POOL COMPOSITION & ANOMALY MECHANICS (Station 7)
# ==============================================================================
section("SECTION 7: SHARED MULE POOL & ANOMALY MECHANICS (Station 7)")
t_s = time.time()

# 7A: Shared mule pool B/C composition vs each scam type's B/C receiver mix!
rows_7a = con.execute("""
WITH mules AS (
  SELECT BENEFICIARY_ACCOUNT AS acct,
    any_value(BENEFICIARY_TYPE) AS btype,
    count(DISTINCT BENEFICIARY_TYPE) AS n_types,
    count(*) FILTER (WHERE anom='ROMANCE_SCAM') AS n_rom,
    count(*) FILTER (WHERE anom='CEO_SCAM') AS n_ceo,
    count(*) FILTER (WHERE anom='ACCOUNT_REPLACEMENT_SCAM') AS n_ars,
    count(*) FILTER (WHERE anom='NONE') AS n_norm
  FROM p
  WHERE BENEFICIARY_ACCOUNT IN (
    SELECT DISTINCT BENEFICIARY_ACCOUNT FROM p
    WHERE anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM')
  )
  GROUP BY 1
)
SELECT
  'All 1,068 unique mule accounts' AS grp,
  count(*) AS n,
  round(100.0*avg((btype='B')::int), 2) AS pct_B,
  round(100.0*avg((btype='C')::int), 2) AS pct_C,
  sum((n_types>1)::int) AS mixed_type,
  sum((n_norm>0)::int) AS also_in_normal
FROM mules
UNION ALL
SELECT 'Mules seen in ROMANCE_SCAM (unique accts)', count(*), round(100.0*avg((btype='B')::int),2), round(100.0*avg((btype='C')::int),2), 0, sum((n_norm>0)::int) FROM mules WHERE n_rom>0
UNION ALL
SELECT 'Mules seen in CEO_SCAM (unique accts)', count(*), round(100.0*avg((btype='B')::int),2), round(100.0*avg((btype='C')::int),2), 0, sum((n_norm>0)::int) FROM mules WHERE n_ceo>0
UNION ALL
SELECT 'Mules seen in ACCOUNT_REPLACEMENT (unique)', count(*), round(100.0*avg((btype='B')::int),2), round(100.0*avg((btype='C')::int),2), 0, sum((n_norm>0)::int) FROM mules WHERE n_ars>0
""").fetchall()
log("\n7A. Shared mule pool B/C composition (unique accounts vs payment-weighted by scam type):")
print_table(["group","n","pct_B%","pct_C%","mixed_type","also_normal"], rows_7a)

rows_7a2 = con.execute("""
SELECT anom, count(*) AS n_tx,
  round(100.0*avg((ORDERING_TYPE='B')::int), 2) AS sender_B_pct,
  round(100.0*avg((BENEFICIARY_TYPE='B')::int), 2) AS payee_B_pct,
  round(100.0*avg((BENEFICIARY_TYPE='C')::int), 2) AS payee_C_pct,
  round(100.0*avg((ORDERING_TYPE='C' AND BENEFICIARY_TYPE='C')::int), 2) AS CC_pct,
  round(100.0*avg((ORDERING_TYPE='C' AND BENEFICIARY_TYPE='B')::int), 2) AS CB_pct,
  round(100.0*avg((ORDERING_TYPE='B' AND BENEFICIARY_TYPE='C')::int), 2) AS BC_pct,
  round(100.0*avg((ORDERING_TYPE='B' AND BENEFICIARY_TYPE='B')::int), 2) AS BB_pct
FROM p WHERE anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM','NONE')
GROUP BY 1 ORDER BY 1
""").fetchall()
print_table(["anom","n_tx","send_B%","pay_B%","pay_C%","CC%","CB%","BC%","BB%"], rows_7a2)

# Check if mule B accounts receive MORE payments per account in ACCOUNT_REPLACEMENT_SCAM vs CEO/ROMANCE!
rows_7a3 = con.execute("""
WITH m AS (
  SELECT anom, BENEFICIARY_ACCOUNT AS acct, any_value(BENEFICIARY_TYPE) AS bt, count(*) AS cnt
  FROM p WHERE anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM')
  GROUP BY 1,2
)
SELECT anom, bt, count(*) AS n_accts, sum(cnt) AS n_tx, round(avg(cnt), 3) AS tx_per_acct
FROM m GROUP BY 1,2 ORDER BY 1,2
""").fetchall()
log("  Mule activity by (scam type, mule B/C type):")
print_table(["anom","mule_type","n_accts","n_tx","tx_per_acct"], rows_7a3)

# 7B: DUPLICATE_PAYMENT: B vs C time gaps, copy counts, and exact gap distribution!
dup_rows = con.execute("""
SELECT FILE_ROW, EPOCH_SECONDS, ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, ORDERING_TYPE, BENEFICIARY_TYPE,
  USD_AMOUNT, CURRENCY_CODE, BIC8_PATH, TOTAL_DURATION
FROM po WHERE anom='DUPLICATE_PAYMENT' ORDER BY FILE_ROW
""").fetchall()
# Segment into contiguous FILE_ROW blocks
dup_blocks = []
cur = [dup_rows[0]]
for r in dup_rows[1:]:
    if r[0] == cur[-1][0] + 1 and r[2] == cur[-1][2]:
        cur.append(r)
    else:
        dup_blocks.append(cur)
        cur = [r]
dup_blocks.append(cur)

copy_counts = defaultdict(int)
spans_B, spans_C = [], []
gaps_B, gaps_C = [], []
rel_offsets_B, rel_offsets_C = [], []
same_path_cnt, same_dur_cnt, same_amt_cnt = 0, 0, 0
for blk in dup_blocks:
    k = len(blk)
    copy_counts[k] += 1
    ts = sorted([r[1] for r in blk])
    span = ts[-1] - ts[0]
    ot = blk[0][4]
    if ot == 'B':
        spans_B.append(span)
        gaps_B.extend([ts[i+1]-ts[i] for i in range(k-1)])
        rel_offsets_B.extend([t - ts[0] for t in ts[1:]])
    else:
        spans_C.append(span)
        gaps_C.extend([ts[i+1]-ts[i] for i in range(k-1)])
        rel_offsets_C.extend([t - ts[0] for t in ts[1:]])
    if len({r[8] for r in blk}) == 1: same_path_cnt += 1
    if len({r[9] for r in blk}) == 1: same_dur_cnt += 1
    if len({r[6] for r in blk}) == 1: same_amt_cnt += 1

log(f"\n7B. DUPLICATE_PAYMENT exact mechanics ({len(dup_rows)} rows, {len(dup_blocks)} contiguous blocks):")
log(f"  Copy-count distribution: {dict(sorted(copy_counts.items()))}")
log(f"  Identical across copies: amount={same_amt_cnt}/{len(dup_blocks)}, path={same_path_cnt}/{len(dup_blocks)}, duration={same_dur_cnt}/{len(dup_blocks)}")
sB, sC = np.array(spans_B), np.array(spans_C)
gB, gC = np.array(gaps_B), np.array(gaps_C)
oB, oC = np.array(rel_offsets_B), np.array(rel_offsets_C)
log(f"  Business blocks (n={len(sB)}): span med={np.median(sB):.1f}s, mean={sB.mean():.1f}s, max={sB.max()}s | offset-from-first (n={len(oB)}) med={np.median(oB):.1f}s, mean={oB.mean():.1f}s, max={oB.max()}s")
log(f"  Consumer blocks (n={len(sC)}): span med={np.median(sC):.1f}s, mean={sC.mean():.1f}s, max={sC.max()}s | offset-from-first (n={len(oC)}) med={np.median(oC):.1f}s, mean={oC.mean():.1f}s, max={oC.max()}s")
mw_span = stats.mannwhitneyu(sB, sC)
ks_span = stats.ks_2samp(sB, sC)
mw_off = stats.mannwhitneyu(oB, oC)
ks_off = stats.ks_2samp(oB, oC)
log(f"  B vs C span test: Mann-Whitney p={mw_span.pvalue:.4g}, KS D={ks_span.statistic:.4f} (p={ks_span.pvalue:.4g})")
log(f"  B vs C offset-from-first test: Mann-Whitney p={mw_off.pvalue:.4g}, KS D={ks_off.statistic:.4f} (p={ks_off.pvalue:.4g})")
all_off = np.concatenate([oB, oC])
all_gap = np.concatenate([gB, gC])
k2_gaps = np.array([sorted([r[1] for r in blk])[1] - sorted([r[1] for r in blk])[0] for blk in dup_blocks if len(blk) == 2])
log(f"  k=2 exact gap (n={len(k2_gaps)}): mean={k2_gaps.mean():.1f}s, med={np.median(k2_gaps):.1f}s, max={k2_gaps.max()}s, KS vs U[0,7200] p={stats.kstest(k2_gaps, stats.uniform.cdf, args=(0,7200)).pvalue:.4g}, KS vs Expon p={stats.kstest(k2_gaps, stats.expon.cdf, args=(0,k2_gaps.mean())).pvalue:.4g}")
log(f"  Pooled offset-from-first (n={len(all_off)}): quantiles [0,10,25,50,75,90,100]% = {[round(x,1) for x in np.percentile(all_off,[0,10,25,50,75,90,100])]}")
log(f"  Pooled offset KS vs Uniform[0, 7200]: D={stats.kstest(all_off, stats.uniform.cdf, args=(0,7200)).statistic:.4f} (p={stats.kstest(all_off, stats.uniform.cdf, args=(0,7200)).pvalue:.4g})")
log(f"  Pooled inter-copy gap (n={len(all_gap)}): mean={all_gap.mean():.1f}s, med={np.median(all_gap):.1f}s, KS vs Uniform[0,7200] p={stats.kstest(all_gap,stats.uniform.cdf,args=(0,7200)).pvalue:.4g}, KS vs Expon p={stats.kstest(all_gap,stats.expon.cdf,args=(0,all_gap.mean())).pvalue:.4g}")

# 7C: FAT_FINGER_MISTAKE: (a) Deconvolution of log10(amount/expected), (b) Algebraic USD decimal-zero solver, (c) 0-decimal JPY/KRW!
log("\n7C. FAT_FINGER_MISTAKE exact multiplier recovery:")
# (a) Expected amount per row using sender account mean (if >=5 normal tx) else country+tier+party model!
ff_data = con.execute("""
WITH acct_m AS (
  SELECT ORDERING_ACCOUNT AS acct, avg(ln(USD_AMOUNT)) AS m_ln, count(*) AS n
  FROM p WHERE anom='NONE' AND USD_AMOUNT > 0 GROUP BY 1
),
ff AS (
  SELECT p.USD_AMOUNT AS a, p.CURRENCY_CODE AS ccy,
    ln(p.USD_AMOUNT) AS y,
    CASE WHEN am.n >= 5 THEN am.m_ln
         ELSE ca.alpha + 1.0*bt.high_tier + 2.0*(p.ORDERING_TYPE='B')::int + 2.0*(p.BENEFICIARY_TYPE='B')::int END AS exp_ln,
    (am.n >= 5) AS used_acct
  FROM p
  LEFT JOIN acct_m am ON am.acct = p.ORDERING_ACCOUNT
  LEFT JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
  LEFT JOIN cc_alpha ca ON ca.o_cc = p.o_cc
  WHERE p.anom='FAT_FINGER_MISTAKE' AND p.USD_AMOUNT > 0
)
SELECT (y - exp_ln)/ln(10.0) AS d10, used_acct, ccy, a FROM ff WHERE exp_ln IS NOT NULL
""").fetchall()
d10_all = np.array([r[0] for r in ff_data])
d10_acct = np.array([r[0] for r in ff_data if r[1]])
# Also get empirical normal residual std in log10 units for accounts with >=5 tx!
norm_d10_sd = acct_var[2] / math.log(10.0)
log(f"  Total fat-finger rows scored: {len(d10_all)} (using account mean: {len(d10_acct)}, normal within-acct SD in log10 = {norm_d10_sd:.4f})")

# Fit exact Gaussian mixture with fixed means k in {-3,-2,-1,0,1,2,3,4} and fixed SD = norm_d10_sd (EM for weights ONLY!)
ks_grid = np.array([-3, -2, -1, 0, 1, 2, 3, 4], dtype=np.float64)
# Build likelihood matrix L[i, m] = Normal(d10_acct[i] | k_m, sd_est)
# Also allow sd to be estimated freely (since fat-finger might also add minor variance)
w = np.ones(len(ks_grid)) / len(ks_grid)
sd_em = norm_d10_sd
for _ in range(200):
    L = stats.norm.pdf(d10_acct[:, None], loc=ks_grid[None, :], scale=sd_em)
    P = L * w[None, :]
    P /= (P.sum(axis=1, keepdims=True) + 1e-300)
    w = P.mean(axis=0)
log(f"  EM deconvolution on n={len(d10_acct)} (fixed within-acct SD={norm_d10_sd:.4f} log10):")
for k_val, w_val in zip(ks_grid, w):
    log(f"    k = {int(k_val):+d}: weight = {100*w_val:6.2f}%")

# Also check EM with free SD (to see if empirical SD matches within-acct SD)
w2 = np.ones(len(ks_grid)) / len(ks_grid)
sd2 = norm_d10_sd
for _ in range(200):
    L = stats.norm.pdf(d10_acct[:, None], loc=ks_grid[None, :], scale=sd2)
    P = L * w2[None, :]
    P /= (P.sum(axis=1, keepdims=True) + 1e-300)
    w2 = P.mean(axis=0)
    sd2 = math.sqrt(np.sum(P * (d10_acct[:, None] - ks_grid[None, :])**2) / len(d10_acct))
log(f"  EM deconvolution with free SD (fitted SD={sd2:.4f} log10 vs normal {norm_d10_sd:.4f}):")
for k_val, w_val in zip(ks_grid, w2):
    log(f"    k = {int(k_val):+d}: weight = {100*w_val:6.2f}%")

# (b) Exact USD trailing-zero transition test for fat-finger!
usd_ff_tz = con.execute("""
WITH u AS (
  SELECT anom, CAST(round(USD_AMOUNT*100) AS BIGINT) AS c
  FROM p WHERE CURRENCY_CODE='USD' AND anom IN ('NONE','FAT_FINGER_MISTAKE') AND USD_AMOUNT >= 0.01
),
t AS (
  SELECT anom, len(CAST(c AS VARCHAR)) - len(rtrim(CAST(c AS VARCHAR),'0')) AS tz FROM u
)
SELECT anom, count(*) AS n,
  round(100.0*avg((tz=0)::int), 2) AS tz0_cents,
  round(100.0*avg((tz=1)::int), 2) AS tz1_tenth,
  round(100.0*avg((tz=2)::int), 2) AS tz2_whole1,
  round(100.0*avg((tz=3)::int), 2) AS tz3_10,
  round(100.0*avg((tz=4)::int), 2) AS tz4_100,
  round(100.0*avg((tz>=5)::int), 2) AS tz5_1k,
  round(100.0*avg((tz>=2)::int), 2) AS whole_all
FROM t GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n  7C(b) Exact USD trailing-zero distribution (normal vs FAT_FINGER_MISTAKE):")
print_table(["anom","n","tz=0%","tz=1%","tz=2%","tz=3%","tz=4%","tz>=5%","whole(>=2)%"], usd_ff_tz)

# Solve algebraically for P(k<0), P(k=1), P(k>=2) from exact (tz=0, tz=1, tz>=2) transition matrix!
# Under Order A (slip AFTER rounding, rounded to 2 decimals):
# Compute exact empirical transition probabilities by shifting 200k real normal USD payments by each k in {-2,-1,1,2,3,4}!
usd_norm_samp = con.execute("SELECT USD_AMOUNT FROM p WHERE anom='NONE' AND CURRENCY_CODE='USD' AND USD_AMOUNT>=1 USING SAMPLE 200000 ROWS").fetchnumpy()["USD_AMOUNT"]
ff_usd_obs = con.execute("SELECT USD_AMOUNT FROM p WHERE anom='FAT_FINGER_MISTAKE' AND CURRENCY_CODE='USD' AND USD_AMOUNT>=0.01").fetchnumpy()["USD_AMOUNT"]
def tz_vec(arr):
    c = np.round(arr * 100).astype(np.int64)
    out = np.zeros(6)
    out[0] = np.mean(c % 10 != 0)
    out[1] = np.mean((c % 10 == 0) & (c % 100 != 0))
    out[2] = np.mean((c % 100 == 0) & (c % 1000 != 0))
    out[3] = np.mean((c % 1000 == 0) & (c % 10000 != 0))
    out[4] = np.mean((c % 10000 == 0) & (c % 100000 != 0))
    out[5] = np.mean(c % 100000 == 0)
    return out

obs_v = tz_vec(ff_usd_obs)
log("  Exact empirical trailing-zero vectors [tz0, tz1, tz2, tz3, tz4, tz>=5] under slip-AFTER-rounding for each k:")
T_cols = []
k_test = [-2, -1, 1, 2, 3, 4]
for kv in k_test:
    v = tz_vec(np.round(usd_norm_samp * (10.0 ** kv), 2))
    T_cols.append(v)
    log(f"    k={kv:+d}: {[round(100*x,2) for x in v]}")
log(f"    OBS : {[round(100*x,2) for x in obs_v]} (n={len(ff_usd_obs)})")
T_mat = np.column_stack(T_cols) # 6 x 6
# Check exact prediction of uniform {-2,1,2,3,4} vs EM weights!
w_unif5 = np.array([0.2, 0.0, 0.2, 0.2, 0.2, 0.2])
pred_u5 = T_mat @ w_unif5
log(f"    Pred Uniform{{-2,+1,+2,+3,+4}}: {[round(100*x,2) for x in pred_u5]}  (chi2={len(ff_usd_obs)*np.sum((obs_v-pred_u5)**2/pred_u5):.2f}, df=5)")
w_em6 = np.array([w[1], w[2], w[4], w[5], w[6], w[7]])
w_em6 /= w_em6.sum()
pred_em = T_mat @ w_em6
log(f"    Pred EM-weights {dict(zip(k_test, np.round(w_em6,3)))}: {[round(100*x,2) for x in pred_em]}  (chi2={len(ff_usd_obs)*np.sum((obs_v-pred_em)**2/pred_em):.2f})")

# NNLS directly on the trailing-zero vector (purely from digit patterns!)
w_nnls, _ = optimize.nnls(T_mat, obs_v)
w_nnls /= w_nnls.sum()
pred_nnls = T_mat @ w_nnls
log(f"    NNLS digit-only fit: {dict(zip(k_test, np.round(w_nnls,3)))} -> {[round(100*x,2) for x in pred_nnls]} (chi2={len(ff_usd_obs)*np.sum((obs_v-pred_nnls)**2/np.maximum(pred_nnls,1e-9)):.2f})")

# Diagnostic: USD fat-finger trailing zeros BY log10 residual bucket (checks if k=+3/+4 are capped or rounded differently!)
ff_usd_b = con.execute("""
WITH acct_m AS (SELECT ORDERING_ACCOUNT AS acct, avg(ln(USD_AMOUNT)) AS m_ln, count(*) AS n FROM p WHERE anom='NONE' AND USD_AMOUNT>0 GROUP BY 1),
u AS (
  SELECT p.USD_AMOUNT AS a, CAST(round(p.USD_AMOUNT*100) AS BIGINT) AS c,
    CAST(round((ln(p.USD_AMOUNT) - am.m_ln)/ln(10.0)) AS INT) AS k_est
  FROM p JOIN acct_m am ON am.acct=p.ORDERING_ACCOUNT AND am.n>=5
  WHERE p.anom='FAT_FINGER_MISTAKE' AND p.CURRENCY_CODE='USD' AND p.USD_AMOUNT>=0.01
),
t AS (SELECT k_est, a, len(CAST(c AS VARCHAR)) - len(rtrim(CAST(c AS VARCHAR),'0')) AS tz FROM u)
SELECT k_est, count(*) AS n, round(median(a),2) AS med_usd,
  round(100*avg((tz=0)::int),1) AS tz0, round(100*avg((tz=1)::int),1) AS tz1,
  round(100*avg((tz=2)::int),1) AS tz2, round(100*avg((tz=3)::int),1) AS tz3,
  round(100*avg((tz=4)::int),1) AS tz4, round(100*avg((tz>=5)::int),1) AS tz5p
FROM t WHERE k_est BETWEEN -3 AND 5 GROUP BY 1 ORDER BY 1
""").fetchall()
log("  USD fat-finger trailing zeros by estimated k_est = round(log10(amt/acct_mean)):")
print_table(["k_est","n","med_usd","tz0%","tz1%","tz2%","tz3%","tz4%","tz5+%"], ff_usd_b)

# Print 20 concrete USD fat-finger rows (amt, acct_mean_usd, k_est) to inspect exact digit structure!
ff_usd_ex = con.execute("""
WITH acct_m AS (SELECT ORDERING_ACCOUNT AS acct, exp(avg(ln(USD_AMOUNT))) AS geo_m, count(*) AS n FROM p WHERE anom='NONE' AND USD_AMOUNT>0 GROUP BY 1)
SELECT p.USD_AMOUNT, round(am.geo_m, 2) AS geo_m, round(log10(p.USD_AMOUNT/am.geo_m), 2) AS d10
FROM p JOIN acct_m am ON am.acct=p.ORDERING_ACCOUNT AND am.n>=20
WHERE p.anom='FAT_FINGER_MISTAKE' AND p.CURRENCY_CODE='USD'
ORDER BY p.USD_AMOUNT DESC LIMIT 25
""").fetchall()
log("  Top 25 largest USD fat-finger amounts (exact USD_AMOUNT, sender usual geo_mean, log10 ratio):")
print_table(["usd_amount","usual_geo_m","log10_ratio"], ff_usd_ex)

# (c) Check JPY & KRW fat-finger rows (counts & median ratio)
jpy_ff = con.execute("""
SELECT CURRENCY_CODE, anom, count(*) AS n,
  round(median(USD_AMOUNT), 2) AS med_usd,
  round(avg(ln(USD_AMOUNT)), 3) AS mean_ln
FROM p WHERE CURRENCY_CODE IN ('JPY','KRW') AND anom IN ('NONE','FAT_FINGER_MISTAKE')
GROUP BY 1,2 ORDER BY 1,2
""").fetchall()
log("\n  7C(c) 0-decimal currencies (JPY, KRW) fat-finger vs normal:")
print_table(["ccy","anom","n","med_usd","mean_ln"], jpy_ff)

# 7D: CEO_SCAM exact 2-component Gaussian mixture & cluster forensics!
ceo_rows = con.execute("""
SELECT ln(USD_AMOUNT) AS y, USD_AMOUNT AS a, CURRENCY_CODE AS ccy, o_cc, b_cc,
  ORDERING_TYPE, BENEFICIARY_TYPE, ORDERING_BIC8, BENEFICIARY_ACCOUNT,
  extract('week' FROM ts) AS wk
FROM p WHERE anom='CEO_SCAM' AND USD_AMOUNT > 0
""").fetchall()
ceo_y = np.array([r[0] for r in ceo_rows]).reshape(-1, 1)
log(f"\n7D. CEO_SCAM Gaussian Mixture Modeling (n={len(ceo_y)}):")
for nc in [1, 2, 3]:
    gm = GaussianMixture(n_components=nc, random_state=42, n_init=20).fit(ceo_y)
    log(f"  {nc}-component GMM: LL={gm.score(ceo_y)*len(ceo_y):.2f}, BIC={gm.bic(ceo_y):.2f}, AIC={gm.aic(ceo_y):.2f}")
    order = np.argsort(gm.means_.ravel())
    for idx in order:
        mu = gm.means_.ravel()[idx]; sd = math.sqrt(gm.covariances_.ravel()[idx]); wt = gm.weights_[idx]
        log(f"    comp: weight={wt:.4f}, mu_ln={mu:.4f} (median=${math.exp(mu):,.0f}), sd_ln={sd:.4f}")

gm2 = GaussianMixture(n_components=2, random_state=42, n_init=20).fit(ceo_y)
hi_idx = int(np.argmax(gm2.means_.ravel()))
hi_prob = gm2.predict_proba(ceo_y)[:, hi_idx]
in_cl = hi_prob > 0.5
log(f"  High cluster (posterior > 0.5): n={in_cl.sum()} / {len(ceo_y)} ({100*in_cl.mean():.2f}%)")
# Check USD vs non-USD spread inside the high cluster!
usd_mask = np.array([r[2] == 'USD' for r in ceo_rows])
log(f"  High cluster USD (n={(in_cl & usd_mask).sum()}): median=${np.median([ceo_rows[i][1] for i in range(len(ceo_rows)) if in_cl[i] and usd_mask[i]]):,.0f}, sd_ln={ceo_y[in_cl & usd_mask].std():.4f}")
log(f"  High cluster non-USD (n={(in_cl & ~usd_mask).sum()}): median=${np.median([ceo_rows[i][1] for i in range(len(ceo_rows)) if in_cl[i] and not usd_mask[i]]):,.0f}, sd_ln={ceo_y[in_cl & ~usd_mask].std():.4f}")

# Check sender bank tier & sender activity & mule overlap for CEO cluster vs non-cluster!
con.execute("""
CREATE TEMP TABLE ceo_cl AS
SELECT *, (USD_AMOUNT BETWEEN 2.5e6 AND 12e6)::int AS is_cluster
FROM p WHERE anom='CEO_SCAM'
""")
ceo_f = con.execute("""
WITH act AS (SELECT ORDERING_ACCOUNT AS acct, count(*) AS n_norm, avg(ln(USD_AMOUNT)) AS m_ln FROM p WHERE anom='NONE' GROUP BY 1),
mule_overlap AS (SELECT DISTINCT BENEFICIARY_ACCOUNT AS acct FROM p WHERE anom IN ('ROMANCE_SCAM','ACCOUNT_REPLACEMENT_SCAM'))
SELECT c.is_cluster, count(*) AS n,
  round(100.0*avg(bt.high_tier), 1) AS pct_high_tier_bank,
  round(median(coalesce(a.n_norm, 0)), 1) AS med_sender_norm_tx,
  round(exp(avg(a.m_ln)), 0) AS geo_sender_usual_usd,
  round(100.0*avg((c.BENEFICIARY_TYPE='C')::int), 1) AS pct_payee_C,
  round(100.0*avg((mo.acct IS NOT NULL)::int), 1) AS pct_shared_mule,
  round(100.0*avg((c.o_cc IN ('US','DE','GB','FR','CH'))::int), 1) AS pct_big5_sender,
  round(100.0*avg((c.CURRENCY_CODE='USD')::int), 1) AS pct_usd
FROM ceo_cl c
LEFT JOIN bank_tier bt ON bt.ob = c.ORDERING_BIC8
LEFT JOIN act a ON a.acct = c.ORDERING_ACCOUNT
LEFT JOIN mule_overlap mo ON mo.acct = c.BENEFICIARY_ACCOUNT
GROUP BY 1 ORDER BY 1
""").fetchall()
print_table(["is_cluster","n","hi_tier%","med_act","usual_usd","pay_C%","shared_mule%","big5%","usd%"], ceo_f)
con.execute("DROP TABLE ceo_cl")

# 7E: CUSTOMER_RECALL — Systematic 20-feature battery with Bonferroni correction!
log("\n7E. CUSTOMER_RECALL 20-feature statistical battery (317 rows vs 200k random normal baseline):")

rec_p = con.execute("""
WITH act AS (SELECT ORDERING_ACCOUNT AS acct, count(*) AS n_norm FROM p WHERE anom='NONE' GROUP BY 1),
mules AS (SELECT DISTINCT BENEFICIARY_ACCOUNT AS acct FROM p WHERE anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM'))
SELECT
  (p.anom='CUSTOMER_RECALL')::int AS is_rec,
  ln(p.USD_AMOUNT) AS ln_amt,
  (abs(p.USD_AMOUNT - round(p.USD_AMOUNT)) < 1e-6)::int AS is_whole,
  p.TOTAL_DURATION AS dur,
  p.PARTICIPANT_COUNT AS pc,
  p.path_len,
  p.has_gap::int AS has_gap,
  (p.TRANSACTION_TYPE_CODE='Direct')::int AS is_direct,
  (p.TRANSACTION_TYPE_CODE='Covered')::int AS is_covered,
  (p.CURRENCY_CODE='USD')::int AS is_usd,
  (p.CURRENCY_CODE = hc.hc)::int AS is_home_ccy,
  (p.ORDERING_TYPE='B')::int AS is_Bo,
  (p.BENEFICIARY_TYPE='B')::int AS is_Bb,
  (p.first_hop <> p.ORDERING_BIC8)::int AS start_sw,
  (split_part(p.BIC8_PATH,';',p.path_len) <> p.BENEFICIARY_BIC8)::int AS end_sw,
  coalesce(act.n_norm, 0) AS sender_act,
  (mules.acct IS NOT NULL)::int AS is_mule,
  p.EPOCH_SECONDS AS epoch,
  extract('dow' FROM p.ts) AS dow,
  extract('hour' FROM p.ts) AS utc_hr,
  coalesce(bt.high_tier, -1) AS bank_tier,
  coalesce(bs.is_slow::int, -1) AS bank_slow,
  (p.o_cc = p.b_cc)::int AS same_cc,
  p.CURRENCY_CONVERSION_COUNT AS n_fx
FROM p
LEFT JOIN home_ccy hc ON hc.cc = p.first_cc
LEFT JOIN act ON act.acct = p.ORDERING_ACCOUNT
LEFT JOIN mules ON mules.acct = p.BENEFICIARY_ACCOUNT
LEFT JOIN bank_tier bt ON bt.ob = p.ORDERING_BIC8
LEFT JOIN bank_speed bs ON bs.b = p.ORDERING_BIC8
WHERE p.anom='CUSTOMER_RECALL' OR (p.anom='NONE' AND hash(p.ORDERING_ACCOUNT, p.EPOCH_SECONDS) % 50 = 0)
""").fetchnumpy()

is_rec = rec_p["is_rec"] == 1
n_rec = int(is_rec.sum())
n_bas = int((~is_rec).sum())
log(f"  Recall n={n_rec}, Normal baseline sample n={n_bas:,}")

# Also test FILE_ROW directly from po!
fr_rec = con.execute("SELECT FILE_ROW FROM po WHERE anom='CUSTOMER_RECALL'").fetchnumpy()["FILE_ROW"]
ks_fr = stats.kstest(fr_rec / 10_000_000.0, stats.uniform.cdf)

feat_tests = [
    ("ln_amt", "cont"), ("is_whole", "bin"), ("dur", "cont"), ("pc", "cont"),
    ("path_len", "cont"), ("has_gap", "bin"), ("is_direct", "bin"), ("is_covered", "bin"),
    ("is_usd", "bin"), ("is_home_ccy", "bin"), ("is_Bo", "bin"), ("is_Bb", "bin"),
    ("start_sw", "bin"), ("end_sw", "bin"), ("sender_act", "cont"), ("is_mule", "bin"),
    ("epoch", "cont"), ("dow", "cont"), ("utc_hr", "cont"), ("bank_tier", "bin_valid"),
    ("bank_slow", "bin_valid"), ("same_cc", "bin"), ("n_fx", "cont"),
]
n_tests = len(feat_tests) + 1
test_res = []
for fname, ftype in feat_tests:
    x = rec_p[fname]
    if ftype == "bin_valid":
        v = x >= 0
        x1, x0 = x[is_rec & v], x[(~is_rec) & v]
        ftype = "bin"
    else:
        x1, x0 = x[is_rec], x[~is_rec]
    m1, m0 = float(np.mean(x1)), float(np.mean(x0))
    if ftype == "bin":
        # 2x2 chi2 / Fisher-like z-test
        k1, n1, k0, n0 = int(x1.sum()), len(x1), int(x0.sum()), len(x0)
        p_pool = (k1 + k0) / (n1 + n0)
        se = math.sqrt(p_pool * (1 - p_pool) * (1/n1 + 1/n0)) if 0 < p_pool < 1 else 1e-9
        z = (m1 - m0) / se
        pval = 2 * stats.norm.sf(abs(z))
        test_res.append((fname, m1, m0, m1 - m0, pval, min(1.0, pval * n_tests), "z-test"))
    else:
        mw = stats.mannwhitneyu(x1, x0)
        ks = stats.ks_2samp(x1, x0)
        pval = min(mw.pvalue, ks.pvalue)
        test_res.append((fname, m1, m0, m1 - m0, pval, min(1.0, pval * n_tests), f"MW/KS(D={ks.statistic:.3f})"))

test_res.append(("FILE_ROW (0..1)", float(fr_rec.mean()/1e7), 0.5, float(fr_rec.mean()/1e7 - 0.5), ks_fr.pvalue, min(1.0, ks_fr.pvalue * n_tests), f"KS(D={ks_fr.statistic:.3f})"))
test_res.sort(key=lambda r: r[4])
print_table(["feature","recall_mean","normal_mean","diff","raw_p","bonf_p","test"], test_res)
log(f"  Minimum Bonferroni-adjusted p across {n_tests} features: {test_res[0][5]:.4f} (feature: {test_res[0][0]})")
log(f"  Power note (n=317): 80% power at alpha=0.05 detects ~0.16 SD continuous shift or ~7.8pp shift on a 50% binary feature.")
log(f"[Section 7 finished in {time.time()-t_s:.1f}s]")

# ==============================================================================
# SECTION 8: COVERED PAIR SELECTION EXACT RULE (V4 Upgrade)
# ==============================================================================
section("SECTION 8: COVERED PAIR SELECTION EXACT RULE (All 322,631 Pairs)")
t_s = time.time()

# Build complete directed bank-pair table for all pairs with >=1 non-direct payment (clean endpoints, no gap)
con.execute("""
CREATE TEMP TABLE c_pairs AS
WITH clean AS (
  SELECT ORDERING_BIC8 AS ob, BENEFICIARY_BIC8 AS bb, o_cc, b_cc, path_len, TRANSACTION_TYPE_CODE AS tt
  FROM p
  WHERE anom='NONE' AND NOT has_gap
    AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8
    AND split_part(BIC8_PATH,';',path_len)=BENEFICIARY_BIC8
),
pr AS (
  SELECT ob, bb, any_value(o_cc) AS o_cc, any_value(b_cc) AS b_cc,
    count(*) AS n_all,
    count(*) FILTER (WHERE path_len=2) AS n_dir,
    count(*) FILTER (WHERE path_len>=3) AS n_nd,
    bool_or(tt='Covered')::int AS cov
  FROM clean GROUP BY 1,2
),
ob_stat AS (
  SELECT ob, count(*) AS ob_deg, sum(n_all) AS ob_vol,
    avg(cov) FILTER (WHERE n_nd>=1) AS ob_cov_rate,
    sum(cov) FILTER (WHERE n_nd>=1) AS ob_cov_cnt,
    count(*) FILTER (WHERE n_nd>=1) AS ob_nd_deg
  FROM pr GROUP BY 1
),
bb_stat AS (
  SELECT bb, count(*) AS bb_deg, sum(n_all) AS bb_vol,
    avg(cov) FILTER (WHERE n_nd>=1) AS bb_cov_rate
  FROM pr GROUP BY 1
)
SELECT
  pr.ob, pr.bb, pr.cov, pr.n_all, pr.n_dir, pr.n_nd,
  ln(pr.n_all) AS ln_n_all,
  (pr.o_cc = pr.b_cc)::int AS same_cc,
  (ho.hc = hb.hc)::int AS same_zone,
  os.ob_deg, ln(os.ob_vol) AS ln_ob_vol, os.ob_cov_rate, os.ob_nd_deg,
  bs.bb_deg, ln(bs.bb_vol) AS ln_bb_vol, bs.bb_cov_rate,
  coalesce(bso.is_slow::int, -1) AS ob_slow,
  coalesce(bsb.is_slow::int, -1) AS bb_slow,
  coalesce(bto.high_tier, -1) AS ob_tier,
  coalesce(btb.high_tier, -1) AS bb_tier,
  (rev.ob IS NOT NULL)::int AS rev_exists,
  coalesce(rev.cov, -1) AS rev_cov,
  coalesce(ln(rev.n_all), 0) AS ln_rev_vol,
  percent_rank() OVER (PARTITION BY pr.ob ORDER BY pr.n_all DESC) AS vol_prank_in_ob,
  pr.n_all * 1.0 / os.ob_vol AS vol_share_in_ob
FROM pr
JOIN ob_stat os ON os.ob = pr.ob
JOIN bb_stat bs ON bs.bb = pr.bb
LEFT JOIN home_ccy ho ON ho.cc = pr.o_cc
LEFT JOIN home_ccy hb ON hb.cc = pr.b_cc
LEFT JOIN bank_speed bso ON bso.b = pr.ob
LEFT JOIN bank_speed bsb ON bsb.b = pr.bb
LEFT JOIN bank_tier bto ON bto.ob = pr.ob
LEFT JOIN bank_tier btb ON btb.ob = pr.bb
LEFT JOIN pr rev ON rev.ob = pr.bb AND rev.bb = pr.ob AND rev.n_nd >= 1
WHERE pr.n_nd >= 1
""")

cp_summary = con.execute("SELECT count(*), sum(cov), round(100.0*avg(cov), 3), count(DISTINCT ob) FILTER (WHERE cov=1), count(DISTINCT ob) FROM c_pairs").fetchone()
log(f"8A. All directed pairs with >=1 non-direct: n={cp_summary[0]:,}, Covered={cp_summary[1]:,} ({cp_summary[2]}%), active Covered senders={cp_summary[3]}/{cp_summary[4]}")

# Check sender Covered propensity distribution (how concentrated in top senders?)
top_cov_senders = con.execute("""
SELECT ob, count(*) AS nd_pairs, sum(cov) AS cov_pairs, round(100.0*avg(cov), 2) AS cov_pct,
  any_value(ob_slow) AS is_slow, any_value(ob_tier) AS tier, round(exp(any_value(ln_ob_vol))) AS vol
FROM c_pairs GROUP BY 1 ORDER BY 3 DESC LIMIT 25
""").fetchall()
log("\n8B. Top 25 senders by number of Covered pairs:")
print_table(["sender_bic","nd_pairs","cov_pairs","cov_pct%","slow","tier","vol"], top_cov_senders)

# How many of ALL Covered pairs belong to top 15 / 20 / 50 senders?
conc_rows = con.execute("""
WITH s AS (
  SELECT ob, sum(cov) AS c, row_number() OVER (ORDER BY sum(cov) DESC) AS rk
  FROM c_pairs GROUP BY 1
)
SELECT
  sum(c) AS total_cov_pairs,
  sum(c) FILTER (WHERE rk<=15) AS top15,
  sum(c) FILTER (WHERE rk<=20) AS top20,
  sum(c) FILTER (WHERE rk<=50) AS top50,
  sum(c) FILTER (WHERE rk<=100) AS top100,
  count(*) FILTER (WHERE c>=1) AS senders_ge1,
  count(*) FILTER (WHERE c>=10) AS senders_ge10
FROM s
""").fetchone()
log(f"  Concentration: total={conc_rows[0]:,} | top15={conc_rows[1]:,} ({100*conc_rows[1]/conc_rows[0]:.1f}%) | top20={conc_rows[2]:,} ({100*conc_rows[2]/conc_rows[0]:.1f}%) | top50={conc_rows[3]:,} ({100*conc_rows[3]/conc_rows[0]:.1f}%) | top100={conc_rows[4]:,} ({100*conc_rows[4]/conc_rows[0]:.1f}%) | senders>=1: {conc_rows[5]}, >=10: {conc_rows[6]}")

# Nested Predictive Models (5-fold CV AUC & McFadden pseudo-R^2) on ALL pairs (using out-of-fold sender propensity to avoid leakage!)
df_cp = con.execute("""
SELECT cov, ob, ln_n_all, n_all, same_cc, same_zone, ln_ob_vol, ob_deg, ob_slow, ob_tier,
  ln_bb_vol, bb_deg, bb_slow, bb_tier, rev_exists, rev_cov, ln_rev_vol, vol_prank_in_ob, vol_share_in_ob, ob_cov_rate, ob_nd_deg
FROM c_pairs
""").fetchnumpy()

y_cp = df_cp["cov"].astype(np.int32)
ob_arr = df_cp["ob"]
# Map ob to integer codes for fast leak-free inside-fold target encoding!
_, ob_codes = np.unique(ob_arr, return_inverse=True)
n_obs_u = int(ob_codes.max()) + 1

def eval_model_noleak(X_base, y, codes, name, use_gb=False, include_ob_rate=True):
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    oof = np.zeros(len(y))
    p_glob = y.mean()
    for tr, va in skf.split(X_base, y):
        if include_ob_rate:
            cnt = np.bincount(codes[tr], minlength=n_obs_u).astype(np.float64)
            s_y = np.bincount(codes[tr], weights=y[tr], minlength=n_obs_u).astype(np.float64)
            rate_map = (s_y + 2.0 * p_glob) / (cnt + 2.0)
            # For training fold use internal LOO ONLY for logistic; for GBDT use K-fold out-of-fold or smooth prior to prevent ANY LOO tree memorization!
            # Cleanest zero-leakage approach: compute sub-fold OOF sender rate inside tr!
            tr_rate = np.zeros(len(tr))
            sub_skf = StratifiedKFold(n_splits=4, shuffle=True, random_state=7)
            for str_i, sva_i in sub_skf.split(X_base[tr], y[tr]):
                sc = np.bincount(codes[tr[str_i]], minlength=n_obs_u).astype(np.float64)
                sy = np.bincount(codes[tr[str_i]], weights=y[tr[str_i]], minlength=n_obs_u).astype(np.float64)
                tr_rate[sva_i] = ((sy + 2.0 * p_glob) / (sc + 2.0))[codes[tr[sva_i]]]
            va_rate = rate_map[codes[va]]
            X_tr = np.column_stack([tr_rate, X_base[tr]])
            X_va = np.column_stack([va_rate, X_base[va]])
        else:
            X_tr, X_va = X_base[tr], X_base[va]
        if use_gb:
            m = HistGradientBoostingClassifier(max_depth=5, max_iter=100, random_state=42)
            m.fit(X_tr, y[tr])
            oof[va] = m.predict_proba(X_va)[:, 1]
        else:
            mu_x = X_tr.mean(axis=0); sd_x = X_tr.std(axis=0) + 1e-9
            m = LogisticRegression(max_iter=200, C=10.0)
            m.fit((X_tr - mu_x) / sd_x, y[tr])
            oof[va] = m.predict_proba((X_va - mu_x) / sd_x)[:, 1]
    auc = roc_auc_score(y, oof)
    ll = -log_loss(y, oof)
    p0 = y.mean()
    ll0 = p0 * math.log(p0) + (1 - p0) * math.log(1 - p0)
    pr2 = 1.0 - ll / ll0
    log(f"  {name:52s} | 5-fold AUC = {auc:.4f} | McFadden R^2 = {pr2:.4f}")
    return auc, pr2

log("\n8C. Nested Predictive Models on ALL 551k directed pairs (5-fold CV, STRICTLY LEAK-FREE OOF sender rate):")
X_m1 = np.column_stack([df_cp["ln_ob_vol"], df_cp["ob_deg"], df_cp["ob_slow"], df_cp["ob_tier"]])
X_m2 = np.column_stack([X_m1, df_cp["ln_bb_vol"], df_cp["bb_deg"], df_cp["bb_slow"], df_cp["bb_tier"]])
X_m3 = np.column_stack([X_m2, df_cp["same_cc"], df_cp["same_zone"]])
X_m4 = np.column_stack([X_m3, df_cp["ln_n_all"], df_cp["vol_prank_in_ob"], df_cp["vol_share_in_ob"], df_cp["rev_exists"], df_cp["rev_cov"], df_cp["ln_rev_vol"]])
eval_model_noleak(X_m1, y_cp, ob_codes, "M1: Sender-only (OOF propensity + size/speed/tier)")
eval_model_noleak(X_m2, y_cp, ob_codes, "M2: + Receiver features (size/deg/speed/tier)")
eval_model_noleak(X_m3, y_cp, ob_codes, "M3: + Exogenous pair (same_cc, same_zone)")
eval_model_noleak(X_m4, y_cp, ob_codes, "M4: + Endogenous pair (volume, rank, reciprocity)")
eval_model_noleak(X_m4, y_cp, ob_codes, "M4-GBDT: Full nonlinear (HistGradientBoosting)", use_gb=True)

# ALSO evaluate WITHIN THE TOP 15 HUB SENDERS ONLY (where Covered assignment actually happens!)
hub_set = set(r[0] for r in top_cov_senders[:15])
is_hub = np.array([b in hub_set for b in df_cp["ob"]])
log(f"\n8D. WITHIN TOP 15 HUB SENDERS ONLY (n_pairs={is_hub.sum():,}, Covered rate={100*y_cp[is_hub].mean():.2f}%):")
eval_model_noleak(X_m1[is_hub], y_cp[is_hub], ob_codes[is_hub], "Hub-M1: Sender-only")
eval_model_noleak(X_m2[is_hub], y_cp[is_hub], ob_codes[is_hub], "Hub-M2: + Receiver features")
eval_model_noleak(X_m3[is_hub], y_cp[is_hub], ob_codes[is_hub], "Hub-M3: + Exogenous pair (same_cc, same_zone)")
eval_model_noleak(X_m4[is_hub], y_cp[is_hub], ob_codes[is_hub], "Hub-M4: + Volume, rank, reciprocity (LogReg)")
eval_model_noleak(X_m4[is_hub], y_cp[is_hub], ob_codes[is_hub], "Hub-M4-GBDT: Full nonlinear (HistGradientBoosting)", use_gb=True)

# Check if there's any volume threshold inside hubs (deciles of n_all within hubs)
rows_8e = con.execute(f"""
WITH h AS (
  SELECT ob FROM c_pairs GROUP BY 1 ORDER BY sum(cov) DESC LIMIT 15
),
x AS (
  SELECT cp.*, ntile(10) OVER (PARTITION BY cp.ob ORDER BY cp.n_all DESC) AS dec10
  FROM c_pairs cp JOIN h USING(ob)
)
SELECT dec10, count(*) AS pairs, round(min(n_all)) AS mn_vol, round(median(n_all)) AS med_vol,
  round(100.0*avg(cov), 2) AS cov_pct, round(100.0*avg(same_cc), 1) AS same_cc_pct
FROM x GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n8E. Hub-sender Covered share by within-hub partner volume decile (1=busiest, 10=quietest):")
print_table(["dec10","pairs","min_vol","med_vol","cov_pct%","same_cc%"], rows_8e)

# Check causal direction of volume vs Covered: compare DIRECT volume (n_dir) vs NON-DIRECT volume (n_nd)
rows_8f = con.execute("""
WITH h AS (SELECT ob FROM c_pairs GROUP BY 1 ORDER BY sum(cov) DESC LIMIT 15)
SELECT cov, count(*) AS pairs,
  round(avg(n_dir), 2) AS mean_direct, round(avg(n_nd), 2) AS mean_nondirect,
  round(100.0*sum(n_dir)/sum(n_all), 3) AS direct_share_pct
FROM c_pairs JOIN h USING(ob) GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n8F. Hub pairs: direct vs non-direct share (does Covered change direct_share?):")
print_table(["cov","pairs","mean_direct","mean_nondirect","direct_share%"], rows_8f)

con.execute("DROP TABLE c_pairs")
log(f"[Section 8 finished in {time.time()-t_s:.1f}s]")

# ==============================================================================
# SECTION 9: DAILY FX SERIES ACROSS TOP 16 CURRENCIES & EXACT MIDNIGHT ROLLOVER
# ==============================================================================
section("SECTION 9: DAILY FX SERIES (TOP 16 CURRENCIES) & EXACT MIDNIGHT ROLLOVER")
t_s = time.time()

# Select top 15 non-USD currencies + explicitly ensure HKD, AED, SAR, MYR, KRW, JPY, CNY, SGD, AUD, CAD, SEK, NOK, INR, EUR, GBP, CHF
target_ccys = ['EUR','GBP','CHF','JPY','CNY','CAD','AUD','HKD','SGD','SEK','NOK','INR','MYR','AED','SAR','KRW']
# Recover exact daily FX rate for each (ccy, utc_date) using repeated exact USD_AMOUNT spikes!
# Method: On each (ccy, date), find the most frequently repeated exact USD_AMOUNT values (which MUST be round local numbers like 1000, 5000, 10000, 100, 500, 50000, 100000 times r_t!).
# To anchor the scale (which power of 10), track day-to-day ratio r_t / r_{t-1} via matching repeated values across adjacent days!
# Wait: even cleaner — for each currency, day 1 anchor is the exact rate where the top repeated USD_AMOUNT values divided by r_1 are exact powers/nice multiples (1, 5, 10, 50, 100, 500, 1000, 5000, 10000...),
# AND for every subsequent day t, search r_t in [0.97*r_{t-1}, 1.03*r_{t-1}] (step -> exact hit on repeated values!) to maximize the fraction of payments where USD_AMOUNT / r_t is an exact integer (within 1e-4)!
# Let's get all (ccy, dt, top repeated USD_AMOUNTs) in ONE DuckDB query!
top_rep = con.execute(f"""
WITH d AS (
  SELECT CURRENCY_CODE AS ccy, CAST(ts AS DATE) AS dt, USD_AMOUNT AS a, count(*) AS cnt
  FROM p
  WHERE anom='NONE' AND CURRENCY_CODE IN ({','.join(f"'{c}'" for c in target_ccys)}) AND USD_AMOUNT > 0
  GROUP BY 1,2,3
  HAVING count(*) >= 3
),
rk AS (
  SELECT *, row_number() OVER (PARTITION BY ccy, dt ORDER BY cnt DESC) AS r
  FROM d
)
SELECT ccy, CAST(dt AS VARCHAR) AS dt, a, cnt FROM rk WHERE r <= 15 ORDER BY 1, 2, 4 DESC
""").fetchall()

by_ccy_dt = defaultdict(lambda: defaultdict(list))
for ccy, dt, a, cnt in top_rep:
    by_ccy_dt[ccy][dt].append((a, cnt))

# Approximate starting anchors (ONLY for choosing which power of 10 represents 1 local unit; exact 7-digit rate is solved 100% from the data!)
# Actually we don't even need external anchors! Just anchor Day 1 to the median ratio of top repeated value to nearest nice number, OR let's find exact ratios r(t)/r(0) normalized to Day 0 = 1.0, AND ALSO identify the exact USD-per-1-local-unit rate from the smallest integer step!
# Wait: for any day, the top repeated amounts are k_i * r_t where k_i in {10, 50, 100, 500, 1000, 5000, 10000, 50000, 100000, 500000, 1000000}.
# Notice that between day t-1 and day t, the SAME nice numbers k_i appear in the top 15 repeated amounts!
# So for every pair (a_prev in day t-1 top-15, a_cur in day t top-15), their ratio a_cur / a_prev will cluster tightly at the EXACT true daily multiplier m_t = r_t / r_{t-1} (within [0.98, 1.02])!
fx_series = {}
fx_summary_rows = []
for ccy in target_ccys:
    dts = sorted(by_ccy_dt[ccy].keys())
    if len(dts) < 10:
        continue
    # Track exact daily step m_t = r_t / r_{t-1} via pairwise ratios in [0.975, 1.025]
    # Also refine exact rate by anchoring day 0 to its GCD-like base unit from the top repeated amounts
    rel_r = [1.0]
    steps = []
    valid_dts = [dts[0]]
    # Store anchor amounts on day 0
    for idx in range(1, len(dts)):
        prev_vals = [x[0] for x in by_ccy_dt[ccy][dts[idx-1]]]
        cur_vals = [x[0] for x in by_ccy_dt[ccy][dts[idx]]]
        cands = []
        for av in cur_vals:
            for bv in prev_vals:
                ratio = av / bv
                if 0.975 <= ratio <= 1.025:
                    cands.append(ratio)
        if not cands:
            # Try widening to 2-day lookback or skip
            steps.append(np.nan)
            rel_r.append(rel_r[-1])
            valid_dts.append(dts[idx])
            continue
        # Find tightest cluster of ratios within 1e-4
        cands = np.array(cands)
        best_m, best_cnt = None, -1
        for c in cands:
            cnt = np.sum(np.abs(cands - c) < 2e-4)
            if cnt > best_cnt:
                best_cnt = cnt
                best_m = np.median(cands[np.abs(cands - c) < 2e-4])
        steps.append(best_m - 1.0)
        rel_r.append(rel_r[-1] * best_m)
        valid_dts.append(dts[idx])
    steps_arr = np.array([s for s in steps if not np.isnan(s)])
    rel_arr = np.array(rel_r)
    if len(steps_arr) < 10:
        continue
    fx_series[ccy] = (valid_dts, rel_arr, steps_arr)
    ks_u = stats.kstest(steps_arr, stats.uniform.cdf, args=(-0.015, 0.030))
    pct_in = 100.0 * np.mean(np.abs(steps_arr) <= 0.01505)
    # Kurtosis (Pearson = excess + 3; Uniform has Pearson kurtosis = 1.80)
    pkurt = stats.kurtosis(steps_arr, fisher=False)
    drift_pct = 100.0 * (rel_arr.max() / rel_arr.min() - 1.0)
    fx_summary_rows.append((
        ccy, len(valid_dts), len(steps_arr),
        round(100*steps_arr.min(), 3), round(100*steps_arr.max(), 3),
        round(100*steps_arr.mean(), 4), round(100*steps_arr.std(), 4),
        round(pkurt, 3), round(pct_in, 1), round(ks_u.statistic, 4), round(ks_u.pvalue, 4),
        round(drift_pct, 2)
    ))

log("\n9A. Daily FX random-walk recovery across 16 currencies (purely from repeated USD_AMOUNT ratios; Uniform[-1.5%,+1.5%] has SD=0.866%, Pearson kurt=1.80):")
print_table(["ccy","days","steps","min%","max%","mean%","sd%","kurt","in±1.5%","KS_U","KS_p","range%"], fx_summary_rows)

# Pooled step distribution across all 16 currencies!
all_steps = np.concatenate([fx_series[c][2] for c in fx_series])
ks_pool = stats.kstest(all_steps, stats.uniform.cdf, args=(-0.015, 0.030))
log(f"  POOLED across {len(fx_series)} currencies ({len(all_steps)} daily steps): min={100*all_steps.min():.4f}%, max={100*all_steps.max():.4f}%, mean={100*all_steps.mean():.4f}%, sd={100*all_steps.std():.4f}% (Uniform theory=0.8660%), Pearson kurt={stats.kurtosis(all_steps, fisher=False):.4f} (theory=1.800), in ±1.5%: {100*np.mean(np.abs(all_steps)<=0.01505):.2f}%, KS vs U[-1.5%,+1.5%]={ks_pool.statistic:.4f} (p={ks_pool.pvalue:.4g})")

# Pairwise correlation of daily FX steps across top 8 currencies (confirming independence!)
c8 = [c for c in ['EUR','GBP','CHF','JPY','CNY','CAD','AUD','HKD'] if c in fx_series]
corrs = []
for i in range(len(c8)):
    for j in range(i+1, len(c8)):
        d1, _, s1 = fx_series[c8[i]]
        d2, _, s2 = fx_series[c8[j]]
        m = min(len(s1), len(s2))
        if m >= 30:
            corrs.append(abs(np.corrcoef(s1[:m], s2[:m])[0,1]))
log(f"  Pairwise |corr| across {len(corrs)} currency pairs (top 8): mean={np.mean(corrs):.4f}, max={np.max(corrs):.4f}")

# 9B: EXACT MIDNIGHT ROLLOVER TEST (UTC 00:00 vs Local Midnight for JPY UTC+9, AUD UTC+10, CNY/HKD/SGD UTC+8, CAD UTC-5)!
# Pick days where |step| > 0.008 (big jump!) for JPY, EUR, GBP, AUD, CNY, CAD, and check exact timestamps in [22:00 UTC prev day .. 02:00 UTC cur day]
# matching day (t-1)'s repeated USD_AMOUNT values vs day t's repeated USD_AMOUNT values!
log("\n9B. Exact FX Rollover Timestamp Test (UTC 00:00 vs Local Midnight) on big-step days (|step| > 0.8%):")
for ccy in ['EUR', 'JPY', 'AUD', 'CNY', 'CAD', 'HKD']:
    if ccy not in fx_series: continue
    dts, rels, stps = fx_series[ccy]
    # Find dates with |step| > 0.008
    big_pairs = []
    for idx in range(1, len(dts)):
        if idx-1 < len(stps) and abs(stps[idx-1]) > 0.008:
            # Find top repeated amounts exclusive to day prev vs day cur
            prev_set = set(round(x[0], 2) for x in by_ccy_dt[ccy][dts[idx-1]][:10])
            cur_set = set(round(x[0], 2) for x in by_ccy_dt[ccy][dts[idx]][:10])
            only_prev = prev_set - cur_set
            only_cur = cur_set - prev_set
            if only_prev and only_cur:
                big_pairs.append((dts[idx-1], dts[idx], list(only_prev), list(only_cur)))
    if not big_pairs:
        continue
    # Check payments within +-2 hours of UTC midnight of dts[idx]
    before_prev, before_cur, after_prev, after_cur = 0, 0, 0, 0
    last_prev_sec, first_cur_sec = -99999, 99999
    for d_prev, d_cur, op, oc in big_pairs[:15]:
        op_sql = ",".join(str(x) for x in op)
        oc_sql = ",".join(str(x) for x in oc)
        q_roll = con.execute(f"""
        WITH mid AS (SELECT epoch(TIMESTAMP '{d_cur} 00:00:00') AS t0)
        SELECT
          (p.EPOCH_SECONDS - mid.t0) AS dt_sec,
          CASE WHEN round(p.USD_AMOUNT,2) IN ({op_sql}) THEN 'PREV' ELSE 'CUR' END AS which_rate
        FROM p, mid
        WHERE p.anom='NONE' AND p.CURRENCY_CODE='{ccy}'
          AND p.EPOCH_SECONDS BETWEEN mid.t0 - 7200 AND mid.t0 + 7200
          AND (round(p.USD_AMOUNT,2) IN ({op_sql}) OR round(p.USD_AMOUNT,2) IN ({oc_sql}))
        """).fetchall()
        for dt_s, wr in q_roll:
            if dt_s < 0:
                if wr == 'PREV':
                    before_prev += 1
                    last_prev_sec = max(last_prev_sec, dt_s)
                else:
                    before_cur += 1
            else:
                if wr == 'PREV':
                    after_prev += 1
                else:
                    after_cur += 1
                    first_cur_sec = min(first_cur_sec, dt_s)
    log(f"  {ccy}: [-2h..00:00 UTC] PREV_rate={before_prev:4d}, CUR_rate={before_cur:4d} | [00:00..+2h UTC] PREV_rate={after_prev:4d}, CUR_rate={after_cur:4d} | tightest bracket=[{int(last_prev_sec):+d}s, {int(first_cur_sec):+d}s]")

# 9C: Check Section 4 follow-up — Rounding rule in NON-USD currencies (EUR, GBP, CHF, JPY, KRW)!
# Recover exact USD-per-1-local-unit daily rate for EUR, GBP, CHF, JPY, KRW by checking exact local integer grid!
# For EUR/GBP/CHF we know exact daily rate from 100,000-unit spike; for JPY (~0.006-0.010) and KRW (~0.0007-0.001) use 100,000 / 1,000,000 spikes!
log("\n9C. Rounding rule verification across Non-USD & 0-decimal currencies (EUR, GBP, CHF, JPY, KRW):")
ccy_ranges = [
    ("EUR", 100000, 105000, 126000),
    ("GBP", 100000, 115000, 145000),
    ("CHF", 100000, 100000, 140000),
    ("JPY", 1000000, 5500, 10500),
    ("KRW", 10000000, 6000, 10000),
]
res_9c = []
for ccy, denom, lo, hi in ccy_ranges:
    con.execute(f"""
    CREATE OR REPLACE TEMP TABLE fx_one AS
    SELECT dt, mode(r) AS rate FROM (
      SELECT CAST(ts AS DATE) AS dt, round(USD_AMOUNT/{denom}.0, 9) AS r
      FROM p WHERE anom='NONE' AND CURRENCY_CODE='{ccy}' AND USD_AMOUNT BETWEEN {lo} AND {hi}
    ) GROUP BY 1
    """)
    row_c = con.execute(f"""
    WITH x AS (
      SELECT p.USD_AMOUNT AS usd, f.rate, p.USD_AMOUNT / f.rate AS own
      FROM p JOIN fx_one f ON f.dt = CAST(p.ts AS DATE)
      WHERE p.anom='NONE' AND p.CURRENCY_CODE='{ccy}' AND p.USD_AMOUNT >= 10
    )
    SELECT '{ccy}' AS ccy, count(*) AS n,
      round(100.0*avg((abs(usd - round(round(own)*rate, 2)) < 1e-6)::int), 2) AS pct_whole,
      round(100.0*avg((abs(usd - round(round(own/10)*10*rate, 2)) < 1e-6)::int), 2) AS pct_div10,
      round(100.0*avg((abs(usd - round(round(own/100)*100*rate, 2)) < 1e-6)::int), 2) AS pct_div100,
      round(100.0*avg((abs(usd - round(round(own/1000)*1000*rate, 2)) < 1e-6)::int), 2) AS pct_div1000,
      round(100.0*avg((abs(usd - round(round(own/5000)*5000*rate, 2)) < 1e-6)::int), 2) AS pct_div5000
    FROM x
    """).fetchone()
    res_9c.append(row_c)
print_table(["ccy","n","whole%","div10%","div100%","div1000%","div5000%"], res_9c)
log(f"[Section 9 finished in {time.time()-t_s:.1f}s]")

# ==============================================================================
# SECTION 10: EXACT TIMING & CALENDAR PARAMETERS (All 10,000,000 Rows)
# ==============================================================================
section("SECTION 10: EXACT TIMING & CALENDAR PARAMETERS (All 10M Rows)")
t_s = time.time()

# 10A: Exact start/end timestamps & total span
span_row = con.execute("""
SELECT min(EPOCH_SECONDS), max(EPOCH_SECONDS),
  min(ts), max(ts),
  (max(EPOCH_SECONDS) - min(EPOCH_SECONDS))/86400.0 AS span_days,
  count(DISTINCT CAST(ts AS DATE)) AS n_days
FROM p
""").fetchone()
log(f"10A. Dataset time bounds:")
log(f"  Min EPOCH_SECONDS = {span_row[0]} ({span_row[2]} UTC)")
log(f"  Max EPOCH_SECONDS = {span_row[1]} ({span_row[3]} UTC)")
log(f"  Exact span = {span_row[4]:.6f} days, distinct UTC dates = {span_row[5]}")

# 10B: Exact 13-week 50,000-unit quotas (test BOTH dataset-start 7-day blocks AND Mon-Sun ISO weeks!)
min_ep = int(span_row[0])
# Check day of week of min(ts)
min_dow = con.execute(f"SELECT extract('isodow' FROM make_timestamp(CAST({min_ep} AS BIGINT)*1000000)), CAST(make_timestamp(CAST({min_ep} AS BIGINT)*1000000) AS DATE)").fetchone()
log(f"  Dataset starts on ISO day-of-week {min_dow[0]} ({min_dow[1]})")

wk_rows = con.execute(f"""
WITH w AS (
  SELECT CAST(floor((EPOCH_SECONDS - epoch(TIMESTAMP '{min_dow[1]} 00:00:00')) / (7*86400)) AS INT) + 1 AS wk_num,
    min(CAST(ts AS DATE)) AS d_start, max(CAST(ts AS DATE)) AS d_end, count(*) AS n
  FROM p GROUP BY 1
)
SELECT wk_num, d_start, d_end, n, round(n/50000.0, 4) AS units_50k,
  round(n/50000.0) AS nearest_int,
  round(100.0*(n - round(n/50000.0)*50000)/(round(n/50000.0)*50000), 3) AS err_pct
FROM w ORDER BY 1
""").fetchall()
log("\n10B. Weekly 50,000-payment units (7-day blocks from dataset start date 00:00 UTC):")
print_table(["wk","d_start","d_end","n","units_50k","int","err%"], wk_rows)
sum_int = sum(int(r[5]) for r in wk_rows)
log(f"  Sum of nearest integers = {sum_int} units = {sum_int*50000:,} payments")

# Also check ISO week (Mon-Sun)
iso_wk = con.execute("""
SELECT date_trunc('week', ts) AS mon_start, count(*) AS n, round(n/50000.0, 4) AS units_50k
FROM p GROUP BY 1 ORDER BY 1
""").fetchall()
log("  ISO Monday-Sunday weeks:")
print_table(["mon_start","n","units_50k"], iso_wk)

# 10C: Exact weekday weights (Mon=1 .. Sun=7) in UTC AND in sender local time (January offset)!
# Wait: check whether weekday weights 19/17/17/18/19/3.5/6.5% are in UTC or in local time!
dow_utc = con.execute("""
SELECT extract('isodow' FROM ts) AS isodow, count(*) AS n,
  round(100.0*count(*)/sum(count(*)) OVER (), 4) AS pct_utc
FROM p GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n10C. Day-of-week shares in UTC (1=Mon .. 7=Sun):")
print_table(["isodow","n","pct_utc%"], dow_utc)

# Check day-of-week shares in US (UTC-5), DE (UTC+1), JP (UTC+9), AU (UTC+10) using LOCAL time vs UTC!
tz_offsets = [('US', -5), ('GB', 0), ('DE', 1), ('SG', 8), ('JP', 9), ('AU', 10)]
log("\n10D. Day-of-week shares in LOCAL January time (Mon..Sun %) for far-from-UTC countries (testing if calendar is local vs UTC):")
dow_loc_rows = []
for cc, off in tz_offsets:
    r = con.execute(f"""
    WITH x AS (
      SELECT extract('isodow' FROM make_timestamp((EPOCH_SECONDS + {off}*3600)*1000000)) AS d
      FROM p WHERE anom='NONE' AND first_cc='{cc}'
    )
    SELECT '{cc}(UTC{off:+d})', count(*),
      round(100.0*avg((d=1)::int), 2), round(100.0*avg((d=2)::int), 2),
      round(100.0*avg((d=3)::int), 2), round(100.0*avg((d=4)::int), 2),
      round(100.0*avg((d=5)::int), 2), round(100.0*avg((d=6)::int), 2),
      round(100.0*avg((d=7)::int), 2)
    FROM x
    """).fetchone()
    dow_loc_rows.append(r)
print_table(["cc(tz)","n","Mon%","Tue%","Wed%","Thu%","Fri%","Sat%","Sun%"], dow_loc_rows)

# 10E: Exact 24-hour local-time profiles: Weekday (Mon-Fri), Saturday, Sunday x Business vs Consumer!
# Pool major clean single-offset countries (GB=0, DE/FR/IT/ES/NL/CH=+1, JP=+9, SG/HK/CN/MY=+8, US=-5) using first_cc January offsets!
con.execute("CREATE TEMP TABLE tz_map (cc VARCHAR, off_h INT)")
con.executemany("INSERT INTO tz_map VALUES (?, ?)", [
    ('GB',0),('IE',0),('PT',0),
    ('DE',1),('FR',1),('IT',1),('ES',1),('NL',1),('BE',1),('CH',1),('AT',1),('SE',1),('NO',1),('DK',1),('PL',1),('CZ',1),
    ('FI',2),('GR',2),('RO',2),('ZA',2),
    ('AE',4),('SA',3),('TR',3),
    ('SG',8),('HK',8),('CN',8),('MY',8),('TW',8),('PH',8),
    ('JP',9),('KR',9),
])
hr_rows = con.execute("""
WITH x AS (
  SELECT
    extract('isodow' FROM make_timestamp((p.EPOCH_SECONDS + t.off_h*3600)*1000000)) AS d,
    extract('hour' FROM make_timestamp((p.EPOCH_SECONDS + t.off_h*3600)*1000000)) AS hr,
    p.ORDERING_TYPE AS ot
  FROM p JOIN tz_map t ON t.cc = p.first_cc
  WHERE p.anom='NONE'
),
g AS (
  SELECT
    CASE WHEN d<=5 THEN 'WD' WHEN d=6 THEN 'SAT' ELSE 'SUN' END AS dtype,
    ot, hr, count(*) AS n
  FROM x GROUP BY 1,2,3
),
tot AS (SELECT dtype, ot, sum(n) AS tn FROM g GROUP BY 1,2)
SELECT g.hr,
  round(100.0*sum(CASE WHEN g.dtype='WD'  AND g.ot='B' THEN g.n ELSE 0 END) / max(CASE WHEN t.dtype='WD'  AND t.ot='B' THEN t.tn END), 3) AS wd_B,
  round(100.0*sum(CASE WHEN g.dtype='WD'  AND g.ot='C' THEN g.n ELSE 0 END) / max(CASE WHEN t.dtype='WD'  AND t.ot='C' THEN t.tn END), 3) AS wd_C,
  round(100.0*sum(CASE WHEN g.dtype='SAT' AND g.ot='B' THEN g.n ELSE 0 END) / max(CASE WHEN t.dtype='SAT' AND t.ot='B' THEN t.tn END), 3) AS sat_B,
  round(100.0*sum(CASE WHEN g.dtype='SAT' AND g.ot='C' THEN g.n ELSE 0 END) / max(CASE WHEN t.dtype='SAT' AND t.ot='C' THEN t.tn END), 3) AS sat_C,
  round(100.0*sum(CASE WHEN g.dtype='SUN' AND g.ot='B' THEN g.n ELSE 0 END) / max(CASE WHEN t.dtype='SUN' AND t.ot='B' THEN t.tn END), 3) AS sun_B,
  round(100.0*sum(CASE WHEN g.dtype='SUN' AND g.ot='C' THEN g.n ELSE 0 END) / max(CASE WHEN t.dtype='SUN' AND t.ot='C' THEN t.tn END), 3) AS sun_C
FROM g JOIN tot t ON t.dtype=g.dtype AND t.ot=g.ot
GROUP BY 1 ORDER BY 1
""").fetchall()
log("\n10E. Exact 24-hour local-time profiles (% of day) across 30 unambiguous-offset countries (Weekday / Saturday / Sunday x B / C):")
print_table(["local_hr","WD_B%","WD_C%","SAT_B%","SAT_C%","SUN_B%","SUN_C%"], hr_rows)

# Check minute-within-hour uniformity (is the hourly profile piecewise-constant per hour OR smooth across minutes?)
min_rows = con.execute("""
WITH x AS (
  SELECT
    extract('hour' FROM make_timestamp((p.EPOCH_SECONDS + t.off_h*3600)*1000000)) AS hr,
    extract('minute' FROM make_timestamp((p.EPOCH_SECONDS + t.off_h*3600)*1000000)) AS mn
  FROM p JOIN tz_map t ON t.cc = p.first_cc
  WHERE p.anom='NONE' AND extract('isodow' FROM make_timestamp((p.EPOCH_SECONDS + t.off_h*3600)*1000000)) <= 5
    AND extract('hour' FROM make_timestamp((p.EPOCH_SECONDS + t.off_h*3600)*1000000)) IN (6, 7)
)
SELECT hr, CAST(floor(mn/10)*10 AS INT) AS min_bin, count(*) AS n
FROM x GROUP BY 1,2 ORDER BY 1,2
""").fetchall()
log("\n10F. Piecewise-constant vs smooth hour transition test (local hours 06:00-07:59, 10-min bins, weekdays):")
print_table(["hr","min_bin","n"], min_rows)

log(f"\n[Section 10 finished in {time.time()-t_s:.1f}s]")
log(f"TOTAL RUNTIME: {time.time()-t0_global:.1f}s")
_out_fh.close()
