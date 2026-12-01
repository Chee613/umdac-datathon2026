"""Phase 2 mechanism audit: graph topology, swaps, account masks, and exact DETAILS/TOKENS grammar."""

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

print("=== 1. GRAPH TOPOLOGY AUDIT (on 1M sample_a) ===")
r_graph = con.execute(f"""
WITH t AS (
  SELECT ORDERING_BIC8 AS ob, BENEFICIARY_BIC8 AS bb,
         substr(ORDERING_BIC8,5,2) AS occ, substr(BENEFICIARY_BIC8,5,2) AS bcc,
         BIC8_PATH AS path, TRANSACTION_TYPE_CODE AS ttype,
         split_part(BIC8_PATH, ';', 1) AS h1,
         split_part(BIC8_PATH, ';', len(BIC8_PATH)-len(replace(BIC8_PATH,';',''))+1) AS hl
  FROM '{SAMPLE_A}' WHERE ANOMALY_TYPE = ''
)
SELECT
  count(*) AS n,
  avg((occ = bcc)::int) AS same_cc_rate,
  avg((ob = bb)::int) AS self_bank_rate,
  avg((h1 != ob)::int) AS start_sw_rate,
  avg((hl != bb)::int) AS end_sw_rate,
  avg((substr(h1,5,2) = occ)::int) FILTER (WHERE h1 != ob) AS start_sw_same_cc,
  avg((substr(hl,5,2) = bcc)::int) FILTER (WHERE hl != bb) AS end_sw_same_cc,
  count(DISTINCT ob || '|' || bb) AS uniq_ep_edges,
  count(DISTINCT occ || '|' || bcc) AS uniq_cc_corridors
FROM t
""").fetchone()
print("  Summary:", r_graph)

# Check ordering-bank out-degree distribution vs volume (closed-list vs open-list!)
od_stats = con.execute(f"""
WITH ob_p AS (
  SELECT ORDERING_BIC8 AS ob, count(*) AS vol, count(DISTINCT BENEFICIARY_BIC8) AS odeg,
         count(DISTINCT substr(BENEFICIARY_BIC8,5,2)) AS n_bcc
  FROM '{SAMPLE_A}' WHERE ANOMALY_TYPE = '' GROUP BY 1
)
SELECT
  CASE WHEN vol < 10 THEN '1_<10'
       WHEN vol < 100 THEN '2_10-99'
       WHEN vol < 1000 THEN '3_100-999'
       WHEN vol < 5000 THEN '4_1k-5k'
       ELSE '5_5k+' END AS vband,
  count(*) AS n_bks,
  round(median(vol),1) AS med_vol,
  round(median(odeg),1) AS med_odeg,
  round(quantile_cont(odeg, 0.10),1) AS p10_odeg,
  round(quantile_cont(odeg, 0.90),1) AS p90_odeg,
  round(max(odeg),1) AS max_odeg,
  round(median(n_bcc),1) AS med_bcc
FROM ob_p GROUP BY 1 ORDER BY 1
""").fetchall()
print("\n  Ordering bank out-degree by volume band (1M sample):")
for r in od_stats:
    print("   ", r)

# Check if closed-list vs open-list is bimodal at vol >= 500!
bim = con.execute(f"""
WITH ob_p AS (
  SELECT ORDERING_BIC8 AS ob, count(*) AS vol, count(DISTINCT BENEFICIARY_BIC8) AS odeg
  FROM '{SAMPLE_A}' WHERE ANOMALY_TYPE = '' GROUP BY 1 HAVING count(*) >= 500
)
SELECT
  CASE WHEN odeg <= 50 THEN '<=50'
       WHEN odeg <= 150 THEN '51-150'
       WHEN odeg <= 300 THEN '151-300'
       WHEN odeg <= 600 THEN '301-600'
       WHEN odeg <= 1200 THEN '601-1200'
       ELSE '>1200' END AS deg_bin,
  count(*) AS n_bks, round(avg(vol),1) AS avg_vol, round(avg(odeg),1) AS avg_odeg
FROM ob_p GROUP BY 1 ORDER BY 1
""").fetchall()
print("\n  High-volume (>=500 tx in 1M) bank out-degree distribution:")
for r in bim:
    print("   ", r)

