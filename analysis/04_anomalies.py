"""Stage 3: anomaly mechanics. Each anomaly row is compared with the same sender's normal behaviour."""
from _db import q, con

# local-time offset per sender country: UTC hour with the biggest jump in share = local 08:00
con.execute("""CREATE TEMP TABLE hshare AS SELECT o_cc, hour(ts) h, count(*)*1.0/sum(count(*)) over (PARTITION BY o_cc) s FROM p GROUP BY 1,2""")
con.execute("""CREATE TEMP TABLE tz AS SELECT o_cc, ((arg_max(h, jump) - 8 + 36) % 24) - 12 AS off FROM
  (SELECT o_cc, h, s - lag(s) OVER (PARTITION BY o_cc ORDER BY h) jump FROM (SELECT * FROM hshare UNION ALL SELECT o_cc, h-24, s FROM hshare WHERE h=23)) GROUP BY 1""")
q("Inferred UTC offsets (sample)", "SELECT o_cc, off FROM tz WHERE o_cc IN ('US','GB','DE','CN','JP','AU','BR','AE','IN','SG','RU','CA')", 20)

# account baseline from normal rows
con.execute("""CREATE TEMP TABLE base AS SELECT ORDERING_ACCOUNT, median(USD_AMOUNT) med_amt, count(*) n_norm FROM p WHERE anom='NONE' GROUP BY 1""")
con.execute("""CREATE TEMP TABLE a AS SELECT p.*, b.med_amt, b.n_norm, (hour(ts)+t.off+24)%24 lh FROM p LEFT JOIN base b USING(ORDERING_ACCOUNT) LEFT JOIN tz t USING(o_cc) WHERE anom<>'NONE'""")
q("Amount / sender's normal median (log10 bins)", """SELECT anom, round(median(log10(USD_AMOUNT/med_amt)),2) med_log_ratio,
  round(avg((USD_AMOUNT/med_amt>10)::int),3) gt10x, round(avg(n_norm IS NULL)::int,3) no_baseline, count(*) n FROM a GROUP BY 1 ORDER BY 1""")
q("Local hour of anomalies vs normal (share in 08-18 local)", """SELECT anom, round(avg((lh BETWEEN 8 AND 18)::int),3) business_hours, round(avg((lh<6)::int),3) night FROM a GROUP BY 1
  UNION ALL SELECT 'NONE', round(avg((((hour(ts)+off+24)%24) BETWEEN 8 AND 18)::int),3), round(avg((((hour(ts)+off+24)%24)<6)::int),3) FROM p JOIN tz USING(o_cc) USING SAMPLE 500000 ROWS ORDER BY 1""")
q("Weekday of anomalies (UTC, 0=Sun) share %", """SELECT anom, round(100*avg((dayofweek(ts)=1)::int),1) mon, round(100*avg((dayofweek(ts)=5)::int),1) fri, round(100*avg((dayofweek(ts) IN (0,6))::int),1) wkend FROM p GROUP BY 1 ORDER BY 1""")
q("Anomaly rate by currency = sender home? and cross-border", """SELECT (o_cc=b_cc) domestic, anom, count(*) n FROM p WHERE anom<>'NONE' GROUP BY 1,2 ORDER BY 2,1""", 20)

# FAT FINGER: ratio to account baseline
q("FAT_FINGER: log10(amount / sender median) histogram", """SELECT round(log10(USD_AMOUNT/med_amt)) r, count(*) n FROM a WHERE anom='FAT_FINGER_MISTAKE' GROUP BY 1 ORDER BY 1""")
q("FAT_FINGER sample rows", "SELECT USD_AMOUNT, CURRENCY_CODE, round(med_amt,2) med, ORDERING_TYPE, BENEFICIARY_TYPE FROM a WHERE anom='FAT_FINGER_MISTAKE' LIMIT 15")
q("FAT_FINGER: is there a twin payment (same sender+beneficiary) at amount/100, /1000?", """SELECT round(log10(f.USD_AMOUNT/o.USD_AMOUNT),1) r, count(*) n, round(median(o.EPOCH_SECONDS-f.EPOCH_SECONDS)) med_dt FROM a f JOIN p o
  ON o.ORDERING_ACCOUNT=f.ORDERING_ACCOUNT AND o.BENEFICIARY_ACCOUNT=f.BENEFICIARY_ACCOUNT AND o.EPOCH_SECONDS<>f.EPOCH_SECONDS WHERE f.anom='FAT_FINGER_MISTAKE' GROUP BY 1 ORDER BY 2 DESC""", 15)

