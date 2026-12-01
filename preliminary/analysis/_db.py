"""Shared DuckDB view + pretty-printer used by every analysis script."""
import duckdb, sys, os
PARQ = os.environ.get('PAYMENTS_PARQUET') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'payments.parquet')
PARQ = PARQ.replace(chr(92), '/')
con = duckdb.connect()
con.execute("SET threads TO 8; SET memory_limit='10GB';")
con.execute(f"""
CREATE OR REPLACE VIEW p AS
SELECT *,
  make_timestamp(EPOCH_SECONDS*1000000) AS ts,
  substr(ORDERING_BIC8,5,2)     AS o_cc,
  substr(BENEFICIARY_BIC8,5,2)  AS b_cc,
  len(BIC8_PATH) - len(replace(BIC8_PATH,';','')) + 1 AS path_len,
  BIC8_PATH LIKE '%...%'        AS has_gap,
  coalesce(ANOMALY_TYPE,'NONE') AS anom
FROM '{PARQ}'
""")
def q(title, sql, n=60):
    print(f"\n### {title}")
    try:
        r = con.execute(sql); cols = [d[0] for d in r.description]
        print(" | ".join(cols))
        for row in r.fetchmany(n):
            print(" | ".join("" if v is None else (f"{v:.4g}" if isinstance(v, float) else str(v)) for v in row))
    except Exception as e:
        print("ERROR", e)
    sys.stdout.flush()
