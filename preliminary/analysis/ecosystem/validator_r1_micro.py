"""
VALIDATOR AGENT — Round 1 Micro-Verification (20s):
1. R1-07: Foreign-bank accounts, true disjoint country cid blocks, exact mirror-rule & 76-IBAN seeding
2. R1-08: Exact Fat-Finger pipeline order proof (2-dec -> 10^k -> normal rounding vs rounded -> 10^k)
3. R1-05: Diagnosis of the -0.20 ln downward shift on USD rounded-whole payments
4. R1-11: Exact Multinomial(10M, q/200) chi-square test on the 13 local ISO weeks
"""
import os, time, math
import duckdb
import numpy as np
from scipy import stats

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PARQ = os.path.join(ROOT, "data", "payments.parquet").replace("\\", "/")
OUT_PATH = os.path.join(ROOT, "analysis", "ecosystem", "out", "validator_r1_micro.txt")
out_f = open(OUT_PATH, "w", encoding="utf-8")

def log(msg=""):
    print(msg)
    out_f.write(msg + "\n")
    out_f.flush()

T0 = time.time()
con = duckdb.connect()
con.execute("SET threads TO 8; SET memory_limit='10GB';")
con.execute(f"""
CREATE OR REPLACE VIEW p AS
SELECT *,
  substr(ORDERING_BIC8, 5, 2) AS o_cc,
  substr(BENEFICIARY_BIC8, 5, 2) AS b_cc,
  string_split(BIC8_PATH, ';') AS hops,
  coalesce(ANOMALY_TYPE, 'NONE') AS anom
FROM '{PARQ}'
""")

# ==============================================================================
# 1. R1-07: FOREIGN-BANK ACCOUNTS, TRUE DISJOINT BLOCKS, MIRROR RULE & 76-IBAN SEEDING
# ==============================================================================
log("="*80)
log("MICRO-1: R1-07 FOREIGN-BANK ACCOUNTS, TRUE DISJOINT BLOCKS, MIRROR RULE & SEEDING")
log("="*80)

# Extract all distinct (acct, bic, cc, role) from normal unswapped rows
con.execute("""
CREATE OR REPLACE TEMP TABLE accts_role AS
SELECT DISTINCT ORDERING_ACCOUNT AS acct, ORDERING_BIC8 AS bic, o_cc AS cc, 'O' AS role
FROM p WHERE anom='NONE' AND ORDERING_BIC8 = hops[1]
UNION ALL
SELECT DISTINCT BENEFICIARY_ACCOUNT AS acct, BENEFICIARY_BIC8 AS bic, b_cc AS cc, 'B' AS role
FROM p WHERE anom='NONE' AND BENEFICIARY_BIC8 = hops[len(hops)]
""")

con.execute("""
CREATE OR REPLACE TEMP TABLE accts_dec AS
SELECT acct, bic, cc, role,
  (len(acct) = 28 AND regexp_matches(acct, '^_FAKE_[A-Z]{2}[0-9]{20}$')) AS is_iban,
  CASE
    WHEN len(acct) = 28 AND regexp_matches(acct, '^_FAKE_[A-Z]{2}[0-9]{20}$')
      THEN TRY_CAST(substr(acct, 15) AS BIGINT)
    ELSE TRY_CAST(regexp_replace(acct, '[^0-9]', '', 'g') AS BIGINT)
  END AS cid
FROM accts_role
""")

# Check ORDERING-ONLY country cid blocks (do ORDERING accounts ever belong to a foreign bank?!)
r_ord_blk = con.execute("""
WITH blk AS (
  SELECT cc, count(*) AS n, min(cid) AS lo, max(cid) AS hi
  FROM accts_dec WHERE role = 'O' AND cid BETWEEN 0 AND 999999
  GROUP BY 1
),
ord AS (
  SELECT cc, n, lo, hi, lag(hi) OVER (ORDER BY lo) AS prev_hi, lag(cc) OVER (ORDER BY lo) AS prev_cc
  FROM blk
)
SELECT count(*), sum(CASE WHEN prev_hi IS NOT NULL AND lo <= prev_hi THEN 1 ELSE 0 END),
       sum(CASE WHEN prev_cc IS NOT NULL AND cc < prev_cc THEN 1 ELSE 0 END)
FROM ord
""").fetchone()
log(f"  ORDERING-ONLY country blocks: n_cc={r_ord_blk[0]}, overlaps={r_ord_blk[1]}, alpha_inversions={r_ord_blk[2]}")

