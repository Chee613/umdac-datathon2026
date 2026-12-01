"""Deep audit of (A) Endpoint & Hop graph concentration mechanism, and (B) Faker locales + text sub-patterns."""

from __future__ import annotations

import os
import re
from collections import Counter, defaultdict
import duckdb
import numpy as np
import polars as pl

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SAMPLE_A = os.path.join(ROOT, "final", "generator", "scorer", "cache", "orig_sample_a.parquet").replace("\\", "/")

con = duckdb.connect()
con.execute("SET memory_limit='2GB'; SET threads=4; SET preserve_insertion_order=false;")

print("=== A. WHY ARE ENDPOINT EDGES 349K INSTEAD OF 587K? ===")
# Test 1: Country corridor entropy / concentration
c_corr = con.execute(f"""
WITH c AS (
  SELECT substr(ORDERING_BIC8,5,2) AS occ, substr(BENEFICIARY_BIC8,5,2) AS bcc, count(*) AS n
  FROM '{SAMPLE_A}' WHERE ANOMALY_TYPE='' GROUP BY 1,2
)
SELECT count(*) AS n_corridors,
       sum(n) FILTER (WHERE occ = bcc)::DOUBLE / sum(n) AS same_cc_share
FROM c
""").fetchone()
print("  Country corridors:", c_corr)

# Check if top ordering banks have fixed/restricted beneficiary bank lists (compare within same country!)
bk_conc = con.execute(f"""
WITH b AS (
  SELECT ORDERING_BIC8 AS ob, BENEFICIARY_BIC8 AS bb, count(*) AS n
  FROM '{SAMPLE_A}' WHERE ANOMALY_TYPE='' GROUP BY 1,2
),
ob_s AS (
  SELECT ob, sum(n) AS vol, count(*) AS deg, max(n) AS max_e,
         sum(n*n)::DOUBLE / (sum(n)*sum(n)) AS hhi,
         count(*) FILTER (WHERE n >= 2)::DOUBLE / count(*) AS frac_repeat_edges
  FROM b GROUP BY 1 HAVING sum(n) >= 200
)
SELECT
  round(median(vol),1) AS med_vol,
  round(median(deg),1) AS med_deg,
  round(quantile_cont(deg::DOUBLE/vol, 0.1), 4) AS p10_deg_ratio,
  round(quantile_cont(deg::DOUBLE/vol, 0.5), 4) AS p50_deg_ratio,
  round(quantile_cont(deg::DOUBLE/vol, 0.9), 4) AS p90_deg_ratio,
  round(median(hhi), 5) AS med_hhi,
  round(median(frac_repeat_edges), 4) AS med_rep_edge_frac
FROM ob_s
""").fetchone()
print("  Banks with >=200 tx (vol, deg, deg/vol p10/p50/p90, HHI, repeat-edge frac):", bk_conc)

# Check: do two banks in the SAME country (e.g. US) share the same beneficiary banks, or do each have distinct partner lists?
us_overlap = con.execute(f"""
WITH top_us AS (
  SELECT ORDERING_BIC8 AS ob, count(*) AS vol
  FROM '{SAMPLE_A}' WHERE ANOMALY_TYPE='' AND substr(ORDERING_BIC8,5,2)='US'
  GROUP BY 1 ORDER BY 2 DESC LIMIT 10
),
edges AS (
  SELECT p.ORDERING_BIC8 AS ob, p.BENEFICIARY_BIC8 AS bb, count(*) AS n
  FROM '{SAMPLE_A}' p JOIN top_us t ON p.ORDERING_BIC8 = t.ob
  WHERE p.ANOMALY_TYPE='' GROUP BY 1,2
)
SELECT ob, sum(n) AS vol, count(*) AS deg,
       sum(n) FILTER (WHERE substr(bb,5,2)='US')::DOUBLE/sum(n) AS us_share,
       max(n) AS top1_partner_n
FROM edges GROUP BY 1 ORDER BY 2 DESC
""").fetchall()
print("\n  Top 10 US ordering banks (ob, vol, deg, us_share, top1_partner_n):")
for r in us_overlap:
    print("   ", r)

