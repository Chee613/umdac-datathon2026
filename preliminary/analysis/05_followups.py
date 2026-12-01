"""Stage 3b: follow-ups on open questions from stage 3."""
from _db import q, con
con.execute("""CREATE TEMP TABLE hshare AS SELECT o_cc, hour(ts) h, count(*)*1.0/sum(count(*)) over (PARTITION BY o_cc) s FROM p GROUP BY 1,2""")
con.execute("""CREATE TEMP TABLE tz AS SELECT o_cc, ((arg_max(h, jump) - 8 + 36) % 24) - 12 AS off FROM
  (SELECT o_cc, h, s - lag(s) OVER (PARTITION BY o_cc ORDER BY h) jump FROM (SELECT * FROM hshare UNION ALL SELECT o_cc, h-24, s FROM hshare WHERE h=23)) GROUP BY 1""")
con.execute("CREATE TEMP TABLE l AS SELECT p.*, (hour(ts)-off+48)%24 lh, dayofweek(ts - to_hours(off)) ldow FROM p JOIN tz USING(o_cc)")
q("Local-hour profile, all senders (share %), after aligning on inferred offset", "SELECT lh, round(100.0*count(*)/sum(count(*)) over(),2) pct FROM l GROUP BY 1 ORDER BY 1", 24)
q("Local weekday profile (0=Sun)", "SELECT ldow, round(100.0*count(*)/sum(count(*)) over(),2) pct FROM l GROUP BY 1 ORDER BY 1")
q("Local business-hours share (08-18) and night (<06) by anomaly", "SELECT anom, round(avg((lh BETWEEN 8 AND 17)::int),3) biz, round(avg((lh<6)::int),3) night, round(avg((ldow IN (0,6))::int),3) wkend, count(*) n FROM l GROUP BY 1 ORDER BY 1")
q("Local hour of ROMANCE vs C->C normal", """SELECT lh, round(100.0*count(*) FILTER (anom='ROMANCE_SCAM')/sum(count(*) FILTER (anom='ROMANCE_SCAM')) over(),1) romance,
  round(100.0*count(*) FILTER (anom='NONE' AND ORDERING_TYPE='C')/sum(count(*) FILTER (anom='NONE' AND ORDERING_TYPE='C')) over(),1) normal_C FROM l GROUP BY 1 ORDER BY 1""", 24)

# Decimal precision -> fat finger mechanism
q("Decimal places of USD_AMOUNT by anomaly", """SELECT anom, round(avg((USD_AMOUNT*100 <> round(USD_AMOUNT*100))::int),3) more_than_2dp,
  round(avg((USD_AMOUNT = round(USD_AMOUNT))::int),3) whole, round(avg((USD_AMOUNT % 10 = 0)::int),3) mult10 FROM p GROUP BY 1 ORDER BY 1""")
q("FAT_FINGER sample with full precision", "SELECT CAST(USD_AMOUNT AS VARCHAR) amt, CURRENCY_CODE FROM p WHERE anom='FAT_FINGER_MISTAKE' LIMIT 30", 30)
q("FAT_FINGER: share above vs below sender median", """SELECT round(avg((f.USD_AMOUNT > b.m)::int),3) above, count(*) n FROM p f JOIN (SELECT ORDERING_ACCOUNT, median(USD_AMOUNT) m FROM p WHERE anom='NONE' GROUP BY 1) b USING(ORDERING_ACCOUNT) WHERE f.anom='FAT_FINGER_MISTAKE'""")
q("Amount quantiles: FAT_FINGER vs normal", """SELECT anom, quantile_cont(USD_AMOUNT,[0.05,0.25,0.5,0.75,0.95]) q FROM p WHERE anom IN ('NONE','FAT_FINGER_MISTAKE') GROUP BY 1""")

