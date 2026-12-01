"""Independent 10M-row verification of Round-3 dashboard upgrades + reconciliation of open counts."""
import os, sys, math
import duckdb
import numpy as np
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _db import con, PARQ

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "36_verify_r3_for_deck.txt")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
f = open(OUT, "w", encoding="utf-8")
def log(s=""):
    print(s); f.write(s + "\n"); f.flush()

log("=== 36. INDEPENDENT 10M-ROW VERIFICATION FOR V6 DASHBOARD ===")

# 1. Reconcile IBAN counts (1,380,259 vs 1,355,669)
r_iban = con.execute("""
WITH all_a AS (
  SELECT ORDERING_ACCOUNT AS a, 'O' AS role FROM p
  UNION ALL
  SELECT BENEFICIARY_ACCOUNT AS a, 'B' AS role FROM p
),
dist AS (
  SELECT DISTINCT a FROM all_a
),
iban AS (
  SELECT a,
         regexp_matches(a, '^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]{14}$') AS is_22_iban,
         regexp_matches(a, '^_FAKE_[A-Z]{2}[0-9]{20}$') AS is_20d_iban
  FROM dist
)
SELECT
  count(*) AS total_distinct_accts,
  sum(CASE WHEN is_22_iban THEN 1 ELSE 0 END) AS iban_22_exact,
  sum(CASE WHEN is_22_iban AND CAST(substr(a,9,2) AS INT) = (CAST(substr(a,15) AS BIGINT) % 97) THEN 1 ELSE 0 END) AS mod97_exact
FROM iban
""").fetchone()
r_iban_o = con.execute("""
SELECT
  count(DISTINCT ORDERING_ACCOUNT) FILTER (WHERE regexp_matches(ORDERING_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{20}$')) AS o_iban,
  count(DISTINCT BENEFICIARY_ACCOUNT) FILTER (WHERE regexp_matches(BENEFICIARY_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{20}$')) AS b_iban,
  count(DISTINCT BENEFICIARY_ACCOUNT) FILTER (WHERE anom='NONE' AND regexp_matches(BENEFICIARY_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{20}$')) AS b_iban_norm
FROM p
""").fetchone()
log(f"\n[1] IBAN reconciliation: total_distinct_accts={r_iban[0]:,}, IBAN(22-char)={r_iban[1]:,}, mod97_exact={r_iban[2]:,} ({100*r_iban[2]/r_iban[1]:.4f}%)")
log(f"    ordering_IBAN={r_iban_o[0]:,}, beneficiary_IBAN={r_iban_o[1]:,}, beneficiary_IBAN_normal={r_iban_o[2]:,}")

# 2. Reconcile Mule Pool normal-traffic overlap (441 receive-only vs 615 send-or-receive)
r_mule = con.execute("""
WITH mules AS (
  SELECT DISTINCT BENEFICIARY_ACCOUNT AS a, BENEFICIARY_TYPE AS t
  FROM p WHERE anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM')
),
norm_b AS (SELECT DISTINCT BENEFICIARY_ACCOUNT AS a FROM p WHERE anom='NONE'),
norm_o AS (SELECT DISTINCT ORDERING_ACCOUNT AS a FROM p WHERE anom='NONE')
SELECT
  count(*) AS n_mules,
  sum(CASE WHEN t='B' THEN 1 ELSE 0 END) AS n_B,
  sum(CASE WHEN nb.a IS NOT NULL THEN 1 ELSE 0 END) AS in_norm_recv,
  sum(CASE WHEN no.a IS NOT NULL THEN 1 ELSE 0 END) AS in_norm_send,
  sum(CASE WHEN nb.a IS NOT NULL OR no.a IS NOT NULL THEN 1 ELSE 0 END) AS in_norm_either
FROM mules m
LEFT JOIN norm_b nb ON m.a = nb.a
LEFT JOIN norm_o no ON m.a = no.a
""").fetchone()
log(f"\n[2] Mule overlap: total={r_mule[0]}, B={r_mule[1]} ({100*r_mule[1]/r_mule[0]:.2f}%), in_norm_recv={r_mule[2]}, in_norm_send={r_mule[3]}, in_norm_either={r_mule[4]}")

