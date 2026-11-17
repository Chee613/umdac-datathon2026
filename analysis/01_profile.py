"""Stage 1: data profile + first-pass rule hunting, one section per feature group
named in the Swift case study (currencies, values, routing, time, parties, anomalies).
Run: python analysis/01_profile.py > analysis/out/01_profile.txt"""
import duckdb, sys

con = duckdb.connect()
con.execute("SET threads TO 8; SET memory_limit='10GB';")
con.execute("""
CREATE VIEW p AS
SELECT *,
  to_timestamp(EPOCH_SECONDS) AS ts,
  substr(ORDERING_BIC8,5,2)     AS o_cc,
  substr(BENEFICIARY_BIC8,5,2)  AS b_cc,
  len(BIC8_PATH) - len(replace(BIC8_PATH,';','')) + 1 AS path_len,
  BIC8_PATH LIKE '%...%'        AS has_gap,
  coalesce(ANOMALY_TYPE,'NONE') AS anom
FROM 'data/payments.parquet'
""")

def q(title, sql, n=60):
    print(f"\n### {title}")
    try:
        r = con.execute(sql)
        cols = [d[0] for d in r.description]
        rows = r.fetchmany(n)
        print(" | ".join(cols))
        for row in rows:
            print(" | ".join("" if v is None else (f"{v:.4g}" if isinstance(v, float) else str(v)) for v in row))
    except Exception as e:
        print("ERROR", e)
    sys.stdout.flush()

# ---------- 0. Data preparation ----------
q("Row count, time range", "SELECT count(*) n, min(ts), max(ts), count(DISTINCT ORDERING_ACCOUNT) o_acc, count(DISTINCT BENEFICIARY_ACCOUNT) b_acc FROM p")
q("Nulls per column", """SELECT
  count(*) FILTER (EPOCH_SECONDS IS NULL) epoch, count(*) FILTER (CURRENCY_CODE IS NULL) ccy,
  count(*) FILTER (USD_AMOUNT IS NULL) amt, count(*) FILTER (ORDERING_BIC8 IS NULL) obic,
  count(*) FILTER (BENEFICIARY_BIC8 IS NULL) bbic, count(*) FILTER (BIC8_PATH IS NULL) path,
  count(*) FILTER (TOTAL_DURATION IS NULL) dur, count(*) FILTER (ORDERING_ACCOUNT IS NULL) oacc,
  count(*) FILTER (BENEFICIARY_ACCOUNT IS NULL) bacc, count(*) FILTER (ORDERING_DETAILS IS NULL) odet,
  count(*) FILTER (BENEFICIARY_DETAILS IS NULL) bdet, count(*) FILTER (ORDERING_TYPE IS NULL) otype,
  count(*) FILTER (ANOMALY_TYPE IS NULL) anom_null FROM p""")
q("Exact duplicate rows (all key fields)", """SELECT count(*) - count(DISTINCT (EPOCH_SECONDS,USD_AMOUNT,ORDERING_ACCOUNT,BENEFICIARY_ACCOUNT,BIC8_PATH)) dup FROM p""")
q("BIC8 shape check", "SELECT len(ORDERING_BIC8) l, count(*) FROM p GROUP BY 1 ORDER BY 2 DESC")

# ---------- 1. Anomalies ----------
q("Anomaly counts", "SELECT anom, count(*) n, round(100.0*count(*)/sum(count(*)) over(),3) pct FROM p GROUP BY 1 ORDER BY 2 DESC")
q("Anomaly x party types", "SELECT anom, ORDERING_TYPE||'->'||BENEFICIARY_TYPE pair, count(*) n FROM p GROUP BY 1,2 ORDER BY 1,3 DESC")
q("Anomaly x amount stats", """SELECT anom, count(*) n, round(median(USD_AMOUNT),2) med, round(avg(USD_AMOUNT),2) mean,
  round(quantile_cont(USD_AMOUNT,0.9),2) p90, round(max(USD_AMOUNT),2) mx,
  round(avg((USD_AMOUNT = round(USD_AMOUNT,0))::int),3) share_whole FROM p GROUP BY 1 ORDER BY 2 DESC""")
q("Anomaly x routing", """SELECT anom, TRANSACTION_TYPE_CODE tt, round(avg(PARTICIPANT_COUNT),2) parts, round(median(TOTAL_DURATION),0) med_dur,
  round(avg((o_cc=b_cc)::int),3) domestic, count(*) n FROM p GROUP BY 1,2 ORDER BY 1,6 DESC""")

# ---------- 2. Party types ----------
q("Party type pairs", "SELECT ORDERING_TYPE||'->'||BENEFICIARY_TYPE pair, count(*) n, round(median(USD_AMOUNT),2) med_amt, round(avg(USD_AMOUNT),2) mean_amt FROM p GROUP BY 1 ORDER BY 2 DESC")

