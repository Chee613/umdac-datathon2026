"""Deep dive 4: bank delay model detail, exact FX rounding, account graph, text tokens, anomaly mechanics."""
from _db import q, con
con.execute("""CREATE TEMP TABLE c AS SELECT ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, PARTICIPANT_COUNT pc, TOTAL_DURATION d, anom, b_cc
  FROM p WHERE NOT has_gap AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',path_len)=BENEFICIARY_BIC8""")
con.execute("CREATE TEMP TABLE d2 AS SELECT * FROM c WHERE pc=2")

# ---------- S1. Bank delay detail ----------
con.execute("CREATE TEMP TABLE rs AS SELECT ob b, quantile_cont(d,0.05) q05, median(d) md, count(*) n FROM d2 GROUP BY 1 HAVING count(*)>=100")
con.execute("CREATE TEMP TABLE rr AS SELECT bb b, quantile_cont(d,0.05) q05, median(d) md, count(*) n FROM d2 GROUP BY 1 HAVING count(*)>=100")
q("Same bank: slow as sender vs slow as receiver (q05>100s)", "SELECT rs.q05>100 slow_as_sender, rr.q05>100 slow_as_receiver, count(*) banks FROM rs JOIN rr USING(b) GROUP BY 1,2 ORDER BY 1,2")
q("Variance of log duration explained (direct payments)", """SELECT
  (SELECT round(1-avg(v*n)/ (SELECT var_pop(ln(d)) FROM d2) / avg(n),3) FROM (SELECT var_pop(ln(d)) v, count(*) n FROM d2 GROUP BY ob,bb HAVING count(*)>=50)) by_bank_pair,
  (SELECT round(1-sum(v*n)/sum(n)/(SELECT var_pop(ln(d)) FROM d2),3) FROM (SELECT var_pop(ln(d)) v, count(*) n FROM d2 GROUP BY b_cc)) by_receiver_country""")
q("Within one bank pair: spread of duration (p90/p10), fast pairs vs slow pairs", """SELECT slow, round(median(r),2) med_p90_over_p10, count(*) pairs FROM (SELECT median(d)>200 slow, quantile_cont(d,0.9)/quantile_cont(d,0.1) r FROM d2 GROUP BY ob,bb HAVING count(*)>=100) GROUP BY 1""")
q("Slow banks: typical delay differs by bank (median duration of slow sender banks, log2 bins)", "SELECT floor(log2(md)) bin, count(*) banks FROM rs WHERE q05>100 GROUP BY 1 ORDER BY 1", 12)
q("Scam beneficiary banks vs normal: bank size decile (1=smallest) of the receiving bank", """WITH sz AS (SELECT bb b, ntile(10) OVER (ORDER BY count(*)) dec FROM c GROUP BY 1)
  SELECT CASE WHEN anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM') THEN 'scam' WHEN anom='NONE' THEN 'normal' ELSE 'mistake' END k, round(avg((dec<=8)::int),3) small_or_mid_bank, round(avg((dec=10)::int),3) top_decile_bank, count(*) n FROM c JOIN sz ON sz.b=bb GROUP BY 1""")

# ---------- S2. Exact FX rounding (EUR, precise daily rate from the 100,000-EUR spike) ----------
con.execute("""CREATE TEMP TABLE fx6 AS SELECT CAST(ts AS DATE) dt, mode(round(USD_AMOUNT/100000,6)) rate, count(*) n FROM p WHERE CURRENCY_CODE='EUR' AND USD_AMOUNT BETWEEN 108000 AND 124000 GROUP BY 1""")
q("EUR payments under $50k: shape in euros after dividing by that day's rate", """SELECT round(100*avg((abs(e-round(e))<0.006)::int),1) whole_euros, round(100*avg((abs(e/100-round(e/100))<0.00007)::int),1) multiple_of_100, round(100*avg((abs(e/1000-round(e/1000))<0.000007)::int),1) multiple_of_1000, count(*) n
  FROM (SELECT USD_AMOUNT/rate e FROM p JOIN fx6 ON fx6.dt=CAST(ts AS DATE) WHERE CURRENCY_CODE='EUR' AND USD_AMOUNT<50000 AND anom='NONE')""")
