"""Deep dive 2: calendars (weekends, holidays, month-end), country corridors, hidden FX rates."""
from _db import q, con
con.execute("""CREATE TEMP TABLE hshare AS SELECT o_cc, hour(ts) h, count(*)*1.0/sum(count(*)) over (PARTITION BY o_cc) s FROM p GROUP BY 1,2""")
con.execute("""CREATE TEMP TABLE tz AS SELECT o_cc, ((arg_max(h, jump) - 8 + 36) % 24) - 12 AS off FROM
  (SELECT o_cc, h, s - lag(s) OVER (PARTITION BY o_cc ORDER BY h) jump FROM (SELECT * FROM hshare UNION ALL SELECT o_cc, h-24, s FROM hshare WHERE h=23)) GROUP BY 1""")
con.execute("""CREATE TEMP TABLE l AS SELECT o_cc, b_cc, ORDERING_TYPE ot, BENEFICIARY_TYPE bt, USD_AMOUNT amt, CURRENCY_CODE ccy, anom,
  CAST(ts - to_hours(off) AS DATE) ld, dayofweek(ts - to_hours(off)) ldow, (hour(ts)-off+48)%24 lh FROM p JOIN tz USING(o_cc)""")

# --- A. Inferred clock offsets (local = UTC + x) for big countries ---
q("Inferred local clock = UTC + x (x = -off)", "SELECT o_cc, -off utc_plus, n FROM tz JOIN (SELECT o_cc, count(*) n FROM p GROUP BY 1) USING(o_cc) ORDER BY n DESC", 45)

# --- B. Weekends by country ---
q("Local weekday share % by sender country (0=Sun ... 6=Sat)", """SELECT o_cc, count(*) n, """ + ", ".join(f"round(100*avg((ldow={d})::int),1) d{d}" for d in range(7)) + """ FROM l
  WHERE o_cc IN ('US','GB','DE','CN','JP','SG','AE','SA','QA','EG','IL','BD','IR','KW','BH','MY','IN','BR','AU','RU','DZ','JO','OM') GROUP BY 1 ORDER BY 2 DESC""", 30)
q("Countries ranked by Friday share (min 5k rows): lowest", "SELECT o_cc, count(*) n, round(100*avg((ldow=5)::int),1) fri, round(100*avg((ldow=6)::int),1) sat, round(100*avg((ldow=0)::int),1) sun FROM l GROUP BY 1 HAVING count(*)>5000 ORDER BY fri LIMIT 12", 12)
q("Weekday share by party pair (local)", "SELECT ot||'->'||bt pr, " + ", ".join(f"round(100*avg((ldow={d})::int),1) d{d}" for d in range(7)) + " FROM l GROUP BY 1")

# --- C. Holidays: daily counts vs same-weekday median, per country ---
con.execute("""CREATE TEMP TABLE daily AS SELECT o_cc, ld, any_value(ldow) dow, count(*) n FROM l GROUP BY 1,2""")
con.execute("""CREATE TEMP TABLE dz AS SELECT *, n*1.0/median(n) OVER (PARTITION BY o_cc, dow) ratio FROM daily WHERE ld BETWEEN DATE '2023-05-02' AND DATE '2023-07-30'""")
for cc in ['US','GB','DE','FR','CN','JP','SG','CH','IN','AE']:
    q(f"{cc}: weekdays with unusually low volume (ratio to same-weekday median)", f"SELECT ld, dow, n, round(ratio,2) ratio FROM dz WHERE o_cc='{cc}' AND dow BETWEEN 1 AND 5 ORDER BY ratio LIMIT 6", 6)
q("All countries pooled: dates where many countries dip together", """SELECT ld, any_value(dow) dow, round(median(ratio),2) med_ratio, count(*) FILTER (ratio<0.6) dipping, count(*) countries FROM dz WHERE o_cc IN (SELECT o_cc FROM daily GROUP BY 1 HAVING sum(n)>50000) GROUP BY 1 ORDER BY med_ratio LIMIT 12""", 12)
q("Spread of daily ratio on ordinary weekdays (is there any day-level noise?)", "SELECT round(stddev(ratio),3) sd, round(min(ratio),2) mn, round(max(ratio),2) mx FROM dz WHERE o_cc='US' AND dow BETWEEN 1 AND 5")
# --- D. Day of month & trend ---
q("Global daily volume (UTC date) with weekday", "SELECT CAST(ts AS DATE) d, dayofweek(ts) dow, count(*) n FROM p GROUP BY 1,2 ORDER BY 1", 95)
q("Day-of-month effect, weekdays only: B->C vs C->C share index (ratio to that pair's weekday mean)", """WITH x AS (SELECT day(ld) dom, ot||bt pr, count(*)*1.0/count(DISTINCT ld) per_day FROM l WHERE ldow BETWEEN 1 AND 5 AND ld BETWEEN DATE '2023-05-02' AND DATE '2023-07-30' GROUP BY 1,2)
  SELECT dom, """ + ", ".join(f"round(max(per_day) FILTER (pr='{k}')/(SELECT avg(per_day) FROM x WHERE pr='{k}'),2) {k}" for k in ['BB','BC','CB','CC']) + " FROM x GROUP BY 1 ORDER BY 1", 31)

# --- E. Hidden FX rates ---
for ccy in ['EUR','GBP','JPY','CNY','CHF','MYR']:
    q(f"{ccy}: most frequent USD amounts", f"SELECT USD_AMOUNT, count(*) n FROM p WHERE CURRENCY_CODE='{ccy}' GROUP BY 1 ORDER BY 2 DESC", 8)
