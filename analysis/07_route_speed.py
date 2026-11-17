"""Deep dive 1: is the route a property of the bank pair? Is speed a property of the bank?"""
from _db import q, con

# Clean rows: continuous path whose ends match the stated banks
con.execute("""CREATE TEMP TABLE c AS SELECT ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, BIC8_PATH path, PARTICIPANT_COUNT pc, TRANSACTION_TYPE_CODE tt,
  TOTAL_DURATION d, EPOCH_SECONDS t, USD_AMOUNT amt, CURRENCY_CODE ccy, anom, o_cc, b_cc
  FROM p WHERE NOT has_gap AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',path_len)=BENEFICIARY_BIC8""")
q("Clean rows", "SELECT count(*) n, count(DISTINCT (ob,bb)) pairs FROM c")

# --- A. Route determinism per bank pair ---
q("Distinct routes per (sender bank, receiver bank) pair, pairs with >=10 payments", """SELECT k routes, count(*) pairs, sum(n) payments FROM
  (SELECT ob, bb, count(DISTINCT path) k, count(*) n FROM c GROUP BY 1,2 HAVING count(*)>=10) GROUP BY 1 ORDER BY 1""", 15)
q("Distinct participant counts per pair (>=10 payments)", """SELECT k, count(*) pairs FROM (SELECT ob, bb, count(DISTINCT pc) k FROM c GROUP BY 1,2 HAVING count(*)>=10) GROUP BY 1 ORDER BY 1""")
q("Distinct txn types per pair (>=10 payments)", """SELECT k, count(*) pairs FROM (SELECT ob, bb, count(DISTINCT tt) k FROM c GROUP BY 1,2 HAVING count(*)>=10) GROUP BY 1 ORDER BY 1""")
q("Top pair example: its routes", """WITH top AS (SELECT ob, bb FROM c GROUP BY 1,2 ORDER BY count(*) DESC LIMIT 1)
  SELECT path, tt, count(*) n FROM c JOIN top USING(ob,bb) GROUP BY 1,2 ORDER BY 3 DESC""", 12)
q("Share of each pair's payments on its most common route (pairs >=20)", """SELECT quantile_cont(s,[0.05,0.25,0.5,0.75,0.95]) q FROM (SELECT max(n)*1.0/sum(n) s FROM (SELECT ob,bb,path,count(*) n FROM c GROUP BY 1,2,3) GROUP BY ob,bb HAVING sum(n)>=20)""")
q("Within a pair: Direct share distribution (pairs >=30)", """SELECT round(s,1) direct_share, count(*) pairs FROM (SELECT avg((tt='Direct')::int) s FROM c GROUP BY ob,bb HAVING count(*)>=30) GROUP BY 1 ORDER BY 1""", 12)
q("Same sender account -> same beneficiary account, repeated: distinct routes", """SELECT k, count(*) FROM (SELECT count(DISTINCT BIC8_PATH) k FROM p WHERE NOT has_gap GROUP BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT HAVING count(*)>=5) GROUP BY 1 ORDER BY 1""", 10)

# --- B. Who are the intermediaries? ---
con.execute("""CREATE TEMP TABLE mids AS SELECT ob, bb, o_cc, b_cc, ccy, tt, split_part(path,';',2) mid FROM c WHERE pc=3""")
q("3-bank routes: distinct middle banks used per sender bank (>=200 payments)", "SELECT quantile_cont(k,[0.1,0.5,0.9]) q, avg(top) avg_top_share FROM (SELECT ob, count(DISTINCT mid) k, max(n)*1.0/sum(n) top FROM (SELECT ob, mid, count(*) n FROM mids GROUP BY 1,2) GROUP BY 1 HAVING sum(n)>=200)")
q("Middle bank is in sender country / receiver country / neither", "SELECT tt, round(avg((substr(mid,5,2)=o_cc)::int),3) mid_in_sender_cc, round(avg((substr(mid,5,2)=b_cc)::int),3) mid_in_recv_cc, count(*) n FROM mids GROUP BY 1")
q("Top middle banks", "SELECT mid, count(*) n, round(100.0*count(*)/sum(count(*)) over(),2) pct FROM mids GROUP BY 1 ORDER BY 2 DESC", 10)
q("Is a middle bank's popularity just its popularity as an end bank?", """WITH m AS (SELECT mid b, count(*) nm FROM mids GROUP BY 1), e AS (SELECT ob b, count(*) ne FROM c GROUP BY 1)
  SELECT round(corr(ln(nm), ln(ne)),3) corr_log, count(*) banks FROM m JOIN e USING(b)""")
