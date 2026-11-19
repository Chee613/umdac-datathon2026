"""Pass 3b: the customer universe, the 'foreign-initiated' 5%, country-level drivers, independence scan."""
from _db import q, con
con.execute("""CREATE TEMP TABLE r AS SELECT *, split_part(BIC8_PATH,';',1) pf, split_part(BIC8_PATH,';',path_len) pl,
  substr(split_part(BIC8_PATH,';',1),5,2) pf_cc, substr(split_part(BIC8_PATH,';',path_len),5,2) pl_cc FROM p""")
con.execute("CREATE TEMP TABLE home AS SELECT pf_cc cc, arg_max(CURRENCY_CODE, n) hc FROM (SELECT pf_cc, CURRENCY_CODE, count(*) n FROM r WHERE pf=ORDERING_BIC8 GROUP BY 1,2) GROUP BY 1")

# ---------- A. The 5% rows: whose amount is it? ----------
con.execute("""CREATE TEMP TABLE lvl AS SELECT o_cc cc, median(USD_AMOUNT) m, ntile(3) OVER (ORDER BY median(USD_AMOUNT)) tier FROM r WHERE pf=ORDERING_BIC8 AND ORDERING_TYPE='B' AND BENEFICIARY_TYPE='C' AND anom='NONE' GROUP BY 1 HAVING count(*)>=3000""")
q("Country tiers (B->C median): low / mid / high", "SELECT tier, count(*) countries, round(min(m)) mn, round(max(m)) mx FROM lvl GROUP BY 1 ORDER BY 1")
q("Start-swapped B->C rows: median amount by tier of the STATED customer country vs tier of the ROUTE's first country", """SELECT a.tier stated_tier, b.tier route_tier, count(*) n, round(median(USD_AMOUNT)) med FROM r JOIN lvl a ON a.cc=o_cc JOIN lvl b ON b.cc=pf_cc
  WHERE pf<>ORDERING_BIC8 AND ORDERING_TYPE='B' AND BENEFICIARY_TYPE='C' AND anom='NONE' AND a.tier<>2 AND b.tier<>2 GROUP BY 1,2 ORDER BY 1,2""")
q("Same rows: is the customer's detail-text country the stated country?", """SELECT round(avg((regexp_extract(ORDERING_TOKENS,'country_code:([A-Z]{2})',1)=o_cc)::int),3) text_is_stated, round(avg((regexp_extract(ORDERING_TOKENS,'country_code:([A-Z]{2})',1)=pf_cc)::int),3) text_is_route FROM r WHERE pf<>ORDERING_BIC8 AND ORDERING_TOKENS LIKE '%country_code:%' AND o_cc<>pf_cc""")
q("Does a customer always use the same substitute start bank?", """SELECT k distinct_start_banks, count(*) accounts FROM (SELECT count(DISTINCT pf) k FROM r WHERE pf<>ORDERING_BIC8 GROUP BY ORDERING_ACCOUNT HAVING count(*)>=10) GROUP BY 1 ORDER BY 1 LIMIT 8""")
q("Per account: share of its payments that start at another bank (accounts >=200 payments)", "SELECT floor(s*20)/20 bin, count(*) accounts FROM (SELECT avg((pf<>ORDERING_BIC8)::int) s FROM r GROUP BY ORDERING_ACCOUNT HAVING count(*)>=200) GROUP BY 1 ORDER BY 1", 12)
q("End-swapped rows: receiver's detail text / account still belong to the stated receiver bank?", """SELECT round(avg((substr(BENEFICIARY_ACCOUNT,11,4)=left(BENEFICIARY_BIC8,4))::int),4) iban_matches_stated FROM r WHERE pl<>BENEFICIARY_BIC8 AND regexp_matches(BENEFICIARY_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')""")

