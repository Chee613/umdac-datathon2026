"""Deep dive 3: turn the leads from 07/08 into exact, testable rules."""
from _db import q, con
con.execute("""CREATE TEMP TABLE c AS SELECT ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, BIC8_PATH path, PARTICIPANT_COUNT pc, TRANSACTION_TYPE_CODE tt,
  TOTAL_DURATION d, EPOCH_SECONDS t, USD_AMOUNT amt, CURRENCY_CODE ccy, anom, o_cc, b_cc
  FROM p WHERE NOT has_gap AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',path_len)=BENEFICIARY_BIC8""")

# ---------- A. Bank speed model ----------
con.execute("""CREATE TEMP TABLE bk AS SELECT b, quantile_cont(d,0.05) q05, median(d) md, count(*) n FROM
  (SELECT ob b, d FROM c WHERE pc=2 UNION ALL SELECT bb, d FROM c WHERE pc=2) GROUP BY 1 HAVING count(*)>=50""")
q("Banks: fastest-5% duration of their direct payments (log2 bins)", "SELECT floor(log2(q05)) bin, count(*) banks, sum(n) pays FROM bk GROUP BY 1 ORDER BY 1", 16)
con.execute("CREATE TEMP TABLE slowb AS SELECT b, (q05>150) slow, n FROM bk")
q("Share of banks that are slow / share of volume", "SELECT round(avg(slow::int),3) slow_banks, round(sum(n) FILTER (slow)*1.0/sum(n),3) slow_volume, count(*) banks FROM slowb")
q("Slow-bank share by bank size decile", "SELECT dec, round(avg(slow::int),3) slow, count(*) banks FROM (SELECT slow, ntile(10) OVER (ORDER BY n) dec FROM slowb) GROUP BY 1 ORDER BY 1")
con.execute("""CREATE TEMP TABLE hops AS WITH s AS (SELECT t*1000+hash(path)%1000 rid, pc, tt, d, anom, string_split(path,';') arr FROM c USING SAMPLE 1500000 ROWS),
  u AS (SELECT rid, pc, tt, d, anom, unnest(arr) b FROM s)
  SELECT rid, any_value(pc) pc, any_value(tt) tt, any_value(d) d, any_value(anom) anom, sum(slow::int) nslow, count(*) known FROM u JOIN slowb USING(b) GROUP BY rid""")
q("RULE TEST: payment is slow (>200s) vs number of slow banks on its route", """SELECT pc, nslow, count(*) n, round(avg((d>200)::int),4) slow_share, round(median(d)) med, round(quantile_cont(d,0.05)) p05, round(quantile_cont(d,0.95)) p95
  FROM hops WHERE known=pc AND pc<=5 GROUP BY 1,2 ORDER BY 1,2""", 40)
q("Accuracy of 'slow iff at least one slow bank' (2-4 bank routes)", "SELECT pc, round(avg(((d>200)=(nslow>0))::int),4) acc, count(*) n FROM hops WHERE known=pc AND pc<=4 GROUP BY 1 ORDER BY 1")
q("All-fast routes: median seconds per bank", "SELECT pc, round(median(d)) med, round(median(d)/pc,1) per_bank, round(median(d)/(pc-1),1) per_link FROM hops WHERE known=pc AND nslow=0 AND pc<=7 GROUP BY 1 ORDER BY 1")
q("Scams vs normal with the bank-speed control (same number of slow banks)", """SELECT anom, nslow>0 has_slow, count(*) n, round(median(d)) med FROM hops WHERE known=pc GROUP BY 1,2 ORDER BY 1,2""", 20)
q("Do scams use slow banks more often?", "SELECT anom, round(avg((nslow>0)::int),3) share_with_slow_bank, count(*) n FROM hops WHERE known=pc GROUP BY 1 ORDER BY 1")

