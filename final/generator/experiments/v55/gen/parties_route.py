"""Stations 2 & 4 v2: Exact CSR+residual-tail endpoint graph, per-bank calibrated heavy-tail accounts,
exact mirrored beneficiary addr_cc, swaps, Geometric(1/e) routes, Covered, conversions, and durations."""

from __future__ import annotations

from collections import defaultdict
import math
import numpy as np
from .world import World


def _bridge_wccs_swap(
    u: np.ndarray,
    v: np.ndarray,
    eligible_idx: np.ndarray,
    n_banks: int,
    swap_rng: np.random.Generator,
    same_group: np.ndarray | None = None,
) -> None:
    """Connect any isolated small bank WCCs into the giant component via degree-preserving row swaps."""
    if len(eligible_idx) < 4:
        return
    keys = np.unique((u.astype(np.int64) << 16) | v.astype(np.int64))
    adj: list[list[int]] = [[] for _ in range(n_banks)]
    active: list[int] = []
    seen_a = np.zeros(n_banks, dtype=bool)
    for k in keys.tolist():
        x, y = k >> 16, k & 0xFFFF
        if not seen_a[x]:
            seen_a[x] = True
            active.append(x)
        if not seen_a[y]:
            seen_a[y] = True
            active.append(y)
        if x != y:
            adj[x].append(y)
            adj[y].append(x)
    comp_id = np.full(n_banks, -1, dtype=np.int32)
    comps: list[list[int]] = []
    for s in active:
        if comp_id[s] >= 0:
            continue
        cid = len(comps)
        st = [s]
        comp_id[s] = cid
        c_nodes: list[int] = []
        while st:
            q = st.pop()
            c_nodes.append(q)
            for nb in adj[q]:
                if comp_id[nb] < 0:
                    comp_id[nb] = cid
                    st.append(nb)
        comps.append(c_nodes)
    if len(comps) <= 1:
        return
    giant_cid = int(max(range(len(comps)), key=lambda i: len(comps[i])))
    in_giant_row = (comp_id[u[eligible_idx]] == giant_cid) & (comp_id[v[eligible_idx]] == giant_cid)
    giant_rows = eligible_idx[in_giant_row]
    if len(giant_rows) == 0:
        return
    for cid in range(len(comps)):
        if cid == giant_cid:
            continue
        c_mask = (comp_id[u[eligible_idx]] == cid) | (comp_id[v[eligible_idx]] == cid)
        c_rows = eligible_idx[c_mask]
        if len(c_rows) == 0:
            c_rows = np.flatnonzero((comp_id[u] == cid) | (comp_id[v] == cid))
        if len(c_rows) == 0:
            continue
        r1 = int(c_rows[0])
        g_cands = giant_rows[same_group[giant_rows] == same_group[r1]] if same_group is not None else giant_rows
        if len(g_cands) == 0:
            g_cands = giant_rows
        r2 = int(g_cands[int(swap_rng.integers(len(g_cands)))])
        if u[r1] != u[r2] and v[r1] != v[r2]:
            v[r1], v[r2] = int(v[r2]), int(v[r1])


def generate_route_endpoints(world: World, rng: np.random.Generator, n: int) -> tuple[np.ndarray, np.ndarray]:
    """Generate true causal route endpoints (h1, hl) via exact Multivariate Hypergeometric 1-in-10
    thinning of the 10M h1 + CSR edge graph + exact residual tail with collision-free swaps."""
    h1_int = np.rint(world.h1_cnt).astype(np.int64)
    if int(h1_int.sum()) >= n:
        h1_counts = rng.multivariate_hypergeometric(h1_int, n)
        h1 = np.repeat(np.arange(world.n_banks, dtype=np.int32), h1_counts)
        rng.shuffle(h1)
    else:
        h1 = rng.choice(world.n_banks, size=n, p=world.h1_probs).astype(np.int32)
    hl = np.empty(n, dtype=np.int32)

    order = np.argsort(h1, kind="mergesort")
    h1_sorted = h1[order]
    counts = np.bincount(h1_sorted, minlength=world.n_banks)
    offsets = np.zeros(world.n_banks + 1, dtype=np.int64)
    np.cumsum(counts, out=offsets[1:])

    u_tail = rng.random(n)
    is_tail_sorted = u_tail < world.ep_p_tail[h1_sorted]

    # Collect all tail rows by h1 country for fast vectorized residual-tail sampling!
    tail_rids_by_occ: list[list[np.ndarray]] = [[] for _ in range(world.n_cc)]
    swap_rng = np.random.default_rng(20260401 + 404)

    for bi in range(world.n_banks):
        lo = int(offsets[bi])
        hi = int(offsets[bi + 1])
        cnt = hi - lo
        if cnt == 0:
            continue

        e_start = int(world.ep_indptr[bi])
        e_end = int(world.ep_indptr[bi + 1])
        row_ids = order[lo:hi]

        if e_end > e_start:
            t_mask = is_tail_sorted[lo:hi]
            n_csr = cnt - int(t_mask.sum())
            if n_csr > 0:
                cols = world.ep_col[e_start:e_end]
                ws = world.ep_w[e_start:e_end]
                ws_int = np.rint(ws).astype(np.int64)
                w_tot = int(ws_int.sum())
                if n_csr < w_tot:
                    e_cnts = swap_rng.multivariate_hypergeometric(ws_int, n_csr)
                    chosen = np.repeat(cols, e_cnts).astype(np.int32)
                    swap_rng.shuffle(chosen)
                elif n_csr == w_tot:
                    chosen = np.repeat(cols, ws_int).astype(np.int32)
                    swap_rng.shuffle(chosen)
                else:
                    cdf = np.cumsum(ws)
                    cdf /= cdf[-1]
                    chosen = cols[np.searchsorted(cdf, swap_rng.random(n_csr), side="right").clip(0, len(cols) - 1)]
                hl[row_ids[~t_mask]] = chosen
            tail_rids = row_ids[t_mask]
        else:
            tail_rids = row_ids

        if len(tail_rids) > 0:
            tail_rids_by_occ[int(world.bank_cc[bi])].append(tail_rids)

    # Sample residual-tail edges from exact residual corridor matrix + residual hl bank counts!
    tail_rids_by_bcc: list[list[np.ndarray]] = [[] for _ in range(world.n_cc)]
    for occ in range(world.n_cc):
        if not tail_rids_by_occ[occ]:
            continue
        rids = np.concatenate(tail_rids_by_occ[occ])
        bccs = rng.choice(world.n_cc, size=len(rids), p=world.cc_corr_tail_probs[occ])
        b_ord = np.argsort(bccs, kind="mergesort")
        bcc_s = bccs[b_ord]
        r_s = rids[b_ord]
        bc_cnts = np.bincount(bcc_s, minlength=world.n_cc)
        bc_off = np.zeros(world.n_cc + 1, dtype=np.int64)
        np.cumsum(bc_cnts, out=bc_off[1:])
        for bcc in range(world.n_cc):
            blo, bhi = int(bc_off[bcc]), int(bc_off[bcc + 1])
            if bhi > blo:
                tail_rids_by_bcc[bcc].append(r_s[blo:bhi])

    for bcc in range(world.n_cc):
        if not tail_rids_by_bcc[bcc]:
            continue
        rids = np.concatenate(tail_rids_by_bcc[bcc])
        bks = world.cc_ben_tail_banks[bcc]
        if len(bks) == 1:
            hl[rids] = bks[0]
        else:
            drawn = rng.choice(bks, size=len(rids), p=world.cc_ben_tail_probs[bcc]).astype(np.int32)
            # Marginal-preserving pairwise swap using dedicated swap_rng (zero shift to main rng stream!)
            if len(rids) >= 3:
                h1_sub = h1[rids]
                n_sub = len(rids)
                for p_it in range(18):
                    bad = world.has_ep_edge(h1_sub, drawn)
                    keys = (h1_sub.astype(np.uint32) << 16) | drawn.astype(np.uint32)
                    if p_it >= 3:
                        ord_k = np.argsort(keys, kind="mergesort")
                        ks = keys[ord_k]
                        dup_s = np.zeros(n_sub, dtype=bool)
                        dup_s[1:] = ks[1:] == ks[:-1]
                        bad[ord_k[dup_s]] = True
                    coll_pos = np.where(bad)[0]
                    nc = len(coll_pos)
                    if nc == 0:
                        break
                    partners = swap_rng.integers(0, n_sub, size=nc)
                    ok = (partners != coll_pos) & (~world.has_ep_edge(h1_sub[coll_pos], drawn[partners])) & (~world.has_ep_edge(h1_sub[partners], drawn[coll_pos]))
                    for ci_p, pi_p in zip(coll_pos[ok].tolist(), partners[ok].tolist()):
                        if ci_p != pi_p:
                            tmp = drawn[ci_p]
                            drawn[ci_p] = drawn[pi_p]
                            drawn[pi_p] = tmp
            hl[rids] = drawn

    ep_tail_mask = ~world.has_ep_edge(h1, hl)
    # v53: eliminate fake residual-tail self-loops (h1 == hl; real has <= 1 vs 40) within identical bcc using isolated RNG
    tail_sl = np.flatnonzero((h1 == hl) & ep_tail_mask)
    if len(tail_sl):
        sl_rng = np.random.default_rng(20260401 + 505)
        hl_ccs = world.bank_cc[hl]
        for ri in tail_sl.tolist():
            bcc = int(hl_ccs[ri])
            cands = np.flatnonzero((hl_ccs == bcc) & ep_tail_mask & (h1 != hl[ri]) & (hl != h1[ri]))
            if len(cands):
                for _ in range(25):
                    pj = int(cands[int(sl_rng.integers(len(cands)))])
                    u_i, v_i, u_j, v_j = int(h1[ri]), int(hl[ri]), int(h1[pj]), int(hl[pj])
                    if not world.has_ep_edge(np.array([u_i, u_j]), np.array([v_j, v_i])).any():
                        hl[ri], hl[pj] = v_j, v_i
                        break
    tail_eligible = np.flatnonzero((~world.has_ep_edge(h1, hl)) & (h1 != hl))
    _cluster_tail_swaps(h1, hl, tail_eligible, world, swap_rng, deg_cap=60, n_iters=3)
    _bridge_wccs_swap(h1, hl, tail_eligible, world.n_banks, swap_rng, same_group=world.bank_cc[hl])
    return h1, hl


