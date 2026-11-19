"""Pass 3c: rule-based detectors scored against the labels, customer recall probes, person-level identity, per-capita activity."""
from _db import q, con
IBAN = "regexp_matches({c},'^_FAKE_[A-Z]{{2}}[0-9]{{2}}[0-9]{{4}}[0-9]+$')"

# ---------- A. Detectors built from the reconstructed rules ----------
con.execute("""CREATE TEMP TABLE w AS SELECT EPOCH_SECONDS t, USD_AMOUNT a, anom, TOTAL_DURATION d, BIC8_PATH path, ORDERING_ACCOUNT s, BENEFICIARY_ACCOUNT r,
  lag(EPOCH_SECONDS) OVER sra pt_sra, lead(EPOCH_SECONDS) OVER sra nt_sra,
  lag(EPOCH_SECONDS) OVER sr pt, lead(EPOCH_SECONDS) OVER sr nt, lag(USD_AMOUNT) OVER sr pa, lead(USD_AMOUNT) OVER sr na, lag(TOTAL_DURATION) OVER sr pd, lead(TOTAL_DURATION) OVER sr nd
  FROM p WINDOW sra AS (PARTITION BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT ORDER BY EPOCH_SECONDS), sr AS (PARTITION BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT ORDER BY EPOCH_SECONDS)""")
q("DETECTOR 1 duplicate: same sender, receiver and amount again within 2 hours", """SELECT count(*) flagged, count(*) FILTER (anom='DUPLICATE_PAYMENT') true_hits, round(100.0*count(*) FILTER (anom='DUPLICATE_PAYMENT')/count(*),2) precision_pct,
  round(100.0*count(*) FILTER (anom='DUPLICATE_PAYMENT')/(SELECT count(*) FROM p WHERE anom='DUPLICATE_PAYMENT'),2) recall_pct, count(*) FILTER (anom='NONE') unlabelled_lookalikes FROM w WHERE (t-pt_sra<=7200) OR (nt_sra-t<=7200)""")
q("DETECTOR 2 romance: same sender and receiver again within 1 hour, different amount, identical duration", """SELECT count(*) flagged, count(*) FILTER (anom='ROMANCE_SCAM') true_hits, round(100.0*count(*) FILTER (anom='ROMANCE_SCAM')/count(*),2) precision_pct,
  round(100.0*count(*) FILTER (anom='ROMANCE_SCAM')/(SELECT count(*) FROM p WHERE anom='ROMANCE_SCAM'),2) recall_pct, count(*) FILTER (anom='NONE') unlabelled_lookalikes FROM w WHERE (t-pt<=3600 AND a<>pa AND d=pd) OR (nt-t<=3600 AND a<>na AND d=nd)""")
q("What the unlabelled romance look-alikes are (if any)", "SELECT anom, count(*) FROM w WHERE ((t-pt<=3600 AND a<>pa AND d=pd) OR (nt-t<=3600 AND a<>na AND d=nd)) AND anom<>'ROMANCE_SCAM' GROUP BY 1")
con.execute("CREATE TEMP TABLE base AS SELECT ORDERING_ACCOUNT s, BENEFICIARY_TYPE bt, avg(log10(USD_AMOUNT)) mu, count(*) n FROM p WHERE anom='NONE' GROUP BY 1,2 HAVING count(*)>=10")
for thr in (2.0, 2.5, 3.0):
    q(f"DETECTOR 3 fat finger: amount more than {thr} decimal places from the sender's usual (senders with 10+ payments)", f"""SELECT count(*) flagged, count(*) FILTER (anom='FAT_FINGER_MISTAKE') true_hits, round(100.0*count(*) FILTER (anom='FAT_FINGER_MISTAKE')/count(*),1) precision_pct,
      round(100.0*count(*) FILTER (anom='FAT_FINGER_MISTAKE')/(SELECT count(*) FROM p WHERE anom='FAT_FINGER_MISTAKE'),1) recall_pct, count(*) FILTER (anom='CEO_SCAM') ceo_hits FROM p JOIN base ON base.s=ORDERING_ACCOUNT AND base.bt=BENEFICIARY_TYPE WHERE abs(log10(USD_AMOUNT)-mu)>{thr}""")
