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

# --- neighbours of anomaly rows: same sender within +-5 rows (excluding rows with the same label) ---
con.execute("""CREATE TEMP TABLE probe AS SELECT * FROM po WHERE anom<>'NONE' OR i%2000=0""")
con.execute("""CREATE TEMP TABLE offs AS SELECT unnest([-5,-4,-3,-2,-1,1,2,3,4,5]) k""")
con.execute("""CREATE TEMP TABLE pairs AS SELECT x.i, x.anom, x.s, x.r, x.a, x.t, x.ccy, x.path, x.d, y.i j, y.anom anom_y, y.s sy, y.r ry, y.a ay, y.t ty, y.ccy ccy_y, y.path path_y, y.d dy
  FROM probe x CROSS JOIN offs o JOIN po y ON y.i = x.i + o.k""")
q("F4 anomaly rows: a row within +-5 rows from the SAME sender (excluding same-label rows)", """SELECT anom, count(DISTINCT i) rows_, round(100.0*count(DISTINCT i) FILTER (sy=s AND anom_y<>anom)/count(DISTINCT i),1) pct_with_same_sender_neighbour,
  round(100.0*count(DISTINCT i) FILTER (sy=s AND ry=r AND anom_y<>anom)/count(DISTINCT i),1) pct_same_sender_and_payee FROM pairs GROUP BY 1 ORDER BY 1""")
q("F5 those neighbours: distance in rows (1 = adjacent)", """SELECT anom, abs(j-i) dist, count(*) n FROM pairs WHERE sy=s AND anom_y<>anom AND anom<>'NONE' GROUP BY 1,2 ORDER BY 1,2""", 40)
q("F6 FAT FINGER vs its same-sender neighbour: amount ratio in powers of ten", """SELECT round(log10(a/ay),2) log10_ratio, count(*) n, round(avg((r=ry)::int),2) same_payee, round(avg((ccy=ccy_y)::int),2) same_ccy, round(avg((path=path_y)::int),2) same_path, round(median(abs(t-ty))) med_dt
  FROM pairs WHERE anom='FAT_FINGER_MISTAKE' AND sy=s AND anom_y='NONE' AND abs(j-i)=1 GROUP BY 1 ORDER BY 2 DESC""", 25)
q("F7 ACCOUNT REPLACEMENT vs its adjacent same-sender row: same amount? same payee?", """SELECT round(a/ay,4) amount_ratio, (r=ry) same_payee, (ccy=ccy_y) same_ccy, count(*) n FROM pairs WHERE anom='ACCOUNT_REPLACEMENT_SCAM' AND sy=s AND anom_y='NONE' AND abs(j-i)=1 GROUP BY 1,2,3 ORDER BY 4 DESC""", 15)
q("F8 CEO and RECALL vs adjacent same-sender row", """SELECT anom, round(median(a/ay),3) med_ratio, round(avg((r=ry)::int),3) same_payee, round(avg((a=ay)::int),3) same_amount, count(*) n FROM pairs WHERE anom IN ('CEO_SCAM','CUSTOMER_RECALL') AND sy=s AND anom_y='NONE' AND abs(j-i)=1 GROUP BY 1""")
q("F9 adjacent rows that are an unlabelled copy (same sender, payee, ccy) of an anomaly row", """SELECT anom, count(DISTINCT i) FILTER (abs(j-i)=1 AND sy=s AND ry=r AND ccy=ccy_y AND anom_y='NONE') with_adjacent_twin, count(DISTINCT i) rows_ FROM pairs WHERE anom<>'NONE' GROUP BY 1""")
