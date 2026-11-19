"""v4: what is the $5.7M CEO cluster, and what exactly is the rounding rule?"""
from _db import q, con

# ---------- A. CEO cluster ----------
q("A1 CEO payments between $3M and $11M: currency mix", "SELECT CURRENCY_CODE, count(*) n, round(median(USD_AMOUNT)) med, round(min(USD_AMOUNT)) mn, round(max(USD_AMOUNT)) mx FROM p WHERE anom='CEO_SCAM' AND USD_AMOUNT BETWEEN 3e6 AND 11e6 GROUP BY 1 ORDER BY 2 DESC", 20)
q("A2 CEO payments outside the cluster: currency mix (top)", "SELECT CURRENCY_CODE, count(*) n FROM p WHERE anom='CEO_SCAM' AND NOT (USD_AMOUNT BETWEEN 3e6 AND 11e6) GROUP BY 1 ORDER BY 2 DESC", 8)
# daily rates from the 1,000 / 10,000 / 100,000-unit spikes for EUR, GBP, CHF (precise from the 100,000 spike)
con.execute("""CREATE TEMP TABLE fx AS SELECT c, dt, mode(r) rate FROM (SELECT CURRENCY_CODE c, CAST(ts AS DATE) dt, round(USD_AMOUNT/100000, 7) r FROM p
  WHERE (CURRENCY_CODE='EUR' AND USD_AMOUNT BETWEEN 105000 AND 126000) OR (CURRENCY_CODE='GBP' AND USD_AMOUNT BETWEEN 115000 AND 142000) OR (CURRENCY_CODE='CHF' AND USD_AMOUNT BETWEEN 115000 AND 138000)) GROUP BY 1,2""")
q("A3 cluster payments in EUR/GBP/CHF: amount in own currency = USD / day's rate", """SELECT CURRENCY_CODE, CAST(ts AS DATE) dt, round(USD_AMOUNT) usd, rate, round(USD_AMOUNT/rate) own_ccy FROM p JOIN fx ON fx.c=CURRENCY_CODE AND fx.dt=CAST(ts AS DATE)
  WHERE anom='CEO_SCAM' AND USD_AMOUNT BETWEEN 3e6 AND 11e6 ORDER BY 1, 2""", 40)
q("A4 USD cluster payments: exact values", "SELECT USD_AMOUNT, CAST(ts AS DATE) dt FROM p WHERE anom='CEO_SCAM' AND USD_AMOUNT BETWEEN 3e6 AND 11e6 AND CURRENCY_CODE='USD' ORDER BY 1", 40)
q("A5 cluster: log-amount spread by currency group", """SELECT CURRENCY_CODE IN ('USD') is_usd, count(*) n, round(stddev(ln(USD_AMOUNT)),3) sd_ln, round(exp(avg(ln(USD_AMOUNT)))) geo_mean FROM p WHERE anom='CEO_SCAM' AND USD_AMOUNT BETWEEN 3e6 AND 11e6 GROUP BY 1""")
q("A6 cluster vs rest: sender country, payee type, route, week", """SELECT USD_AMOUNT BETWEEN 3e6 AND 11e6 cluster, count(*) n, round(avg((BENEFICIARY_TYPE='C')::int),3) payee_consumer, round(avg(PARTICIPANT_COUNT),2) banks,
  round(avg((o_cc IN ('US','GB','DE','CH','FR'))::int),3) big5_sender FROM p WHERE anom='CEO_SCAM' GROUP BY 1""")

