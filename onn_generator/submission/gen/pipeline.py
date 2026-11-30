"""Causal pipeline: Station 0 world -> 4 route (+swaps) -> 2 parties -> 7 anomaly labels/mules ->
1 clock -> 5 currency/conversions/duration -> 3 amount/FX/rounding -> 7 block expansion -> shuffle ->
6 text -> CSV. One seed; every station has its own child stream (SeedSequence.spawn)."""
import os
import time

import numpy as np
import polars as pl

from . import anomalies, stations
from .accounts import account_bodies
from .world import World

SEED = 20261204
N_ROWS = 1_000_000
STREAMS = ["plan", "route", "parties", "anom", "clock", "money", "amount", "amount_ovr", "expand", "shuffle",
           "text", "spare1", "spare2", "spare3"]
COLS = ["EPOCH_SECONDS", "CURRENCY_CODE", "USD_AMOUNT", "ORDERING_BIC8", "BENEFICIARY_BIC8", "BIC8_PATH",
        "TOTAL_DURATION", "CONTINUITY_QFLAG", "CURRENCY_CONVERSION_COUNT", "PARTICIPANT_COUNT",
        "TRANSACTION_TYPE_CODE", "ORDERING_ACCOUNT", "BENEFICIARY_ACCOUNT", "ORDERING_DETAILS",
        "ORDERING_TOKENS", "BENEFICIARY_DETAILS", "BENEFICIARY_TOKENS", "ORDERING_TYPE",
        "BENEFICIARY_TYPE", "ANOMALY_TYPE"]


def _log(msg, t0):
    print(f"[gen {time.perf_counter() - t0:6.1f}s] {msg}", flush=True)


def path_strings(W, T):
    """BIC8_PATH per base row (visible hops joined by ';', hidden links as '...')."""
    vis, ptr, row = stations.visible_hops(T)
    bic = W.bic
    dots = T["dots"]
    lptr = T["link_ptr"]
    out = np.empty(len(T["k"]), object)
    vl = vis.tolist()
    dl = dots.tolist()
    p = ptr.tolist()
    lp = lptr.tolist()
    for i in range(len(out)):
        a, b = p[i], p[i + 1]
        parts = [bic[vl[a]]]
        li = lp[i]
        for t in range(a + 1, b):
            d = dl[li + t - a - 1]
            if d:
                parts.extend(["..."] * d)
            parts.append(bic[vl[t]])
        out[i] = ";".join(parts)
    return out


