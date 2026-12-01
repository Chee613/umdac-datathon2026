"""Fast surgical audit of the 6 exact gaps seen in phase34_v1.md before building phase5_v2."""

from __future__ import annotations

import os
import re
from collections import Counter
import duckdb
import numpy as np
import polars as pl

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SAMPLE_A = os.path.join(ROOT, "final", "generator", "scorer", "cache", "orig_sample_a.parquet").replace("\\", "/")
GEN_CSV = os.path.join(ROOT, "final", "generator", "submission", "output.csv").replace("\\", "/")

con = duckdb.connect()
con.execute("SET memory_limit='2GB'; SET threads=4; SET preserve_insertion_order=false;")

print("=== 1. TOTAL_DURATION & TRANSACTION_TYPE_CODE & USD_AMOUNT DIAGNOSTIC ===")
for lbl, src in [("ORIG", f"read_parquet('{SAMPLE_A}')"), ("GEN ", f"read_csv('{GEN_CSV}', nullstr='__NO_NULL__')")]:
    q_dur = con.execute(f"SELECT quantile_cont(TOTAL_DURATION, [0.05,0.1,0.25,0.5,0.6,0.75,0.9,0.95,0.99]) FROM {src}").fetchone()[0]
    tt = con.execute(f"SELECT TRANSACTION_TYPE_CODE, round(100.0*count(*)/1e6, 3) FROM {src} GROUP BY 1 ORDER BY 1").fetchall()
    q_usd = con.execute(f"SELECT round(avg(ln(USD_AMOUNT)),4), round(stddev(ln(USD_AMOUNT)),4), quantile_cont(USD_AMOUNT, [0.1,0.25,0.5,0.75,0.9]) FROM {src} WHERE USD_AMOUNT>0").fetchone()
    print(f"  {lbl} DUR q: {[round(x,1) for x in q_dur]}")
    print(f"  {lbl} TX_TYPE%: {tt}")
    print(f"  {lbl} USD (mean_ln, sd_ln, q): {q_usd[0]}, {q_usd[1]}, {[round(x,1) for x in q_usd[2]]}")

print("\n=== 2. WHY DOES O_CC PREDICT O_TEXT_STYLE (U=0.1325)? ===")
# Check O_TEXT_STYLE distribution by country (remember score.py style: 0=1line, 1=multiline no slash, 2=123, 3=multiline slash)
st_cc = con.execute(f"""
WITH t AS (
  SELECT substr(ORDERING_BIC8,5,2) AS cc,
         CASE WHEN ORDERING_DETAILS NOT LIKE '%'||chr(10)||'%' THEN 0
              WHEN ORDERING_DETAILS LIKE '%'||chr(10)||'1/%' OR ORDERING_DETAILS LIKE '1/%' THEN 2
              WHEN ORDERING_DETAILS LIKE '/%' THEN 3
              ELSE 1 END AS st
  FROM '{SAMPLE_A}'
)
SELECT cc, count(*) AS n,
       round(100.0*avg((st=0)::int),1) AS s0_1line,
       round(100.0*avg((st=1)::int),1) AS s1_noslash,
       round(100.0*avg((st=2)::int),1) AS s2_123,
       round(100.0*avg((st=3)::int),1) AS s3_slash
FROM t GROUP BY 1 HAVING count(*) >= 5000 ORDER BY 2 DESC LIMIT 20
""").fetchall()
for r in st_cc:
    print("   ", r)

print("\n=== 3. EXACT BENEFICIARY ADDR_CC (MIRROR) VS BANK_CC DISTRIBUTION ===")
df_b = pl.read_parquet(SAMPLE_A, columns=["BENEFICIARY_BIC8", "BENEFICIARY_TOKENS", "BENEFICIARY_DETAILS"]).head(200_000)
m_cc_re = re.compile(r"<(?:country_code|city|post_code|country_name):([A-Z]{2})")
same_cc = 0
diff_cc = 0
for_addr_ccs = Counter()
for bbic, tok in zip(df_b["BENEFICIARY_BIC8"].to_list(), df_b["BENEFICIARY_TOKENS"].to_list()):
    m = m_cc_re.search(tok)
    if not m:
        continue
    acc = m.group(1)
    if acc == bbic[4:6]:
        same_cc += 1
    else:
        diff_cc += 1
        for_addr_ccs[acc] += 1