q("Same measure for USD payments under $50k (for comparison)", "SELECT round(100*avg((USD_AMOUNT%1=0)::int),1) whole, round(100*avg((USD_AMOUNT%100=0)::int),1) k100, round(100*avg((USD_AMOUNT%1000=0)::int),1) k1000 FROM p WHERE CURRENCY_CODE='USD' AND USD_AMOUNT<50000 AND anom='NONE'")

# ---------- S3. Account graph ----------
q("Top receiving accounts", """SELECT BENEFICIARY_ACCOUNT acct, count(*) n, count(DISTINCT ORDERING_ACCOUNT) senders, count(DISTINCT BENEFICIARY_TYPE) types, any_value(BENEFICIARY_TYPE) t, any_value(b_cc) cc, round(median(USD_AMOUNT)) med FROM p GROUP BY 1 ORDER BY 2 DESC""", 6)
q("Top sending accounts", """SELECT ORDERING_ACCOUNT acct, count(*) n, count(DISTINCT BENEFICIARY_ACCOUNT) receivers, any_value(ORDERING_TYPE) t, any_value(o_cc) cc, round(median(USD_AMOUNT)) med FROM p GROUP BY 1 ORDER BY 2 DESC""", 6)
q("Concentration: share of payments sent by the top 1% / 10% of sender accounts", """SELECT round(sum(n) FILTER (r<=0.01)/sum(n),3) top1pct, round(sum(n) FILTER (r<=0.10)/sum(n),3) top10pct FROM (SELECT n, percent_rank() OVER (ORDER BY n DESC) r FROM (SELECT count(*) n FROM p GROUP BY ORDERING_ACCOUNT))""")
q("Payments per sender account: quantiles by type", "SELECT t, quantile_cont(n,[0.5,0.9,0.99,1]) q, count(*) accts FROM (SELECT any_value(ORDERING_TYPE) t, count(*) n FROM p GROUP BY ORDERING_ACCOUNT) GROUP BY 1")
q("Receiver accounts: distinct types seen per account (accounts with >=5 receipts)", "SELECT k, count(*) accts FROM (SELECT count(DISTINCT BENEFICIARY_TYPE) k FROM p GROUP BY BENEFICIARY_ACCOUNT HAVING count(*)>=5) GROUP BY 1")
q("Receiver accounts: distinct detail texts per account (accounts with >=5 receipts)", "SELECT least(k,6) k, count(*) accts FROM (SELECT count(DISTINCT BENEFICIARY_DETAILS) k FROM p GROUP BY BENEFICIARY_ACCOUNT HAVING count(*)>=5) GROUP BY 1 ORDER BY 1")
q("Sender accounts: distinct detail texts per account (>=5 payments)", "SELECT least(k,6) k, count(*) accts FROM (SELECT count(DISTINCT ORDERING_DETAILS) k FROM p GROUP BY ORDERING_ACCOUNT HAVING count(*)>=5) GROUP BY 1 ORDER BY 1")
q("One receiving account, its different texts (example)", """SELECT BENEFICIARY_TYPE t, replace(BENEFICIARY_DETAILS,chr(10),' | ') det FROM p WHERE BENEFICIARY_ACCOUNT=(SELECT BENEFICIARY_ACCOUNT FROM p GROUP BY 1 HAVING count(*) BETWEEN 6 AND 9 LIMIT 1) LIMIT 6""")
q("One sending account, its texts over time (example)", """SELECT ORDERING_TYPE t, replace(ORDERING_DETAILS,chr(10),' | ') det FROM p WHERE ORDERING_ACCOUNT=(SELECT ORDERING_ACCOUNT FROM p GROUP BY 1 HAVING count(*) BETWEEN 6 AND 9 LIMIT 1) LIMIT 6""")
con.execute("""CREATE TEMP TABLE rp AS SELECT EPOCH_SECONDS t, USD_AMOUNT a, anom,
  lag(EPOCH_SECONDS) OVER w pt, lag(USD_AMOUNT) OVER w pa FROM p WHERE anom='NONE' WINDOW w AS (PARTITION BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT ORDER BY EPOCH_SECONDS)""")
