"""Deep dive 5: out-of-sample test of the additive bank-delay rule + export numbers for charts."""
import json
from _db import q, con
con.execute("""CREATE TEMP TABLE c AS SELECT ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, BIC8_PATH path, PARTICIPANT_COUNT pc, TOTAL_DURATION d, EPOCH_SECONDS t, anom
  FROM p WHERE NOT has_gap AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',path_len)=BENEFICIARY_BIC8""")
con.execute("""CREATE TEMP TABLE bk AS SELECT b, quantile_cont(d,0.05)>100 slow, count(*) n FROM (SELECT ob b, d FROM c WHERE pc=2 UNION ALL SELECT bb, d FROM c WHERE pc=2) GROUP BY 1 HAVING count(*)>=50""")
# each slow bank's own delay, learned ONLY from direct payments with a fast partner
con.execute("""CREATE TEMP TABLE lat AS SELECT b, median(d)-13 L, count(*) n FROM
  (SELECT ob b, d FROM c JOIN bk s ON s.b=ob JOIN bk r ON r.b=bb WHERE pc=2 AND s.slow AND NOT r.slow
   UNION ALL SELECT bb, d FROM c JOIN bk s ON s.b=ob JOIN bk r ON r.b=bb WHERE pc=2 AND r.slow AND NOT s.slow) GROUP BY 1 HAVING count(*)>=20""")
q("Slow banks with a learned delay", "SELECT count(*) banks, round(quantile_cont(L,0.1)) p10, round(median(L)) med, round(quantile_cont(L,0.9)) p90 FROM lat")
con.execute("""CREATE TEMP TABLE pr AS WITH s AS (SELECT t*1000+hash(path)%1000 rid, pc, d, string_split(path,';') arr FROM c WHERE pc<=5 USING SAMPLE 2000000 ROWS),
  u AS (SELECT rid, pc, d, unnest(arr) b FROM s)
  SELECT rid, any_value(pc) pc, any_value(d) d, sum(bk.slow::int) nslow, count(*) known, count(lat.L) haveL, sum(CASE WHEN bk.slow THEN lat.L ELSE 13 END) pred
  FROM u JOIN bk USING(b) LEFT JOIN lat USING(b) GROUP BY rid""")
q("OUT-OF-SAMPLE: predicted = sum of bank delays. Routes never used for learning (2 slow banks, or 3+ banks)", """SELECT pc, nslow, count(*) n, round(median(abs(d-pred)/pred),3) median_abs_pct_error, round(avg((abs(d-pred)/pred<0.05)::int),3) within_5pct, round(avg((abs(d-pred)/pred<0.10)::int),3) within_10pct, round(corr(ln(d),ln(pred)),3) corr_log
  FROM pr WHERE known=pc AND haveL=nslow AND nslow>=1 AND NOT (pc=2 AND nslow=1) GROUP BY 1,2 ORDER BY 1,2""", 20)
q("Same, all routes with at least one slow bank (incl. training-type rows)", "SELECT count(*) n, round(median(abs(d-pred)/pred),3) med_err, round(avg((abs(d-pred)/pred<0.10)::int),3) within_10pct FROM pr WHERE known=pc AND haveL=nslow AND nslow>=1")
q("Slow pairs: share of payments within 2% of that pair's own median", """SELECT round(avg((abs(d-m)/m<0.02)::int),3) within_2pct, count(*) n FROM (SELECT d, median(d) OVER (PARTITION BY ob,bb) m, count(*) OVER (PARTITION BY ob,bb) k FROM c WHERE pc=2) WHERE k>=50 AND m>200""")
q("Fast pairs: duration quantiles (seconds)", "SELECT quantile_cont(d,[0.05,0.25,0.5,0.75,0.95]) q FROM c JOIN bk s ON s.b=ob JOIN bk r ON r.b=bb WHERE pc=2 AND NOT s.slow AND NOT r.slow")

out = {}
f = lambda sql: con.execute(sql).fetchall()
out['weekly'] = f("SELECT strftime(date_trunc('week', ts),'%d %b') wk, count(*) n FROM p WHERE ts>=TIMESTAMP '2023-05-01' AND ts<TIMESTAMP '2023-07-31' GROUP BY date_trunc('week', ts) ORDER BY date_trunc('week', ts)")
out['fx'] = f("""SELECT strftime(dt,'%Y-%m-%d'), rate FROM (SELECT CAST(ts AS DATE) dt, mode(round(USD_AMOUNT/100000,5)) rate FROM p WHERE CURRENCY_CODE='EUR' AND USD_AMOUNT BETWEEN 108000 AND 124000 GROUP BY 1) ORDER BY 1""")
out['slow_by_n'] = f("SELECT pc, nslow, median(d) FROM pr WHERE known=pc AND pc<=4 AND nslow<=3 GROUP BY 1,2 ORDER BY 1,2")
out['scatter'] = f("SELECT pred, d FROM pr WHERE known=pc AND haveL=nslow AND nslow>=1 AND NOT (pc=2 AND nslow=1) USING SAMPLE 4000 ROWS")
out['pair_hist'] = f("SELECT floor(s*10)/10 bin, count(*) FROM (SELECT avg((d>200)::int) s FROM c WHERE pc=2 GROUP BY ob,bb HAVING count(*)>=50) GROUP BY 1 ORDER BY 1")
out['hours_in'] = f("SELECT hour(ts) h, count(*) FROM p WHERE o_cc='IN' GROUP BY 1 ORDER BY 1")
out['hours_sg'] = f("SELECT hour(ts) h, count(*) FROM p WHERE o_cc='SG' GROUP BY 1 ORDER BY 1")
json.dump(out, open('out/chart_data.json','w'))
print("\nchart data saved")