print(f"  Beneficiary addr_cc == bank_cc: {same_cc/(same_cc+diff_cc):.4f} | foreign: {diff_cc/(same_cc+diff_cc):.4f}")
print("  Top 20 foreign beneficiary addr_ccs:", for_addr_ccs.most_common(20))

print("\n=== 4. EXACT TEXT METRICS COMPARISON (ORIG vs GEN v1) ===")
df_o_ref = pl.read_parquet(SAMPLE_A, columns=["ORDERING_DETAILS", "ORDERING_TOKENS", "BENEFICIARY_DETAILS", "BENEFICIARY_TOKENS"]).head(100_000)
df_o_gen = pl.read_csv(GEN_CSV, columns=["ORDERING_DETAILS", "ORDERING_TOKENS", "BENEFICIARY_DETAILS", "BENEFICIARY_TOKENS"], n_rows=100_000)
for col in ["ORDERING_DETAILS", "ORDERING_TOKENS", "BENEFICIARY_DETAILS", "BENEFICIARY_TOKENS"]:
    for tag, d in [("ORIG", df_o_ref[col]), ("GEN ", df_o_gen[col])]:
        cl = d.str.len_chars().mean()
        lc = (d.str.count_matches("\n", literal=True) + 1).mean()
        sp = d.str.count_matches(" ", literal=True).mean()
        wc = d.str.count_matches(r"\S+").mean()
        tg = d.str.count_matches("<", literal=True).mean()
        print(f"  {col:20s} {tag}: char={cl:5.1f} lines={lc:.2f} words={wc:5.2f} spaces={sp:5.2f} tags={tg:5.2f}")

print("\n=== 5. EXACT TAG LENGTH DISTRIBUTIONS (ORIG vs GEN v1 on 100k) ===")
tag_re = re.compile(r"<([^>:]+)(?::([^>]+))?>")
for tname in ["business", "company_keyword", "other_words", "numerical", "post_code", "city", "street", "line_break", "truncation"]:
    for tag, s in [("ORIG", df_o_ref["BENEFICIARY_TOKENS"]), ("GEN ", df_o_gen["BENEFICIARY_TOKENS"])]:
        lens = Counter()
        row_has = 0
        for v in s.to_list():
            found = False
            for m in tag_re.finditer(v):
                if m.group(1) == tname:
                    found = True
                    pay = m.group(2) or ""
                    p_last = pay.rsplit(":", 1)[-1]
                    lens[p_last] += 1
            if found:
                row_has += 1
        print(f"  B_TOK[{tname:15s}] {tag} row%={100*row_has/100000:5.2f}% top8={lens.most_common(8)}")

print("\n=== 6. CHECK WHY numerical HAD LENGTH 0 & WHAT <truncation> LOOKS LIKE ===")
num0 = df_o_ref.filter(pl.col("BENEFICIARY_TOKENS").str.contains("<numerical:0>", literal=True)).head(3)
print("  <numerical:0> examples:", num0.select(["BENEFICIARY_DETAILS", "BENEFICIARY_TOKENS"]).to_dicts())
tr_ex = pl.scan_parquet(SAMPLE_A).select(["ORDERING_DETAILS", "ORDERING_TOKENS"]).filter(pl.col("ORDERING_TOKENS").str.contains("<truncation", literal=True)).head(5).collect()
print("  <truncation> examples:", tr_ex.to_dicts())

print("\n=== 7. ACCOUNT CONCENTRATION DIAGNOSTIC (ORIG vs GEN v1) ===")
for lbl, src in [("ORIG", f"read_parquet('{SAMPLE_A}')"), ("GEN ", f"read_csv('{GEN_CSV}', nullstr='__NO_NULL__')")]:
    for col in ["ORDERING_ACCOUNT", "BENEFICIARY_ACCOUNT"]:
        r = con.execute(f"""
        WITH c AS (SELECT {col}, count(*) AS n FROM {src} GROUP BY 1)
        SELECT count(*) AS n_uniq,
               avg((n=1)::int) AS f1, avg((n=2)::int) AS f2, avg((n>=10)::int) AS f10,
               quantile_cont(n, [0.5, 0.9, 0.99]) AS qs, max(n) AS mx
        FROM c
        """).fetchone()
        print(f"  {lbl} {col:20s}: uniq={r[0]:7,} f1={r[1]:.3f} f2={r[2]:.3f} f10={r[3]:.3f} q={r[4]} max={r[5]:,}")