# Duplicate group structure
q("DUPLICATE: group sizes (same sender, beneficiary, amount)", """SELECT k, count(*) groups FROM (SELECT ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT, count(*) k FROM p WHERE anom='DUPLICATE_PAYMENT' GROUP BY 1,2,3) GROUP BY 1 ORDER BY 1""")
q("DUPLICATE: fields that differ inside a group", """SELECT round(avg((nd>1)::int),3) dur_differs, round(avg((np>1)::int),3) path_differs, round(avg((nt>1)::int),3) time_differs FROM
  (SELECT count(DISTINCT TOTAL_DURATION) nd, count(DISTINCT BIC8_PATH) np, count(DISTINCT EPOCH_SECONDS) nt FROM p WHERE anom='DUPLICATE_PAYMENT' GROUP BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT HAVING count(*)>1)""")
q("DUPLICATE: singletons (no twin in data) - party pair", """SELECT ORDERING_TYPE||'->'||BENEFICIARY_TYPE pr, count(*) FROM p d WHERE anom='DUPLICATE_PAYMENT' AND NOT EXISTS (SELECT 1 FROM p o WHERE o.ORDERING_ACCOUNT=d.ORDERING_ACCOUNT AND o.USD_AMOUNT=d.USD_AMOUNT AND o.EPOCH_SECONDS<>d.EPOCH_SECONDS) GROUP BY 1""")
q("DUPLICATE singletons: twin with same amount but different sender (C->C 'partner also paid')?", """SELECT count(*) FROM p d WHERE anom='DUPLICATE_PAYMENT' AND EXISTS (SELECT 1 FROM p o WHERE o.BENEFICIARY_ACCOUNT=d.BENEFICIARY_ACCOUNT AND o.USD_AMOUNT=d.USD_AMOUNT AND o.ORDERING_ACCOUNT<>d.ORDERING_ACCOUNT)""")
q("Normal exact twins: time gap (to contrast with duplicates)", """SELECT quantile_cont(dt,[0.1,0.5,0.9]) FROM (SELECT max(EPOCH_SECONDS)-min(EPOCH_SECONDS) dt FROM p WHERE anom='NONE' GROUP BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT HAVING count(*)>1)""")

# Party details country
con.execute("""CREATE TEMP TABLE d AS SELECT *, regexp_extract(ORDERING_TOKENS,'country_code:([A-Z]{2})',1) o_det, regexp_extract(BENEFICIARY_TOKENS,'country_code:([A-Z]{2})',1) b_det FROM p USING SAMPLE 1000000 ROWS""")
q("Details country vs BIC countries", """SELECT round(avg((o_det<>'')::int),3) o_has, round(avg((o_det=o_cc)::int),3) o_det_eq_obic, round(avg((b_det<>'')::int),3) b_has,
  round(avg((b_det=b_cc)::int),3) b_det_eq_bbic, round(avg((b_det=o_cc)::int),3) b_det_eq_obic, round(avg((b_det=o_det)::int),3) b_det_eq_odet FROM d""")
q("Beneficiary details country - top values", "SELECT b_det, count(*) n FROM d GROUP BY 1 ORDER BY 2 DESC", 15)
q("Beneficiary details country by beneficiary type", "SELECT BENEFICIARY_TYPE, round(avg((b_det=b_cc)::int),3) eq_bic, round(avg((b_det='')::int),3) missing FROM d GROUP BY 1")
q("Token vocabulary (ordering)", """SELECT tok, count(*) n FROM (SELECT unnest(regexp_extract_all(ORDERING_TOKENS,'<([a-z_]+)')) tok FROM d) GROUP BY 1 ORDER BY 2 DESC""", 30)
q("Token presence by ordering type", """SELECT ORDERING_TYPE, round(avg((ORDERING_TOKENS LIKE '%<business:%')::int),3) business, round(avg((ORDERING_TOKENS LIKE '%<company_keyword:%')::int),3) company_kw,
  round(avg((ORDERING_TOKENS LIKE '%<first_name:%')::int),3) first_name, round(avg((ORDERING_TOKENS LIKE '%<last_name:%')::int),3) last_name, round(avg((ORDERING_TOKENS LIKE '%<iban:%')::int),3) iban,
  round(avg((ORDERING_TOKENS LIKE '%<street:%')::int),3) street, round(avg((ORDERING_TOKENS LIKE '%<city:%')::int),3) city FROM d GROUP BY 1""")