# DUPLICATE: find the original
q("DUPLICATE: matching earlier row (same sender, beneficiary, amount)", """SELECT count(DISTINCT d.EPOCH_SECONDS||d.ORDERING_ACCOUNT) dups_with_match, (SELECT count(*) FROM a WHERE anom='DUPLICATE_PAYMENT') total,
  round(median(d.EPOCH_SECONDS-o.EPOCH_SECONDS)) med_dt_s, min(d.EPOCH_SECONDS-o.EPOCH_SECONDS) min_dt, max(d.EPOCH_SECONDS-o.EPOCH_SECONDS) max_dt,
  round(avg((o.BIC8_PATH=d.BIC8_PATH)::int),3) same_path, round(avg((o.CURRENCY_CODE=d.CURRENCY_CODE)::int),3) same_ccy, any_value(o.anom) orig_label
  FROM a d JOIN p o ON o.ORDERING_ACCOUNT=d.ORDERING_ACCOUNT AND o.BENEFICIARY_ACCOUNT=d.BENEFICIARY_ACCOUNT AND o.USD_AMOUNT=d.USD_AMOUNT AND o.EPOCH_SECONDS<d.EPOCH_SECONDS
  WHERE d.anom='DUPLICATE_PAYMENT'""")
q("DUPLICATE: time-gap distribution (log10 seconds)", """SELECT floor(log10(greatest(d.EPOCH_SECONDS-o.EPOCH_SECONDS,1))) b, count(*) n FROM a d JOIN p o ON o.ORDERING_ACCOUNT=d.ORDERING_ACCOUNT AND o.BENEFICIARY_ACCOUNT=d.BENEFICIARY_ACCOUNT AND o.USD_AMOUNT=d.USD_AMOUNT AND o.EPOCH_SECONDS<d.EPOCH_SECONDS WHERE d.anom='DUPLICATE_PAYMENT' GROUP BY 1 ORDER BY 1""")
q("DUPLICATE: label of the original", """SELECT o.anom, count(*) FROM a d JOIN p o ON o.ORDERING_ACCOUNT=d.ORDERING_ACCOUNT AND o.BENEFICIARY_ACCOUNT=d.BENEFICIARY_ACCOUNT AND o.USD_AMOUNT=d.USD_AMOUNT AND o.EPOCH_SECONDS<d.EPOCH_SECONDS WHERE d.anom='DUPLICATE_PAYMENT' GROUP BY 1""")
q("Baseline: how often does a NORMAL row have an exact same-sender/beneficiary/amount twin?", """SELECT count(*) FROM (SELECT ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT FROM p WHERE anom='NONE' GROUP BY ALL HAVING count(*)>1)""")

# ROMANCE: repeated pairs
q("ROMANCE: payments per (sender, beneficiary) pair", """SELECT k, count(*) pairs FROM (SELECT ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, count(*) k FROM p WHERE anom='ROMANCE_SCAM' GROUP BY 1,2) GROUP BY 1 ORDER BY 1""", 30)
q("ROMANCE: victims per scammer account & scammers per victim", """SELECT (SELECT avg(k) FROM (SELECT BENEFICIARY_ACCOUNT, count(DISTINCT ORDERING_ACCOUNT) k FROM p WHERE anom='ROMANCE_SCAM' GROUP BY 1)) victims_per_scammer,
  (SELECT avg(k) FROM (SELECT ORDERING_ACCOUNT, count(DISTINCT BENEFICIARY_ACCOUNT) k FROM p WHERE anom='ROMANCE_SCAM' GROUP BY 1)) scammers_per_victim""")
q("ROMANCE: amount by sequence number within pair", """SELECT seq, count(*) n, round(median(USD_AMOUNT),1) med, round(median(USD_AMOUNT/med_amt),2) ratio_to_own_median FROM
  (SELECT *, row_number() OVER (PARTITION BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT ORDER BY EPOCH_SECONDS) seq FROM a WHERE anom='ROMANCE_SCAM') GROUP BY 1 ORDER BY 1""", 25)
