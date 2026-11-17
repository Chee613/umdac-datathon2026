"""Validate the MASTER tab's claims that scripts 07-21 did not cover, and re-check its resolved disagreements."""
from _db import q, con
con.execute("""CREATE TEMP TABLE c AS SELECT ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, BIC8_PATH path, PARTICIPANT_COUNT pc, TRANSACTION_TYPE_CODE tt, TOTAL_DURATION d
  FROM p WHERE NOT has_gap AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',path_len)=BENEFICIARY_BIC8""")

# M1 noise per payment vs per bank: sd of duration inside one exact path (master: 7.08 s on 2-bank vs 7.13 s on 3-bank)
q("M1 within-path sd of duration (paths with 30+ payments, fast paths: median < 120 s)", """SELECT pc, count(*) paths, round(median(sd),2) median_sd FROM (SELECT path, any_value(pc) pc, stddev(d) sd, median(d) m FROM c WHERE pc IN (2,3) GROUP BY path HAVING count(*)>=30) WHERE m<120 GROUP BY 1 ORDER BY 1""")
# M2 middle-bank delay = median(X;M;Y) - median(X;Y), Indirect only (no Covered extra), fast X,Y,M
q("M2 delay of a fast middle bank: median(X;M;Y) minus median(X;Y), Indirect 3-bank paths", """WITH three AS (SELECT ob, bb, split_part(path,';',2) m, median(d) d3, count(*) n FROM c WHERE pc=3 AND tt='Indirect' GROUP BY 1,2,3 HAVING count(*)>=10),
  two AS (SELECT ob, bb, median(d) d2 FROM c WHERE pc=2 GROUP BY 1,2 HAVING count(*)>=10)
  SELECT count(*) triples, quantile_cont(d3-d2,[0.1,0.25,0.5,0.75,0.9]) q FROM three JOIN two USING(ob,bb) WHERE d2<60 AND d3<120""")

# M3 CEO amounts: a tight cluster near $5.7M?
q("M3 CEO amounts by log10 band (looking for a cluster at ~$5.7M)", "SELECT round(log10(USD_AMOUNT)*4)/4 band, count(*) n FROM p WHERE anom='CEO_SCAM' AND USD_AMOUNT>100000 GROUP BY 1 ORDER BY 1", 30)
q("M3b CEO amounts between $3M and $11M: count, median, spread", "SELECT count(*) n, round(median(USD_AMOUNT)) med, round(stddev(ln(USD_AMOUNT)),2) sd_ln, (SELECT count(*) FROM p WHERE anom='CEO_SCAM') total FROM p WHERE anom='CEO_SCAM' AND USD_AMOUNT BETWEEN 3e6 AND 11e6")
q("M3c same window for normal business payments (share of all)", "SELECT round(100*avg((USD_AMOUNT BETWEEN 3e6 AND 11e6)::int),2) pct_normal_B FROM p WHERE anom='NONE' AND ORDERING_TYPE='B'")

# M4 one-off payees: constant 20.2% per week
q("M4 share of payments whose payee account is used only once, by week", """WITH k AS (SELECT BENEFICIARY_ACCOUNT, count(*) n FROM p GROUP BY 1)
  SELECT date_trunc('week', ts)::DATE wk, round(100*avg((n=1)::int),2) pct_one_off, count(*) payments FROM p JOIN k USING(BENEFICIARY_ACCOUNT) GROUP BY 1 ORDER BY 1""", 15)

# M5 name language follows the address country (master: pinyin surnames 73% if address CN, 0.5% if only bank CN)
SURN = "('WANG','LI','ZHANG','LIU','CHEN','YANG','HUANG','ZHAO','WU','ZHOU','XU','SUN','MA','ZHU','HU','GUO','HE','GAO','LIN','LUO')"
con.execute(f"""CREATE TEMP TABLE nm AS SELECT b_cc, regexp_extract(BENEFICIARY_TOKENS,'country_code:([A-Z]{{2}})',1) det_cc,
  len(list_intersect(string_split(regexp_replace(upper(split_part(BENEFICIARY_DETAILS, chr(10), 2)), '[^A-Z ]', ' ', 'g'), ' '), {SURN.replace('(','[').replace(')',']')}))>0 pinyin
  FROM p WHERE BENEFICIARY_TYPE='C' AND BENEFICIARY_TOKENS LIKE '%country_code:%' USING SAMPLE 2000000 ROWS""")
q("M5 share of consumer payee names containing a common Chinese surname", """SELECT 'address CN, bank not CN' k, round(100*avg(pinyin::int),1) pct, count(*) n FROM nm WHERE det_cc='CN' AND b_cc<>'CN'
  UNION ALL SELECT 'bank CN, address not CN', round(100*avg(pinyin::int),1), count(*) FROM nm WHERE b_cc='CN' AND det_cc<>'CN'
  UNION ALL SELECT 'neither CN', round(100*avg(pinyin::int),1), count(*) FROM nm WHERE b_cc<>'CN' AND det_cc<>'CN'""")

