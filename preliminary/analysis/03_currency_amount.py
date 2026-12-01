"""Stage 2b: currency choice, FX conversions, amount drivers, per-bank effects."""
from _db import q, con
# Home currency per country = most common currency among payments ordered from that country
con.execute("""CREATE TEMP TABLE home AS SELECT o_cc cc, arg_max(CURRENCY_CODE, n) home_ccy, max(n)*1.0/sum(n) share FROM
  (SELECT o_cc, CURRENCY_CODE, count(*) n FROM p GROUP BY 1,2) GROUP BY 1""")
q("Home-currency purity per ordering country (lowest 25)", "SELECT cc, home_ccy, round(share,3) share FROM home ORDER BY share LIMIT 25", 25)
q("Home-currency purity per ordering country (top 15 by volume)", "SELECT h.cc, home_ccy, round(share,3) share FROM home h JOIN (SELECT o_cc, count(*) n FROM p GROUP BY 1) v ON v.o_cc=h.cc ORDER BY n DESC LIMIT 15", 15)
con.execute("""CREATE TEMP TABLE pc AS SELECT p.*, ho.home_ccy o_home, hb.home_ccy b_home FROM p
  LEFT JOIN home ho ON ho.cc=p.o_cc LEFT JOIN home hb ON hb.cc=p.b_cc""")
q("Payment currency = sender home / receiver home / neither", """SELECT CURRENCY_CODE=o_home is_o_home, CURRENCY_CODE=b_home is_b_home, count(*) n, round(100.0*count(*)/sum(count(*)) over(),2) pct FROM pc GROUP BY 1,2 ORDER BY 3 DESC""")
q("Currency choice by party pair", """SELECT ORDERING_TYPE||'->'||BENEFICIARY_TYPE pr, round(avg((CURRENCY_CODE=o_home)::int),3) sender_home, round(avg((CURRENCY_CODE=b_home AND CURRENCY_CODE<>o_home)::int),3) recv_home,
  round(avg((CURRENCY_CODE NOT IN (o_home,b_home))::int),3) third FROM pc GROUP BY 1""")
q("Third-currency payments: which currency", "SELECT CURRENCY_CODE, count(*) n FROM pc WHERE CURRENCY_CODE NOT IN (o_home,b_home) GROUP BY 1 ORDER BY 2 DESC", 10)
q("2-party: conversions vs (ccy!=sender home) + (ccy!=receiver home)", """SELECT (CURRENCY_CODE<>o_home)::int + (CURRENCY_CODE<>b_home)::int mismatches, CURRENCY_CONVERSION_COUNT c, count(*) n FROM pc WHERE PARTICIPANT_COUNT=2 AND NOT has_gap GROUP BY 1,2 ORDER BY 1,2""")
q("2-party: conversions vs home currencies differ", """SELECT o_home<>b_home homes_differ, CURRENCY_CONVERSION_COUNT c, count(*) n FROM pc WHERE PARTICIPANT_COUNT=2 AND NOT has_gap GROUP BY 1,2 ORDER BY 1,2""")
con.execute("""CREATE TEMP TABLE hops AS
WITH s AS (SELECT EPOCH_SECONDS*1000+hash(BIC8_PATH)%1000 rid, CURRENCY_CODE ccy, CURRENCY_CONVERSION_COUNT c, PARTICIPANT_COUNT pcnt, string_split(BIC8_PATH,';') arr FROM p WHERE NOT has_gap USING SAMPLE 300000 ROWS),
u AS (SELECT rid, ccy, c, pcnt, unnest(arr) bic, generate_subscripts(arr,1) i FROM s)
SELECT u.*, h.home_ccy FROM u LEFT JOIN home h ON h.cc=substr(bic,5,2)""")
q("Continuous paths: conversions vs # adjacent home-currency changes", """WITH x AS (SELECT rid, any_value(c) c,
  sum(CASE WHEN prev IS NOT NULL AND prev<>home_ccy THEN 1 ELSE 0 END) changes FROM (SELECT *, lag(home_ccy) OVER (PARTITION BY rid ORDER BY i) prev FROM hops) GROUP BY rid)
  SELECT changes, c, count(*) n FROM x GROUP BY 1,2 ORDER BY 1,2""", 60)
q("Amount by sender country (top 20 by median, min 20k rows)", "SELECT o_cc, count(*) n, round(median(USD_AMOUNT)) med FROM p GROUP BY 1 HAVING count(*)>20000 ORDER BY med DESC", 20)
q("Amount by sender country (bottom 10)", "SELECT o_cc, count(*) n, round(median(USD_AMOUNT)) med FROM p GROUP BY 1 HAVING count(*)>20000 ORDER BY med", 10)
q("Spread of median amount: sender vs receiver country", """SELECT 'sender' AS side, round(stddev(ln(med)),3) sd_log_median FROM (SELECT o_cc, median(USD_AMOUNT) med FROM p GROUP BY 1 HAVING count(*)>20000)
  UNION ALL SELECT 'receiver', round(stddev(ln(med)),3) FROM (SELECT b_cc, median(USD_AMOUNT) med FROM p GROUP BY 1 HAVING count(*)>20000)""")
q("Median amount: party pair x sender country", """SELECT o_cc, round(median(USD_AMOUNT) FILTER (ORDERING_TYPE='B' AND BENEFICIARY_TYPE='B')) BB, round(median(USD_AMOUNT) FILTER (ORDERING_TYPE='B' AND BENEFICIARY_TYPE='C')) BC,
  round(median(USD_AMOUNT) FILTER (ORDERING_TYPE='C' AND BENEFICIARY_TYPE='B')) CB, round(median(USD_AMOUNT) FILTER (ORDERING_TYPE='C' AND BENEFICIARY_TYPE='C')) CC FROM p WHERE o_cc IN ('US','CH','CN','UA','LU','GB') GROUP BY 1""")