q("EUR: is the top amount stable by month?", "SELECT strftime(ts,'%Y-%m') m, mode(USD_AMOUNT) top_amt, count(*) FILTER (USD_AMOUNT=1000) n1000 FROM p WHERE CURRENCY_CODE='EUR' GROUP BY 1 ORDER BY 1")
q("Share of exact-repeat USD amounts by currency (amount value seen >=50 times)", """SELECT CURRENCY_CODE, round(sum(n) FILTER (n>=50)*1.0/sum(n),4) share_repeat, max(n) top_n FROM (SELECT CURRENCY_CODE, USD_AMOUNT, count(*) n FROM p GROUP BY 1,2) GROUP BY 1 ORDER BY sum(n) DESC""", 10)
q("USD payments: what kinds of round numbers (share of USD rows)", """SELECT round(100*avg((USD_AMOUNT%1000=0)::int),2) k1000, round(100*avg((USD_AMOUNT%100=0)::int),2) k100, round(100*avg((USD_AMOUNT%10=0)::int),2) k10, round(100*avg((USD_AMOUNT%1=0)::int),2) whole,
  round(100*avg((USD_AMOUNT IN (10,20,50,100,200,500,1000,2000,5000,10000,20000,50000,100000,200000,500000,1000000))::int),2) one_two_five FROM p WHERE CURRENCY_CODE='USD' AND anom='NONE'""")
q("USD round share by party pair and by sender country = US or not", """SELECT ot||'->'||bt pr, round(100*avg((amt%1=0)::int),1) whole, round(100*avg((amt%100=0)::int),1) k100 FROM l WHERE ccy='USD' GROUP BY 1
  UNION ALL SELECT CASE WHEN o_cc='US' THEN 'sender US' ELSE 'sender not US' END, round(100*avg((amt%1=0)::int),1), round(100*avg((amt%100=0)::int),1) FROM l WHERE ccy='USD' GROUP BY 1""")
q("USD whole-dollar share by amount band", "SELECT floor(log10(USD_AMOUNT)) b, round(100*avg((USD_AMOUNT%1=0)::int),1) whole, count(*) n FROM p WHERE CURRENCY_CODE='USD' AND USD_AMOUNT>=1 GROUP BY 1 ORDER BY 1")

# --- F. Corridors ---
con.execute("CREATE TEMP TABLE co AS SELECT o_cc, count(*) n FROM p GROUP BY 1")
con.execute("CREATE TEMP TABLE cb AS SELECT b_cc, count(*) n FROM p GROUP BY 1")
con.execute("""CREATE TEMP TABLE cor AS SELECT x.o_cc, x.b_cc, x.n, x.n*1e7/(co.n*cb.n) lift FROM (SELECT o_cc, b_cc, count(*) n FROM p GROUP BY 1,2) x JOIN co USING(o_cc) JOIN cb USING(b_cc)""")
q("Domestic lift (same country) for big countries", "SELECT o_cc, n, round(lift,2) lift FROM cor WHERE o_cc=b_cc AND n>3000 ORDER BY n DESC", 20)
q("Cross-border lift distribution (corridors with n>=1000)", "SELECT quantile_cont(lift,[0.01,0.1,0.5,0.9,0.99]) q, count(*) corridors FROM cor WHERE o_cc<>b_cc AND n>=1000")
q("Strongest cross-border corridors (n>=1500)", "SELECT o_cc, b_cc, n, round(lift,2) lift FROM cor WHERE o_cc<>b_cc AND n>=1500 ORDER BY lift DESC", 20)
q("Weakest cross-border corridors among big countries", "SELECT o_cc, b_cc, n, round(lift,2) lift FROM cor WHERE o_cc<>b_cc AND o_cc IN (SELECT o_cc FROM co ORDER BY n DESC LIMIT 20) AND b_cc IN (SELECT b_cc FROM cb ORDER BY n DESC LIMIT 20) ORDER BY lift LIMIT 12", 12)
q("Country profile (top 40 by volume)", """SELECT o.cc, o.n sent, r.n recv, round(r.n*1.0/o.n,2) recv_per_sent, round(o.v/r.v,2) value_out_per_in, round(o.c_share,3) consumer_sender, round(r.c_share,3) consumer_recv, round(o.med) med_out, round(r.med) med_in FROM
  (SELECT o_cc cc, count(*) n, sum(USD_AMOUNT) v, avg((ORDERING_TYPE='C')::int) c_share, median(USD_AMOUNT) med FROM p WHERE anom='NONE' GROUP BY 1) o JOIN
  (SELECT b_cc cc, count(*) n, sum(USD_AMOUNT) v, avg((BENEFICIARY_TYPE='C')::int) c_share, median(USD_AMOUNT) med FROM p WHERE anom='NONE' GROUP BY 1) r USING(cc) ORDER BY o.n DESC""", 40)
q("Consumer-sender share: spread across countries (min 20k)", "SELECT round(min(s),3) mn, round(median(s),3) med, round(max(s),3) mx FROM (SELECT avg((ORDERING_TYPE='C')::int) s FROM p GROUP BY o_cc HAVING count(*)>20000)")
q("Consumer-sender share extremes", "(SELECT o_cc, round(avg((ORDERING_TYPE='C')::int),3) c, count(*) n FROM p GROUP BY 1 HAVING count(*)>20000 ORDER BY c DESC LIMIT 8) UNION ALL (SELECT o_cc, round(avg((ORDERING_TYPE='C')::int),3) c, count(*) n FROM p GROUP BY 1 HAVING count(*)>20000 ORDER BY c LIMIT 8)", 16)
q("Beneficiary type given sender type (is receiver type independent?)", "SELECT ORDERING_TYPE, round(avg((BENEFICIARY_TYPE='C')::int),4) recv_C FROM p GROUP BY 1")
