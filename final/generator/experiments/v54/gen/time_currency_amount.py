"""Stations 1, 3, 5, 6A, 7 v2: Local January clock, calibrated Route->Currency,
universal 2-dec floor rounding, daily FX, and customer-census anomalies."""

from __future__ import annotations

import math
import numpy as np
from .world import World


def generate_timestamps(
    world: World,
    rng: np.random.Generator,
    h1: np.ndarray,
    o_is_B: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Station 1 + 5A: Local January calendar -> UTC EPOCH_SECONDS attributed to hops[1] country."""
    n = len(h1)
    cal = world.cal_anom["calendar"]

    w_p = np.array(cal["weekly_multinomial_weights_out_of_200"], dtype=np.float64)
    w_p /= w_p.sum()
    week_idx = rng.choice(13, size=n, p=w_p)

    dow_p = np.array(cal["weekday_pmf_mon_to_sun"], dtype=np.float64)
    dow_p /= dow_p.sum()
    dow_idx = rng.choice(7, size=n, p=dow_p)

    local_hr = np.zeros(n, dtype=np.int64)
    for dt_name, d_mask in [("WD", dow_idx <= 4), ("SAT", dow_idx == 5), ("SUN", dow_idx == 6)]:
        for ot_name, o_mask in [("B", o_is_B), ("C", ~o_is_B)]:
            m = d_mask & o_mask
            cnt = int(m.sum())
            if cnt > 0:
                hp = np.array(cal["hourly_pmf_local_24h"][f"{dt_name}_{ot_name}"], dtype=np.float64)
                hp /= hp.sum()
                local_hr[m] = rng.choice(24, size=cnt, p=hp)

    intra_sec = rng.integers(0, 3600, size=n, dtype=np.int64)
    MAY1_EPOCH = 1682899200
    local_epoch = MAY1_EPOCH + (week_idx * 7 + dow_idx) * 86400 + local_hr * 3600 + intra_sec
    utc_epoch = local_epoch - world.bank_tz_s[h1]
    utc_day_idx = np.clip((utc_epoch - world.day0_epoch) // 86400, 0, world.n_days - 1).astype(np.int32)
    return utc_epoch.astype(np.int64), utc_day_idx


def generate_currency(
    world: World,
    rng: np.random.Generator,
    h1: np.ndarray,
    vis_k: np.ndarray,
    hop_ccys_padded: np.ndarray,
) -> np.ndarray:
    """Station 5B v3: Exact Plackett-Luce W_off-weighted Route-Imposes-Currency.

    Each distinct non-home hop currency c_j on the route competes with weight
    a_on * s_fac(h1_cc) * w_off_pow[h1_cc, c_j] against home weight 1.0 and
    off-route weight a_off * s_fac(h1_cc). Reproduces EUR/USD dominance, exact
    per-k stay rates, CURRENCY_CODE JSD ~0.009, and U(CURRENCY_CODE | H1_CC) ~0.888.
    """
    n = len(h1)
    h1_cc = world.bank_cc[h1]
    c1 = hop_ccys_padded[:, 0]
    a_on = 0.225
    a_off = 0.0137

    # Deduplicate non-first hop currencies vectorized across slots 1..5
    # Slot j contributes weight only if >= 0, != c1, and != any earlier slot 1..j-1
    c_slots = hop_ccys_padded[:, 1:6]  # shape (n, 5)
    valid = (c_slots >= 0) & (c_slots != c1[:, None])
    for j in range(1, 5):
        dup = np.zeros(n, dtype=bool)
        for prev_j in range(j):
            dup |= (c_slots[:, j] == c_slots[:, prev_j])
        valid[:, j] &= ~dup

    safe_slots = np.where(valid, c_slots, 0)

    # Target global non-home currency shares from world.w_cc_ccy (avoids USD +0.4% / GBP -0.2% drift)
    w_nh_tgt = world.w_cc_ccy.copy()
    for ci in range(world.n_cc):
        w_nh_tgt[ci, world.cc_home_ccy_id[ci]] = 0.0
    tgt_ccy_nh = w_nh_tgt.sum(axis=0)
    tgt_ccy_nh /= max(float(tgt_ccy_nh.sum()), 1.0)

    cc_counts = np.bincount(h1_cc, minlength=world.n_cc).astype(np.float64)
    tgt_cc = world.cc_nonhome_rate
    c_fac = np.ones(world.n_ccy, dtype=np.float64)

    for _ in range(6):
        w_off_scaled = world.w_off_probs * c_fac[None, :]
        w_off_row_s = w_off_scaled.sum(axis=1)
        w_off_prob_norm = w_off_scaled / np.maximum(w_off_row_s[:, None], 1e-12)
        w_pow_scaled = world.w_off_pow * c_fac[None, :]
        w_slots_raw = np.where(valid, w_pow_scaled[h1_cc[:, None], safe_slots] * a_on, 0.0)
        w_raw_sum = w_slots_raw.sum(axis=1) + a_off * w_off_row_s[h1_cc]

        s_cc = np.ones(world.n_cc, dtype=np.float64)
        for _ in range(5):
            sc_row = s_cc[h1_cc]
            p_nh_row = (sc_row * w_raw_sum) / (1.0 + sc_row * w_raw_sum)
            mean_nh = np.bincount(h1_cc, weights=p_nh_row, minlength=world.n_cc) / np.maximum(cc_counts, 1.0)
            ratio = np.where((cc_counts >= 20) & (mean_nh > 1e-6), tgt_cc / np.maximum(mean_nh, 1e-6), 1.0)
            s_cc = np.clip(s_cc * np.power(ratio, 0.85), 0.10, 12.0)

        s_fac = s_cc[h1_cc]
        tot_w = 1.0 + s_fac * w_raw_sum
        p_slots = (w_slots_raw * s_fac[:, None]) / tot_w[:, None]
        exp_nh = np.zeros(world.n_ccy, dtype=np.float64)
        for j in range(5):
            exp_nh += np.bincount(safe_slots[:, j], weights=p_slots[:, j], minlength=world.n_ccy)
        p_off = (a_off * w_off_row_s[h1_cc] * s_fac) / tot_w
        p_off_by_cc = np.bincount(h1_cc, weights=p_off, minlength=world.n_cc)
        exp_nh += (p_off_by_cc[:, None] * w_off_prob_norm).sum(axis=0)
        exp_nh /= max(float(exp_nh.sum()), 1e-12)
        c_ratio = np.where((exp_nh > 1e-7) & (tgt_ccy_nh > 1e-7), tgt_ccy_nh / exp_nh, 1.0)
        c_fac = np.clip(c_fac * np.power(c_ratio, 0.8), 0.2, 5.0)

    w_off_scaled = world.w_off_probs * c_fac[None, :]
    w_off_row_s = w_off_scaled.sum(axis=1)
    w_off_cdf_scaled = np.cumsum(w_off_scaled / np.maximum(w_off_row_s[:, None], 1e-12), axis=1)
    w_off_cdf_scaled[:, -1] = 1.0
    w_pow_scaled = world.w_off_pow * c_fac[None, :]
    w_slots_raw = np.where(valid, w_pow_scaled[h1_cc[:, None], safe_slots] * a_on, 0.0)
    w_raw_sum = w_slots_raw.sum(axis=1) + a_off * w_off_row_s[h1_cc]

    s_cc = np.ones(world.n_cc, dtype=np.float64)
    for _ in range(5):
        sc_row = s_cc[h1_cc]
        p_nh_row = (sc_row * w_raw_sum) / (1.0 + sc_row * w_raw_sum)
        mean_nh = np.bincount(h1_cc, weights=p_nh_row, minlength=world.n_cc) / np.maximum(cc_counts, 1.0)
        ratio = np.where((cc_counts >= 20) & (mean_nh > 1e-6), tgt_cc / np.maximum(mean_nh, 1e-6), 1.0)
        s_cc = np.clip(s_cc * np.power(ratio, 0.85), 0.10, 12.0)

    s_fac = s_cc[h1_cc]
    w_slots = w_slots_raw * s_fac[:, None]
    w_oh_sum = w_slots.sum(axis=1)
    w_off_row = a_off * w_off_row_s[h1_cc] * s_fac
    tot_w = 1.0 + w_oh_sum + w_off_row

    r = rng.random(n) * tot_w
    pay_ccy = c1.copy()

    # Branch 1: pick one of the distinct on-route non-first hop currencies proportional to w_slots
    is_oh = (r >= 1.0) & (r < 1.0 + w_oh_sum)
    idx_oh = np.where(is_oh)[0]
    if len(idx_oh) > 0:
        rem = r[idx_oh] - 1.0
        cw = np.cumsum(w_slots[idx_oh], axis=1)
        picked_j = (cw <= rem[:, None]).sum(axis=1).clip(0, 4)
        pay_ccy[idx_oh] = c_slots[idx_oh, picked_j]

    # Branch 2: off-route external currency drawn from calibrated sender-country W_off[h1_cc]
    is_ex = r >= 1.0 + w_oh_sum
    idx_ex = np.where(is_ex)[0]
    if len(idx_ex) > 0:
        u_ex = rng.random(len(idx_ex))
        ex_cc = h1_cc[idx_ex]
        order = np.argsort(ex_cc, kind="mergesort")
        ex_s = ex_cc[order]
        cnts = np.bincount(ex_s, minlength=world.n_cc)
        offs = np.zeros(world.n_cc + 1, dtype=np.int64)
        np.cumsum(cnts, out=offs[1:])
        for ci in range(world.n_cc):
            lo, hi = int(offs[ci]), int(offs[ci + 1])
            if hi > lo:
                rids = idx_ex[order[lo:hi]]
                picks = np.searchsorted(w_off_cdf_scaled[ci], u_ex[order[lo:hi]], side="right").clip(0, world.n_ccy - 1)
                pay_ccy[rids] = picks.astype(np.int32)

    return pay_ccy


# v44: real data has 50.9 one-cent payments per 1M rows (509 in the 10M, 506 of them normal payments), far more
# than a log-normal amount gives (~1-2). This share of normal rows is set to 0.01 in local currency.
P_ONE_CENT = 49e-6

# v45: rounding-tier shift. USD-currency rows show more 1x10^k / other one-digit / 5x10^k amounts and fewer plain
# integers and 2-significant-digit amounts than the calibrated mixture gives (real vs v43: 6.15/3.80/3.42% vs
# 5.63/3.41/3.30%; 25.23/3.39% vs 25.99/3.67%). Deltas sized from those gaps, x1.4 (best on the amount stage).
ROUND_SHIFT = {"plain_integer": -0.0076, "sig2_floor_10m1": -0.0035, "sig1_floor_10m0": 0.0088,
               "half_floor_1_5": 0.0042}


def apply_floor_rounding(
    local_raw: np.ndarray,
    rng: np.random.Generator,
    weights_cfg: dict[str, float],
    skip_mask: np.ndarray | None = None,
) -> np.ndarray:
    """Station 3 exact scale-invariant universal 2-decimal floor-truncation rounding in local currency."""
    n = len(local_raw)
    w = np.array(
        [
            weights_cfg["unrounded_2dec"],
            weights_cfg["plain_integer"],
            weights_cfg["sig3_floor_10m2"],
            weights_cfg["sig2_floor_10m1"],
            weights_cfg["sig1_floor_10m0"],
            weights_cfg["quarter_floor_1_2p5_5_7p5"],
            weights_cfg["half_floor_1_5"],
        ],
        dtype=np.float64,
    )
    w /= w.sum()
    cdf = np.cumsum(w)
    u = rng.random(n)
    tier = np.searchsorted(cdf, u, side="right").astype(np.int8)
    if skip_mask is not None:
        tier[skip_mask] = 0

    x = np.maximum(local_raw, 1e-6)
    out = np.round(x, 2)

    m1 = tier == 1
    if m1.any():
        x1 = x[m1]
        out[m1] = np.where(x1 >= 1.0, np.floor(x1), np.round(x1, 2))

    coarse = tier >= 2
    if coarse.any():
        idx_c = np.where(coarse)[0]
        xc = x[idx_c]
        tc = tier[idx_c]
        mag = np.floor(np.log10(xc))
        p10 = np.power(10.0, mag)
        mant = xc / p10
        res = xc.copy()

        m2 = tc == 2
        if m2.any():
            step = p10[m2] * 0.01
            res[m2] = np.floor(xc[m2] / step) * step

        m3 = tc == 3
        if m3.any():
            step = p10[m3] * 0.1
            res[m3] = np.floor(xc[m3] / step) * step

        m4 = tc == 4
        if m4.any():
            res[m4] = np.floor(mant[m4]) * p10[m4]

        m5 = tc == 5
        if m5.any():
            mm = mant[m5]
            snapped = np.where(mm < 2.5, 1.0, np.where(mm < 5.0, 2.5, np.where(mm < 7.5, 5.0, 7.5)))
            res[m5] = snapped * p10[m5]

        m6 = tc == 6
        if m6.any():
            mm = mant[m6]
            # Swift's {1, 5} tier snaps to nearest half-decade ([1..2.75)->1, [2.75..7.5)->5, [7.5..10)->10)
            snapped = np.where(mm < 2.75, 1.0, np.where(mm < 7.5, 5.0, 10.0))
            res[m6] = snapped * p10[m6]

        out[idx_c] = np.round(res, 2)

    return np.maximum(out, 0.01)


def generate_amounts_and_anomalies(
    world: World,
    rng: np.random.Generator,
    o_bank: np.ndarray,
    b_bank: np.ndarray,
    o_is_B: np.ndarray,
    b_is_B: np.ndarray,
    pay_ccy: np.ndarray,
    utc_epoch: np.ndarray,
    utc_day_idx: np.ndarray,
    routes: dict,
    accts: dict,
) -> tuple[np.ndarray, list[str], np.ndarray]:
    """Station 3 + 6A + 7 v2: Normal amounts, FX, floor rounding, and customer-census anomalies."""
    n = len(o_bank)
    ar = world.cal_anom["amount_and_rounding"]
    anom_cfg = world.cal_anom["anomalies_per_10m"]

    ln_usd_raw = (
        world.bank_alpha_low[o_bank]
        - 0.030
        + float(ar["beta_high_tier"]) * world.amt_tier[o_bank].astype(np.float64)
        + float(ar["beta_B_ordering"]) * o_is_B.astype(np.float64)
        + float(ar["beta_B_beneficiary"]) * b_is_B.astype(np.float64)
        + rng.normal(0.0, float(ar["residual_sigma_ln"]) + 0.020, size=n)
    )
    fx_tx = world.fx_rates[pay_ccy, utc_day_idx]
    local_raw = np.exp(ln_usd_raw) / np.maximum(fx_tx, 1e-9)

    scale = n / 10_000_000.0
    n_rom = int(round(anom_cfg["ROMANCE_SCAM"]["rows"] * scale))
    n_ff = int(round(anom_cfg["FAT_FINGER_MISTAKE"]["rows"] * scale))
    n_ceo = int(round(anom_cfg["CEO_SCAM"]["rows"] * scale))
    n_dup = int(round(anom_cfg["DUPLICATE_PAYMENT"]["rows"] * scale))
    n_ar = int(round(anom_cfg["ACCOUNT_REPLACEMENT_SCAM"]["rows"] * scale))
    n_rec = int(round(anom_cfg["CUSTOMER_RECALL"]["rows"] * scale))

    anom_code = np.zeros(n, dtype=np.int8)

    # Shared mule pool (~180 accounts, 28.46% B / 71.54% C) drawn from CUSTOMER-CENSUS country weights!
    b_acct_is_B = accts["b_acct_is_B"]
    b_acct_cc = world.bank_cc[accts["b_acct_bank"]]
    b_B_ids = np.where(b_acct_is_B == 1)[0]
    b_C_ids = np.where(b_acct_is_B == 0)[0]

    anom_sel_rng = np.random.default_rng(20260401 + 8109)
    anom_ccy_rng = np.random.default_rng(20260401 + 7171)
    bic_to_id = {b: i for i, b in enumerate(world.bic_list)}
    home_ccy = world.bank_home_ccy_id
    eur_id = int(world.eur_id)
    usd_id = int(world.usd_id)
    chf_id = int(world.ccy_to_id.get("CHF", eur_id))

    def _hamilton_cc_quotas(probs: np.ndarray, avail_ccs: list[int], total: int) -> np.ndarray:
        w_cc = np.array([probs[c] for c in avail_ccs], dtype=np.float64)
        w_cc /= w_cc.sum()
        exact_q = w_cc * total
        quotas = np.floor(exact_q).astype(np.int64)
        rem = total - int(quotas.sum())
        if rem > 0:
            top_i = np.argsort(-(exact_q - quotas), kind="mergesort")[:rem]
            quotas[top_i] += 1
        return quotas

    # Stratified customer-census mule pool (~200 accounts, 28.5% B / 71.5% C) drawn from CUSTOMER-CENSUS country weights!
    def sample_census_mules(cand_ids: np.ndarray, k_m: int) -> np.ndarray:
        ccs = b_acct_cc[cand_ids]
        by_cc: dict[int, list[int]] = {}
        for cid_b, cc_b in zip(cand_ids.tolist(), ccs.tolist()):
            by_cc.setdefault(cc_b, []).append(cid_b)
        avail_ccs = sorted(by_cc.keys())
        p_sm = world.cc_mule_probs + 1e-6
        p_sm /= p_sm.sum()
        quotas = _hamilton_cc_quotas(p_sm, avail_ccs, k_m)
        picked: list[int] = []
        for c_id, q in zip(avail_ccs, quotas.tolist()):
            if q <= 0:
                continue
            pool_c = by_cc[c_id]
            take = min(q, len(pool_c))
            chosen = anom_sel_rng.choice(pool_c, size=take, replace=False)
            picked.extend(chosen.tolist())
        return np.array(picked, dtype=np.int64)

    mule_pool = np.concatenate([sample_census_mules(b_B_ids, 57), sample_census_mules(b_C_ids, 143)])

    # Romance victims: C senders with Hamilton block-anchor country quotas (world.cc_rom_o_probs)!
    c_sender_rows = np.where(~o_is_B)[0]
    b_sender_rows = np.where(o_is_B)[0]

    c_by_cc: dict[int, list[int]] = {}
    for r_i, cc_i in zip(c_sender_rows.tolist(), world.bank_cc[o_bank[c_sender_rows]].tolist()):
        c_by_cc.setdefault(cc_i, []).append(r_i)
    avail_c_ccs = sorted(c_by_cc.keys())

    rom_Ls: list[int] = []
    tot_r_l = 0
    rom_L_probs = np.array([0.78, 0.16, 0.05, 0.01], dtype=np.float64)
    n_rom_target = min(n_rom, len(c_sender_rows))
    while tot_r_l < n_rom_target:
        L = min(int(anom_sel_rng.choice([1, 2, 3, 4], p=rom_L_probs)), n_rom_target - tot_r_l)
        rom_Ls.append(L)
        tot_r_l += L

    rom_cc_q = _hamilton_cc_quotas(world.cc_rom_o_probs, avail_c_ccs, len(rom_Ls))
    rom_anchor_ccs: list[int] = []
    for c_id, q_c in zip(avail_c_ccs, rom_cc_q.tolist()):
        rom_anchor_ccs.extend([c_id] * int(q_c))
    anom_sel_rng.shuffle(rom_anchor_ccs)

    rom_used_set: set[int] = set()
    rom_blocks: list[np.ndarray] = []
    rom_flat: list[int] = []
    n_c_tot = len(c_sender_rows)
    for b_idx_r, L in enumerate(rom_Ls):
        pool_cc = c_by_cc[rom_anchor_ccs[b_idx_r]]
        anc = int(pool_cc[int(anom_sel_rng.integers(0, len(pool_cc)))])
        while anc in rom_used_set:
            anc = int(pool_cc[int(anom_sel_rng.integers(0, len(pool_cc)))])
        rom_used_set.add(anc)
        blk_l = [anc]
        while len(blk_l) < L:
            r_j = int(c_sender_rows[int(anom_sel_rng.integers(0, n_c_tot))])
            if r_j not in rom_used_set:
                rom_used_set.add(r_j)
                blk_l.append(r_j)
        rom_blocks.append(np.array(blk_l, dtype=np.int64))
        rom_flat.extend(blk_l)

    rom_idx = np.array(rom_flat, dtype=np.int64)
    anom_code[rom_idx] = 1
    used_mask = np.zeros(n, dtype=bool)
    used_mask[rom_idx] = True

    # 1. ROMANCE_SCAM blocks (1M thinned cluster sizes matching ~190 unique mules on ~248 rows!)
    import statistics

    anom_amt_rng = np.random.default_rng(20260401 + 9104)
    _nd = statistics.NormalDist()
    _nb_rom = max(1, len(rom_blocks))
    _rom_a0_pool = np.array([3.74 + 2.91 * _nd.inv_cdf((i + 0.5) / _nb_rom) for i in range(_nb_rom)], dtype=np.float64)
    anom_amt_rng.shuffle(_rom_a0_pool)
    _rom_j_pool = np.arange(_nb_rom, dtype=np.int64) % 5
    anom_amt_rng.shuffle(_rom_j_pool)

    for b_idx_r, blk in enumerate(rom_blocks):
        L = len(blk)
        anchor = blk[0]
        mule_aid = int(anom_sel_rng.choice(mule_pool))
        mule_bk = int(accts["b_acct_bank"][mule_aid])
        mule_is_b = bool(accts["b_acct_is_B"][mule_aid])

        o_bank[blk] = o_bank[anchor]
        accts["o_acct_id"][blk] = accts["o_acct_id"][anchor]
        o_is_B[blk] = False
        b_bank[blk] = mule_bk
        accts["b_acct_id"][blk] = mule_aid
        b_is_B[blk] = mule_is_b

        # Keep anchor's normal route length (vis_k), update endpoints to (o_bank[anchor], mule_bk) with 0 swap!
        pts = routes["paths"][anchor].split(";")
        pts[0] = world.bic_list[o_bank[anchor]]
        pts[-1] = world.bic_list[mule_bk]
        p_str = ";".join(pts)
        vis_bks = [x for x in pts if x != "..."]
        # Recompute conversions & duration cleanly for this block
        # Map visible bic strings back via home_ccy/delay from anchor + new endpoints
        old_h1 = int(routes["h1"][anchor])
        old_hl = int(routes["hl"][anchor])
        dur_adj = float(routes["total_duration"][anchor])
        dur_adj += float(world.bank_delay_s[o_bank[anchor]] - world.bank_delay_s[old_h1])
        dur_adj += float(world.bank_delay_s[mule_bk] - world.bank_delay_s[old_hl])
        dur_v = int(max(2, round(dur_adj)))

        conv_v = int(routes["conv_cnt"][anchor])
        if len(pts) >= 2:
            if pts[1] != "..." and pts[1] in bic_to_id and int(o_bank[anchor]) != old_h1:
                n1_id = bic_to_id[pts[1]]
                conv_v += int(home_ccy[o_bank[anchor]] != home_ccy[n1_id]) - int(home_ccy[old_h1] != home_ccy[n1_id])
            prev_b = next((x for x in reversed(pts[:-1]) if x != "..."), None)
            if prev_b is not None and prev_b in bic_to_id and mule_bk != old_hl:
                pb_id = bic_to_id[prev_b]
                conv_v += int(home_ccy[pb_id] != home_ccy[mule_bk]) - int(home_ccy[pb_id] != home_ccy[old_hl])

        routes["h1"][blk] = o_bank[anchor]
        routes["hl"][blk] = mule_bk
        routes["vis_k"][blk] = routes["vis_k"][anchor]
        routes["has_gap"][blk] = routes["has_gap"][anchor]
        routes["tx_type_id"][blk] = 0 if routes["vis_k"][anchor] == 2 else (2 if world.lookup_tx_covered(np.array([o_bank[anchor]]), np.array([mule_bk]))[0] else 1)
        routes["conv_cnt"][blk] = max(0, conv_v)
        for r_i in blk:
            routes["paths"][r_i] = p_str
        routes["total_duration"][blk] = dur_v

        o_hc = int(home_ccy[o_bank[anchor]])
        if anom_ccy_rng.random() < 0.958:
            pay_ccy[blk] = o_hc
        else:
            r_nh = anom_ccy_rng.random()
            if r_nh < 0.45 and eur_id != o_hc:
                pay_ccy[blk] = eur_id
            elif r_nh < 0.84 and usd_id != o_hc:
                pay_ccy[blk] = usd_id
            elif r_nh < 0.92 and chf_id != o_hc:
                pay_ccy[blk] = chf_id
            else:
                pay_ccy[blk] = usd_id if o_hc == eur_id else eur_id

        t0_r = int(utc_epoch[anchor])
        gaps = np.rint(anom_sel_rng.exponential(290.0, size=L - 1)).astype(np.int64) if L > 1 else np.array([], dtype=np.int64)
        utc_epoch[blk[0]] = t0_r
        if L > 1:
            utc_epoch[blk[1:]] = t0_r + np.cumsum(np.maximum(15, gaps))
        utc_day_idx[blk] = np.clip((utc_epoch[blk] - world.day0_epoch) // 86400, 0, world.n_days - 1).astype(np.int32)
        fx_tx[blk] = world.fx_rates[pay_ccy[blk], utc_day_idx[blk]]

        a0 = float(_rom_a0_pool[b_idx_r])
        # Thinned 1M Romance cluster sits at a stratified position j_off inside the escalation chain
        j_off = int(_rom_j_pool[b_idx_r])
        seq_ln = a0 + (j_off + np.arange(L, dtype=np.float64)) * math.log(1.5) + anom_amt_rng.normal(0.0, 0.2892, size=L)
        local_raw[blk] = np.exp(seq_ln) / np.maximum(fx_tx[blk], 1e-9)

    def _reassign_mule_route(r_idxs: np.ndarray, new_bks: np.ndarray) -> None:
        if len(r_idxs) == 0:
            return
        old_hls = routes["hl"][r_idxs].copy()
        for r_i, old_hl_v, nb_v in zip(r_idxs.tolist(), old_hls.tolist(), new_bks.tolist()):
            if nb_v != old_hl_v:
                pts = routes["paths"][r_i].split(";")
                pts[-1] = world.bic_list[nb_v]
                routes["paths"][r_i] = ";".join(pts)
                prev_b = next((x for x in reversed(pts[:-1]) if x != "..."), None)
                if prev_b is not None and prev_b in bic_to_id:
                    pb_id = bic_to_id[prev_b]
                    routes["conv_cnt"][r_i] += int(home_ccy[pb_id] != home_ccy[nb_v]) - int(home_ccy[pb_id] != home_ccy[old_hl_v])
                dur_v = float(routes["total_duration"][r_i]) + float(world.bank_delay_s[nb_v] - world.bank_delay_s[old_hl_v])
                routes["total_duration"][r_i] = int(max(2, round(dur_v)))
                routes["hl"][r_i] = nb_v
        is_dir = routes["vis_k"][r_idxs] == 2
        cov_mask = world.lookup_tx_covered(routes["h1"][r_idxs], routes["hl"][r_idxs])
        routes["tx_type_id"][r_idxs] = np.where(is_dir, 0, np.where(cov_mask, 2, 1)).astype(np.int8)

    # 2. CEO_SCAM (B senders only, 3-GMM, mule payee, no end-swap)
    avail_b = b_sender_rows[~used_mask[b_sender_rows]]
    ceo_idx = anom_sel_rng.choice(avail_b, size=min(n_ceo, len(avail_b)), replace=False)
    anom_code[ceo_idx] = 3
    used_mask[ceo_idx] = True

    gmm_c = anom_cfg["CEO_SCAM"]["gmm3_ln_usd"]
    g_w = np.array([c["weight"] for c in gmm_c], dtype=np.float64)
    g_w /= g_w.sum()
    n_ceo_act = len(ceo_idx)
    c_exact = g_w * n_ceo_act
    c_cnts = np.floor(c_exact).astype(np.int64)
    if n_ceo_act - int(c_cnts.sum()) > 0:
        c_cnts[np.argsort(-(c_exact - c_cnts), kind="mergesort")[: n_ceo_act - int(c_cnts.sum())]] += 1
    comp = np.repeat(np.arange(3, dtype=np.int64), c_cnts)
    anom_amt_rng.shuffle(comp)
    ceo_ln = np.empty(n_ceo_act, dtype=np.float64)
    for k_c in range(3):
        mc = comp == k_c
        mk = int(mc.sum())
        if mk:
            qs_k = np.array([gmm_c[k_c]["mu"] - 0.08 + gmm_c[k_c]["sd"] * _nd.inv_cdf((j + 0.5) / mk) for j in range(mk)], dtype=np.float64)
            anom_amt_rng.shuffle(qs_k)
            ceo_ln[mc] = qs_k
    for r_i in ceo_idx.tolist():
        o_hc = int(home_ccy[o_bank[r_i]])
        if int(pay_ccy[r_i]) != o_hc and anom_ccy_rng.random() < 0.25:
            pay_ccy[r_i] = o_hc
    fx_tx[ceo_idx] = world.fx_rates[pay_ccy[ceo_idx], utc_day_idx[ceo_idx]]
    local_raw[ceo_idx] = np.exp(ceo_ln) / np.maximum(fx_tx[ceo_idx], 1e-9)
    ceo_mules = anom_sel_rng.choice(mule_pool, size=len(ceo_idx))
    ceo_bks = accts["b_acct_bank"][ceo_mules]
    b_bank[ceo_idx] = ceo_bks
    accts["b_acct_id"][ceo_idx] = ceo_mules
    b_is_B[ceo_idx] = accts["b_acct_is_B"][ceo_mules].astype(bool)
    _reassign_mule_route(ceo_idx, ceo_bks)

    # 3. FAT_FINGER (80% B senders matching 8M=0.799, variance-reduced stratification on vk2 & dur & ln_usd)
    def _strat_pick(cands: np.ndarray, k_pick: int, p_vk2: float, p_fast: float,
                    use_flat_w: bool = False, use_usd_strata: bool = True) -> np.ndarray:
        if k_pick <= 0 or len(cands) <= k_pick:
            return cands[:k_pick]
        is_vk2 = (routes["vis_k"][cands] == 2)
        is_fast = (routes["total_duration"][cands] <= 100)
        ccs = world.bank_cc[o_bank[cands]]
        cc_cnt = np.bincount(ccs, minlength=world.n_cc).astype(np.float64)
        base_w = (1.0 / np.power(np.maximum(cc_cnt[ccs], 1.0), 0.015)) if use_flat_w else np.ones(len(cands), dtype=np.float64)
        # 2x2 cell targets + optional 3-tercile ln_usd_raw balance inside each cell
        targets = [
            ((is_vk2 & is_fast), p_vk2 * p_fast),
            ((is_vk2 & (~is_fast)), p_vk2 * (1.0 - p_fast)),
            (((~is_vk2) & is_fast), (1.0 - p_vk2) * p_fast),
            (((~is_vk2) & (~is_fast)), (1.0 - p_vk2) * (1.0 - p_fast)),
        ]
        exact_q = np.array([k_pick * p for _, p in targets], dtype=np.float64)
        q_cnt = np.floor(exact_q).astype(np.int64)
        rem_q = k_pick - int(q_cnt.sum())
        if rem_q > 0:
            q_cnt[np.argsort(-(exact_q - q_cnt), kind="mergesort")[:rem_q]] += 1
        picked_parts: list[np.ndarray] = []
        for (m_c, _), q_c in zip(targets, q_cnt.tolist()):
            if q_c <= 0:
                continue
            sub_idx = np.where(m_c)[0]
            if len(sub_idx) <= q_c:
                picked_parts.append(cands[sub_idx])
                continue
            if use_usd_strata and q_c >= 6:
                lvals = ln_usd_raw[cands[sub_idx]]
                edges = np.quantile(lvals, np.linspace(0.0, 1.0, 4))
                for qi in range(3):
                    lo_v, hi_v = edges[qi], edges[qi + 1]
                    qm = (lvals >= lo_v) & (lvals <= hi_v if qi == 2 else lvals < hi_v)
                    q_sub = sub_idx[qm]
                    want_qi = q_c // 3 + (1 if qi < (q_c % 3) else 0)
                    if want_qi <= 0 or len(q_sub) == 0:
                        continue
                    w_q = base_w[q_sub]
                    w_q /= w_q.sum()
                    picked_parts.append(cands[anom_sel_rng.choice(q_sub, size=min(want_qi, len(q_sub)), replace=False, p=w_q)])
            else:
                w_s = base_w[sub_idx]
                w_s /= w_s.sum()
                picked_parts.append(cands[anom_sel_rng.choice(sub_idx, size=q_c, replace=False, p=w_s)])
        res = np.concatenate(picked_parts) if picked_parts else np.empty(0, dtype=np.int64)
        if len(res) < k_pick:
            rem_pool = np.setdiff1d(cands, res, assume_unique=True)
            extra = anom_sel_rng.choice(rem_pool, size=k_pick - len(res), replace=False)
            res = np.concatenate([res, extra])
        return res[:k_pick]

    avail_b2 = np.where((~used_mask) & o_is_B)[0]
    avail_c2 = np.where((~used_mask) & (~o_is_B))[0]
    n_ff_b = int(round(n_ff * 0.799))
    n_ff_c = n_ff - n_ff_b

    ff_idx = np.concatenate([
        _strat_pick(avail_b2, n_ff_b, p_vk2=0.647, p_fast=0.536, use_flat_w=True),
        _strat_pick(avail_c2, n_ff_c, p_vk2=0.647, p_fast=0.536, use_flat_w=True),
    ])
    anom_code[ff_idx] = 2
    used_mask[ff_idx] = True

    avail_any = np.where(~used_mask)[0]
    dup_idx = _strat_pick(avail_any, n_dup, p_vk2=0.607, p_fast=0.460, use_flat_w=False)
    used_mask[dup_idx] = True
    avail_any2 = np.where(~used_mask)[0]
    ar_idx = _strat_pick(avail_any2, n_ar, p_vk2=0.687, p_fast=0.382, use_flat_w=False)
    used_mask[ar_idx] = True
    avail_any3 = np.where(~used_mask)[0]
    rec_idx = _strat_pick(avail_any3, n_rec, p_vk2=0.586, p_fast=0.518, use_flat_w=False)

    anom_code[dup_idx] = 4
    anom_code[ar_idx] = 5
    anom_code[rec_idx] = 6

    local_raw[dup_idx] *= 0.75
    for r_i in dup_idx.tolist():
        o_hc = int(home_ccy[o_bank[r_i]])
        if int(pay_ccy[r_i]) != o_hc and anom_ccy_rng.random() < 0.35:
            old_fx = float(fx_tx[r_i])
            pay_ccy[r_i] = o_hc
            new_fx = float(world.fx_rates[o_hc, utc_day_idx[r_i]])
            fx_tx[r_i] = new_fx
            local_raw[r_i] *= old_fx / max(new_fx, 1e-9)

    ff_vals = np.array([-2, -1, 1, 2, 3, 4, 5], dtype=np.int64)
    ff_ps = np.array([0.150, 0.045, 0.175, 0.270, 0.215, 0.115, 0.030], dtype=np.float64)
    ff_ex = ff_ps * len(ff_idx)
    ff_cnts = np.floor(ff_ex).astype(np.int64)
    if len(ff_idx) - int(ff_cnts.sum()) > 0:
        ff_cnts[np.argsort(-(ff_ex - ff_cnts), kind="mergesort")[: len(ff_idx) - int(ff_cnts.sum())]] += 1
    ff_ks = np.repeat(ff_vals, ff_cnts)
    anom_amt_rng.shuffle(ff_ks)
    local_raw[ff_idx] = np.round(local_raw[ff_idx], 2) * np.power(10.0, ff_ks)

    ar_mules = anom_sel_rng.choice(mule_pool, size=len(ar_idx))
    ar_bks = accts["b_acct_bank"][ar_mules]
    b_bank[ar_idx] = ar_bks
    accts["b_acct_id"][ar_idx] = ar_mules
    b_is_B[ar_idx] = accts["b_acct_is_B"][ar_mules].astype(bool)
    _reassign_mule_route(ar_idx, ar_bks)

    r_w = dict(ar["rounding_mixture_weights"])
    for k_w, d_w in ROUND_SHIFT.items():
        r_w[k_w] = max(1e-6, float(r_w[k_w]) + d_w)
    local_rounded = apply_floor_rounding(local_raw, rng, r_w, skip_mask=(anom_code == 1))
    if P_ONE_CENT > 0.0:
        # v44: one-cent payments (own RNG stream, normal rows only)
        cent = (np.random.default_rng(20260401 + 4545).random(n) < P_ONE_CENT) & (anom_code == 0)
        local_rounded[cent] = 0.01
    usd_amount = np.maximum(0.01, np.round(local_rounded * fx_tx, 2))

    # DUPLICATE_PAYMENT blocks (1-in-10 thinned clusters: ~83% size 1, ~14.5% size 2, ~2.5% size 3 -> ~55 uniq BICs)
    dup_blocks: list[np.ndarray] = []
    d_pos = 0
    k_probs = np.array([0.83, 0.145, 0.025], dtype=np.float64)
    k_probs /= k_probs.sum()
    while d_pos < len(dup_idx):
        k_d = min(int(anom_sel_rng.choice([1, 2, 3], p=k_probs)), len(dup_idx) - d_pos)
        blk = dup_idx[d_pos : d_pos + k_d]
        dup_blocks.append(blk)
        anc = blk[0]
        o_bank[blk] = o_bank[anc]
        b_bank[blk] = b_bank[anc]
        o_is_B[blk] = o_is_B[anc]
        b_is_B[blk] = b_is_B[anc]
        accts["o_acct_id"][blk] = accts["o_acct_id"][anc]
        accts["b_acct_id"][blk] = accts["b_acct_id"][anc]
        pay_ccy[blk] = pay_ccy[anc]
        usd_amount[blk] = usd_amount[anc]
        routes["h1"][blk] = routes["h1"][anc]
        routes["hl"][blk] = routes["hl"][anc]
        routes["vis_k"][blk] = routes["vis_k"][anc]
        routes["has_gap"][blk] = routes["has_gap"][anc]
        routes["tx_type_id"][blk] = routes["tx_type_id"][anc]
        routes["conv_cnt"][blk] = routes["conv_cnt"][anc]
        routes["total_duration"][blk] = routes["total_duration"][anc]
        p_anc = routes["paths"][anc]
        for r_i in blk:
            routes["paths"][r_i] = p_anc
        t_base = int(utc_epoch[anc])
        utc_epoch[blk] = t_base + rng.integers(0, 7201, size=k_d, dtype=np.int64)
        d_pos += k_d

    anom_names = [
        "",
        "ROMANCE_SCAM",
        "FAT_FINGER_MISTAKE",
        "CEO_SCAM",
        "DUPLICATE_PAYMENT",
        "ACCOUNT_REPLACEMENT_SCAM",
        "CUSTOMER_RECALL",
    ]
    anom_strs = [anom_names[int(c)] for c in anom_code]

    # Clean file order: normal rows shuffled, Romance blocks in [0.001, 0.237), Duplicate blocks in [0.005, 0.995)
    in_blk = np.zeros(n, dtype=bool)
    for b in rom_blocks:
        in_blk[b] = True
    for b in dup_blocks:
        in_blk[b] = True
    base_rows = np.where(~in_blk)[0]
    rng.shuffle(base_rows)

    n_slices = 1000
    splits = np.array_split(base_rows, n_slices)
    order_chunks: list[tuple[float, np.ndarray]] = [((si + 0.5) / n_slices, sp_arr) for si, sp_arr in enumerate(splits)]
    for blk in rom_blocks:
        order_chunks.append((float(rng.uniform(0.001, 0.237)), blk))
    for blk in dup_blocks:
        order_chunks.append((float(rng.uniform(0.005, 0.995)), blk))
    order_chunks.sort(key=lambda x: x[0])
    final_order = np.concatenate([c[1] for c in order_chunks])

    return usd_amount, anom_strs, final_order