q("ROMANCE: interval between successive payments (days)", """SELECT quantile_cont(dt/86400.0,[0.1,0.25,0.5,0.75,0.9]) q FROM
  (SELECT EPOCH_SECONDS - lag(EPOCH_SECONDS) OVER (PARTITION BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT ORDER BY EPOCH_SECONDS) dt FROM p WHERE anom='ROMANCE_SCAM') WHERE dt IS NOT NULL""")
q("ROMANCE: does the scammer pay onward (beneficiary also sends)?", """SELECT round(avg((r.BENEFICIARY_ACCOUNT IN (SELECT ORDERING_ACCOUNT FROM p))::int),3) beneficiary_also_sends FROM (SELECT DISTINCT BENEFICIARY_ACCOUNT FROM p WHERE anom='ROMANCE_SCAM') r""")
q("ROMANCE: first-payment ratio vs C->C normal median", "SELECT round(median(USD_AMOUNT),1) FROM p WHERE anom='NONE' AND ORDERING_TYPE='C' AND BENEFICIARY_TYPE='C'")
q("ROMANCE: top beneficiary countries", "SELECT b_cc, count(*) n FROM p WHERE anom='ROMANCE_SCAM' GROUP BY 1 ORDER BY 2 DESC", 12)
q("ROMANCE: top ordering countries", "SELECT o_cc, count(*) n FROM p WHERE anom='ROMANCE_SCAM' GROUP BY 1 ORDER BY 2 DESC", 12)

# CEO
q("CEO: beneficiary new for this sender? (seen before in normal rows)", """SELECT round(avg(EXISTS (SELECT 1 FROM p o WHERE o.ORDERING_ACCOUNT=c.ORDERING_ACCOUNT AND o.BENEFICIARY_ACCOUNT=c.BENEFICIARY_ACCOUNT AND o.EPOCH_SECONDS<c.EPOCH_SECONDS)::int),3) seen_before FROM a c WHERE anom='CEO_SCAM'""")
q("CEO: log10(amount/sender median) histogram", "SELECT round(log10(USD_AMOUNT/med_amt),0) r, count(*) n FROM a WHERE anom='CEO_SCAM' GROUP BY 1 ORDER BY 1")
q("CEO: cross-border share & beneficiary country vs sender", "SELECT round(avg((o_cc<>b_cc)::int),3) cross_border, count(DISTINCT b_cc) b_ctry FROM p WHERE anom='CEO_SCAM'")
q("CEO: top beneficiary countries", "SELECT b_cc, count(*) n FROM p WHERE anom='CEO_SCAM' GROUP BY 1 ORDER BY 2 DESC", 12)
q("CEO: payments per CEO beneficiary account", "SELECT k, count(*) FROM (SELECT BENEFICIARY_ACCOUNT, count(*) k FROM p WHERE anom='CEO_SCAM' GROUP BY 1) GROUP BY 1 ORDER BY 1")

# ACCOUNT REPLACEMENT: beneficiary name reused with a different account
con.execute("""CREATE TEMP TABLE bn AS SELECT *, split_part(BENEFICIARY_DETAILS, chr(10), 2) bname FROM p""")
q("ACCOUNT_REPLACEMENT: same sender paid same beneficiary NAME before, but a different account?", """SELECT round(avg(EXISTS (SELECT 1 FROM bn o WHERE o.ORDERING_ACCOUNT=r.ORDERING_ACCOUNT AND o.bname=r.bname AND o.BENEFICIARY_ACCOUNT<>r.BENEFICIARY_ACCOUNT)::int),3) name_seen_other_acct,
  round(avg(EXISTS (SELECT 1 FROM bn o WHERE o.ORDERING_ACCOUNT=r.ORDERING_ACCOUNT AND o.BENEFICIARY_ACCOUNT=r.BENEFICIARY_ACCOUNT AND o.EPOCH_SECONDS<>r.EPOCH_SECONDS)::int),3) acct_seen
  FROM bn r WHERE anom='ACCOUNT_REPLACEMENT_SCAM'""")