# Check BENEFICIARY-ONLY country cid blocks!
r_ben_blk = con.execute("""
WITH blk AS (
  SELECT cc, count(*) AS n, min(cid) AS lo, max(cid) AS hi
  FROM accts_dec WHERE role = 'B' AND cid BETWEEN 0 AND 999999
  GROUP BY 1
),
ord AS (
  SELECT cc, n, lo, hi, lag(hi) OVER (ORDER BY lo) AS prev_hi
  FROM blk
)
SELECT count(*), sum(CASE WHEN prev_hi IS NOT NULL AND lo <= prev_hi THEN 1 ELSE 0 END)
FROM ord
""").fetchone()
log(f"  BENEFICIARY-ONLY country blocks: n_cc={r_ben_blk[0]}, overlaps={r_ben_blk[1]}")

# Build TRUE disjoint country blocks from ORDERING_ACCOUNT (which has ZERO or near-zero foreign accounts? Let's check!)
# Actually check how many ORDERING vs BENEFICIARY accounts have bank_cc != home_cc (using ORDERING_TOKENS country or modal cc per 1000-cid window)!
# First check ORDERING_TOKENS country vs o_cc on ORDERING accounts!
r_tok_o = con.execute("""
WITH o AS (
  SELECT DISTINCT ORDERING_ACCOUNT AS acct, o_cc,
         regexp_extract(ORDERING_TOKENS, '<(?:country_code|country_name|city|post_code):([A-Z]{2})', 1) AS tok_cc
  FROM p WHERE anom='NONE' AND ORDERING_BIC8 = hops[1]
)
SELECT count(*) AS n_with_tok,
       100.0 * avg(CASE WHEN o_cc = tok_cc THEN 1.0 ELSE 0.0 END) AS pct_same_cc
FROM o WHERE tok_cc != ''
""").fetchone()
log(f"  ORDERING accounts with address token (n={r_tok_o[0]:,}): bank_cc == address_tok_cc = {r_tok_o[1]:.4f}%")

# Use ORDERING_TOKENS address country (which IS the customer's true home country!) to build TRUE disjoint country cid blocks!
con.execute("""
CREATE OR REPLACE TEMP TABLE true_cc_blk AS
WITH o AS (
  SELECT DISTINCT ORDERING_ACCOUNT AS acct,
         regexp_extract(ORDERING_TOKENS, '<(?:country_code|country_name|city|post_code):([A-Z]{2})', 1) AS true_cc
  FROM p WHERE anom='NONE'
),
d AS (
  SELECT true_cc,
    CASE WHEN len(acct)=28 AND regexp_matches(acct, '^_FAKE_[A-Z]{2}[0-9]{20}$')
         THEN TRY_CAST(substr(acct, 15) AS BIGINT)
         ELSE TRY_CAST(regexp_replace(acct, '[^0-9]', '', 'g') AS BIGINT) END AS cid
  FROM o WHERE true_cc != ''
)
SELECT true_cc AS cc, count(*) AS n, min(cid) AS lo, max(cid) AS hi
FROM d WHERE cid BETWEEN 0 AND 999999
GROUP BY 1
""")
r_true_ov = con.execute("""
WITH ord AS (
  SELECT cc, n, lo, hi, lag(hi) OVER (ORDER BY lo) AS prev_hi, lag(cc) OVER (ORDER BY lo) AS prev_cc
  FROM true_cc_blk
)
SELECT count(*), sum(CASE WHEN prev_hi IS NOT NULL AND lo <= prev_hi THEN 1 ELSE 0 END),
       sum(CASE WHEN prev_cc IS NOT NULL AND cc < prev_cc THEN 1 ELSE 0 END)
FROM ord
""").fetchone()
log(f"  TRUE ORDERING-ADDRESS-DERIVED country blocks: n_cc={r_true_ov[0]}, overlaps={r_true_ov[1]}, alpha_inversions={r_true_ov[2]}")