# ---------- B. Customer universe vs one-off receivers ----------
con.execute("CREATE TEMP TABLE snd AS SELECT ORDERING_ACCOUNT acct, any_value(o_cc) cc, any_value(ORDERING_TYPE) typ, count(*) n FROM p GROUP BY 1")
con.execute("CREATE TEMP TABLE rcv AS SELECT BENEFICIARY_ACCOUNT acct, any_value(b_cc) cc, any_value(BENEFICIARY_TYPE) typ, count(*) n FROM p GROUP BY 1")
q("Accounts: senders, receivers, both", "SELECT (SELECT count(*) FROM snd) senders, (SELECT count(*) FROM rcv) receivers, (SELECT count(*) FROM snd JOIN rcv USING(acct)) both")
q("Receipts: to accounts that also send (the 'customer universe') vs receive-only accounts", """SELECT s.acct IS NOT NULL in_universe, count(*) accounts, sum(rcv.n) receipts, round(sum(rcv.n)*100.0/sum(sum(rcv.n)) over(),1) pct_of_payments, round(avg(rcv.n),2) receipts_per_account, round(avg((rcv.typ='C')::int),3) consumer FROM rcv LEFT JOIN snd s USING(acct) GROUP BY 1""")
q("Receive-only accounts: number of receipts", "SELECT least(rcv.n,6) receipts, count(*) accounts FROM rcv LEFT JOIN snd s USING(acct) WHERE s.acct IS NULL GROUP BY 1 ORDER BY 1")
q("Sender-universe IBAN serials: block per country (ordered by first serial)", """SELECT cc, min(sr) first, max(sr) last, count(*) accounts, max(sr)-min(sr)+1 width FROM (SELECT cc, TRY_CAST(substr(acct,15) AS BIGINT) sr FROM snd WHERE regexp_matches(acct,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')) GROUP BY 1 HAVING count(*)>=200 ORDER BY 2""", 50)
q("Receive-only IBAN serials: uniform over 0-999,999? (accounts per 100k band)", """SELECT sr//100000 band, count(*) n FROM (SELECT TRY_CAST(substr(rcv.acct,15) AS BIGINT) sr FROM rcv LEFT JOIN snd s USING(acct) WHERE s.acct IS NULL AND regexp_matches(rcv.acct,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')) GROUP BY 1 ORDER BY 1""")
q("Sender type inside a serial block (DE): businesses first?", """SELECT dec, round(avg((typ='B')::int),3) business, round(avg(n),1) avg_sent, min(sr) from_serial, max(sr) to_serial FROM (SELECT typ, n, sr, ntile(8) OVER (ORDER BY sr) dec FROM (SELECT typ, n, TRY_CAST(substr(acct,15) AS BIGINT) sr FROM snd WHERE cc='DE' AND acct LIKE '_FAKE_DE%')) GROUP BY 1 ORDER BY 1""")

# ---------- C. Currency choice on the route's own terms ----------
q("Payment currency = home currency of the route's first country", "SELECT pf=ORDERING_BIC8 normal_start, round(avg((CURRENCY_CODE=h.hc)::int),4) home_share, count(*) n FROM r JOIN home h ON h.cc=pf_cc GROUP BY 1")
q("Home-currency share by first-route country: spread (countries >=20k)", "SELECT round(min(s),3) mn, round(quantile_cont(s,0.1),3) p10, round(median(s),3) med, round(quantile_cont(s,0.9),3) p90, round(max(s),3) mx FROM (SELECT avg((CURRENCY_CODE=h.hc)::int) s FROM r JOIN home h ON h.cc=pf_cc GROUP BY pf_cc HAVING count(*)>=20000)")
con.execute("CREATE TEMP TABLE gsh AS SELECT CURRENCY_CODE c, count(*)*1.0/sum(count(*)) over() s FROM r GROUP BY 1")
q("Non-home payments: currency equals the LAST route country's home currency: actual vs chance if drawn by global currency share", """SELECT round(avg((CURRENCY_CODE=hl.hc)::int),4) actual, round(avg(g.s/(1-g0.s)),4) expected_by_chance, count(*) n FROM r JOIN home h ON h.cc=pf_cc JOIN home hl ON hl.cc=pl_cc JOIN gsh g ON g.c=hl.hc JOIN gsh g0 ON g0.c=h.hc WHERE CURRENCY_CODE<>h.hc AND hl.hc<>h.hc""")
q("Non-home payments: currency mix vs the global mix (top 8)", """SELECT x.c, round(x.s,3) share_in_non_home, round(g.s,3) global_share FROM (SELECT CURRENCY_CODE c, count(*)*1.0/sum(count(*)) over() s FROM r JOIN home h ON h.cc=pf_cc WHERE CURRENCY_CODE<>h.hc GROUP BY 1) x JOIN gsh g USING(c) ORDER BY 2 DESC LIMIT 8""")

