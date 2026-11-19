"""Cross-check claims from the team Google Doc that conflict with, or are missing from, our passes 1-3."""
from _db import q, con
IB = "regexp_matches({c},'^_FAKE_[A-Z]{{2}}[0-9]{{2}}[0-9]{{4}}[0-9]+$')"

# ---------- 1. Route model: 1/e visible + 5% per link  vs  40% true + 1/8 middle banks hidden ----------
q("Path-length (incl. '...') distribution: ratio between successive lengths", """SELECT path_len, count(*) n, round(count(*)*1.0/lag(count(*)) OVER (ORDER BY path_len),4) ratio_to_previous FROM p WHERE path_len<=8 GROUP BY 1 ORDER BY 1""")
q("Share of middle positions that are '...'", """SELECT round(sum(path_len-PARTICIPANT_COUNT)*1.0/sum(path_len-2),4) hidden_share_of_middle_positions FROM p WHERE path_len>2""")

# ---------- 2. Fast-bank cost: per bank or per payment? ----------
con.execute("""CREATE TEMP TABLE c AS SELECT ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, BIC8_PATH path, PARTICIPANT_COUNT pc, TRANSACTION_TYPE_CODE tt, TOTAL_DURATION d, USD_AMOUNT amt, ORDERING_ACCOUNT oa, ORDERING_TYPE ot, BENEFICIARY_TYPE bt, o_cc, b_cc, anom
  FROM p WHERE NOT has_gap AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',path_len)=BENEFICIARY_BIC8""")
con.execute("CREATE TEMP TABLE bk AS SELECT b, quantile_cont(d,0.05)>100 slow FROM (SELECT ob b, d FROM c WHERE pc=2 UNION ALL SELECT bb, d FROM c WHERE pc=2) GROUP BY 1 HAVING count(*)>=50")
con.execute("""CREATE TEMP TABLE allfast AS WITH s AS (SELECT row_number() OVER () rid, pc, tt, d, string_split(path,';') arr FROM c WHERE pc<=6 USING SAMPLE 1500000 ROWS), u AS (SELECT rid, pc, tt, d, unnest(arr) b FROM s)
  SELECT rid, any_value(pc) pc, any_value(tt) tt, any_value(d) d FROM u JOIN bk USING(b) GROUP BY rid HAVING count(*)=any_value(pc) AND sum(bk.slow::int)=0""")
q("All-fast routes: duration quantiles by number of banks (per-bank vs per-payment noise)", "SELECT pc, count(*) n, quantile_cont(d,[0.05,0.25,0.5,0.75,0.95]) q, round(stddev(d) FILTER (d<120),1) sd_under_2min FROM allfast GROUP BY 1 ORDER BY 1")
q("All-fast 3-bank routes: Covered vs Indirect", "SELECT tt, count(*) n, quantile_cont(d,[0.25,0.5,0.75,0.9]) q FROM allfast WHERE pc=3 GROUP BY 1")

# ---------- 3. Extra delay on links between a Covered-type bank pair ----------
con.execute("CREATE TEMP TABLE covpair AS SELECT ob, bb, bool_or(tt='Covered') cov FROM c WHERE pc>=3 GROUP BY 1,2 HAVING count(*)>=5")
q("Direct A->B payments, both banks fast: duration by whether (A,B) is a Covered-type pair elsewhere", """SELECT cp.cov covered_type_pair, count(*) n, quantile_cont(d,[0.1,0.5,0.9]) q, round(avg((d>120)::int),3) over_2min FROM c JOIN covpair cp USING(ob,bb) JOIN bk s ON s.b=ob JOIN bk r ON r.b=bb WHERE pc=2 AND NOT s.slow AND NOT r.slow GROUP BY 1""")
q("Covered-type pairs, both fast: extra time distribution (median per pair minus 26 s), 60-second bins", """SELECT floor((m-26)/60) minute_bin, count(*) pairs FROM (SELECT median(d) m FROM c JOIN covpair cp USING(ob,bb) JOIN bk s ON s.b=ob JOIN bk r ON r.b=bb WHERE pc=2 AND cp.cov AND NOT s.slow AND NOT r.slow GROUP BY ob,bb HAVING count(*)>=5) GROUP BY 1 ORDER BY 1""", 14)

# ---------- 4. IBAN check digits = customer number mod 97? ----------
q("IBAN check digits vs customer number mod 97", f"""SELECT round(avg((CAST(substr(a,9,2) AS INT)=CAST(substr(a,15) AS BIGINT)%97)::int),4) mod97, round(avg((CAST(substr(a,9,2) AS INT)=98-(CAST(substr(a,15) AS BIGINT)%97))::int),4) iso_style_98_minus, count(*) n
  FROM (SELECT DISTINCT ORDERING_ACCOUNT a FROM p WHERE {IB.format(c='ORDERING_ACCOUNT')})""")