con.execute("CREATE TEMP TABLE bsz AS SELECT bic, percent_rank() OVER (ORDER BY n DESC) r FROM (SELECT BENEFICIARY_BIC8 bic, count(*) n FROM p GROUP BY 1)")
con.execute("CREATE TEMP TABLE clv AS SELECT o_cc cc, ntile(5) OVER (ORDER BY median(USD_AMOUNT)) qn FROM p WHERE ORDERING_TYPE='B' AND BENEFICIARY_TYPE='C' AND anom='NONE' GROUP BY 1 HAVING count(*)>=1000")
con.execute("CREATE TEMP TABLE firsts AS SELECT ORDERING_ACCOUNT s, BENEFICIARY_ACCOUNT r, count(*) k FROM p GROUP BY 1,2")
q("DETECTOR 4 scam destination: receiver in a lowest-wealth-fifth country AND at a bank outside the top 10% AND paid only once by this sender", """SELECT count(*) flagged, count(*) FILTER (anom IN ('CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM','ROMANCE_SCAM')) true_hits, round(100.0*count(*) FILTER (anom IN ('CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM','ROMANCE_SCAM'))/count(*),1) precision_pct,
  round(100.0*count(*) FILTER (anom IN ('CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM'))/(SELECT count(*) FROM p WHERE anom IN ('CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM')),1) recall_ceo_invoice_pct, round((count(*) FILTER (anom IN ('CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM','ROMANCE_SCAM'))*1.0/count(*))/0.000407) lift_vs_base_rate
  FROM p JOIN clv ON clv.cc=b_cc JOIN bsz ON bsz.bic=BENEFICIARY_BIC8 JOIN firsts f ON f.s=ORDERING_ACCOUNT AND f.r=BENEFICIARY_ACCOUNT WHERE clv.qn=1 AND bsz.r>0.10 AND f.k=1""")
q("Scam rate by each condition alone (per 100k payments)", """SELECT 'lowest-wealth-fifth receiver country' k, round(1e5*avg((anom IN ('CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM','ROMANCE_SCAM'))::int),1) per100k, count(*) n FROM p JOIN clv ON clv.cc=b_cc WHERE qn=1
  UNION ALL SELECT 'receiver bank outside top 10%', round(1e5*avg((anom IN ('CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM','ROMANCE_SCAM'))::int),1), count(*) FROM p JOIN bsz ON bsz.bic=BENEFICIARY_BIC8 WHERE r>0.10
  UNION ALL SELECT 'all payments', round(1e5*avg((anom IN ('CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM','ROMANCE_SCAM'))::int),1), count(*) FROM p""")

# ---------- B. Customer recall probes ----------
con.execute("CREATE TEMP TABLE rc AS SELECT BENEFICIARY_ACCOUNT acct, count(*) n FROM p GROUP BY 1")
con.execute("CREATE TEMP TABLE sn AS SELECT ORDERING_ACCOUNT acct, count(*) n FROM p GROUP BY 1")
q("Per anomaly type: receiver is a one-receipt account / receiver also sends / sender's activity (median payments)", """SELECT anom, count(*) n, round(avg((rc.n=1)::int),3) receiver_seen_once, round(avg((s2.acct IS NOT NULL)::int),3) receiver_is_customer, round(median(sn.n)) sender_median_payments, round(avg((sn.n<10)::int),3) sender_under_10
  FROM (SELECT * FROM p WHERE anom<>'NONE' UNION ALL (SELECT * FROM p WHERE anom='NONE' USING SAMPLE 300000 ROWS)) x JOIN rc ON rc.acct=BENEFICIARY_ACCOUNT JOIN sn ON sn.acct=ORDERING_ACCOUNT LEFT JOIN sn s2 ON s2.acct=BENEFICIARY_ACCOUNT GROUP BY 1 ORDER BY 1""")