# Check ordering ACCOUNT -> BENEFICIARY_BIC8 concentration vs ordering BANK -> BENEFICIARY_BIC8!
acct_conc = con.execute(f"""
WITH a AS (
  SELECT ORDERING_ACCOUNT AS oa, ORDERING_BIC8 AS ob, count(*) AS vol,
         count(DISTINCT BENEFICIARY_ACCOUNT) AS n_bacc,
         count(DISTINCT BENEFICIARY_BIC8) AS n_bbic
  FROM '{SAMPLE_A}' WHERE ANOMALY_TYPE='' GROUP BY 1,2 HAVING count(*) >= 50
)
SELECT count(*) AS n_accts_ge50,
       round(median(vol),1) AS med_vol,
       round(median(n_bacc),1) AS med_bacc,
       round(median(n_bbic),1) AS med_bbic,
       round(median(n_bbic::DOUBLE/vol), 4) AS med_bbic_per_tx,
       round(quantile_cont(n_bacc::DOUBLE/vol, 0.5), 4) AS med_bacc_per_tx
FROM a
""").fetchone()
print("\n  Ordering accounts >=50 tx -> unique BACC & BBIC:", acct_conc)

# Compare top-500 US bank pair overlap between US bank #1 and US bank #2
jac = con.execute(f"""
WITH top2 AS (
  SELECT ORDERING_BIC8 AS ob FROM '{SAMPLE_A}' WHERE ANOMALY_TYPE='' AND substr(ORDERING_BIC8,5,2)='US'
  GROUP BY 1 ORDER BY count(*) DESC LIMIT 2
),
e1 AS (SELECT DISTINCT BENEFICIARY_BIC8 AS bb FROM '{SAMPLE_A}' WHERE ORDERING_BIC8 = (SELECT ob FROM top2 LIMIT 1)),
e2 AS (SELECT DISTINCT BENEFICIARY_BIC8 AS bb FROM '{SAMPLE_A}' WHERE ORDERING_BIC8 = (SELECT ob FROM top2 OFFSET 1 LIMIT 1))
SELECT (SELECT count(*) FROM e1) AS n1, (SELECT count(*) FROM e2) AS n2,
       (SELECT count(*) FROM e1 INNER JOIN e2 USING(bb)) AS inter
""").fetchone()
print("  Top 2 US ordering banks partner overlap (n1, n2, intersection):", jac)

# Check HOP graph (middle hops): does a bank have a fixed set of correspondent neighbors in BIC8_PATH?
hop_deg = con.execute(f"""
WITH edges AS (
  SELECT split_part(BIC8_PATH, ';', 1) AS u, split_part(BIC8_PATH, ';', 2) AS v, count(*) AS n
  FROM '{SAMPLE_A}' WHERE ANOMALY_TYPE='' AND PARTICIPANT_COUNT >= 3 AND split_part(BIC8_PATH, ';', 2) != '...'
  GROUP BY 1,2
)
SELECT count(*) AS n_h1_h2_edges, sum(n) AS tot_h1_h2,
       count(DISTINCT u) AS n_u, count(DISTINCT v) AS n_v
FROM edges
""").fetchone()
print("\n  Hop h1->h2 (k>=3) edges:", hop_deg)

# Check middle-bank degree distribution vs ordering/beneficiary volume!
mid_corr = con.execute(f"""
WITH ob AS (SELECT ORDERING_BIC8 AS b, count(*) AS ov FROM '{SAMPLE_A}' GROUP BY 1),
     bb AS (SELECT BENEFICIARY_BIC8 AS b, count(*) AS bv FROM '{SAMPLE_A}' GROUP BY 1),
     mb AS (
       SELECT mb AS b, count(*) AS mv FROM (
         SELECT unnest(list_slice(string_split(BIC8_PATH, ';'), 2, len(string_split(BIC8_PATH, ';')) - 1)) AS mb
         FROM '{SAMPLE_A}' WHERE PARTICIPANT_COUNT >= 3
       ) WHERE mb != '...' GROUP BY 1
     )
SELECT
  count(*) AS n_mb,
  round(corr(coalesce(ov,0), mv), 4) AS corr_ov_mv,
  round(corr(coalesce(bv,0), mv), 4) AS corr_bv_mv,
  round(corr(ln(coalesce(ov,0)+1), ln(mv+1)), 4) AS corr_log_ov_mv
FROM mb LEFT JOIN ob USING(b) LEFT JOIN bb USING(b)
""").fetchone()
print("  Middle-bank volume correlation with OBIC/BBIC vol:", mid_corr)

