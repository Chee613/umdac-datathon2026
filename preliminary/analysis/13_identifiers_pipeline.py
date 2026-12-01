"""Pass 3a: what is hidden inside the identifiers, and in which order does the generator apply its steps?"""
from _db import q, con

# ---------- A. IBAN anatomy ----------
con.execute("""CREATE TEMP TABLE acc AS
  SELECT acct, any_value(bic) bic, any_value(typ) typ, sum(n_out) n_out, sum(n_in) n_in FROM (
    SELECT ORDERING_ACCOUNT acct, any_value(ORDERING_BIC8) bic, any_value(ORDERING_TYPE) typ, count(*) n_out, 0 n_in FROM p GROUP BY 1
    UNION ALL SELECT BENEFICIARY_ACCOUNT, any_value(BENEFICIARY_BIC8), NULL, 0, count(*) FROM p GROUP BY 1) GROUP BY 1""")
con.execute("""CREATE TEMP TABLE ib AS SELECT *, substr(acct,7,2) icc, substr(acct,11,4) ibank, TRY_CAST(substr(acct,15) AS BIGINT) serial, len(acct)-6 ilen
  FROM acc WHERE regexp_matches(acct,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')""")
q("Accounts in total / IBAN-style", "SELECT (SELECT count(*) FROM acc) accounts, count(*) iban_accounts, count(DISTINCT ilen) distinct_lengths, min(ilen) len_min, max(ilen) len_max FROM ib")
q("IBAN country = bank country? IBAN bank digits = bank number?", "SELECT round(avg((icc=substr(bic,5,2))::int),4) country_match, round(avg((ibank=left(bic,4))::int),4) bank_number_match, count(*) n FROM ib")
q("Serial number: range and uniqueness", "SELECT min(serial) mn, max(serial) mx, count(*) accounts, count(DISTINCT serial) distinct_serials FROM ib")
q("Serial blocks by IBAN country (ordered by first serial)", "SELECT icc, min(serial) first, max(serial) last, count(*) seen, max(serial)-min(serial)+1 width, round(count(*)*1.0/(max(serial)-min(serial)+1),3) density FROM ib GROUP BY 1 HAVING count(*)>=300 ORDER BY 2", 45)
q("Do blocks overlap? (next country's first serial minus this country's last)", """SELECT count(*) FILTER (gap>0) clean_boundaries, count(*) FILTER (gap<=0) overlapping, count(*) n FROM (SELECT lead(first) OVER (ORDER BY first)-last gap FROM (SELECT icc, min(serial) first, max(serial) last FROM ib GROUP BY 1 HAVING count(*)>=300))""")
q("Within a country block: is the serial tied to activity? (rank correlation of serial with payments sent, senders only)", """SELECT icc, round(corr(ln(serial-first+1), ln(n_out)),3) corr_log, count(*) n FROM (SELECT *, min(serial) OVER (PARTITION BY icc) first FROM ib) WHERE n_out>0 AND icc IN ('DE','FR','GB','CH','IT','LU') GROUP BY 1""")
q("Within the DE block: type and activity by serial decile", """SELECT dec, round(avg((typ='B')::int),3) business_share, round(avg(n_out),1) avg_sent, round(avg(n_in),1) avg_recv, round(avg((n_out=0)::int),3) receive_only, count(*) n FROM (SELECT *, ntile(10) OVER (ORDER BY serial) dec FROM ib WHERE icc='DE') GROUP BY 1 ORDER BY 1""")
q("Serial vs bank inside DE: is the block sorted by bank?", "SELECT round(corr(serial, CAST(ibank AS INT)),3) corr_serial_bank FROM ib WHERE icc='DE'")
q("Global: accounts seen per serial slot (how many accounts never transact?)", "SELECT round(count(*)*1.0/(max(serial)-min(serial)+1),3) share_of_serials_seen FROM ib")

