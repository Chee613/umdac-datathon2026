"""Targeted audit of (1) Middle-hop graph transition concentration, (2) 1-line & <other_words> & trailing noise lines, (3) Faker locale auto-matching across countries."""

from __future__ import annotations

import os
import re
from collections import Counter, defaultdict
import duckdb
import numpy as np
import polars as pl
from anyascii import anyascii
from faker import Faker
from faker.config import AVAILABLE_LOCALES

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SAMPLE_A = os.path.join(ROOT, "final", "generator", "scorer", "cache", "orig_sample_a.parquet").replace("\\", "/")

con = duckdb.connect()
con.execute("SET memory_limit='2GB'; SET threads=4; SET preserve_insertion_order=false;")

print("=== 1. MIDDLE-HOP TRANSITION CONCENTRATION TEST ===")
# Compare actual unique (h1, h2) edges on k>=3 vs independent draws from empirical P(h2)!
h12_rows = con.execute(f"""
SELECT split_part(BIC8_PATH,';',1) AS h1, split_part(BIC8_PATH,';',2) AS h2
FROM '{SAMPLE_A}'
WHERE ANOMALY_TYPE='' AND PARTICIPANT_COUNT >= 3 AND split_part(BIC8_PATH,';',2) != '...'
""").fetchall()
n_h12 = len(h12_rows)
obs_edges = len(set(h12_rows))
h1_arr = [r[0] for r in h12_rows]
h2_cnt = Counter(r[1] for r in h12_rows)
h2_vals = list(h2_cnt.keys())
h2_probs = np.array(list(h2_cnt.values()), dtype=np.float64)
h2_probs /= h2_probs.sum()
rng = np.random.default_rng(42)
sim_h2 = rng.choice(len(h2_vals), size=n_h12, p=h2_probs)
sim_edges = len(set(zip(h1_arr, sim_h2)))
# Also check Covered vs Indirect h1->h2 concentration
cov_h12 = con.execute(f"""
SELECT TRANSACTION_TYPE_CODE, count(*) AS n,
       count(DISTINCT split_part(BIC8_PATH,';',1) || '|' || split_part(BIC8_PATH,';',2)) AS uniq_e
FROM '{SAMPLE_A}'
WHERE ANOMALY_TYPE='' AND PARTICIPANT_COUNT >= 3 AND split_part(BIC8_PATH,';',2) != '...'
GROUP BY 1
""").fetchall()
print(f"  Total k>=3 (h1->h2) rows={n_h12:,}: OBS unique edges={obs_edges:,} vs IND P(h2) unique edges={sim_edges:,}")
print("  By tx_type:", cov_h12)

# Check if h2 -> h3 (on k>=4) has extra concentration vs independent P_mid!
h23_rows = con.execute(f"""
SELECT split_part(BIC8_PATH,';',2) AS h2, split_part(BIC8_PATH,';',3) AS h3
FROM '{SAMPLE_A}'
WHERE ANOMALY_TYPE='' AND PARTICIPANT_COUNT >= 4
  AND split_part(BIC8_PATH,';',2) != '...' AND split_part(BIC8_PATH,';',3) != '...'
""").fetchall()
obs_h23 = len(set(h23_rows))
h2_list = [r[0] for r in h23_rows]
h3_cnt = Counter(r[1] for r in h23_rows)
h3_p = np.array(list(h3_cnt.values()), dtype=np.float64); h3_p /= h3_p.sum()
sim_h23 = len(set(zip(h2_list, rng.choice(len(h3_cnt), size=len(h23_rows), p=h3_p))))
print(f"  Total k>=4 (h2->h3) rows={len(h23_rows):,}: OBS unique edges={obs_h23:,} vs IND P(h3) unique edges={sim_h23:,}")

# Check top-50 hop edges composition: how many are Direct (k=2) vs Indirect/Covered?
top50_hop = con.execute(f"""
WITH k2 AS (
  SELECT split_part(BIC8_PATH,';',1) AS u, split_part(BIC8_PATH,';',2) AS v, count(*) AS w2
  FROM '{SAMPLE_A}' WHERE PARTICIPANT_COUNT = 2 AND CONTINUITY_QFLAG = 'Y' GROUP BY 1,2
),
all_e AS (
  SELECT u, v, count(*) AS w_all FROM (
    SELECT arr[i] AS u, arr[i+1] AS v
    FROM (SELECT string_split(BIC8_PATH, ';') AS arr FROM '{SAMPLE_A}'),
         range(1, len(arr)) t(i)
    WHERE arr[i] != '...' AND arr[i+1] != '...'
  ) GROUP BY 1,2 ORDER BY 3 DESC LIMIT 50
)
SELECT count(*) AS n_top50,
       sum(coalesce(k2.w2,0))::DOUBLE / sum(all_e.w_all) AS direct_share_of_top50_edges,
       min(all_e.w_all) AS w50, max(all_e.w_all) AS w1
FROM all_e LEFT JOIN k2 USING(u,v)
""").fetchone()
print("  Top-50 hop edges direct share:", top50_hop)

print("\n=== 2. 1-LINE NON-BIC, 2-LINE, & TRAILING NOISE LINE AUDIT ===")
df_t = pl.read_parquet(SAMPLE_A, columns=["ORDERING_BIC8", "ORDERING_TYPE", "ORDERING_DETAILS", "ORDERING_TOKENS"]).head(50_000)

