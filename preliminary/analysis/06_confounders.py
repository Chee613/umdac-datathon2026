"""Stage 4: confounder checks for the headline rules."""
from _db import q, con
# 1. Scam duration: control for beneficiary country and participant count
q("Duration: scam vs normal, same beneficiary country & participant count (matched medians)", """WITH s AS (SELECT anom, b_cc, PARTICIPANT_COUNT pc, TOTAL_DURATION d FROM p WHERE anom<>'NONE'),
  n AS (SELECT b_cc, PARTICIPANT_COUNT pc, median(TOTAL_DURATION) nd, avg((TOTAL_DURATION>200)::int) nslow FROM p WHERE anom='NONE' GROUP BY 1,2)
  SELECT anom, count(*) n, round(median(d)) scam_med, round(median(nd)) matched_normal_med, round(avg((d>200)::int),3) scam_slow, round(avg(nslow),3) matched_normal_slow FROM s JOIN n USING(b_cc,pc) GROUP BY 1 ORDER BY 1""")
q("Duration histogram (log2) for scams vs normal, 2-party", """SELECT floor(log2(TOTAL_DURATION)) b, count(*) FILTER (anom IN ('CEO_SCAM','ROMANCE_SCAM','ACCOUNT_REPLACEMENT_SCAM')) scams,
  round(100.0*count(*) FILTER (anom IN ('CEO_SCAM','ROMANCE_SCAM','ACCOUNT_REPLACEMENT_SCAM'))/sum(count(*) FILTER (anom IN ('CEO_SCAM','ROMANCE_SCAM','ACCOUNT_REPLACEMENT_SCAM'))) over(),1) scam_pct,
  round(100.0*count(*) FILTER (anom='NONE')/sum(count(*) FILTER (anom='NONE')) over(),1) normal_pct FROM p WHERE PARTICIPANT_COUNT=2 GROUP BY 1 ORDER BY 1""")
q("Scam duration: is it the ordering bank? (scam vs normal from same ordering BIC)", """WITH n AS (SELECT ORDERING_BIC8, PARTICIPANT_COUNT pc, median(TOTAL_DURATION) nd FROM p WHERE anom='NONE' GROUP BY 1,2)
  SELECT anom, round(median(TOTAL_DURATION)) scam_med, round(median(nd)) same_bank_normal FROM p JOIN n ON n.ORDERING_BIC8=p.ORDERING_BIC8 AND n.pc=p.PARTICIPANT_COUNT WHERE anom<>'NONE' GROUP BY 1 ORDER BY 1""")
# 2. Scam beneficiary countries: rate per country
q("Scam rate per 100k payments by beneficiary country (top 20)", """SELECT b_cc, count(*) n, count(*) FILTER (anom IN ('CEO_SCAM','ROMANCE_SCAM','ACCOUNT_REPLACEMENT_SCAM')) scams,
  round(1e5*count(*) FILTER (anom IN ('CEO_SCAM','ROMANCE_SCAM','ACCOUNT_REPLACEMENT_SCAM'))/count(*),1) per100k FROM p GROUP BY 1 HAVING count(*)>=2000 ORDER BY per100k DESC""", 20)
q("Scam rate per 100k, baseline (all)", "SELECT round(1e5*avg((anom IN ('CEO_SCAM','ROMANCE_SCAM','ACCOUNT_REPLACEMENT_SCAM'))::int),1) FROM p")
q("Normal-payment volume into the high-risk set vs elsewhere", "SELECT b_cc IN ('EG','ID','IQ','BD','PK','NG','SD','AO','MZ','NP','PH') risky, count(*) n, round(median(USD_AMOUNT)) med FROM p WHERE anom='NONE' GROUP BY 1")
# 3. Intermediary country vs payment currency
con.execute("""CREATE TEMP TABLE home AS SELECT o_cc cc, arg_max(CURRENCY_CODE, n) home_ccy FROM (SELECT o_cc, CURRENCY_CODE, count(*) n FROM p GROUP BY 1,2) GROUP BY 1""")
q("Indirect/Covered: intermediary bank's home currency == payment currency?", """WITH s AS (SELECT TRANSACTION_TYPE_CODE tt, CURRENCY_CODE ccy, split_part(BIC8_PATH,';',2) mid FROM p WHERE PARTICIPANT_COUNT=3 AND NOT has_gap USING SAMPLE 500000 ROWS)
  SELECT tt, round(avg((h.home_ccy=ccy)::int),3) mid_in_ccy_zone, round(avg((substr(mid,5,2)='US')::int),3) mid_US, count(*) n FROM s JOIN home h ON h.cc=substr(mid,5,2) GROUP BY 1""")