q("Banks used ONLY as middle banks (never sender/receiver)", "SELECT count(*) FROM (SELECT DISTINCT mid FROM mids) m WHERE mid NOT IN (SELECT ob FROM c) AND mid NOT IN (SELECT bb FROM c)")

# --- C. Bank speed classes ---
con.execute("CREATE TEMP TABLE d2 AS SELECT * FROM c WHERE pc=2")
con.execute("""CREATE TEMP TABLE os AS SELECT ob b, avg((d>200)::int) s, count(*) n, median(d) md FROM d2 GROUP BY 1 HAVING count(*)>=300""")
con.execute("""CREATE TEMP TABLE bs AS SELECT bb b, avg((d>200)::int) s, count(*) n, median(d) md FROM d2 GROUP BY 1 HAVING count(*)>=300""")
q("Sender banks: histogram of their slow share (direct payments, >=300 each)", "SELECT floor(s*10)/10 bin, count(*) banks FROM os GROUP BY 1 ORDER BY 1", 12)
q("Receiver banks: histogram of their slow share", "SELECT floor(s*10)/10 bin, count(*) banks FROM bs GROUP BY 1 ORDER BY 1", 12)
q("Same bank: slow share as sender vs as receiver (correlation)", "SELECT round(corr(os.s, bs.s),3) r, count(*) banks FROM os JOIN bs USING(b)")
con.execute("""CREATE TEMP TABLE cls AS SELECT b, CASE WHEN s>0.6 THEN 'slow' WHEN s<0.35 THEN 'fast' ELSE 'mid' END k FROM os""")
con.execute("""CREATE TEMP TABLE clb AS SELECT b, CASE WHEN s>0.6 THEN 'slow' WHEN s<0.35 THEN 'fast' ELSE 'mid' END k FROM bs""")
q("Direct payments: slow share by (sender-bank class, receiver-bank class)", """SELECT o.k sender_cls, r.k recv_cls, count(*) n, round(avg((d>200)::int),3) slow, round(median(d)) med FROM d2 JOIN cls o ON o.b=ob JOIN clb r ON r.b=bb GROUP BY 1,2 ORDER BY 1,2""")
q("Slow share by PAIR (pairs >=50): histogram", "SELECT floor(s*10)/10 bin, count(*) pairs, sum(n) pays FROM (SELECT avg((d>200)::int) s, count(*) n FROM d2 GROUP BY ob,bb HAVING count(*)>=50) GROUP BY 1 ORDER BY 1", 12)
q("Within fast pairs / slow pairs: duration quantiles", """SELECT cls, quantile_cont(d,[0.01,0.1,0.5,0.9,0.99]) q, count(*) n FROM (SELECT d, CASE WHEN s>0.9 THEN 'slow pair' WHEN s<0.1 THEN 'fast pair' ELSE 'mixed pair' END cls
  FROM d2 JOIN (SELECT ob,bb, avg((d>200)::int) s FROM d2 GROUP BY 1,2 HAVING count(*)>=50) USING(ob,bb)) GROUP BY 1""")
