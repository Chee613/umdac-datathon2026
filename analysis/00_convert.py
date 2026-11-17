"""Convert the raw Swift CSV to Parquet once, so later queries are fast.
Drops the DISCLAIMER column (only row 1 is populated). Keeps every other field as-is."""
import duckdb, time, sys
src = sys.argv[1]
dst = "data/payments.parquet"
t = time.time()
con = duckdb.connect()
con.execute("SET threads TO 8; SET memory_limit='10GB'; SET preserve_insertion_order=false;")
con.execute(f"""
COPY (
  SELECT * EXCLUDE (DISCLAIMER)
  FROM read_csv('{src}', header=true, quote='"', escape='"', strict_mode=false,
                all_varchar=false, sample_size=200000, max_line_size=10000000)
) TO '{dst}' (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE 500000)
""")
print("done in", round(time.time()-t), "s")
print(con.execute(f"SELECT count(*) FROM '{dst}'").fetchone())
print(con.execute(f"DESCRIBE SELECT * FROM '{dst}'").fetchall())
