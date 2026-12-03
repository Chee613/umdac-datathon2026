"""v57: reference table of the busiest customer accounts in the original customer table.

The original data draws payments from a fixed customer table in which a few accounts are very busy (the top 2,000
senders make 36% of all rows). Each account belongs to one bank. This writes the top-K accounts by sending volume
and the top-K by receiving volume, with their bank, customer type per role and row counts in the 10M, so the
generator can give its busiest accounts of the same bank and type these account numbers.

Output: <out_dir>/world_top_accts.npz
  acct      : account strings joined by "\n" (utf-8 bytes)
  o_bank    : bank index (world bic_list order) of the account as sender, -1 if it never sends
  b_bank    : most common bank index as receiver, -1 if it never receives
  o_isb     : 1 business / 0 consumer as sender, -1 if it never sends
  b_isb     : same as receiver
  o_cnt     : rows as sender in the 10M
  b_cnt     : rows as receiver in the 10M
Usage: python top_accounts.py <payments.parquet> <out_dir> [k]
"""
import sys
from pathlib import Path

import numpy as np
import polars as pl


def main(parquet: str, out_dir: str, k: int) -> None:
    out = Path(out_dir)
    with np.load(out / "world_banks.npz") as z:
        bic_list = [row.tobytes().decode("ascii") for row in z["bic_bytes"]]
    bic_idx = {b: i for i, b in enumerate(bic_list)}

    d = pl.read_parquet(parquet, columns=["ORDERING_ACCOUNT", "ORDERING_BIC8", "ORDERING_TYPE",
                                          "BENEFICIARY_ACCOUNT", "BENEFICIARY_BIC8", "BENEFICIARY_TYPE"])
    o = d.group_by("ORDERING_ACCOUNT").agg(
        pl.len().alias("o_cnt"), pl.col("ORDERING_BIC8").mode().sort().first().alias("o_bic"),
        pl.col("ORDERING_TYPE").first().alias("o_type"),
    ).rename({"ORDERING_ACCOUNT": "acct"})
    b = d.group_by("BENEFICIARY_ACCOUNT").agg(
        pl.len().alias("b_cnt"), pl.col("BENEFICIARY_BIC8").mode().sort().first().alias("b_bic"),
        pl.col("BENEFICIARY_TYPE").first().alias("b_type"),
    ).rename({"BENEFICIARY_ACCOUNT": "acct"})
    del d
    t = o.join(b, on="acct", how="full", coalesce=True).with_columns(
        pl.col("o_cnt").fill_null(0), pl.col("b_cnt").fill_null(0))
    top_o = t.sort(["o_cnt", "acct"], descending=[True, False]).head(k)["acct"]
    top_b = t.sort(["b_cnt", "acct"], descending=[True, False]).head(k)["acct"]
    keep = t.filter(pl.col("acct").is_in(pl.concat([top_o, top_b]).unique().implode()))
    keep = keep.sort([pl.col("o_cnt") + pl.col("b_cnt"), "acct"], descending=[True, False])

    def bank(col):
        return np.array([bic_idx.get(x, -1) if x is not None else -1 for x in keep[col].to_list()], dtype=np.int16)

    def isb(col):
        return np.array([-1 if x is None else (1 if x == "B" else 0) for x in keep[col].to_list()], dtype=np.int8)

    missing = int((keep["o_bic"].is_not_null().to_numpy() & (bank("o_bic") < 0)).sum()
                  + (keep["b_bic"].is_not_null().to_numpy() & (bank("b_bic") < 0)).sum())
    accts = keep["acct"].to_list()
    assert all("\n" not in a for a in accts)
    np.savez_compressed(
        out / "world_top_accts.npz",
        acct=np.frombuffer("\n".join(accts).encode("utf-8"), dtype=np.uint8),
        o_bank=bank("o_bic"), b_bank=bank("b_bic"), o_isb=isb("o_type"), b_isb=isb("b_type"),
        o_cnt=keep["o_cnt"].to_numpy().astype(np.int32), b_cnt=keep["b_cnt"].to_numpy().astype(np.int32),
    )
    size = (out / "world_top_accts.npz").stat().st_size
    print(f"{len(accts):,} accounts (top {k:,} senders + top {k:,} receivers), banks missing from world: {missing}, "
          f"sender rows covered {keep['o_cnt'].sum() / 1e7:.1%}, receiver rows covered {keep['b_cnt'].sum() / 1e7:.1%}, "
          f"file {size:,} B")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 10000)
