"""Copy of analysis/00_convert.py with preserve_insertion_order=true, so the parquet keeps the
CSV row order (deterministic). The original script sets it to false, which lets duckdb write
row groups in thread-completion order; build_samples.py then picks different rows each conversion."""
import duckdb, time, sys
src = sys.argv[1]
dst = sys.argv[2] if len(sys.argv) > 2 else "data/payments.parquet"
t = time.time()
con = duckdb.connect()
con.execute("SET threads TO 8; SET memory_limit='10GB'; SET preserve_insertion_order=true;")
con.execute(f"""
COPY (
  SELECT * EXCLUDE (DISCLAIMER)
  FROM read_csv('{src}', header=true, quote='"', escape='"', strict_mode=false,
                all_varchar=false, sample_size=200000, max_line_size=10000000)
) TO '{dst}' (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE 500000)
""")
print("done in", round(time.time()-t), "s")
print(con.execute(f"SELECT count(*) FROM '{dst}'").fetchone())
print(con.execute(f"SELECT EPOCH_SECONDS FROM '{dst}' LIMIT 1").fetchone())