# Check fraction of foreign-bank accounts (bank_cc != cid_home_cc) for ORDERING vs BENEFICIARY!
r_for = con.execute("""
SELECT a.role, a.is_iban, count(*) AS n_accts,
       100.0 * avg(CASE WHEN a.cc = b.cc THEN 1.0 ELSE 0.0 END) AS pct_domestic_bank,
       100.0 * avg(CASE WHEN a.cc != b.cc THEN 1.0 ELSE 0.0 END) AS pct_foreign_bank
FROM accts_dec a
JOIN true_cc_blk b ON a.cid BETWEEN b.lo AND b.hi
GROUP BY 1, 2 ORDER BY 1, 2
""").fetchall()
log("  Domestic vs Foreign-Bank Account Rates (bank_cc vs true cid_home_cc):")
for r in r_for:
    log(f"    role={r[0]}, is_iban={str(r[1]):5s}: n={r[2]:9,} | domestic={r[3]:6.2f}% | FOREIGN_BANK={r[4]:6.2f}%")

# Now run EXACT Mirror-Rule verification using true_cc_blk (ZERO overlaps)!
r_mir = con.execute("""
WITH payees AS (
  SELECT DISTINCT BENEFICIARY_ACCOUNT AS acct,
         regexp_extract(BENEFICIARY_TOKENS, '<(?:country_code|country_name|city|post_code):([A-Z]{2})', 1) AS tok_cc
  FROM p WHERE anom='NONE'
),
dec AS (
  SELECT acct, tok_cc,
    (len(acct)=28 AND regexp_matches(acct, '^_FAKE_[A-Z]{2}[0-9]{20}$')) AS is_iban,
    CASE WHEN len(acct)=28 AND regexp_matches(acct, '^_FAKE_[A-Z]{2}[0-9]{20}$')
         THEN TRY_CAST(substr(acct, 15) AS BIGINT)
         ELSE TRY_CAST(regexp_replace(acct, '[^0-9]', '', 'g') AS BIGINT) END AS cid
  FROM payees WHERE tok_cc != ''
)
SELECT d.is_iban, count(*) AS n_tot,
       sum(CASE WHEN b.cc IS NOT NULL THEN 1 ELSE 0 END) AS n_in_blk,
       100.0 * avg(CASE WHEN b.cc IS NOT NULL THEN (CASE WHEN d.tok_cc = b.cc THEN 1.0 ELSE 0.0 END) END) AS mir_match_pct,
       sum(CASE WHEN b.cc IS NOT NULL AND d.tok_cc != b.cc THEN 1 ELSE 0 END) AS n_mismatch
FROM dec d LEFT JOIN true_cc_blk b ON (999999 - d.cid) BETWEEN b.lo AND b.hi
GROUP BY 1 ORDER BY 1
""").fetchall()
log("  EXACT Mirror-Rule Check (using TRUE disjoint blocks):")
for r in r_mir:
    log(f"    is_iban={str(r[0]):5s}: n_tot={r[1]:9,}, n_in_blk={r[2]:9,}, match={r[3]:.4f}%, n_mismatch={r[4]}")