# ---------- B. BIC anatomy ----------
con.execute("CREATE TEMP TABLE bics AS SELECT bic, count(*) n FROM (SELECT ORDERING_BIC8 bic FROM p UNION ALL SELECT BENEFICIARY_BIC8 FROM p) GROUP BY 1")
q("BIC: characters 7-8 per country (top countries)", "SELECT substr(bic,5,2) cc, string_agg(DISTINCT substr(bic,7,2), ',') suffixes, count(*) banks, max(CAST(left(bic,4) AS INT)) max_number FROM bics GROUP BY 1 ORDER BY sum(n) DESC", 24)
q("Countries with more than one suffix", "SELECT count(*) FILTER (k>1) multi, count(*) countries FROM (SELECT count(DISTINCT substr(bic,7,2)) k FROM bics GROUP BY substr(bic,5,2))")
q("Is the bank number a size rank? (US, correlation of log volume with log bank number)", "SELECT substr(bic,5,2) cc, round(corr(ln(n), ln(CAST(left(bic,4) AS INT))),3) r, count(*) banks FROM bics WHERE substr(bic,5,2) IN ('US','GB','DE','CH','FR') GROUP BY 1")
q("Bank size distribution: share of volume in top 1% / 10% of banks", "SELECT round(sum(n) FILTER (r<=0.01)/sum(n),3) top1, round(sum(n) FILTER (r<=0.10)/sum(n),3) top10, count(*) banks FROM (SELECT n, percent_rank() OVER (ORDER BY n DESC) r FROM bics)")
q("Pareto tail of account activity: accounts sending at least k payments", "SELECT k, count(*) FILTER (n_out>=k) accounts FROM acc, (SELECT unnest([1,10,100,1000,10000]) k) GROUP BY 1 ORDER BY 1")

# ---------- C. Which bank is the 'true' one when ORDERING_BIC8 != first hop? ----------
q("Swapped-start rows with an IBAN sender: the IBAN's bank number equals ...", """SELECT round(avg((substr(ORDERING_ACCOUNT,11,4)=left(ORDERING_BIC8,4))::int),4) ordering_bic, round(avg((substr(ORDERING_ACCOUNT,11,4)=left(split_part(BIC8_PATH,';',1),4))::int),4) first_hop, count(*) n
  FROM p WHERE split_part(BIC8_PATH,';',1)<>ORDERING_BIC8 AND regexp_matches(ORDERING_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')""")
q("Swapped rows: replacement bank chosen by size? (share that is a top-10% bank; all-payment baseline in 2nd row)", """SELECT 'replacement bank' k, round(avg((r<=0.10)::int),3) top10_share FROM (SELECT split_part(BIC8_PATH,';',1) b FROM p WHERE split_part(BIC8_PATH,';',1)<>ORDERING_BIC8) x JOIN (SELECT bic, percent_rank() OVER (ORDER BY n DESC) r FROM bics) y ON y.bic=x.b
  UNION ALL SELECT 'any sender bank', round(avg((r<=0.10)::int),3) FROM (SELECT ORDERING_BIC8 b FROM p USING SAMPLE 500000 ROWS) x JOIN (SELECT bic, percent_rank() OVER (ORDER BY n DESC) r FROM bics) y ON y.bic=x.b""")

# ---------- D. Order of steps: speed ----------
con.execute("""CREATE TEMP TABLE c AS SELECT ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, PARTICIPANT_COUNT pc, TOTAL_DURATION d FROM p WHERE NOT has_gap AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',path_len)=BENEFICIARY_BIC8""")
con.execute("CREATE TEMP TABLE bk AS SELECT b, quantile_cont(d,0.05)>100 slow FROM (SELECT ob b, d FROM c WHERE pc=2 UNION ALL SELECT bb, d FROM c WHERE pc=2) GROUP BY 1 HAVING count(*)>=50")
q("Swapped-start direct rows where the stated bank and the path bank differ in speed (receiver fast): which one sets the duration?", """SELECT so.slow stated_bank_slow, sp.slow path_bank_slow, count(*) n, round(avg((TOTAL_DURATION>200)::int),3) payment_slow, round(median(TOTAL_DURATION)) med
  FROM p JOIN bk so ON so.b=ORDERING_BIC8 JOIN bk sp ON sp.b=split_part(BIC8_PATH,';',1) JOIN bk sr ON sr.b=BENEFICIARY_BIC8
  WHERE PARTICIPANT_COUNT=2 AND NOT has_gap AND split_part(BIC8_PATH,';',1)<>ORDERING_BIC8 AND split_part(BIC8_PATH,';',2)=BENEFICIARY_BIC8 AND NOT sr.slow AND so.slow<>sp.slow GROUP BY 1,2""")
q("Hidden-link direct rows (A;...;B): duration by number of slow banks, vs clean rows", """SELECT has_gap, (sa.slow::int+sb.slow::int) nslow, count(*) n, round(median(TOTAL_DURATION)) med FROM p JOIN bk sa ON sa.b=ORDERING_BIC8 JOIN bk sb ON sb.b=BENEFICIARY_BIC8
  WHERE PARTICIPANT_COUNT=2 AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',path_len)=BENEFICIARY_BIC8 GROUP BY 1,2 ORDER BY 2,1""")