# Check if top middle banks are the same as top OBIC/BBIC banks
top10_mb = con.execute(f"""
WITH mb AS (
  SELECT mb AS b, count(*) AS mv FROM (
    SELECT unnest(list_slice(string_split(BIC8_PATH, ';'), 2, len(string_split(BIC8_PATH, ';')) - 1)) AS mb
    FROM '{SAMPLE_A}' WHERE PARTICIPANT_COUNT >= 3
  ) WHERE mb != '...' GROUP BY 1
)
SELECT b, mv FROM mb ORDER BY 2 DESC LIMIT 15
""").fetchall()
print("  Top 15 middle-hop banks:", top10_mb[:10])

print("\n=== B. TEXT SUB-PATTERNS & FAKER LOCALE MAPPING ===")
# Inspect <other_words>, <other_word>, <company_keyword> literal text by aligning DETAILS & TOKENS
df_s = pl.read_parquet(SAMPLE_A, columns=["ORDERING_BIC8", "ORDERING_TYPE", "ORDERING_DETAILS", "ORDERING_TOKENS"]).head(30_000)

# Extract country -> sample cities and sample last names from TOKENS+DETAILS for top 25 countries
cc_cities = defaultdict(Counter)
cc_names = defaultdict(Counter)
kw_counter = Counter()
other_w_examples = []

# Simple regex check on lines where line has 3/CC/CITY
for d, t, ob in zip(df_s["ORDERING_DETAILS"].to_list(), df_s["ORDERING_TOKENS"].to_list(), df_s["ORDERING_BIC8"].to_list()):
    cc = ob[4:6]
    if "\n3/" in d:
        for line in d.split("\n"):
            if line.startswith("3/") and len(line) > 5 and line[4] == "/":
                cc_cities[line[2:4]][line[5:]] += 1
    if "\n1/" in d:
        for line in d.split("\n"):
            if line.startswith("1/"):
                cc_names[cc][line[2:]] += 1

top_ccs = ["US", "CH", "GB", "FR", "DE", "SG", "CN", "IT", "BE", "LU", "NL", "HK", "JP", "AU", "IM", "FI", "ES", "CA", "KR", "AT", "AE", "SA", "RU", "UA", "MY", "IN", "TR", "BR", "MX"]
print("  Sample 3/CC/CITY & 1/NAME by country (to identify exact Faker locales):")
for cc in top_ccs:
    c_ex = [k for k, _ in cc_cities[cc].most_common(4)]
    n_ex = [k for k, _ in cc_names[cc].most_common(3)]
    print(f"    {cc}: cities={c_ex} | names={n_ex}")

# Check exact distribution of BIC-only and line counts and tag combos on 100k rows
df100 = pl.read_parquet(SAMPLE_A, columns=["ORDERING_DETAILS", "ORDERING_TOKENS", "BENEFICIARY_DETAILS", "BENEFICIARY_TOKENS"]).head(100_000)
for role in ("ORDERING", "BENEFICIARY"):
    tok = df100[f"{role}_TOKENS"]
    det = df100[f"{role}_DETAILS"]
    n_lb35 = tok.str.contains("<line_break:35>", literal=True).mean()
    n_lb70 = tok.str.contains("<line_break:70>", literal=True).mean()
    n_lb33 = tok.str.contains("<line_break:33>", literal=True).mean()
    n_ow = tok.str.contains("<other_words:", literal=True).mean()
    n_ow1 = tok.str.contains("<other_word:", literal=True).mean()
    n_sep_sl = tok.str.contains("<separator:/>", literal=True).mean()
    n_sep_pl = tok.str.contains("<separator:+>", literal=True).mean()
    n_sep_mi = tok.str.contains("<separator:->", literal=True).mean()
    n_sep_cm = tok.str.contains("<separator:,>", literal=True).mean()
    print(f"  {role} tag rates: lb35={n_lb35:.4f} lb70={n_lb70:.4f} lb33={n_lb33:.4f} other_words={n_ow:.4f} other_word={n_ow1:.4f} sep[/,+,-,,]=({n_sep_sl:.4f},{n_sep_pl:.4f},{n_sep_mi:.4f},{n_sep_cm:.4f})")
