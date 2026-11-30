"""Station 7: anomaly planning, selection on base payments, amount overrides and block expansion."""
import numpy as np

from .stations import ABL, _expand, _mvhg, covered_lookup, fx_rate

NAMES = ["ROMANCE_SCAM", "FAT_FINGER_MISTAKE", "CEO_SCAM", "DUPLICATE_PAYMENT", "ACCOUNT_REPLACEMENT_SCAM",
         "CUSTOMER_RECALL"]
CODE = {n: i + 1 for i, n in enumerate(NAMES)}  # 0 = normal


def _blocks(rng, hist, total):
    if total < 2:
        return []
    ks = np.array([int(k) for k in hist])
    p = np.array([hist[k] for k in hist], np.float64)
    p /= p.sum()
    sizes, s = [], 0
    while s < total:
        b = int(rng.choice(ks, p=p))
        sizes.append(b)
        s += b
    excess = s - total
    while excess > 0:
        i = len(sizes) - 1
        while i >= 0 and sizes[i] <= 2:
            i -= 1
        if i < 0:
            sizes.pop()
            excess -= 2
            continue
        sizes[i] -= 1
        excess -= 1
    return sizes


def plan(W, rng, N):
    j = W.j
    c10 = j["anomaly_counts_10m"]
    normal10 = j["n_rows_10m"] - sum(c10[k] for k in NAMES)
    cnt = _mvhg(rng, np.array([normal10] + [c10[k] for k in NAMES], np.int64), N)
    n = dict(zip(["NORMAL"] + NAMES, cnt.tolist()))
    rom = _blocks(rng, j["romance_block_hist"], n["ROMANCE_SCAM"])
    dup = _blocks(rng, j["dup_block_hist"], n["DUPLICATE_PAYMENT"])
    if "anomaly_random" in ABL:
        rom, dup = [], []
    n_base = N - (sum(rom) - len(rom)) - (sum(dup) - len(dup))
    return {"n": n, "rom_sizes": np.array(rom, np.int64), "dup_sizes": np.array(dup, np.int64), "n_base": n_base}


def select(W, rng, P, T, new_id):
    """Label base rows. Scams pay into the shared mule pool (no end swap); romance senders are
    consumers with no start swap; CEO senders are businesses."""
    nb = len(T["h1"])
    lab = np.zeros(nb, np.int64)
    blk = np.ones(nb, np.int64)
    free = np.ones(nb, bool)

    def take(mask, k, code):
        cand = np.nonzero(mask & free)[0]
        k = min(k, len(cand))
        pick = rng.choice(cand, k, replace=False)
        lab[pick] = code
        free[pick] = False
        return pick

    n = P["n"]
    if "anomaly_random" in ABL:   # naive: random labels on random rows, no mechanisms
        for code, k in ((CODE[x], n[x]) for x in NAMES):
            pick = rng.choice(np.nonzero(free)[0], k, replace=False); lab[pick] = code; free[pick] = False
        T["lab"], T["blk"] = lab, blk
        P["rom_sizes"] = np.zeros(0, np.int64); P["dup_sizes"] = np.zeros(0, np.int64)
        return
    # romance victims: consumers, no start swap, sender country ~ empirical victim-country mix
    a0 = W.j["anomaly"]
    occ = a0.get("romance_occ", {})
    nr = len(P["rom_sizes"])
    cc_of = W.bank_cc[T["obic"]]
    ccs = list(occ.keys())
    cw = np.array([occ[c] for c in ccs], np.float64)
    want = rng.multinomial(nr, cw / cw.sum()) if nr and len(ccs) else np.zeros(0, np.int64)
    r_list = []
    for c, k in zip(ccs, want):
        if k == 0 or c not in W.countries:
            continue
        m = (T["ot"] == 0) & ~T["sswap"] & (cc_of == W.countries.index(c)) & free
        cand = np.nonzero(m)[0]
        pick = rng.choice(cand, min(k, len(cand)), replace=False)
        lab[pick] = CODE["ROMANCE_SCAM"]; free[pick] = False; r_list.append(pick)
    r = np.concatenate(r_list) if r_list else np.zeros(0, np.int64)
    if len(r) < nr:
        r = np.concatenate([r, take((T["ot"] == 0) & ~T["sswap"], nr - len(r), CODE["ROMANCE_SCAM"])])
    rng.shuffle(r)
    blk[r] = P["rom_sizes"][: len(r)]
    newacc = r[rng.random(len(r)) < a0.get("romance_new_acct", 0.0)]
    T["o_uid"][newacc] = new_id(len(newacc))
    take(T["ot"] == 1, n["CEO_SCAM"], CODE["CEO_SCAM"])
    d = take(np.ones(nb, bool), len(P["dup_sizes"]), CODE["DUPLICATE_PAYMENT"])
    blk[d] = P["dup_sizes"][: len(d)]
    take(np.ones(nb, bool), n["FAT_FINGER_MISTAKE"], CODE["FAT_FINGER_MISTAKE"])
    take(np.ones(nb, bool), n["ACCOUNT_REPLACEMENT_SCAM"], CODE["ACCOUNT_REPLACEMENT_SCAM"])
    take(np.ones(nb, bool), n["CUSTOMER_RECALL"], CODE["CUSTOMER_RECALL"])
    # mule pool beneficiaries
    a = W.j["anomaly"]
    scam = np.nonzero(np.isin(lab, [CODE["ROMANCE_SCAM"], CODE["CEO_SCAM"], CODE["ACCOUNT_REPLACEMENT_SCAM"]]))[0]
    mule_n = np.array(a["mule_n"], np.int64)
    pick = _expand(rng, _mvhg(rng, mule_n, len(scam)))
    mule_ids = new_id(len(mule_n))
    mbank = np.array(a["mule_bank"], np.int64)[pick]
    T["hl"][scam] = mbank
    T["bbic"][scam] = mbank
    T["eswap"][scam] = False
    T["b_uid"][scam] = mule_ids[pick]
    T["bt"][scam] = np.array(a["mule_B"], np.int8)[pick]
    T["cov_pair"][scam] = covered_lookup(W, T["h1"][scam], T["hl"][scam], rng)
    T["lab"], T["blk"] = lab, blk