q("Money sent back? a later payment from the receiver to the sender (any amount / same amount)", """SELECT x.anom, count(*) n, round(avg(EXISTS(SELECT 1 FROM p o WHERE o.ORDERING_ACCOUNT=x.BENEFICIARY_ACCOUNT AND o.BENEFICIARY_ACCOUNT=x.ORDERING_ACCOUNT AND o.EPOCH_SECONDS>x.EPOCH_SECONDS)::int),4) any_return,
  round(avg(EXISTS(SELECT 1 FROM p o WHERE o.ORDERING_ACCOUNT=x.BENEFICIARY_ACCOUNT AND o.BENEFICIARY_ACCOUNT=x.ORDERING_ACCOUNT AND o.EPOCH_SECONDS>x.EPOCH_SECONDS AND o.USD_AMOUNT=x.USD_AMOUNT)::int),4) same_amount_return
  FROM (SELECT * FROM p WHERE anom IN ('CUSTOMER_RECALL','FAT_FINGER_MISTAKE','DUPLICATE_PAYMENT') UNION ALL (SELECT * FROM p WHERE anom='NONE' USING SAMPLE 100000 ROWS)) x GROUP BY 1 ORDER BY 1""")
q("Anomaly counts per week vs that week's share of all payments (index 100 = proportional)", """SELECT anom, """ + ", ".join(f"round(100*avg((date_trunc('week',ts)=TIMESTAMP '{d}')::int)/{s}) w{d[5:7]}{d[8:]}" for d, s in [('2023-05-08', 0.0500), ('2023-06-19', 0.1198), ('2023-07-03', 0.0500), ('2023-07-24', 0.0942)]) + " FROM p WHERE anom<>'NONE' GROUP BY 1 ORDER BY 1")
q("Customer recall rate by sender type / route type / speed (per 100k)", """SELECT 'B sender' k, round(1e5*avg((anom='CUSTOMER_RECALL')::int),2) per100k FROM p WHERE ORDERING_TYPE='B' UNION ALL SELECT 'C sender', round(1e5*avg((anom='CUSTOMER_RECALL')::int),2) FROM p WHERE ORDERING_TYPE='C'
  UNION ALL SELECT 'Direct', round(1e5*avg((anom='CUSTOMER_RECALL')::int),2) FROM p WHERE TRANSACTION_TYPE_CODE='Direct' UNION ALL SELECT 'Indirect', round(1e5*avg((anom='CUSTOMER_RECALL')::int),2) FROM p WHERE TRANSACTION_TYPE_CODE='Indirect'
  UNION ALL SELECT 'Covered', round(1e5*avg((anom='CUSTOMER_RECALL')::int),2) FROM p WHERE TRANSACTION_TYPE_CODE='Covered' UNION ALL SELECT 'hidden link', round(1e5*avg((anom='CUSTOMER_RECALL')::int),2) FROM p WHERE has_gap
  UNION ALL SELECT 'no hidden link', round(1e5*avg((anom='CUSTOMER_RECALL')::int),2) FROM p WHERE NOT has_gap""")
q("Covered payments: anomaly mix vs all payments (per 100k)", "SELECT TRANSACTION_TYPE_CODE tt, " + ", ".join(f"round(1e5*avg((anom='{a}')::int),2) {a.split('_')[0].lower()}" for a in ['CUSTOMER_RECALL', 'FAT_FINGER_MISTAKE', 'DUPLICATE_PAYMENT', 'CEO_SCAM', 'ACCOUNT_REPLACEMENT_SCAM', 'ROMANCE_SCAM']) + " FROM p GROUP BY 1")