# ---------- B. Rounding rule (USD payments need no FX step) ----------
con.execute("""CREATE TEMP TABLE u AS SELECT USD_AMOUNT a, CAST(round(USD_AMOUNT*100) AS BIGINT) cents, floor(log10(USD_AMOUNT)) mag FROM p WHERE CURRENCY_CODE='USD' AND anom='NONE' AND USD_AMOUNT>=1""")
con.execute("""CREATE TEMP TABLE u2 AS SELECT *, len(CAST(cents AS VARCHAR)) - len(rtrim(CAST(cents AS VARCHAR),'0')) tz, len(rtrim(CAST(cents AS VARCHAR),'0')) sig FROM u""")
q("B1 USD amounts: how many trailing zeros in cents, by magnitude band (share %)", """SELECT mag, count(*) n, round(100*avg((tz=0)::int),1) tz0, round(100*avg((tz=1)::int),1) tz1, round(100*avg((tz>=2)::int),1) whole_dollar,
  round(100*avg((sig=1)::int),1) one_sig, round(100*avg((sig=2)::int),1) two_sig, round(100*avg((sig=3)::int),1) three_sig FROM u2 GROUP BY 1 ORDER BY 1""", 12)
q("B2 whole-dollar amounts: rounded to how many dollar digits from the right (0=only whole, 1=tens, ...), relative to magnitude", """SELECT mag, round(100*avg((tz-2 = mag)::int),1) to_lead_digit, round(100*avg((tz-2 = mag-1)::int),1) to_two_digits, round(100*avg((tz-2 = mag-2)::int),1) to_three_digits,
  round(100*avg((tz-2 < mag-2)::int),1) finer FROM u2 WHERE tz>=2 GROUP BY 1 ORDER BY 1""", 12)
q("B3 most common mantissas among whole-dollar amounts with at most 3 significant digits (all magnitudes)", """SELECT round(a/power(10, mag),2) mantissa, count(*) n, round(100.0*count(*)/sum(count(*)) OVER (),2) pct FROM u2 WHERE tz>=2 AND sig<=3 GROUP BY 1 ORDER BY 2 DESC""", 30)
q("B4 amounts with exactly 2 significant digits: second digit distribution", "SELECT CAST(substr(CAST(cents AS VARCHAR),2,1) AS INT) d2, count(*) n FROM u2 WHERE sig=2 GROUP BY 1 ORDER BY 1")
q("B5 amounts with exactly 1 significant digit: leading digit vs Benford", """SELECT CAST(left(CAST(cents AS VARCHAR),1) AS INT) d, count(*) n, round(100.0*count(*)/sum(count(*)) OVER (),1) pct, round(100*log10(1+1.0/CAST(left(CAST(cents AS VARCHAR),1) AS INT)),1) benford FROM u2 WHERE sig=1 GROUP BY 1 ORDER BY 1""")
q("B6 1-significant-digit amounts: is the leading digit what plain rounding of the true amount would give? (compare with unrounded amounts' leading digit)", """SELECT d, round(100.0*rounded/sum(rounded) OVER (),1) pct_among_rounded, round(100.0*raw/sum(raw) OVER (),1) pct_among_raw_rounded_to_1sig FROM
  (SELECT d, count(*) FILTER (sig=1) rounded, count(*) FILTER (tz=0) raw FROM (SELECT sig, tz, CASE WHEN sig=1 THEN CAST(left(CAST(cents AS VARCHAR),1) AS INT) ELSE CAST(round(a/power(10,mag)) AS INT) END d FROM u2) GROUP BY 1) WHERE d BETWEEN 1 AND 9 ORDER BY 1""")
q("B7 share of USD payments that are 'round' (whole dollars) by party pair and by sender type", "SELECT ORDERING_TYPE||'->'||BENEFICIARY_TYPE pr, round(100*avg((USD_AMOUNT%1=0)::int),2) whole FROM p WHERE CURRENCY_CODE='USD' AND anom='NONE' GROUP BY 1")
q("B8 round share by anomaly type (USD payments)", "SELECT anom, count(*) n, round(100*avg((USD_AMOUNT%1=0)::int),1) whole, round(100*avg((USD_AMOUNT%100=0)::int),1) k100 FROM p WHERE CURRENCY_CODE='USD' GROUP BY 1 ORDER BY 1")