q("ACCOUNT_REPLACEMENT sample: beneficiary BIC country vs details country", """SELECT b_cc, regexp_extract(BENEFICIARY_TOKENS,'<country_code:([A-Z]{2})>',1) det_cc, BENEFICIARY_ACCOUNT, replace(BENEFICIARY_DETAILS,chr(10),' / ') det FROM p WHERE anom='ACCOUNT_REPLACEMENT_SCAM' LIMIT 8""")
q("Beneficiary BIC country == details country code, by anomaly", """SELECT anom, round(avg((b_cc=regexp_extract(BENEFICIARY_TOKENS,'<country_code:([A-Z]{2})>',1))::int),3) bic_eq_details,
  round(avg((o_cc=regexp_extract(ORDERING_TOKENS,'<country_code:([A-Z]{2})>',1))::int),3) o_bic_eq_details, count(*) n FROM p WHERE anom<>'NONE' OR random()<0.02 GROUP BY 1 ORDER BY 1""")
q("Beneficiary account IBAN country == BIC country, by anomaly", """SELECT anom, round(avg((regexp_extract(BENEFICIARY_ACCOUNT,'^_FAKE_([A-Z]{2})[0-9]{2}',1)=b_cc)::int),3) iban_eq_bic,
  round(avg(regexp_matches(BENEFICIARY_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}')::int),3) is_iban FROM p WHERE anom<>'NONE' OR random()<0.02 GROUP BY 1 ORDER BY 1""")

# CUSTOMER_RECALL (undocumented)
q("CUSTOMER_RECALL: related rows from same sender within 30 days", """SELECT o.anom, count(*) n, round(median(r.EPOCH_SECONDS-o.EPOCH_SECONDS)) med_dt, round(avg((o.USD_AMOUNT=r.USD_AMOUNT)::int),3) same_amt, round(avg((o.BENEFICIARY_ACCOUNT=r.BENEFICIARY_ACCOUNT)::int),3) same_ben
  FROM a r JOIN p o ON o.ORDERING_ACCOUNT=r.ORDERING_ACCOUNT AND abs(o.EPOCH_SECONDS-r.EPOCH_SECONDS)<30*86400 AND o.EPOCH_SECONDS<>r.EPOCH_SECONDS WHERE r.anom='CUSTOMER_RECALL' GROUP BY 1 ORDER BY 2 DESC""")
q("CUSTOMER_RECALL: same-sender+beneficiary+amount twin?", """SELECT count(*) n, round(median(r.EPOCH_SECONDS-o.EPOCH_SECONDS)) med_dt, any_value(o.anom) lbl FROM a r JOIN p o ON o.ORDERING_ACCOUNT=r.ORDERING_ACCOUNT AND o.BENEFICIARY_ACCOUNT=r.BENEFICIARY_ACCOUNT AND o.USD_AMOUNT=r.USD_AMOUNT AND o.EPOCH_SECONDS<>r.EPOCH_SECONDS WHERE r.anom='CUSTOMER_RECALL'""")
q("CUSTOMER_RECALL: duration & amount ratio", "SELECT round(median(TOTAL_DURATION)) dur, round(median(USD_AMOUNT/med_amt),2) ratio, round(avg((BENEFICIARY_ACCOUNT IN (SELECT BENEFICIARY_ACCOUNT FROM p WHERE anom IN ('CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM','ROMANCE_SCAM')))::int),3) to_scam_acct FROM a WHERE anom='CUSTOMER_RECALL'")
q("CUSTOMER_RECALL sample", "SELECT ts, USD_AMOUNT, CURRENCY_CODE, ORDERING_TYPE||'->'||BENEFICIARY_TYPE pr, o_cc, b_cc, round(med_amt) med, n_norm FROM a WHERE anom='CUSTOMER_RECALL' LIMIT 10")
q("Anomaly rows per sender account (multi-anomaly senders?)", "SELECT k, count(*) FROM (SELECT ORDERING_ACCOUNT, count(DISTINCT anom) k FROM p WHERE anom<>'NONE' GROUP BY 1) GROUP BY 1")
q("Anomaly timing within data window (by month)", "SELECT strftime(ts,'%Y-%m') m, anom, count(*) FROM p WHERE anom<>'NONE' GROUP BY 1,2 ORDER BY 2,1", 40)
