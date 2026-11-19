"""Independent re-test of the 'ecosystem' claims (MASTER_REFINED_RULES_FINAL.md) on all 10M rows.
Run from analysis/:  python 34_check_ecosystem_claims.py > out/34_check_ecosystem_claims.txt
"""
import math
import numpy as np
from scipy import stats
from _db import q, con

IB = "regexp_matches({c},'^_FAKE_[A-Z]{{2}}[0-9]{{2}}[0-9]{{4}}[0-9]+$')"

# ---------- C1 mirror: 999,999 - n or 1,000,000 - n ? (address country and party type) ----------
con.execute(f"""CREATE TEMP TABLE snd AS SELECT DISTINCT o_cc cc, TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT) n, ORDERING_TYPE t FROM p WHERE {IB.format(c='ORDERING_ACCOUNT')}""")
con.execute("CREATE TEMP TABLE blk AS SELECT cc, min(n) first, max(n) last FROM snd GROUP BY 1 HAVING count(*)>=100")
con.execute("CREATE TEMP TABLE sty AS SELECT n, any_value(t) t, count(DISTINCT t) k FROM snd GROUP BY 1")
con.execute(f"""CREATE TEMP TABLE rv AS SELECT DISTINCT TRY_CAST(substr(BENEFICIARY_ACCOUNT,15) AS BIGINT) n, regexp_extract(BENEFICIARY_TOKENS,'country_code:([A-Z]{{2}})',1) det, BENEFICIARY_TYPE t
  FROM p WHERE {IB.format(c='BENEFICIARY_ACCOUNT')}""")
for off in (999999, 1000000):
    q(f"C1a address country = block of {off:,} - n", f"SELECT round(100*avg((det=b.cc)::int),4) pct_match, count(*) - sum((det=b.cc)::int) misses, count(*) n FROM rv JOIN blk b ON {off}-rv.n BETWEEN b.first AND b.last WHERE det<>''")
    q(f"C1b payee type = type of sender customer {off:,} - n", f"SELECT round(100*avg((rv.t=s.t)::int),4) pct_match, count(*) - sum((rv.t=s.t)::int) misses, count(*) n FROM rv JOIN sty s ON s.n={off}-rv.n WHERE s.k=1")
q("C1c baseline: payee type = type of the sender with the SAME number n", "SELECT round(100*avg((rv.t=s.t)::int),4) pct_match, count(*) n FROM rv JOIN sty s ON s.n=rv.n WHERE s.k=1")

# ---------- C2 rounding: are rounded amounts systematically lower (floor) ? ----------
q("C2 USD normal payments: mean ln(amount), whole dollars vs not, by party pair", """SELECT ORDERING_TYPE||'->'||BENEFICIARY_TYPE pair,
  round(avg(ln(USD_AMOUNT)) FILTER (USD_AMOUNT=floor(USD_AMOUNT)),3) ln_whole, round(avg(ln(USD_AMOUNT)) FILTER (USD_AMOUNT<>floor(USD_AMOUNT)),3) ln_not,
  round(avg(ln(USD_AMOUNT)) FILTER (USD_AMOUNT=floor(USD_AMOUNT)) - avg(ln(USD_AMOUNT)) FILTER (USD_AMOUNT<>floor(USD_AMOUNT)),3) gap
  FROM p WHERE CURRENCY_CODE='USD' AND anom='NONE' GROUP BY 1 ORDER BY 1""")

# ---------- C3 account 'personality' (ICC) after bank + party types ----------
con.execute("""CREATE TEMP TABLE r AS SELECT ORDERING_ACCOUNT a, ln(USD_AMOUNT) - avg(ln(USD_AMOUNT)) OVER (PARTITION BY ORDERING_BIC8, ORDERING_TYPE, BENEFICIARY_TYPE) e
  FROM p WHERE anom='NONE' AND USD_AMOUNT<>floor(USD_AMOUNT)""")
q("C3 between-account variance of residuals vs pure noise (accounts with 20+ payments)", """WITH s AS (SELECT a, count(*) n, avg(e) m, var_samp(e) v FROM r GROUP BY 1 HAVING count(*)>=20)
  SELECT count(*) accounts, round(var_samp(m),4) var_of_account_means, round(avg(v/n),4) expected_if_no_personality, round((var_samp(m)-avg(v/n))/avg(v),4) icc_estimate FROM s""")

# ---------- C4 slow-bank delay law: Gamma(2) vs Weibull ----------
con.execute("""CREATE TEMP TABLE c AS SELECT ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, TOTAL_DURATION d, TRANSACTION_TYPE_CODE tt FROM p WHERE PARTICIPANT_COUNT=2 AND NOT has_gap
  AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',2)=BENEFICIARY_BIC8""")
con.execute("CREATE TEMP TABLE bk AS SELECT b, quantile_cont(d,0.05)>100 slow, count(*) n FROM (SELECT ob b, d FROM c UNION ALL SELECT bb, d FROM c) GROUP BY 1 HAVING count(*)>=50")
con.execute("""CREATE TEMP TABLE lat AS SELECT b, quantile_cont(d,0.10) - 13 L FROM (SELECT ob b, d FROM c JOIN bk s ON s.b=ob JOIN bk r ON r.b=bb WHERE s.slow AND NOT r.slow
  UNION ALL SELECT bb, d FROM c JOIN bk s ON s.b=ob JOIN bk r ON r.b=bb WHERE r.slow AND NOT s.slow) GROUP BY 1 HAVING count(*)>=30""")