q("Repeat payments to the same receiver: share of all normal payments", "SELECT round(avg((pt IS NOT NULL)::int),4) repeat_share, count(*) FILTER (pt IS NOT NULL) n FROM rp")
q("Repeat payments: gap since the previous one (days)", """SELECT CASE WHEN g<1 THEN 'a <1d' WHEN g<6 THEN 'b 1-6d' WHEN g<8 THEN 'c 6-8d (weekly)' WHEN g<13 THEN 'd 8-13d' WHEN g<15 THEN 'e 13-15d (fortnight)' WHEN g<27 THEN 'f 15-27d' WHEN g<32 THEN 'g 27-32d (monthly)' ELSE 'h >32d' END gap, count(*) n,
  round(avg((a=pa)::int),3) same_amount, round(median(a/pa),2) med_ratio FROM (SELECT (t-pt)/86400.0 g, a, pa FROM rp WHERE pt IS NOT NULL) GROUP BY 1 ORDER BY 1""")

# ---------- S5. Money chains: does a receiver pass the money on? ----------
con.execute("CREATE TEMP TABLE outp AS SELECT ORDERING_ACCOUNT acct, EPOCH_SECONDS t, USD_AMOUNT a FROM p")
con.execute("""CREATE TEMP TABLE inc AS SELECT BENEFICIARY_ACCOUNT acct, EPOCH_SECONDS t, USD_AMOUNT a, anom FROM p WHERE anom<>'NONE'
  UNION ALL (SELECT BENEFICIARY_ACCOUNT, EPOCH_SECONDS, USD_AMOUNT, anom FROM p WHERE anom='NONE' AND BENEFICIARY_ACCOUNT IN (SELECT ORDERING_ACCOUNT FROM p) USING SAMPLE 400000 ROWS)""")
q("After receiving money: is there an outgoing payment of a similar amount (+-5%) within 24h? vs the 24h BEFORE (chance level)", """SELECT anom, count(*) receipts,
  round(avg(EXISTS(SELECT 1 FROM outp o WHERE o.acct=i.acct AND o.t>i.t AND o.t<=i.t+86400 AND o.a BETWEEN i.a*0.95 AND i.a*1.05)::int),4) forwarded_after,
  round(avg(EXISTS(SELECT 1 FROM outp o WHERE o.acct=i.acct AND o.t<i.t AND o.t>=i.t-86400 AND o.a BETWEEN i.a*0.95 AND i.a*1.05)::int),4) similar_before,
  round(avg(EXISTS(SELECT 1 FROM outp o WHERE o.acct=i.acct AND o.t>i.t AND o.t<=i.t+86400)::int),4) any_out_after FROM inc i GROUP BY 1 ORDER BY 1""")

# ---------- S6. Text tokens by anomaly ----------
toks = ['stop_word','finance_word','other_word','numerical','country_name','separator','truncation']
for side in ['ORDERING','BENEFICIARY']:
    q(f"{side} tokens by anomaly (share of rows containing the token)", "SELECT anom, " + ", ".join(f"round(avg(({side}_TOKENS LIKE '%<{t}%')::int),3) {t}" for t in toks) +
      f", round(avg(len({side}_DETAILS))) len, round(avg(len({side}_DETAILS)-len(replace({side}_DETAILS,chr(10),''))),2) breaks FROM p WHERE anom<>'NONE' OR EPOCH_SECONDS%50=0 GROUP BY 1 ORDER BY 1")