# ---------- B. Cover rule ----------
con.execute("CREATE TEMP TABLE nd AS SELECT ob, bb, o_cc, b_cc, avg((tt='Covered')::int) s, count(*) n FROM c WHERE pc>=3 GROUP BY ALL HAVING count(*)>=8")
q("Pair-level covered share among non-direct payments (pairs >=8)", "SELECT CASE WHEN s=0 THEN '0' WHEN s=1 THEN '1' ELSE 'mixed' END k, count(*) pairs, sum(n) pays FROM nd GROUP BY 1")
q("Country-pair level: covered share histogram (corridors >=300 non-direct)", "SELECT floor(s*10)/10 bin, count(*) corridors FROM (SELECT sum(s*n)/sum(n) s FROM nd GROUP BY o_cc,b_cc HAVING sum(n)>=300) GROUP BY 1 ORDER BY 1", 12)
q("Sender bank: share of its pairs that are cover pairs (banks with >=15 pairs)", "SELECT floor(f*10)/10 bin, count(*) banks FROM (SELECT avg(s) f FROM nd GROUP BY ob HAVING count(*)>=15) GROUP BY 1 ORDER BY 1", 12)
q("Receiver bank: share of its pairs that are cover pairs (banks with >=15 pairs)", "SELECT floor(f*10)/10 bin, count(*) banks FROM (SELECT avg(s) f FROM nd GROUP BY bb HAVING count(*)>=15) GROUP BY 1 ORDER BY 1", 12)
q("Cover pair vs same country / sender-bank slow / receiver-bank slow", """SELECT 'same country' k, round(avg(s) FILTER (o_cc=b_cc),3) yes, round(avg(s) FILTER (o_cc<>b_cc),3) no FROM nd
  UNION ALL SELECT 'sender bank slow', round(avg(s) FILTER (so.slow),3), round(avg(s) FILTER (NOT so.slow),3) FROM nd JOIN slowb so ON so.b=ob
  UNION ALL SELECT 'receiver bank slow', round(avg(s) FILTER (sb.slow),3), round(avg(s) FILTER (NOT sb.slow),3) FROM nd JOIN slowb sb ON sb.b=bb""")
q("Cover pair share by sender-bank size decile x receiver-bank size decile (corners)", """WITH sz AS (SELECT b, ntile(5) OVER (ORDER BY n) qn FROM bk)
  SELECT so.qn sender_size, sb.qn recv_size, round(avg(s),3) cover, count(*) pairs FROM nd JOIN sz so ON so.b=ob JOIN sz sb ON sb.b=bb GROUP BY 1,2 ORDER BY 1,2""", 25)
q("Is the reverse pair (B->A) also a cover pair?", "SELECT a.s fwd, round(avg(r.s),3) reverse_cover, count(*) n FROM nd a JOIN nd r ON r.ob=a.bb AND r.bb=a.ob WHERE a.s IN (0,1) GROUP BY 1")
q("Top sender banks by cover share (>=40 pairs)", "SELECT ob, round(avg(s),3) cover_pairs, count(*) pairs, sum(n) pays FROM nd GROUP BY 1 HAVING count(*)>=40 ORDER BY 2 DESC", 8)

# ---------- C. Hidden FX rates ----------
con.execute("""CREATE TEMP TABLE fx AS SELECT ccy, dt, mode(r) rate, count(*) n FROM (SELECT CURRENCY_CODE ccy, CAST(ts AS DATE) dt, round(USD_AMOUNT/1000,4) r FROM p
  WHERE CURRENCY_CODE IN ('EUR','GBP','CHF') AND USD_AMOUNT BETWEEN 1000 AND 1400) GROUP BY 1,2""")
q("Recovered daily USD rate per 1 EUR (every 5th day)", "SELECT dt, rate, n FROM fx WHERE ccy='EUR' AND day(dt)%5=0 ORDER BY 1", 25)
q("Rate range and day-to-day change", """SELECT ccy, min(rate) mn, max(rate) mx, count(DISTINCT rate) distinct_rates, round(stddev(chg),4) sd_daily_change FROM (SELECT ccy, rate, rate/lag(rate) OVER (PARTITION BY ccy ORDER BY dt)-1 chg FROM fx) GROUP BY 1""")
q("Within one day (2023-06-20, EUR): top amounts in the 1000-EUR zone, by 6-hour block", "SELECT hour(ts)//6 blk, mode(USD_AMOUNT) top_amt, count(*) FILTER (USD_AMOUNT=1149) n FROM p WHERE CURRENCY_CODE='EUR' AND CAST(ts AS DATE)=DATE '2023-06-20' AND USD_AMOUNT BETWEEN 1000 AND 1400 GROUP BY 1 ORDER BY 1")
q("After dividing by the day's rate: share of EUR/GBP/CHF payments that are whole numbers in their own currency", """SELECT x.ccy, round(100*avg((abs(USD_AMOUNT/rate - round(USD_AMOUNT/rate)) < 0.006)::int),1) whole_local, round(100*avg((abs(USD_AMOUNT/rate/100 - round(USD_AMOUNT/rate/100)) < 0.00006)::int),1) k100_local, count(*) n
  FROM (SELECT CURRENCY_CODE ccy, CAST(ts AS DATE) dt, USD_AMOUNT FROM p WHERE CURRENCY_CODE IN ('EUR','GBP','CHF')) x JOIN fx USING(ccy,dt) GROUP BY 1""")