q("Indirect/Covered: intermediary country top list", """SELECT substr(split_part(BIC8_PATH,';',2),5,2) mid_cc, count(*) FILTER (TRANSACTION_TYPE_CODE='Indirect') ind, count(*) FILTER (TRANSACTION_TYPE_CODE='Covered') cov FROM p WHERE PARTICIPANT_COUNT=3 AND NOT has_gap GROUP BY 1 ORDER BY 2 DESC""", 12)
q("Covered vs Indirect: sender/receiver home currency equal to payment ccy", """SELECT TRANSACTION_TYPE_CODE tt, round(avg((CURRENCY_CODE=ho.home_ccy)::int),3) ccy_is_sender_home, round(avg((CURRENCY_CODE=hb.home_ccy)::int),3) ccy_is_recv_home,
  round(avg((ho.home_ccy=hb.home_ccy)::int),3) same_zone FROM p JOIN home ho ON ho.cc=o_cc JOIN home hb ON hb.cc=b_cc GROUP BY 1""")
q("Covered share by sender country (top volume)", "SELECT o_cc, round(avg((TRANSACTION_TYPE_CODE='Covered')::int),3) cov, round(avg((TRANSACTION_TYPE_CODE='Direct')::int),3) dir, count(*) n FROM p GROUP BY 1 ORDER BY n DESC", 15)
q("Covered share by receiver country (top volume)", "SELECT b_cc, round(avg((TRANSACTION_TYPE_CODE='Covered')::int),3) cov, round(avg((TRANSACTION_TYPE_CODE='Direct')::int),3) dir, count(*) n FROM p GROUP BY 1 ORDER BY n DESC", 15)
q("Covered share by ordering BIC spread (>=2000 rows)", "SELECT round(quantile_cont(c,[0,0.1,0.5,0.9,1]),3) FROM (SELECT avg((TRANSACTION_TYPE_CODE='Covered')::int) c FROM p GROUP BY ORDERING_BIC8 HAVING count(*)>=2000)")
q("Direct share by ordering BIC spread (>=2000 rows)", "SELECT round(quantile_cont(c,[0,0.1,0.5,0.9,1]),3) FROM (SELECT avg((TRANSACTION_TYPE_CODE='Direct')::int) c FROM p GROUP BY ORDERING_BIC8 HAVING count(*)>=2000)")
# 4. Multiplicative amount model
q("Mean ln(amount) gap per business party, by sender country (normal rows, top 15 countries)", """WITH m AS (SELECT o_cc, ORDERING_TYPE ot, BENEFICIARY_TYPE bt, avg(ln(USD_AMOUNT)) mu FROM p WHERE anom='NONE' GROUP BY 1,2,3)
  SELECT o_cc, round(max(mu) FILTER (ot='B' AND bt='B') - max(mu) FILTER (ot='B' AND bt='C'),2) BB_minus_BC, round(max(mu) FILTER (ot='C' AND bt='B') - max(mu) FILTER (ot='C' AND bt='C'),2) CB_minus_CC,
  round(max(mu) FILTER (ot='B' AND bt='C') - max(mu) FILTER (ot='C' AND bt='C'),2) BC_minus_CC FROM m WHERE o_cc IN (SELECT o_cc FROM p GROUP BY 1 ORDER BY count(*) DESC LIMIT 15) GROUP BY 1""", 15)