# 3. Fat-Finger pipeline order (raw 2-dec -> x10^k -> round vs round -> x10^k) on USD trailing zeros
ff_obs = con.execute("""
WITH u AS (
  SELECT CAST(round(USD_AMOUNT*100) AS BIGINT) AS c
  FROM p WHERE anom='FAT_FINGER_MISTAKE' AND CURRENCY_CODE='USD'
)
SELECT
  count(*) AS n,
  sum(CASE WHEN c % 10 != 0 THEN 1 ELSE 0 END) AS tz0,
  sum(CASE WHEN c % 10 = 0 AND c % 100 != 0 THEN 1 ELSE 0 END) AS tz1,
  sum(CASE WHEN c % 100 = 0 AND c % 1000 != 0 THEN 1 ELSE 0 END) AS tz2,
  sum(CASE WHEN c % 1000 = 0 AND c % 10000 != 0 THEN 1 ELSE 0 END) AS tz3,
  sum(CASE WHEN c % 10000 = 0 AND c % 100000 != 0 THEN 1 ELSE 0 END) AS tz4,
  sum(CASE WHEN c % 100000 = 0 THEN 1 ELSE 0 END) AS tz5p
FROM u
""").fetchone()
n_ff = ff_obs[0]
obs_vec = np.array(ff_obs[1:], dtype=float)
# Normal USD trailing-zero distribution (for amounts >= $1)
norm_tz = con.execute("""
WITH u AS (
  SELECT CAST(round(USD_AMOUNT*100) AS BIGINT) AS c
  FROM p WHERE anom='NONE' AND CURRENCY_CODE='USD' AND USD_AMOUNT >= 1
)
SELECT
  count(*) AS n,
  avg((c % 10 != 0)::DOUBLE),
  avg((c % 10 = 0 AND c % 100 != 0)::DOUBLE),
  avg((c % 100 = 0 AND c % 1000 != 0)::DOUBLE),
  avg((c % 1000 = 0 AND c % 10000 != 0)::DOUBLE),
  avg((c % 10000 = 0 AND c % 100000 != 0)::DOUBLE),
  avg((c % 100000 = 0)::DOUBLE)
FROM u
""").fetchone()
log(f"\n[3] Fat-Finger USD (n={n_ff}): obs counts tz0..5+ = {[int(x) for x in obs_vec]}, whole% = {100*obs_vec[2:].sum()/n_ff:.2f}% (normal {100*sum(norm_tz[3:]):.2f}%)")
# Model A: raw 2-dec -> x10^k (k in {-2,+1,+2,+3,+4} equal 20%) -> normal rounding (38.5% whole/coarse)
# For k=-2: raw 2-dec / 100 rounded to 2 dec => uniform random cents (0.90 tz0, 0.09 tz1, 0.01 tz2+), then 38.5% normal rounding
# Simpler exact analytical check via 200k Monte Carlo draws from real normal USD unrounded vs rounded:
rng = np.random.default_rng(42)
# Exact normal USD distribution sampled directly from DuckDB
samp = con.execute("SELECT USD_AMOUNT FROM p WHERE anom='NONE' AND CURRENCY_CODE='USD' USING SAMPLE 100000 ROWS (reservoir)").fetchnumpy()["USD_AMOUNT"]
unr = samp[(np.round(samp * 100).astype(np.int64) % 100) != 0]
ks = rng.choice([-2, 1, 2, 3, 4], size=len(samp))
# Model B (round FIRST -> x10^k): take normal USD (already rounded) * 10^k, round to 2 dec
mB = np.round(samp * (10.0 ** ks), 2)
def tz_probs(arr):
    c = np.round(arr * 100).astype(np.int64)
    return np.array([
        np.mean(c % 10 != 0),
        np.mean((c % 10 == 0) & (c % 100 != 0)),
        np.mean((c % 100 == 0) & (c % 1000 != 0)),
        np.mean((c % 1000 == 0) & (c % 10000 != 0)),
        np.mean((c % 10000 == 0) & (c % 100000 != 0)),
        np.mean(c % 100000 == 0),
    ])