# Check TRUE 76-IBAN Bank-Seeding Constant-Offset on DOMESTIC IBAN accounts only (bank_cc == cid_home_cc)!
r_seed = con.execute("""
WITH dom AS (
  SELECT DISTINCT a.cc, a.cid, CAST(substr(a.bic, 1, 4) AS INT) AS bnum
  FROM accts_dec a
  JOIN true_cc_blk b ON a.cid BETWEEN b.lo AND b.hi AND a.cc = b.cc
  WHERE a.is_iban AND substr(a.bic, 1, 4) != '0000'
),
w AS (
  SELECT cc, cid, bnum,
         min(cid) OVER (PARTITION BY cc) AS min_cid,
         max(bnum) OVER (PARTITION BY cc) AS max_bn
  FROM dom
),
seeded AS (
  SELECT cc, cid, bnum, (cid - bnum) AS off_val
  FROM w WHERE cid < min_cid + max_bn
),
per_cc AS (
  SELECT cc, count(*) AS ns, count(DISTINCT off_val) AS nd FROM seeded GROUP BY 1
)
SELECT count(*), sum(CASE WHEN nd=1 THEN 1 ELSE 0 END), sum(ns), max(nd) FROM per_cc
""").fetchone()
log(f"  EXACT Bank-Seeding Constant-Offset (DOMESTIC IBAN accounts only): {r_seed[1]}/{r_seed[0]} ({100*r_seed[1]/r_seed[0]:.2f}%) exact constant (cid-bnum) across {r_seed[2]:,} seeded accts (max_dist={r_seed[3]})!")

# Also check Non-IBAN template consistency for DOMESTIC-ONLY vs ALL accounts!
r_tdom = con.execute("""
WITH dom AS (
  SELECT DISTINCT a.bic, regexp_replace(a.acct, '[0-9]', 'D', 'g') AS tmpl
  FROM accts_dec a
  JOIN true_cc_blk b ON a.cid BETWEEN b.lo AND b.hi AND a.cc = b.cc
  WHERE NOT a.is_iban AND substr(a.bic,1,4) != '0000'
),
c AS (SELECT bic, count(*) AS nt FROM dom GROUP BY 1)
SELECT count(*), sum(CASE WHEN nt=1 THEN 1 ELSE 0 END), 100.0*avg(CASE WHEN nt=1 THEN 1.0 ELSE 0.0 END), max(nt) FROM c
""").fetchone()
log(f"  Non-IBAN bank template consistency (DOMESTIC accounts only, non-0000): {r_tdom[1]}/{r_tdom[0]} ({r_tdom[2]:.2f}%) single template (max={r_tdom[3]})")


# ==============================================================================
# 2. R1-08: FAT-FINGER EXACT PIPELINE ORDER PROOF (2-dec -> 10^k -> ROUNDING vs ROUNDED -> 10^k)
# ==============================================================================
log("\n" + "="*80)
log("MICRO-2: R1-08 FAT-FINGER PIPELINE ORDER PROOF (SIMULATION CHI-SQUARE TEST)")
log("="*80)

# Draw 100,000 normal USD amounts (unrounded + rounded) to empirically mirror the rounding function!
# Actually even cleaner: take 200,000 empirical normal USD amounts (for Hypothesis 1: rounded -> 10^k)
# AND for Hypothesis 2 (unrounded 2-dec -> 10^k -> normal rounding): apply the exact empirical rounding probabilities!
rng = np.random.default_rng(42)
norm_usd = con.execute("SELECT USD_AMOUNT FROM p WHERE anom='NONE' AND CURRENCY_CODE='USD' USING SAMPLE 200000").fetchnumpy()["USD_AMOUNT"]
obs_usd_ff = con.execute("SELECT USD_AMOUNT FROM p WHERE anom='FAT_FINGER_MISTAKE' AND CURRENCY_CODE='USD'").fetchnumpy()["USD_AMOUNT"]

def tz_vec(arr):
    c = np.rint(arr * 100.0).astype(np.int64)
    out = np.zeros(6, dtype=np.int64)
    for v in c:
        if v <= 0: out[0] += 1; continue
        tz = 0
        while v % 10 == 0 and tz < 5:
            v //= 10; tz += 1
        out[tz] += 1
    return out / len(arr)

obs_tz = tz_vec(obs_usd_ff)
n_ff = len(obs_usd_ff)