# M6 TOKENS: country inside city/post_code tokens = address country
q("M6 city/post_code token country = country_code token (texts with both)", """SELECT round(100*avg((regexp_extract(BENEFICIARY_TOKENS,'<(?:city|post_code):([A-Z]{2}):',1)=regexp_extract(BENEFICIARY_TOKENS,'country_code:([A-Z]{2})',1))::int),2) pct_match, count(*) n
  FROM p WHERE BENEFICIARY_TOKENS LIKE '%country_code:%' AND regexp_matches(BENEFICIARY_TOKENS,'<(city|post_code):[A-Z]{2}:') AND EPOCH_SECONDS%10=0""")
q("M6b sender address country = ordering bank country", "SELECT round(100*avg((regexp_extract(ORDERING_TOKENS,'country_code:([A-Z]{2})',1)=o_cc)::int),2) pct, count(*) n FROM p WHERE ORDERING_TOKENS LIKE '%country_code:%' AND EPOCH_SECONDS%10=0")

# M7 BIC-only texts, looser pattern (master: ~5% of texts)
q("M7 texts whose only non-account content is a BIC8 (any number of lines)", """SELECT round(100*avg(regexp_matches(trim(regexp_replace(ORDERING_DETAILS, '^/{1,2}[^\\n]*\\n?', '')), '^[0-9]{4}[A-Z]{2}[A-Z0-9]{2}$')::int),2) sender_pct,
  round(100*avg(regexp_matches(trim(regexp_replace(BENEFICIARY_DETAILS, '^/{1,2}[^\\n]*\\n?', '')), '^[0-9]{4}[A-Z]{2}[A-Z0-9]{2}$')::int),2) payee_pct FROM p WHERE EPOCH_SECONDS%10=0""")

# M8 FX: pegged currencies drift too (HKD, AED), rate from the 1,000-unit spike
q("M8 HKD and AED: implied USD rate range over the period", """SELECT c, round(min(rate),5) mn, round(max(rate),5) mx, round(100*(max(rate)/min(rate)-1),1) range_pct FROM (SELECT CURRENCY_CODE c, CAST(ts AS DATE) dt, mode(round(USD_AMOUNT/10000,6)) rate FROM p
  WHERE (CURRENCY_CODE='HKD' AND USD_AMOUNT BETWEEN 1150 AND 1450) OR (CURRENCY_CODE='AED' AND USD_AMOUNT BETWEEN 2400 AND 2900) GROUP BY 1,2 HAVING count(*)>=5) GROUP BY 1""")

# M9 hubs are fast; partner list sizes
con.execute("CREATE TEMP TABLE bk AS SELECT b, quantile_cont(d,0.05)>100 slow FROM (SELECT ob b, d FROM c WHERE pc=2 UNION ALL SELECT bb, d FROM c WHERE pc=2) GROUP BY 1 HAVING count(*)>=50")
q("M9 the 15 sending banks with the highest Covered share among their pairs (40+ pairs): how many are slow?", """WITH cp AS (SELECT ob, bb, bool_or(tt='Covered') cov FROM c WHERE pc>=3 GROUP BY 1,2 HAVING count(*)>=5),
  hub AS (SELECT ob b, avg(cov::int) s FROM cp GROUP BY 1 HAVING count(*)>=40 ORDER BY s DESC LIMIT 15) SELECT count(*) hubs, sum(slow::int) slow_hubs FROM hub JOIN bk USING(b)""")
q("M9b distinct receiving banks per sending bank, by sender volume band (master: median 5 / 28 / 65)", """SELECT CASE WHEN n<100 THEN 'a <100' WHEN n<1000 THEN 'b 100-999' WHEN n<10000 THEN 'c 1k-10k' ELSE 'd 10k+' END band, count(*) banks, median(k) median_partners FROM
  (SELECT ORDERING_BIC8, count(*) n, count(DISTINCT BENEFICIARY_BIC8) k FROM p GROUP BY 1) GROUP BY 1 ORDER BY 1""")
q("M10 sent vs received per country (log correlation)", "SELECT round(corr(ln(s), ln(r)),3) r_log, count(*) countries FROM (SELECT o_cc cc, count(*) s FROM p GROUP BY 1) JOIN (SELECT b_cc cc, count(*) r FROM p GROUP BY 1) USING(cc)")
q("M11 romance chain length distribution (master: uniform 2-8)", "SELECT k, count(*) pairs FROM (SELECT count(*) k FROM p WHERE anom='ROMANCE_SCAM' GROUP BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT) GROUP BY 1 ORDER BY 1")