q("Account number appears in the first line of the details text", """SELECT anom, round(avg((contains(BENEFICIARY_DETAILS, substr(BENEFICIARY_ACCOUNT,7)))::int),3) benef_acct_in_text, round(avg((contains(ORDERING_DETAILS, substr(ORDERING_ACCOUNT,7)))::int),3) sender_acct_in_text FROM p WHERE anom<>'NONE' OR EPOCH_SECONDS%50=0 GROUP BY 1 ORDER BY 1""")
q("Beneficiary first line starts with '//' or '/' or other", "SELECT anom, round(avg((BENEFICIARY_DETAILS LIKE '//%')::int),3) dbl, round(avg((BENEFICIARY_DETAILS LIKE '/%' AND BENEFICIARY_DETAILS NOT LIKE '//%')::int),3) single, round(avg((BENEFICIARY_DETAILS NOT LIKE '/%')::int),3) none FROM p WHERE anom<>'NONE' OR EPOCH_SECONDS%50=0 GROUP BY 1 ORDER BY 1")
q("Structured '1/ 2/ 3/' address format: per sender bank share (banks >=2000 payments), histogram", "SELECT floor(s*10)/10 bin, count(*) banks FROM (SELECT avg((ORDERING_DETAILS LIKE '%'||chr(10)||'1/%')::int) s FROM p GROUP BY ORDERING_BIC8 HAVING count(*)>=2000) GROUP BY 1 ORDER BY 1", 12)
q("Structured format: per sender ACCOUNT (>=30 payments), histogram", "SELECT floor(s*10)/10 bin, count(*) accts FROM (SELECT avg((ORDERING_DETAILS LIKE '%'||chr(10)||'1/%')::int) s FROM p GROUP BY ORDERING_ACCOUNT HAVING count(*)>=30) GROUP BY 1 ORDER BY 1", 12)

# ---------- S7. Fat finger mechanism ----------
q("USD-currency rows: trailing zeros of the amount in cents (0, 1, 2+)", """SELECT anom, count(*) n, round(avg((z=0)::int),3) tz0, round(avg((z=1)::int),3) tz1, round(avg((z>=2)::int),3) tz2plus FROM
  (SELECT anom, len(CAST(CAST(round(USD_AMOUNT*100) AS BIGINT) AS VARCHAR)) - len(rtrim(CAST(CAST(round(USD_AMOUNT*100) AS BIGINT) AS VARCHAR),'0')) z FROM p WHERE CURRENCY_CODE='USD' AND anom IN ('NONE','FAT_FINGER_MISTAKE')) GROUP BY 1""")
con.execute("CREATE TEMP TABLE base AS SELECT ORDERING_ACCOUNT, BENEFICIARY_TYPE, avg(log10(USD_AMOUNT)) mu, count(*) n FROM p WHERE anom='NONE' GROUP BY 1,2 HAVING count(*)>=10")
q("Spread of log10(amount) around the sender's own usual level: normal vs fat finger", """SELECT anom, count(*) n, round(avg(log10(USD_AMOUNT)-mu),3) mean_shift, round(stddev(log10(USD_AMOUNT)-mu),3) sd FROM p JOIN base USING(ORDERING_ACCOUNT, BENEFICIARY_TYPE) WHERE anom IN ('NONE','FAT_FINGER_MISTAKE','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM','CUSTOMER_RECALL','DUPLICATE_PAYMENT') GROUP BY 1 ORDER BY 1""")
q("Fat finger: shift vs sender's usual level, half-decade bins (share %)", """SELECT round((log10(USD_AMOUNT)-mu)*2)/2 shift, count(*) n FROM p JOIN base USING(ORDERING_ACCOUNT, BENEFICIARY_TYPE) WHERE anom='FAT_FINGER_MISTAKE' GROUP BY 1 ORDER BY 1""", 30)

# ---------- S8. Romance detail ----------
con.execute("""CREATE TEMP TABLE rom AS SELECT *, row_number() OVER w seq, USD_AMOUNT/lag(USD_AMOUNT) OVER w growth, EPOCH_SECONDS-lag(EPOCH_SECONDS) OVER w gap, count(*) OVER (PARTITION BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT) k
  FROM p WHERE anom='ROMANCE_SCAM' WINDOW w AS (PARTITION BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT ORDER BY EPOCH_SECONDS)""")