# Weights from EM on Station 3 model: {-2: 0.19, +1: 0.175, +2: 0.265, +3: 0.175, +4: 0.195} AND Uniform 0.20 each
for w_name, ks_w in [
    ("Uniform {-2,+1,+2,+3,+4}", [(-2, 0.20), (1, 0.20), (2, 0.20), (3, 0.20), (4, 0.20)]),
    ("EM weights {-2,+1,+2,+3,+4}", [(-2, 0.192), (1, 0.177), (2, 0.267), (3, 0.177), (4, 0.187)]),
]:
    ks_choices = np.array([k for k, _ in ks_w])
    ps = np.array([w for _, w in ks_w]); ps /= ps.sum()
    k_draw = rng.choice(ks_choices, size=len(norm_usd), p=ps)

    # Model A (Analyst): Rounded -> multiply by 10^k -> round to 2 decimals
    sim_A = np.round(norm_usd * (10.0 ** k_draw), 2)
    tz_A = tz_vec(sim_A)
    chi_A = np.sum((obs_tz * n_ff - tz_A * n_ff) ** 2 / (tz_A * n_ff))

    # Model B (Validator): Raw 2-decimal unrounded -> multiply by 10^k -> apply normal rounding!
    # Create raw 2-dec amounts with exact same magnitude distribution as norm_usd (just randomize fractional cents)
    raw_2dec = np.round(np.exp(np.log(norm_usd) + rng.normal(0, 0.001, len(norm_usd))), 2)
    shifted = np.round(raw_2dec * (10.0 ** k_draw), 2)
    # Apply empirical normal rounding rates: 61.7% keep, 21.5% round(0), 1.2% 3-sig, 2.5% 2-sig, 3.5% 1-sig, 9.6% {1,2.5,5,7.5}*10^m
    u = rng.random(len(shifted))
    sim_B = shifted.copy()
    m_int = (u >= 0.617) & (u < 0.832)
    sim_B[m_int] = np.round(sim_B[m_int], 0)
    # 3-sig, 2-sig, 1-sig, nice-snap (using floor(log10(x)))
    mag = np.floor(np.log10(np.maximum(sim_B, 1e-6)))
    m_3 = (u >= 0.832) & (u < 0.844)
    sim_B[m_3] = np.round(sim_B[m_3] / (10.0 ** np.maximum(0, mag[m_3] - 2))) * (10.0 ** np.maximum(0, mag[m_3] - 2))
    m_2 = (u >= 0.844) & (u < 0.869)
    sim_B[m_2] = np.round(sim_B[m_2] / (10.0 ** np.maximum(0, mag[m_2] - 1))) * (10.0 ** np.maximum(0, mag[m_2] - 1))
    m_1 = (u >= 0.869) & (u < 0.904)
    sim_B[m_1] = np.round(sim_B[m_1] / (10.0 ** np.maximum(0, mag[m_1]))) * (10.0 ** np.maximum(0, mag[m_1]))
    m_n = (u >= 0.904)
    # Snap to nearest in {1, 2.5, 5, 7.5, 10} * 10^mag (with 1 and 5 dominating)
    step = 2.5 * (10.0 ** np.maximum(0, mag[m_n]))
    sim_B[m_n] = np.maximum(1.0, np.round(sim_B[m_n] / step) * step)
    tz_B = tz_vec(sim_B)
    chi_B = np.sum((obs_tz * n_ff - tz_B * n_ff) ** 2 / (tz_B * n_ff))

    log(f"\n  [{w_name}] (n_obs={n_ff}):")
    log(f"    Observed USD FF     : " + ", ".join(f"{100*v:5.2f}%" for v in obs_tz))
    log(f"    Model A (Rnd ->10^k): " + ", ".join(f"{100*v:5.2f}%" for v in tz_A) + f" | chi2={chi_A:6.2f} (p={1-stats.chi2.cdf(chi_A,5):.2e})")
    log(f"    Model B (10^k->Rnd) : " + ", ".join(f"{100*v:5.2f}%" for v in tz_B) + f" | chi2={chi_B:6.2f} (p={1-stats.chi2.cdf(chi_B,5):.4f})")


