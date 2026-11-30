"""Stations 4 (route), 2 (parties), 1 (clock), 5 (currency, conversions, duration), 3 (amount + FX).
All functions are vectorised over the base payments and write into the dict `T` (column -> np.ndarray)."""
import os

import numpy as np

# Ablation switches for the evidence study (comma list in MYGEN_ABLATE; empty in the submission).
ABL = set(x for x in os.environ.get("MYGEN_ABLATE", "").split(",") if x)
MAY1_UTC = 1682899200  # 2023-05-01 00:00:00


def _mvhg(rng, counts, n):
    """Exact 1-in-10 style thinning: draw n items without replacement from an urn with `counts`."""
    counts = np.asarray(counts, np.int64)
    tot = int(counts.sum())
    if "replacement" in ABL and tot > 0:
        return rng.multinomial(n, counts / tot)
    if n <= tot:
        return rng.multivariate_hypergeometric(counts, n, method="marginals")
    base = counts.copy()
    extra = rng.multinomial(n - tot, counts / tot) if tot > 0 else np.zeros_like(counts)
    return base + extra


def _expand(rng, counts):
    idx = np.repeat(np.arange(len(counts)), counts)
    rng.shuffle(idx)
    return idx


# ------------------------------------------------------------------ Station 4: route
def covered_lookup(W, h1, hl, rng):
    """Covered flag for (h1, hl): exact for stored corridors, propensity for unseen pairs."""
    key = h1 * W.NB + hl
    pos = np.searchsorted(W.ep_key, key)
    pos = np.minimum(pos, len(W.ep_key) - 1)
    found = W.ep_key[pos] == key
    cov = np.zeros(len(h1), bool)
    cov[found] = W.ep_cov[pos[found]]
    nf = ~found
    p = np.minimum(1.0, W.cov_out[h1[nf]] * W.cov_in[hl[nf]] / W.j["cov_rate_glob"] * W.j["resid_cov_scale"])
    cov[nf] = rng.random(nf.sum()) < p
    return cov


def routes(W, rng, n, T):
    j = W.j
    colors = np.append(W.ep_n, W.res_h1.sum())
    cnt = _mvhg(rng, colors, n)
    e = np.repeat(np.arange(len(W.ep_n)), cnt[:-1])
    h1 = W.ep_h1[e]
    hl = W.ep_hl[e]
    nr = int(cnt[-1])
    r1 = _expand(rng, _mvhg(rng, W.res_h1, nr))
    r2 = _expand(rng, _mvhg(rng, W.res_hl, nr))
    # residual pairs are 10M singletons: they are never one of the stored w>=2 corridors, never
    # self-loops and (almost) never repeat -> re-pair collisions by swapping receivers
    for _ in range(60):
        key = r1 * W.NB + r2
        pos = np.minimum(np.searchsorted(W.ep_key, key), len(W.ep_key) - 1)
        bad = (W.ep_key[pos] == key) | (r1 == r2)
        _, first_idx = np.unique(key, return_index=True)
        dup = np.ones(nr, bool); dup[first_idx] = False
        bad |= dup
        bi = np.nonzero(bad)[0]
        if len(bi) == 0 or "residual_collide" in ABL:
            break
        sw = rng.integers(0, nr, len(bi))
        r2[bi], r2[sw] = r2[sw], r2[bi].copy()
    h1 = np.concatenate([h1, r1])
    hl = np.concatenate([hl, r2])
    perm = rng.permutation(n)
    h1, hl = h1[perm], hl[perm]
    # visible hop count k (Geometric(1/e) extra hops), exact thinning of the 10M histogram
    k = _expand(rng, _mvhg(rng, np.array(j["k_hist"], np.int64), n)).astype(np.int64)
    k = np.maximum(k, 2)
    nmid = k - 2
    mids = _expand(rng, _mvhg(rng, W.mid_n, int(nmid.sum())))
    if "endpoints_indep" in ABL:   # naive: endpoints from independent marginals, no corridor structure
        hl = _expand(rng, _mvhg(rng, np.bincount(W.ep_hl, W.ep_n, W.NB).astype(np.int64) + W.res_hl, n))
    cov = covered_lookup(W, h1, hl, rng)
    if "covered_random" in ABL:
        cov = rng.random(n) < W.j["cov_rate_glob"]
    T["h1"], T["hl"], T["k"], T["cov_pair"] = h1, hl, k, cov
    T["mid_ptr"] = np.concatenate([[0], np.cumsum(nmid)])
    T["mids"] = mids
    # hidden links: per visible link, number of '...' entries
    hh = np.array(j["hidden_hist"], np.float64)
    nlinks = int((k - 1).sum())
    T["dots"] = rng.choice(len(hh), nlinks, p=hh / hh.sum()).astype(np.int64)
    T["link_ptr"] = np.concatenate([[0], np.cumsum(k - 1)])
    # endpoint swaps (independent): ORDERING_BIC8 / BENEFICIARY_BIC8
    ss = rng.random(n) < j["p_start_swap"]
    es = rng.random(n) < j["p_end_swap"]
    ob = h1.copy()
    bb = hl.copy()
    for flag, dst, pool, ref in ((ss, ob, W.sw_o, h1), (es, bb, W.sw_b, hl)):
        idx = np.nonzero(flag)[0]
        draw = _expand(rng, _mvhg(rng, pool, len(idx)))
        for _ in range(20):
            bad = draw == ref[idx]
            if not bad.any():
                break
            draw[bad] = rng.choice(len(pool), bad.sum(), p=pool / pool.sum())
        dst[idx] = draw
    T["obic"], T["bbic"], T["sswap"], T["eswap"] = ob, bb, ss, es