# ---------- C. Person-level identity inside account numbers ----------
con.execute(f"""CREATE TEMP TABLE blocks AS SELECT cc, min(sr) first, max(sr) last, count(*) accts FROM (SELECT o_cc cc, TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT) sr FROM (SELECT DISTINCT ORDERING_ACCOUNT, o_cc FROM p WHERE {IBAN.format(c='ORDERING_ACCOUNT')})) GROUP BY 1 HAVING count(*)>=200""")
con.execute(f"""CREATE TEMP TABLE ro AS SELECT BENEFICIARY_ACCOUNT acct, TRY_CAST(substr(BENEFICIARY_ACCOUNT,15) AS BIGINT) sr, any_value(b_cc) bank_cc, any_value(BENEFICIARY_TYPE) typ, count(*) n,
  any_value(regexp_extract(BENEFICIARY_TOKENS,'country_code:([A-Z]{{2}})',1)) FILTER (BENEFICIARY_TOKENS LIKE '%country_code:%') det_cc
  FROM p WHERE {IBAN.format(c='BENEFICIARY_ACCOUNT')} AND BENEFICIARY_ACCOUNT NOT IN (SELECT acct FROM sn) GROUP BY 1""")
q("Receive-only accounts: the serial falls in country X's customer block -> does the address text say country X?", """SELECT round(avg((ro.det_cc=b.cc)::int),4) text_country_equals_block_country, round(avg((ro.bank_cc=b.cc)::int),4) bank_country_equals_block_country, count(*) accounts FROM ro JOIN blocks b ON ro.sr BETWEEN b.first AND b.last WHERE ro.det_cc IS NOT NULL""")
q("Same serial at several banks: how many accounts per person-serial (receive-only)", "SELECT least(k,8) accounts_per_serial, count(*) serials FROM (SELECT sr, count(*) k FROM ro GROUP BY 1) GROUP BY 1 ORDER BY 1")
q("Same serial: is the party type always the same? (serials with >=4 accounts)", "SELECT round(avg((kt=1)::int),4) one_type, count(*) serials, round(avg(pc),3) consumer_share FROM (SELECT count(DISTINCT typ) kt, avg((typ='C')::int) pc FROM ro GROUP BY sr HAVING count(*)>=4)")
q("One person-serial, its accounts at different banks (example)", """SELECT acct, bank_cc, typ, n FROM ro WHERE sr=(SELECT sr FROM ro GROUP BY 1 HAVING count(*) BETWEEN 5 AND 7 LIMIT 1) LIMIT 7""")
q("Texts of that person across banks", """SELECT replace(BENEFICIARY_DETAILS,chr(10),' | ') det FROM p WHERE BENEFICIARY_ACCOUNT IN (SELECT acct FROM ro WHERE sr=(SELECT sr FROM ro GROUP BY 1 HAVING count(*) BETWEEN 5 AND 7 LIMIT 1)) LIMIT 7""")
q("Is the serial of a customer (sender) also used by receive-only accounts at other banks?", f"""SELECT round(avg((sr IN (SELECT sr FROM ro))::int),3) share_of_customers_with_extra_accounts, count(*) customers FROM (SELECT DISTINCT TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT) sr FROM p WHERE {IBAN.format(c='ORDERING_ACCOUNT')})""")

# ---------- D. Population, activity and wealth ----------
con.execute("""CREATE TEMP TABLE pop AS SELECT b.cc, b.last-b.first+1 pop, b.accts, s.sent, s.amt FROM blocks b JOIN (SELECT o_cc cc, count(*) sent, median(USD_AMOUNT) FILTER (ORDERING_TYPE='B' AND BENEFICIARY_TYPE='C') amt FROM p WHERE anom='NONE' GROUP BY 1) s USING(cc)""")
q("IBAN countries: customer block size ('population'), share ever sending, payments per head, typical B->C amount", "SELECT cc, pop, round(accts*1.0/pop,2) active_share, round(sent*1.0/pop,1) payments_per_head, round(amt) bc_amount FROM pop ORDER BY pop DESC", 30)
q("Rank correlation: payments per head vs typical amount; active share vs typical amount", """SELECT round(corr(r1,r2),2) per_head_vs_amount, round(corr(r3,r2),2) active_share_vs_amount, count(*) countries FROM (SELECT rank() OVER (ORDER BY sent*1.0/pop) r1, rank() OVER (ORDER BY amt) r2, rank() OVER (ORDER BY accts*1.0/pop) r3 FROM pop)""")
q("Total serial span covered by IBAN-country blocks vs the full 0-999,999 range", "SELECT sum(pop) in_iban_blocks, round(sum(pop)/1e6,3) share FROM pop")