pB = tz_probs(mB)
chiB = stats.chisquare(obs_vec, pB * n_ff)
# Model A (raw 2-dec -> x10^k -> normal rounding ~38.5%):
# Take unrounded 2-dec * 10^k -> round to 2 dec; then with prob 0.385 replace with normal-rounded USD trailing-zero shape (conditional on >= existing tz)
unr_s = rng.choice(unr, size=200000, replace=True)
kA = rng.choice([-2, 1, 2, 3, 4], size=200000)
rawA = np.round(unr_s * (10.0 ** kA), 2)
# Apply normal rounding with p_whole = 0.385: plain int (0.56), 1-sig/coarse (0.44)
rnd_mask = rng.random(200000) < 0.385
cA = np.round(rawA * 100).astype(np.int64)
# For rounded rows: snap to integer (tz>=2), or 10^1..10^3 based on real normal rounded USD tz ratios
norm_rnd_c = np.round(samp[np.round(samp*100).astype(np.int64)%100 == 0] * 100).astype(np.int64)
nr_p = np.array([
    np.mean(norm_rnd_c % 1000 != 0),
    np.mean((norm_rnd_c % 1000 == 0) & (norm_rnd_c % 10000 != 0)),
    np.mean((norm_rnd_c % 10000 == 0) & (norm_rnd_c % 100000 != 0)),
    np.mean(norm_rnd_c % 100000 == 0),
])
# Existing tz of rawA:
raw_tz = np.where(cA%10!=0, 0, np.where(cA%100!=0, 1, np.where(cA%1000!=0, 2, np.where(cA%10000!=0, 3, np.where(cA%100000!=0, 4, 5)))))
rnd_tz = rng.choice([2, 3, 4, 5], size=200000, p=nr_p)
final_tz = np.where(rnd_mask, np.maximum(raw_tz, rnd_tz), raw_tz)
pA = np.array([np.mean(final_tz == j) for j in range(6)])
chiA = stats.chisquare(obs_vec, pA * n_ff)
log(f"    Obs %       : {np.round(100*obs_vec/n_ff, 2).tolist()}")
log(f"    Model A (raw->10^k->round): {np.round(100*pA, 2).tolist()} | chi2={chiA.statistic:.2f}, p={chiA.pvalue:.4f}")
log(f"    Model B (round->10^k)     : {np.round(100*pB, 2).tolist()} | chi2={chiB.statistic:.2f}, p={chiB.pvalue:.2e}")

# 4. Complete DETAILS/TOKENS Grammar + MT103 35-char wrap across ALL 10M rows
r_txt = con.execute("""
WITH t AS (
  SELECT
    ORDERING_DETAILS AS od, BENEFICIARY_DETAILS AS bd,
    regexp_matches(ORDERING_DETAILS, '^[0-9A-Z]{8}$') AS o_bare,
    regexp_matches(ORDERING_DETAILS, '^/[^\n]+\n[0-9A-Z]{8}$') AS o_sl_bic,
    (starts_with(ORDERING_DETAILS, '1/') OR contains(ORDERING_DETAILS, chr(10) || '1/')) AS o_123,
    regexp_matches(BENEFICIARY_DETAILS, '^[0-9A-Z]{8}$') AS b_bare,
    regexp_matches(BENEFICIARY_DETAILS, '^/[^\n]+\n[0-9A-Z]{8}$') AS b_sl_bic,
    (starts_with(BENEFICIARY_DETAILS, '1/') OR contains(BENEFICIARY_DETAILS, chr(10) || '1/')) AS b_123,
    list_max(list_transform(string_split(ORDERING_DETAILS, chr(10)), lambda x: length(x))) AS o_maxl,
    list_max(list_transform(string_split(BENEFICIARY_DETAILS, chr(10)), lambda x: length(x))) AS b_maxl,
    list_max(list_transform(list_filter(string_split(ORDERING_DETAILS, chr(10)), lambda x: NOT starts_with(x, '3/')), lambda x: length(x))) AS o_non3_maxl,
    list_max(list_transform(list_filter(string_split(BENEFICIARY_DETAILS, chr(10)), lambda x: NOT starts_with(x, '3/')), lambda x: length(x))) AS b_non3_maxl
  FROM p
)
SELECT
  100*avg(o_bare::DOUBLE), 100*avg(o_sl_bic::DOUBLE), 100*avg(o_123::DOUBLE),
  100*avg(b_bare::DOUBLE), 100*avg(b_sl_bic::DOUBLE), 100*avg(b_123::DOUBLE),
  100*avg((o_maxl <= 35)::DOUBLE), sum((o_non3_maxl > 35)::INT),
  100*avg((b_maxl <= 35)::DOUBLE), sum((b_non3_maxl > 35)::INT)
FROM t
""").fetchone()
log(f"\n[4] DETAILS/TOKENS 10M Grammar:")
log(f"    Ordering: bare_BIC={r_txt[0]:.3f}%, /acct_BIC={r_txt[1]:.3f}% (tot {r_txt[0]+r_txt[1]:.3f}%), 1/2/3/={r_txt[2]:.3f}%, MT103<=35={r_txt[6]:.4f}% (non-3/ >35: {r_txt[7]})")
log(f"    Benefic : bare_BIC={r_txt[3]:.3f}%, /acct_BIC={r_txt[4]:.3f}% (tot {r_txt[3]+r_txt[4]:.3f}%), 1/2/3/={r_txt[5]:.3f}%, MT103<=35={r_txt[8]:.4f}% (non-3/ >35: {r_txt[9]})")