# ---------- 3. Currencies ----------
q("Top currencies", "SELECT CURRENCY_CODE, count(*) n, round(100.0*count(*)/sum(count(*)) over(),2) pct, round(median(USD_AMOUNT),2) med FROM p GROUP BY 1 ORDER BY 2 DESC", 40)
q("Distinct counts", "SELECT count(DISTINCT CURRENCY_CODE) ccy, count(DISTINCT o_cc) o_ctry, count(DISTINCT b_cc) b_ctry, count(DISTINCT ORDERING_BIC8) o_bics, count(DISTINCT BENEFICIARY_BIC8) b_bics FROM p")
q("Conversion count distribution", "SELECT CURRENCY_CONVERSION_COUNT c, count(*) n FROM p GROUP BY 1 ORDER BY 1")
q("Conversion count vs path length", "SELECT path_len, CURRENCY_CONVERSION_COUNT c, count(*) n FROM p GROUP BY 1,2 ORDER BY 1,2", 80)

# ---------- 4. Routing ----------
q("Txn type x participants x path_len x gap", """SELECT TRANSACTION_TYPE_CODE tt, PARTICIPANT_COUNT pc, path_len, has_gap, CONTINUITY_QFLAG q, count(*) n
  FROM p GROUP BY ALL ORDER BY 1,2,3""", 80)
q("Ordering BIC == first path hop, beneficiary BIC == last hop", """SELECT
  avg((split_part(BIC8_PATH,';',1)=ORDERING_BIC8)::int) first_is_ord,
  avg((split_part(BIC8_PATH,';',path_len)=BENEFICIARY_BIC8)::int) last_is_ben FROM p""")
q("Domestic vs cross-border", "SELECT (o_cc=b_cc) domestic, TRANSACTION_TYPE_CODE tt, count(*) n, round(median(TOTAL_DURATION)) med_dur FROM p GROUP BY 1,2 ORDER BY 1,2")
q("Duration by participant count", """SELECT PARTICIPANT_COUNT pc, count(*) n, min(TOTAL_DURATION) mn, round(median(TOTAL_DURATION)) med,
  round(quantile_cont(TOTAL_DURATION,0.9)) p90, max(TOTAL_DURATION) mx FROM p GROUP BY 1 ORDER BY 1""")

# ---------- 5. Time ----------
q("Hour of day (UTC)", "SELECT hour(ts) h, count(*) n FROM p GROUP BY 1 ORDER BY 1", 24)
q("Day of week (UTC, 0=Sun)", "SELECT dayofweek(ts) d, count(*) n FROM p GROUP BY 1 ORDER BY 1")
q("By month", "SELECT date_trunc('month',ts) m, count(*) n FROM p GROUP BY 1 ORDER BY 1", 40)

# ---------- 6. Countries ----------
q("Top ordering countries", "SELECT o_cc, count(*) n, round(median(USD_AMOUNT),2) med FROM p GROUP BY 1 ORDER BY 2 DESC", 30)
q("Top beneficiary countries", "SELECT b_cc, count(*) n, round(median(USD_AMOUNT),2) med FROM p GROUP BY 1 ORDER BY 2 DESC", 30)

# ---------- 7. Amounts ----------
q("Amount deciles", "SELECT quantile_cont(USD_AMOUNT,[0,0.01,0.1,0.25,0.5,0.75,0.9,0.99,0.999,1]) q FROM p")
q("Leading digit (Benford check)", "SELECT left(replace(cast(floor(USD_AMOUNT) AS VARCHAR),'-',''),1) d, count(*) n FROM p WHERE USD_AMOUNT>=1 GROUP BY 1 ORDER BY 1")
q("Round-amount share", """SELECT round(avg((USD_AMOUNT % 1000 = 0)::int),4) r1000, round(avg((USD_AMOUNT % 100 = 0)::int),4) r100,
  round(avg((USD_AMOUNT % 1 = 0)::int),4) whole FROM p""")

# ---------- 8. Accounts / graph ----------
q("Accounts that both send and receive", """SELECT count(*) FROM (SELECT DISTINCT ORDERING_ACCOUNT a FROM p) o JOIN (SELECT DISTINCT BENEFICIARY_ACCOUNT a FROM p) b USING(a)""")
q("Payments per ordering account", "SELECT k, count(*) accounts FROM (SELECT ORDERING_ACCOUNT, count(*) k FROM p GROUP BY 1) GROUP BY 1 ORDER BY 1", 30)
q("Account prefix style (IBAN-like vs other)", """SELECT o_cc, round(avg(regexp_matches(ORDERING_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}')::int),3) iban_share, count(*) n
  FROM p GROUP BY 1 ORDER BY 3 DESC""", 30)