# ---------- D. Country-level drivers ----------
con.execute("""CREATE TEMP TABLE cty AS SELECT a.cc, a.n sent, a.amt, a.cons, a.accts, a.banks, coalesce(b.recv,0) recv, coalesce(b.scam,0) scam, coalesce(b.cons_recv,0) cons_recv, coalesce(v.victims,0) victims FROM
  (SELECT o_cc cc, count(*) n, median(ln(USD_AMOUNT)) FILTER (ORDERING_TYPE='B' AND BENEFICIARY_TYPE='C') amt, avg((ORDERING_TYPE='C')::int) cons, count(DISTINCT ORDERING_ACCOUNT) accts, count(DISTINCT ORDERING_BIC8) banks FROM p WHERE anom='NONE' GROUP BY 1 HAVING count(*)>=3000) a
  LEFT JOIN (SELECT b_cc cc, count(*) recv, count(*) FILTER (anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM')) scam, avg((BENEFICIARY_TYPE='C')::int) cons_recv FROM p GROUP BY 1) b USING(cc)
  LEFT JOIN (SELECT o_cc cc, count(DISTINCT ORDERING_ACCOUNT) victims FROM p WHERE anom='ROMANCE_SCAM' GROUP BY 1) v USING(cc)""")
q("Countries in the table", "SELECT count(*) FROM cty")
q("Rank correlations between country attributes", """SELECT round(corr(rank_amt, rank_sent),2) amount_vs_volume, round(corr(rank_amt, rank_cons),2) amount_vs_consumer_share, round(corr(rank_amt, rank_ppa),2) amount_vs_payments_per_account,
  round(corr(rank_amt, rank_scam),2) amount_vs_scam_rate, round(corr(rank_sent, rank_scam),2) volume_vs_scam_rate, round(corr(rank_accts, rank_vict),2) accounts_vs_romance_victims, round(corr(rank_amt, rank_banks),2) amount_vs_banks FROM
  (SELECT rank() OVER (ORDER BY amt) rank_amt, rank() OVER (ORDER BY sent) rank_sent, rank() OVER (ORDER BY cons) rank_cons, rank() OVER (ORDER BY sent*1.0/accts) rank_ppa, rank() OVER (ORDER BY scam*1.0/recv) rank_scam, rank() OVER (ORDER BY accts) rank_accts, rank() OVER (ORDER BY victims) rank_vict, rank() OVER (ORDER BY banks) rank_banks FROM cty)""")
q("Scam-receiving rate by sender-amount tier of the receiving country (quintiles of country amount level)", "SELECT qn, count(*) countries, round(1e5*sum(scam)/sum(recv),1) scams_per_100k_received, round(exp(avg(amt))) typical_BC_amount FROM (SELECT *, ntile(5) OVER (ORDER BY amt) qn FROM cty) GROUP BY 1 ORDER BY 1")
q("Top scam-receiving countries with their amount level and rank (of all countries)", "SELECT cc, scam, round(1e5*scam/recv) per100k, round(exp(amt)) bc_amount, rank() OVER (ORDER BY amt) amt_rank, (SELECT count(*) FROM cty) of_n FROM cty ORDER BY scam*1.0/recv DESC LIMIT 14", 14)
q("Romance victims per 1,000 consumer sender accounts, by country (top victims)", "SELECT cc, victims, round(accts*cons) consumer_accts, round(1000.0*victims/(accts*cons),2) per_1000, round(exp(amt)) bc_amount FROM cty WHERE victims>=8 ORDER BY victims DESC", 14)

# ---------- E. One rhythm for all? ----------
con.execute("""CREATE TEMP TABLE jump AS SELECT o_cc, arg_max(h, j) jh FROM (SELECT o_cc, h, s - lag(s) OVER (PARTITION BY o_cc ORDER BY h) j FROM
  (SELECT o_cc, h, s FROM (SELECT o_cc, hour(ts) h, count(*)*1.0/sum(count(*)) over (PARTITION BY o_cc) s FROM r WHERE pf=ORDERING_BIC8 GROUP BY 1,2) UNION ALL SELECT o_cc, h-24, s FROM (SELECT o_cc, hour(ts) h, count(*)*1.0/sum(count(*)) over (PARTITION BY o_cc) s FROM r WHERE pf=ORDERING_BIC8 GROUP BY 1,2) WHERE h=23)) GROUP BY 1""")