def visible_hops(T):
    """Flat visible hop list per row: vis (bank idx), vis_ptr, vis_row."""
    k = T["k"]
    n = len(k)
    ptr = np.concatenate([[0], np.cumsum(k)])
    vis = np.empty(ptr[-1], np.int64)
    first = ptr[:-1]
    last = ptr[1:] - 1
    vis[first] = T["h1"]
    vis[last] = T["hl"]
    midmask = np.ones(ptr[-1], bool)
    midmask[first] = False
    midmask[last] = False
    vis[midmask] = T["mids"]
    row = np.repeat(np.arange(n), k)
    return vis, ptr, row


# ------------------------------------------------------------------ Station 2: parties
def parties(W, rng, T, new_id):
    """Pick ordering and beneficiary customer units per bank by exact thinning of the 10M activity
    multisets. Unit -> (fresh synthetic id, type). Returns arrays of unit ids and types."""
    n = len(T["obic"])
    o_uid = np.empty(n, np.int64)
    o_type = np.empty(n, np.int8)
    b_uid = np.empty(n, np.int64)
    b_type = np.empty(n, np.int8)
    p_ob = 0.787
    # ordering side
    order = np.argsort(T["obic"], kind="stable")
    bounds = np.searchsorted(T["obic"][order], np.arange(W.NB + 1))
    for b in range(W.NB):
        rows = order[bounds[b]:bounds[b + 1]]
        if len(rows) == 0:
            continue
        lo, hi = W.u_ptr[b], W.u_ptr[b + 1]
        units = np.arange(lo, hi)
        w = W.u_no[lo:hi]
        units, w = units[w > 0], w[w > 0]
        if len(units) == 0:
            ids = new_id(len(rows))
            o_uid[rows] = ids
            o_type[rows] = (rng.random(len(rows)) < p_ob).astype(np.int8)
            continue
        cnt = _mvhg(rng, w, len(rows))
        pick = np.repeat(units, cnt)
        rng.shuffle(pick)
        o_uid[rows] = pick
        o_type[rows] = W.u_ot[pick]
    # beneficiary side: explicit units + compact singleton/2/3-count histogram units
    order = np.argsort(T["bbic"], kind="stable")
    bounds = np.searchsorted(T["bbic"][order], np.arange(W.NB + 1))
    for b in range(W.NB):
        rows = order[bounds[b]:bounds[b + 1]]
        if len(rows) == 0:
            continue
        lo, hi = W.u_ptr[b], W.u_ptr[b + 1]
        units = np.arange(lo, hi)
        w = W.u_nb[lo:hi]
        units, w = units[w > 0], w[w > 0]
        h = W.hist[b]  # [count-1, bt]
        comp_w = np.repeat(np.array([1, 1, 2, 2, 3, 3]), h.reshape(-1))
        comp_t = np.repeat(np.array([0, 1, 0, 1, 0, 1]), h.reshape(-1))
        allw = np.concatenate([w, comp_w])
        if len(allw) == 0:
            ids = new_id(len(rows))
            b_uid[rows] = ids
            b_type[rows] = (rng.random(len(rows)) < 0.288).astype(np.int8)
            continue
        cnt = _mvhg(rng, allw, len(rows))
        ne = len(units)
        ex_cnt, co_cnt = cnt[:ne], cnt[ne:]
        uid = np.concatenate([units, np.full(len(co_cnt), -1)])
        typ = np.concatenate([W.u_bt[units], comp_t.astype(np.int8)])
        used_c = np.nonzero(co_cnt)[0]
        uid[ne + used_c] = new_id(len(used_c))
        pick = np.repeat(np.arange(len(allw)), cnt)
        rng.shuffle(pick)
        b_uid[rows] = uid[pick]
        b_type[rows] = typ[pick]
    if "no_payee_localization" not in ABL:
        localize_payees(rng, T["obic"], o_uid, T["bbic"], b_uid, b_type)
    T["o_uid"], T["ot"], T["b_uid"], T["bt"] = o_uid, o_type, b_uid, b_type