def run(root: str, seed: int = SEED, n_rows: int = N_ROWS, text_engine=None):
    t0 = time.perf_counter()
    seed = int(os.environ.get("MYGEN_SEED", seed))  # experiments only (seed-robustness); unset in grading
    W = World(os.path.join(root, "ref"))
    ss = np.random.SeedSequence(seed).spawn(len(STREAMS))
    R = {k: np.random.default_rng(s) for k, s in zip(STREAMS, ss)}
    _log(f"world loaded: {W.NB} banks, {len(W.ep_n):,} corridors, {W.n_units:,} customer units", t0)

    counter = [W.n_units]

    def new_id(k):
        ids = np.arange(counter[0], counter[0] + k, dtype=np.int64)
        counter[0] += k
        return ids

    P = anomalies.plan(W, R["plan"], n_rows)
    nb = P["n_base"]
    T = {}
    stations.routes(W, R["route"], nb, T)
    _log(f"Station 4 routes for {nb:,} base payments", t0)
    stations.parties(W, R["parties"], T, new_id)
    _log("Station 2 parties", t0)
    anomalies.select(W, R["anom"], P, T, new_id)
    stations.clock(W, R["clock"], T)
    stations.currency_conv_duration(W, R["money"], T)
    _log("Stations 1/5 clock, currency, conversions, duration", t0)
    ln_ovr, skip, ff = anomalies.amount_overrides(W, R["amount_ovr"], T)
    stations.amounts(W, R["amount"], T, ln_ovr, skip, ff)
    _log("Station 3 amounts", t0)
    base, jcopy, epoch, usd, local = anomalies.expand(W, R["expand"], T)
    n = len(base)
    assert n == n_rows, (n, n_rows)
    perm = R["shuffle"].permutation(n)
    base, jcopy, epoch, usd = base[perm], jcopy[perm], epoch[perm], usd[perm]
    _log("Station 7 expansion + shuffle", t0)

    # ---- per-base-row strings ----
    paths = path_strings(W, T)
    nb_ = len(T["obic"])   # one call for both sides: a shared customer gets the same string as sender and payee
    ab, ai = account_bodies(W, np.concatenate([T["obic"], T["bbic"]]), np.concatenate([T["o_uid"], T["b_uid"]]))
    o_body, o_ib, b_body, b_ib = ab[:nb_], ai[:nb_], ab[nb_:], ai[nb_:]
    _log("paths and accounts", t0)
    k = T["k"]
    has_dots = np.bincount(np.repeat(np.arange(len(k)), k - 1), weights=T["dots"], minlength=len(k)) > 0
    tt = np.where(k == 2, "Direct", np.where(T["cov_pair"], "Covered", "Indirect"))
    lab_names = np.array([""] + anomalies.NAMES, dtype=object)
    cur_names = np.array(W.currencies, dtype=object)

    if text_engine == "placeholder":
        from .text_placeholder import render

        def text_engine(rows, rng):
            cco = np.array([W.countries[c] for c in W.bank_cc[T["obic"][rows]]], object)
            ccb = np.array([W.countries[c] for c in W.bank_cc[T["bbic"][rows]]], object)
            od, ot_ = render(rng, o_body[rows], o_ib[rows], T["ot"][rows] == 1, cco)
            bd, bt_ = render(rng, b_body[rows], b_ib[rows], T["bt"][rows] == 1, ccb)
            return od, ot_, bd, bt_
    else:
        from .text import TextEngine
        eng = TextEngine(W, T, o_body, o_ib, b_body, b_ib, os.path.join(root, "ref"), seed)
        bm = np.bincount(base, minlength=len(T["h1"])).astype(np.float64)
        hv = 1e18 if "no_herding" in stations.ABL else 15
        eng.prepare_ordering(bm, heavy=hv)
        eng.prepare_beneficiary(bm, heavy=hv)
        _log("ordering/beneficiary identities prepared (herded heavy accounts)", t0)

        def text_engine(rows, rng):
            od, otk = eng.ordering_text(rows)
            bd, btk = eng.beneficiary_text(rows)
            return od, otk, bd, btk
        _log("text engine ready", t0)

    out_path = os.path.join(root, "output.csv")
    step = 100_000
    with open(out_path, "wb") as fh:
        for s in range(0, n, step):
            e = min(n, s + step)
            bi = base[s:e]
            od, otk, bd, btk = text_engine(bi, np.random.default_rng([seed, 7, s]))
            if s % 300_000 == 0:
                _log(f"text chunk {s:,}", t0)
            df = pl.DataFrame({
                "EPOCH_SECONDS": epoch[s:e],
                "CURRENCY_CODE": cur_names[T["ccy"][bi]].tolist(),
                "USD_AMOUNT": usd[s:e],
                "ORDERING_BIC8": W.bic[T["obic"][bi]],
                "BENEFICIARY_BIC8": W.bic[T["bbic"][bi]],
                "BIC8_PATH": paths[bi].tolist(),
                "TOTAL_DURATION": T["dur"][bi],
                "CONTINUITY_QFLAG": np.where(has_dots[bi], "N", "Y"),
                "CURRENCY_CONVERSION_COUNT": T["conv"][bi],
                "PARTICIPANT_COUNT": k[bi],
                "TRANSACTION_TYPE_CODE": tt[bi],
                "ORDERING_ACCOUNT": ["_FAKE_" + x for x in o_body[bi]],
                "BENEFICIARY_ACCOUNT": ["_FAKE_" + x for x in b_body[bi]],
                "ORDERING_DETAILS": od.tolist(),
                "ORDERING_TOKENS": otk.tolist(),
                "BENEFICIARY_DETAILS": bd.tolist(),
                "BENEFICIARY_TOKENS": btk.tolist(),
                "ORDERING_TYPE": np.where(T["ot"][bi] == 1, "B", "C"),
                "BENEFICIARY_TYPE": np.where(T["bt"][bi] == 1, "B", "C"),
                "ANOMALY_TYPE": lab_names[T["lab"][bi]].tolist(),
            })
            df.select(COLS).write_csv(fh, include_header=(s == 0))
    _log(f"wrote {n:,} rows -> {out_path} ({os.path.getsize(out_path) / 1e6:.1f} MB)", t0)
    return out_path