q("Detail-line structure: '1/ 2/ 3/' structured format share by sender country (top 12)", """SELECT o_cc, round(avg((ORDERING_DETAILS LIKE '%'||chr(10)||'1/%')::int),3) structured, count(*) n FROM d GROUP BY 1 ORDER BY n DESC""", 12)
q("Structured format share by ordering type & anomaly", "SELECT anom, round(avg((ORDERING_DETAILS LIKE '%'||chr(10)||'1/%')::int),3) o_struct, round(avg((BENEFICIARY_DETAILS LIKE '%1/%')::int),3) b_struct FROM p WHERE anom<>'NONE' OR random()<0.02 GROUP BY 1 ORDER BY 1")

# CUSTOMER_RECALL profile vs normal
q("Profile by anomaly: duration, conversions, participants, home currency, new beneficiary", """SELECT anom, round(median(TOTAL_DURATION)) med_dur, round(avg(CURRENCY_CONVERSION_COUNT),2) conv, round(avg(PARTICIPANT_COUNT),2) parts,
  round(avg((CONTINUITY_QFLAG='N')::int),3) gap, round(avg((split_part(BIC8_PATH,';',1)<>ORDERING_BIC8)::int),3) first_mis, count(*) n FROM p GROUP BY 1 ORDER BY 1""")
q("CUSTOMER_RECALL: details text keywords", "SELECT replace(ORDERING_DETAILS,chr(10),' / ') o, replace(BENEFICIARY_DETAILS,chr(10),' / ') b FROM p WHERE anom='CUSTOMER_RECALL' LIMIT 8")
q("Anomaly share of payments to the 'risky' beneficiary countries (EG,CN,ID,IN,IQ,BD,PK)", """SELECT anom, round(avg((b_cc IN ('EG','ID','IQ','BD','PK','NG','SD','AO','MZ','NP','PH'))::int),3) risky_b, round(avg((o_cc IN ('EG','ID','IQ','BD','PK','NG','SD','AO','MZ','NP','PH'))::int),3) risky_o FROM p GROUP BY 1 ORDER BY 1""")
q("ACCOUNT_REPLACEMENT / CEO beneficiary account shared across many senders?", """SELECT anom, round(avg(k),2) senders_per_ben_acct, max(k) mx FROM (SELECT anom, BENEFICIARY_ACCOUNT, count(DISTINCT ORDERING_ACCOUNT) k FROM p WHERE anom IN ('ACCOUNT_REPLACEMENT_SCAM','CEO_SCAM','ROMANCE_SCAM') GROUP BY 1,2) GROUP BY 1""")
q("ACCOUNT_REPLACEMENT: amount vs sender's usual payment to that beneficiary type", """SELECT round(median(r.USD_AMOUNT/b.m),2) ratio FROM p r JOIN (SELECT ORDERING_ACCOUNT, median(USD_AMOUNT) m FROM p WHERE anom='NONE' GROUP BY 1) b USING(ORDERING_ACCOUNT) WHERE r.anom='ACCOUNT_REPLACEMENT_SCAM'""")
q("Do scam beneficiary accounts also receive normal payments?", """SELECT s.anom, round(avg(EXISTS (SELECT 1 FROM p o WHERE o.BENEFICIARY_ACCOUNT=s.BENEFICIARY_ACCOUNT AND o.anom='NONE')::int),3) also_normal FROM (SELECT DISTINCT anom, BENEFICIARY_ACCOUNT FROM p WHERE anom IN ('ACCOUNT_REPLACEMENT_SCAM','CEO_SCAM','ROMANCE_SCAM')) s GROUP BY 1""")