def localize_payees(rng, obic, o_uid, bbic, b_uid, b_type, k_max=10, p=0.6):
    """Small payees have a regular payer: a beneficiary account with 2..k_max payments at a bank is, with
    probability p, moved onto the payer of its first payment by swapping beneficiary assignments within the
    same (beneficiary bank) -- every account keeps its payment count, every route and bank is unchanged.
    Calibrated on payments-per-(sender, payee) pair (sample A): JSD 0.049 -> 0.015 (real-vs-real 0.0085)."""
    n = len(b_uid)
    gkey = (bbic.astype(np.int64) << 40) ^ (obic.astype(np.int64) << 28) ^ o_uid.astype(np.int64)
    ukey = (bbic.astype(np.int64) << 32) | b_uid.astype(np.int64)
    order = np.lexsort((np.arange(n), ukey))
    us, ust = np.unique(ukey[order], return_index=True)
    cnt = np.diff(np.r_[ust, n])
    groups = {}
    for i, g in enumerate(gkey.tolist()):
        groups.setdefault(g, []).append(i)
    cand_units = np.nonzero((cnt >= 2) & (cnt <= k_max))[0]
    take = cand_units[rng.random(len(cand_units)) < p]
    for ui in take.tolist():
        rows = order[ust[ui]:ust[ui] + cnt[ui]].tolist()
        g = gkey[rows[0]]
        grp = groups[g]
        U = b_uid[rows[0]]
        for r2 in rows[1:]:
            if gkey[r2] == g:
                continue
            others = [r for r in grp if b_uid[r] != U]
            if not others:
                break
            r1 = others[int(rng.integers(0, len(others)))]
            b_uid[r1], b_uid[r2] = b_uid[r2], b_uid[r1]
            b_type[r1], b_type[r2] = b_type[r2], b_type[r1]


# ------------------------------------------------------------------ Station 1: clock
def clock(W, rng, T):
    j = W.j
    n = len(T["h1"])
    wk = rng.choice(13, n, p=np.array(j["week_share"]) / sum(j["week_share"]))
    wd = rng.choice(7, n, p=np.array(j["weekday_share"]) / sum(j["weekday_share"]))
    dtype = np.where(wd <= 4, 0, np.where(wd == 5, 1, 2))
    hour = np.empty(n, np.int64)
    for d in range(3):
        for t, lab in ((1, "B"), (0, "C")):
            m = (dtype == d) & (T["ot"] == t)
            cur = np.array(j["hour_curves"][f"{d}{lab}"])
            hour[m] = rng.choice(24, m.sum(), p=cur / cur.sum())
    sec = rng.integers(0, 3600, n)
    local = MAY1_UTC + (wk * 7 + wd) * 86400 + hour * 3600 + sec
    tzb = T["obic"] if "tz_obic" in ABL else T["h1"]
    off = np.rint(W.tz[W.bank_cc[tzb]] * 3600).astype(np.int64)
    T["epoch"] = local - off


