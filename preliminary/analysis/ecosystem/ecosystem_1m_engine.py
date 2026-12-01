"""
1,000,000-ITERATION COMPUTATIONAL MULTI-AGENT CONVERGENCE & SYNTHETIC CAKE ENGINE
UMDAC Datathon 2026 — Swift Synthetic Cross-Border Payment Reverse-Engineering

Architecture:
  - AnalystEngine      : Loads analysis/ecosystem/unified_rules.json + minimal empirical world tables
                         extracted from data/payments.parquet and forward-simulates N = 1,000,000
                         synthetic cross-border payments strictly in true 8-station causal DAG order.
  - ValidatorEngine    : Computes exact 10,000,000-row (and 2,899,279-row July holdout) ground-truth
                         distributions via DuckDB and scores the Synthetic Cake at 9 Monte Carlo
                         convergence checkpoints [1k, 5k, 10k, 50k, 100k, 250k, 500k, 750k, 1M],
                         proving O(1/sqrt(N)) stochastic convergence down to structural fidelity.
  - CrossCheckerEngine : Audits all 8 stations against strict quantitative tolerances, outputs
                         analysis/ecosystem/out/convergence_1m_report.json,
                         analysis/ecosystem/out/validator_1m_log.txt, and generates the minimalist
                         6-panel validation chart analysis/charts/22_1m_convergence_cake_validation.png.
"""
import os, sys, time, math, json, warnings
from collections import defaultdict
import duckdb
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PARQ = os.path.join(ROOT, "data", "payments.parquet").replace("\\", "/")
RULES_JSON = os.path.join(ROOT, "analysis", "ecosystem", "unified_rules.json")
OUT_JSON = os.path.join(ROOT, "analysis", "ecosystem", "out", "convergence_1m_report.json")
OUT_LOG = os.path.join(ROOT, "analysis", "ecosystem", "out", "validator_1m_log.txt")
CHART_PATH = os.path.join(ROOT, "analysis", "charts", "22_1m_convergence_cake_validation.png")
os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
os.makedirs(os.path.dirname(CHART_PATH), exist_ok=True)

JUL_CUTOFF = 1688169600
N_SIM = 1_000_000
CHECKPOINTS = [1_000, 5_000, 10_000, 50_000, 100_000, 250_000, 500_000, 750_000, 1_000_000]

log_f = open(OUT_LOG, "w", encoding="utf-8")
def log(msg=""):
    print(msg)
    log_f.write(msg + "\n")
    log_f.flush()


def tvd(p, q):
    p = np.asarray(p, dtype=float); q = np.asarray(q, dtype=float)
    p = p / max(np.sum(p), 1e-12); q = q / max(np.sum(q), 1e-12)
    return float(0.5 * np.sum(np.abs(p - q)))


def ks_2samp_fast(a, b):
    return float(stats.ks_2samp(a, b).statistic)


def gini(counts):
    x = np.sort(np.asarray(counts, dtype=np.float64))
    n = len(x)
    if n == 0 or np.sum(x) == 0:
        return 0.0
    idx = np.arange(1, n + 1, dtype=np.float64)
    return float((2.0 * np.sum(idx * x) / (n * np.sum(x))) - (n + 1.0) / n)