# ---------- D. Rounding rule in USD ----------
q("USD rows: number of significant digits (cents integer, trailing zeros stripped)", """SELECT sig, count(*) n, round(100.0*count(*)/sum(count(*)) over(),2) pct FROM
  (SELECT len(rtrim(CAST(CAST(round(USD_AMOUNT*100) AS BIGINT) AS VARCHAR),'0')) sig FROM p WHERE CURRENCY_CODE='USD' AND anom='NONE') GROUP BY 1 ORDER BY 1""", 12)
q("USD rows 1,000-9,999.99: significant digits", """SELECT sig, count(*) n, round(100.0*count(*)/sum(count(*)) over(),2) pct FROM
  (SELECT len(rtrim(CAST(CAST(round(USD_AMOUNT*100) AS BIGINT) AS VARCHAR),'0')) sig FROM p WHERE CURRENCY_CODE='USD' AND anom='NONE' AND USD_AMOUNT>=1000 AND USD_AMOUNT<10000) GROUP BY 1 ORDER BY 1""", 8)
q("USD rows 1,000-9,999.99 with 1 significant digit: leading digit", "SELECT CAST(USD_AMOUNT/1000 AS INT) lead, count(*) n FROM p WHERE CURRENCY_CODE='USD' AND anom='NONE' AND USD_AMOUNT>=1000 AND USD_AMOUNT<10000 AND USD_AMOUNT%1000=0 GROUP BY 1 ORDER BY 1")

# ---------- E. Weekly levels ----------
q("Weekly volume (Mon-Sun, UTC) and ratio to the busiest week", "SELECT date_trunc('week', ts)::DATE wk, count(*) n, round(count(*)*1.0/max(count(*)) over(),3) ratio FROM p WHERE ts>=TIMESTAMP '2023-05-01' AND ts<TIMESTAMP '2023-07-31' GROUP BY 1 ORDER BY 1", 14)
q("Are the weekly levels the same for every sender country? (ratio of two weeks: Jun 19 vs May 8)", """SELECT round(min(r),2) mn, round(median(r),2) med, round(max(r),2) mx, count(*) countries FROM (SELECT count(*) FILTER (date_trunc('week',ts)=TIMESTAMP '2023-06-19')*1.0/count(*) FILTER (date_trunc('week',ts)=TIMESTAMP '2023-05-08') r FROM p GROUP BY o_cc HAVING count(*)>50000)""")
q("Do individual accounts follow the weekly level? busy senders (>=300 payments): their Jun-19-week / May-8-week ratio", """SELECT quantile_cont(r,[0.1,0.25,0.5,0.75,0.9]) q, count(*) accts FROM (SELECT count(*) FILTER (date_trunc('week',ts)=TIMESTAMP '2023-06-19')*1.0/nullif(count(*) FILTER (date_trunc('week',ts)=TIMESTAMP '2023-05-08'),0) r FROM p GROUP BY ORDERING_ACCOUNT HAVING count(*)>=300)""")

# ---------- F. Clock offsets, southern hemisphere & half-hour countries ----------
con.execute("""CREATE TEMP TABLE hs AS SELECT o_cc, hour(ts) h, count(*)*1.0/sum(count(*)) over (PARTITION BY o_cc) s, sum(count(*)) over (PARTITION BY o_cc) n FROM p GROUP BY 1,2""")
q("UTC hour of the morning jump (largest hour-to-hour rise), selected countries", """SELECT o_cc, arg_max(h, jump) jump_utc_hour, any_value(n) n FROM (SELECT o_cc, h, n, s - lag(s) OVER (PARTITION BY o_cc ORDER BY h) jump FROM (SELECT * FROM hs UNION ALL SELECT o_cc, h-24, s, n FROM hs WHERE h=23))
  WHERE o_cc IN ('GB','US','DE','JP','CN','AE','AU','NZ','BR','AR','CL','PY','UY','ZA','IN','NP','IR','LK','MM','AF','MX','CA','RU','ID','PH','EG') GROUP BY 1 ORDER BY 3 DESC""", 30)
q("India: UTC hourly share % (half-hour time zone)", "SELECT h, round(100*s,1) pct FROM hs WHERE o_cc='IN' ORDER BY h", 24)
q("Minute-of-hour: is the daily shape hourly steps or smooth? (GB, share by 15-min block around the jump 06:00-08:59 UTC)", "SELECT hour(ts) h, minute(ts)//15 q15, count(*) n FROM p WHERE o_cc='GB' AND hour(ts) BETWEEN 6 AND 8 GROUP BY 1,2 ORDER BY 1,2", 12)
