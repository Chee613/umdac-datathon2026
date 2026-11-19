"""Pass 3d: tighten the detectors with the 'copy' fingerprint and audit the unlabelled look-alikes."""
from _db import q, con
con.execute("""CREATE TEMP TABLE w AS SELECT EPOCH_SECONDS t, USD_AMOUNT a, anom, TOTAL_DURATION d, BIC8_PATH path, ORDERING_ACCOUNT s, BENEFICIARY_ACCOUNT r, CURRENCY_CODE ccy,
  lag(EPOCH_SECONDS) OVER sr pt, lead(EPOCH_SECONDS) OVER sr nt, lag(USD_AMOUNT) OVER sr pa, lead(USD_AMOUNT) OVER sr na, lag(TOTAL_DURATION) OVER sr pd, lead(TOTAL_DURATION) OVER sr nd, lag(BIC8_PATH) OVER sr pp, lead(BIC8_PATH) OVER sr np,
  count(*) OVER (PARTITION BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT) pair_n
  FROM p WINDOW sr AS (PARTITION BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT ORDER BY EPOCH_SECONDS)""")
def score(title, cond, label, total_sql):
    q(title, f"""SELECT count(*) flagged, count(*) FILTER (anom='{label}') true_hits, round(100.0*count(*) FILTER (anom='{label}')/count(*),2) precision_pct,
      round(100.0*count(*) FILTER (anom='{label}')/({total_sql}),2) recall_pct, count(*) FILTER (anom='NONE') unlabelled FROM w WHERE {cond}""")
tot = lambda l: f"SELECT count(*) FROM p WHERE anom='{l}'"
dupA = "((t-pt<=7200 AND a=pa) OR (nt-t<=7200 AND a=na))"
dupB = "((t-pt<=7200 AND a=pa AND d=pd AND path=pp) OR (nt-t<=7200 AND a=na AND d=nd AND path=np))"
score("Duplicate v1: same pair + same amount within 2h", dupA, 'DUPLICATE_PAYMENT', tot('DUPLICATE_PAYMENT'))
score("Duplicate v2: v1 + identical route and identical duration", dupB, 'DUPLICATE_PAYMENT', tot('DUPLICATE_PAYMENT'))
romA = "((t-pt<=3600 AND a<>pa AND d=pd AND path=pp) OR (nt-t<=3600 AND a<>na AND d=nd AND path=np))"
romB = romA + " AND pair_n<=8"
score("Romance v2: same pair within 1h, different amount, identical route and duration", romA, 'ROMANCE_SCAM', tot('ROMANCE_SCAM'))
score("Romance v3: v2 + the pair has at most 8 payments in total", romB, 'ROMANCE_SCAM', tot('ROMANCE_SCAM'))
q("Unlabelled duplicate look-alikes (v1 but not labelled): who are they?", f"""SELECT count(*) n, round(avg((pair_n>=50)::int),3) from_very_busy_pairs, round(avg((a%100=0)::int),3) round_100, round(avg((ccy='USD')::int),3) usd,
  round(avg(((d=pd AND path=pp) OR (d=nd AND path=np))::int),3) also_same_route_and_duration, round(median(pair_n)) median_pair_payments FROM w WHERE {dupA} AND anom='NONE'""")
q("Unlabelled look-alikes that are exact copies (same amount, route, duration within 2h): a sample", f"SELECT s, r, a, d, t, pair_n FROM w WHERE {dupB} AND anom='NONE' ORDER BY s, t LIMIT 10", 10)
q("Unlabelled romance look-alikes (v2): pair size", f"SELECT CASE WHEN pair_n<=8 THEN 'a <=8' WHEN pair_n<=100 THEN 'b 9-100' ELSE 'c >100' END pair_payments, count(*) n, round(median(d)) med_duration FROM w WHERE {romA} AND anom='NONE' GROUP BY 1 ORDER BY 1")
q("Cover method inside non-direct payments: scams vs others", """SELECT CASE WHEN anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM') THEN 'scam' WHEN anom='NONE' THEN 'normal' ELSE 'mistake' END k, count(*) non_direct, count(*) FILTER (TRANSACTION_TYPE_CODE='Covered') covered, round(100.0*count(*) FILTER (TRANSACTION_TYPE_CODE='Covered')/count(*),2) covered_pct FROM p WHERE PARTICIPANT_COUNT>=3 GROUP BY 1""")
q("Scam rows: direct share and hidden-link share vs normal", """SELECT CASE WHEN anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM') THEN 'scam' WHEN anom='NONE' THEN 'normal' ELSE 'mistake' END k, round(100*avg((PARTICIPANT_COUNT=2)::int),1) direct_pct, round(100*avg(has_gap::int),1) hidden_link_pct,
  round(100*avg((split_part(BIC8_PATH,';',1)<>ORDERING_BIC8)::int),2) start_elsewhere_pct, round(100*avg((split_part(BIC8_PATH,';',path_len)<>BENEFICIARY_BIC8)::int),2) end_elsewhere_pct FROM p GROUP BY 1""")
q("Start/end elsewhere by scam type", "SELECT anom, count(*) n, round(100*avg((split_part(BIC8_PATH,';',1)<>ORDERING_BIC8)::int),2) start_elsewhere_pct, round(100*avg((split_part(BIC8_PATH,';',path_len)<>BENEFICIARY_BIC8)::int),2) end_elsewhere_pct FROM p WHERE anom<>'NONE' GROUP BY 1 ORDER BY 1")
q("Romance victims by country (distinct sender accounts), top 14", "SELECT o_cc, count(DISTINCT ORDERING_ACCOUNT) victims FROM p WHERE anom='ROMANCE_SCAM' GROUP BY 1 ORDER BY 2 DESC", 14)
q("Persons vs accounts among receive-only IBAN receivers", """SELECT count(*) accounts, count(DISTINCT substr(acct,9,2)||substr(acct,15)) persons FROM (SELECT DISTINCT BENEFICIARY_ACCOUNT acct FROM p WHERE regexp_matches(BENEFICIARY_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$') AND BENEFICIARY_ACCOUNT NOT IN (SELECT ORDERING_ACCOUNT FROM p))""")
q("Payments to the same PERSON (check digits + serial) vs the same ACCOUNT: repeat share among receive-only IBAN receipts", """WITH x AS (SELECT ORDERING_ACCOUNT s, BENEFICIARY_ACCOUNT acct, substr(BENEFICIARY_ACCOUNT,9,2)||substr(BENEFICIARY_ACCOUNT,15) person FROM p WHERE regexp_matches(BENEFICIARY_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$') AND BENEFICIARY_ACCOUNT NOT IN (SELECT ORDERING_ACCOUNT FROM p))
  SELECT count(*) receipts, round(1-count(DISTINCT (s,acct))*1.0/count(*),4) repeat_by_account, round(1-count(DISTINCT (s,person))*1.0/count(*),4) repeat_by_person, count(DISTINCT person) persons, round(count(*)*1.0/count(DISTINCT person),1) receipts_per_person FROM x""")