# ---------- E. Order of steps: conversions ----------
con.execute("CREATE TEMP TABLE home AS SELECT o_cc cc, arg_max(CURRENCY_CODE, n) hc FROM (SELECT o_cc, CURRENCY_CODE, count(*) n FROM p GROUP BY 1,2) GROUP BY 1")
con.execute("""CREATE TEMP TABLE gh AS WITH s AS (SELECT EPOCH_SECONDS*1000+hash(BIC8_PATH)%1000 rid, CURRENCY_CONVERSION_COUNT c, has_gap, ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, split_part(BIC8_PATH,';',1) first, string_split(BIC8_PATH,';') arr FROM p WHERE has_gap OR split_part(BIC8_PATH,';',1)<>ORDERING_BIC8 USING SAMPLE 600000 ROWS),
  u AS (SELECT rid, c, has_gap, ob, first, unnest(arr) b, generate_subscripts(arr,1) i FROM s)
  SELECT u.*, h.hc FROM u LEFT JOIN home h ON h.cc=substr(b,5,2) WHERE b<>'...'""")
con.execute("""CREATE TEMP TABLE gz AS SELECT rid, any_value(c) c, any_value(has_gap) has_gap, any_value(ob) ob, any_value(first) first,
  sum(CASE WHEN prev IS NOT NULL AND prev<>hc THEN 1 ELSE 0 END) vis FROM (SELECT *, lag(hc) OVER (PARTITION BY rid ORDER BY i) prev FROM gh) GROUP BY rid""")
q("Hidden-link rows: conversion count vs currency borders among the VISIBLE banks", "SELECT CASE WHEN c=vis THEN 'equal' WHEN c>vis THEN 'more conversions than visible borders' ELSE 'fewer' END k, count(*) n, round(100.0*count(*)/sum(count(*)) over(),2) pct FROM gz WHERE has_gap GROUP BY 1 ORDER BY 2 DESC")
q("Swapped-start rows (no gap): conversions follow the path, or the stated bank?", """SELECT round(avg((c=vis)::int),4) match_path, round(avg((c = vis + (CASE WHEN ho.hc<>hp.hc THEN 1 ELSE 0 END))::int),4) match_if_stated_bank_prepended, count(*) n
  FROM gz JOIN home ho ON ho.cc=substr(ob,5,2) JOIN home hp ON hp.cc=substr(first,5,2) WHERE NOT has_gap""")
q("Swapped-start rows where stated bank and path bank are in different currency zones: conversion count minus visible borders", """SELECT c-vis diff, count(*) n FROM gz JOIN home ho ON ho.cc=substr(ob,5,2) JOIN home hp ON hp.cc=substr(first,5,2) WHERE NOT has_gap AND ho.hc<>hp.hc GROUP BY 1 ORDER BY 1""")
q("Payment currency in swapped-start rows: home currency of stated bank vs of path bank", """SELECT round(avg((CURRENCY_CODE=ho.hc)::int),3) is_stated_bank_home, round(avg((CURRENCY_CODE=hp.hc)::int),3) is_path_bank_home, count(*) n FROM p JOIN home ho ON ho.cc=o_cc JOIN home hp ON hp.cc=substr(split_part(BIC8_PATH,';',1),5,2)
  WHERE split_part(BIC8_PATH,';',1)<>ORDERING_BIC8 AND ho.hc<>hp.hc""")
q("Local-time rhythm in swapped-start rows: which country's clock? (share of payments in the stated bank's 07:00-18:59 window is not computable without tz; instead compare UTC-hour profile correlation)", """WITH prof AS (SELECT o_cc cc, hour(ts) h, count(*)*1.0/sum(count(*)) OVER (PARTITION BY o_cc) s FROM p GROUP BY 1,2),
  sw AS (SELECT o_cc stated, substr(split_part(BIC8_PATH,';',1),5,2) pathcc, hour(ts) h FROM p WHERE split_part(BIC8_PATH,';',1)<>ORDERING_BIC8 AND o_cc IN ('US','GB','DE','CN','JP','AU','SG','FR','CH') AND substr(split_part(BIC8_PATH,';',1),5,2) IN ('US','GB','DE','CN','JP','AU','SG','FR','CH') AND o_cc<>substr(split_part(BIC8_PATH,';',1),5,2))
  SELECT round(avg(ps.s),4) avg_weight_on_stated_country_clock, round(avg(pp.s),4) avg_weight_on_path_country_clock, count(*) n FROM sw JOIN prof ps ON ps.cc=stated AND ps.h=sw.h JOIN prof pp ON pp.cc=pathcc AND pp.h=sw.h""")
