"""Check (1) Bank-to-bank edge concentration & hop-transition structure, (2) Exact Faker locale matching for top 50 countries, (3) Text tag/line patterns."""

from __future__ import annotations

import os
import re
from collections import Counter, defaultdict
import duckdb
import numpy as np
import polars as pl

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SAMPLE_A = os.path.join(ROOT, "final", "generator", "scorer", "cache", "orig_sample_a.parquet").replace("\\", "/")
FULL_PQ = os.path.join(ROOT, "data", "payments.parquet").replace("\\", "/")

con = duckdb.connect()
con.execute("SET memory_limit='2GB'; SET threads=4; SET preserve_insertion_order=false;")

print("=== 1. ENDPOINT & HOP EDGE CONCENTRATION (on 10M full vs 1M sample_a) ===")
ep_cov = con.execute(f"""
WITH e AS (
  SELECT ORDERING_BIC8 AS u, BENEFICIARY_BIC8 AS v, count(*) AS w
  FROM '{FULL_PQ}' WHERE ANOMALY_TYPE IS NULL GROUP BY 1, 2
),
r AS (
  SELECT w, row_number() OVER (ORDER BY w DESC) AS rk,
         sum(w) OVER () AS tot
  FROM e
)
SELECT
  count(*) AS total_edges_10m,
  sum(w) FILTER (WHERE rk <= 50000)::DOUBLE / max(tot) AS top50k_share,
  sum(w) FILTER (WHERE rk <= 100000)::DOUBLE / max(tot) AS top100k_share,
  sum(w) FILTER (WHERE rk <= 200000)::DOUBLE / max(tot) AS top200k_share,
  sum(w) FILTER (WHERE rk <= 300000)::DOUBLE / max(tot) AS top300k_share,
  sum(w) FILTER (WHERE rk <= 500000)::DOUBLE / max(tot) AS top500k_share,
  min(w) FILTER (WHERE rk <= 200000) AS min_w_200k,
  min(w) FILTER (WHERE rk <= 300000) AS min_w_300k
FROM r
""").fetchone()
print("  10M Endpoint (OBIC,BBIC) concentration:", ep_cov)

# Check WHY endpoint edges are concentrated: compare (OBIC, BBIC) traffic vs (O_CC, B_CC) corridor traffic!
# Specifically: within a country corridor (e.g., US -> GB), is (OBIC, BBIC) independent given (o_cc, b_cc), or still sparse?
us_gb = con.execute(f"""
WITH t AS (
  SELECT ORDERING_BIC8 AS ob, BENEFICIARY_BIC8 AS bb, count(*) AS n
  FROM '{FULL_PQ}'
  WHERE ANOMALY_TYPE IS NULL AND substr(ORDERING_BIC8,5,2)='US' AND substr(BENEFICIARY_BIC8,5,2)='GB'
  GROUP BY 1, 2
)
SELECT count(*) AS uniq_pairs, sum(n) AS tot_tx,
       count(DISTINCT ob) AS n_ob, count(DISTINCT bb) AS n_bb,
       max(n) AS max_w, median(n) AS med_w
FROM t
""").fetchone()
print("  US->GB corridor (uniq_pairs, tot_tx, n_ob, n_bb, max_w, med_w):", us_gb)

# Check how a sending bank picks its partners: per-sender partner degree distribution in 10M!
sender_deg = con.execute(f"""
WITH e AS (
  SELECT ORDERING_BIC8 AS u, BENEFICIARY_BIC8 AS v, count(*) AS w
  FROM '{FULL_PQ}' WHERE ANOMALY_TYPE IS NULL GROUP BY 1, 2
),
s AS (
  SELECT u, sum(w) AS vol, count(*) AS deg, max(w) AS top1,
         sum(w) FILTER (WHERE w >= 5)::DOUBLE / sum(w) AS sh_ge5
  FROM e GROUP BY 1
)
SELECT
  CASE WHEN vol < 100 THEN '1_<100'
       WHEN vol < 1000 THEN '2_100-999'
       WHEN vol < 5000 THEN '3_1k-5k'
       WHEN vol < 20000 THEN '4_5k-20k'
       ELSE '5_20k+' END AS vb,
  count(*) AS nb,
  round(median(vol),0) AS med_vol,
  round(median(deg),0) AS med_deg,
  round(quantile_cont(deg, 0.25),0) AS p25_deg,
  round(quantile_cont(deg, 0.75),0) AS p75_deg,
  round(median(sh_ge5),3) AS med_sh_ge5
FROM s GROUP BY 1 ORDER BY 1
""").fetchall()
print("  10M Sender bank vol vs out-degree:")
for r in sender_deg:
    print("   ", r)

