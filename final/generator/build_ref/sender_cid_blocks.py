"""Build ref/sender_cid_blocks.json (2026-11-30).

Real data: sender (ordering) accounts come from ONE customer list of 1,000,000 numbers sorted A-Z by
country code. For the 65 IBAN countries (customer number readable) the blocks are strictly alphabetical
with zero overlaps (e.g. AZ ends at 24,202, BA starts at 24,203) and block size ~ 1.07 x the country's
distinct sender accounts. Receivers are NOT from blocks (spread over 0..999,999).
Non-IBAN countries: their blocks fill the gaps between IBAN blocks in alphabetical order, split in
proportion to their distinct sender accounts.
"""
import json
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[3]


def build_sender_cid_blocks(ref_dir: str | Path | None = None) -> None:
    """Build ref/sender_cid_blocks.json in target ref_dir."""
    target_dir = Path(ref_dir) if ref_dir is not None else ROOT / "final" / "generator" / "submission" / "ref"
    con = duckdb.connect()
    con.execute(f"""CREATE TABLE so AS SELECT DISTINCT SUBSTR(ORDERING_BIC8, 5, 2) cc, ORDERING_ACCOUNT a
                    FROM read_parquet('{(ROOT / 'data/payments.parquet').as_posix()}')""")
    d = con.execute("""SELECT cc, COUNT(*) n, COUNT(cid) n_iban, MIN(cid) lo, MAX(cid) hi FROM (
        SELECT cc, TRY_CAST(CASE WHEN regexp_matches(a, '^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{10,}$') THEN RIGHT(a, 14) END AS BIGINT) cid
        FROM so) GROUP BY 1 ORDER BY 1""").df()
    con.close()
    known = d.n_iban >= 20
    blocks, prev_hi, pending = {}, -1, []

    def flush(next_lo):
        tot = sum(n for _, n in pending)
        start, room = prev_hi + 1, next_lo - prev_hi - 1
        for cc, n in pending:
            size = max(1, round(room * n / tot))
            blocks[cc] = [int(start), int(min(start + size - 1, next_lo - 1))]
            start += size
        pending.clear()

    for r in d.itertuples():
        if known[r.Index]:
            if pending:
                flush(r.lo)
            blocks[r.cc] = [int(r.lo), int(r.hi)]
            prev_hi = r.hi
        else:
            pending.append((r.cc, int(r.n)))
    if pending:
        flush(1_000_000)
    out = target_dir / "sender_cid_blocks.json"
    out.write_text(json.dumps(blocks), encoding="utf-8")
    print(len(blocks), "countries,", int(known.sum()), "measured directly ->", out, out.stat().st_size, "bytes")
    for cc in ["AE", "BR", "CA", "CN", "DE", "US"]:
        print(cc, blocks.get(cc))


if __name__ == "__main__":
    build_sender_cid_blocks()