# ---------- 5. Mirror address: receiver address country = country of block containing 999,999 - customer number ----------
con.execute(f"""CREATE TEMP TABLE blk AS SELECT cc, min(sr) first, max(sr) last FROM (SELECT o_cc cc, TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT) sr FROM (SELECT DISTINCT ORDERING_ACCOUNT, o_cc FROM p WHERE {IB.format(c='ORDERING_ACCOUNT')})) GROUP BY 1 HAVING count(*)>=100""")
con.execute(f"""CREATE TEMP TABLE rv AS SELECT DISTINCT TRY_CAST(substr(BENEFICIARY_ACCOUNT,15) AS BIGINT) sr, regexp_extract(BENEFICIARY_TOKENS,'country_code:([A-Z]{{2}})',1) det FROM p WHERE {IB.format(c='BENEFICIARY_ACCOUNT')} AND BENEFICIARY_TOKENS LIKE '%country_code:%'""")
q("Receivers whose mirror number (999,999 - n) falls in a known block: address country = that block's country?", "SELECT round(avg((det=b.cc)::int),4) mirror_match, round(avg((det=b2.cc)::int),4) own_block_match, count(*) n FROM rv JOIN blk b ON 999999-rv.sr BETWEEN b.first AND b.last LEFT JOIN blk b2 ON rv.sr BETWEEN b2.first AND b2.last")

# ---------- 6. CEO amount: tied to the sender or drawn separately? ----------
con.execute("CREATE TEMP TABLE sl AS SELECT ORDERING_ACCOUNT oa, avg(ln(USD_AMOUNT)) mu, count(*) n FROM p WHERE anom='NONE' GROUP BY 1 HAVING count(*)>=10")
q("Correlation of log amount with the sender's usual log amount", """SELECT anom, count(*) n, round(corr(ln(USD_AMOUNT), mu),3) corr_with_sender_level, round(exp(median(ln(USD_AMOUNT)))) median_amount
  FROM (SELECT * FROM p WHERE anom IN ('CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM','CUSTOMER_RECALL') UNION ALL (SELECT * FROM p WHERE anom='NONE' AND ORDERING_TYPE='B' USING SAMPLE 200000 ROWS)) x JOIN sl ON sl.oa=x.ORDERING_ACCOUNT GROUP BY 1 ORDER BY 1""")
q("CEO amounts: spread of log amount vs normal business payments", "SELECT anom, round(stddev(ln(USD_AMOUNT)),2) sd_ln, quantile_cont(USD_AMOUNT,[0.1,0.5,0.9]) q FROM p WHERE anom='CEO_SCAM' OR (anom='NONE' AND ORDERING_TYPE='B' AND EPOCH_SECONDS%20=0) GROUP BY 1")

# ---------- 7. Two amount tiers per bank? ----------
con.execute("""CREATE TEMP TABLE bl AS SELECT ORDERING_BIC8 b, o_cc, avg(ln(USD_AMOUNT) - 2*(ORDERING_TYPE='B')::int - 2*(BENEFICIARY_TYPE='B')::int) lvl, count(*) n FROM p WHERE anom='NONE' AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 GROUP BY 1,2 HAVING count(*)>=400""")
q("Bank amount level minus its country's mean level (ln units, 0.1 bins; banks with 400+ payments)", "SELECT round(dev,1) bin, count(*) banks FROM (SELECT lvl - avg(lvl) OVER (PARTITION BY o_cc) dev FROM bl WHERE o_cc IN (SELECT o_cc FROM bl GROUP BY 1 HAVING count(*)>=10)) GROUP BY 1 ORDER BY 1", 40)
q("Gap between the two tiers within country (mean of upper half minus lower half, ln units -> factor)", """SELECT round(avg(hi-lo),3) ln_gap, round(exp(avg(hi-lo)),2) factor, count(*) countries FROM (SELECT o_cc, avg(lvl) FILTER (lvl>m) hi, avg(lvl) FILTER (lvl<=m) lo FROM (SELECT *, avg(lvl) OVER (PARTITION BY o_cc) m FROM bl) GROUP BY 1 HAVING count(*)>=10)""")