con.execute("""CREATE TEMP TABLE lt AS SELECT r.o_cc, (hour(ts)+7-jh+48)%24 lh, ORDERING_TYPE ot, BENEFICIARY_TYPE bt, b_cc, USD_AMOUNT amt, l.tier FROM r JOIN jump USING(o_cc) LEFT JOIN lvl l ON l.cc=r.o_cc WHERE pf=ORDERING_BIC8 AND anom='NONE'""")
q("Local-hour profile: largest gap between any big country and the global profile (percentage points), whole-hour countries >=100k rows", """WITH g AS (SELECT lh, count(*)*1.0/sum(count(*)) over() s FROM lt GROUP BY 1), c AS (SELECT o_cc, lh, count(*)*1.0/sum(count(*)) over (PARTITION BY o_cc) s, sum(count(*)) over (PARTITION BY o_cc) n FROM lt GROUP BY 1,2)
  SELECT round(100*max(abs(c.s-g.s)),2) max_gap_pp, round(100*avg(abs(c.s-g.s)),3) mean_gap_pp, count(DISTINCT o_cc) countries FROM c JOIN g USING(lh) WHERE n>=100000 AND o_cc NOT IN ('IN')""")
q("Local-hour profile by party type and by country wealth tier (share % in three windows)", """SELECT 'sender B' k, round(100*avg((lh BETWEEN 7 AND 11)::int),2) morning, round(100*avg((lh BETWEEN 12 AND 15)::int),2) midday, round(100*avg((lh BETWEEN 16 AND 19)::int),2) late FROM lt WHERE ot='B'
  UNION ALL SELECT 'sender C', round(100*avg((lh BETWEEN 7 AND 11)::int),2), round(100*avg((lh BETWEEN 12 AND 15)::int),2), round(100*avg((lh BETWEEN 16 AND 19)::int),2) FROM lt WHERE ot='C'
  UNION ALL SELECT 'receiver B', round(100*avg((lh BETWEEN 7 AND 11)::int),2), round(100*avg((lh BETWEEN 12 AND 15)::int),2), round(100*avg((lh BETWEEN 16 AND 19)::int),2) FROM lt WHERE bt='B'
  UNION ALL SELECT 'receiver C', round(100*avg((lh BETWEEN 7 AND 11)::int),2), round(100*avg((lh BETWEEN 12 AND 15)::int),2), round(100*avg((lh BETWEEN 16 AND 19)::int),2) FROM lt WHERE bt='C'
  UNION ALL SELECT 'low-amount countries', round(100*avg((lh BETWEEN 7 AND 11)::int),2), round(100*avg((lh BETWEEN 12 AND 15)::int),2), round(100*avg((lh BETWEEN 16 AND 19)::int),2) FROM lt WHERE tier=1
  UNION ALL SELECT 'high-amount countries', round(100*avg((lh BETWEEN 7 AND 11)::int),2), round(100*avg((lh BETWEEN 12 AND 15)::int),2), round(100*avg((lh BETWEEN 16 AND 19)::int),2) FROM lt WHERE tier=3
  UNION ALL SELECT 'amount under $500', round(100*avg((lh BETWEEN 7 AND 11)::int),2), round(100*avg((lh BETWEEN 12 AND 15)::int),2), round(100*avg((lh BETWEEN 16 AND 19)::int),2) FROM lt WHERE amt<500
  UNION ALL SELECT 'amount over $50k', round(100*avg((lh BETWEEN 7 AND 11)::int),2), round(100*avg((lh BETWEEN 12 AND 15)::int),2), round(100*avg((lh BETWEEN 16 AND 19)::int),2) FROM lt WHERE amt>50000""")
q("US senders: does the receiver's part of the world shift the sending hour? (share % 07-11 / 12-15 / 16-19 local)", """SELECT CASE WHEN b_cc IN ('CN','JP','SG','HK','KR','AU','IN','MY') THEN 'to Asia-Pacific' WHEN b_cc IN ('GB','DE','FR','CH','IT','NL','BE','LU','ES') THEN 'to Europe' WHEN b_cc='US' THEN 'domestic' END k, count(*) n,
  round(100*avg((lh BETWEEN 7 AND 11)::int),2) morning, round(100*avg((lh BETWEEN 12 AND 15)::int),2) midday, round(100*avg((lh BETWEEN 16 AND 19)::int),2) late FROM lt WHERE o_cc='US' GROUP BY 1 HAVING k IS NOT NULL""")