# Check middle-hop bank selection: how many distinct middle hops, top concentration, same-country with prev/next?
mid_stats = con.execute(f"""
WITH split_p AS (
  SELECT string_split(BIC8_PATH, ';') AS arr, TRANSACTION_TYPE_CODE AS ttype
  FROM '{SAMPLE_A}' WHERE ANOMALY_TYPE = '' AND PARTICIPANT_COUNT >= 3
),
mids AS (
  SELECT arr[1] AS h1, arr[len(arr)] AS hl, arr[2] AS h2, arr[3] AS h3, len(arr) AS L, ttype
  FROM split_p
)
SELECT
  count(*) AS n_ge3,
  count(DISTINCT h2) FILTER (WHERE h2 != '...') AS uniq_h2,
  avg((substr(h2,5,2) = substr(h1,5,2))::int) FILTER (WHERE h2 != '...') AS h2_same_cc_h1,
  avg((substr(h2,5,2) = substr(hl,5,2))::int) FILTER (WHERE h2 != '...') AS h2_same_cc_hl,
  avg((h2 = h1)::int) FILTER (WHERE h2 != '...') AS h2_eq_h1,
  avg((h2 = hl)::int) FILTER (WHERE h2 != '...') AS h2_eq_hl
FROM mids
""").fetchone()
print("\n  Middle hop h2 stats (k>=3):", mid_stats)

# Check top 15 middle-hop banks and their share of all middle hops!
top_mids = con.execute(f"""
WITH u AS (
  SELECT unnest(list_slice(string_split(BIC8_PATH, ';'), 2, len(string_split(BIC8_PATH, ';')) - 1)) AS mb
  FROM '{SAMPLE_A}' WHERE ANOMALY_TYPE = '' AND PARTICIPANT_COUNT >= 3
)
SELECT count(*) AS tot_mids, count(DISTINCT mb) FILTER (WHERE mb != '...') AS uniq_mids
FROM u
""").fetchone()
print("  Total middle hop slots / unique middle BICs:", top_mids)

# Check whether h2 depends on (h1, hl) or if a fixed (h1, hl) uses the same middle hops!
det_mid = con.execute(f"""
WITH m AS (
  SELECT split_part(BIC8_PATH,';',1) AS h1,
         split_part(BIC8_PATH,';',2) AS h2,
         split_part(BIC8_PATH,';',3) AS h3
  FROM '{SAMPLE_A}'
  WHERE ANOMALY_TYPE = '' AND PARTICIPANT_COUNT = 3 AND CONTINUITY_QFLAG = 'Y'
),
g AS (
  SELECT h1, h3, count(*) AS n, count(DISTINCT h2) AS n_h2,
         max(cnt) AS top1_cnt
  FROM (SELECT h1, h3, h2, count(*) AS cnt FROM m GROUP BY 1,2,3)
  GROUP BY 1,2 HAVING sum(cnt) >= 10
)
SELECT count(*) AS n_pairs_ge10, round(avg(n_h2),2) AS avg_uniq_h2,
       round(median(n_h2),1) AS med_uniq_h2,
       round(avg(top1_cnt::DOUBLE / n), 4) AS avg_top1_share
FROM (
  SELECT h1, h3, sum(cnt) AS n, count(*) AS n_h2, max(cnt) AS top1_cnt
  FROM (SELECT h1, h3, h2, count(*) AS cnt FROM m GROUP BY 1,2,3)
  GROUP BY 1,2 HAVING sum(cnt) >= 10
)
""").fetchone()
print("  3-hop (h1, h3) >= 10 tx -> middle hop determinism:", det_mid)

# Check hop-pair (h1 -> h2) concentration: how many unique h2 per h1?
h1_h2 = con.execute(f"""
WITH m AS (
  SELECT split_part(BIC8_PATH,';',1) AS h1, split_part(BIC8_PATH,';',2) AS h2
  FROM '{SAMPLE_A}' WHERE ANOMALY_TYPE = '' AND PARTICIPANT_COUNT >= 3 AND CONTINUITY_QFLAG = 'Y'
),
g AS (
  SELECT h1, count(*) AS n, count(DISTINCT h2) AS n_h2
  FROM m GROUP BY 1 HAVING count(*) >= 100
)
SELECT count(*) AS n_h1_ge100, round(median(n),1) AS med_n, round(median(n_h2),1) AS med_uniq_h2,
       round(quantile_cont(n_h2, 0.90),1) AS p90_h2, round(max(n_h2),1) AS max_h2
FROM g
""").fetchone()
print("  3+ hop h1 (>=100 tx) -> unique h2:", h1_h2)

print("\n=== 2. ACCOUNT FORMAT & IBAN LENGTH AUDIT ===")
iban_lens = con.execute(f"""
SELECT substr(ORDERING_ACCOUNT, 7, 2) AS cc,
       min(len(ORDERING_ACCOUNT) - 6) AS min_l,
       max(len(ORDERING_ACCOUNT) - 6) AS max_l,
       count(*) AS n
FROM '{SAMPLE_A}'
WHERE regexp_matches(substr(ORDERING_ACCOUNT, 7), '^[A-Z]{{2}}[0-9]{{2}}')
GROUP BY 1 ORDER BY 4 DESC LIMIT 20
""").fetchall()
print("  Top 20 IBAN countries (cc, min_len, max_len, n):", iban_lens[:10])
iban_var = con.execute(f"""
SELECT count(*) FROM (
  SELECT substr(ORDERING_ACCOUNT, 7, 2) AS cc, min(len(ORDERING_ACCOUNT)-6) AS mn, max(len(ORDERING_ACCOUNT)-6) AS mx
  FROM '{SAMPLE_A}' WHERE regexp_matches(substr(ORDERING_ACCOUNT, 7), '^[A-Z]{{2}}[0-9]{{2}}')
  GROUP BY 1 HAVING mn != mx
)
""").fetchone()[0]
print("  IBAN countries with variable length:", iban_var)

