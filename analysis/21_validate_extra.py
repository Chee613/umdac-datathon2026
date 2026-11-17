"""Follow-ups to script 20: FX change shape, precise roundness per currency, mule pool size, duplicate window."""
from _db import q, con

# FX daily rate from the 100,000-unit spike (precise), per currency
con.execute("""CREATE TEMP TABLE fx AS SELECT c, dt, mode(r) rate FROM (SELECT CURRENCY_CODE c, CAST(ts AS DATE) dt, round(USD_AMOUNT/100000, 7) r FROM p
  WHERE (CURRENCY_CODE='EUR' AND USD_AMOUNT BETWEEN 105000 AND 126000) OR (CURRENCY_CODE='GBP' AND USD_AMOUNT BETWEEN 115000 AND 142000) OR (CURRENCY_CODE='CHF' AND USD_AMOUNT BETWEEN 115000 AND 138000)) GROUP BY 1,2""")
q("T15 daily FX change: max abs change, share within 1.5%, kurtosis (uniform 1.8, normal 3)", """WITH ch AS (SELECT c, rate/lag(rate) OVER (PARTITION BY c ORDER BY dt)-1 x FROM fx)
  SELECT c, round(100*max(abs(x)),2) max_pct, round(100*avg((abs(x)<=0.015)::int),1) within_1p5, round(kurtosis_pop(x)+3,2) kurt, count(*) n_days FROM ch WHERE x IS NOT NULL GROUP BY 1""")
q("T16 whole-number share in own currency with the precise daily rate (payments under $50k)", """SELECT c, round(100*avg((abs(USD_AMOUNT/rate - round(USD_AMOUNT/rate)) < 0.006)::int),1) whole_local, count(*) n FROM
  (SELECT CURRENCY_CODE c, CAST(ts AS DATE) dt, USD_AMOUNT FROM p WHERE CURRENCY_CODE IN ('EUR','GBP','CHF') AND USD_AMOUNT<50000 AND anom='NONE') JOIN fx USING(c,dt) GROUP BY 1""")

# Mule pool size: capture-recapture over file-independent time order (Zixin estimates ~1,360)
q("T26 scam receiving accounts: seen once / twice (for a Chao1 pool-size estimate)", """WITH k AS (SELECT BENEFICIARY_ACCOUNT, count(*) n FROM p WHERE anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM') GROUP BY 1)
  SELECT count(*) observed, count(*) FILTER (n=1) f1, count(*) FILTER (n=2) f2, round(count(*) + (count(*) FILTER (n=1))^2 / (2.0*count(*) FILTER (n=2))) chao1 FROM k""")
q("T26b same, counting each romance pair once (a romance sequence reuses one account by design)", """WITH e AS (SELECT DISTINCT ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, anom FROM p WHERE anom IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM')),
  k AS (SELECT BENEFICIARY_ACCOUNT, count(*) n FROM e GROUP BY 1) SELECT count(*) observed, count(*) FILTER (n=1) f1, count(*) FILTER (n=2) f2, round(count(*) + (count(*) FILTER (n=1))^2 / (2.0*count(*) FILTER (n=2))) chao1 FROM k""")

# Duplicates: all copies in one 2-hour window, no 'original' (Zixin F11 3)
q("T27 duplicate groups: time span of the group, and gap of the first copy to the window", """WITH g AS (SELECT ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT, count(*) k, max(EPOCH_SECONDS)-min(EPOCH_SECONDS) span FROM p WHERE anom='DUPLICATE_PAYMENT' GROUP BY 1,2,3)
  SELECT k copies, count(*) groups, round(median(span)/60) median_span_min, round(max(span)/60) max_span_min FROM g GROUP BY 1 ORDER BY 1""")

# Recall rate as a flat per-payment probability (Zixin: 1 in 30,000)
q("T29 customer recall per 100k payments by sender type, route type and weekly volume", """SELECT 'all' k, round(1e5*avg((anom='CUSTOMER_RECALL')::int),2) per100k FROM p
  UNION ALL SELECT 'busy weeks (top 4)', round(1e5*avg((anom='CUSTOMER_RECALL')::int),2) FROM p WHERE date_trunc('week',ts) IN (SELECT date_trunc('week',ts) FROM p GROUP BY 1 ORDER BY count(*) DESC LIMIT 4)
  UNION ALL SELECT 'quiet weeks (bottom 4)', round(1e5*avg((anom='CUSTOMER_RECALL')::int),2) FROM p WHERE date_trunc('week',ts) IN (SELECT date_trunc('week',ts) FROM p GROUP BY 1 ORDER BY count(*) LIMIT 4)""")
