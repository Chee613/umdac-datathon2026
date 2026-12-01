"""v4: what does the physical row order reveal? Neighbours of anomaly rows, and what (if anything) the file is sorted by."""
import duckdb, os
from _db import q as _q
PO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'payments_ordered.parquet').replace(chr(92), '/')
import _db
con = _db.con
con.execute(f"""CREATE OR REPLACE TEMP TABLE po AS SELECT FILE_ROW i, EPOCH_SECONDS t, CURRENCY_CODE ccy, USD_AMOUNT a, ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, BIC8_PATH path, TOTAL_DURATION d,
  ORDERING_ACCOUNT s, BENEFICIARY_ACCOUNT r, ORDERING_TYPE ot, BENEFICIARY_TYPE bt, coalesce(ANOMALY_TYPE,'NONE') anom FROM '{PO}'""")
q = _q
q("F0 rows", "SELECT count(*), min(i), max(i) FROM po")

# --- what is the file ordered by? ---
con.execute("CREATE TEMP TABLE nb AS SELECT *, lead(s) OVER (ORDER BY i) s1, lead(r) OVER (ORDER BY i) r1, lead(t) OVER (ORDER BY i) t1, lead(ob) OVER (ORDER BY i) ob1, lead(a) OVER (ORDER BY i) a1, lead(anom) OVER (ORDER BY i) anom1 FROM po")
q("F1 next row shares ... (all rows) vs chance", """SELECT round(100*avg((s=s1)::int),3) same_sender_pct, round(100*avg((r=r1)::int),3) same_payee_pct, round(100*avg((ob=ob1)::int),3) same_bank_pct,
  round(100*avg((abs(t-t1)<3600)::int),3) within_1h_pct FROM nb""")
q("F1b chance level: same sender / same bank for two random rows", """SELECT round(100*sum(n*n)/pow(sum(n),2),3) same_sender_chance FROM (SELECT count(*) n FROM po GROUP BY s)
  UNION ALL SELECT round(100*sum(n*n)/pow(sum(n),2),3) FROM (SELECT count(*) n FROM po GROUP BY ob)""")
q("F2 file position vs time, sender customer number, amount (rank correlations on a sample)", """SELECT round(corr(ri, rt),4) row_vs_time, round(corr(ri, ra),4) row_vs_amount FROM (SELECT rank() OVER (ORDER BY i) ri, rank() OVER (ORDER BY t) rt, rank() OVER (ORDER BY a) ra FROM po USING SAMPLE 300000 ROWS)""")
q("F3 share of anomaly rows by tenth of the file", "SELECT i//1000000 tenth, " + ", ".join(f"count(*) FILTER (anom='{a}') {a.split('_')[0].lower()}" for a in ['ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM','FAT_FINGER_MISTAKE','DUPLICATE_PAYMENT','CUSTOMER_RECALL']) + " FROM po GROUP BY 1 ORDER BY 1")

# --- neighbours of anomaly rows: same sender within +-5 rows (excluding rows with the same label) ---
con.execute("""CREATE TEMP TABLE pairs AS SELECT x.i, x.anom, x.s, x.r, x.a, x.t, x.ccy, x.path, x.d, y.i j, y.anom anom_y, y.s sy, y.r ry, y.a ay, y.t ty, y.ccy ccy_y, y.path path_y, y.d dy
  FROM po x JOIN po y ON y.i BETWEEN x.i-5 AND x.i+5 AND y.i<>x.i WHERE x.anom<>'NONE' OR x.i%2000=0""")
q("F4 anomaly rows: a row within +-5 rows from the SAME sender (excluding same-label rows)", """SELECT anom, count(DISTINCT i) rows_, round(100.0*count(DISTINCT i) FILTER (sy=s AND anom_y<>anom)/count(DISTINCT i),1) pct_with_same_sender_neighbour,
  round(100.0*count(DISTINCT i) FILTER (sy=s AND ry=r AND anom_y<>anom)/count(DISTINCT i),1) pct_same_sender_and_payee FROM pairs GROUP BY 1 ORDER BY 1""")
q("F5 those neighbours: distance in rows (1 = adjacent)", """SELECT anom, abs(j-i) dist, count(*) n FROM pairs WHERE sy=s AND anom_y<>anom AND anom<>'NONE' GROUP BY 1,2 ORDER BY 1,2""", 40)
q("F6 FAT FINGER vs its same-sender neighbour: amount ratio in powers of ten", """SELECT round(log10(a/ay),2) log10_ratio, count(*) n, round(avg((r=ry)::int),2) same_payee, round(avg((ccy=ccy_y)::int),2) same_ccy, round(avg((path=path_y)::int),2) same_path, round(median(abs(t-ty))) med_dt
  FROM pairs WHERE anom='FAT_FINGER_MISTAKE' AND sy=s AND anom_y='NONE' AND abs(j-i)=1 GROUP BY 1 ORDER BY 2 DESC""", 25)
q("F7 ACCOUNT REPLACEMENT vs its adjacent same-sender row: same amount? same payee?", """SELECT round(a/ay,4) amount_ratio, (r=ry) same_payee, (ccy=ccy_y) same_ccy, count(*) n FROM pairs WHERE anom='ACCOUNT_REPLACEMENT_SCAM' AND sy=s AND anom_y='NONE' AND abs(j-i)=1 GROUP BY 1,2,3 ORDER BY 4 DESC""", 15)
q("F8 CEO and RECALL vs adjacent same-sender row", """SELECT anom, round(median(a/ay),3) med_ratio, round(avg((r=ry)::int),3) same_payee, round(avg((a=ay)::int),3) same_amount, count(*) n FROM pairs WHERE anom IN ('CEO_SCAM','CUSTOMER_RECALL') AND sy=s AND anom_y='NONE' AND abs(j-i)=1 GROUP BY 1""")
q("F9 adjacent rows that are an unlabelled copy (same sender, payee, ccy) of an anomaly row", """SELECT anom, count(DISTINCT i) FILTER (abs(j-i)=1 AND sy=s AND ry=r AND ccy=ccy_y AND anom_y='NONE') with_adjacent_twin, count(DISTINCT i) rows_ FROM pairs WHERE anom<>'NONE' GROUP BY 1""")