# Check if a bank's (OBIC -> BBIC) traffic is mostly explained by a bank-level sparse partner graph!
# Test: on 10M, how many unique (OBIC, BBIC) pairs exist with w >= 2 vs w == 1?
w_hist = con.execute(f"""
WITH e AS (
  SELECT ORDERING_BIC8 AS u, BENEFICIARY_BIC8 AS v, count(*) AS w
  FROM '{FULL_PQ}' WHERE ANOMALY_TYPE IS NULL GROUP BY 1, 2
)
SELECT
  count(*) FILTER (WHERE w = 1) AS w1,
  count(*) FILTER (WHERE w = 2) AS w2,
  count(*) FILTER (WHERE w BETWEEN 3 AND 5) AS w3_5,
  count(*) FILTER (WHERE w BETWEEN 6 AND 20) AS w6_20,
  count(*) FILTER (WHERE w > 20) AS w_gt20,
  sum(w) FILTER (WHERE w >= 2)::DOUBLE / sum(w) AS tx_share_w_ge2,
  sum(w) FILTER (WHERE w >= 5)::DOUBLE / sum(w) AS tx_share_w_ge5
FROM e
""").fetchone()
print("  10M Endpoint edge weight histogram:", w_hist)

# Check HOP graph (h_i -> h_{i+1}) on 1M sample_a: are direct edges (k=2) vs middle-hop edges (k>=3) sharing the same graph?
hop_share = con.execute(f"""
WITH k2 AS (
  SELECT split_part(BIC8_PATH,';',1) AS u, split_part(BIC8_PATH,';',2) AS v, count(*) AS n
  FROM '{SAMPLE_A}' WHERE PARTICIPANT_COUNT = 2 AND CONTINUITY_QFLAG = 'Y' GROUP BY 1,2
),
k3_12 AS (
  SELECT split_part(BIC8_PATH,';',1) AS u, split_part(BIC8_PATH,';',2) AS v, count(*) AS n
  FROM '{SAMPLE_A}' WHERE PARTICIPANT_COUNT >= 3 AND split_part(BIC8_PATH,';',2) != '...' GROUP BY 1,2
)
SELECT
  (SELECT count(*) FROM k3_12) AS n_k3_12_edges,
  (SELECT count(*) FROM k3_12 INNER JOIN k2 USING(u,v)) AS overlap_with_k2,
  (SELECT sum(k3_12.n) FROM k3_12 INNER JOIN k2 USING(u,v))::DOUBLE / (SELECT sum(n) FROM k3_12) AS k3_12_tx_in_k2
""").fetchone()
print("  Hop (h1->h2 on k>=3) overlap with Direct (h1->h2 on k=2):", hop_share)

# Check how many distinct BIC8s exist across ALL 10M rows (O, B, and middle hops)
bics_10m = con.execute(f"""
SELECT
  (SELECT count(DISTINCT ORDERING_BIC8) FROM '{FULL_PQ}') AS n_obic,
  (SELECT count(DISTINCT BENEFICIARY_BIC8) FROM '{FULL_PQ}') AS n_bbic
""").fetchone()
print("  10M distinct OBIC / BBIC:", bics_10m)

# Check exact <company_keyword> literal values and <other_word> literal values on 20k rows!
print("\n=== 2. EXACT <company_keyword> & <other_word> & BIC-ONLY AUDIT ===")
df20 = pl.read_parquet(SAMPLE_A, columns=["ORDERING_BIC8", "ORDERING_TYPE", "ORDERING_DETAILS", "ORDERING_TOKENS"]).head(20_000)
# Find rows with <other_word:N> and inspect their last line
ow1_lines = []
for d, t in zip(df20["ORDERING_DETAILS"].to_list(), df20["ORDERING_TOKENS"].to_list()):
    if "<other_word:" in t and len(ow1_lines) < 10:
        ow1_lines.append((d.split("\n")[-1], t.split("\n")[-1]))
print("  Sample <other_word:N> last lines:")
for dl, tl in ow1_lines:
    print(f"    DET={dl!r:35s}  TOK={tl!r}")

# Check exact line-count distribution of ORDERING_DETAILS & BENEFICIARY_DETAILS
for role in ("ORDERING", "BENEFICIARY"):
    s = pl.read_parquet(SAMPLE_A, columns=[f"{role}_DETAILS"])[f"{role}_DETAILS"]
    lc = (s.str.count_matches("\n", literal=True) + 1).value_counts().sort(f"{role}_DETAILS")
    print(f"  {role}_DETAILS line_count dist:", list(zip(lc[f"{role}_DETAILS"].to_list(), lc["count"].to_list())))
