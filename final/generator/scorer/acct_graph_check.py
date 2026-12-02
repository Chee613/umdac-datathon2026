"""acct_graph_check.py -- account-graph structure checks that score.py and score_plus.py do not make (v49).

The leaderboard's Graph pillar (88.1 for v37e) is far below what score.py's bank graph predicts, so v49 looks at the
graph of ACCOUNTS (ORDERING_ACCOUNT -> BENEFICIARY_ACCOUNT): who pays whom, which customers both send and receive,
and how the network splits into connected pieces.

usage (first file is the reference; every other file is compared with it):
    python final/generator/scorer/acct_graph_check.py cache/orig_sample_a.parquet cache/orig_sample_b.parquet out.csv

Rows (lower JSD = closer to the reference; plain numbers should match the reference column):
  send_also_recv / recv_also_send   share of sender (receiver) accounts that also appear on the other side
  rows_sender_in_both / rows_recv_in_both   share of rows whose sender (receiver) account is in both roles
  both_vol_corr       correlation of log(payments sent) and log(payments received) for accounts in both roles
  P_send_both / P_recv_both   chance of being in both roles by log2 volume bucket (1, 2-3, 4-7, ..., 128+)
  P_r1_by_sbucket     chance a payment goes to a one-payment receiver, by the sender's log2 volume bucket
  recv_k1_n2_n3_n5    share of receivers with 2 / 3 / 5 payments that were all paid by one sender
  n_wcc / largest_wcc_share / n_comp_size2 / n_comp_size3   connected pieces of the undirected account graph
  wcc_size            JSD of the payment-weighted component-size histogram (log2 buckets)
  reciprocal_pairs    share of (sender, receiver) pairs whose reverse pair also exists
  sdeg_w / rdeg_w     payments per sender / receiver account (log2 buckets, payment-weighted)
  sdeg_u / rdeg_u     the same, per account (capped at 50)
  pair_mult           payments per (sender, receiver) pair (capped at 20, payment-weighted)
  out_distinct / in_distinct   distinct receivers per sender / distinct senders per receiver (capped at 50)
"""
from __future__ import annotations

import os
import sys

import numpy as np
import polars as pl
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.distance import jensenshannon


def _scan(p: str) -> pl.LazyFrame:
    return pl.scan_parquet(p) if p.endswith(".parquet") else pl.scan_csv(p, infer_schema=False)


def _hist(v, cap=None, log2=False, weights=None) -> np.ndarray:
    v = np.asarray(v)
    k = np.minimum(np.floor(np.log2(v)).astype(int), 20) if log2 else np.minimum(v, cap)
    return np.bincount(k, weights=weights)


def _fmt(xs) -> str:
    return " ".join(f"{x:.2f}" for x in xs)