q("Romance: step-to-step growth factor quantiles", "SELECT quantile_cont(growth,[0.05,0.25,0.5,0.75,0.95]) q, round(avg((growth>1)::int),3) share_increasing FROM rom WHERE growth IS NOT NULL")
q("Romance: growth factor by step", "SELECT seq, round(median(growth),2) med_growth, count(*) n FROM rom WHERE growth IS NOT NULL GROUP BY 1 ORDER BY 1")
q("Romance: growth of the LAST payment vs earlier ones", "SELECT seq=k is_last, round(median(growth),2) med, count(*) n FROM rom WHERE growth IS NOT NULL GROUP BY 1")
q("Romance: time between payments (seconds) quantiles and whole-sequence span (minutes)", "SELECT quantile_cont(gap,[0.1,0.5,0.9,0.99]) gap_s, (SELECT quantile_cont(s/60.0,[0.1,0.5,0.9]) FROM (SELECT max(EPOCH_SECONDS)-min(EPOCH_SECONDS) s FROM rom GROUP BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT)) span_min FROM rom WHERE gap IS NOT NULL")
q("Romance: same route and duration within a pair?", "SELECT round(avg((np=1)::int),3) same_path, round(avg((nd=1)::int),3) same_duration FROM (SELECT count(DISTINCT BIC8_PATH) np, count(DISTINCT TOTAL_DURATION) nd FROM rom GROUP BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT)")
q("Romance victims: normal payments by the same account (history)", "SELECT quantile_cont(coalesce(n,0),[0.1,0.5,0.9]) q, round(avg((n IS NULL)::int),3) no_history FROM (SELECT DISTINCT ORDERING_ACCOUNT FROM rom) v LEFT JOIN (SELECT ORDERING_ACCOUNT, count(*) n FROM p WHERE anom='NONE' GROUP BY 1) h USING(ORDERING_ACCOUNT)")
q("Romance first payment vs the victim's own usual amount", "SELECT round(median(r.USD_AMOUNT/m),3) first_over_usual, round(median(l.USD_AMOUNT/m),2) last_over_usual FROM rom r JOIN rom l ON l.ORDERING_ACCOUNT=r.ORDERING_ACCOUNT AND l.BENEFICIARY_ACCOUNT=r.BENEFICIARY_ACCOUNT AND l.seq=l.k JOIN (SELECT ORDERING_ACCOUNT, median(USD_AMOUNT) m FROM p WHERE anom='NONE' GROUP BY 1) b ON b.ORDERING_ACCOUNT=r.ORDERING_ACCOUNT WHERE r.seq=1")

# ---------- S9. CEO / account replacement detail ----------
q("CEO: absolute amount quantiles & roundness", "SELECT quantile_cont(USD_AMOUNT,[0.05,0.25,0.5,0.75,0.95]) q, round(avg((USD_AMOUNT%1000=0)::int),3) k1000 FROM p WHERE anom='CEO_SCAM'")
q("CEO: shift vs sender's usual level, half-decade bins", "SELECT round((log10(USD_AMOUNT)-mu)*2)/2 shift, count(*) n FROM p JOIN base USING(ORDERING_ACCOUNT, BENEFICIARY_TYPE) WHERE anom='CEO_SCAM' GROUP BY 1 ORDER BY 1", 24)
q("CEO: by beneficiary type, median amount and ratio to normal B->x median", "SELECT BENEFICIARY_TYPE, count(*) n, round(median(USD_AMOUNT)) med FROM p WHERE anom='CEO_SCAM' GROUP BY 1")
q("Scam receiving accounts: how many receipts in total and how many are scams", """SELECT k, round(avg(tot),1) avg_receipts, round(avg(scam*1.0/tot),3) scam_share, count(*) accts FROM (SELECT BENEFICIARY_ACCOUNT, max(anom) FILTER (anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM')) k, count(*) tot, count(*) FILTER (anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM')) scam FROM p GROUP BY 1 HAVING count(*) FILTER (anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM'))>0) GROUP BY 1""")
q("Scam accounts used by more than one scam type", "SELECT k, count(*) FROM (SELECT count(DISTINCT anom) k FROM p WHERE anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM') GROUP BY BENEFICIARY_ACCOUNT) GROUP BY 1")
