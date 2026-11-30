"""Synthetic account identifiers.

Swift's accounts encode a customer id (cid) from an alphabetical-by-country customer table, so the cid
magnitude (and therefore the digit mix of every account line) depends on the country. Each customer unit
gets a cid drawn deterministically (hash of its unit id) from the per-(bank country, role) cid histogram
(100 bins of 10,000; aggregate counts only), made unique within its bank.

Copy-safety (no original account string can be reproduced):
  * IBAN countries: CC + check + bank4 + 14-digit cid. The original check digits are exactly cid mod 97
    (100.0 % of 10M accounts); ours are (cid mod 97 + 1) mod 97, so an equal string is impossible.
  * Non-IBAN masks with > 6 digit slots: the original always leaves the pad slots at 0; we put a nonzero
    digit in the first pad slot (7th digit from the right), so an equal string is impossible.
  * Masks with <= 6 digit slots show only the last digits of a cid; these can coincide by chance (a few
    dozen strings, reported by check V5)."""
import numpy as np

_LET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _mix(x):
    x = (np.asarray(x, np.uint64) + np.uint64(0x9E3779B97F4A7C15)) & np.uint64(0xFFFFFFFFFFFFFFFF)
    x = (x ^ (x >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9) & np.uint64(0xFFFFFFFFFFFFFFFF)
    x = (x ^ (x >> np.uint64(27))) * np.uint64(0x94D049BB133111EB) & np.uint64(0xFFFFFFFFFFFFFFFF)
    return x ^ (x >> np.uint64(31))


def draw_cids(W, bank, uid):
    """Deterministic cid in [0, 999,998] for each (bank, uid) pair, unique within each bank."""
    bank = np.asarray(bank, np.int64)
    uid = np.asarray(uid, np.int64)
    h1 = _mix(uid.astype(np.uint64))
    h2 = _mix(h1)
    u1 = (h1 >> np.uint64(11)).astype(np.float64) / float(1 << 53)
    u2 = (h2 >> np.uint64(11)).astype(np.float64) / float(1 << 53)
    cc = W.bank_cc[bank]
    is_o = (uid < W.n_units) & (W.u_no[np.minimum(uid, W.n_units - 1)] > 0)
    cid = np.empty(len(uid), np.int64)
    H = W.cid_hist
    for c in np.unique(cc):
        for role in (0, 1):
            m = (cc == c) & (is_o == (role == 0))
            if not m.any():
                continue
            h = H[c, role] if H is not None else np.zeros(100)
            if h.sum() <= 0:
                h = H[c].sum(0) if H is not None and H[c].sum() > 0 else np.ones(100)
            cdf = np.cumsum(h / h.sum())
            b = np.minimum(np.searchsorted(cdf, u1[m]), 99)
            cid[m] = np.minimum(b * 10_000 + (u2[m] * 10_000).astype(np.int64), 999_998)
    # unique within bank: walk forward (deterministic order by uid)
    order = np.lexsort((uid, bank))
    used = {}
    cl, bl = cid.tolist(), bank.tolist()
    for i in order.tolist():
        s = used.setdefault(bl[i], set())
        c = cl[i]
        while c in s:
            c = (c + 7919) % 999_999
        s.add(c)
        cl[i] = c
    return np.array(cl, np.int64), h1


def iban(cc: str, bank4: str, cid: int) -> str:
    return f"{cc}{(cid % 97 + 1) % 97:02d}{bank4}{cid:014d}"


def fill_mask(shape: str, cid: int, bank: int, salt: int, ltpl: str = "") -> str:
    nd = shape.count("9")
    digits = list(str(cid).zfill(nd)[-nd:]) if nd else []
    if nd > 6:
        digits[nd - 7] = str(1 + salt % 9)          # nonzero pad digit -> never equal to an original
    out, di, li = [], 0, 0
    for ch in shape:
        if ch == "9":
            out.append(digits[di]); di += 1
        elif ch == "A":
            fixed = ltpl[li] if li < len(ltpl) and ltpl[li] != "?" else None
            out.append(fixed or _LET[(bank * 7 + li * 11 + salt * (li + 1)) % 26]); li += 1
        else:
            out.append(ch)
    return "".join(out)


def account_bodies(W, bank: np.ndarray, uid: np.ndarray):
    """Return (body strings per row, is_iban per row) for (bank, uid) pairs."""
    key = bank.astype(np.int64) * (1 << 32) + uid.astype(np.int64)
    uk, inv = np.unique(key, return_inverse=True)
    ub = (uk >> 32).astype(np.int64)
    uu = (uk & ((1 << 32) - 1)).astype(np.int64)
    cids, salt = draw_cids(W, ub, uu)
    salt = (salt % np.uint64(1_000_003)).astype(np.int64)
    bodies = []
    isib = np.zeros(len(uk), bool)
    for i, (b, c, s) in enumerate(zip(ub.tolist(), cids.tolist(), salt.tolist())):
        cc_i = W.bank_cc[b]
        if W.iban[cc_i]:
            bodies.append(iban(W.countries[cc_i], W.bic[b][:4], c))
            isib[i] = True
        else:
            sh = W.shapes[W.bank_shape[b]] or "99999999"
            lt = W.bank_ltpl[b]
            if W.bank_shape2[b] and (s % 10007) / 10007.0 < W.bank_p2[b]:
                sh = W.shapes[W.bank_shape2[b]]
                lt = ""
            if sh.count("9") <= 6:
                # short masks show only the last <= 6 cid digits and have no pad slot: a block-shaped cid
                # would coincide with real accounts more often, so use a fresh, uniformly spread id
                # (bijective scramble of the unit id, >= 1,000,007; unique per unit)
                c = 1_000_007 + (int(uu[i]) * 2654435761) % 4_194_304
                lt = ""   # bank letters + only 10^6 digit combinations would let short strings recur by chance
            bodies.append(fill_mask(sh, c, b, s, lt))
    bodies = np.array(bodies, dtype=object)
    return bodies[inv], isib[inv]