# Inspect 10 non-IBAN banks & 5 sample accounts each to see exact mask -> CID mapping
non_iban_ex = con.execute(f"""
WITH nb AS (
  SELECT ORDERING_BIC8 AS bic, count(*) AS n
  FROM '{SAMPLE_A}'
  WHERE NOT regexp_matches(substr(ORDERING_ACCOUNT, 7), '^[A-Z]{{2}}[0-9]{{2}}')
  GROUP BY 1 ORDER BY 2 DESC LIMIT 6
)
SELECT p.ORDERING_BIC8, p.ORDERING_ACCOUNT
FROM '{SAMPLE_A}' p JOIN nb ON p.ORDERING_BIC8 = nb.bic
QUALIFY row_number() OVER (PARTITION BY p.ORDERING_BIC8 ORDER BY p.ORDERING_ACCOUNT) <= 3
ORDER BY 1, 2
""").fetchall()
print("\n  Sample non-IBAN domestic accounts (3 per bank):")
for b, a in non_iban_ex:
    print(f"    {b}: {a!r}")

print("\n=== 3. EXACT TEXT & TOKENS GRAMMAR AUDIT (on 100k slice of sample_a) ===")
df_txt = pl.read_parquet(SAMPLE_A, columns=[
    "ORDERING_BIC8", "ORDERING_TYPE", "ORDERING_ACCOUNT", "ORDERING_DETAILS", "ORDERING_TOKENS",
    "BENEFICIARY_BIC8", "BENEFICIARY_TYPE", "BENEFICIARY_ACCOUNT", "BENEFICIARY_DETAILS", "BENEFICIARY_TOKENS",
]).head(100_000)

tag_re = re.compile(r"<([^>:]+)(?::([^>]+))?>")
fin_words = Counter()
stop_words = Counter()
seps = Counter()
lb_vals = Counter()
cname_langs = Counter()
chr_non_acct = Counter()

# Also extract literal substrings for company_keyword, other_words, other_word on 20k rows
for col_t in ["ORDERING_TOKENS", "BENEFICIARY_TOKENS"]:
    for s in df_txt[col_t].to_list():
        lines = s.split("\n")
        for li, line in enumerate(lines):
            for m in tag_re.finditer(line):
                t, pay = m.group(1), m.group(2)
                if t == "finance_word" and pay:
                    fin_words[pay] += 1
                elif t == "stop_word" and pay:
                    stop_words[pay] += 1
                elif t == "separator" and pay is not None:
                    seps[pay] += 1
                elif t == "line_break" and pay:
                    lb_vals[pay] += 1
                elif t == "country_name" and pay:
                    parts = pay.split(":")
                    if len(parts) >= 2:
                        cname_langs[parts[1]] += 1
                elif t == "chr" and pay and li > 0:
                    chr_non_acct[pay] += 1

print("  finance_word distinct:", len(fin_words), "top 20:", fin_words.most_common(20))
print("  stop_word distinct:", len(stop_words), "top 20:", stop_words.most_common(20))
print("  separator distinct:", len(seps), "all:", seps.most_common(20))
print("  line_break values:", lb_vals.most_common(10))
print("  country_name langs:", cname_langs.most_common(15))
print("  non-line0 <chr:...> top 15:", chr_non_acct.most_common(15))

# Print 12 diverse real (DETAILS, TOKENS) pairs covering key patterns
print("\n  Sample real ORDERING pairs (diverse styles):")
seen_pats = set()
for i in range(5000):
    d = df_txt["ORDERING_DETAILS"][i]
    t = df_txt["ORDERING_TOKENS"][i]
    ot = df_txt["ORDERING_TYPE"][i]
    bic = df_txt["ORDERING_BIC8"][i]
    key = (
        ot,
        "123" if "\n1/" in d else ("bic1" if "\n" not in d else ("lb" if "<line_break" in t else "free")),
        "kw" if "<company_keyword" in t else ("sep" if "<separator" in t else ("fin" if "<finance_word" in t else "std")),
    )
    if key not in seen_pats:
        seen_pats.add(key)
        print(f"  --- {key} ({bic}) ---")
        print("    DET:", repr(d))
        print("    TOK:", repr(t))
        if len(seen_pats) >= 12:
            break