# ---------- F. Independence scan for payment size ----------
con.execute("""CREATE TEMP TABLE res AS SELECT ln(USD_AMOUNT) - avg(ln(USD_AMOUNT)) OVER (PARTITION BY o_cc, ORDERING_TYPE, BENEFICIARY_TYPE) e, hour(ts) uh, dayofweek(ts) dw, date_trunc('week',ts) wk, PARTICIPANT_COUNT pc, CURRENCY_CONVERSION_COUNT fx,
  o_cc=b_cc dom, has_gap, TRANSACTION_TYPE_CODE tt, CURRENCY_CODE=h.hc homeccy, TOTAL_DURATION>200 slow, CURRENCY_CODE ccy FROM r JOIN home h ON h.cc=pf_cc WHERE pf=ORDERING_BIC8 AND anom='NONE'""")
for name, expr in [("UTC hour", "uh"), ("weekday", "dw"), ("week", "wk"), ("banks on route (2-6)", "least(pc,6)"), ("conversions (0-4)", "least(fx,4)"), ("domestic", "dom"), ("hidden link", "has_gap"), ("route type", "tt"), ("paid in home currency", "homeccy"), ("slow payment", "slow")]:
    q(f"Size residual by {name}: largest group gap", f"SELECT round(100*(exp(max(m)-min(m))-1),1) max_gap_pct, count(*) groups FROM (SELECT avg(e) m FROM res GROUP BY {expr} HAVING count(*)>=20000)")
q("Size residual: paid in home currency vs not", "SELECT homeccy, round(100*(exp(avg(e))-1),1) pct_vs_cell_mean, count(*) n FROM res GROUP BY 1")
q("Size residual by payment currency among NON-home payments (top)", "SELECT ccy, round(100*(exp(avg(e))-1),1) pct, count(*) n FROM res WHERE NOT homeccy GROUP BY 1 HAVING count(*)>=8000 ORDER BY 2 DESC", 12)

# ---------- G. FX series: independent random walks? ----------
con.execute("""CREATE TEMP TABLE fxs AS SELECT CURRENCY_CODE c, CAST(ts AS DATE) dt, mode(round(USD_AMOUNT/1000,4)) rate FROM p WHERE (CURRENCY_CODE='EUR' AND USD_AMOUNT BETWEEN 1050 AND 1260) OR (CURRENCY_CODE='GBP' AND USD_AMOUNT BETWEEN 1150 AND 1420) OR (CURRENCY_CODE='CHF' AND USD_AMOUNT BETWEEN 1150 AND 1380) GROUP BY 1,2""")
q("Daily rate changes: correlation between currencies, and first vs last rate", """WITH ch AS (SELECT c, dt, ln(rate/lag(rate) OVER (PARTITION BY c ORDER BY dt)) x FROM fxs)
  SELECT round(corr(e.x,g.x),2) eur_gbp, round(corr(e.x,s.x),2) eur_chf, round(corr(g.x,s.x),2) gbp_chf, count(*) days FROM (SELECT * FROM ch WHERE c='EUR') e JOIN (SELECT * FROM ch WHERE c='GBP') g USING(dt) JOIN (SELECT * FROM ch WHERE c='CHF') s USING(dt)""")
q("Rate on first and last full day", "SELECT c, min_by(rate,dt) FILTER (dt>=DATE '2023-05-01') first_rate, max_by(rate,dt) FILTER (dt<=DATE '2023-07-30') last_rate FROM fxs GROUP BY 1")
q("Autocorrelation of EUR daily changes (lag 1) and weekday effect", """WITH ch AS (SELECT dt, ln(rate/lag(rate) OVER (ORDER BY dt)) x FROM fxs WHERE c='EUR') SELECT round(corr(x, lx),2) lag1, round(avg(x)*100,3) mean_daily_pct, round(stddev(x)*100,2) sd_daily_pct FROM (SELECT x, lag(x) OVER (ORDER BY dt) lx FROM ch)""")