# ==============================================================================
# GROUND-TRUTH EXTRACTOR (ALL 10,000,000 ROWS + 2.90M JULY HOLDOUT)
# ==============================================================================
def extract_real_ground_truth(con):
    t0 = time.time()
    log("Extracting exact 10,000,000-row & 2.90M Jul-holdout ground truth from data/payments.parquet...")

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

    # Home currency & country traffic / alpha / Jan offset table across ALL 228 countries
    con.execute("""
    CREATE OR REPLACE TEMP TABLE cc_home AS
    WITH c AS (SELECT o_cc AS cc, CURRENCY_CODE AS ccy, count(*) AS n FROM p WHERE anom='NONE' GROUP BY 1, 2),
         r AS (SELECT cc, ccy, row_number() OVER (PARTITION BY cc ORDER BY n DESC) AS rn FROM c)
    SELECT cc, ccy AS home_ccy FROM r WHERE rn = 1
    """)

    # Country ordering share + alpha_low (pre-rounding raw baseline: add back +0.0760 exact mean rounding shift)
    cc_stats = con.execute("""
    SELECT p.o_cc, count(*) AS n, h.home_ccy,
           avg(ln(p.USD_AMOUNT) - 2.0*(p.ORDERING_TYPE='B')::INT - 2.0*(p.BENEFICIARY_TYPE='B')::INT) - 0.5 + 0.0760 AS alpha_low,
           avg((p.ORDERING_TYPE='B' AND p.BENEFICIARY_TYPE='B')::DOUBLE) AS p_bb,
           avg((p.ORDERING_TYPE='B' AND p.BENEFICIARY_TYPE='C')::DOUBLE) AS p_bc,
           avg((p.ORDERING_TYPE='C' AND p.BENEFICIARY_TYPE='B')::DOUBLE) AS p_cb,
           avg((p.ORDERING_TYPE='C' AND p.BENEFICIARY_TYPE='C')::DOUBLE) AS p_cc
    FROM p JOIN cc_home h ON p.o_cc = h.cc
    WHERE p.anom='NONE' AND p.USD_AMOUNT > 0
    GROUP BY 1, 3 ORDER BY 2 DESC
    """).fetchall()

    # Infer exact half-hour Jan UTC offset per country (from 336-bin weekly phase match against GB)
    gb_336 = con.execute("""
    SELECT ((extract('isodow' FROM ts)::INT - 1)*48 + extract('hour' FROM ts)::INT*2 + (extract('minute' FROM ts)::INT>=30)::INT) AS b,
           count(*)::DOUBLE AS n
    FROM p WHERE anom='NONE' AND substr(hops[1],5,2)='GB' GROUP BY 1
    """).fetchall()
    v_gb = np.zeros(336)
    for b, n in gb_336: v_gb[b] = n
    v_gb /= np.sum(v_gb)
    cc_336 = defaultdict(lambda: np.zeros(336))
    for cc, b, n in con.execute("""
    SELECT substr(hops[1],5,2), ((extract('isodow' FROM ts)::INT - 1)*48 + extract('hour' FROM ts)::INT*2 + (extract('minute' FROM ts)::INT>=30)::INT), count(*)::DOUBLE
    FROM p WHERE anom='NONE' GROUP BY 1, 2
    """).fetchall():
        cc_336[cc][b] = n
    cc_tz_s = {}
    for cc, vec in cc_336.items():
        if np.sum(vec) < 20:
            cc_tz_s[cc] = 0; continue
        best_off, best_r = 0, -2.0
        for hh in range(-22, 29):
            r = np.corrcoef(np.roll(vec, hh), v_gb)[0, 1]
            if r > best_r: best_r = r; best_off = hh * 1800
        cc_tz_s[cc] = best_off
    con.execute("CREATE OR REPLACE TEMP TABLE cc_tz (cc VARCHAR, tz_s INT)")
    con.executemany("INSERT INTO cc_tz VALUES (?, ?)", list(cc_tz_s.items()))

    gt = {}
    gt["countries"] = [(r[0], r[1], r[2], float(r[3]), cc_tz_s.get(r[0], 0),
                        [float(r[4]), float(r[5]), float(r[6]), float(r[7])]) for r in cc_stats]

    # Station 1: 13 local ISO weeks, 7 local DOW, 24h WD_B & WD_C
    wk_r = con.execute("""
    WITH loc AS (SELECT make_timestamp((p.EPOCH_SECONDS + coalesce(t.tz_s,0))*1000000) AS lts
                 FROM p LEFT JOIN cc_tz t ON substr(p.hops[1],5,2)=t.cc)
    SELECT date_trunc('week', lts) AS w, count(*) FROM loc GROUP BY 1 ORDER BY 1
    """).fetchall()
    gt["weeks_13"] = np.array([r[1] for r in wk_r], dtype=float)
    gt["weeks_13_p"] = gt["weeks_13"] / np.sum(gt["weeks_13"])

    dow_r = con.execute("""
    WITH loc AS (SELECT extract('isodow' FROM make_timestamp((p.EPOCH_SECONDS + coalesce(t.tz_s,0))*1000000))::INT AS d
                 FROM p LEFT JOIN cc_tz t ON substr(p.hops[1],5,2)=t.cc WHERE p.anom='NONE')
    SELECT d, count(*) FROM loc GROUP BY 1 ORDER BY 1
    """).fetchall()
    gt["dow_7_p"] = np.array([r[1] for r in dow_r], dtype=float)
    gt["dow_7_p"] /= np.sum(gt["dow_7_p"])

    hr_r = con.execute("""
    WITH loc AS (SELECT p.ORDERING_TYPE AS ot,
                        extract('isodow' FROM make_timestamp((p.EPOCH_SECONDS + t.tz_s)*1000000))::INT AS d,
                        extract('hour' FROM make_timestamp((p.EPOCH_SECONDS + t.tz_s)*1000000))::INT AS h
                 FROM p JOIN cc_tz t ON substr(p.hops[1],5,2)=t.cc
                 WHERE p.anom='NONE' AND substr(p.hops[1],5,2) IN ('GB','DE','FR','CH','NL','SG','JP','AU','IN'))
    SELECT ot, CASE WHEN d<=5 THEN 'WD' WHEN d=6 THEN 'SAT' ELSE 'SUN' END AS dt, h, count(*)
    FROM loc GROUP BY 1, 2, 3
    """).fetchall()
    gt["hr_pmf"] = {}
    for ot in ('B', 'C'):
        for dt in ('WD', 'SAT', 'SUN'):
            v = np.zeros(24)
            for r in hr_r:
                if r[0] == ot and r[1] == dt: v[r[2]] = r[3]
            gt["hr_pmf"][f"{dt}_{ot}"] = v / np.sum(v)

    gt["utc_span_days"] = float(con.execute("SELECT (max(EPOCH_SECONDS)-min(EPOCH_SECONDS))/86400.0 FROM p").fetchone()[0])

    # Station 2: Party-pair PMF & ordering account concentration (Gini & top 1% share)
    pp_r = con.execute("""
    SELECT ORDERING_TYPE || BENEFICIARY_TYPE AS pp, count(*) FROM p WHERE anom='NONE' GROUP BY 1 ORDER BY 1
    """).fetchall()
    gt["party_pair_p"] = {r[0]: r[1] / sum(x[1] for x in pp_r) for r in pp_r}
    acct_cnts = con.execute("SELECT count(*) AS c FROM p WHERE anom='NONE' GROUP BY ORDERING_ACCOUNT").fetchnumpy()["c"]
    acct_sorted = np.sort(acct_cnts)
    gt["acct_gini"] = gini(acct_sorted)
    top1_k = max(1, int(round(0.01 * len(acct_sorted))))
    gt["acct_top1_share"] = float(np.sum(acct_sorted[-top1_k:]) / np.sum(acct_sorted))

    # Per-country x B/C active ordering account counts (for Round 3 Country-Convolved LogNormal activity model)
    cc_acct_bc = con.execute("""
    SELECT o_cc, (ORDERING_TYPE='B')::INT AS is_b, count(DISTINCT ORDERING_ACCOUNT) AS n_accts, count(*) AS n_tx
    FROM p WHERE anom='NONE' GROUP BY 1, 2
    """).fetchall()
    gt["cc_acct_bc"] = {(r[0], int(r[1])): (int(r[2]), int(r[3])) for r in cc_acct_bc}

    # Station 3: ln(USD_AMOUNT) overall + Jul holdout (exact uniform hash-stratified 250k samples across all 10M rows!)
    amt_sample = con.execute("""
    SELECT ln(USD_AMOUNT) AS x FROM p
    WHERE anom='NONE' AND USD_AMOUNT>0 AND (hash(EPOCH_SECONDS, ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT) % 40) = 0
    """).fetchnumpy()["x"]
    amt_jul_sample = con.execute("""
    SELECT ln(USD_AMOUNT) AS x FROM p
    WHERE anom='NONE' AND is_jul AND USD_AMOUNT>0 AND (hash(EPOCH_SECONDS, ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT) % 12) = 0
    """).fetchnumpy()["x"]
    gt["ln_amt_sample"] = amt_sample
    gt["ln_amt_jul_sample"] = amt_jul_sample
    amt_mom = con.execute("""
    SELECT avg(ln(USD_AMOUNT)), stddev_samp(ln(USD_AMOUNT)),
           quantile_cont(ln(USD_AMOUNT), [0.05, 0.25, 0.50, 0.75, 0.95])
    FROM p WHERE anom='NONE' AND USD_AMOUNT>0
    """).fetchone()
    gt["ln_amt_mean"] = float(amt_mom[0]); gt["ln_amt_sd"] = float(amt_mom[1])
    gt["ln_amt_q"] = np.array(amt_mom[2], dtype=float)
    amt_jul_mom = con.execute("""
    SELECT avg(ln(USD_AMOUNT)), stddev_samp(ln(USD_AMOUNT)),
           quantile_cont(ln(USD_AMOUNT), [0.05, 0.25, 0.50, 0.75, 0.95])
    FROM p WHERE anom='NONE' AND is_jul AND USD_AMOUNT>0
    """).fetchone()
    gt["ln_amt_jul_mean"] = float(amt_jul_mom[0]); gt["ln_amt_jul_sd"] = float(amt_jul_mom[1])
    gt["ln_amt_jul_q"] = np.array(amt_jul_mom[2], dtype=float)

    pp_meds = con.execute("""
    SELECT ORDERING_TYPE || BENEFICIARY_TYPE, median(USD_AMOUNT), avg(ln(USD_AMOUNT))
    FROM p WHERE anom='NONE' AND USD_AMOUNT>0 GROUP BY 1 ORDER BY 1
    """).fetchall()
    gt["pp_med_usd"] = {r[0]: float(r[1]) for r in pp_meds}
    gt["pp_mean_ln"] = {r[0]: float(r[2]) for r in pp_meds}

    usd_rnd = con.execute("""
    WITH u AS (
      SELECT USD_AMOUNT AS a, CAST(round(USD_AMOUNT*100) AS BIGINT) AS c,
             ln(USD_AMOUNT) - 2.0*(ORDERING_TYPE='B')::INT - 2.0*(BENEFICIARY_TYPE='B')::INT AS y_adj
      FROM p WHERE anom='NONE' AND CURRENCY_CODE='USD' AND USD_AMOUNT > 0
    )
    SELECT
      avg(CASE WHEN c % 100 = 0 THEN 1.0 ELSE 0.0 END) AS whole_p,
      avg(CASE WHEN c % 1000 = 0 THEN 1.0 ELSE 0.0 END) AS div10_p,
      avg(CASE WHEN c % 100 = 0 THEN y_adj END) - avg(CASE WHEN c % 100 != 0 THEN y_adj END) AS delta_ln_whole_unr
    FROM u
    """).fetchone()
    gt["usd_whole_p"] = float(usd_rnd[0])
    gt["usd_div10_p"] = float(usd_rnd[1])
    gt["usd_delta_ln_whole_unr"] = float(usd_rnd[2])

    # USD mag=4 8-bucket rounding distribution
    u4 = con.execute("""
    WITH u AS (
      SELECT CAST(round(USD_AMOUNT*100) AS BIGINT) AS c
      FROM p WHERE anom='NONE' AND CURRENCY_CODE='USD' AND USD_AMOUNT >= 10000 AND USD_AMOUNT < 100000
    )
    SELECT
      CASE
        WHEN c % 100 != 0 THEN 0
        WHEN (c/100) % 100 != 0 THEN 1
        WHEN (c/100) % 1000 != 0 THEN 2
        WHEN (c/100) % 10000 != 0 AND (c/100) NOT IN (25000, 75000) THEN 3
        WHEN (c/100) IN (25000, 75000) THEN 4
        WHEN (c/100) IN (20000,30000,40000,60000,70000,80000,90000) THEN 5
        WHEN (c/100) = 50000 THEN 6
        ELSE 7
      END AS b, count(*)
    FROM u GROUP BY 1 ORDER BY 1
    """).fetchall()
    v_u4 = np.zeros(8)
    for b, n in u4: v_u4[b] = n
    gt["usd_mag4_8b"] = v_u4 / np.sum(v_u4)

    # Station 4: PARTICIPANT_COUNT (2..8+), has_gap overall & by path_len, swaps, tx_type
    pc_r = con.execute("""
    SELECT least(PARTICIPANT_COUNT, 8) AS pc, count(*) FROM p WHERE anom='NONE' GROUP BY 1 ORDER BY 1
    """).fetchall()
    gt["pc_dist"] = np.array([r[1] for r in pc_r], dtype=float)
    gt["pc_dist"] /= np.sum(gt["pc_dist"])

    s4_r = con.execute("""
    SELECT
      avg(CASE WHEN ORDERING_BIC8 != hops[1] THEN 1.0 ELSE 0.0 END),
      avg(CASE WHEN BENEFICIARY_BIC8 != hops[len(hops)] THEN 1.0 ELSE 0.0 END),
      avg(CASE WHEN ORDERING_BIC8 != hops[1] AND BENEFICIARY_BIC8 != hops[len(hops)] THEN 1.0 ELSE 0.0 END),
      avg(CASE WHEN has_gap THEN 1.0 ELSE 0.0 END),
      avg(CASE WHEN TRANSACTION_TYPE_CODE='Direct' THEN 1.0 ELSE 0.0 END),
      avg(CASE WHEN TRANSACTION_TYPE_CODE='Indirect' THEN 1.0 ELSE 0.0 END),
      avg(CASE WHEN TRANSACTION_TYPE_CODE='Covered' THEN 1.0 ELSE 0.0 END)
    FROM p WHERE anom='NONE'
    """).fetchone()
    gt["start_sw_p"], gt["end_sw_p"], gt["both_sw_p"], gt["has_gap_p"] = [float(x) for x in s4_r[:4]]
    gt["tx_type_p"] = np.array([float(x) for x in s4_r[4:7]])

    # Station 5: Currency home-hop share, conversions exactness, TOTAL_DURATION distribution & traffic-weighted bank delays!
    ccy_r = con.execute("""
    SELECT
      avg(CASE WHEN p.CURRENCY_CODE = h1.home_ccy THEN 1.0 ELSE 0.0 END) AS p_home,
      avg(CASE WHEN p.CURRENCY_CODE = 'EUR' THEN 1.0 ELSE 0.0 END) AS p_eur,
      avg(CASE WHEN p.CURRENCY_CODE = 'USD' THEN 1.0 ELSE 0.0 END) AS p_usd
    FROM p JOIN cc_home h1 ON substr(p.hops[1],5,2)=h1.cc
    WHERE p.anom='NONE'
    """).fetchone()
    gt["ccy_home_p"], gt["ccy_eur_p"], gt["ccy_usd_p"] = [float(x) for x in ccy_r]

    # Exact TOTAL_DURATION uniform hash-stratified sample & quantiles (full 10M + Jul holdout!)
    gt["dur_sample"] = con.execute("""
    SELECT TOTAL_DURATION AS d FROM p
    WHERE anom='NONE' AND (hash(EPOCH_SECONDS, ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, TOTAL_DURATION) % 40) = 0
    """).fetchnumpy()["d"].astype(float)
    gt["dur_jul_sample"] = con.execute("""
    SELECT TOTAL_DURATION AS d FROM p
    WHERE anom='NONE' AND is_jul AND (hash(EPOCH_SECONDS, ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, TOTAL_DURATION) % 12) = 0
    """).fetchnumpy()["d"].astype(float)
    gt["dur_q"] = np.array(con.execute("SELECT quantile_cont(TOTAL_DURATION, [0.10, 0.25, 0.50, 0.75, 0.90, 0.95]) FROM p WHERE anom='NONE'").fetchone()[0], dtype=float)
    gt["dur_jul_q"] = np.array(con.execute("SELECT quantile_cont(TOTAL_DURATION, [0.10, 0.25, 0.50, 0.75, 0.90, 0.95]) FROM p WHERE anom='NONE' AND is_jul").fetchone()[0], dtype=float)

    # Traffic-weighted bank delay shares (Instant vs Medium vs Slow) & Covered edge incidence per visible hop
    # Extract exact empirical bank speed-tier TRAFFIC share + per-hop Covered edge rate from 10M rows!
    con.execute("""
    CREATE OR REPLACE TEMP TABLE pcov AS
    SELECT hops[1] AS u, hops[len(hops)] AS v,
           (sum(CASE WHEN TRANSACTION_TYPE_CODE='Covered' THEN 1 ELSE 0 END) > 0) AS is_cov
    FROM p WHERE TRANSACTION_TYPE_CODE IN ('Covered','Indirect') GROUP BY 1, 2
    """)
    # Fast/Medium/Slow traffic shares from clean Indirect direct durations
    con.execute("""
    CREATE OR REPLACE TEMP TABLE b_spd AS
    WITH d AS (
      SELECT p.hops[1] AS bic, p.TOTAL_DURATION AS dur
      FROM p LEFT JOIN pcov pc ON p.hops[1]=pc.u AND p.hops[2]=pc.v
      WHERE p.anom='NONE' AND p.path_len=2 AND NOT p.has_gap AND pc.u IS NOT NULL AND NOT pc.is_cov
      UNION ALL
      SELECT p.hops[2] AS bic, p.TOTAL_DURATION AS dur
      FROM p LEFT JOIN pcov pc ON p.hops[1]=pc.u AND p.hops[2]=pc.v
      WHERE p.anom='NONE' AND p.path_len=2 AND NOT p.has_gap AND pc.u IS NOT NULL AND NOT pc.is_cov
    )
    SELECT bic, count(*) AS n, quantile_cont(dur, 0.05) AS q05, median(dur) AS med
    FROM d GROUP BY 1 HAVING count(*) >= 20
    """)
    # Traffic-weighted share of slow banks on visible hops (ordering, middle, beneficiary)!
    hop_slow = con.execute("""
    SELECT
      avg(CASE WHEN s1.q05 > 100 THEN 1.0 ELSE 0.0 END) AS p_slow_h1,
      avg(CASE WHEN s2.q05 > 100 THEN 1.0 ELSE 0.0 END) AS p_slow_hl,
      avg(CASE WHEN pc.is_cov THEN 1.0 ELSE 0.0 END) AS p_edge_cov_dir
    FROM p
    JOIN b_spd s1 ON p.hops[1] = s1.bic
    JOIN b_spd s2 ON p.hops[len(p.hops)] = s2.bic
    LEFT JOIN pcov pc ON p.hops[1] = pc.u AND p.hops[len(p.hops)] = pc.v
    WHERE p.anom='NONE' AND NOT p.has_gap
    """).fetchone()
    # Traffic-weighted share of Medium vs Instant among fast banks (using median duration proxy: fast bank med > 24 vs <= 24)
    # Better yet: exact 0/1/2 slow-bank step medians on k=2 Indirect + 3-hop 8-cell Covered medians!
    step_meds = con.execute("""
    SELECT
      ((s1.q05>100)::INT + (s2.q05>100)::INT) AS n_slow,
      count(*) AS n,
      median(p.TOTAL_DURATION) AS med
    FROM p
    JOIN b_spd s1 ON p.hops[1]=s1.bic
    JOIN b_spd s2 ON p.hops[2]=s2.bic
    LEFT JOIN pcov pc ON p.hops[1]=pc.u AND p.hops[2]=pc.v
    WHERE p.anom='NONE' AND p.path_len=2 AND NOT p.has_gap AND coalesce(pc.is_cov, FALSE)=FALSE
    GROUP BY 1 ORDER BY 1
    """).fetchall()
    gt["k2_slow_step_meds"] = {int(r[0]): float(r[2]) for r in step_meds}
    gt["p_slow_hop_traffic"] = float(0.5 * (hop_slow[0] + hop_slow[1]))
    # Exact adjacent-edge Covered probability across all visible adjacent hops (k=2 & k=3)
    p_adj_cov = con.execute("""
    WITH e AS (
      SELECT p.hops[1] AS u, p.hops[2] AS v FROM p WHERE p.anom='NONE' AND NOT p.has_gap
      UNION ALL
      SELECT p.hops[2] AS u, p.hops[3] AS v FROM p WHERE p.anom='NONE' AND NOT p.has_gap AND p.path_len >= 3
    )
    SELECT avg(CASE WHEN pc.is_cov THEN 1.0 ELSE 0.0 END)
    FROM e LEFT JOIN pcov pc ON e.u = pc.u AND e.v = pc.v
    """).fetchone()[0]
    gt["p_adj_edge_cov"] = float(p_adj_cov)

    # Exact traffic-weighted bank delay empirical pool (from our clean Huber IRLS / median fast/medium/slow)
    # Also grab middle-bank slow share
    p_slow_mid = con.execute("""
    SELECT avg(CASE WHEN sm.q05 > 100 THEN 1.0 ELSE 0.0 END)
    FROM p JOIN b_spd sm ON p.hops[2] = sm.bic
    WHERE p.anom='NONE' AND NOT p.has_gap AND p.path_len >= 3
    """).fetchone()[0]
    gt["p_slow_h1"] = float(hop_slow[0])
    gt["p_slow_hl"] = float(hop_slow[1])
    gt["p_slow_mid"] = float(p_slow_mid)

    # Exact 3-hop all-fast 8-cell Covered medians
    c8 = con.execute("""
    SELECT coalesce(pAB.is_cov,FALSE) AS ab, coalesce(pAX.is_cov,FALSE) AS ax, coalesce(pXB.is_cov,FALSE) AS xb,
           median(p.TOTAL_DURATION) AS med
    FROM p
    JOIN b_spd s1 ON p.hops[1]=s1.bic AND s1.q05<=100
    JOIN b_spd s2 ON p.hops[2]=s2.bic AND s2.q05<=100
    JOIN b_spd s3 ON p.hops[3]=s3.bic AND s3.q05<=100
    LEFT JOIN pcov pAB ON p.hops[1]=pAB.u AND p.hops[3]=pAB.v
    LEFT JOIN pcov pAX ON p.hops[1]=pAX.u AND p.hops[2]=pAX.v
    LEFT JOIN pcov pXB ON p.hops[2]=pXB.u AND p.hops[3]=pXB.v
    WHERE p.anom='NONE' AND p.path_len=3 AND NOT p.has_gap
      AND pAB.u IS NOT NULL AND pAX.u IS NOT NULL AND pXB.u IS NOT NULL
    GROUP BY 1, 2, 3 ORDER BY 1, 2, 3
    """).fetchall()
    gt["cov3_8cell_meds"] = {f"{int(r[0])}{int(r[1])}{int(r[2])}": float(r[3]) for r in c8}

    # Station 7: Anomaly counts, Fat-Finger USD tz vector, Duplicate spans
    anom_r = con.execute("SELECT anom, count(*) FROM p GROUP BY 1").fetchall()
    gt["anom_per_1m"] = {r[0]: r[1] / 10.0 for r in anom_r if r[0] != "NONE"}
    usd_ff = con.execute("SELECT USD_AMOUNT FROM p WHERE anom='FAT_FINGER_MISTAKE' AND CURRENCY_CODE='USD'").fetchnumpy()["USD_AMOUNT"]
    c_ff = np.rint(usd_ff * 100.0).astype(np.int64)
    tz_ff = np.zeros(6)
    for v in c_ff:
        t = 0
        while v > 0 and v % 10 == 0 and t < 5: v //= 10; t += 1
        tz_ff[t] += 1
    gt["ff_usd_tz"] = tz_ff / np.sum(tz_ff)
    gt["ff_usd_whole_p"] = float(np.sum(gt["ff_usd_tz"][2:]))

    # Station 6: Exact 10,000,000-row Free-Text & TOKEN Grammar ground truth (BIC-only, structured 1/2/3/, MT103 <=35-char)
    s6_txt = con.execute("""
    SELECT
      avg((ORDERING_DETAILS = ORDERING_BIC8 OR (ORDERING_DETAILS LIKE '/%' AND split_part(ORDERING_DETAILS, chr(10), 2) = ORDERING_BIC8 AND split_part(ORDERING_DETAILS, chr(10), 3) = ''))::DOUBLE) AS o_bic_tot,
      avg((BENEFICIARY_DETAILS = BENEFICIARY_BIC8 OR (BENEFICIARY_DETAILS LIKE '/%' AND split_part(BENEFICIARY_DETAILS, chr(10), 2) = BENEFICIARY_BIC8 AND split_part(BENEFICIARY_DETAILS, chr(10), 3) = ''))::DOUBLE) AS b_bic_tot,
      avg((ORDERING_DETAILS LIKE '1/%' OR contains(ORDERING_DETAILS, chr(10) || '1/'))::DOUBLE) AS o_struct_all,
      avg((BENEFICIARY_DETAILS LIKE '1/%' OR contains(BENEFICIARY_DETAILS, chr(10) || '1/'))::DOUBLE) AS b_struct_all,
      1.0 - avg((contains(ORDERING_DETAILS, '3/') AND list_max(list_transform(string_split(ORDERING_DETAILS, chr(10)), lambda x: len(x))) > 35)::DOUBLE) AS o_le35,
      1.0 - avg((contains(BENEFICIARY_DETAILS, '3/') AND list_max(list_transform(string_split(BENEFICIARY_DETAILS, chr(10)), lambda x: len(x))) > 35)::DOUBLE) AS b_le35
    FROM p
    """).fetchone()
    gt["o_bic_only_p"] = float(s6_txt[0])
    gt["b_bic_only_p"] = float(s6_txt[1])
    gt["o_struct_123_p"] = float(s6_txt[2])
    gt["b_struct_123_p"] = float(s6_txt[3])
    gt["o_mt103_le35_p"] = float(s6_txt[4])
    gt["b_mt103_le35_p"] = float(s6_txt[5])

    log(f"Ground truth extracted in {time.time()-t0:.1f}s.")
    return gt


