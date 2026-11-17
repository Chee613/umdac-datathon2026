"""Validate the member claims (Zixin = Zzz tabs, Junonn = onn tabs) that no earlier script tested."""
from _db import q, con
IB = "regexp_matches({c},'^_FAKE_[A-Z]{{2}}[0-9]{{2}}[0-9]{{4}}[0-9]+$')"

# local clock of the route's first bank: morning jump hour = local 07:00
con.execute("""CREATE TEMP TABLE r AS SELECT *, split_part(BIC8_PATH,';',1) pf, substr(split_part(BIC8_PATH,';',1),5,2) pf_cc FROM p""")
con.execute("""CREATE TEMP TABLE hs AS SELECT pf_cc cc, hour(ts) h, count(*)*1.0/sum(count(*)) OVER (PARTITION BY pf_cc) s FROM r GROUP BY 1,2""")
con.execute("""CREATE TEMP TABLE tz AS SELECT cc, (7 - arg_max(h, j) + 48) % 24 AS plus FROM (SELECT cc, h, s - lag(s) OVER (PARTITION BY cc ORDER BY h) j FROM
  (SELECT * FROM hs UNION ALL SELECT cc, h-24, s FROM hs WHERE h=23)) GROUP BY 1""")
con.execute("""CREATE TEMP TABLE lt AS SELECT r.*, ts + to_hours(CASE WHEN plus>14 THEN plus-24 ELSE plus END) lts FROM r JOIN tz ON tz.cc=r.pf_cc""")

# T1 weekly quotas (Junonn #9) on the first bank's local week
q("T1 weekly volume in units of 50,000 (local Monday weeks)", """SELECT date_trunc('week', lts)::DATE wk, count(*) n, round(count(*)/50000.0,3) units FROM lt GROUP BY 1 ORDER BY 1""", 15)
# T2 weekday weights (Zixin F13, Junonn #17)
q("T2 weekday shares on the first bank's local clock (%)", "SELECT dayofweek(lts) dow, round(100.0*count(*)/sum(count(*)) OVER (),2) pct FROM lt GROUP BY 1 ORDER BY 1")
q("T2b weekday shares: spread across the 13 weeks (max-min, points)", """SELECT dow, round(max(s)-min(s),3) spread FROM (SELECT date_trunc('week',lts) wk, dayofweek(lts) dow, 100.0*count(*)/sum(count(*)) OVER (PARTITION BY date_trunc('week',lts)) s FROM lt WHERE lts>=TIMESTAMP '2023-05-01' AND lts<TIMESTAMP '2023-07-31' GROUP BY 1,2) GROUP BY 1 ORDER BY 1""")
# T3 separate hourly curves for weekday / Saturday / Sunday (Zixin F13)
q("T3 hourly share (%) by day type, local clock", """SELECT hour(lts) h, round(100.0*count(*) FILTER (dayofweek(lts) BETWEEN 1 AND 5)/sum(count(*) FILTER (dayofweek(lts) BETWEEN 1 AND 5)) OVER (),2) weekday,
  round(100.0*count(*) FILTER (dayofweek(lts)=6)/sum(count(*) FILTER (dayofweek(lts)=6)) OVER (),2) sat, round(100.0*count(*) FILTER (dayofweek(lts)=0)/sum(count(*) FILTER (dayofweek(lts)=0)) OVER (),2) sun FROM lt GROUP BY 1 ORDER BY 1""", 24)

# T4 romance amounts anchored to a rising line (Zixin F11 2): successive log-growth correlation
con.execute("""CREATE TEMP TABLE rom AS SELECT ORDERING_ACCOUNT s, BENEFICIARY_ACCOUNT b, EPOCH_SECONDS t, ln(USD_AMOUNT) la,
  row_number() OVER (PARTITION BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT ORDER BY EPOCH_SECONDS) k FROM p WHERE anom='ROMANCE_SCAM'""")
q("T4 romance: correlation of successive log-growth steps (anchored line predicts -0.5, compounding predicts 0)", """WITH g AS (SELECT s, b, k, la - lag(la) OVER (PARTITION BY s,b ORDER BY k) d FROM rom), gg AS (SELECT d, lag(d) OVER (PARTITION BY s,b ORDER BY k) pd FROM g)
  SELECT round(corr(d, pd),3) corr_successive_steps, count(*) n FROM gg WHERE d IS NOT NULL AND pd IS NOT NULL""")