q("Mixed pairs: does slow depend on amount / hour / currency?", """WITH mp AS (SELECT ob,bb FROM d2 GROUP BY 1,2 HAVING count(*)>=200 AND avg((d>200)::int) BETWEEN 0.3 AND 0.7)
  SELECT 'amount>10k' k, round(avg((d>200)::int) FILTER (amt>10000),3) yes, round(avg((d>200)::int) FILTER (amt<=10000),3) no FROM d2 JOIN mp USING(ob,bb)
  UNION ALL SELECT 'weekend', round(avg((d>200)::int) FILTER (dayofweek(make_timestamp(t*1000000)) IN (0,6)),3), round(avg((d>200)::int) FILTER (dayofweek(make_timestamp(t*1000000)) NOT IN (0,6)),3) FROM d2 JOIN mp USING(ob,bb)
  UNION ALL SELECT 'ccy=USD', round(avg((d>200)::int) FILTER (ccy='USD'),3), round(avg((d>200)::int) FILTER (ccy<>'USD'),3) FROM d2 JOIN mp USING(ob,bb)""")
q("Slow share by sender country (direct): is it country or bank?", """SELECT o_cc, count(DISTINCT ob) banks, round(avg((d>200)::int),3) slow, round(min(s),2) min_bank, round(max(s),2) max_bank FROM d2 JOIN os ON os.b=ob GROUP BY 1 HAVING count(*)>50000 ORDER BY slow DESC""", 25)
q("Variance of bank slow share explained by country", """SELECT round(1 - avg(pow(s-cm,2))/var_pop(s),3) r2_sender FROM (SELECT s, avg(s) OVER (PARTITION BY substr(b,5,2)) cm FROM os)""")
q("Receiver banks: variance explained by country", """SELECT round(1 - avg(pow(s-cm,2))/var_pop(s),3) r2_recv FROM (SELECT s, avg(s) OVER (PARTITION BY substr(b,5,2)) cm FROM bs)""")

# --- D. Per-hop additivity on 3-bank routes ---
q("3-bank continuous routes: duration quantiles by tt", "SELECT tt, quantile_cont(d,[0.1,0.25,0.5,0.75,0.9]) q, count(*) n FROM c WHERE pc=3 GROUP BY 1")
q("Duration log2 histogram by participants 2,3,4 (share %)", """SELECT floor(log2(d)) b, round(100.0*count(*) FILTER (pc=2)/sum(count(*) FILTER (pc=2)) over(),1) p2, round(100.0*count(*) FILTER (pc=3 AND tt='Indirect')/sum(count(*) FILTER (pc=3 AND tt='Indirect')) over(),1) p3_ind,
  round(100.0*count(*) FILTER (pc=3 AND tt='Covered')/sum(count(*) FILTER (pc=3 AND tt='Covered')) over(),1) p3_cov, round(100.0*count(*) FILTER (pc=4)/sum(count(*) FILTER (pc=4)) over(),1) p4 FROM c GROUP BY 1 ORDER BY 1""", 16)
# --- E. Covered rows ---
q("Covered sample rows", "SELECT BIC8_PATH, ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, CURRENCY_CODE c, USD_AMOUNT a, TOTAL_DURATION d, CURRENCY_CONVERSION_COUNT fx FROM p WHERE TRANSACTION_TYPE_CODE='Covered' AND PARTICIPANT_COUNT=3 AND NOT has_gap LIMIT 8")
q("Per sender bank: Covered share among its non-direct payments (banks >=300 non-direct): histogram", "SELECT floor(s*10)/10 bin, count(*) banks FROM (SELECT avg((tt='Covered')::int) s FROM c WHERE pc>=3 GROUP BY ob HAVING count(*)>=300) GROUP BY 1 ORDER BY 1", 12)
q("Per pair: Covered share among non-direct (pairs >=30): histogram", "SELECT floor(s*10)/10 bin, count(*) pairs FROM (SELECT avg((tt='Covered')::int) s FROM c WHERE pc>=3 GROUP BY ob,bb HAVING count(*)>=30) GROUP BY 1 ORDER BY 1", 12)
q("Covered vs Indirect: conversions, same-currency-zone ends", "SELECT tt, pc, round(avg(CURRENCY_CONVERSION_COUNT),2) fx, count(*) n FROM p WHERE PARTICIPANT_COUNT IN (3,4) AND NOT has_gap GROUP BY 1,2 ORDER BY 2,1")