one_line_non_bic = []
two_line_samples = []
trailing_noise = Counter()
for ob, ot, d, t in zip(df_t["ORDERING_BIC8"].to_list(), df_t["ORDERING_TYPE"].to_list(), df_t["ORDERING_DETAILS"].to_list(), df_t["ORDERING_TOKENS"].to_list()):
    lines_d = d.split("\n")
    lines_t = t.split("\n")
    if len(lines_d) == 1 and d != ob and len(one_line_non_bic) < 10:
        one_line_non_bic.append((ob, ot, d, t))
    if len(lines_d) == 2 and len(two_line_samples) < 10:
        two_line_samples.append((ob, ot, d, t))
    # Classify last line of tokens
    last_t = lines_t[-1]
    if any(k in last_t for k in ("<finance_word:", "<stop_word:", "<other_word:", "<numerical:")):
        # Abstract tag sequence of noise line
        tags = tuple(re.findall(r"<([^:>]+)", last_t))
        trailing_noise[tags] += 1

print("  1-line NON-exact-BIC samples:")
for r in one_line_non_bic:
    print("   ", r)

print("\n  2-line samples:")
for r in two_line_samples[:8]:
    print("   ", r)

print("\n  Top 20 trailing noise-line tag tuples (in 50k rows, total noise lines =", sum(trailing_noise.values()), "):")
for k, v in trailing_noise.most_common(20):
    print(f"    {v:5d}: {k}")

print("\n=== 3. EXACT TOKEN SEQUENCE TEMPLATES (TOP 25 ABSTRACTED PATTERNS) ===")
# Abstract lengths in TOKENS to see exact structural templates!
def abstract_tok(tok_s: str) -> str:
    # Keep line breaks, 1/, 2/, 3/, leading /, tag names (drop lengths/CC/words)
    out = re.sub(r"<(iban|business|company_keyword|other_words|other_word|first_name|last_name|street|numerical|truncation):[^>]+>", r"<\1>", tok_s)
    out = re.sub(r"<(city|post_code|country_code|country_name|finance_word|stop_word):[^>]+>", r"<\1>", out)
    out = re.sub(r"<chr:[^>]+>", "<chr>", out)
    out = re.sub(r"<separator:[^>]+>", "<sep>", out)
    out = re.sub(r"<line_break:[^>]+>", "<lb>", out)
    return out

pat_B = Counter()
pat_C = Counter()
for ot, t in zip(df_t["ORDERING_TYPE"].to_list(), df_t["ORDERING_TOKENS"].to_list()):
    ab = abstract_tok(t)
    if ot == "B":
        pat_B[ab] += 1
    else:
        pat_C[ab] += 1

print(f"  Top 15 Business (B) token templates (out of {len(pat_B):,} distinct in 50k):")
for k, v in pat_B.most_common(15):
    print(f"    {v:5d}: {k!r}")
print(f"  Top 15 Consumer (C) token templates (out of {len(pat_C):,} distinct in 50k):")
for k, v in pat_C.most_common(15):
    print(f"    {v:5d}: {k!r}")

print("\n=== 4. FAKER LOCALE AUTO-MATCHING FOR TOP 35 COUNTRIES ===")
# Build small city/last_name sets for every Faker locale
loc_cities = {}
loc_last = {}
for loc in AVAILABLE_LOCALES:
    try:
        fk = Faker(loc)
        Faker.seed(123)
        cset = set()
        lset = set()
        for _ in range(150):
            try:
                cset.add(anyascii(fk.city()).upper().strip())
            except Exception:
                pass
            try:
                lset.add(anyascii(fk.last_name()).upper().strip())
            except Exception:
                pass
        loc_cities[loc] = cset
        loc_last[loc] = lset
    except Exception:
        pass

# Extract observed cities (from 3/CC/CITY) & words from top 35 countries in 200k rows
df200 = pl.read_parquet(SAMPLE_A, columns=["ORDERING_BIC8", "ORDERING_DETAILS", "ORDERING_TOKENS"]).head(200_000)
obs_city = defaultdict(set)
obs_words = defaultdict(Counter)
cc_vol = Counter()
for ob, d in zip(df200["ORDERING_BIC8"].to_list(), df200["ORDERING_DETAILS"].to_list()):
    cc = ob[4:6]
    cc_vol[cc] += 1
    for line in d.split("\n"):
        if line.startswith("3/") and len(line) > 5 and line[4] == "/":
            obs_city[line[2:4]].add(line[5:].strip())
        elif line.startswith("1/"):
            for w in line[2:].split():
                obs_words[cc][w] += 1

print(f"  Matched Faker locales across top 35 countries (of {len(AVAILABLE_LOCALES)} available locales):")
for cc, cnt in cc_vol.most_common(35):
    c_obs = obs_city[cc]
    w_obs = set(k for k, _ in obs_words[cc].most_common(200))
    scored = []
    for loc in loc_cities:
        hc = len(c_obs & loc_cities[loc])
        hl = len(w_obs & loc_last[loc])
        score = hc * 3 + hl
        if score > 0:
            scored.append((score, hc, hl, loc))
    scored.sort(reverse=True)
    top3 = [(loc, hc, hl) for _, hc, hl, loc in scored[:3]]
    print(f"    {cc} (n={cnt:5d}, cities={len(c_obs):4d}): {top3}")
