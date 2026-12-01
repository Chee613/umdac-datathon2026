"""Build ref/acct_var_first.json for the generator (2026-11-30).

Real data: in 255 of 2,220 non-IBAN banks the leading number of the account body is printed without
zero padding -- some accounts are exactly one digit shorter (14% overall, never two), and full-length
ones almost never start with '0'. This stores, per such bank, the share of accounts that are one
digit shorter and the full length of the leading number. Account-level (distinct accounts), all 10M rows.
v33: also stores the share of PAYMENTS made by the shorter accounts, separately as sender and as receiver made by the shorter accounts. Short numbers belong to
the busiest customers (e.g. 28% of accounts but 86% of rows in one bank), so the generator gives the short form
to its busiest accounts until this row share is reached.
"""
import json
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[3]


def build_acct_var_first(ref_dir: str | Path | None = None) -> None:
    """Build ref/acct_var_first.json in target ref_dir."""
    target_dir = Path(ref_dir) if ref_dir is not None else ROOT / "final" / "generator" / "submission" / "ref"
    con = duckdb.connect()
    con.execute(f"""CREATE TABLE b AS SELECT DISTINCT bic, SUBSTR(acc, 7) body FROM (
        SELECT ORDERING_BIC8 bic, ORDERING_ACCOUNT acc FROM read_parquet('{(ROOT / 'data/payments.parquet').as_posix()}')
        UNION ALL SELECT BENEFICIARY_BIC8, BENEFICIARY_ACCOUNT FROM read_parquet('{(ROOT / 'data/payments.parquet').as_posix()}'))
        WHERE NOT regexp_matches(acc, '^_FAKE_[A-Z]{{2}}[0-9]{{2}}')""")
    con.execute(f"""CREATE TABLE rw AS SELECT bic, SUBSTR(acc, 7) body, role, COUNT(*) n FROM (
        SELECT ORDERING_BIC8 bic, ORDERING_ACCOUNT acc, 'o' role FROM read_parquet('{(ROOT / 'data/payments.parquet').as_posix()}')
        UNION ALL SELECT BENEFICIARY_BIC8, BENEFICIARY_ACCOUNT, 'b' FROM read_parquet('{(ROOT / 'data/payments.parquet').as_posix()}'))
        WHERE NOT regexp_matches(acc, '^_FAKE_[A-Z]{{2}}[0-9]{{2}}') GROUP BY 1, 2, 3""")
    d = con.execute("""WITH r AS (SELECT bic, LENGTH(REGEXP_EXTRACT(body, '^[0-9]+')) r1 FROM b),
        s AS (SELECT bic, MAX(r1) mx FROM r GROUP BY 1 HAVING COUNT(DISTINCT r1) > 1 AND COUNT(*) >= 30 AND MIN(r1) >= MAX(r1) - 1)
        SELECT bic, ROUND(AVG((r1 < mx)::INT), 4) p_short, ANY_VALUE(mx) mx FROM r JOIN s USING (bic) GROUP BY 1 ORDER BY 1""").fetchall()
    pr: dict[str, dict[str, float]] = {}
    for bic, role, share in con.execute("""WITH s AS (SELECT bic, MAX(LENGTH(REGEXP_EXTRACT(body, '^[0-9]+'))) mx FROM rw GROUP BY 1)
        SELECT bic, role, ROUND(SUM(n * (LENGTH(REGEXP_EXTRACT(body, '^[0-9]+')) < mx)::INT) / SUM(n), 4)
        FROM rw JOIN s USING (bic) GROUP BY 1, 2""").fetchall():
        pr.setdefault(bic, {})[role] = float(share)
    con.close()
    out = target_dir / "acct_var_first.json"
    out.write_text(json.dumps({b: [float(p), int(m), pr.get(b, {}).get('o', float(p)), pr.get(b, {}).get('b', float(p))] for b, p, m in d}), encoding="utf-8")
    print(len(d), "banks;", "->", out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    build_acct_var_first()