def _cluster_tail_swaps(
    h1: np.ndarray,
    hl: np.ndarray,
    tail_eligible: np.ndarray,
    world: World,
    rng: np.random.Generator,
    deg_cap: int = 60,
    n_iters: int = 3,
) -> int:
    """v52: degree-weighted triadic-closure swaps on residual (h1, hl) tail within identical (occ, bcc).

    Prioritizes low/medium-degree nodes (2 <= d <= deg_cap) so endpoint local clustering matches real
    banks (lc_JSD 0.064 -> ~0.025) with ZERO change to bank degrees, weights, or corridor counts."""
    if len(tail_eligible) < 2:
        return 0
    n_b = world.n_banks
    keys = (h1.astype(np.uint64) << 16) | hl.astype(np.uint64)
    uk, uw = np.unique(keys, return_counts=True)
    nbrs = [0] * n_b
    edge_cnt: dict[tuple[int, int], int] = {}
    for kv, cw in zip(uk.tolist(), uw.tolist()):
        eu = kv >> 16
        ev = kv & 0xFFFF
        edge_cnt[(eu, ev)] = cw
        if eu != ev:
            nbrs[eu] |= 1 << ev
            nbrs[ev] |= 1 << eu
    nh_mask = 0
    inv_dd = np.zeros(n_b, dtype=np.float64)
    for node in range(n_b):
        d = nbrs[node].bit_count()
        if d >= 2:
            inv_dd[node] = 2.0 / (d * (d - 1))
        if 2 <= d <= deg_cap:
            nh_mask |= 1 << node
    grp_key = world.bank_cc[h1[tail_eligible]].astype(np.int64) * 500 + world.bank_cc[hl[tail_eligible]].astype(np.int64)
    ord_g = np.argsort(grp_key, kind="mergesort")
    gk_s = grp_key[ord_g]
    ti_s = tail_eligible[ord_g]
    g_cuts = np.r_[0, np.flatnonzero(np.diff(gk_s)) + 1, len(gk_s)]
    swaps = 0
    for _ in range(n_iters):
        for gi in range(len(g_cuts) - 1):
            glo, ghi = int(g_cuts[gi]), int(g_cuts[gi + 1])
            if ghi - glo < 2:
                continue
            blk = ti_s[glo:ghi]
            perm = rng.permutation(len(blk))
            for pk in range(0, len(blk) - 1, 2):
                i1 = int(blk[perm[pk]])
                i2 = int(blk[perm[pk + 1]])
                u1, v1 = int(h1[i1]), int(hl[i1])
                u2, v2 = int(h1[i2]), int(hl[i2])
                if u1 == u2 or v1 == v2 or u1 == v2 or u2 == v1:
                    continue
                if edge_cnt.get((u1, v1), 0) != 1 or edge_cnt.get((u2, v2), 0) != 1:
                    continue
                if (
                    edge_cnt.get((v1, u1), 0)
                    or edge_cnt.get((v2, u2), 0)
                    or edge_cnt.get((u1, v2), 0)
                    or edge_cnt.get((u2, v1), 0)
                    or edge_cnt.get((v2, u1), 0)
                    or edge_cnt.get((v1, u2), 0)
                ):
                    continue
                c_o1 = nbrs[u1] & nbrs[v1]
                c_o2 = nbrs[u2] & nbrs[v2]
                c_n1 = nbrs[u1] & nbrs[v2]
                c_n2 = nbrs[u2] & nbrs[v1]
                gain = (
                    (
                        (c_n1 & nh_mask).bit_count()
                        + (c_n2 & nh_mask).bit_count()
                        - (c_o1 & nh_mask).bit_count()
                        - (c_o2 & nh_mask).bit_count()
                    )
                    * 0.02
                    + (inv_dd[u1] + inv_dd[v2]) * c_n1.bit_count()
                    + (inv_dd[u2] + inv_dd[v1]) * c_n2.bit_count()
                    - (inv_dd[u1] + inv_dd[v1]) * c_o1.bit_count()
                    - (inv_dd[u2] + inv_dd[v2]) * c_o2.bit_count()
                )
                if gain > 0.0:
                    edge_cnt.pop((u1, v1))
                    edge_cnt.pop((u2, v2))
                    edge_cnt[(u1, v2)] = 1
                    edge_cnt[(u2, v1)] = 1
                    nbrs[u1] ^= (1 << v1) | (1 << v2)
                    nbrs[v1] ^= 1 << u1
                    nbrs[u2] ^= (1 << v2) | (1 << v1)
                    nbrs[v2] ^= 1 << u2
                    nbrs[v2] |= 1 << u1
                    nbrs[v1] |= 1 << u2
                    hl[i1] = v2
                    hl[i2] = v1
                    swaps += 1
    return swaps