# ==============================================================================
# 3. R1-05: DIAGNOSIS OF THE -0.20 LN DOWNWARD SHIFT ON ROUNDED USD PAYMENTS
# ==============================================================================
log("\n" + "="*80)
log("MICRO-3: R1-05 DIAGNOSIS OF -0.20 LN DOWNWARD SHIFT ON USD ROUNDED-WHOLE PAYMENTS")
log("="*80)

r_m3 = con.execute("""
WITH u AS (
  SELECT
    USD_AMOUNT,
    CAST(round(USD_AMOUNT*100) AS BIGINT) AS c,
    ln(USD_AMOUNT) - 2.0*(ORDERING_TYPE='B')::INT - 2.0*(BENEFICIARY_TYPE='B')::INT AS y_adj,
    CAST(floor(log10(USD_AMOUNT)) AS INT) AS mag
  FROM p WHERE anom='NONE' AND CURRENCY_CODE='USD' AND o_cc='US' AND USD_AMOUNT >= 10
),
cls AS (
  SELECT y_adj, mag,
    CASE
      WHEN c % 100 != 0 THEN '0_cents'
      WHEN (c/100) % CAST(pow(10, greatest(0, mag-2)) AS BIGINT) != 0 THEN '1_plain_int'
      WHEN (c/100) % CAST(pow(10, greatest(0, mag-1)) AS BIGINT) != 0 THEN '2_3sig_only'
      WHEN (c/100) % CAST(pow(10, mag) AS BIGINT) != 0
           AND NOT ((c/100) = CAST(2.5*pow(10,mag) AS BIGINT) OR (c/100) = CAST(7.5*pow(10,mag) AS BIGINT)) THEN '3_2sig_only'
      WHEN (c/100) IN (CAST(2.5*pow(10,mag) AS BIGINT), CAST(7.5*pow(10,mag) AS BIGINT)) THEN '4_2.5_or_7.5'
      WHEN (c/100) = CAST(5*pow(10,mag) AS BIGINT) THEN '5_5x10^m'
      WHEN (c/100) = CAST(pow(10,mag) AS BIGINT) THEN '6_1x10^m'
      ELSE '7_other_1sig(2,3,4,6,7,8,9)'
    END AS rtier
  FROM u
)
SELECT rtier, count(*) AS n, 100.0*count(*)/sum(count(*)) OVER () AS pct,
       avg(y_adj) AS mean_y, stddev_samp(y_adj) AS sd_y
FROM cls GROUP BY 1 ORDER BY 1
""").fetchall()
log("  US-USD (USD >= $10) mean(ln(USD) - 2Bo - 2Bb) by exact rounding tier:")
for r in r_m3:
    log(f"    {r[0]:28s}: n={r[1]:9,} ({r[2]:5.2f}%) | mean_y={r[3]:.4f} | sd_y={r[4]:.4f}")


# ==============================================================================
# 4. R1-11: EXACT MULTINOMIAL CHI-SQUARE ON THE 13 LOCAL ISO WEEKS
# ==============================================================================
log("\n" + "="*80)
log("MICRO-4: R1-11 MULTINOMIAL(10M, q/200) CHI-SQUARE ON 13 LOCAL ISO WEEKS")
log("="*80)
obs_w = np.array([749294, 499579, 500310, 850029, 850425, 749704, 851543, 1200930, 949975, 498457, 599471, 750519, 949764])
exp_w = np.array([15, 10, 10, 17, 17, 15, 17, 24, 19, 10, 12, 15, 19]) * 50000
chi_w = stats.chisquare(obs_w, exp_w)
log(f"  Sum obs={np.sum(obs_w):,}, Sum exp={np.sum(exp_w):,} | Multinomial chi2={chi_w.statistic:.3f} (df=12, p={chi_w.pvalue:.4f})")
log(f"\nTOTAL MICRO RUNTIME: {time.time()-T0:.1f}s")
out_f.close()