# 5. Universal 2-decimal unit space (BHD, KWD, OMR 3-dec ISO currencies on 2023-06-19)
log("\n[5] Universal 2-Decimal Unit Space (ISO 3-decimal currencies BHD & KWD on 2023-06-19):")
for ccy, lo, hi, unit in [("BHD", 2000, 3500, 1000.0), ("KWD", 2500, 4500, 1000.0)]:
    mode = con.execute(f"""
    SELECT USD_AMOUNT, count(*) AS n FROM p
    WHERE anom='NONE' AND CURRENCY_CODE='{ccy}' AND date_trunc('day', ts)=TIMESTAMP '2023-06-19'
      AND USD_AMOUNT BETWEEN {lo} AND {hi}
    GROUP BY 1 ORDER BY 2 DESC LIMIT 1
    """).fetchone()
    if mode:
        fx = mode[0] / unit
        chk = con.execute(f"""
        WITH x AS (
          SELECT USD_AMOUNT / {fx} AS loc FROM p
          WHERE anom='NONE' AND CURRENCY_CODE='{ccy}' AND date_trunc('day', ts)=TIMESTAMP '2023-06-19'
            AND USD_AMOUNT BETWEEN 20 AND 200
        )
        SELECT count(*),
               100*avg((abs(loc - round(loc)) < 0.005)::DOUBLE) AS int_pct,
               100*avg(CASE WHEN abs(loc - round(loc)) >= 0.005 THEN (abs(loc*100 - round(loc*100)) < 0.05)::DOUBLE END) AS frac_2dec_pct
        FROM x
        """).fetchone()
        log(f"    {ccy} (fx={fx:.6f}, n={chk[0]}): int%={chk[1]:.2f}%, fractional 2-dec exact={chk[2]:.2f}% (3-dec random ~35-42%)")

# 6. Sender Concentration curve data (for new Chart 35 on D7b)
log("\n[6] Sender Concentration Curve (all ordering accounts, normal + all):")
cnts = con.execute("SELECT count(*) AS n FROM p GROUP BY ORDERING_ACCOUNT ORDER BY 1 DESC").fetchnumpy()["n"].astype(float)
N_accts = len(cnts)
tot_tx = cnts.sum()
cum = np.cumsum(cnts) / tot_tx
# Exact Gini
idx = np.arange(1, N_accts + 1)
cnts_asc = cnts[::-1]
gini = (2.0 * np.sum(idx * cnts_asc) / (N_accts * tot_tx)) - (N_accts + 1.0) / N_accts
for pct in [0.1, 1, 5, 10, 20, 50]:
    k = max(1, int(round(N_accts * pct / 100.0)))
    log(f"    Top {pct:4.1f}% ({k:7,d} accts): {100*cum[k-1]:.2f}% of all payments")
log(f"    Total ordering accounts={N_accts:,}, Gini={gini:.4f}, median={np.median(cnts):.0f}, max={cnts[0]:,.0f}")

log("DONE -> " + OUT)
f.close()