q("T4b romance: deviation from a fitted 1.5x line, spread at first vs last step (anchored: flat; compounding: grows)", """WITH f AS (SELECT s, b, k, la - (k-1)*ln(1.5) dev FROM rom), m AS (SELECT s, b, avg(dev) md FROM f GROUP BY 1,2)
  SELECT k, round(stddev(dev - md),3) sd_dev, count(*) n FROM f JOIN m USING(s,b) GROUP BY 1 ORDER BY 1""")

# T7 middle banks vs size (Zixin F9)
con.execute("CREATE TEMP TABLE rcv AS SELECT BENEFICIARY_BIC8 b, count(*) n FROM p GROUP BY 1")
con.execute("""CREATE TEMP TABLE mid AS SELECT b, count(*) m FROM (SELECT unnest(string_split(BIC8_PATH,';')[2:-2]) b FROM p WHERE PARTICIPANT_COUNT>=3) WHERE b<>'...' GROUP BY 1""")
q("T7 middle-bank share / receiving share, by bank size octile (1=smallest)", """SELECT oct, round(sum(m)*1.0/(SELECT sum(m) FROM mid) / (sum(n)*1.0/(SELECT sum(n) FROM rcv)),2) ratio, count(*) banks FROM
  (SELECT r.b, r.n, coalesce(m.m,0) m, ntile(8) OVER (ORDER BY r.n) oct FROM rcv r LEFT JOIN mid m USING(b)) GROUP BY 1 ORDER BY 1""")

# T8 bank-code-only sender text, fixed per account (Zixin F10)
con.execute("""CREATE TEMP TABLE bc AS SELECT ORDERING_ACCOUNT a, BENEFICIARY_ACCOUNT ba, o_cc,
  regexp_matches(ORDERING_DETAILS, '\\n[0-9]{4}[A-Z]{2}[A-Z0-9]{2}\\s*$') AND len(ORDERING_DETAILS)-len(replace(ORDERING_DETAILS, chr(10), ''))=1 o_code,
  regexp_matches(BENEFICIARY_DETAILS, '\\n[0-9]{4}[A-Z]{2}[A-Z0-9]{2}\\s*$') AND len(BENEFICIARY_DETAILS)-len(replace(BENEFICIARY_DETAILS, chr(10), ''))=1 b_code FROM p""")
q("T8 bank-code-only text: share of payments, sender and receiver side", "SELECT round(100*avg(o_code::int),2) sender_pct, round(100*avg(b_code::int),2) receiver_pct FROM bc")
q("T8b sender side per account: always / never / mixed (accounts with 5+ payments)", "SELECT CASE WHEN s=0 THEN 'never' WHEN s=1 THEN 'always' ELSE 'mixed' END k, count(*) accounts FROM (SELECT avg(o_code::int) s FROM bc GROUP BY a HAVING count(*)>=5) GROUP BY 1")
q("T8c receiver side per account: always / never / mixed (accounts with 5+ receipts)", "SELECT CASE WHEN s=0 THEN 'never' WHEN s=1 THEN 'always' ELSE 'mixed' END k, count(*) accounts FROM (SELECT avg(b_code::int) s FROM bc GROUP BY ba HAVING count(*)>=5) GROUP BY 1")
q("T8d sender side: share of ACCOUNTS by country (top volume) vs share of PAYMENTS", "SELECT o_cc, round(100*avg(acc_code),2) pct_accounts, round(100*sum(acc_code*n)/sum(n),2) pct_payments, count(*) accounts FROM (SELECT a, any_value(o_cc) o_cc, max(o_code::int) acc_code, count(*) n FROM bc GROUP BY 1) GROUP BY 1 ORDER BY sum(n) DESC", 8)

