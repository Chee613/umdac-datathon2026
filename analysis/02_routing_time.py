"""Stage 2a: routing, duration, conversions, time-of-day."""
from _db import q
q("Time range + months", "SELECT min(ts), max(ts), count(DISTINCT date_trunc('day',ts)) days FROM p")
q("By month", "SELECT strftime(ts,'%Y-%m') m, count(*) n FROM p GROUP BY 1 ORDER BY 1", 40)
q("Path first hop != ordering BIC: what does it look like", """SELECT TRANSACTION_TYPE_CODE, CONTINUITY_QFLAG, BIC8_PATH, ORDERING_BIC8, BENEFICIARY_BIC8 FROM p
  WHERE split_part(BIC8_PATH,';',1)<>ORDERING_BIC8 LIMIT 8""")
q("First/last hop mismatch vs gap position", """SELECT CONTINUITY_QFLAG q,
  avg((split_part(BIC8_PATH,';',1)='...')::int) starts_gap, avg((split_part(BIC8_PATH,';',path_len)='...')::int) ends_gap, count(*) n FROM p GROUP BY 1""")
q("Number of '...' tokens = path_len - participant_count?", """SELECT avg(((len(BIC8_PATH)-len(replace(BIC8_PATH,'...','')))/3 = path_len-PARTICIPANT_COUNT)::int) holds FROM p""")
q("Gap rate by txn type & participant count", "SELECT TRANSACTION_TYPE_CODE tt, PARTICIPANT_COUNT pc, round(avg(has_gap::int),4) gap_rate, count(*) n FROM p WHERE PARTICIPANT_COUNT<=8 GROUP BY 1,2 ORDER BY 1,2")
q("Indirect participant counts", "SELECT PARTICIPANT_COUNT pc, count(*) FROM p WHERE TRANSACTION_TYPE_CODE='Indirect' GROUP BY 1 ORDER BY 1")
q("Txn type share: domestic vs cross border, by amount band", """SELECT CASE WHEN USD_AMOUNT<1e3 THEN 'a<1k' WHEN USD_AMOUNT<1e4 THEN 'b1-10k' WHEN USD_AMOUNT<1e5 THEN 'c10-100k' WHEN USD_AMOUNT<1e6 THEN 'd100k-1m' ELSE 'e>1m' END band,
  round(avg((TRANSACTION_TYPE_CODE='Direct')::int),3) direct, round(avg((TRANSACTION_TYPE_CODE='Indirect')::int),3) indirect, round(avg((TRANSACTION_TYPE_CODE='Covered')::int),3) covered, round(avg(PARTICIPANT_COUNT),3) pc, count(*) n FROM p GROUP BY 1 ORDER BY 1""")
q("Txn type by party pair", """SELECT ORDERING_TYPE||'->'||BENEFICIARY_TYPE pr, round(avg((TRANSACTION_TYPE_CODE='Direct')::int),3) direct, round(avg((TRANSACTION_TYPE_CODE='Covered')::int),3) covered, round(avg(PARTICIPANT_COUNT),3) pc FROM p GROUP BY 1""")
q("Covered share by currency (top 15)", """SELECT CURRENCY_CODE, round(avg((TRANSACTION_TYPE_CODE='Covered')::int),3) covered, round(avg((TRANSACTION_TYPE_CODE='Direct')::int),3) direct, count(*) n FROM p GROUP BY 1 ORDER BY n DESC""", 15)
q("Conversions on 2-party direct: domestic vs cross-border", "SELECT (o_cc=b_cc) domestic, CURRENCY_CONVERSION_COUNT c, count(*) n FROM p WHERE PARTICIPANT_COUNT=2 AND NOT has_gap GROUP BY 1,2 ORDER BY 1,2")
q("Conversions on 2-party direct: currency = USD/EUR vs other", "SELECT CURRENCY_CODE IN ('USD','EUR') major, CURRENCY_CONVERSION_COUNT c, count(*) n FROM p WHERE PARTICIPANT_COUNT=2 AND NOT has_gap GROUP BY 1,2 ORDER BY 1,2")
q("Duration by conversion count (2-party, no gap)", "SELECT CURRENCY_CONVERSION_COUNT c, count(*) n, round(median(TOTAL_DURATION)) med, round(avg(TOTAL_DURATION)) mean, round(quantile_cont(TOTAL_DURATION,0.9)) p90 FROM p WHERE PARTICIPANT_COUNT=2 AND NOT has_gap GROUP BY 1 ORDER BY 1")
q("Duration histogram (2-party direct, log2 bins)", "SELECT floor(log2(TOTAL_DURATION)) b, count(*) n FROM p WHERE PARTICIPANT_COUNT=2 AND NOT has_gap GROUP BY 1 ORDER BY 1")
q("Duration vs gap", "SELECT TRANSACTION_TYPE_CODE tt, has_gap, round(median(TOTAL_DURATION)) med, round(avg(TOTAL_DURATION)) mean FROM p GROUP BY 1,2 ORDER BY 1,2")
q("Duration vs UTC hour (2-party)", "SELECT hour(ts) h, round(median(TOTAL_DURATION)) med, round(avg(TOTAL_DURATION)) mean, round(avg((TOTAL_DURATION>600)::int),3) slow_share FROM p WHERE PARTICIPANT_COUNT=2 GROUP BY 1 ORDER BY 1", 24)
q("Duration vs weekday (2-party)", "SELECT dayofweek(ts) d, round(median(TOTAL_DURATION)) med, round(avg((TOTAL_DURATION>600)::int),3) slow_share FROM p WHERE PARTICIPANT_COUNT=2 GROUP BY 1 ORDER BY 1")
q("Duration vs amount band (2-party)", """SELECT floor(log10(USD_AMOUNT)) b, round(median(TOTAL_DURATION)) med, round(avg((TOTAL_DURATION>600)::int),3) slow_share, count(*) n FROM p WHERE PARTICIPANT_COUNT=2 AND USD_AMOUNT>=1 GROUP BY 1 ORDER BY 1""")
q("Duration vs domestic (2-party)", "SELECT (o_cc=b_cc) dom, round(median(TOTAL_DURATION)) med, round(avg((TOTAL_DURATION>600)::int),3) slow FROM p WHERE PARTICIPANT_COUNT=2 GROUP BY 1")
for cc in ['US','GB','CN','JP','AU','DE','BR','AE']:
    q(f"UTC hour profile, ordering country {cc} (share %)", f"SELECT hour(ts) h, round(100.0*count(*)/sum(count(*)) over(),1) pct FROM p WHERE o_cc='{cc}' GROUP BY 1 ORDER BY 1", 24)
q("UTC hour profile by ordering type (share %)", """SELECT hour(ts) h, round(100.0*count(*) FILTER (ORDERING_TYPE='B')/sum(count(*) FILTER (ORDERING_TYPE='B')) over(),2) B,
  round(100.0*count(*) FILTER (ORDERING_TYPE='C')/sum(count(*) FILTER (ORDERING_TYPE='C')) over(),2) C FROM p GROUP BY 1 ORDER BY 1""", 24)
q("Weekday share by ordering type", """SELECT dayofweek(ts) d, round(100.0*count(*) FILTER (ORDERING_TYPE='B')/sum(count(*) FILTER (ORDERING_TYPE='B')) over(),2) B,
  round(100.0*count(*) FILTER (ORDERING_TYPE='C')/sum(count(*) FILTER (ORDERING_TYPE='C')) over(),2) C FROM p GROUP BY 1 ORDER BY 1""")