L = np.array([x[0] for x in con.execute("SELECT L FROM lat WHERE L>0").fetchall()])
print(f"\n### C4 slow-bank delays (n = {len(L)} banks): best-fit laws, KS distance and p")
g = stats.gamma.fit(L, floc=0); w = stats.weibull_min.fit(L, floc=0); g2 = (2, 0, L.mean() / 2)
for name, dist, par in [("Gamma(shape 2) fixed", stats.gamma, g2), (f"Gamma free (shape {g[0]:.2f})", stats.gamma, g), (f"Weibull (shape {w[0]:.2f}, scale {w[2]:.0f} s)", stats.weibull_min, w)]:
    k = stats.kstest(L, dist.cdf, args=par); print(f"{name}: KS = {k.statistic:.4f}, p = {k.pvalue:.4f}")

# ---------- C5 fast banks: one class or two (instant ~1 s vs medium ~13 s)? ----------
q("C5 fast-fast Direct pairs: median duration per pair, 2-second bins (two classes would show 3 humps: ~10, ~22, ~34 s)",
  """SELECT floor(m/2)*2 sec, count(*) pairs FROM (SELECT ob, bb, median(d) m FROM c JOIN bk s ON s.b=ob JOIN bk r ON r.b=bb WHERE NOT s.slow AND NOT r.slow AND tt='Direct'
  GROUP BY 1,2 HAVING count(*)>=20) WHERE m<60 GROUP BY 1 ORDER BY 1""", 40)

# ---------- C6 Covered extra: per Covered pair label or per visible Covered edge? ----------
con.execute("CREATE TEMP TABLE cov AS SELECT split_part(BIC8_PATH,';',1) s, split_part(BIC8_PATH,';',path_len) e, bool_or(TRANSACTION_TYPE_CODE='Covered') c FROM p WHERE path_len>=3 AND NOT has_gap GROUP BY 1,2")
con.execute("""CREATE TEMP TABLE t3 AS SELECT TRANSACTION_TYPE_CODE tt, TOTAL_DURATION d, split_part(BIC8_PATH,';',1) a, split_part(BIC8_PATH,';',2) x, split_part(BIC8_PATH,';',3) b
  FROM p WHERE path_len=3 AND NOT has_gap AND anom='NONE'""")
q("C6 3-bank all-fast routes: median duration by route label and number of Covered-type edges (A-X, X-B)", """SELECT tt, (coalesce(c1.c,false)::int + coalesce(c2.c,false)::int) covered_edges, count(*) n, round(median(d)) med_s, round(avg(d)) mean_s
  FROM t3 JOIN bk ba ON ba.b=a JOIN bk bx ON bx.b=x JOIN bk bb ON bb.b=t3.b LEFT JOIN cov c1 ON c1.s=a AND c1.e=x LEFT JOIN cov c2 ON c2.s=x AND c2.e=t3.b
  WHERE NOT ba.slow AND NOT bx.slow AND NOT bb.slow GROUP BY 1,2 ORDER BY 1,2""")

# ---------- C7 mule pool ----------
q("C7 scam payee accounts: count, business share, how many also receive normal payments", """WITH m AS (SELECT DISTINCT BENEFICIARY_ACCOUNT a, BENEFICIARY_TYPE t FROM p WHERE anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM')),
  nrm AS (SELECT DISTINCT BENEFICIARY_ACCOUNT a FROM p WHERE anom='NONE')
  SELECT count(*) accounts, round(100*avg((t='B')::int),2) pct_business, count(*) FILTER (a IN (SELECT a FROM nrm)) also_normal FROM m""")

# ---------- C8 currency: does a middle bank impose its currency as often as the receiving bank? ----------
con.execute("CREATE TEMP TABLE hc AS SELECT cc, mode(CURRENCY_CODE) ccy FROM (SELECT substr(split_part(BIC8_PATH,';',1),5,2) cc, CURRENCY_CODE FROM p WHERE path_len=2 AND NOT has_gap) GROUP BY 1")
q("C8 3-bank routes where first, middle and last bank have 3 different home currencies: whose currency is used?", """SELECT round(100*avg((CURRENCY_CODE=ha.ccy)::int),2) first_bank, round(100*avg((CURRENCY_CODE=hx.ccy)::int),2) middle_bank, round(100*avg((CURRENCY_CODE=hb.ccy)::int),2) last_bank, count(*) n
  FROM (SELECT CURRENCY_CODE, substr(split_part(BIC8_PATH,';',1),5,2) a, substr(split_part(BIC8_PATH,';',2),5,2) x, substr(split_part(BIC8_PATH,';',3),5,2) b FROM p WHERE path_len=3 AND NOT has_gap) t
  JOIN hc ha ON ha.cc=a JOIN hc hx ON hx.cc=x JOIN hc hb ON hb.cc=b WHERE ha.ccy<>hx.ccy AND hx.ccy<>hb.ccy AND ha.ccy<>hb.ccy""")