# T9 closed-list vs open sending banks (Junonn #25)
con.execute("""CREATE TEMP TABLE sb AS SELECT ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, count(*) n FROM p WHERE PARTICIPANT_COUNT=2 AND NOT has_gap AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',2)=BENEFICIARY_BIC8 GROUP BY 1,2""")
q("T9 sending banks (2,000+ direct payments): share of volume to their top 20 receiving banks (histogram)", """SELECT floor(top20*10)/10 bin, count(*) banks FROM (SELECT ob, sum(n) FILTER (rk<=20)*1.0/sum(n) top20 FROM (SELECT ob, n, row_number() OVER (PARTITION BY ob ORDER BY n DESC) rk FROM sb) GROUP BY 1 HAVING sum(n)>=2000) GROUP BY 1 ORDER BY 1""", 12)
q("T9b baseline: share of ALL direct volume going to the 20 largest receiving banks", "SELECT round(sum(n) FILTER (rk<=20)*1.0/sum(n),3) FROM (SELECT bb, sum(n) n, row_number() OVER (ORDER BY sum(n) DESC) rk FROM sb GROUP BY 1)")

# T11-T13 payee customers via IBAN customer number
con.execute(f"""CREATE TEMP TABLE blk AS SELECT cc, min(sr) first, max(sr) last FROM (SELECT o_cc cc, TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT) sr FROM (SELECT DISTINCT ORDERING_ACCOUNT, o_cc FROM p WHERE {IB.format(c='ORDERING_ACCOUNT')})) GROUP BY 1 HAVING count(*)>=100""")
con.execute(f"""CREATE TEMP TABLE pay AS SELECT ORDERING_ACCOUNT sa, BENEFICIARY_ACCOUNT ba, b_cc, BENEFICIARY_TYPE bt, TRY_CAST(substr(BENEFICIARY_ACCOUNT,15) AS BIGINT) sr FROM p WHERE {IB.format(c='BENEFICIARY_ACCOUNT')}""")
q("T11 IBAN payees: paid at a bank in the country of their own customer block ('own bank') vs another country", "SELECT round(avg((b_cc=b.cc)::int),3) own_country_bank, count(*) payments FROM pay JOIN blk b ON pay.sr BETWEEN b.first AND b.last")
q("T12 IBAN payees: repeat payments by account vs by customer number", "SELECT round(1-count(DISTINCT (sa,ba))*1.0/count(*),3) repeat_by_account, round(1-count(DISTINCT (sa,sr))*1.0/count(*),3) repeat_by_customer, count(DISTINCT sr) customers, count(*) payments FROM pay")
q("T12b IBAN payee customers paid at 2+ accounts; accounts per such customer (median, max)", "SELECT count(*) FILTER (k>=2) multi, round(median(k) FILTER (k>=2),1) med_accounts, max(k) mx FROM (SELECT sr, count(DISTINCT ba) k FROM pay GROUP BY 1)")
q("T13 same customer number as sender and as payee: same party type?", f"""WITH s AS (SELECT TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT) sr, any_value(ORDERING_TYPE) st FROM p WHERE {IB.format(c='ORDERING_ACCOUNT')} GROUP BY 1),
  r2 AS (SELECT sr, any_value(bt) rt FROM pay GROUP BY 1) SELECT round(avg((st=rt)::int),3) same_type, count(*) customers FROM s JOIN r2 USING(sr)""")
q("T13b same ACCOUNT string as sender and as payee: same party type?", """WITH s AS (SELECT ORDERING_ACCOUNT a, any_value(ORDERING_TYPE) st FROM p GROUP BY 1), r2 AS (SELECT BENEFICIARY_ACCOUNT a, any_value(BENEFICIARY_TYPE) rt FROM p GROUP BY 1)
  SELECT round(avg((st=rt)::int),3) same_type, count(*) accounts FROM s JOIN r2 USING(a)""")
q("T13c base rate if types were independent (P(both B)+P(both C))", """SELECT round(sb*rb+(1-sb)*(1-rb),3) independent_rate FROM (SELECT avg((ORDERING_TYPE='B')::int) sb, avg((BENEFICIARY_TYPE='B')::int) rb FROM (SELECT DISTINCT ORDERING_ACCOUNT, ORDERING_TYPE, BENEFICIARY_TYPE FROM p USING SAMPLE 200000 ROWS))""")