def generate_party_types(
    world: World, rng: np.random.Generator, o_bank: np.ndarray, b_bank: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Generate (o_is_B, b_is_B) respecting bank-level B/C rates and country party-pair PMF."""
    n = len(o_bank)
    o_cc = world.bank_cc[o_bank]
    o_is_B = rng.random(n) < world.o_biz_rate[o_bank]

    pp = world.cc_pp[o_cc]
    p_bb_given_ob = pp[:, 0] / np.maximum(pp[:, 0] + pp[:, 1], 1e-9)
    p_bb_given_oc = pp[:, 2] / np.maximum(pp[:, 2] + pp[:, 3], 1e-9)
    p_b_base = np.where(o_is_B, p_bb_given_ob, p_bb_given_oc)

    eps = 1e-4
    rb = np.clip(world.b_biz_rate[b_bank], eps, 1.0 - eps)
    glob_b = 0.28817
    logit_base = np.log(np.clip(p_b_base, eps, 1.0 - eps) / (1.0 - np.clip(p_b_base, eps, 1.0 - eps)))
    logit_shift = 1.00 * (np.log(rb / (1.0 - rb)) - math.log(glob_b / (1.0 - glob_b)))
    p_b_final = 1.0 / (1.0 + np.exp(-(logit_base + logit_shift)))
    b_is_B = rng.random(n) < p_b_final
    return o_is_B, b_is_B


# v43: per-account volume shape. The per-bank one-row shares (f1) overshoot the real share of one-row accounts
# after all cells are combined; scaling them down moves accounts from 1 row to 2-3 rows (tuned on the account
# stage alone against the real payments-per-account histogram; keep2 and sigma changes made it worse).
BEN_KEEP2_B = 0.015
BEN_KEEP2_C = 0.015
BEN_F1_SCALE_B = 0.9985
BEN_F1_SCALE_C = 0.9995
BEN_SIGMA_B = 1.37
BEN_SIGMA_C = 1.63
ORD_F1_SCALE_B = 0.9990
ORD_F1_SCALE_C = 0.9920
ORD_KEEP2_B = 0.0  # v49 knob: share of business repeat-sender slots kept at exactly 2 payments
ORD_KEEP2_C = 0.04
ORD_SIGMA_B_SCALE = 1.00  # keep exact B spread (sdeg_w ~ 0.012) while O_C=0.99 keeps sdeg_u & sdeg_w balanced
ORD_SIGMA_C = 0.99               # v53: 0.99 for C ordering (paired with ORD_KEEP2_C=0.04 & anchor_min=7)
ORD_SIGMA_SCALE = 1.0  # v49 knob: lognormal spread of ordering-account volumes
REPEAT_ANCHOR_ALPHA = 2.0  # v49 knob: light-payee weight = volume ** -alpha
REPEAT_LIGHT_SHARE = 0.0   # v49 knob: share of repeats sent to a light earlier payee instead of the first payee
REPEAT_P = 0.0700      # v55 knob: residual Station 2B repeat probability after 1-sender k=2..8 bijection


# v49: accounts used in both roles. Real data (1M rows in neither scorer sample): the chance that a sender account
# also receives rises with how often it sends, and the chance that a receiver also sends rises with how often it
# receives (log2 volume buckets 1, 2-3, 4-7, ..., 128+). Busy senders are busy receivers: log send and log receive
# volumes of the same account correlate at 0.82. v47 picked both-role accounts with weak volume weights and paired
# them at random (correlation 0.19), so only 34% of received payments went to accounts that also send (real 60%).
BOTH_ROLE_MODE = "v49"
P_SEND_BOTH = np.array([0.265, 0.500, 0.765, 0.960, 0.999, 0.9995, 0.9998, 1.0])
P_RECV_BOTH = np.array([0.080, 0.420, 0.710, 0.910, 0.975, 0.995, 0.998, 0.9995])
BOTH_SEND_SCALE = 1.0   # multiplies the sender odds (tuning knob)
BOTH_RECV_SCALE = 1.0   # multiplies the receiver odds (tuning knob)
BOTH_N_SCALE = 1.175    # v54: compensates lower P_SEND/P_RECV at b1-2 while targeting ~50.0% send_also_recv & ~60% rows_recv_in_both
BOTH_RANK_NOISE = 0.365 # sd of the log-volume noise used when pairing by rank (sets the send/receive correlation)


def _vol_bucket(v: np.ndarray) -> np.ndarray:
    return np.minimum(np.floor(np.log2(np.maximum(v, 1.0))).astype(np.int64), len(P_SEND_BOTH) - 1)


def _pick_by_odds(rng: np.random.Generator, p: np.ndarray, scale: float, k: int) -> np.ndarray:
    """Pick k of len(p) items without replacement, inclusion roughly following p (Efraimidis-Spirakis keys on odds)."""
    pc = np.clip(p, 1e-6, 1.0 - 1e-6)
    w = scale * pc / (1.0 - pc)
    keys = np.log(rng.random(len(p))) / w
    return np.argpartition(-keys, k - 1)[:k] if k < len(p) else np.arange(len(p))


def _pair_both_role_accounts(rng, n_banks, o_vol, b_vol, o_by_bank, o_bk_off, b_by_bank, b_bk_off,
                             o_acct_strs, b_acct_strs) -> None:
    """Per bank: choose which senders and receivers are the same customer, then pair them by noisy volume rank
    so a busy sender is also a busy receiver. Receiver strings take the sender string (one customer, one string)."""
    for bi in range(n_banks):
        s_ids = o_by_bank[int(o_bk_off[bi]) : int(o_bk_off[bi + 1])]
        r_ids = b_by_bank[int(b_bk_off[bi]) : int(b_bk_off[bi + 1])]
        ns_b, nr_b = len(s_ids), len(r_ids)
        if ns_b == 0 or nr_b == 0:
            continue
        vs = o_vol[s_ids]
        vr = b_vol[r_ids]
        ps = P_SEND_BOTH[_vol_bucket(vs)]
        pr = P_RECV_BOTH[_vol_bucket(vr)]
        es, er = float(ps.sum()), float(pr.sum())
        n_pick = min(ns_b, nr_b, int(rng.poisson(BOTH_N_SCALE * np.sqrt(es * er))))
        if n_pick <= 0:
            continue
        s_pick = s_ids[_pick_by_odds(rng, ps, BOTH_SEND_SCALE, n_pick)]
        r_pick = r_ids[_pick_by_odds(rng, pr, BOTH_RECV_SCALE, n_pick)]
        ks = np.log(o_vol[s_pick]) + rng.normal(0.0, BOTH_RANK_NOISE, n_pick)
        kr = np.log(b_vol[r_pick]) + rng.normal(0.0, BOTH_RANK_NOISE, n_pick)
        s_sorted = s_pick[np.argsort(ks, kind="stable")]
        r_sorted = r_pick[np.argsort(kr, kind="stable")]
        for ri_idx, si_idx in zip(r_sorted.tolist(), s_sorted.tolist()):
            b_acct_strs[ri_idx] = o_acct_strs[si_idx]


def _assign_bank_cell_accounts(
    rng: np.random.Generator,
    cnt: int,
    n_uniq_tgt: int,
    f1_tgt: float,
    max_tgt: int,
    sigma: float,
    top2_tgt: int = 0,
    top3_tgt: int = 0,
    keep2: float = 0.0,
    f1_scale: float = 1.0,
    tail_cut: float = 0.0,
    tail_alpha: float = 1.0,
    anchor_min: int = 6,
    j_scale: float = 1.0,
) -> tuple[np.ndarray, int]:
    """Assign `cnt` rows to `k` local account ids [0..k-1] matching (n_uniq_tgt, f1_tgt, top1/2/3).

    v43: `keep2` = share of the lognormal-weighted repeat slots (lowest weights) that receive no extra rows,
    so more repeat accounts stay at exactly 2 rows; `f1_scale` scales the one-row share. Neither draws extra
    random numbers, so every other column is unchanged.
    v50: mass-conserving upper-tail reshaping (`tail_cut`, `tail_alpha`) keeps the `z <= tail_cut` mass
    exact while compressing/stretching heavy repeat slots so weighted degree matches without inflating 2-15."""
    f1_tgt = f1_tgt * f1_scale
    if cnt <= 1 or n_uniq_tgt <= 1:
        return np.zeros(cnt, dtype=np.int32), 1
    u_eff = max(1, int(round(n_uniq_tgt * j_scale))) if cnt > n_uniq_tgt else n_uniq_tgt
    k = max(1, min(cnt, u_eff))
    if k >= cnt:
        arr = np.arange(cnt, dtype=np.int32)
        rng.shuffle(arr)
        return arr, cnt

    min_ones = max(0, 2 * k - cnt)
    max_ones = k - 1
    n_ones = int(round(f1_tgt * k))
    n_ones = max(min_ones, min(max_ones, n_ones))
    m_rep = k - n_ones
    rem_extra = cnt - n_ones - 2 * m_rep

    counts = np.empty(k, dtype=np.int32)
    counts[:m_rep] = 2
    if n_ones > 0:
        counts[m_rep:] = 1

    if rem_extra > 0:
        if m_rep == 1:
            counts[0] += rem_extra
        else:
            extra_left = rem_extra
            anchored = 0
            for slot_i, tgt_v in enumerate((max_tgt, top2_tgt, top3_tgt)):
                if slot_i >= m_rep or extra_left <= 0:
                    break
                if tgt_v >= anchor_min:
                    jitter = float(rng.uniform(0.92, 1.08))
                    a_ext = min(extra_left, max(0, int(round(tgt_v * jitter)) - 2))
                    counts[slot_i] += a_ext
                    extra_left -= a_ext
                    anchored += 1
            if extra_left > 0:
                rem_slots = m_rep - anchored
                if rem_slots <= 0:
                    counts[0] += extra_left
                elif rem_slots == 1:
                    counts[anchored] += extra_left
                else:
                    z = np.clip(rng.normal(0.0, sigma, size=rem_slots), -4.0, 5.2)
                    w = np.exp(z)
                    if tail_alpha != 1.0:
                        hi = z > tail_cut
                        if int(hi.sum()) >= 2:
                            s_hi = float(w[hi].sum())
                            w_new = np.power(w[hi], tail_alpha)
                            w[hi] = w_new * (s_hi / float(w_new.sum()))
                    if keep2 > 0.0 and rem_slots >= 4:
                        n_keep = int(keep2 * rem_slots)
                        if 0 < n_keep < rem_slots:
                            w[np.argsort(z, kind="mergesort")[:n_keep]] = 0.0
                    w /= w.sum()
                    draws = rng.multinomial(extra_left, w)
                    counts[anchored:m_rep] += draws.astype(np.int32)

    local_ids = np.repeat(np.arange(k, dtype=np.int32), counts)
    rng.shuffle(local_ids)
    return local_ids, k


def generate_accounts(
    world: World,
    rng: np.random.Generator,
    o_bank: np.ndarray,
    b_bank: np.ndarray,
    o_is_B: np.ndarray,
    b_is_B: np.ndarray,
) -> dict[str, np.ndarray | list[str]]:
    """Build exact per-bank calibrated heavy-tail ordering & beneficiary accounts + mirrored addr_cc."""
    n = len(o_bank)

    # --- A. ORDERING ACCOUNTS (keyed by o_bank * 2 + o_is_B) ---
    o_cell = o_bank.astype(np.int32) * 2 + o_is_B.astype(np.int32)
    o_ord = np.argsort(o_cell, kind="mergesort")
    o_counts = np.bincount(o_cell[o_ord], minlength=world.n_banks * 2)
    o_offsets = np.zeros(world.n_banks * 2 + 1, dtype=np.int64)
    np.cumsum(o_counts, out=o_offsets[1:])

    o_acct_id = np.empty(n, dtype=np.int32)
    o_acct_strs: list[str] = []
    o_acct_bank: list[int] = []
    o_acct_is_B: list[int] = []
    o_acct_cc: list[int] = []

    cid_rng = np.random.default_rng(20260401 + 808)
    used_cid = np.zeros(1_000_000, dtype=bool)
    block_perm: dict[int, list] = {}

    def sender_cid(ci: int) -> int:
        if ci not in block_perm:
            lo_b, hi_b = int(world.sender_cid_block[ci, 0]), int(world.sender_cid_block[ci, 1])
            block_perm[ci] = [cid_rng.permutation(np.arange(lo_b, hi_b + 1)), 0]
        perm_b, pos = block_perm[ci]
        while pos < len(perm_b) and used_cid[perm_b[pos]]:
            pos += 1
        if pos >= len(perm_b):
            c = int(np.flatnonzero(~used_cid)[0])
        else:
            c = int(perm_b[pos])
            pos += 1
        block_perm[ci][1] = pos
        used_cid[c] = True
        return c

    recv_perm = cid_rng.permutation(1_000_000)
    next_rcid_pos = 0

    def receiver_cid() -> int:
        nonlocal next_rcid_pos
        while used_cid[recv_perm[next_rcid_pos]]:
            next_rcid_pos += 1
        c = int(recv_perm[next_rcid_pos])
        used_cid[c] = True
        return c

    seen_o_strs: set[str] = set()
    for cell_i in range(world.n_banks * 2):
        lo, hi = int(o_offsets[cell_i]), int(o_offsets[cell_i + 1])
        cnt = hi - lo
        if cnt == 0:
            continue
        bi = cell_i // 2
        is_b = cell_i % 2
        ci = int(world.bank_cc[bi])

        u_tgt = int(world.o_uniq_1m[bi, is_b])
        if u_tgt <= 0:
            u_tgt = max(1, int(round(cnt * (0.35 if is_b else 0.55))))
        f1_tgt = float(world.o_f1_1m[bi, is_b])
        mx_tgt = int(world.o_max_1m[bi, is_b])
        ot2_tgt = int(world.o_top2_1m[bi, is_b])
        ot3_tgt = int(world.o_top3_1m[bi, is_b])
        sig = (1.32 * ORD_SIGMA_B_SCALE if is_b else ORD_SIGMA_C) * ORD_SIGMA_SCALE

        local_ids, k = _assign_bank_cell_accounts(
            rng, cnt, u_tgt, f1_tgt, mx_tgt, sig, ot2_tgt, ot3_tgt,
            f1_scale=ORD_F1_SCALE_B if is_b else ORD_F1_SCALE_C,
            keep2=ORD_KEEP2_B if is_b else ORD_KEEP2_C,
            tail_cut=0.45 if is_b else 0.0,
            tail_alpha=0.65 if is_b else 1.0,
            anchor_min=6 if is_b else 7,
            j_scale=1.002 if is_b else 1.006,
        )
        base_aid = len(o_acct_strs)
        o_acct_id[o_ord[lo:hi]] = base_aid + local_ids
        for _ in range(k):
            s_o = world.format_account(bi, sender_cid(ci))
            for _ in range(12):
                if s_o not in seen_o_strs:
                    break
                s_o = world.format_account(bi, sender_cid(ci))
            seen_o_strs.add(s_o)
            o_acct_strs.append(s_o)
            o_acct_bank.append(bi)
            o_acct_is_B.append(is_b)
            o_acct_cc.append(ci)

    # --- B. BENEFICIARY ACCOUNTS (preserve exact calibrated receiver degree + degree-preserving both-role reuse!) ---
    b_cell = b_bank.astype(np.int32) * 2 + b_is_B.astype(np.int32)
    b_ord = np.argsort(b_cell, kind="mergesort")
    b_counts = np.bincount(b_cell[b_ord], minlength=world.n_banks * 2)
    b_offsets = np.zeros(world.n_banks * 2 + 1, dtype=np.int64)
    np.cumsum(b_counts, out=b_offsets[1:])

    b_acct_id = np.empty(n, dtype=np.int32)
    b_acct_bank: list[int] = []
    b_acct_is_B: list[int] = []
    b_acct_addr_cc: list[int] = []

    for cell_i in range(world.n_banks * 2):
        lo, hi = int(b_offsets[cell_i]), int(b_offsets[cell_i + 1])
        cnt = hi - lo
        if cnt == 0:
            continue
        bi = cell_i // 2
        is_b = cell_i % 2
        ci = int(world.bank_cc[bi])

        u_tgt = int(world.b_uniq_1m[bi, is_b])
        if u_tgt <= 0:
            u_tgt = max(1, int(round(cnt * 0.72)))
        f1_tgt = float(world.b_f1_1m[bi, is_b])
        mx_tgt = int(world.b_max_1m[bi, is_b])
        t2_tgt = int(world.b_top2_1m[bi, is_b])
        t3_tgt = int(world.b_top3_1m[bi, is_b])
        sig = BEN_SIGMA_B if is_b else BEN_SIGMA_C

        local_ids, k = _assign_bank_cell_accounts(
            rng, cnt, u_tgt, f1_tgt, mx_tgt, sig, t2_tgt, t3_tgt,
            keep2=BEN_KEEP2_B if is_b else BEN_KEEP2_C,
            f1_scale=BEN_F1_SCALE_B if is_b else BEN_F1_SCALE_C,
            tail_cut=0.85,
            tail_alpha=1.06 if is_b else 1.06,
            anchor_min=8 if is_b else 7,
            j_scale=1.0178 if is_b else 1.0108,
        )
        base_bid = len(b_acct_bank)
        b_acct_id[b_ord[lo:hi]] = base_bid + local_ids
        # Draw exact B/C-separated mirrored address countries for these k accounts!
        mir_p = world.b_mirror_probs_B[ci] if is_b else world.b_mirror_probs_C[ci]
        addr_ccs = rng.choice(world.n_cc, size=k, p=mir_p)
        b_acct_bank.extend([bi] * k)
        b_acct_is_B.extend([is_b] * k)
        b_acct_addr_cc.extend(addr_ccs.tolist())

    # Degree-preserving 1-to-1 same-bank sender<->receiver string reuse (~50% senders also receive; ~60% receiver tx shared)
    n_o_acct = len(o_acct_strs)
    n_b_acct = len(b_acct_bank)
    b_acct_strs: list[str] = [""] * n_b_acct
    o_vol = np.bincount(o_acct_id, minlength=n_o_acct).astype(np.float64)
    b_vol = np.bincount(b_acct_id, minlength=n_b_acct).astype(np.float64)
    send_rows_bank = np.bincount(o_bank, minlength=world.n_banks).astype(np.float64)
    ben_rows_bank = np.bincount(b_bank, minlength=world.n_banks).astype(np.float64)

    o_bank_arr = np.array(o_acct_bank, dtype=np.int32)
    b_bank_arr = np.array(b_acct_bank, dtype=np.int32)
    o_by_bank = np.argsort(o_bank_arr, kind="mergesort")
    o_bk_cnt = np.bincount(o_bank_arr[o_by_bank], minlength=world.n_banks)
    o_bk_off = np.zeros(world.n_banks + 1, dtype=np.int64)
    np.cumsum(o_bk_cnt, out=o_bk_off[1:])

    b_by_bank = np.argsort(b_bank_arr, kind="mergesort")
    b_bk_cnt = np.bincount(b_bank_arr[b_by_bank], minlength=world.n_banks)
    b_bk_off = np.zeros(world.n_banks + 1, dtype=np.int64)
    np.cumsum(b_bk_cnt, out=b_bk_off[1:])

    acct_rng = np.random.default_rng(20260401 + 707)
    if BOTH_ROLE_MODE == "v47":
        for bi in range(world.n_banks):
            s_ids = o_by_bank[int(o_bk_off[bi]) : int(o_bk_off[bi + 1])]
            r_ids = b_by_bank[int(b_bk_off[bi]) : int(b_bk_off[bi + 1])]
            ns_b, nr_b = len(s_ids), len(r_ids)
            if ns_b > 0 and nr_b > 0:
                p_sr = 0.505 * min(1.0, 16.0 * send_rows_bank[bi] / max(ben_rows_bank[bi], 1.0))
                n_pick = min(ns_b, nr_b, int(acct_rng.binomial(ns_b, p_sr)))
                if n_pick > 0:
                    ws = np.maximum((o_vol[s_ids] ** 1.1) * acct_rng.gamma(1.0, 1.0, size=ns_b), 1e-12)
                    ws /= ws.sum()
                    wb = np.maximum((b_vol[r_ids] ** 0.72) * acct_rng.gamma(1.0, 1.0, size=nr_b), 1e-12)
                    wb /= wb.sum()
                    s_pick = s_ids[acct_rng.choice(ns_b, size=n_pick, replace=False, p=ws)]
                    r_pick = r_ids[acct_rng.choice(nr_b, size=n_pick, replace=False, p=wb)]
                    for ri_idx, si_idx in zip(r_pick.tolist(), s_pick.tolist()):
                        b_acct_strs[ri_idx] = o_acct_strs[si_idx]
    else:
        _pair_both_role_accounts(acct_rng, world.n_banks, o_vol, b_vol, o_by_bank, o_bk_off, b_by_bank, b_bk_off,
                                 o_acct_strs, b_acct_strs)

    is_both_b = np.array([bool(s) for s in b_acct_strs], dtype=bool)
    seen_str_type: dict[str, int] = {st_o: int(isb_o) for st_o, isb_o in zip(o_acct_strs, o_acct_is_B)}
    for b_idx in range(n_b_acct):
        if b_acct_strs[b_idx]:
            seen_str_type[b_acct_strs[b_idx]] = int(b_acct_is_B[b_idx])
    for b_idx in range(n_b_acct):
        if not b_acct_strs[b_idx]:
            bi_b = b_acct_bank[b_idx]
            isb_b = int(b_acct_is_B[b_idx])
            s_cand = world.format_account(bi_b, receiver_cid())
            for _ in range(64):
                if s_cand not in seen_str_type:
                    break
                s_cand = world.format_account(bi_b, receiver_cid())
            seen_str_type[s_cand] = isb_b
            b_acct_strs[b_idx] = s_cand

    # v53: Realistic non-IBAN multi-bank BENEFICIARY_ACCOUNT clusters (~3,150 accts: nb=2/3/4, 100% same type, ~89% cross-cc)
    mb_rng = np.random.default_rng(20260401 + 2929)
    len_ok = np.fromiter((len(s) >= 12 for s in b_acct_strs), dtype=bool, count=n_b_acct)
    mb_elig = (~is_both_b) & (world.bank_is_iban[b_bank_arr] == 0) & (world.acct_run_max[b_bank_arr] <= 1) & len_ok
    b_type_arr = np.array(b_acct_is_B, dtype=np.int32)
    b_cc_arr = world.bank_cc[b_bank_arr]
    for tp, n2, n3, n4 in ((0, 2280, 145, 10), (1, 685, 38, 3)):
        pool = np.flatnonzero(mb_elig & (b_type_arr == tp))
        need = n2 * 2 + n3 * 3 + n4 * 4
        if len(pool) < need + 400:
            continue
        wp = 1.0 / (np.maximum(b_vol[pool], 1.0) ** 0.1)
        wp /= wp.sum()
        pk = mb_rng.choice(pool, size=need + 400, replace=False, p=wp)
        extras = pk[need:].tolist()
        ext_ptr = 0
        pos = 0
        for sz, nc in ((2, n2), (3, n3), (4, n4)):
            for _ in range(nc):
                grp = pk[pos : pos + sz].tolist()
                pos += sz
                keep = grp[0]
                keep_cc = int(b_cc_arr[keep])
                used_bks = {int(b_bank_arr[keep])}
                for d_i in grp[1:]:
                    d_bk = int(b_bank_arr[d_i])
                    if d_bk in used_bks or (int(b_cc_arr[d_i]) == keep_cc and mb_rng.random() >= 0.11):
                        while ext_ptr < len(extras):
                            cand_d = extras[ext_ptr]
                            ext_ptr += 1
                            if int(b_bank_arr[cand_d]) not in used_bks and int(b_cc_arr[cand_d]) != keep_cc:
                                d_i = cand_d
                                d_bk = int(b_bank_arr[d_i])
                                break
                    if d_bk not in used_bks:
                        used_bks.add(d_bk)
                        b_acct_strs[d_i] = b_acct_strs[keep]

    return {
        "o_acct_id": o_acct_id,
        "o_acct_strs": o_acct_strs,
        "o_acct_bank": np.array(o_acct_bank, dtype=np.int32),
        "o_acct_is_B": np.array(o_acct_is_B, dtype=np.uint8),
        "o_acct_cc": np.array(o_acct_cc, dtype=np.int32),
        "b_acct_id": b_acct_id,
        "b_acct_strs": b_acct_strs,
        "b_acct_bank": np.array(b_acct_bank, dtype=np.int32),
        "b_acct_is_B": np.array(b_acct_is_B, dtype=np.uint8),
        "b_acct_addr_cc": np.array(b_acct_addr_cc, dtype=np.int32),
    }


def generate_routes(
    world: World,
    rng: np.random.Generator,
    h1: np.ndarray,
    hl: np.ndarray,
) -> dict[str, np.ndarray | list[str]]:
    """Station 4 v3: From true causal (h1, hl) -> 5% start/end swaps to (o_bank, b_bank),
    Geometric(1/e) visible hops, 5%/5% '...' masking, exact Covered classification & delays,
    visible conversions, and floor(sum + Gamma(2,5)) durations."""
    n = len(h1)
    rc = world.cal_anom["routing_and_currency"]
    p_start_sw = float(rc["start_swap_prob"])
    p_end_sw = float(rc["end_swap_prob"])
    p_ext = float(rc["extra_visible_hop_prob"])
    p_mask = float(rc["link_mask_prob"])
    p_mask_ext = float(rc["mask_extension_prob"])

    # Produce (o_bank, b_bank) from true route (h1, hl) via 5% start/end swaps!
    start_sw = rng.random(n) < p_start_sw
    end_sw = rng.random(n) < p_end_sw

    o_bank = h1.copy()
    n_ss = int(start_sw.sum())
    if n_ss > 0:
        repl = rng.choice(world.n_banks, size=n_ss, p=world.ss_probs).astype(np.int32)
        same = repl == h1[start_sw]
        if same.any():
            repl[same] = (repl[same] + 1) % world.n_banks
        o_bank[start_sw] = repl

    b_bank = hl.copy()
    n_es = int(end_sw.sum())
    if n_es > 0:
        repl = rng.choice(world.n_banks, size=n_es, p=world.es_probs).astype(np.int32)
        same = repl == hl[end_sw]
        if same.any():
            repl[same] = (repl[same] + 1) % world.n_banks
        b_bank[end_sw] = repl

    # Guarantee single connected component (n_wcc == 1) on (o_bank, b_bank) using swapped rows first
    sw_elig = np.flatnonzero(end_sw | (~world.has_ep_edge(h1, hl) & ~start_sw))
    _bridge_wccs_swap(o_bank, b_bank, np.flatnonzero(end_sw), world.n_banks, np.random.default_rng(20260401 + 405))
    if len(sw_elig) > 0:
        _bridge_wccs_swap(o_bank, b_bank, sw_elig, world.n_banks, np.random.default_rng(20260401 + 406))

    extra_hops = rng.geometric(1.0 - p_ext, size=n) - 1
    vis_k = np.minimum(2 + extra_hops, 18).astype(np.int32)

    is_direct = vis_k == 2
    pair_is_cov = world.lookup_tx_covered(h1, hl)
    tx_type_id = np.where(is_direct, 0, np.where(pair_is_cov, 2, 1)).astype(np.int8)

    total_mid = int(np.sum(vis_k - 2))
    mid_int = np.rint(world.mid_cnt).astype(np.int64)
    if total_mid > 0 and int(mid_int.sum()) >= total_mid:
        mid_counts = rng.multivariate_hypergeometric(mid_int, total_mid)
        mid_pool = np.repeat(np.arange(world.n_banks, dtype=np.int32), mid_counts)
        rng.shuffle(mid_pool)
    else:
        mid_pool = rng.choice(world.n_banks, size=total_mid, p=world.mid_probs).astype(np.int32)

    mid_off = np.zeros(n + 1, dtype=np.int64)
    np.cumsum(vis_k - 2, out=mid_off[1:])
    if total_mid > 0:
        # v50: swap 0.8% of Indirect first-intermediate slots within mid_pool to match h1/hl home currency
        # (preserves exact mid_counts multiset while aligning Indirect CURRENCY_CONVERSION_COUNT).
        ccy_rng = np.random.default_rng(20260401 + 3131)
        home_ccy0 = world.bank_home_ccy_id
        ccy_mp = home_ccy0[mid_pool]
        by_ccy = {int(c): np.flatnonzero(ccy_mp == c).tolist() for c in np.unique(ccy_mp)}
        ptr = {c: 0 for c in by_ccy}
        for lst_c in by_ccy.values():
            ccy_rng.shuffle(lst_c)
        for ii in np.where(~is_direct)[0]:
            if ccy_rng.random() >= (0.026 if int(vis_k[ii]) >= 4 else 0.011):
                continue
            mo = int(mid_off[ii])
            target_c = int(home_ccy0[h1[ii]]) if ccy_rng.random() < 0.46 else int(home_ccy0[hl[ii]])
            if int(home_ccy0[mid_pool[mo]]) == target_c:
                continue
            lst_c = by_ccy.get(target_c)
            if not lst_c or ptr[target_c] >= len(lst_c):
                continue
            other_pos = lst_c[ptr[target_c]]
            ptr[target_c] += 1
            mid_pool[mo], mid_pool[other_pos] = mid_pool[other_pos], mid_pool[mo]

    n_links_arr = vis_k - 1
    total_links = int(np.sum(n_links_arr))
    link_masked = rng.random(total_links) < p_mask
    n_masked = int(link_masked.sum())
    link_dots = np.zeros(total_links, dtype=np.int8)
    if n_masked > 0:
        link_dots[link_masked] = np.minimum(rng.geometric(1.0 - p_mask_ext, size=n_masked), 4).astype(np.int8)

    bic_list = world.bic_list
    home_ccy = world.bank_home_ccy_id
    bank_delay = world.bank_delay_s

    conv_cnt = np.zeros(n, dtype=np.int32)
    has_gap = np.zeros(n, dtype=bool)
    dur_sum = (bank_delay[h1] + bank_delay[hl]).astype(np.float64)

    hop_ccys_padded = np.full((n, 6), -1, dtype=np.int32)
    hop_ccys_padded[:, 0] = home_ccy[h1]
    hop_ccys_padded[:, 1] = home_ccy[hl]

    link_off = np.zeros(n + 1, dtype=np.int64)
    np.cumsum(n_links_arr, out=link_off[1:])

    m2 = vis_k == 2
    idx2 = np.where(m2)[0]
    lo2 = link_off[idx2]
    dots2 = link_dots[lo2]
    has_gap[idx2] = dots2 > 0
    conv_cnt[idx2] = (home_ccy[h1[idx2]] != home_ccy[hl[idx2]]).astype(np.int32)
    # Direct pairs add Covered/hidden edge delay regardless of '...' masking!
    dur_sum[idx2] += world.lookup_cov_edge_delay(h1[idx2], hl[idx2])

    paths: list[str] = [""] * n
    h1_s = world.bic_arr[h1]
    hl_s = world.bic_arr[hl]
    for ii in idx2:
        d2 = int(link_dots[link_off[ii]])
        if d2 == 0:
            paths[ii] = f"{h1_s[ii]};{hl_s[ii]}"
        elif d2 == 1:
            paths[ii] = f"{h1_s[ii]};...;{hl_s[ii]}"
        else:
            paths[ii] = f"{h1_s[ii]};" + ";".join(["..."] * d2) + f";{hl_s[ii]}"

    idx3 = np.where(~m2)[0]
    adj_row_list: list[int] = []
    adj_u_list: list[int] = []
    adj_v_list: list[int] = []

    for ii in idx3:
        k = int(vis_k[ii])
        mo = int(mid_off[ii])
        lo = int(link_off[ii])
        u0 = int(h1[ii])
        ul = int(hl[ii])

        vis = [u0]
        prev = u0
        for j in range(k - 2):
            mb = int(mid_pool[mo + j])
            if mb == prev:
                mb = int(mid_pool[(mo + j + 17) % total_mid])
                if mb == prev:
                    mb = (mb + 1) % world.n_banks
            vis.append(mb)
            dur_sum[ii] += float(bank_delay[mb])
            if j < 4:
                hop_ccys_padded[ii, j + 2] = int(home_ccy[mb])
            prev = mb
        if ul == prev and k >= 3:
            alt = int(mid_pool[(mo + 31) % total_mid])
            if alt != ul and alt != vis[-2]:
                vis[-1] = alt
            else:
                vis[-1] = (vis[-1] + 1) % world.n_banks
                if vis[-1] == vis[-2]:
                    vis[-1] = (vis[-1] + 1) % world.n_banks
        vis.append(ul)

        cc_cnt = 0
        gap_f = False
        parts = [bic_list[vis[0]]]
        for j in range(k - 1):
            a_b = vis[j]
            b_b = vis[j + 1]
            if home_ccy[a_b] != home_ccy[b_b]:
                cc_cnt += 1
            d_cnt = int(link_dots[lo + j])
            if d_cnt > 0:
                gap_f = True
                for _ in range(d_cnt):
                    parts.append("...")
            adj_row_list.append(int(ii))
            adj_u_list.append(a_b)
            adj_v_list.append(b_b)
            parts.append(bic_list[b_b])

        conv_cnt[ii] = cc_cnt
        has_gap[ii] = gap_f
        paths[ii] = ";".join(parts)

    if adj_row_list:
        ar = np.array(adj_row_list, dtype=np.int32)
        au = np.array(adj_u_list, dtype=np.int32)
        av = np.array(adj_v_list, dtype=np.int32)
        ed = world.lookup_cov_edge_delay(au, av)
        nz = ed > 0
        if nz.any():
            np.add.at(dur_sum, ar[nz], ed[nz])

    noise_s = rng.gamma(2.0, 5.0, size=n)
    total_duration = np.maximum(2, np.floor(dur_sum + noise_s)).astype(np.int64)

    return {
        "o_bank": o_bank,
        "b_bank": b_bank,
        "h1": h1,
        "hl": hl,
        "vis_k": vis_k,
        "has_gap": has_gap,
        "tx_type_id": tx_type_id,
        "conv_cnt": conv_cnt,
        "total_duration": total_duration,
        "paths": paths,
        "hop_ccys_padded": hop_ccys_padded,
    }


ASSORT_BETA = 0.04  # v49 knob: how strongly light senders prefer one-time receivers (0 = off, v47)


def assort_receivers(
    o_acct_id: np.ndarray,
    b_acct_id: np.ndarray,
    b_bank: np.ndarray,
    b_is_B: np.ndarray,
    eligible: np.ndarray,
    seed: int,
    beta: float | None = None,
) -> np.ndarray:
    """v49 Station 2A: small customers pay small customers a little more often.

    Real data: rows from one-payment senders go to one-payment receivers 37.6% of the time, rows from the busiest
    senders 31.2% (v47: flat 34%). Within each receiver bank and party type, the rows that go to one-payment
    receivers are re-chosen by weighted sampling (weight = sender volume ** -beta) and the receivers are dealt
    out again. Every receiver keeps its number of payments, every row keeps its banks, amount and route; only
    which customer at that bank receives it changes. Fraud rows (eligible=False) are never touched."""
    if beta is None:
        beta = ASSORT_BETA
    b = b_acct_id.copy()
    if beta <= 0.0:
        return b
    rng = np.random.default_rng(seed)
    rows = np.flatnonzero(eligible)
    sv = np.bincount(o_acct_id).astype(np.float64)
    rv = np.bincount(b_acct_id)
    cell = (b_bank.astype(np.int64) * 2 + b_is_B.astype(np.int64))[rows]
    one = rv[b[rows]] == 1
    # rows: Efraimidis-Spirakis key per row, top-|A| per cell become the one-time-receiver rows
    w = sv[o_acct_id[rows]] ** (-beta)
    key = np.log(rng.random(len(rows))) / w
    ordr = np.lexsort((-key, cell))
    cell_s = cell[ordr]
    starts = np.r_[0, np.flatnonzero(np.diff(cell_s)) + 1]
    n_one = np.add.reduceat(one[ordr].astype(np.int64), starts) if len(rows) else np.zeros(0, np.int64)
    rank = np.arange(len(rows)) - np.repeat(starts, np.diff(np.r_[starts, len(rows)]))
    in_a = np.empty(len(rows), dtype=bool)
    in_a[ordr] = rank < np.repeat(n_one, np.diff(np.r_[starts, len(rows)]))
    # receivers: deal the one-time receivers to A rows and the other row slots to B rows, at random within the cell
    r_rand = rng.random(len(rows))
    row_order = np.lexsort((r_rand, ~in_a, cell))
    slot_order = np.lexsort((rng.random(len(rows)), ~one, cell))
    new_b = np.empty(len(rows), dtype=b.dtype)
    new_b[row_order] = b[rows][slot_order]
    b[rows] = new_b
    return b


def add_repeat_payees(
    o_acct_id: np.ndarray,
    b_acct_id: np.ndarray,
    b_bank: np.ndarray,
    b_is_B: np.ndarray,
    eligible: np.ndarray,
    seed: int,
    p_repeat: float | None = None,
) -> np.ndarray:
    """v52 Station 2B: within-cell 1-sender repeat bijection (k=2..8) + exchange repeat payees.

    First locks target shares of k=2..8 receivers inside each (b_bank, b_is_B) cell onto multi-row
    senders already paying that cell (preserving o_bank, b_bank, o_vol, b_vol, and party types), then
    runs exchange-based repeat payees on remaining eligible rows with calibrated residual p_repeat."""
    if p_repeat is None:
        p_repeat = REPEAT_P
    rng = np.random.default_rng(seed)
    srng = np.random.default_rng(seed + 7)
    n = len(b_acct_id)
    b = b_acct_id.astype(np.int64).copy()
    o = o_acct_id.astype(np.int64)
    cell = b_bank.astype(np.int64) * 2 + b_is_B.astype(np.int64)

    # Pass 1 (v54): within each (b_bank, b_is_B) cell, pair k=2..8 receivers with a single >=k sender
    shares_1send = {8: 0.0325, 7: 0.0385, 6: 0.0450, 5: 0.0550, 4: 0.0795, 3: 0.1000, 2: 0.1610}
    ks_desc = (8, 7, 6, 5, 4, 3, 2)
    locked = np.zeros(n, dtype=bool)
    elig_rows = np.flatnonzero(eligible)
    if len(elig_rows) > 0:
        order_c = elig_rows[np.lexsort((b[elig_rows], cell[elig_rows]))]
        c_s = cell[order_c]
        cuts = np.r_[0, np.flatnonzero(np.diff(c_s)) + 1, len(order_c)]
        for ci in range(len(cuts) - 1):
            lo, hi = int(cuts[ci]), int(cuts[ci + 1])
            if hi - lo < 4:
                continue
            rows_c = order_c[lo:hi]
            bc_v = b[rows_c]
            _, b_pos, b_cnt = np.unique(bc_v, return_index=True, return_counts=True)
            cand_r_pools: dict[int, list[np.ndarray]] = {}
            for k in ks_desc:
                idxs = np.flatnonzero(b_cnt == k)
                if len(idxs) == 0:
                    continue
                srng.shuffle(idxs)
                sh_k = shares_1send[k]
                want_n = int(srng.random() < (len(idxs) * sh_k) % 1.0) + int(math.floor(len(idxs) * sh_k))
                if want_n > 0:
                    cand_r_pools[k] = [rows_c[b_pos[idx] : b_pos[idx] + k] for idx in idxs[:want_n]]
            if not cand_r_pools:
                continue
            oc_v = o[rows_c]
            ord_o = np.argsort(oc_v, kind="mergesort")
            oc_s = oc_v[ord_o]
            ro_s = rows_c[ord_o]
            o_cuts = np.r_[0, np.flatnonzero(np.diff(oc_s)) + 1, len(oc_s)]
            spools = [
                ro_s[int(o_cuts[oi]) : int(o_cuts[oi + 1])]
                for oi in range(len(o_cuts) - 1)
                if int(o_cuts[oi + 1] - o_cuts[oi]) >= 2
            ]
            if not spools:
                continue
            srng.shuffle(spools)
            s_ptr = 0
            used_rows: set[int] = set()
            for k in ks_desc:
                for r_rows in cand_r_pools.get(k, []):
                    picked_s = None
                    while s_ptr < len(spools):
                        sp = spools[s_ptr]
                        s_ptr += 1
                        if len(sp) >= k:
                            avail = [int(x) for x in sp if int(x) not in used_rows]
                            if len(avail) >= k:
                                picked_s = avail[:k]
                                break
                    if picked_s is None:
                        break
                    r_list = r_rows.tolist()
                    if any(x in used_rows for x in r_list):
                        continue
                    r_set = set(r_list)
                    s_set = set(picked_s)
                    if r_set != s_set:
                        for rx, sx in zip([x for x in r_list if x not in s_set], [x for x in picked_s if x not in r_set]):
                            b[rx], b[sx] = b[sx], b[rx]
                    for x in picked_s:
                        used_rows.add(x)
                        locked[x] = True
                    for x in r_list:
                        used_rows.add(x)

    rows = np.flatnonzero(eligible & (~locked))

    # payee -> its eligible rows, with O(1) removal
    order = rows[np.argsort(b[rows], kind="stable")]
    rows_of: dict[int, list[int]] = {}
    pos = np.full(n, -1, dtype=np.int64)
    if len(order):
        cut = np.flatnonzero(np.diff(b[order])) + 1
        for grp in np.split(order, cut):
            lst = grp.tolist()
            rows_of[int(b[grp[0]])] = lst
            pos[grp] = np.arange(len(lst))

    def _rm(a: int, r: int) -> None:
        lst = rows_of[a]
        i_ = int(pos[r])
        last = lst[-1]
        lst[i_] = last
        pos[last] = i_
        lst.pop()
        pos[r] = -1

    def _add(a: int, r: int) -> None:
        lst = rows_of.setdefault(a, [])
        pos[r] = len(lst)
        lst.append(r)

    cell = b_bank.astype(np.int64) * 2 + b_is_B.astype(np.int64)
    key = o[rows] * 1_000_000 + cell[rows]
    srt = np.argsort(key, kind="stable")
    so = rows[srt]
    cut = np.flatnonzero(np.diff(key[srt])) + 1
    u = rng.random(n)
    kpick = rng.integers(0, 1 << 30, size=n)
    b_vol0 = np.bincount(b, minlength=int(b.max()) + 1).astype(np.float64)
    arng = np.random.default_rng(seed + 1)  # v49: own stream for the anchor choice, so u/kpick above are unchanged
    for grp in np.split(so, cut):
        if len(grp) < 2:
            continue
        g = grp.tolist()
        j0 = g[0]
        for t in range(1, len(g)):
            i = g[t]
            if u[i] >= p_repeat:
                continue
            j = j0
            if REPEAT_LIGHT_SHARE > 0.0 and arng.random() < REPEAT_LIGHT_SHARE:
                # v49: some repeats go to one of the sender's light payees instead of its first payee, so light
                # receivers end up paid only by this sender (real: 17% of 2-payment receivers are paid twice by
                # one sender, v47 5.5%; 25% of repeated pairs are the receiver's only payer, v47 7%)
                prev = grp[:t]
                bv = b_vol0[b[prev]]
                wv = np.where((bv >= 2) & (b[prev] != b[i]), bv ** (-REPEAT_ANCHOR_ALPHA), 0.0)
                tot = wv.sum()
                if tot > 0:
                    j = g[int(np.searchsorted(np.cumsum(wv), arng.random() * tot))]
            aj, ai = int(b[j]), int(b[i])
            if aj == ai:
                continue
            cands = rows_of.get(aj, [])
            s = o[i]
            k = -1
            for tr in range(4):
                if not cands:
                    break
                c = cands[(int(kpick[i]) + tr * 7919) % len(cands)]
                if o[c] != s and c != j:
                    k = c
                    break
            if k < 0:
                continue
            _rm(aj, k)
            _rm(ai, i)
            b[i] = aj
            b[k] = ai
            _add(aj, i)
            _add(ai, k)
    return b.astype(b_acct_id.dtype)


def add_reciprocal_pairs(
    o_acct_id: np.ndarray,
    b_acct_id: np.ndarray,
    b_bank: np.ndarray,
    b_is_B: np.ndarray,
    accts: dict,
    eligible: np.ndarray,
    seed: int,
    target_rate: float = 0.0084,
) -> tuple[np.ndarray, int]:
    """v51 Station 2D: cross-bank volume/both-role-preserving reciprocal edge swaps (~0.82%).

    Swaps receiver assignments between two non-anomaly rows in the same (b_bank, b_is_B,
    recv_is_both, log2_vol_bucket) cell so existing A->B edges acquire reverse B->A payments
    without changing sdeg, rdeg, both-role shares, both_vol_corr, or the bank graph.
    """
    b = b_acct_id.astype(np.int64).copy()
    o = o_acct_id.astype(np.int64)
    o_strs: list[str] = accts["o_acct_strs"]
    b_strs: list[str] = accts["b_acct_strs"]
    s2o = {st: i for i, st in enumerate(o_strs)}
    b2o = np.array([s2o.get(st, -1) for st in b_strs], dtype=np.int64)
    o2b_map = {s2o[st]: bid for bid, st in enumerate(b_strs) if st in s2o}
    o2b = np.array([o2b_map.get(i, -1) for i in range(len(o_strs))], dtype=np.int64)

    # Current unique pairs and directed reciprocity on all rows
    all_bu = np.where(b2o[b] >= 0, b2o[b], len(o_strs) + b)
    all_pk = np.unique((o << 24) | all_bu)
    eu, ev = all_pk >> 24, all_pk & ((1 << 24) - 1)
    both_mask_u = (eu < len(o_strs)) & (ev < len(o_strs))
    cur_recip = int(np.isin((ev[both_mask_u] << 24) | eu[both_mask_u], all_pk[both_mask_u]).sum())
    target_dir = int(round(target_rate * len(all_pk)))
    need_swaps = max(0, (target_dir - cur_recip + 1) // 2)
    if need_swaps == 0:
        return b.astype(b_acct_id.dtype), 0

    b_acct_bank = accts["b_acct_bank"]
    b_acct_is_B = accts["b_acct_is_B"]
    bv = np.bincount(b, minlength=len(b_strs))
    elig_both = eligible & (o2b[o] >= 0) & (b2o[b] >= 0)
    cand_rows = np.flatnonzero(elig_both)
    if len(cand_rows) < 4:
        return b.astype(b_acct_id.dtype), 0

    sent_to: dict[int, list[tuple[int, int]]] = {}
    by_b_rows: dict[int, list[int]] = {}
    existing_u = set(zip(eu[both_mask_u].tolist(), ev[both_mask_u].tolist()))
    for r_i in cand_rows.tolist():
        u_o = int(o[r_i])
        vb = int(b[r_i])
        vo = int(b2o[vb])
        sent_to.setdefault(u_o, []).append((r_i, vo))
        by_b_rows.setdefault(vb, []).append(r_i)

    rng = np.random.default_rng(seed)
    swapped: set[int] = set()
    swaps_done = 0
    for r1 in rng.permutation(cand_rows).tolist():
        if r1 in swapped:
            continue
        u_o = int(o[r1])
        v_o = int(b2o[b[r1]])
        if u_o == v_o or (v_o, u_o) in existing_u:
            continue
        u_b = int(o2b[u_o])
        u_bk = int(b_acct_bank[u_b])
        u_isb = int(b_acct_is_B[u_b])
        u_bkt = min(6, int(bv[u_b]).bit_length())
        r2_pick = -1
        for r2, tgt_o in sent_to.get(v_o, ()):
            if r2 not in swapped and tgt_o != u_o and int(b_bank[r2]) == u_bk and int(b_is_B[r2]) == u_isb:
                if min(6, int(bv[b[r2]]).bit_length()) == u_bkt:
                    r2_pick = r2
                    break
        if r2_pick < 0:
            continue
        x_b = int(b[r2_pick])
        if x_b == u_b:
            continue
        for r3 in by_b_rows.get(u_b, ()):
            w_o = int(o[r3])
            if r3 not in swapped and r3 != r1 and w_o != v_o and (u_o, w_o) not in existing_u and int(b_bank[r3]) == u_bk and int(b_is_B[r3]) == u_isb:
                x_o = int(b2o[x_b])
                b[r2_pick] = u_b
                b[r3] = x_b
                swapped.add(r1)
                swapped.add(r2_pick)
                swapped.add(r3)
                existing_u.add((v_o, u_o))
                existing_u.add((w_o, x_o))
                swaps_done += 1
                break
        if swaps_done >= need_swaps:
            break
    return b.astype(b_acct_id.dtype), swaps_done


def rebalance_short_accounts(world: World, accts: dict, o_vol: np.ndarray, b_vol: np.ndarray) -> int:
    """v33 Station 2C: in the 255 banks that print the leading account number unpadded, the one-digit-shorter
    numbers belong to low-numbered (older, busier) customers. Real data, per bank: the share of payments SENT
    from short accounts (often 100%) and the share RECEIVED by short accounts (~70%). Per bank, accounts are
    taken busiest-first into the short form whenever that moves both shares closer to their real targets;
    every other account gets the full-length form. An account used in both roles keeps one identical string.
    Returns the number of account strings changed."""
    o_strs: list[str] = accts["o_acct_strs"]
    b_strs: list[str] = accts["b_acct_strs"]
    vo: dict[str, int] = {}
    vb: dict[str, int] = {}
    bank_of: dict[str, int] = {}
    for strs, banks, v, dst in ((o_strs, accts["o_acct_bank"], o_vol, vo), (b_strs, accts["b_acct_bank"], b_vol, vb)):
        for s, bk, n in zip(strs, banks.tolist(), v.tolist()):
            dst[s] = dst.get(s, 0) + int(n)
            bank_of.setdefault(s, int(bk))
    by_bank: dict[int, list[str]] = {}
    for s, bk in bank_of.items():
        mx = int(world.acct_run_max[bk])
        if mx > 1 and world.bank_mask_slots[bk] and world.bank_mask_slots[bk][0] == 0:
            by_bank.setdefault(bk, []).append(s)
    taken = set(bank_of)
    remap: dict[str, str] = {}
    for bk, lst in by_bank.items():
        mask = world.bank_masks[bk]
        run = 0
        while run < len(mask) and mask[run] == "#":
            run += 1
        full_len = 6 + int(world.acct_run_max[bk]) + len(mask) - run
        tot_o = sum(vo.get(s, 0) for s in lst)
        tot_b = sum(vb.get(s, 0) for s in lst)
        po = float(world.acct_p_short_rows_o[bk])
        pb = float(world.acct_p_short_rows_b[bk])
        t_o = po * tot_o
        t_b = pb * tot_b
        o_side = sorted([s for s in lst if vo.get(s, 0) > 0], key=lambda s: (-vo[s], s))
        b_only = sorted([s for s in lst if vo.get(s, 0) == 0], key=lambda s: (-vb.get(s, 0), s))
        c_o = c_b = 0.0
        want_short = set()
        # Ordering target first (respecting po ~ 0% or 100% on both-role customers), then B-only fills t_b
        for s in o_side:
            a_o, a_b = vo[s], vb.get(s, 0)
            if po >= 0.995 or (po > 0.005 and abs(c_o + a_o - t_o) < abs(c_o - t_o)):
                want_short.add(s)
                c_o += a_o
                c_b += a_b
        for s in b_only:
            a_b = vb.get(s, 0)
            if abs(c_b + a_b - t_b) < abs(c_b - t_b):
                want_short.add(s)
                c_b += a_b
        for s in lst:
            is_short = len(s) == full_len - 1
            h = sum(ord(c) * (i + 7) for i, c in enumerate(s))
            if s in want_short and not is_short:
                new = s[:6] + s[7:]
                if new[6] == "0":
                    new = new[:6] + str(1 + h % 9) + new[7:]
            elif s not in want_short and is_short:
                new = s[:6] + str(1 + h % 9) + s[6:]
            else:
                continue
            if new in taken:
                continue  # never merge two customers into one account
            taken.add(new)
            remap[s] = new
    if remap:
        accts["o_acct_strs"] = [remap.get(s, s) for s in o_strs]
        accts["b_acct_strs"] = [remap.get(s, s) for s in b_strs]
    return len(remap)
