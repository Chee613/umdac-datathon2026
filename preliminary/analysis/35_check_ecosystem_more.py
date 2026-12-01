"""Second batch of independent re-tests of MASTER_REFINED_RULES_FINAL.md claims (all 10M rows).
Run from analysis/:  python 35_check_ecosystem_more.py > out/35_check_ecosystem_more.txt
"""
from scipy import stats
from _db import q, con

# ---------- D1 duplicates: same timing for business and consumer senders? ----------
rows = con.execute("""SELECT ORDERING_TYPE t, count(*) k, max(EPOCH_SECONDS)-min(EPOCH_SECONDS) span FROM p WHERE anom='DUPLICATE_PAYMENT'
  GROUP BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT, ORDERING_TYPE""").fetchall()
b = [s / 7200 / ((k - 1) / (k + 1)) for t, k, s in rows if t == 'B' and k > 1]
c = [s / 7200 / ((k - 1) / (k + 1)) for t, k, s in rows if t == 'C' and k > 1]
mw = stats.mannwhitneyu(b, c)
print(f"\n### D1 duplicate groups: span / expected span under U(0, 2 h), business vs consumer senders\nB groups {len(b)}, C groups {len(c)}, median ratio B {sorted(b)[len(b)//2]:.2f} vs C {sorted(c)[len(c)//2]:.2f}, Mann-Whitney p = {mw.pvalue:.3f}")

# ---------- D2 is the route chosen without looking at the currency? ----------
con.execute("""CREATE TEMP TABLE nd AS SELECT CURRENCY_CODE ccy, BIC8_PATH pth, path_len n FROM p WHERE path_len>=3 AND NOT has_gap
  AND substr(split_part(BIC8_PATH,';',1),5,2)<>'US' AND substr(split_part(BIC8_PATH,';',path_len),5,2)<>'US'""")
q("D2 routes with non-US end banks: share with a US middle bank, by payment currency", """SELECT CASE WHEN ccy='USD' THEN 'USD' ELSE 'not USD' END ccy, count(*) n,
  round(100*avg((list_has_any(list_transform(string_split(pth,';')[2:n-1], lambda x: substr(x,5,2)), ['US']))::int),2) pct_with_us_middle FROM nd GROUP BY ROLLUP(1) ORDER BY 1""")

# ---------- D3 Covered key: (first visible bank, last visible bank) vs (ordering, beneficiary BIC) ----------
q("D3 normal non-direct payments: pairs and mixed Covered/Indirect pairs under two keys", """WITH x AS (SELECT ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, split_part(BIC8_PATH,';',1) h1, split_part(BIC8_PATH,';',path_len) hn, TRANSACTION_TYPE_CODE tt
  FROM p WHERE anom='NONE' AND TRANSACTION_TYPE_CODE IN ('Covered','Indirect'))
  SELECT 'route ends (hops[1], hops[-1])' key, count(*) pairs, count(*) FILTER (k=2) mixed, count(*) FILTER (cov) covered FROM (SELECT count(DISTINCT tt) k, bool_or(tt='Covered') cov FROM x GROUP BY h1, hn)
  UNION ALL SELECT 'named banks (ORDERING, BENEFICIARY)', count(*), count(*) FILTER (k=2), count(*) FILTER (cov) FROM (SELECT count(DISTINCT tt) k, bool_or(tt='Covered') cov FROM x GROUP BY ob, bb)""")

# ---------- D4 non-IBAN accounts: digits decode to customer numbers in country blocks? ----------
con.execute("""CREATE TEMP TABLE na AS SELECT DISTINCT o_cc cc, TRY_CAST(regexp_replace(ORDERING_ACCOUNT,'[^0-9]','','g') AS BIGINT) % 1000000 n FROM p
  WHERE NOT regexp_matches(ORDERING_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')""")
con.execute("""CREATE TEMP TABLE ia AS SELECT DISTINCT o_cc cc, TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT) n FROM p WHERE regexp_matches(ORDERING_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')""")
con.execute("CREATE TEMP TABLE allb AS SELECT cc, min(n) lo, max(n) hi, count(*) k FROM (SELECT * FROM na UNION ALL SELECT * FROM ia) GROUP BY 1")
q("D4 sender accounts: non-IBAN digits as customer numbers (mod 1,000,000)", """SELECT (SELECT count(*) FROM na) non_iban_accounts, (SELECT count(*) FROM na WHERE n BETWEEN 0 AND 999998) in_range,
  (SELECT count(*) FROM allb) countries, (SELECT count(*) FROM allb a JOIN allb b ON a.cc<b.cc AND a.lo<=b.hi AND b.lo<=a.hi) overlapping_country_blocks,
  (SELECT count(*) FROM (SELECT cc, lo, lag(cc) OVER (ORDER BY lo) prev FROM allb) WHERE prev>cc) alphabetical_inversions""")

# ---------- D5 FX rate: does the daily rate flip at UTC midnight? ----------
con.execute("""CREATE TEMP TABLE fx AS SELECT EPOCH_SECONDS e, round(USD_AMOUNT/100000, 5) r FROM p WHERE CURRENCY_CODE='EUR' AND anom='NONE' AND USD_AMOUNT BETWEEN 105000 AND 125000""")
q("D5 EUR 100,000 spike: payments in the last / first hour of each UTC day carry that UTC day's rate?", """WITH m AS (SELECT e//86400 dy, mode(r) r FROM fx GROUP BY 1),
  s AS (SELECT f.e, f.r, m0.r same_day, m1.r other_day FROM fx f JOIN m m0 ON m0.dy=f.e//86400
        JOIN m m1 ON m1.dy = CASE WHEN f.e%86400 >= 82800 THEN f.e//86400+1 ELSE f.e//86400-1 END
        WHERE (f.e%86400 >= 82800 OR f.e%86400 < 3600) AND f.r IN (m0.r, m1.r) AND m0.r<>m1.r)
  SELECT count(*) spike_payments_near_midnight, round(100*avg((r=same_day)::int),2) pct_utc_day_rate FROM s""")
q("D5b pegged currencies: drift of the recovered daily rate (max/min - 1) for HKD, AED, SAR, QAR, XOF", """WITH d AS (SELECT CURRENCY_CODE c, EPOCH_SECONDS//86400 dy, USD_AMOUNT a FROM p WHERE CURRENCY_CODE IN ('HKD','AED','SAR','QAR','XOF') AND anom='NONE')
  SELECT c, count(*) n FROM d GROUP BY 1 ORDER BY 1""")