# ---------- 8. Scam destinations: per payment received vs per customer ----------
con.execute("""CREATE TEMP TABLE w AS SELECT o_cc cc, median(USD_AMOUNT) FILTER (ORDERING_TYPE='B' AND BENEFICIARY_TYPE='C') bc FROM p WHERE anom='NONE' GROUP BY 1""")
con.execute("""CREATE TEMP TABLE sc AS SELECT b.cc, b.last-b.first+1 pop, w.bc, coalesce(r.recv,0) recv, coalesce(r.scams,0) scams FROM blk b JOIN w USING(cc)
  LEFT JOIN (SELECT b_cc cc, count(*) recv, count(*) FILTER (anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM')) scams FROM p GROUP BY 1) r USING(cc)""")
q("IBAN countries: rank correlations with wealth (typical B->C amount)", """SELECT count(*) countries, round(corr(rw, rr),2) wealth_vs_scams_per_receipt, round(corr(rw, rp),2) wealth_vs_scams_per_head, round(corr(rw, rv),2) wealth_vs_receipts_per_head FROM
  (SELECT rank() OVER (ORDER BY bc) rw, rank() OVER (ORDER BY scams*1.0/greatest(recv,1)) rr, rank() OVER (ORDER BY scams*1.0/pop) rp, rank() OVER (ORDER BY recv*1.0/pop) rv FROM sc)""")
q("IBAN countries by wealth third: scams per 100k receipts and per 10k people", "SELECT t, count(*) countries, round(1e5*sum(scams)/sum(recv),1) per_100k_receipts, round(1e4*sum(scams)/sum(pop),2) per_10k_people, round(sum(recv)*1.0/sum(pop),1) receipts_per_head FROM (SELECT *, ntile(3) OVER (ORDER BY bc) t FROM sc) GROUP BY 1 ORDER BY 1")

# ---------- 9. Workshop hint: 'the currency never leaves its jurisdiction' ----------
con.execute("CREATE TEMP TABLE home AS SELECT o_cc cc, arg_max(CURRENCY_CODE, n) hc FROM (SELECT o_cc, CURRENCY_CODE, count(*) n FROM p GROUP BY 1,2) GROUP BY 1")
q("Non-direct payments, neither end in the US: share whose route passes a US bank, USD vs other currencies", """SELECT CURRENCY_CODE='USD' usd_payment, count(*) n, round(100*avg((BIC8_PATH LIKE '%US30%')::int),2) pct_with_us_bank FROM p
  WHERE PARTICIPANT_COUNT>=3 AND NOT has_gap AND o_cc<>'US' AND b_cc<>'US' AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 GROUP BY 1""")
q("Same for EUR: share whose route passes a euro-area bank (neither end in the euro area)", """SELECT CURRENCY_CODE='EUR' eur_payment, count(*) n, round(100*avg(EXISTS(SELECT 1 FROM (SELECT unnest(string_split(BIC8_PATH,';')) bb) z JOIN home h ON h.cc=substr(z.bb,5,2) WHERE h.hc='EUR')::int),2) pct_with_euro_bank FROM
  (SELECT * FROM p WHERE PARTICIPANT_COUNT>=3 AND NOT has_gap AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND o_cc NOT IN (SELECT cc FROM home WHERE hc='EUR') AND b_cc NOT IN (SELECT cc FROM home WHERE hc='EUR') USING SAMPLE 300000 ROWS) GROUP BY 1""")
q("Workshop hint 'nesting': first middle bank in the sender's own currency zone, vs chance (its share among all middle banks)", """WITH m AS (SELECT o_cc, substr(split_part(BIC8_PATH,';',2),5,2) mid_cc FROM p WHERE PARTICIPANT_COUNT>=3 AND NOT has_gap AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 USING SAMPLE 600000 ROWS),
  z AS (SELECT m.*, ho.hc o_hc, hm.hc m_hc FROM m JOIN home ho ON ho.cc=o_cc JOIN home hm ON hm.cc=mid_cc),
  base AS (SELECT m_hc, count(*)*1.0/sum(count(*)) over() s FROM z GROUP BY 1)
  SELECT round(100*avg((o_hc=m_hc)::int),2) actual_pct_same_zone, round(100*avg(b.s),2) expected_if_random FROM z JOIN base b ON b.m_hc=z.o_hc""")
q("Cover payment = one row or two? Covered rows with a twin (same accounts and amount) within 1 day", """SELECT count(*) covered_rows, count(*) FILTER (k>1) with_twin FROM (SELECT count(*) OVER (PARTITION BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT, EPOCH_SECONDS//86400) k, TRANSACTION_TYPE_CODE tt FROM p) WHERE tt='Covered'""")
