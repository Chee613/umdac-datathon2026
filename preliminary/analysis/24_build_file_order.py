"""One pass over the raw CSV keeping the physical row number, so analyses can use the file order.
Writes data/payments_ordered.parquet (no free-text columns)."""
import csv, sys, os, duckdb, time
src = sys.argv[1]
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data')
tmp = os.path.join(root, 'ordered_tmp.csv'); dst = os.path.join(root, 'payments_ordered.parquet')
csv.field_size_limit(10**9)
keep = ['EPOCH_SECONDS', 'CURRENCY_CODE', 'USD_AMOUNT', 'ORDERING_BIC8', 'BENEFICIARY_BIC8', 'BIC8_PATH', 'TOTAL_DURATION',
        'PARTICIPANT_COUNT', 'TRANSACTION_TYPE_CODE', 'ORDERING_ACCOUNT', 'BENEFICIARY_ACCOUNT', 'ORDERING_TYPE', 'BENEFICIARY_TYPE', 'ANOMALY_TYPE']
t = time.time()
with open(src, newline='', encoding='utf-8') as f, open(tmp, 'w', newline='', encoding='utf-8') as g:
    r = csv.reader(f); h = next(r); idx = [h.index(k) for k in keep]
    w = csv.writer(g); w.writerow(['FILE_ROW'] + keep)
    for n, row in enumerate(r):
        w.writerow([n] + [row[i] for i in idx])
print('csv pass', round(time.time() - t), 's')
con = duckdb.connect()
con.execute(f"COPY (SELECT * FROM read_csv('{tmp.replace(chr(92), '/')}', header=true, all_varchar=false, sample_size=200000)) TO '{dst.replace(chr(92), '/')}' (FORMAT parquet, COMPRESSION zstd)")
os.remove(tmp)
print(con.execute(f"SELECT count(*), min(FILE_ROW), max(FILE_ROW) FROM '{dst.replace(chr(92), '/')}'").fetchone(), 'total', round(time.time() - t), 's')