# T14 romance victims vs customers per country (Junonn r=0.993)
q("T14 romance victims vs consumer sender accounts per country: correlation", """WITH v AS (SELECT o_cc cc, count(DISTINCT ORDERING_ACCOUNT) victims FROM p WHERE anom='ROMANCE_SCAM' GROUP BY 1),
  c AS (SELECT o_cc cc, count(DISTINCT ORDERING_ACCOUNT) FILTER (ORDERING_TYPE='C') consumers, count(DISTINCT ORDERING_ACCOUNT) accounts FROM p GROUP BY 1)
  SELECT round(corr(coalesce(victims,0), consumers),3) r_consumers, round(corr(coalesce(victims,0), accounts),3) r_accounts, count(*) countries FROM c LEFT JOIN v USING(cc)""")

# T15 FX daily moves (Zixin "up to 1.5%"); T16 roundness in other currencies (Zixin 39-40%)
con.execute("""CREATE TEMP TABLE fx AS SELECT CURRENCY_CODE c, CAST(ts AS DATE) dt, mode(round(USD_AMOUNT/1000,5)) rate, count(*) n FROM p
  WHERE (CURRENCY_CODE='EUR' AND USD_AMOUNT BETWEEN 1050 AND 1260) OR (CURRENCY_CODE='GBP' AND USD_AMOUNT BETWEEN 1150 AND 1420) OR (CURRENCY_CODE='CHF' AND USD_AMOUNT BETWEEN 1150 AND 1380) GROUP BY 1,2""")
q("T15 daily FX change: max |change|, share within 1.5%, kurtosis (uniform = 1.8, normal = 3)", """WITH ch AS (SELECT c, rate/lag(rate) OVER (PARTITION BY c ORDER BY dt)-1 x FROM fx)
  SELECT c, round(100*max(abs(x)),2) max_pct, round(100*avg((abs(x)<=0.015)::int),1) within_1p5, round(kurtosis_pop(x)+3,2) kurtosis, count(*) days FROM ch WHERE x IS NOT NULL GROUP BY 1""")
q("T16 whole-number share in own currency after dividing by that day's rate (payments under $50k)", """SELECT c, round(100*avg((abs(USD_AMOUNT/rate - round(USD_AMOUNT/rate)) < 0.006)::int),1) whole_local, count(*) n FROM (SELECT CURRENCY_CODE c, CAST(ts AS DATE) dt, USD_AMOUNT FROM p WHERE CURRENCY_CODE IN ('EUR','GBP','CHF') AND USD_AMOUNT<50000 AND anom='NONE') JOIN fx USING(c,dt) GROUP BY 1
  UNION ALL SELECT 'USD', round(100*avg((USD_AMOUNT%1=0)::int),1), count(*) FROM p WHERE CURRENCY_CODE='USD' AND USD_AMOUNT<50000 AND anom='NONE'""")

# T17 currency channel: US direct payments paid in EUR when the receiving bank is in the euro area or not (Zixin F5: 10.2% vs 1.2%)
con.execute("CREATE TEMP TABLE home AS SELECT pf_cc cc, arg_max(CURRENCY_CODE, n) hc FROM (SELECT pf_cc, CURRENCY_CODE, count(*) n FROM r WHERE pf=ORDERING_BIC8 GROUP BY 1,2) GROUP BY 1")
q("T17 direct payments from a country: share paid in EUR, receiving bank in euro area vs not", """SELECT o_cc, round(100*avg((CURRENCY_CODE='EUR')::int) FILTER (h.hc='EUR'),1) eur_recv, round(100*avg((CURRENCY_CODE='EUR')::int) FILTER (h.hc<>'EUR'),1) non_eur_recv,
  round(avg((CURRENCY_CODE='EUR')::int) FILTER (h.hc='EUR')/avg((CURRENCY_CODE='EUR')::int) FILTER (h.hc<>'EUR'),1) ratio FROM r JOIN home h ON h.cc=r.b_cc
  WHERE PARTICIPANT_COUNT=2 AND NOT has_gap AND pf=ORDERING_BIC8 AND o_cc IN ('US','CN','GB','CH','JP','SG') GROUP BY 1""")