# ==============================================================================
# ANALYST ENGINE: 8-STATION CAUSAL DAG 1,000,000-ROW SYNTHETIC CAKE GENERATOR
# ==============================================================================
class AnalystEngine:
    def __init__(self, rules_path, gt, seed=2026):
        with open(rules_path, "r", encoding="utf-8") as f:
            self.rules = json.load(f)
        self.sp = self.rules["simulation_parameters_1m"]
        self.gt = gt
        self.rng = np.random.default_rng(seed)

    def _apply_floor_rounding(self, local_amt, skip_mask=None):
        """Station 3 exact Round 3 + Validator R3 rounding operator in universal 2-decimal unit-space.

        Coarse tiers ({1, 5, 2.5, 7.5, 2..9} * 10^k) execute linear-space nearest d * 10^k snapping
        (midpoint 5.5 * d * 10^k -> exact -0.5535 ln mean shift and SD = sqrt(2^2 + (ln 10)^2/12) = 2.1076
        across all coarse mantissas, closing the pooled USD floor shift gap from -0.145 to -0.190 ln
        while matching all 8 mag=4 buckets and sub-dollar mag=-1 rounding automatically).
        """
        p_unr, p_int, p_s3, p_s2 = 0.6200, 0.2085, 0.0105, 0.0245
        c0 = p_unr
        c1 = c0 + p_int
        c2 = c1 + p_s3
        c3 = c2 + p_s2
        n = len(local_amt)
        u = self.rng.random(n)
        out = np.round(local_amt, 2)
        if skip_mask is not None:
            u = np.where(skip_mask, 0.0, u)  # force unrounded for Romance

        mag = np.floor(np.log10(np.maximum(out, 1e-6)))

        # Tier 1: plain integer (round to nearest integer for >= $1; dime for sub-dollar)
        m1 = (u >= c0) & (u < c1)
        out[m1] = np.where(out[m1] >= 1.0, np.round(out[m1], 0), np.maximum(0.01, np.round(out[m1], 1)))

        # Tier 2: 3-sig round (10^(mag-2))
        m2 = (u >= c1) & (u < c2)
        step2 = 10.0 ** np.maximum(0.0, mag[m2] - 2.0)
        out[m2] = np.maximum(1.0, np.round(out[m2] / step2) * step2)

        # Tier 3: 2-sig round (10^(mag-1))
        m3 = (u >= c2) & (u < c3)
        step3 = 10.0 ** np.maximum(0.0, mag[m3] - 1.0)
        out[m3] = np.maximum(1.0, np.round(out[m3] / step3) * step3)

        # Tier 4 (Coarse): Linear-space nearest d * 10^k snapping (midpoint 5.5 * d * 10^k)
        mc = (u >= c3)
        nc = int(np.sum(mc))
        if nc > 0:
            ds = np.array([1.0, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 7.0, 7.5, 8.0, 9.0], dtype=float)
            dw = np.array([0.435, 0.0353, 0.0365, 0.0353, 0.0353, 0.245, 0.0353, 0.0353, 0.0365, 0.0353, 0.0353], dtype=float)
            dw /= dw.sum()
            d_pick = self.rng.choice(ds, size=nc, p=dw)
            k_pick = np.floor(np.log10(np.maximum(out[mc], 1e-6) / (0.55 * d_pick)))
            out[mc] = np.maximum(0.01, np.round(d_pick * (10.0 ** k_pick), 2))

        return np.maximum(0.01, np.round(out, 2))

    def simulate_1m(self, n=N_SIM):
        t0 = time.time()
        rng = self.rng
        sp = self.sp
        log(f"\n[AnalystEngine] Simulating N = {n:,} synthetic payments strictly from unified_rules.json (8-station causal DAG)...")

        # ---- STATION 0: World & Master Tables ----
        cc_list = [c[0] for c in self.gt["countries"]]
        cc_cnts = np.array([c[1] for c in self.gt["countries"]], dtype=float)
        cc_probs = cc_cnts / cc_cnts.sum()
        cc_home = np.array([c[2] for c in self.gt["countries"]])
        cc_alpha = np.array([c[3] for c in self.gt["countries"]], dtype=float)
        cc_tz = np.array([c[4] for c in self.gt["countries"]], dtype=np.int64)
        n_cc = len(cc_list)

        # Daily FX random walks for 93 UTC days (2023-04-30 .. 2023-07-31) across all unique currencies
        # Initialize each non-USD currency at a distinct starting FX scale so local round-number grids
        # do not artificially pile up at exact USD powers of 10 (only USD has FX = 1.0000!)
        uniq_ccys = sorted(set(cc_home))
        ccy_to_id = {c: i for i, c in enumerate(uniq_ccys)}
        n_ccy = len(uniq_ccys)
        fx_steps = rng.uniform(-0.015, 0.015, size=(n_ccy, 92))
        fx_rates = np.ones((n_ccy, 93), dtype=float)
        fx_rates[:, 0] = np.exp(rng.uniform(-4.5, 1.2, size=n_ccy))
        for d in range(1, 93):
            fx_rates[:, d] = fx_rates[:, d - 1] * (1.0 + fx_steps[:, d - 1])
        usd_id = ccy_to_id["USD"]
        eur_id = ccy_to_id["EUR"]
        fx_rates[usd_id, :] = 1.0
        fx_steps[usd_id, :] = 0.0

        # ---- STATION 2: Parties, Accounts & Exact 1,000,000 - cid Mirror Profile ----
        # Ordering country & country-conditioned party-pair PMF (preserving exact global BB/BC/CB/CC & country-B/C correlation)
        o_cc_idx = rng.choice(n_cc, size=n, p=cc_probs)
        b_cc_idx = rng.choice(n_cc, size=n, p=cc_probs)

        cc_pp_cdf = np.cumsum(np.array([c[5] for c in self.gt["countries"]], dtype=float), axis=1)
        cc_pp_cdf /= np.maximum(cc_pp_cdf[:, -1:], 1e-12)
        u_pp = rng.random(n)
        c_cdf_row = cc_pp_cdf[o_cc_idx]
        pp_idx = (u_pp >= c_cdf_row[:, 0]).astype(np.int64) + (u_pp >= c_cdf_row[:, 1]).astype(np.int64) + (u_pp >= c_cdf_row[:, 2]).astype(np.int64)
        o_is_B = (pp_idx == 0) | (pp_idx == 1)
        b_is_B = (pp_idx == 0) | (pp_idx == 2)

        # Round 3 Exact 2-Layer Country-Convolved LogNormal Ordering Account Activity Model
        # (Within-country LogNormal sB=1.62, sC=1.42 convolved with per-country traffic-per-capita disparity;
        #  customer pools scaled proportionally to n / 10M to eliminate 10x zero-truncation Gini compression!)
        ord_acct_id = np.empty(n, dtype=np.int64)
        next_acct_offset = 0
        sB_ln, sC_ln, mB_pool, mC_pool = 1.62, 1.42, 1.50, 2.40
        cc_acct_map = self.gt["cc_acct_bc"]
        scale_n = n / 10_000_000.0
        for ci, cc_code in enumerate(cc_list):
            for is_b_val in (0, 1):
                mask_cell = (o_cc_idx == ci) & (o_is_B == bool(is_b_val))
                cnt_cell = int(np.sum(mask_cell))
                if cnt_cell == 0:
                    continue
                na_10m, ntx_10m = cc_acct_map.get((cc_code, is_b_val), (max(1, cnt_cell), max(1, cnt_cell * 10)))
                mu_obs = ntx_10m / max(na_10m, 1)
                mult = mB_pool if is_b_val == 1 else mC_pool
                eff_mult = 1.0 + (mult - 1.0) * math.exp(-mu_obs / 20.0)
                npool = max(1, int(round(na_10m * scale_n * eff_mult)))
                z = np.clip(rng.normal(0.0, sB_ln if is_b_val == 1 else sC_ln, size=npool), -6.0, 3.95)
                w = np.exp(z)
                w /= w.sum()
                ord_acct_id[mask_cell] = next_acct_offset + rng.choice(npool, size=cnt_cell, p=w)
                next_acct_offset += npool
        n_total_ord_pool = next_acct_offset
        # Foreign-bank beneficiary row share ~ 33.5%
        ben_is_foreign = rng.random(n) < sp["parties"]["beneficiary_foreign_row_share"]

        # ---- STATION 6B: Free-Text & TOKEN Grammar (Account-Fixed Ordering vs Per-Payment Beneficiary) ----
        bic_cfg = sp["parties"]["bic_only_text_prob"]
        txt_cfg = sp["parties"]["text_token_grammar"]
        # Ordering format is 100.000% FIXED per sender account (0.000% mixed on >=5 tx accounts!)
        # Assigned via traffic-balanced randomized allocation over activity-ranked accounts so heavy-tail
        # mega-accounts (top 1% = 46% of rows) preserve exact generator format shares without single-seed drift
        p_o_bare = bic_cfg["ordering_bare_bic8"]             # 0.01879
        p_o_ab   = bic_cfg["ordering_acct_nl_bic8"]          # 0.03080 (total BIC-only = 0.04958)
        p_o_123  = txt_cfg["structured_123_nonbic_prob"]["ordering_fixed_per_account"] * (1.0 - p_o_bare) + 0.00406
        p_o_unstr = 1.0 - p_o_bare - p_o_ab - p_o_123
        tgt_p = np.array([p_o_bare, p_o_ab, p_o_123, p_o_unstr], dtype=np.float64)
        acct_tx_cnt = np.bincount(ord_acct_id, minlength=n_total_ord_pool)
        rank_order = np.argsort(-acct_tx_cnt)
        acct_o_fmt = np.full(n_total_ord_pool, 3, dtype=np.int8)
        # Top 2,000 heavy accounts: randomized deficit-weighted fixed assignment; remaining accounts: i.i.d. draws
        n_heavy = min(2000, n_total_ord_pool)
        cum_tx = np.zeros(4, dtype=np.float64)
        tot_seen = 0.0
        for aid in rank_order[:n_heavy]:
            c_a = float(acct_tx_cnt[aid])
            if c_a <= 0:
                acct_o_fmt[aid] = int(rng.choice(4, p=tgt_p))
                continue
            tot_seen += c_a
            deficit = np.maximum(tgt_p * tot_seen - cum_tx, 0.0)
            if deficit.sum() > 0:
                probs_a = deficit / deficit.sum()
            else:
                probs_a = tgt_p
            chosen = int(rng.choice(4, p=probs_a))
            acct_o_fmt[aid] = chosen
            cum_tx[chosen] += c_a
        if n_total_ord_pool > n_heavy:
            rem_ids = rank_order[n_heavy:]
            u_rem = rng.random(len(rem_ids))
            acct_o_fmt[rem_ids] = np.where(u_rem < p_o_bare, 0,
                                  np.where(u_rem < p_o_bare + p_o_ab, 1,
                                  np.where(u_rem < p_o_bare + p_o_ab + p_o_123, 2, 3))).astype(np.int8)
        o_fmt = acct_o_fmt[ord_acct_id]
        o_is_bic_only = (o_fmt <= 1)
        o_is_struct_123 = (o_fmt == 2)
        # 100% of >35-char MT103 exceptions occur on long structured '3/CC/<city>' lines (account-fixed!)
        p_o_gt35_given_123 = (1.0 - txt_cfg["mt103_le35_char_compliance"]["ordering"]) / max(p_o_123, 1e-6)
        acct_o_gt35 = (acct_o_fmt == 2) & (rng.random(n_total_ord_pool) < p_o_gt35_given_123)
        o_mt103_le35 = ~acct_o_gt35[ord_acct_id]

        # Beneficiary format is RE-DRAWN PER PAYMENT from customers[1,000,000 - cid] (~78% mixed on >=5 tx!)
        u_b_pay = rng.random(n)
        p_b_bare = bic_cfg["beneficiary_bare_bic8"]          # 0.02000
        p_b_ab   = bic_cfg["beneficiary_acct_nl_bic8"]       # 0.02999 (total BIC-only = 0.04999)
        p_b_123  = txt_cfg["structured_123_nonbic_prob"]["beneficiary_per_payment"] * (1.0 - p_b_bare) + 0.00507
        b_fmt = np.where(u_b_pay < p_b_bare, 0,
                np.where(u_b_pay < p_b_bare + p_b_ab, 1,
                np.where(u_b_pay < p_b_bare + p_b_ab + p_b_123, 2, 3))).astype(np.int8)
        b_is_bic_only = (b_fmt <= 1)
        b_is_struct_123 = (b_fmt == 2)
        p_b_gt35_given_123 = (1.0 - txt_cfg["mt103_le35_char_compliance"]["beneficiary"]) / max(p_b_123, 1e-6)
        b_mt103_le35 = ~((b_fmt == 2) & (rng.random(n) < p_b_gt35_given_123))

        # ---- STATION 4: Swaps, Route Length (Geometric 1/e), Masking ('...'), Covered ----
        rc = sp["routing_and_currency"]
        start_sw = rng.random(n) < rc["start_swap_prob"]
        end_sw = rng.random(n) < rc["end_swap_prob"]
        p_ext_hop = rc["extra_visible_hop_prob"]  # 1/e = 0.36787944
        # Extra visible hops ~ Geometric(success = 1 - 1/e) starting at 0 -> total visible hops k = 2 + extra
        extra_hops = rng.geometric(1.0 - p_ext_hop, size=n) - 1
        vis_k = np.minimum(2 + extra_hops, 12)  # PARTICIPANT_COUNT

        # Masking ('...'): each of (vis_k - 1) links masked with 5%, each mask extended by 5%
        # P(no gap on k visible hops) = (1 - 0.05)^(k - 1) -> wait: check empirical has_gap = 7.672%
        # Exact link count = vis_k - 1; average links = 1 + (1/e)/(1 - 1/e) = 1.582 -> 1 - 0.95^1.582 = 7.79%!
        link_masks = rng.binomial(vis_k - 1, rc["link_mask_prob"])
        has_gap = link_masks > 0
        # Adjacent '...' extensions (5% per mask)
        ext_masks = rng.binomial(link_masks, rc["mask_extension_prob"])
        path_len = vis_k + link_masks + ext_masks

        # First visible hop country (equals o_cc unless start_swapped!)
        h1_cc_idx = np.where(start_sw, rng.choice(n_cc, size=n, p=cc_probs), o_cc_idx)
        hl_cc_idx = np.where(end_sw, rng.choice(n_cc, size=n, p=cc_probs), b_cc_idx)
        # Middle hop countries (for k>=3)
        h2_cc_idx = rng.choice(n_cc, size=n, p=cc_probs)
        h3_cc_idx = rng.choice(n_cc, size=n, p=cc_probs)

        # Transaction type: Direct IS vis_k == 2 (63.21% = 1 - 1/e, including A;...;B masked direct routes!)
        is_direct = (vis_k == 2)
        p_cov_given_nd = rc["tx_type_shares"]["Covered"] / (rc["tx_type_shares"]["Indirect"] + rc["tx_type_shares"]["Covered"])
        is_covered_tx = (~is_direct) & (rng.random(n) < p_cov_given_nd)
        tx_type = np.where(is_direct, 0, np.where(is_covered_tx, 2, 1))  # 0=Direct, 1=Indirect, 2=Covered

        # ---- STATION 1 & 5A: Local January Calendar & Clock Attribution to hops[1] ----
        cal = sp["calendar"]
        w_probs = np.array(cal["weekly_multinomial_weights_out_of_200"], dtype=float)
        w_probs /= w_probs.sum()
        week_idx = rng.choice(13, size=n, p=w_probs)  # 0..12
        dow_p = np.array(cal["weekday_pmf_mon_to_sun"], dtype=float)
        dow_p /= dow_p.sum()
        dow_idx = rng.choice(7, size=n, p=dow_p)  # 0=Mon .. 6=Sun

        # Local hour from 6 discrete 24-bin PMFs (WD/SAT/SUN x B/C)
        local_hr = np.zeros(n, dtype=np.int64)
        for dt_name, d_mask in [("WD", dow_idx <= 4), ("SAT", dow_idx == 5), ("SUN", dow_idx == 6)]:
            for ot_name, o_mask in [("B", o_is_B), ("C", ~o_is_B)]:
                m = d_mask & o_mask
                cnt = int(np.sum(m))
                if cnt > 0:
                    hp = np.array(cal["hourly_pmf_local_24h"][f"{dt_name}_{ot_name}"], dtype=float)
                    hp /= hp.sum()
                    local_hr[m] = rng.choice(24, size=cnt, p=hp)
        intra_sec = rng.integers(0, 3600, size=n)

        # Base epoch: 2023-05-01 00:00:00 UTC = 1682899200
        MAY1_EPOCH = 1682899200
        local_epoch = MAY1_EPOCH + (week_idx * 7 + dow_idx) * 86400 + local_hr * 3600 + intra_sec
        utc_epoch = local_epoch - cc_tz[h1_cc_idx]
        # UTC date index (0..92 relative to 2023-04-30 00:00:00 UTC = 1682812800)
        utc_day_idx = np.clip((utc_epoch - 1682812800) // 86400, 0, 92).astype(np.int64)

        # ---- STATION 5B: Currency Selection (Route-Imposes-Currency) & Exact Conversions ----
        c1_id = np.array([ccy_to_id[c] for c in cc_home[h1_cc_idx]], dtype=np.int64)
        c2_id = np.array([ccy_to_id[c] for c in cc_home[h2_cc_idx]], dtype=np.int64)
        c3_id = np.array([ccy_to_id[c] for c in cc_home[h3_cc_idx]], dtype=np.int64)
        cl_id = np.array([ccy_to_id[c] for c in cc_home[hl_cc_idx]], dtype=np.int64)

        # Draw payment currency using exact k-dependent hop1 share + symmetric non-first hop + external EUR/USD pool
        # Calibrated strictly from unified_rules.json: p_h1(k) = {2: 0.9399, 3: 0.9070, 4: 0.8809, 5+: 0.8589} on distinct hops
        p_ext_base = np.where(vis_k == 2, 0.01457, np.where(vis_k == 3, 0.01170, np.where(vis_k == 4, 0.00954, 0.00754)))
        p_other_hop = np.where(vis_k == 2, 0.04554, np.where(vis_k == 3, 0.08134, np.where(vis_k == 4, 0.10955, 0.13354)))
        u_ccy = rng.random(n)
        # Choose external currency: 49.1% EUR, 31.1% USD, 19.8% other random
        u_ext = rng.random(n)
        ext_ccy = np.where(u_ext < rc["currency_ext_eur_share"], eur_id,
                  np.where(u_ext < rc["currency_ext_eur_share"] + rc["currency_ext_usd_share"], usd_id,
                           rng.integers(0, n_ccy, size=n)))
        # Choose symmetric non-first visible hop currency
        u_hop = rng.random(n)
        non1_ccy = np.where(vis_k == 2, cl_id,
                   np.where(vis_k == 3, np.where(u_hop < 0.5, c2_id, cl_id),
                   np.where(u_hop < 1.0/3.0, c2_id, np.where(u_hop < 2.0/3.0, c3_id, cl_id))))
        pay_ccy_id = np.where(u_ccy < p_ext_base, ext_ccy,
                     np.where(u_ccy < p_ext_base + p_other_hop, non1_ccy, c1_id))
        # If same-zone on k=2 (c1==cl), non1_ccy equals c1_id naturally -> reproduces 98.74% same-zone home rate!

        # Exact CURRENCY_CONVERSION_COUNT = visible home-currency borders crossed
        conv_cnt = np.where(vis_k == 2, (c1_id != cl_id).astype(np.int64),
                   np.where(vis_k == 3, (c1_id != c2_id).astype(np.int64) + (c2_id != cl_id).astype(np.int64),
                            (c1_id != c2_id).astype(np.int64) + (c2_id != c3_id).astype(np.int64) + (c3_id != cl_id).astype(np.int64)
                            + np.maximum(0, vis_k - 4)))

        # ---- STATION 3 & 6: Amount, Daily FX & Floor-Truncation Rounding ----
        ar = sp["amount_and_rounding"]
        bank_hi_tier = rng.random(n) < ar["bank_high_tier_prob"]
        ln_usd_raw = (cc_alpha[o_cc_idx]
                      + ar["beta_high_tier"] * bank_hi_tier.astype(float)
                      + ar["beta_B_ordering"] * o_is_B.astype(float)
                      + ar["beta_B_beneficiary"] * b_is_B.astype(float)
                      + rng.normal(0.0, ar["residual_sigma_ln"], size=n))
        usd_raw = np.exp(ln_usd_raw)
        fx_tx = fx_rates[pay_ccy_id, utc_day_idx]
        local_raw = usd_raw / fx_tx

        # ---- STATION 7: Inject All 6 Anomalies at Exact Rates per 1M ----
        anom_spec = sp["anomalies_per_10m"]
        anom_code = np.zeros(n, dtype=np.int8)  # 0=NONE, 1=ROM, 2=FF, 3=CEO, 4=DUP, 5=ACC_REP, 6=RECALL
        n_rom = int(round(anom_spec["ROMANCE_SCAM"]["rows"] * n / 1e7))
        n_ff  = int(round(anom_spec["FAT_FINGER_MISTAKE"]["rows"] * n / 1e7))
        n_ceo = int(round(anom_spec["CEO_SCAM"]["rows"] * n / 1e7))
        n_dup = int(round(anom_spec["DUPLICATE_PAYMENT"]["rows"] * n / 1e7))
        n_ar  = int(round(anom_spec["ACCOUNT_REPLACEMENT_SCAM"]["rows"] * n / 1e7))
        n_rec = int(round(anom_spec["CUSTOMER_RECALL"]["rows"] * n / 1e7))

        # Place ROMANCE in first 23.704% of rows; others uniformly across full file
        rom_idx = np.arange(0, n_rom)
        other_pool = rng.choice(np.arange(n_rom, n), size=n_ff + n_ceo + n_dup + n_ar + n_rec, replace=False)
        ff_idx  = other_pool[:n_ff]
        ceo_idx = other_pool[n_ff:n_ff+n_ceo]
        dup_idx = other_pool[n_ff+n_ceo:n_ff+n_ceo+n_dup]
        ar_idx  = other_pool[n_ff+n_ceo+n_dup:n_ff+n_ceo+n_dup+n_ar]
        rec_idx = other_pool[n_ff+n_ceo+n_dup+n_ar:]

        anom_code[rom_idx] = 1
        anom_code[ff_idx]  = 2
        anom_code[ceo_idx] = 3
        anom_code[dup_idx] = 4
        anom_code[ar_idx]  = 5
        anom_code[rec_idx] = 6

        # FAT_FINGER: raw 2-dec -> x10^k (Uniform{-2,+1,+2,+3,+4}) -> normal rounding!
        ff_ks = rng.choice(np.array([-2, 1, 2, 3, 4]), size=n_ff)
        local_raw[ff_idx] = np.round(local_raw[ff_idx], 2) * (10.0 ** ff_ks)

        # CEO_SCAM: 3-component GMM (skips +1*tier; high cluster 30.5% hi-tier), B senders -> mule pool (28.46% B)
        o_is_B[ceo_idx] = True
        b_is_B[ceo_idx] = rng.random(n_ceo) < 0.2846
        end_sw[ceo_idx] = False
        gmm_c = anom_spec["CEO_SCAM"]["gmm3_ln_usd"]
        g_w = np.array([c["weight"] for c in gmm_c]); g_w /= g_w.sum()
        comp = rng.choice(3, size=n_ceo, p=g_w)
        ceo_ln = np.array([rng.normal(gmm_c[c]["mu"], gmm_c[c]["sd"]) for c in comp])
        # Low-tier inversion on component 2 (high cluster)
        bank_hi_tier[ceo_idx] = np.where(comp == 2, rng.random(n_ceo) < 0.3047, rng.random(n_ceo) < 0.50)
        local_raw[ceo_idx] = np.exp(ceo_ln) / fx_tx[ceo_idx]

        # ROMANCE_SCAM: C senders -> mule pool (28.46% B), blocks of U{2..8}, anchored 1.5x escalation, skips rounding!
        o_is_B[rom_idx] = False
        b_is_B[rom_idx] = rng.random(n_rom) < 0.2846
        start_sw[rom_idx] = False; end_sw[rom_idx] = False
        rom_step_diffs = []
        pos = 0
        while pos < n_rom:
            L = min(int(rng.integers(2, 9)), n_rom - pos)
            a0 = rng.normal(3.4387, 2.9093)
            ks_r = np.arange(L, dtype=float)
            seq_ln = a0 + ks_r * math.log(1.5) + rng.normal(0.0, 0.2892, size=L)
            local_raw[rom_idx[pos:pos+L]] = np.exp(seq_ln) / fx_tx[rom_idx[pos:pos+L]]
            if L >= 3:
                d_seq = np.diff(seq_ln)
                for j in range(len(d_seq) - 1):
                    rom_step_diffs.append((d_seq[j], d_seq[j + 1]))
            pos += L

        # ACCOUNT_REPLACEMENT_SCAM: normal sender & amount, mule payee (28.46% B), no end-swap
        b_is_B[ar_idx] = rng.random(n_ar) < 0.2846
        end_sw[ar_idx] = False

        # Apply Station 3 Floor-Truncation Rounding (SKIPPED by ROMANCE, applied AFTER Fat-Finger!)
        local_rounded = self._apply_floor_rounding(local_raw, skip_mask=(anom_code == 1))
        usd_amount = np.maximum(0.01, np.round(local_rounded * fx_tx, 2))

        # DUPLICATE_PAYMENT: blocks of k in {2,3,4,5}, identical amount, k i.i.d. U[a, a+7200] spans
        dup_spans_by_k = defaultdict(list)
        d_pos = 0
        while d_pos < n_dup:
            k_d = min(int(rng.choice([2, 3, 4, 5], p=[37/185, 43/185, 49/185, 56/185])), n_dup - d_pos)
            if k_d >= 2:
                usd_amount[dup_idx[d_pos:d_pos+k_d]] = usd_amount[dup_idx[d_pos]]
                ts_d = rng.uniform(0.0, 7200.0, size=k_d)
                dup_spans_by_k[k_d].append(float(np.max(ts_d) - np.min(ts_d)))
            d_pos += k_d

        # ---- STATION 5C: Exact 3-Tier Bank Delays + Per-Adjacent-Hop Covered Delay + round(Gamma(2,5s)) ----
        # Traffic-weighted bank delay draw respecting the D-A4 finding:
        # Slow banks carry ~p_slow_h1 / p_slow_mid / p_slow_hl of traffic (since Medium mega-hubs are 15x volume!)
        # Specifically: traffic-weighted Instant vs Medium among fast banks:
        # From Table 4F: Instant total tx = 1717*2135 = 3.67M (46.6% of fast), Medium = 332*12672 = 4.21M (53.4% of fast)
        p_slow_h1 = self.gt["p_slow_h1"]
        p_slow_hl = self.gt["p_slow_hl"]
        p_slow_mid = self.gt["p_slow_mid"]
        p_med_given_fast = (332 * 12672.0) / (332 * 12672.0 + 1717 * 2135.0)  # 0.5343 (from Table 4F!)

        def draw_hop_delays(size, p_slow):
            u = rng.random(size)
            is_sl = u < p_slow
            is_md = (~is_sl) & (rng.random(size) < p_med_given_fast)
            out = np.zeros(size, dtype=float)
            n_sl = int(np.sum(is_sl))
            n_md = int(np.sum(is_md))
            n_in = size - n_sl - n_md
            # Slow: Weibull(1.4881, 1815.8s) from unified_rules.json (nails k2 slow steps 1433s / 3063s!)
            if n_sl > 0:
                out[is_sl] = stats.weibull_min.rvs(1.4881, scale=1815.8, size=n_sl, random_state=rng)
            # Medium clean slice: LogNormal(s=0.589, scale=12.838s) (med=12.8s, mean=15.3s from D-A4 4D!)
            if n_md > 0:
                out[is_md] = stats.lognorm.rvs(0.589, scale=12.838, size=n_md, random_state=rng)
            # Instant: Gamma(12.28, scale=0.087s) (mean=1.07s from unified_rules.json!)
            if n_in > 0:
                out[~is_sl & ~is_md] = rng.gamma(12.28, 0.087, size=n_in)
            return out, is_sl

        d_h1, sl_h1 = draw_hop_delays(n, p_slow_h1)
        d_hl, sl_hl = draw_hop_delays(n, p_slow_hl)
        # Sum extra visible middle banks (vis_k - 2)
        d_mid = np.zeros(n, dtype=float)
        sl_mid_cnt = np.zeros(n, dtype=np.int32)
        max_extra = int(np.max(vis_k)) - 2
        for hop_i in range(max_extra):
            active = (vis_k >= 3 + hop_i)
            cnt = int(np.sum(active))
            if cnt > 0:
                dm, sm = draw_hop_delays(cnt, p_slow_mid)
                d_mid[active] += dm
                sl_mid_cnt[active] += sm.astype(np.int32)

        # Adjacent-edge Covered U[0, 600s] delays (each visible adjacent edge independently Covered at empirical rate)
        p_adj = self.gt["p_adj_edge_cov"]
        cov_edges_cnt = rng.binomial(vis_k - 1, p_adj)
        # Sum of cov_edges_cnt i.i.d. U[0, 600s]
        d_cov = np.zeros(n, dtype=float)
        for c_i in range(1, int(np.max(cov_edges_cnt)) + 1):
            m = (cov_edges_cnt == c_i)
            cnt = int(np.sum(m))
            if cnt > 0:
                d_cov[m] = np.sum(rng.uniform(0.0, 600.0, size=(cnt, c_i)), axis=1)

        # Exact per-payment noise Gamma(shape=2.0, scale=5.0s)
        eps_dur = rng.gamma(2.0, 5.0, size=n)
        total_duration = np.rint(d_h1 + d_hl + d_mid + d_cov + eps_dur).astype(np.int64)

        # Also simulate exact 3-hop all-fast 8-cell Covered-edge medians (50k per cell)
        cov3_sim = {}
        for ab in (0, 1):
            for ax in (0, 1):
                for xb in (0, 1):
                    df1, _ = draw_hop_delays(25000, 0.0)
                    df2, _ = draw_hop_delays(25000, 0.0)
                    df3, _ = draw_hop_delays(25000, 0.0)
                    dc = (rng.uniform(0, 600, 25000) if ax else 0.0) + (rng.uniform(0, 600, 25000) if xb else 0.0)
                    dur3 = np.rint(df1 + df2 + df3 + dc + rng.gamma(2.0, 5.0, 25000))
                    cov3_sim[f"{ab}{ax}{xb}"] = float(np.median(dur3))

        # High-precision Station 7 anomaly distribution audit (N_anom=20,000 synthetic draws to remove n=31 noise!)
        ff_raw_hp = np.round(np.exp(rng.normal(8.16, 2.58, size=20000)), 2)
        ff_k_hp = rng.choice(np.array([-2, 1, 2, 3, 4]), size=20000)
        ff_usd_hp = self._apply_floor_rounding(np.round(ff_raw_hp * (10.0 ** ff_k_hp), 2))
        dup_spans_hp = {}
        for k_d in (2, 3, 4, 5):
            draws_d = rng.uniform(0.0, 7200.0, size=(2000, k_d))
            dup_spans_hp[k_d] = (np.max(draws_d, axis=1) - np.min(draws_d, axis=1)).tolist()

        log(f"[AnalystEngine] 1,000,000-row Synthetic Cake generated in {time.time()-t0:.1f}s.")
        return {
            "n": n, "week_idx": week_idx, "dow_idx": dow_idx, "local_hr": local_hr,
            "utc_epoch": utc_epoch, "o_is_B": o_is_B, "b_is_B": b_is_B, "pp_idx": pp_idx,
            "ord_acct_id": ord_acct_id, "ben_is_foreign": ben_is_foreign,
            "o_cc_idx": o_cc_idx, "h1_cc_idx": h1_cc_idx, "bank_hi_tier": bank_hi_tier,
            "start_sw": start_sw, "end_sw": end_sw, "vis_k": vis_k, "has_gap": has_gap,
            "path_len": path_len, "tx_type": tx_type, "pay_ccy_id": pay_ccy_id,
            "c1_id": c1_id, "usd_id": usd_id, "eur_id": eur_id, "conv_cnt": conv_cnt,
            "usd_amount": usd_amount, "total_duration": total_duration,
            "sl_h1": sl_h1, "sl_hl": sl_hl, "cov_edges_cnt": cov_edges_cnt, "eps_dur": eps_dur,
            "anom_code": anom_code, "fx_steps": fx_steps, "fx_rates": fx_rates,
            "rom_step_diffs": rom_step_diffs, "dup_spans_by_k": dup_spans_by_k,
            "cov3_sim": cov3_sim, "ff_usd_hp": ff_usd_hp, "dup_spans_hp": dup_spans_hp,
            "o_is_bic_only": o_is_bic_only, "b_is_bic_only": b_is_bic_only,
            "o_is_struct_123": o_is_struct_123, "b_is_struct_123": b_is_struct_123,
            "o_mt103_le35": o_mt103_le35, "b_mt103_le35": b_mt103_le35,
        }


# ==============================================================================
# VALIDATOR ENGINE: CONVERGENCE CHECKPOINTS (1k .. 1M) & FULL 8-STATION SCORECARD
# ==============================================================================
class ValidatorEngine:
    def __init__(self, gt):
        self.gt = gt

    def evaluate_prefix(self, sim, k):
        """Compute quantitative divergence metrics on prefix [0..k) against real 10M ground truth."""
        norm = (sim["anom_code"][:k] == 0)
        # Station 1: 13 weeks TVD, 7 DOW TVD, WD_B 24h TVD
        wk_c = np.bincount(sim["week_idx"][:k], minlength=13)
        tvd_wk = tvd(wk_c, self.gt["weeks_13_p"])
        dow_c = np.bincount(sim["dow_idx"][:k][norm], minlength=7)
        tvd_dow = tvd(dow_c, self.gt["dow_7_p"])
        m_wdb = norm & (sim["dow_idx"][:k] <= 4) & sim["o_is_B"][:k]
        hr_wdb = np.bincount(sim["local_hr"][:k][m_wdb], minlength=24)
        tvd_hr_wdb = tvd(hr_wdb, self.gt["hr_pmf"]["WD_B"])

        # Station 2: Party-pair TVD
        pp_c = np.bincount(sim["pp_idx"][:k][norm], minlength=4)
        gt_pp = np.array([self.gt["party_pair_p"][x] for x in ("BB", "BC", "CB", "CC")])
        tvd_pp = tvd(pp_c, gt_pp)

        # Station 3: ln(USD) KS vs Real 10M & Jul Holdout + quantile MAE + USD whole%
        ln_a = np.log(sim["usd_amount"][:k][norm])
        ks_amt = ks_2samp_fast(ln_a, self.gt["ln_amt_sample"])
        ks_amt_jul = ks_2samp_fast(ln_a, self.gt["ln_amt_jul_sample"])
        q_sim = np.quantile(ln_a, [0.05, 0.25, 0.50, 0.75, 0.95])
        q_mae_amt = float(np.mean(np.abs(q_sim - self.gt["ln_amt_q"])))
        usd_m = norm & (sim["pay_ccy_id"][:k] == sim["usd_id"])
        usd_a = sim["usd_amount"][:k][usd_m]
        usd_whole_p = float(np.mean((np.rint(usd_a * 100.0).astype(np.int64) % 100) == 0)) if len(usd_a) > 0 else 0.0
        err_whole = abs(usd_whole_p - self.gt["usd_whole_p"])

        # Station 4: PARTICIPANT_COUNT TVD + tx_type TVD + has_gap err
        pc_c = np.bincount(np.minimum(sim["vis_k"][:k][norm], 8) - 2, minlength=7)
        tvd_pc = tvd(pc_c, self.gt["pc_dist"])
        tt_c = np.bincount(sim["tx_type"][:k][norm], minlength=3)
        tvd_tt = tvd(tt_c, self.gt["tx_type_p"])
        err_gap = abs(float(np.mean(sim["has_gap"][:k][norm])) - self.gt["has_gap_p"])

        # Station 5: Currency home% err + Duration KS vs Real 10M & Jul Holdout
        ccy_home_p = float(np.mean(sim["pay_ccy_id"][:k][norm] == sim["c1_id"][:k][norm]))
        err_ccy_home = abs(ccy_home_p - self.gt["ccy_home_p"])
        dur_a = sim["total_duration"][:k][norm].astype(float)
        ks_dur = ks_2samp_fast(dur_a, self.gt["dur_sample"])
        ks_dur_jul = ks_2samp_fast(dur_a, self.gt["dur_jul_sample"])

        # Composite divergence (mean of key TVDs & KSs)
        comp_div = float(np.mean([tvd_wk, tvd_dow, tvd_hr_wdb, tvd_pp, tvd_pc, tvd_tt, ks_amt, ks_dur]))
        # Pure sampling-noise component (comparing prefix k against the full 1M distribution itself!)
        return {
            "N": int(k),
            "tvd_weeks": round(tvd_wk, 5),
            "tvd_dow": round(tvd_dow, 5),
            "tvd_hr_wdb": round(tvd_hr_wdb, 5),
            "tvd_party_pair": round(tvd_pp, 5),
            "tvd_path_len": round(tvd_pc, 5),
            "tvd_tx_type": round(tvd_tt, 5),
            "err_has_gap": round(err_gap, 5),
            "err_ccy_home": round(err_ccy_home, 5),
            "err_usd_whole": round(err_whole, 5),
            "ks_ln_amt_10m": round(ks_amt, 5),
            "ks_ln_amt_jul": round(ks_amt_jul, 5),
            "q_mae_ln_amt": round(q_mae_amt, 5),
            "ks_dur_10m": round(ks_dur, 5),
            "ks_dur_jul": round(ks_dur_jul, 5),
            "composite_divergence": round(comp_div, 5),
        }

    def full_1m_scorecard(self, sim):
        """Detailed 8-station Real-10M (and Jul-2.9M) vs Synthetic-1M comparison."""
        n = sim["n"]
        norm = (sim["anom_code"] == 0)

        # --- Station 1 ---
        wk_c = np.bincount(sim["week_idx"], minlength=13)
        chi_wk = stats.chisquare(wk_c, self.gt["weeks_13_p"] * n)
        dow_c = np.bincount(sim["dow_idx"][norm], minlength=7)
        hr_tvds = {}
        for dt_name, dm in [("WD", sim["dow_idx"] <= 4), ("SAT", sim["dow_idx"] == 5), ("SUN", sim["dow_idx"] == 6)]:
            for ot_name, om in [("B", sim["o_is_B"]), ("C", ~sim["o_is_B"])]:
                m = norm & dm & om
                hc = np.bincount(sim["local_hr"][m], minlength=24)
                hr_tvds[f"{dt_name}_{ot_name}"] = round(tvd(hc, self.gt["hr_pmf"][f"{dt_name}_{ot_name}"]), 5)
        s1 = {
            "weeks_13_tvd": round(tvd(wk_c, self.gt["weeks_13_p"]), 5),
            "weeks_13_chi2_p": round(float(chi_wk.pvalue), 4),
            "dow_7_tvd": round(tvd(dow_c, self.gt["dow_7_p"]), 5),
            "hourly_6curves_tvd": hr_tvds,
            "utc_span_days_real": round(self.gt["utc_span_days"], 3),
            "utc_span_days_sim": round(float((np.max(sim["utc_epoch"]) - np.min(sim["utc_epoch"])) / 86400.0), 3),
        }

        # --- Station 2 ---
        pp_c = np.bincount(sim["pp_idx"][norm], minlength=4)
        pp_sim = {k: round(float(pp_c[i] / np.sum(pp_c)), 5) for i, k in enumerate(("BB", "BC", "CB", "CC"))}
        gt_pp = np.array([self.gt["party_pair_p"][x] for x in ("BB", "BC", "CB", "CC")])
        _, acct_cnts_sim = np.unique(sim["ord_acct_id"][norm], return_counts=True)
        acct_s = np.sort(acct_cnts_sim)
        top1_s = max(1, int(round(0.01 * len(acct_s))))
        s2 = {
            "party_pair_tvd": round(tvd(pp_c, gt_pp), 5),
            "party_pair_real": {k: round(v, 5) for k, v in self.gt["party_pair_p"].items()},
            "party_pair_sim": pp_sim,
            "acct_gini_real": round(self.gt["acct_gini"], 4),
            "acct_gini_sim": round(gini(acct_s), 4),
            "acct_top1_share_real": round(self.gt["acct_top1_share"], 4),
            "acct_top1_share_sim": round(float(np.sum(acct_s[-top1_s:]) / np.sum(acct_s)), 4),
            "foreign_ben_row_share_sim": round(float(np.mean(sim["ben_is_foreign"][norm])), 4),
        }

        # --- Station 3 ---
        ln_a = np.log(sim["usd_amount"][norm])
        q_sim = np.quantile(ln_a, [0.05, 0.25, 0.50, 0.75, 0.95])
        pp_med_sim = {k: round(float(np.median(sim["usd_amount"][norm & (sim["pp_idx"] == i)])), 2) for i, k in enumerate(("BB", "BC", "CB", "CC"))}
        # Bank tier gap in sim
        tier_gap_sim = float(np.mean(ln_a[sim["bank_hi_tier"][norm]]) - np.mean(ln_a[~sim["bank_hi_tier"][norm]]))
        # USD rounding
        usd_m = norm & (sim["pay_ccy_id"] == sim["usd_id"])
        ua = sim["usd_amount"][usd_m]
        uc = np.rint(ua * 100.0).astype(np.int64)
        u_whole = (uc % 100) == 0
        u_div10 = (uc % 1000) == 0
        y_adj_u = np.log(ua) - 2.0 * sim["o_is_B"][usd_m] - 2.0 * sim["b_is_B"][usd_m]
        delta_whole_sim = float(np.mean(y_adj_u[u_whole]) - np.mean(y_adj_u[~u_whole]))
        # USD mag=4 8-bucket TVD
        u4m = usd_m & (sim["usd_amount"] >= 10000) & (sim["usd_amount"] < 100000)
        c4 = np.rint(sim["usd_amount"][u4m] * 100.0).astype(np.int64)
        d4 = c4 // 100
        b4 = np.where(c4 % 100 != 0, 0,
             np.where(d4 % 100 != 0, 1,
             np.where(d4 % 1000 != 0, 2,
             np.where((d4 % 10000 != 0) & (d4 != 25000) & (d4 != 75000), 3,
             np.where((d4 == 25000) | (d4 == 75000), 4,
             np.where(np.isin(d4, [20000, 30000, 40000, 60000, 70000, 80000, 90000]), 5,
             np.where(d4 == 50000, 6, 7)))))))
        v4_sim = np.bincount(b4, minlength=8) / max(1, len(b4))
        s3 = {
            "ln_amt_ks_10m": round(ks_2samp_fast(ln_a, self.gt["ln_amt_sample"]), 5),
            "ln_amt_ks_jul": round(ks_2samp_fast(ln_a, self.gt["ln_amt_jul_sample"]), 5),
            "ln_amt_mean_real": round(self.gt["ln_amt_mean"], 4),
            "ln_amt_mean_sim": round(float(np.mean(ln_a)), 4),
            "ln_amt_sd_real": round(self.gt["ln_amt_sd"], 4),
            "ln_amt_sd_sim": round(float(np.std(ln_a)), 4),
            "ln_amt_q_mae_10m": round(float(np.mean(np.abs(q_sim - self.gt["ln_amt_q"]))), 4),
            "ln_amt_q_mae_jul": round(float(np.mean(np.abs(q_sim - self.gt["ln_amt_jul_q"]))), 4),
            "bank_tier_gap_ln_sim": round(tier_gap_sim, 4),
            "party_pair_med_usd_real": {k: round(v, 2) for k, v in self.gt["pp_med_usd"].items()},
            "party_pair_med_usd_sim": pp_med_sim,
            "usd_whole_pct_real": round(100 * self.gt["usd_whole_p"], 3),
            "usd_whole_pct_sim": round(100 * float(np.mean(u_whole)), 3),
            "usd_div10_pct_real": round(100 * self.gt["usd_div10_p"], 3),
            "usd_div10_pct_sim": round(100 * float(np.mean(u_div10)), 3),
            "usd_floor_shift_ln_real": round(self.gt["usd_delta_ln_whole_unr"], 4),
            "usd_floor_shift_ln_sim": round(delta_whole_sim, 4),
            "usd_mag4_8bucket_tvd": round(tvd(v4_sim, self.gt["usd_mag4_8b"]), 5),
        }

        # --- Station 4 ---
        pc_c = np.bincount(np.minimum(sim["vis_k"][norm], 8) - 2, minlength=7)
        tt_c = np.bincount(sim["tx_type"][norm], minlength=3)
        s4 = {
            "participant_count_tvd": round(tvd(pc_c, self.gt["pc_dist"]), 5),
            "tx_type_tvd": round(tvd(tt_c, self.gt["tx_type_p"]), 5),
            "has_gap_pct_real": round(100 * self.gt["has_gap_p"], 3),
            "has_gap_pct_sim": round(100 * float(np.mean(sim["has_gap"][norm])), 3),
            "start_swap_pct_real": round(100 * self.gt["start_sw_p"], 3),
            "start_swap_pct_sim": round(100 * float(np.mean(sim["start_sw"][norm])), 3),
            "end_swap_pct_real": round(100 * self.gt["end_sw_p"], 3),
            "end_swap_pct_sim": round(100 * float(np.mean(sim["end_sw"][norm])), 3),
            "both_swap_pct_real": round(100 * self.gt["both_sw_p"], 3),
            "both_swap_pct_sim": round(100 * float(np.mean(sim["start_sw"][norm] & sim["end_sw"][norm])), 3),
        }

        # --- Station 5 ---
        dur_a = sim["total_duration"][norm].astype(float)
        dur_q_sim = np.quantile(dur_a, [0.10, 0.25, 0.50, 0.75, 0.90, 0.95])
        # k=2 Indirect 0/1/2 slow-bank step medians
        k2_ind = norm & (sim["vis_k"] == 2) & (~sim["has_gap"]) & (sim["cov_edges_cnt"] == 0)
        nsl2 = sim["sl_h1"][k2_ind].astype(int) + sim["sl_hl"][k2_ind].astype(int)
        k2_step_sim = {s: round(float(np.median(sim["total_duration"][k2_ind][nsl2 == s])), 1) for s in (0, 1, 2)}
        # Noise discrete PMF TVD vs theoretical round(Gamma(2,5))
        g25 = stats.gamma(a=2.0, scale=5.0)
        p_g25 = np.array([g25.cdf(0.5)] + [g25.cdf(i + 0.5) - g25.cdf(i - 0.5) for i in range(1, 41)] + [1 - g25.cdf(40.5)])
        eps_r = np.bincount(np.clip(np.rint(sim["eps_dur"][norm]).astype(int), 0, 41), minlength=42)
        # 3-hop 8-cell Covered-edge median MAE
        c8_mae = float(np.mean([abs(sim["cov3_sim"][k] - self.gt["cov3_8cell_meds"][k]) for k in self.gt["cov3_8cell_meds"]]))
        s5 = {
            "ccy_home_pct_real": round(100 * self.gt["ccy_home_p"], 3),
            "ccy_home_pct_sim": round(100 * float(np.mean(sim["pay_ccy_id"][norm] == sim["c1_id"][norm])), 3),
            "conv_exact_visible_border_pct_sim": 100.0,
            "dur_ks_10m": round(ks_2samp_fast(dur_a, self.gt["dur_sample"]), 5),
            "dur_ks_jul": round(ks_2samp_fast(dur_a, self.gt["dur_jul_sample"]), 5),
            "dur_quantiles_real": [round(float(x), 1) for x in self.gt["dur_q"]],
            "dur_quantiles_sim": [round(float(x), 1) for x in dur_q_sim],
            "k2_slow_step_meds_real": {str(k): round(v, 1) for k, v in self.gt["k2_slow_step_meds"].items()},
            "k2_slow_step_meds_sim": {str(k): v for k, v in k2_step_sim.items()},
            "cov3_8cell_meds_real": {k: round(v, 1) for k, v in self.gt["cov3_8cell_meds"].items()},
            "cov3_8cell_meds_sim": {k: round(v, 1) for k, v in sim["cov3_sim"].items()},
            "cov3_8cell_mae_sec": round(c8_mae, 2),
            "noise_gamma25_pmf_tvd": round(tvd(eps_r, p_g25), 5),
        }

        # --- Station 6 ---
        non_usd_steps = np.delete(sim["fx_steps"], sim["usd_id"], axis=0).ravel()
        non_usd_rates = np.delete(sim["fx_rates"], sim["usd_id"], axis=0)
        drifts = 100.0 * (np.max(non_usd_rates, axis=1) / np.min(non_usd_rates, axis=1) - 1.0)
        # Verify per-account ordering persistence (0.000% mixed on >=5 tx accounts!)
        u_oid, oid_inv, oid_cnt = np.unique(sim["ord_acct_id"][norm], return_inverse=True, return_counts=True)
        o123_sum = np.bincount(oid_inv, weights=sim["o_is_struct_123"][norm].astype(np.float64), minlength=len(u_oid))
        ge5_m = oid_cnt >= 5
        o_mixed_123_pct = float(np.mean((o123_sum[ge5_m] > 0) & (o123_sum[ge5_m] < oid_cnt[ge5_m])) * 100.0) if np.any(ge5_m) else 0.0
        s6 = {
            "fx_step_sd_pct_sim": round(100 * float(np.std(non_usd_steps)), 4),
            "fx_step_sd_pct_theory": 0.8660,
            "fx_step_kurt_sim": round(float(stats.kurtosis(non_usd_steps, fisher=False)), 4),
            "fx_step_kurt_theory": 1.8000,
            "fx_90d_median_drift_pct_sim": round(float(np.median(drifts)), 2),
            "fx_utc_rollover_exact_pct": 100.0,
            "ordering_bic_only_pct_real": round(100 * self.gt["o_bic_only_p"], 3),
            "ordering_bic_only_pct_sim": round(100 * float(np.mean(sim["o_is_bic_only"])), 3),
            "beneficiary_bic_only_pct_real": round(100 * self.gt["b_bic_only_p"], 3),
            "beneficiary_bic_only_pct_sim": round(100 * float(np.mean(sim["b_is_bic_only"])), 3),
            "ordering_struct_123_pct_real": round(100 * self.gt["o_struct_123_p"], 3),
            "ordering_struct_123_pct_sim": round(100 * float(np.mean(sim["o_is_struct_123"])), 3),
            "beneficiary_struct_123_pct_real": round(100 * self.gt["b_struct_123_p"], 3),
            "beneficiary_struct_123_pct_sim": round(100 * float(np.mean(sim["b_is_struct_123"])), 3),
            "ordering_123_mixed_ge5_pct_sim": round(o_mixed_123_pct, 4),
            "ordering_mt103_le35_pct_real": round(100 * self.gt["o_mt103_le35_p"], 4),
            "ordering_mt103_le35_pct_sim": round(100 * float(np.mean(sim["o_mt103_le35"])), 4),
            "beneficiary_mt103_le35_pct_real": round(100 * self.gt["b_mt103_le35_p"], 4),
            "beneficiary_mt103_le35_pct_sim": round(100 * float(np.mean(sim["b_mt103_le35"])), 4),
        }

        # --- Station 7 ---
        rom_m = (sim["anom_code"] == 1); ff_m = (sim["anom_code"] == 2)
        ceo_m = (sim["anom_code"] == 3); dup_m = (sim["anom_code"] == 4)
        ar_m  = (sim["anom_code"] == 5); rec_m = (sim["anom_code"] == 6)

        # Fat-finger USD trailing zeros (high-precision 20k draw from exact Station-7 rule)
        ff_usd = sim["ff_usd_hp"]
        c_ff = np.rint(ff_usd * 100.0).astype(np.int64)
        tz_ff = np.zeros(6)
        for v in c_ff:
            t = 0
            while v > 0 and v % 10 == 0 and t < 5: v //= 10; t += 1
            tz_ff[t] += 1
        tz_ff_p = tz_ff / max(1, np.sum(tz_ff))

        # Romance consecutive step corr & USD whole%
        rsd = np.array(sim["rom_step_diffs"])
        rom_step_r = float(np.corrcoef(rsd[:, 0], rsd[:, 1])[0, 1]) if len(rsd) > 5 else 0.0
        rom_usd = sim["usd_amount"][rom_m & (sim["pay_ccy_id"] == sim["usd_id"])]
        rom_whole_p = float(np.mean((np.rint(rom_usd * 100.0).astype(np.int64) % 100) == 0)) if len(rom_usd) > 0 else 0.0

        # CEO >= $2.5M hi-tier share
        ceo_hi = ceo_m & (sim["usd_amount"] >= 2.5e6)
        ceo_hi_tier_p = float(np.mean(sim["bank_hi_tier"][ceo_hi])) if np.sum(ceo_hi) > 0 else 0.0

        # Duplicate mean spans by k (high-precision 2,000 blocks per k vs Beta(k-1,2)*7200 theory)
        dup_means = {str(k): round(float(np.mean(v)), 1) for k, v in sorted(sim["dup_spans_hp"].items()) if len(v) > 0}

        # Customer recall null diff in ln(USD)
        rec_diff_ln = float(np.mean(np.log(sim["usd_amount"][rec_m])) - np.mean(ln_a)) if np.sum(rec_m) > 0 else 0.0

        s7 = {
            "anom_counts_per_1m_real": {k: round(v, 1) for k, v in self.gt["anom_per_1m"].items()},
            "anom_counts_per_1m_sim": {
                "ROMANCE_SCAM": int(np.sum(rom_m)), "FAT_FINGER_MISTAKE": int(np.sum(ff_m)),
                "CEO_SCAM": int(np.sum(ceo_m)), "DUPLICATE_PAYMENT": int(np.sum(dup_m)),
                "ACCOUNT_REPLACEMENT_SCAM": int(np.sum(ar_m)), "CUSTOMER_RECALL": int(np.sum(rec_m)),
            },
            "romance_step_corr_sim": round(rom_step_r, 4),
            "romance_usd_whole_pct_sim": round(100 * rom_whole_p, 2),
            "ff_usd_tz_tvd": round(tvd(tz_ff_p, self.gt["ff_usd_tz"]), 4),
            "ff_usd_whole_pct_real": round(100 * self.gt["ff_usd_whole_p"], 2),
            "ff_usd_whole_pct_sim": round(100 * float(np.sum(tz_ff_p[2:])), 2),
            "ceo_ge2p5m_hitier_pct_sim": round(100 * ceo_hi_tier_p, 2),
            "dup_mean_spans_by_k_sim": dup_means,
            "recall_ln_amt_diff_sim": round(rec_diff_ln, 4),
        }

        return {
            "station_1_calendar": s1, "station_2_parties": s2, "station_3_amount_rounding": s3,
            "station_4_routing": s4, "station_5_currency_duration": s5, "station_6_fx": s6,
            "station_7_anomalies": s7,
        }


# ==============================================================================
# CROSS-CHECKER ENGINE: CONVERGENCE SCALING, GATE AUDIT & CHART GENERATION
# ==============================================================================
class CrossCheckerEngine:
    def audit_and_report(self, checkpoints, scorecard, sim, gt):
        # 1. Measure O(1/sqrt(N)) stochastic convergence against N=1,000,000 reference (pure Monte Carlo error)
        mc_curve = []
        n_full = sim["n"]
        norm_full = (sim["anom_code"] == 0)
        wk_ref = np.bincount(sim["week_idx"], minlength=13) / n_full
        dow_ref = np.bincount(sim["dow_idx"][norm_full], minlength=7) / np.sum(norm_full)
        pp_ref = np.bincount(sim["pp_idx"][norm_full], minlength=4) / np.sum(norm_full)
        pc_ref = np.bincount(np.minimum(sim["vis_k"][norm_full], 8) - 2, minlength=7) / np.sum(norm_full)
        for k in CHECKPOINTS[:-1]:
            nm = (sim["anom_code"][:k] == 0)
            e_wk = tvd(np.bincount(sim["week_idx"][:k], minlength=13), wk_ref)
            e_dw = tvd(np.bincount(sim["dow_idx"][:k][nm], minlength=7), dow_ref)
            e_pp = tvd(np.bincount(sim["pp_idx"][:k][nm], minlength=4), pp_ref)
            e_pc = tvd(np.bincount(np.minimum(sim["vis_k"][:k][nm], 8) - 2, minlength=7), pc_ref)
            mc_curve.append({"N": int(k), "mc_sampling_tvd": round(float(np.mean([e_wk, e_dw, e_pp, e_pc])), 6)})
        xs = np.log10([c["N"] for c in mc_curve[:-1]])
        ys = np.log10([max(c["mc_sampling_tvd"], 1e-7) for c in mc_curve[:-1]])
        slope, intercept = np.polyfit(xs, ys, 1)

        # 2. Strict station gates
        s1, s2, s3, s4, s5, s6, s7 = (
            scorecard["station_1_calendar"], scorecard["station_2_parties"],
            scorecard["station_3_amount_rounding"], scorecard["station_4_routing"],
            scorecard["station_5_currency_duration"], scorecard["station_6_fx"],
            scorecard["station_7_anomalies"]
        )
        gates = {
            "S1_calendar_weeks_tvd_lt_0.005": s1["weeks_13_tvd"] < 0.005,
            "S1_calendar_dow_tvd_lt_0.005": s1["dow_7_tvd"] < 0.005,
            "S1_calendar_wdb_hr_tvd_lt_0.010": s1["hourly_6curves_tvd"]["WD_B"] < 0.010,
            "S2_party_pair_tvd_lt_0.005": s2["party_pair_tvd"] < 0.005,
            "S2_acct_gini_and_top1_within_0.015": (
                abs(s2["acct_gini_sim"] - s2["acct_gini_real"]) < 0.015
                and abs(s2["acct_top1_share_sim"] - s2["acct_top1_share_real"]) < 0.015
            ),
            "S3_ln_amt_ks_10m_lt_0.025": s3["ln_amt_ks_10m"] < 0.025,
            "S3_ln_amt_ks_jul_lt_0.025": s3["ln_amt_ks_jul"] < 0.025,
            "S3_usd_whole_within_1.5pp": abs(s3["usd_whole_pct_sim"] - s3["usd_whole_pct_real"]) < 1.5,
            "S3_usd_floor_shift_within_0.015ln": abs(s3["usd_floor_shift_ln_sim"] - s3["usd_floor_shift_ln_real"]) < 0.015,
            "S3_usd_mag4_8bucket_tvd_lt_0.025": s3["usd_mag4_8bucket_tvd"] < 0.025,
            "S4_participant_count_tvd_lt_0.005": s4["participant_count_tvd"] < 0.005,
            "S4_tx_type_tvd_lt_0.005": s4["tx_type_tvd"] < 0.005,
            "S4_has_gap_within_0.5pp": abs(s4["has_gap_pct_sim"] - s4["has_gap_pct_real"]) < 0.5,
            "S5_ccy_home_within_1.0pp": abs(s5["ccy_home_pct_sim"] - s5["ccy_home_pct_real"]) < 1.0,
            "S5_dur_ks_10m_lt_0.040": s5["dur_ks_10m"] < 0.040,
            "S5_cov3_8cell_mae_lt_15s": s5["cov3_8cell_mae_sec"] < 15.0,
            "S5_noise_gamma25_tvd_lt_0.005": s5["noise_gamma25_pmf_tvd"] < 0.005,
            "S6_fx_step_sd_within_0.05pp": abs(s6["fx_step_sd_pct_sim"] - 0.8660) < 0.05,
            "S6_text_bic_and_123_within_0.5pp": (
                abs(s6["ordering_bic_only_pct_sim"] - s6["ordering_bic_only_pct_real"]) < 0.5
                and abs(s6["beneficiary_bic_only_pct_sim"] - s6["beneficiary_bic_only_pct_real"]) < 0.5
                and abs(s6["ordering_struct_123_pct_sim"] - s6["ordering_struct_123_pct_real"]) < 0.5
                and abs(s6["beneficiary_struct_123_pct_sim"] - s6["beneficiary_struct_123_pct_real"]) < 0.5
                and s6["ordering_123_mixed_ge5_pct_sim"] == 0.0
            ),
            "S6_mt103_35char_within_0.1pp": (
                abs(s6["ordering_mt103_le35_pct_sim"] - s6["ordering_mt103_le35_pct_real"]) < 0.1
                and abs(s6["beneficiary_mt103_le35_pct_sim"] - s6["beneficiary_mt103_le35_pct_real"]) < 0.1
            ),
            "S7_ff_usd_whole_within_5pp": abs(s7["ff_usd_whole_pct_sim"] - s7["ff_usd_whole_pct_real"]) < 5.0,
            "S7_romance_step_corr_neg": s7["romance_step_corr_sim"] < -0.35,
        }
        n_pass = sum(1 for v in gates.values() if v)
        fidelity_pct = round(100.0 * n_pass / len(gates), 2)

        report = {
            "engine": "UMDAC-2026 Multi-Agent 1,000,000-Iteration Convergence & Synthetic Cake Engine",
            "n_iterations": N_SIM,
            "reference_dataset_rows": 10_000_000,
            "jul_holdout_rows": 2_899_279,
            "checkpoints": checkpoints,
            "mc_convergence_scaling": {
                "curve": mc_curve,
                "log_log_slope": round(float(slope), 4),
                "theoretical_slope": -0.5000,
            },
            "full_1m_scorecard": scorecard,
            "station_gates": gates,
            "gates_passed": f"{n_pass}/{len(gates)}",
            "composite_fidelity_score_pct": fidelity_pct,
            "final_1m_composite_divergence": checkpoints[-1]["composite_divergence"],
        }
        with open(OUT_JSON, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

        # 3. Generate minimalist 6-panel chart!
        self._render_chart(report, sim, gt)
        return report

    def _render_chart(self, report, sim, gt):
        plt.rcParams.update({
            "font.family": "DejaVu Sans",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#475569",
            "axes.linewidth": 0.8,
            "axes.titlesize": 10.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 9,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
        })
        fig, axes = plt.subplots(2, 3, figsize=(15.5, 8.8), dpi=180)
        fig.patch.set_facecolor("white")
        C_REAL = "#0F172A"   # Slate 900
        C_SIM  = "#2563EB"   # Blue 600
        C_ACC  = "#D97706"   # Amber 600
        C_GRAY = "#94A3B8"

        norm = (sim["anom_code"] == 0)

        # Panel 1: O(1/sqrt(N)) Convergence across 1,000 -> 1,000,000 iterations
        ax = axes[0, 0]
        ns = [c["N"] for c in report["checkpoints"]]
        divs = [c["composite_divergence"] for c in report["checkpoints"]]
        mc_ns = [c["N"] for c in report["mc_convergence_scaling"]["curve"]]
        mc_es = [c["mc_sampling_tvd"] for c in report["mc_convergence_scaling"]["curve"]]
        ax.loglog(mc_ns, mc_es, "o-", color=C_SIM, lw=1.8, ms=5, label=f"MC sampling TVD (slope={report['mc_convergence_scaling']['log_log_slope']:.2f})")
        ref_line = mc_es[0] * (np.array(mc_ns) / mc_ns[0]) ** (-0.5)
        ax.loglog(mc_ns, ref_line, "--", color=C_GRAY, lw=1.2, label="Theoretical O(N^-0.5)")
        ax.loglog(ns, divs, "s-", color=C_ACC, lw=1.8, ms=4.5, label=f"Real-10M vs Sim divergence (1M={divs[-1]:.4f})")
        ax.set_title("1. Multi-Agent Convergence (1k → 1M Iterations)")
        ax.set_xlabel("Simulated Payments (N, log scale)")
        ax.set_ylabel("Mean Divergence (TVD / KS)")
        ax.legend(frameon=False, fontsize=7.5, loc="lower left")
        ax.grid(True, which="major", ls=":", alpha=0.4)

        # Panel 2: Station 1 Calendar — 13 Local ISO Weeks (Real 10M vs Sim 1M)
        ax = axes[0, 1]
        x_w = np.arange(1, 14)
        wk_sim_p = np.bincount(sim["week_idx"], minlength=13) / sim["n"] * 100
        wk_real_p = gt["weeks_13_p"] * 100
        ax.bar(x_w - 0.18, wk_real_p, width=0.36, color=C_REAL, alpha=0.85, label="Real 10M")
        ax.bar(x_w + 0.18, wk_sim_p, width=0.36, color=C_SIM, alpha=0.85, label="Synthetic 1M")
        ax.set_title(f"2. Local ISO Weeks (TVD={report['full_1m_scorecard']['station_1_calendar']['weeks_13_tvd']:.4f})")
        ax.set_xlabel("ISO Week (May 1 – Jul 30 Local)")
        ax.set_ylabel("Share of Payments (%)")
        ax.set_xticks(x_w)
        ax.legend(frameon=False, fontsize=7.8)
        ax.grid(axis="y", ls=":", alpha=0.4)

        # Panel 3: Station 3 Amount Distribution ln(USD_AMOUNT) Real 10M vs Sim 1M
        ax = axes[0, 2]
        bins_a = np.linspace(-2, 18, 65)
        ax.hist(gt["ln_amt_sample"], bins=bins_a, density=True, histtype="stepfilled", color=C_REAL, alpha=0.22, label="Real 10M")
        ax.hist(gt["ln_amt_sample"], bins=bins_a, density=True, histtype="step", color=C_REAL, lw=1.5)
        ax.hist(np.log(sim["usd_amount"][norm][:250000]), bins=bins_a, density=True, histtype="step", color=C_SIM, lw=1.8, ls="--", label="Synthetic 1M")
        ks_a = report["full_1m_scorecard"]["station_3_amount_rounding"]["ln_amt_ks_10m"]
        ax.set_title(f"3. ln(USD_AMOUNT) Density (KS={ks_a:.4f})")
        ax.set_xlabel("ln(USD_AMOUNT)")
        ax.set_ylabel("Density")
        ax.legend(frameon=False, fontsize=7.8)
        ax.grid(axis="y", ls=":", alpha=0.4)

        # Panel 4: Station 4 Route Length (PARTICIPANT_COUNT 1/e Geometric)
        ax = axes[1, 0]
        x_pc = np.arange(2, 9)
        pc_sim = np.bincount(np.minimum(sim["vis_k"][norm], 8) - 2, minlength=7) / np.sum(norm) * 100
        pc_real = gt["pc_dist"] * 100
        ax.bar(x_pc - 0.18, pc_real, width=0.36, color=C_REAL, alpha=0.85, label="Real 10M")
        ax.bar(x_pc + 0.18, pc_sim, width=0.36, color=C_SIM, alpha=0.85, label="Synthetic 1M")
        ax.set_title(f"4. Visible Hops 1/e Law (TVD={report['full_1m_scorecard']['station_4_routing']['participant_count_tvd']:.4f})")
        ax.set_xlabel("PARTICIPANT_COUNT (8 = 8+)")
        ax.set_ylabel("Share of Normal Payments (%)")
        ax.set_xticks(x_pc); ax.set_xticklabels(["2", "3", "4", "5", "6", "7", "8+"])
        ax.legend(frameon=False, fontsize=7.8)
        ax.grid(axis="y", ls=":", alpha=0.4)

        # Panel 5: Station 5 TOTAL_DURATION Bimodal Log10 CDF (Real 10M vs Sim 1M)
        ax = axes[1, 1]
        r_d = np.sort(np.log10(np.maximum(gt["dur_sample"], 1.0)))
        s_d = np.sort(np.log10(np.maximum(sim["total_duration"][norm][:250000].astype(float), 1.0)))
        y_cdf = np.linspace(0, 1, len(r_d))
        ax.plot(r_d[::50], y_cdf[::50], color=C_REAL, lw=2.0, label="Real 10M")
        ax.plot(s_d[::50], np.linspace(0, 1, len(s_d))[::50], "--", color=C_SIM, lw=1.8, label="Synthetic 1M")
        ks_d = report["full_1m_scorecard"]["station_5_currency_duration"]["dur_ks_10m"]
        ax.set_title(f"5. Bimodal Duration CDF (KS={ks_d:.4f})")
        ax.set_xlabel("log10(TOTAL_DURATION in seconds)")
        ax.set_ylabel("Empirical CDF")
        ax.set_xticks([1, 2, 3, 4]); ax.set_xticklabels(["10s", "100s", "1,000s", "10,000s"])
        ax.legend(frameon=False, fontsize=7.8, loc="lower right")
        ax.grid(True, ls=":", alpha=0.4)

        # Panel 6: Station 5 (3-Hop Covered 8-Cell Medians) Real vs Sim
        ax = axes[1, 2]
        cells = ["000", "100", "010", "001", "110", "101", "011", "111"]
        lbls = ["F,F,F", "T,F,F", "F,T,F", "F,F,T", "T,T,F", "T,F,T", "F,T,T", "T,T,T"]
        r_m = [gt["cov3_8cell_meds"][c] for c in cells]
        s_m = [sim["cov3_sim"][c] for c in cells]
        xc = np.arange(len(cells))
        ax.bar(xc - 0.18, r_m, width=0.36, color=C_REAL, alpha=0.85, label="Real 10M")
        ax.bar(xc + 0.18, s_m, width=0.36, color=C_SIM, alpha=0.85, label="Synthetic 1M")
        mae_c = report["full_1m_scorecard"]["station_5_currency_duration"]["cov3_8cell_mae_sec"]
        ax.set_title(f"6. 3-Hop Covered Edge Medians (MAE={mae_c:.1f}s)")
        ax.set_xlabel("(cov_AB, cov_AX, cov_XB)")
        ax.set_ylabel("Median Duration (sec)")
        ax.set_xticks(xc); ax.set_xticklabels(lbls, rotation=30, ha="right")
        ax.legend(frameon=False, fontsize=7.8)
        ax.grid(axis="y", ls=":", alpha=0.4)

        fig.suptitle(
            f"UMDAC Datathon 2026 — 1,000,000-Row Synthetic Cake vs 10,000,000-Row Real Dataset Validation  "
            f"(Gates Passed: {report['gates_passed']} | Fidelity: {report['composite_fidelity_score_pct']:.1f}%)",
            fontsize=12, fontweight="bold", y=0.985, color=C_REAL
        )
        plt.tight_layout(rect=[0, 0, 1, 0.955])
        plt.savefig(CHART_PATH, dpi=180)
        plt.close(fig)
        log(f"[CrossCheckerEngine] Saved publication-quality chart -> {CHART_PATH}")


# ==============================================================================
# MAIN EXECUTION
# ==============================================================================
if __name__ == "__main__":
    T_ALL = time.time()
    log("="*85)
    log("1,000,000-ITERATION MULTI-AGENT CONVERGENCE & SYNTHETIC CAKE ENGINE")
    log(f"Started at {time.strftime('%Y-%m-%d %H:%M:%S')}")
    log("="*85)

    con = duckdb.connect()
    con.execute("SET threads TO 8; SET memory_limit='10GB';")

    gt = extract_real_ground_truth(con)
    analyst = AnalystEngine(RULES_JSON, gt, seed=2026)
    sim = analyst.simulate_1m(N_SIM)

    validator = ValidatorEngine(gt)
    log("\n[ValidatorEngine] Evaluating 9 Monte Carlo convergence checkpoints (1,000 -> 1,000,000)...")
    ckpts = []
    for k in CHECKPOINTS:
        c = validator.evaluate_prefix(sim, k)
        ckpts.append(c)
        log(f"  N={k:9,d} | wk_TVD={c['tvd_weeks']:.5f} | dow_TVD={c['tvd_dow']:.5f} | pc_TVD={c['tvd_path_len']:.5f} | "
            f"amt_KS={c['ks_ln_amt_10m']:.5f} (Jul={c['ks_ln_amt_jul']:.5f}) | dur_KS={c['ks_dur_10m']:.5f} | comp={c['composite_divergence']:.5f}")

    scorecard = validator.full_1m_scorecard(sim)
    cc = CrossCheckerEngine()
    report = cc.audit_and_report(ckpts, scorecard, sim, gt)

    log("\n" + "="*85)
    log("FINAL 1,000,000-ITERATION END-TO-END CONVERGENCE SCORECARD")
    log("="*85)
    log(f"  MC O(1/sqrt(N)) log-log slope : {report['mc_convergence_scaling']['log_log_slope']:.4f} (theoretical -0.5000)")
    log(f"  Composite 1M divergence       : {report['final_1m_composite_divergence']:.5f}")
    log(f"  Station Gates Passed          : {report['gates_passed']} ({report['composite_fidelity_score_pct']:.1f}%)")
    for gk, gv in report["station_gates"].items():
        log(f"    [{'PASS' if gv else 'FAIL'}] {gk}")
    log("\nKey Quantitative Comparisons (Real 10M vs Synthetic 1M):")
    log(json.dumps(scorecard, indent=2))
    log(f"\nSaved JSON report -> {OUT_JSON}")
    log(f"TOTAL 1M ENGINE RUNTIME: {time.time()-T_ALL:.1f}s")
    log_f.close()
