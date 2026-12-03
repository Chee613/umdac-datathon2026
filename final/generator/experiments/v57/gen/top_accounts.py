"""v57 Station 2E: the busiest customer accounts of the original customer table.

Real payments come from a fixed customer table in which a few accounts are very busy (the top 2,000 senders make
36% of all rows); every account belongs to one bank and has one customer type per role. Our generator builds
accounts with the right per-bank volumes, but under invented numbers, so none of its busy accounts were ever a
busy real account. This station gives the busiest generated accounts the numbers of the busiest real accounts of
the same bank and type (ref/world_top_accts.npz), matched by volume:

  1. Real accounts are taken busiest first. A sender is matched to an unused generated sender at the same bank
     with the same type and the closest volume (log scale); generated accounts that already receive far more than
     the real one are avoided, and a matching receiving type is preferred.
  2. If the real account also receives much more than the matched account does, receive-only accounts of the
     real receiving bank and type are folded in (up to two): their rows move onto the account's existing receiving
     entry when bank and type agree, otherwise the receive-only account takes the same number.
  3. Receive-only real accounts are matched to receive-only generated accounts the same way.
  4. A generated account whose invented number happens to equal one of the adopted real numbers gets a number
     freed by step 1, so two customers are never merged by accident.

Only account numbers change (plus the row moves in step 2): banks, types, amounts, times, routes and text
templates stay as generated. Accounts with fraud rows are never folded in. Deterministic (no RNG).
"""

from __future__ import annotations

import os

import numpy as np

MAX_FOLDS = 2          # receive-only accounts folded into one real account at most
FOLD_MIN_SHARE = 0.25  # fold only when the missing receiving volume is >= 25% of the real one ...
FOLD_MIN_ROWS = 2.0    # ... and at least 2 rows


def _load_ref(ref_dir: str) -> dict | None:
    path = os.path.join(ref_dir, "world_top_accts.npz")
    if not os.path.exists(path):
        return None
    with np.load(path) as z:
        ref = {k: z[k] for k in z.files}
    ref["acct"] = bytes(ref["acct"]).decode("utf-8").split("\n")
    return ref