# ------------------------------------------------------------------ Station 5: currency, conversions, duration
def currency_conv_duration(W, rng, T):
    j = W.j
    vis, ptr, row = visible_hops(T)
    n = len(T["h1"])
    homes = W.home[W.bank_cc[vis]]
    A, E = j["ccy_A"], j["ccy_E"]
    h1cc = W.bank_cc[T["h1"]]
    cur = np.empty(n, np.int64)
    step = 50_000
    for s in range(0, n, step):
        e = min(n, s + step)
        P = W.W[h1cc[s:e]].copy()
        M = np.ones_like(P)
        M[:, W.eur] = E
        M[:, W.usd] = E
        lo, hi = ptr[s], ptr[e]
        if "ccy_home_only" not in ABL:
            M[row[lo:hi] - s, homes[lo:hi]] = A
        else:
            P[:] = 0; M[:] = 1; P[np.arange(e - s), W.home[h1cc[s:e]]] = 1
        P *= M
        cs = np.cumsum(P, 1)
        u = rng.random(e - s) * cs[:, -1]
        cur[s:e] = (cs < u[:, None]).sum(1)
    T["ccy"] = np.minimum(cur, W.NK - 1)
    # conversions: adjacent visible hops with different home currencies
    same_row = row[1:] == row[:-1]
    diff = (homes[1:] != homes[:-1]) & same_row
    T["conv"] = np.bincount(row[1:][diff], minlength=n)
    # duration: visible bank delays + adjacent Covered link delays + Gamma(2,5)
    dsum = np.bincount(row, weights=W.delay[vis], minlength=n)
    a, b = vis[:-1][same_row], vis[1:][same_row]
    key = a * W.NB + b
    pos = np.minimum(np.searchsorted(W.link_key, key), len(W.link_key) - 1)
    hit = W.link_key[pos] == key
    ld = np.where(hit, W.link_delay[pos], 0.0)
    dsum += np.bincount(row[1:][same_row], weights=ld, minlength=n)
    T["dur"] = np.rint(dsum + rng.gamma(2.0, 5.0, n)).astype(np.int64)


# ------------------------------------------------------------------ Station 3: amount, FX, rounding
def fx_rate(W, ccy, epoch):
    day = np.clip(epoch // 86400 - W.fx_day0, 0, W.fx_lr.shape[1] - 1)
    return np.exp(W.fx_lr[ccy, day])


def _round_sig(x, s):
    m = np.floor(np.log10(np.maximum(x, 1e-12)))
    q = 10.0 ** (m - s + 1)
    return np.round(x / q) * q


def _round_grid(x, grid):
    m = 10.0 ** np.floor(np.log10(np.maximum(x, 1e-12)))
    mant = x / m
    g = np.array(grid + [10.0])
    i = np.abs(mant[:, None] - g[None, :]).argmin(1)
    return g[i] * m


def apply_rounding(W, rng, L):
    r = W.j["rounding"]
    names = ["none", "int", "s3", "s2", "s1", "q4", "q2"]
    p = np.array([r[k] for k in names])
    t = rng.choice(len(names), len(L), p=p / p.sum())
    out = L.copy()
    m = t == 1
    out[m] = np.round(L[m])
    for code, s in ((2, 3), (3, 2), (4, 1)):
        m = t == code
        out[m] = _round_sig(L[m], s)
    m = t == 5
    out[m] = _round_grid(L[m], [1.0, 2.5, 5.0, 7.5])
    m = t == 6
    out[m] = _round_grid(L[m], [1.0, 5.0])
    bad = out < 0.01
    out[bad] = L[bad]
    return out


def amounts(W, rng, T, ln_usd_override=None, skip_round=None, ff_k=None):
    n = len(T["h1"])
    cc = W.bank_cc[T["obic"]]
    ln = (W.alpha[cc] + W.j["beta_tier"] * W.tier[T["obic"]] + W.j["beta_bo"] * T["ot"]
          + W.j["beta_bb"] * T["bt"] + rng.normal(0.0, W.j["amount_sd"], n))
    if ln_usd_override is not None:
        m = ~np.isnan(ln_usd_override)
        ln[m] = ln_usd_override[m]
    rate = fx_rate(W, T["ccy"], T["epoch"])
    L = np.maximum(np.round(np.exp(ln) * rate, 2), 0.01)
    if ff_k is not None:
        m = ff_k != 0
        L[m] = np.maximum(np.round(L[m] * 10.0 ** ff_k[m], 2), 0.01)
    Lr = apply_rounding(W, rng, L) if "no_rounding" not in ABL else L.copy()
    if skip_round is not None:
        Lr[skip_round] = L[skip_round]
    T["local"] = Lr
    T["usd"] = np.maximum(np.round(Lr / rate, 2), 0.01)
