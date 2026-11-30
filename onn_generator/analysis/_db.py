"""Shared duckdb connection helper for onn_generator analysis (analysis only, never shipped)."""
import os
import duckdb

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PQ = os.path.join(ROOT, "data", "payments.parquet").replace("\\", "/")
OUT = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(OUT, exist_ok=True)


def con(threads: int = 10, mem: str = "8GB"):
    c = duckdb.connect()
    c.execute(f"SET threads TO {threads}; SET memory_limit='{mem}'; SET enable_progress_bar=false;")
    c.execute(f"CREATE VIEW p AS SELECT * FROM read_parquet('{PQ}')")
    return c


def q(c, sql: str):
    return c.execute(sql).fetchall()


def df(c, sql: str):
    import polars as pl
    return pl.from_arrow(c.execute(sql).arrow())