q("Std of ln(amount) within (sender country, party pair) cells", """SELECT ORDERING_TYPE||'->'||BENEFICIARY_TYPE pr, round(avg(sd),3) avg_sd FROM (SELECT o_cc, ORDERING_TYPE, BENEFICIARY_TYPE, stddev(ln(USD_AMOUNT)) sd FROM p WHERE anom='NONE' GROUP BY 1,2,3 HAVING count(*)>5000) GROUP BY 1""")
q("Variance explained of ln(amount): sender country + party pair", """WITH c AS (SELECT o_cc, ORDERING_TYPE, BENEFICIARY_TYPE, avg(ln(USD_AMOUNT)) mu FROM p WHERE anom='NONE' GROUP BY 1,2,3)
  SELECT round(1 - var_pop(ln(USD_AMOUNT)-mu)/var_pop(ln(USD_AMOUNT)),3) r2_country_pair FROM p JOIN c USING(o_cc, ORDERING_TYPE, BENEFICIARY_TYPE) WHERE anom='NONE'""")
q("Variance explained adding sender account", """WITH c AS (SELECT ORDERING_ACCOUNT, BENEFICIARY_TYPE, avg(ln(USD_AMOUNT)) mu FROM p WHERE anom='NONE' GROUP BY 1,2)
  SELECT round(1 - var_pop(ln(USD_AMOUNT)-mu)/var_pop(ln(USD_AMOUNT)),3) r2_account FROM p JOIN c USING(ORDERING_ACCOUNT, BENEFICIARY_TYPE) WHERE anom='NONE'""")
# 5. Endpoint-BIC swap: is it random?
q("First-hop mismatch rate by txn type / anomaly / party", """SELECT TRANSACTION_TYPE_CODE tt, round(avg((split_part(BIC8_PATH,';',1)<>ORDERING_BIC8)::int),4) first_mis, round(avg((split_part(BIC8_PATH,';',path_len)<>BENEFICIARY_BIC8)::int),4) last_mis FROM p GROUP BY 1""")
q("Romance rows: first/last mismatch", """SELECT round(avg((split_part(BIC8_PATH,';',1)<>ORDERING_BIC8)::int),4) first_mis, round(avg((split_part(BIC8_PATH,';',path_len)<>BENEFICIARY_BIC8)::int),4) last_mis FROM p WHERE anom='ROMANCE_SCAM'""")
q("Mismatched first hop: same bank number prefix (chars 1-4) as ordering BIC?", "SELECT round(avg((left(split_part(BIC8_PATH,';',1),4)=left(ORDERING_BIC8,4))::int),3) same_prefix FROM p WHERE split_part(BIC8_PATH,';',1)<>ORDERING_BIC8")
# 6. Accounts graph: do beneficiaries forward money? (pass-through chains)
q("Beneficiary accounts that later send: median delay & amount ratio", """WITH r AS (SELECT BENEFICIARY_ACCOUNT acct, min(EPOCH_SECONDS) t_in FROM p GROUP BY 1), s AS (SELECT ORDERING_ACCOUNT acct, min(EPOCH_SECONDS) t_out FROM p GROUP BY 1)
  SELECT count(*) both_roles, round(avg((t_out>t_in)::int),3) sends_after_receiving FROM r JOIN s USING(acct)""")
q("Account type consistency: receiving type == sending type for dual-role accounts", """WITH r AS (SELECT BENEFICIARY_ACCOUNT acct, any_value(BENEFICIARY_TYPE) rt FROM p GROUP BY 1), s AS (SELECT ORDERING_ACCOUNT acct, any_value(ORDERING_TYPE) st, any_value(o_cc) scc FROM p GROUP BY 1)
  SELECT round(avg((rt=st)::int),3) same_type, count(*) n FROM r JOIN s USING(acct)""")
q("Dual-role accounts: receiving BIC == sending BIC?", """WITH r AS (SELECT BENEFICIARY_ACCOUNT acct, any_value(BENEFICIARY_BIC8) rb FROM p GROUP BY 1), s AS (SELECT ORDERING_ACCOUNT acct, any_value(ORDERING_BIC8) sb FROM p GROUP BY 1)
  SELECT round(avg((rb=sb)::int),3) same_bic FROM r JOIN s USING(acct)""")
q("Beneficiary account receives from how many senders", "SELECT quantile_cont(k,[0.5,0.9,0.99,1]) q FROM (SELECT BENEFICIARY_ACCOUNT, count(DISTINCT ORDERING_ACCOUNT) k FROM p GROUP BY 1)")