def profile(path: str) -> dict:
    d = _scan(path).select(o="ORDERING_ACCOUNT", b="BENEFICIARY_ACCOUNT").collect()
    snd = d.group_by("o").len()
    rcv = d.group_by("b").len()
    S: dict = {}
    S["n_send"], S["n_recv"] = snd.height, rcv.height
    both = pl.Series(list(set(snd["o"].to_list()) & set(rcv["b"].to_list()))).implode()
    S["send_also_recv"] = float(snd["o"].is_in(both).mean())
    S["recv_also_send"] = float(rcv["b"].is_in(both).mean())
    S["rows_sender_in_both"] = float(d["o"].is_in(both).mean())
    S["rows_recv_in_both"] = float(d["b"].is_in(both).mean())
    j = snd.join(rcv, left_on="o", right_on="b", how="full", coalesce=True).fill_null(0)
    jb = j.filter((pl.col("len") > 0) & (pl.col("len_right") > 0))
    S["both_vol_corr"] = float(np.corrcoef(np.log(jb["len"].to_numpy()), np.log(jb["len_right"].to_numpy()))[0, 1])
    j = j.with_columns(sb=pl.min_horizontal(pl.col("len").clip(1).log(2).floor().cast(pl.Int32), 7),
                       rb=pl.min_horizontal(pl.col("len_right").clip(1).log(2).floor().cast(pl.Int32), 7))
    S["P_send_both"] = _fmt(j.filter(pl.col("len") > 0).group_by("sb").agg(p=(pl.col("len_right") > 0).mean()).sort("sb")["p"])
    S["P_recv_both"] = _fmt(j.filter(pl.col("len_right") > 0).group_by("rb").agg(p=(pl.col("len") > 0).mean()).sort("rb")["p"])
    x = d.join(snd.rename({"len": "sv"}), on="o").join(rcv.rename({"len": "rv"}), left_on="b", right_on="b")
    S["P_r1_by_sbucket"] = _fmt(x.group_by(k=pl.col("sv").log(2).floor().clip(0, 6)).agg(p=(pl.col("rv") == 1).mean()).sort("k")["p"])
    gk = d.group_by("b").agg(n=pl.len(), k=pl.col("o").n_unique())
    S["recv_k1_n2_n3_n5"] = _fmt((gk.filter(pl.col("n") == n)["k"] == 1).mean() for n in (2, 3, 5))
    # connected components of the undirected account graph
    nodes = pl.concat([snd["o"], rcv["b"]]).unique()
    idx = dict(zip(nodes.to_list(), range(len(nodes))))
    oi = np.fromiter((idx[a] for a in d["o"].to_list()), np.int64, d.height)
    bi = np.fromiter((idx[a] for a in d["b"].to_list()), np.int64, d.height)
    g = coo_matrix((np.ones(len(oi)), (oi, bi)), shape=(len(idx), len(idx))).tocsr()
    _, lab = connected_components(g, directed=False)
    cs = np.bincount(lab)
    S["n_wcc"], S["largest_wcc_share"] = int(len(cs)), float(cs.max() / len(idx))
    S["n_comp_size2"], S["n_comp_size3"] = int((cs == 2).sum()), int((cs == 3).sum())
    S["wcc_size"] = _hist(cs, log2=True, weights=cs)
    prs = d.group_by("o", "b").len()
    pr = prs.select("o", "b")
    S["reciprocal_pairs"] = pr.join(pr, left_on=["o", "b"], right_on=["b", "o"], how="semi").height / pr.height
    S["sdeg_w"] = _hist(snd["len"].to_numpy(), log2=True, weights=snd["len"].to_numpy())
    S["rdeg_w"] = _hist(rcv["len"].to_numpy(), log2=True, weights=rcv["len"].to_numpy())
    S["sdeg_u"] = _hist(snd["len"].to_numpy(), cap=50)
    S["rdeg_u"] = _hist(rcv["len"].to_numpy(), cap=50)
    S["pair_mult"] = _hist(prs["len"].to_numpy(), cap=20, weights=prs["len"].to_numpy())
    S["out_distinct"] = _hist(prs.group_by("o").len()["len"].to_numpy(), cap=50)
    S["in_distinct"] = _hist(prs.group_by("b").len()["len"].to_numpy(), cap=50)
    return S


def jsd(a: np.ndarray, b: np.ndarray) -> float:
    n = max(len(a), len(b))
    a, b = np.pad(a, (0, n - len(a))), np.pad(b, (0, n - len(b)))
    return float(jensenshannon(a / a.sum(), b / b.sum(), base=2))


def main() -> None:
    paths = sys.argv[1:]
    if len(paths) < 2:
        sys.exit(__doc__)
    P = [profile(p) for p in paths]
    names = ["/".join(os.path.abspath(p).replace("\\", "/").split("/")[-2:])[-30:] for p in paths]
    w = max(32, max(len(str(v)) for s in P for v in s.values() if isinstance(v, str)) + 2)
    print("check".ljust(22) + "".join(n.rjust(w) for n in names))
    for k, v in P[0].items():
        if isinstance(v, np.ndarray):
            cells = ["reference"] + [f"JSD {jsd(v, s[k]):.4f}" for s in P[1:]]
        else:
            cells = [f"{s[k]:.4f}" if isinstance(s[k], float) else str(s[k]) for s in P]
        print(k.ljust(22) + "".join(c.rjust(w) for c in cells))


if __name__ == "__main__":
    main()
