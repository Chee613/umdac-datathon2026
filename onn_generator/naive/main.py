"""Naive v0 generator (Phase 2 plumbing check, fallback only): every column is sampled independently
from its own marginal. Text and accounts are toy strings. Writes output.csv next to this file."""
import os

import numpy as np
import polars as pl

SEED = 20261204
N = 1_000_000
HERE = os.path.dirname(os.path.abspath(__file__))
COLS = ["EPOCH_SECONDS", "CURRENCY_CODE", "USD_AMOUNT", "ORDERING_BIC8", "BENEFICIARY_BIC8", "BIC8_PATH",
        "TOTAL_DURATION", "CONTINUITY_QFLAG", "CURRENCY_CONVERSION_COUNT", "PARTICIPANT_COUNT",
        "TRANSACTION_TYPE_CODE", "ORDERING_ACCOUNT", "BENEFICIARY_ACCOUNT", "ORDERING_DETAILS",
        "ORDERING_TOKENS", "BENEFICIARY_DETAILS", "BENEFICIARY_TOKENS", "ORDERING_TYPE",
        "BENEFICIARY_TYPE", "ANOMALY_TYPE"]


def _cat(rng, ref, name, n):
    k, c = ref[name + "_k"], ref[name + "_n"].astype(float)
    return k[rng.choice(len(k), n, p=c / c.sum())]


def _quant(rng, qs, n):
    return np.interp(rng.random(n), np.linspace(0, 1, len(qs)), qs)


def __main__():
    ref = np.load(os.path.join(HERE, "ref", "naive.npz"))
    ss = np.random.SeedSequence(SEED).spawn(20)
    r = [np.random.default_rng(s) for s in ss]
    df = {}
    df["EPOCH_SECONDS"] = _quant(r[0], ref["epoch_q"].astype(float), N).round().astype(np.int64)
    df["CURRENCY_CODE"] = _cat(r[1], ref, "CURRENCY_CODE", N)
    df["USD_AMOUNT"] = np.maximum(np.round(np.exp(_quant(r[2], ref["lnusd_q"], N)), 2), 0.01)
    df["ORDERING_BIC8"] = _cat(r[3], ref, "ORDERING_BIC8", N)
    df["BENEFICIARY_BIC8"] = _cat(r[4], ref, "BENEFICIARY_BIC8", N)
    pc = _cat(r[5], ref, "PARTICIPANT_COUNT", N).astype(np.int64)
    mids = _cat(r[6], ref, "ORDERING_BIC8", N * 2)
    path = []
    for i in range(N):
        k = int(pc[i])
        hops = [df["ORDERING_BIC8"][i]] + [mids[(i * 2 + j) % (2 * N)] for j in range(k - 2)] + [df["BENEFICIARY_BIC8"][i]]
        path.append(";".join(hops))
    df["BIC8_PATH"] = np.array(path)
    df["TOTAL_DURATION"] = np.maximum(np.expm1(_quant(r[7], ref["lndur_q"], N)).round(), 0).astype(np.int64)
    df["CONTINUITY_QFLAG"] = _cat(r[8], ref, "CONTINUITY_QFLAG", N)
    df["CURRENCY_CONVERSION_COUNT"] = _cat(r[9], ref, "CURRENCY_CONVERSION_COUNT", N).astype(np.int64)
    df["PARTICIPANT_COUNT"] = pc
    df["TRANSACTION_TYPE_CODE"] = _cat(r[10], ref, "TRANSACTION_TYPE_CODE", N)
    ids_o = r[11].integers(0, 300_000, N)
    ids_b = r[12].integers(0, 900_000, N)
    df["ORDERING_ACCOUNT"] = np.char.add("_FAKE_XX", np.char.zfill(ids_o.astype(str), 12))
    df["BENEFICIARY_ACCOUNT"] = np.char.add("_FAKE_XX", np.char.zfill(ids_b.astype(str), 12))
    nm = np.array(["ACME LTD", "JOHN SMITH", "MARIA ROSSI", "GLOBEX AG", "LI WEI"])
    df["ORDERING_DETAILS"] = nm[r[13].integers(0, 5, N)]
    df["ORDERING_TOKENS"] = np.full(N, "<business:8>")
    df["BENEFICIARY_DETAILS"] = nm[r[14].integers(0, 5, N)]
    df["BENEFICIARY_TOKENS"] = np.full(N, "<business:8>")
    df["ORDERING_TYPE"] = _cat(r[15], ref, "ORDERING_TYPE", N)
    df["BENEFICIARY_TYPE"] = _cat(r[16], ref, "BENEFICIARY_TYPE", N)
    df["ANOMALY_TYPE"] = _cat(r[17], ref, "ANOMALY_TYPE", N)
    out = pl.DataFrame({c: df[c] for c in COLS})
    out.write_csv(os.path.join(HERE, "output.csv"), float_precision=None)


if __name__ == "__main__":
    __main__()