def amount_overrides(W, rng, T):
    """ln(USD) overrides (romance anchor, CEO mixture), rounding skips (romance) and fat-finger k."""
    a = W.j["anomaly"]
    lab = T["lab"]
    nb = len(lab)
    ln = np.full(nb, np.nan)
    m = lab == CODE["ROMANCE_SCAM"]
    ln[m] = rng.normal(a["romance_anchor_mean"], a["romance_anchor_sd"], m.sum())
    T["rom_anchor"] = ln.copy()
    m = lab == CODE["CEO_SCAM"]
    comp = rng.choice(3, m.sum(), p=np.array(a["ceo_w"]) / sum(a["ceo_w"]))
    ln[m] = rng.normal(np.array(a["ceo_mu"])[comp], np.array(a["ceo_sd"])[comp])
    ff = np.zeros(nb, np.int64)
    m = lab == CODE["FAT_FINGER_MISTAKE"]
    ff[m] = rng.choice(np.array(a["ff_k"]), m.sum())
    skip = lab == CODE["ROMANCE_SCAM"]
    return ln, skip, ff


def expand(W, rng, T):
    """Final row list: base rows + copies for romance / duplicate blocks. Returns base index per final
    row and per-row epoch / usd / local overrides."""
    a = W.j["anomaly"]
    blk = T["blk"]
    base = np.repeat(np.arange(len(blk)), blk)
    j = np.arange(len(base)) - np.repeat(np.cumsum(blk) - blk, blk)
    epoch = T["epoch"][base].copy()
    usd = T["usd"][base].copy()
    local = T["local"][base].copy()
    lab = T["lab"][base]
    # romance: escalating unrounded amounts, exponential gaps, copied route/duration/accounts/text
    m = lab == CODE["ROMANCE_SCAM"]
    if m.any():
        idx = np.nonzero(m)[0]
        gaps = rng.exponential(a["romance_gap_mean"], len(idx))
        gaps[j[idx] == 0] = 0
        grp = base[idx]
        cg = np.cumsum(gaps)
        start = np.r_[0, np.nonzero(np.diff(grp))[0] + 1]
        offs = cg - np.repeat(cg[start], np.diff(np.r_[start, len(idx)]))
        epoch[idx] = T["epoch"][grp] + np.rint(offs).astype(np.int64)
        lnu = T["rom_anchor"][grp] + j[idx] * np.log(1.5) + rng.normal(0, a["romance_noise_sd"], len(idx))
        ccy = T["ccy"][grp]
        rate = fx_rate(W, ccy, epoch[idx])
        L = np.maximum(np.round(np.exp(lnu) * rate, 2), 0.01)
        local[idx] = L
        usd[idx] = np.maximum(np.round(L / rate, 2), 0.01)
    # duplicates: k exact clones, timestamps i.i.d. U[a, a + 7200]
    m = lab == CODE["DUPLICATE_PAYMENT"]
    if m.any():
        idx = np.nonzero(m)[0]
        epoch[idx] = T["epoch"][base[idx]] + rng.integers(0, a["dup_window_s"] + 1, len(idx))
    return base, j, epoch, usd, local