q("log10 amount histogram by party pair (normal rows)", """SELECT floor(log10(USD_AMOUNT)) b, count(*) FILTER (ORDERING_TYPE='B' AND BENEFICIARY_TYPE='B') BB, count(*) FILTER (ORDERING_TYPE='B' AND BENEFICIARY_TYPE='C') BC,
  count(*) FILTER (ORDERING_TYPE='C' AND BENEFICIARY_TYPE='B') CB, count(*) FILTER (ORDERING_TYPE='C' AND BENEFICIARY_TYPE='C') CC FROM p WHERE anom='NONE' GROUP BY 1 ORDER BY 1""")
q("Most frequent exact USD amounts", "SELECT USD_AMOUNT, CURRENCY_CODE, count(*) n FROM p GROUP BY 1,2 ORDER BY 3 DESC", 25)
q("Round share in USD by payment currency", "SELECT CURRENCY_CODE, round(avg((USD_AMOUNT % 100=0)::int),4) r100, round(avg((USD_AMOUNT%1=0)::int),4) whole, count(*) n FROM p GROUP BY 1 ORDER BY n DESC", 12)
q("Amount: payment in sender home currency vs foreign", "SELECT CURRENCY_CODE=o_home home, round(median(USD_AMOUNT)) med, count(*) n FROM pc GROUP BY 1")
q("Within-sender-account spread of log amount vs overall", """SELECT round(stddev(ln(USD_AMOUNT)),3) overall, (SELECT round(avg(s),3) FROM (SELECT stddev(ln(USD_AMOUNT)) s FROM p WHERE anom='NONE' GROUP BY ORDERING_ACCOUNT HAVING count(*)>=20)) within_acct FROM p WHERE anom='NONE'""")
q("Distinct currencies per sender account (>=20 payments)", """SELECT k ccys, count(*) accts FROM (SELECT ORDERING_ACCOUNT, count(DISTINCT CURRENCY_CODE) k FROM p GROUP BY 1 HAVING count(*)>=20) GROUP BY 1 ORDER BY 1""", 12)
q("Distinct sender BICs per sender account (>=20 payments)", """SELECT k bics, count(*) accts FROM (SELECT ORDERING_ACCOUNT, count(DISTINCT ORDERING_BIC8) k FROM p GROUP BY 1 HAVING count(*)>=20) GROUP BY 1 ORDER BY 1""", 12)
q("Distinct beneficiaries per sender account (>=20 payments)", """SELECT quantile_cont(k,[0.1,0.5,0.9]) q, avg(k*1.0/n) uniq_ratio FROM (SELECT ORDERING_ACCOUNT, count(DISTINCT BENEFICIARY_ACCOUNT) k, count(*) n FROM p GROUP BY 1 HAVING count(*)>=20)""")
q("Ordering type constant per account?", "SELECT k, count(*) FROM (SELECT ORDERING_ACCOUNT, count(DISTINCT ORDERING_TYPE) k FROM p GROUP BY 1) GROUP BY 1")
q("Activity per account by type", "SELECT ORDERING_TYPE, count(DISTINCT ORDERING_ACCOUNT) accts, count(*) n, round(count(*)*1.0/count(DISTINCT ORDERING_ACCOUNT),1) per_acct FROM p GROUP BY 1")
q("2-party slow share spread across beneficiary BICs (>=2000 rows)", """SELECT round(min(s),3) mn, round(quantile_cont(s,0.25),3) q1, round(median(s),3) med, round(quantile_cont(s,0.75),3) q3, round(max(s),3) mx, count(*) banks FROM
  (SELECT BENEFICIARY_BIC8, avg((TOTAL_DURATION>200)::int) s FROM p WHERE PARTICIPANT_COUNT=2 GROUP BY 1 HAVING count(*)>=2000)""")
q("2-party slow share spread across ordering BICs (>=2000 rows)", """SELECT round(min(s),3) mn, round(quantile_cont(s,0.25),3) q1, round(median(s),3) med, round(quantile_cont(s,0.75),3) q3, round(max(s),3) mx, count(*) banks FROM
  (SELECT ORDERING_BIC8, avg((TOTAL_DURATION>200)::int) s FROM p WHERE PARTICIPANT_COUNT=2 GROUP BY 1 HAVING count(*)>=2000)""")
q("2-party slow share by beneficiary country", """SELECT b_cc, round(avg((TOTAL_DURATION>200)::int),3) slow, round(median(TOTAL_DURATION)) med, count(*) n FROM p WHERE PARTICIPANT_COUNT=2 GROUP BY 1 HAVING count(*)>20000 ORDER BY slow DESC""", 40)
q("Ordering BIC != path first hop vs last-hop mismatch", """SELECT split_part(BIC8_PATH,';',1)<>ORDERING_BIC8 first_mis, split_part(BIC8_PATH,';',path_len)<>BENEFICIARY_BIC8 last_mis, count(*) n FROM p GROUP BY 1,2""")
q("Mismatch rows: path first hop in same country as ordering BIC?", """SELECT avg((substr(split_part(BIC8_PATH,';',1),5,2)=o_cc)::int) same_cc FROM p WHERE split_part(BIC8_PATH,';',1)<>ORDERING_BIC8""")