def adopt_top_accounts(accts: dict, normal_rows: np.ndarray, n_rows: int, ref_dir: str,
                       n_rows_ref: int = 10_000_000) -> dict:
    ref = _load_ref(ref_dir)
    stats = {"senders": 0, "receivers": 0, "folds": 0, "moved_rows": 0, "collisions": 0}
    if ref is None:
        return stats
    scale = n_rows / float(n_rows_ref)

    o_strs: list[str] = list(accts["o_acct_strs"])
    b_strs: list[str] = list(accts["b_acct_strs"])
    o_id = accts["o_acct_id"]
    b_id = accts["b_acct_id"]
    o_bank = np.asarray(accts["o_acct_bank"])
    b_bank = np.asarray(accts["b_acct_bank"])
    o_isb = np.asarray(accts["o_acct_is_B"]).astype(np.int8)
    b_isb = np.asarray(accts["b_acct_is_B"]).astype(np.int8)
    n_o, n_b = len(o_strs), len(b_strs)
    o_vol = np.bincount(o_id, minlength=n_o).astype(np.float64)
    b_vol = np.bincount(b_id, minlength=n_b).astype(np.float64)

    # fraud rows touch these accounts: never fold them, never move their rows
    b_has_anom = np.bincount(b_id[~normal_rows], minlength=n_b) > 0
    o_has_anom = np.bincount(o_id[~normal_rows], minlength=n_o) > 0

    # identity = account string; per string: its o-indices and b-indices
    o_of: dict[str, list[int]] = {}
    for i, s in enumerate(o_strs):
        o_of.setdefault(s, []).append(i)
    b_of: dict[str, list[int]] = {}
    for j, s in enumerate(b_strs):
        b_of.setdefault(s, []).append(j)

    def recv_vol(s: str) -> float:
        return float(sum(b_vol[j] for j in b_of.get(s, ())))

    # sender pools per (bank, type): one entry per o-index whose string has a single o-index
    o_recv = np.array([recv_vol(s) for s in o_strs], dtype=np.float64)
    o_recv_isb = np.full(n_o, -1, dtype=np.int8)
    for i, s in enumerate(o_strs):
        js = b_of.get(s)
        if js:
            j_main = max(js, key=lambda j: (b_vol[j], -j))
            o_recv_isb[i] = b_isb[j_main]
    o_pool: dict[tuple[int, int], np.ndarray] = {}
    order = np.lexsort((np.arange(n_o), o_isb, o_bank))
    keys = np.stack([o_bank[order], o_isb[order]], axis=1)
    if n_o:
        cuts = np.flatnonzero(np.any(keys[1:] != keys[:-1], axis=1)) + 1
        for grp in np.split(order, cuts):
            o_pool[(int(o_bank[grp[0]]), int(o_isb[grp[0]]))] = grp
    o_used = np.zeros(n_o, dtype=bool)

    # receive-only pools per (bank, type): b-indices whose string never sends and has a single b-index
    b_only = np.array([(s not in o_of) and len(b_of[s]) == 1 for s in b_strs], dtype=bool)
    b_ok = b_only & ~b_has_anom & (b_vol > 0)
    b_pool: dict[tuple[int, int], np.ndarray] = {}
    cand = np.flatnonzero(b_ok)
    order = cand[np.lexsort((cand, b_isb[cand], b_bank[cand]))]
    if len(order):
        keys = np.stack([b_bank[order], b_isb[order]], axis=1)
        cuts = np.flatnonzero(np.any(keys[1:] != keys[:-1], axis=1)) + 1
        for grp in np.split(order, cuts):
            b_pool[(int(b_bank[grp[0]]), int(b_isb[grp[0]]))] = grp
    b_used = np.zeros(n_b, dtype=bool)
    # rows of each b-index (candidates keep their rows until folded, and are folded at most once)
    b_rows_order = np.argsort(b_id, kind="stable")
    b_rows_start = np.concatenate(([0], np.cumsum(np.bincount(b_id, minlength=n_b))))

    def take_receiver(bank: int, isb: int, want: float) -> int:
        grp = b_pool.get((bank, isb))
        if grp is None:
            return -1
        free = grp[~b_used[grp]]
        if not len(free):
            return -1
        k = int(np.argmin(np.abs(np.log1p(b_vol[free]) - np.log1p(want))))
        j = int(free[k])
        b_used[j] = True
        return j

    rename: dict[str, str] = {}      # old string -> real string (whole identity)
    b_rename: dict[int, str] = {}    # single b-index -> real string (receive-only account taking the number)
    targets = set()

    for r, real in enumerate(ref["acct"]):
        ro = float(ref["o_cnt"][r]) * scale
        rb = float(ref["b_cnt"][r]) * scale
        r_ob, r_bb = int(ref["o_bank"][r]), int(ref["b_bank"][r])
        r_oi, r_bi = int(ref["o_isb"][r]), int(ref["b_isb"][r])
        if ro > 0 and r_ob >= 0:
            grp = o_pool.get((r_ob, r_oi))
            if grp is None:
                continue
            free = grp[~o_used[grp]]
            if not len(free):
                continue
            cost = np.abs(np.log1p(o_vol[free]) - np.log1p(ro))
            cost += 0.5 * np.maximum(0.0, np.log1p(o_recv[free]) - np.log1p(rb))
            if rb > 0:
                cost += np.where((o_recv[free] > 0) & (o_recv_isb[free] != r_bi), 1.0, 0.0)
            i = int(free[int(np.argmin(cost))])
            old = o_strs[i]
            if len(o_of[old]) != 1:
                o_used[i] = True
                continue
            o_used[i] = True
            rename[old] = real
            targets.add(real)
            stats["senders"] += 1
            # receiving side: fold receive-only accounts in while much volume is missing
            have = recv_vol(old)
            own_js = [j for j in b_of.get(old, ()) if b_bank[j] == r_bb and b_isb[j] == r_bi]
            for _ in range(MAX_FOLDS):
                need = rb - have
                if rb <= 0 or r_bb < 0 or need < max(FOLD_MIN_ROWS, FOLD_MIN_SHARE * rb):
                    break
                j = take_receiver(r_bb, r_bi, need)
                if j < 0:
                    break
                if own_js:
                    rows = b_rows_order[b_rows_start[j]:b_rows_start[j + 1]]
                    b_id[rows] = own_js[0]
                    stats["moved_rows"] += len(rows)
                else:
                    b_rename[j] = real
                    own_js = [j]
                have += b_vol[j]
                stats["folds"] += 1
        elif rb > 0 and r_bb >= 0:
            j = take_receiver(r_bb, r_bi, rb)
            if j < 0:
                continue
            b_rename[j] = real
            targets.add(real)
            stats["receivers"] += 1

    # apply: whole identities first, then single receive-only entries
    # numbers given up by renamed senders, per bank (a clash takes a number of its own bank when possible)
    freed: dict[int, list[str]] = {}
    for s in rename:
        if s not in targets:
            freed.setdefault(int(o_bank[o_of[s][0]]), []).append(s)
    new_o = [rename.get(s, s) for s in o_strs]
    new_b = [rename.get(s, s) for s in b_strs]
    for j, real in b_rename.items():
        new_b[j] = real
    # accidental equal numbers: other customers already holding an adopted number get a freed number
    owners = set(rename.values()) | set(b_rename.values())
    adopted_o = {i for i, s in enumerate(o_strs) if s in rename}
    adopted_b = {j for j, s in enumerate(b_strs) if s in rename} | set(b_rename)
    clash: dict[str, str] = {}
    for idx_set, strs, new, banks in ((adopted_o, o_strs, new_o, o_bank), (adopted_b, b_strs, new_b, b_bank)):
        for k, s in enumerate(strs):
            if k not in idx_set and new[k] in owners:
                if new[k] not in clash:
                    bk = int(banks[k])
                    pool = freed.get(bk) or next((v for _, v in sorted(freed.items()) if v), None)
                    if not pool:
                        raise RuntimeError("v57: no free account number left for a clash")
                    clash[new[k]] = pool.pop()
                    stats["collisions"] += 1
                new[k] = clash[new[k]]
    accts["o_acct_strs"] = new_o
    accts["b_acct_strs"] = new_b
    accts["b_acct_id"] = b_id
    return stats