# T19 bank amount tier unrelated to size and speed (Zixin F12)
con.execute("""CREATE TEMP TABLE bl AS SELECT ORDERING_BIC8 b, o_cc, avg(ln(USD_AMOUNT) - 2*(ORDERING_TYPE='B')::int - 2*(BENEFICIARY_TYPE='B')::int) lvl, count(*) n, median(TOTAL_DURATION) FILTER (PARTICIPANT_COUNT=2) md FROM p WHERE anom='NONE' AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 GROUP BY 1,2 HAVING count(*)>=400""")
q("T19 bank tier (above/below country mean) vs bank size and speed", """SELECT hi, count(*) banks, round(median(n)) median_payments, round(avg((md>200)::int),3) slow_share FROM (SELECT *, lvl > avg(lvl) OVER (PARTITION BY o_cc) hi FROM bl) GROUP BY 1""")

# T21 first customers in each block one per bank in bank-number order (Junonn #27)
q("T21 DE block: the first 30 customer numbers and their bank numbers", f"""SELECT sr, bank FROM (SELECT DISTINCT TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT) sr, substr(ORDERING_ACCOUNT,11,4) bank FROM p WHERE o_cc='DE' AND {IB.format(c='ORDERING_ACCOUNT')}) ORDER BY sr LIMIT 30""", 30)

# T24 scams vs normal on the same bank pairs: Covered share (v3 check: both 2.45%)
con.execute("""CREATE TEMP TABLE nd AS SELECT ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM') scam, TRANSACTION_TYPE_CODE='Covered' cov FROM p WHERE PARTICIPANT_COUNT>=3 AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',path_len)=BENEFICIARY_BIC8""")
q("T24 Covered share of scams vs normal payments on bank pairs used by both", """WITH both_pairs AS (SELECT ob, bb FROM nd GROUP BY 1,2 HAVING bool_or(scam) AND bool_or(NOT scam))
  SELECT scam, count(*) n, round(100*avg(cov::int),2) covered_pct FROM nd JOIN both_pairs USING(ob,bb) GROUP BY 1""")
q("T24b share of scam multi-bank payments on pairs normal traffic never uses", """WITH np AS (SELECT DISTINCT ob, bb FROM nd WHERE NOT scam) SELECT round(100*avg((np.ob IS NULL)::int),1) pct_unused_pairs, count(*) scams FROM nd LEFT JOIN np USING(ob,bb) WHERE scam""")

# T25 mule countries vs customers (Junonn #13)
q("T25 mule accounts per 1,000 sender accounts, by receiving-bank country (10+ mules)", """WITH m AS (SELECT b_cc cc, count(DISTINCT BENEFICIARY_ACCOUNT) mules FROM p WHERE anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM') GROUP BY 1),
  c AS (SELECT o_cc cc, count(DISTINCT ORDERING_ACCOUNT) accts FROM p GROUP BY 1), t AS (SELECT sum(mules)*1.0/(SELECT sum(accts) FROM c) base FROM m)
  SELECT cc, mules, accts, round(mules*1.0/accts/(SELECT base FROM t),1) over_representation FROM m JOIN c USING(cc) WHERE mules>=10 ORDER BY 4 DESC""", 20)

# T28 payments per account by type (Junonn #31: 3.6x for businesses)
q("T28 payments per sender account: geometric mean by type", "SELECT t, round(exp(avg(ln(n))),2) geo_mean, count(*) accounts FROM (SELECT any_value(ORDERING_TYPE) t, count(*) n FROM p GROUP BY ORDERING_ACCOUNT) GROUP BY 1")

# T35 sender text fixed, payee text re-typed (Junonn #11)
q("T35 sender accounts (5+ payments): share whose name line is identical every time", """SELECT round(avg((k=1)::int),3) identical_name_line FROM (SELECT count(DISTINCT split_part(ORDERING_DETAILS, chr(10), 2)) k FROM p GROUP BY ORDERING_ACCOUNT HAVING count(*)>=5)""")
q("T35b repeat payments to the same payee account (3-6 times): payee text identical across all of them", """SELECT round(avg((k=1)::int),4) identical_full_text, round(avg((kn=1)::int),4) identical_name_line, count(*) pairs FROM (SELECT count(DISTINCT BENEFICIARY_DETAILS) k, count(DISTINCT split_part(BENEFICIARY_DETAILS, chr(10), 2)) kn FROM p GROUP BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT HAVING count(*) BETWEEN 3 AND 6)""")