# ---------- E. Small extras ----------
con.execute("""CREATE TEMP TABLE jump AS SELECT o_cc, arg_max(h, j) jh FROM (SELECT o_cc, h, s - lag(s) OVER (PARTITION BY o_cc ORDER BY h) j FROM
  (SELECT o_cc, h, s FROM (SELECT o_cc, hour(ts) h, count(*)*1.0/sum(count(*)) over (PARTITION BY o_cc) s FROM p GROUP BY 1,2) UNION ALL SELECT o_cc, h-24, s FROM (SELECT o_cc, hour(ts) h, count(*)*1.0/sum(count(*)) over (PARTITION BY o_cc) s FROM p GROUP BY 1,2) WHERE h=23)) GROUP BY 1""")
q("Local-hour profile: business vs consumer senders (share %, clean rows)", """SELECT lh, round(100.0*count(*) FILTER (ot='B')/sum(count(*) FILTER (ot='B')) over(),2) B, round(100.0*count(*) FILTER (ot='C')/sum(count(*) FILTER (ot='C')) over(),2) C FROM
  (SELECT (hour(ts)+7-jh+48)%24 lh, ORDERING_TYPE ot FROM p JOIN jump USING(o_cc) WHERE split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND anom='NONE') GROUP BY 1 ORDER BY 1""", 24)
con.execute("""CREATE TEMP TABLE fxs AS SELECT CURRENCY_CODE c, CAST(ts AS DATE) dt, mode(round(USD_AMOUNT/1000,4)) rate FROM p WHERE (CURRENCY_CODE='EUR' AND USD_AMOUNT BETWEEN 1050 AND 1260) OR (CURRENCY_CODE='GBP' AND USD_AMOUNT BETWEEN 1150 AND 1420) OR (CURRENCY_CODE='CHF' AND USD_AMOUNT BETWEEN 1150 AND 1380) GROUP BY 1,2""")
q("Daily rate changes: correlation between currencies", """WITH ch AS (SELECT c, dt, ln(rate/lag(rate) OVER (PARTITION BY c ORDER BY dt)) x FROM fxs)
  SELECT round(corr(e.x,g.x),2) eur_gbp, round(corr(e.x,s.x),2) eur_chf, round(corr(g.x,s.x),2) gbp_chf, count(*) n_days FROM (SELECT * FROM ch WHERE c='EUR') e JOIN (SELECT * FROM ch WHERE c='GBP') g USING(dt) JOIN (SELECT * FROM ch WHERE c='CHF') s USING(dt)""")
con.execute("""CREATE TEMP TABLE nd AS SELECT ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, o_cc, b_cc, (TRANSACTION_TYPE_CODE='Covered')::int cov FROM p WHERE PARTICIPANT_COUNT>=3 AND NOT has_gap AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',path_len)=BENEFICIARY_BIC8""")
for name, keys in [("sender bank + receiver bank", "ob,bb"), ("sender bank + receiver country", "ob,b_cc"), ("sender country + receiver bank", "o_cc,bb"), ("sender bank only", "ob"), ("receiver bank only", "bb")]:
    q(f"Cover method purity when grouping by {name} (groups >=30 non-direct payments)", f"SELECT round(sum(n) FILTER (s=0 OR s=1)*1.0/sum(n),4) share_in_pure_groups, count(*) groups FROM (SELECT avg(cov) s, count(*) n FROM nd GROUP BY {keys} HAVING count(*)>=30)")
