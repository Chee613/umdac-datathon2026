"""Station 0 v2: Compact static world loader & deterministic bank/country/graph/FX lookup tables."""

from __future__ import annotations

import json
import os
import numpy as np


def _make_safe_mask(mask: str, n_slots: int) -> tuple[str, bool]:
    """Ensure <=6-digit non-IBAN masks cannot collide verbatim with original accounts.

    Returns (safe_mask, scramble_digits):
      - If >6 digit slots: cid >= 1,000,000 already guarantees 0 overlap with original cid < 1,000,000.
      - If <=6 digit slots and has an ASCII letter: shift first letter A->B..Z->A (preserves exact char counts & <chr> mask!).
      - If <=6 digit slots and NO ASCII letter: keep mask identical and flag scramble_digits=True.
    """
    if n_slots > 6:
        return mask, False
    chars = list(mask)
    for i, ch in enumerate(chars):
        if "A" <= ch <= "Z":
            chars[i] = chr(((ord(ch) - 65 + 1) % 26) + 65)
            return "".join(chars), False
    return mask, True


class World:
    """Holds all static Station-0 reference data loaded from ref/."""

    def __init__(self, ref_dir: str) -> None:
        self.ref_dir = ref_dir

        # 1. Banks
        b_npz = np.load(os.path.join(ref_dir, "world_banks.npz"))
        bic_bytes = b_npz["bic_bytes"]
        self.n_banks = int(bic_bytes.shape[0])
        self.bic_list: list[str] = [row.tobytes().decode("ascii") for row in bic_bytes]
        self.bic_arr = np.array(self.bic_list, dtype=object)
        self.bank_num_str: list[str] = [b[:4] for b in self.bic_list]
        self.bank_cc_str: list[str] = [b[4:6] for b in self.bic_list]

        self.bank_cc = b_npz["cc_idx"].astype(np.int32)
        self.ord_cnt = b_npz["ord_cnt"].astype(np.float64)
        self.ben_cnt = b_npz["ben_cnt"].astype(np.float64)
        self.ben_tail_cnt = b_npz["ben_tail_cnt"].astype(np.float64)
        self.mid_cnt = b_npz["mid_cnt"].astype(np.float64)
        self.h1_cnt = b_npz["h1_cnt"].astype(np.float64)
        self.hl_cnt = b_npz["hl_cnt"].astype(np.float64)
        self.amt_tier = b_npz["amt_tier"].astype(np.uint8)
        self.bank_delay_s = b_npz["bank_delay_s"].astype(np.float32)
        self.bank_is_iban = b_npz["is_iban"].astype(np.uint8)
        self.o_biz_rate = b_npz["o_biz_rate"].astype(np.float64)
        self.b_biz_rate = b_npz["b_biz_rate"].astype(np.float64)
        self.deg_target = b_npz["deg_target"].astype(np.int32)

        # Per-bank 1M account concentration targets: shape (n_banks, 2) [0=C, 1=B]
        self.o_uniq_1m = b_npz["o_uniq_1m"].astype(np.int32)
        self.o_f1_1m = b_npz["o_f1_1m"].astype(np.float64)
        self.o_max_1m = b_npz["o_max_1m"].astype(np.int32)
        self.o_top2_1m = b_npz["o_top2_1m"].astype(np.int32) if "o_top2_1m" in b_npz.files else np.zeros((self.n_banks, 2), dtype=np.int32)
        self.o_top3_1m = b_npz["o_top3_1m"].astype(np.int32) if "o_top3_1m" in b_npz.files else np.zeros((self.n_banks, 2), dtype=np.int32)
        self.b_uniq_1m = b_npz["b_uniq_1m"].astype(np.int32)
        self.b_f1_1m = b_npz["b_f1_1m"].astype(np.float64)
        self.b_max_1m = b_npz["b_max_1m"].astype(np.int32)
        self.b_top2_1m = b_npz["b_top2_1m"].astype(np.int32) if "b_top2_1m" in b_npz.files else np.zeros((self.n_banks, 2), dtype=np.int32)
        self.b_top3_1m = b_npz["b_top3_1m"].astype(np.int32) if "b_top3_1m" in b_npz.files else np.zeros((self.n_banks, 2), dtype=np.int32)

        self.ord_probs = self._norm(self.ord_cnt)
        self.ben_probs = self._norm(self.ben_cnt)
        self.mid_probs = self._norm(self.mid_cnt)
        self.h1_probs = self._norm(self.h1_cnt)
        self.hl_probs = self._norm(self.hl_cnt)
        self.es_probs = self._norm(b_npz["es_cnt"].astype(np.float64)) if "es_cnt" in b_npz.files else self.ben_probs
        self.ss_probs = self._norm(b_npz["ss_cnt"].astype(np.float64)) if "ss_cnt" in b_npz.files else self.ord_probs

        # 2. Countries & currencies
        with open(os.path.join(ref_dir, "world_countries.json"), "r", encoding="utf-8") as f:
            c_json = json.load(f)
        self.ccy_list: list[str] = c_json["ccy_list"]
        self.ccy_arr = np.array(self.ccy_list, dtype=object)
        self.ccy_to_id = {c: i for i, c in enumerate(self.ccy_list)}
        self.n_ccy = len(self.ccy_list)
        self.usd_id = self.ccy_to_id["USD"]
        self.eur_id = self.ccy_to_id["EUR"]

        ctrs = c_json["countries"]
        self.n_cc = len(ctrs)
        self.cc_list: list[str] = [c["cc"] for c in ctrs]
        self.cc_to_id = {c: i for i, c in enumerate(self.cc_list)}
        self.cc_home_ccy_id = np.array([c["home_ccy_id"] for c in ctrs], dtype=np.int32)
        self.cc_tz_s = np.array([c["tz_s"] for c in ctrs], dtype=np.int64)
        self.cc_alpha_low = np.array([c["alpha_low"] for c in ctrs], dtype=np.float64)
        self.cc_is_iban = np.array([c["is_iban"] for c in ctrs], dtype=np.uint8)
        self.cc_pp = np.array([c["pp"] for c in ctrs], dtype=np.float64)
        self.cc_p_h1_diff = np.array([c["p_h1_diff"] for c in ctrs], dtype=np.float64)
        self.cc_p_hl_diff = np.array([c["p_hl_diff"] for c in ctrs], dtype=np.float64)
        self.cc_locale: list[str] = [c["locale"] for c in ctrs]
        self.cc_name_en: list[str] = [c["name_en"] for c in ctrs]
        self.cc_mule_probs = self._norm(np.array([c["mule_w"] for c in ctrs], dtype=np.float64))
        self.cc_rom_o_probs = self._norm(np.array([c["rom_o_w"] for c in ctrs], dtype=np.float64))
        self.cc_o_style = np.array([c["o_style"] for c in ctrs], dtype=np.float64)

        self.bank_home_ccy_id = self.cc_home_ccy_id[self.bank_cc]
        self.bank_tz_s = self.cc_tz_s[self.bank_cc]
        self.bank_alpha_low = self.cc_alpha_low[self.bank_cc]

        # Per-country RESIDUAL TAIL beneficiary bank lists & weights (nails BENEFICIARY_BIC8 marginal!)
        self.cc_ben_tail_banks: list[np.ndarray] = []
        self.cc_ben_tail_probs: list[np.ndarray] = []
        for ci in range(self.n_cc):
            bks = np.where((self.bank_cc == ci) & (self.ben_tail_cnt > 0))[0].astype(np.int32)
            if len(bks) == 0:
                bks = np.where((self.bank_cc == ci) & (self.ben_cnt > 0))[0].astype(np.int32)
            if len(bks) == 0:
                bks = np.where(self.bank_cc == ci)[0].astype(np.int32)
            if len(bks) == 0:
                bks = np.array([0], dtype=np.int32)
                pr = np.array([1.0], dtype=np.float64)
            else:
                w = self.ben_tail_cnt[bks]
                if w.sum() <= 0:
                    w = self.ben_cnt[bks]
                pr = self._norm(w if w.sum() > 0 else np.ones(len(bks)))
            self.cc_ben_tail_banks.append(bks)
            self.cc_ben_tail_probs.append(pr)

        # 3. Non-IBAN masks
        with open(os.path.join(ref_dir, "world_masks.json"), "r", encoding="utf-8") as f:
            raw_masks: dict[str, str] = json.load(f)
        self.bank_masks: list[str] = [""] * self.n_banks
        self.bank_mask_slots: list[list[int]] = [[] for _ in range(self.n_banks)]
        self.bank_mask_scramble = np.zeros(self.n_banks, dtype=bool)
        for k_str, mask in raw_masks.items():
            bi = int(k_str)
            slots = [i for i, ch in enumerate(mask) if ch == "#"]
            safe_mask, scram = _make_safe_mask(mask, len(slots))
            self.bank_masks[bi] = safe_mask
            self.bank_mask_slots[bi] = slots
            self.bank_mask_scramble[bi] = scram

        # Customer CID country blocks & 255 unpadded leading-number banks
        with open(os.path.join(ref_dir, "sender_cid_blocks.json"), "r", encoding="utf-8") as f:
            blk = json.load(f)
        self.sender_cid_block = np.array([blk.get(c, [0, 999_999]) for c in self.cc_list], dtype=np.int64)
        self.acct_p_short = np.zeros(self.n_banks, dtype=np.float64)
        self.acct_run_max = np.zeros(self.n_banks, dtype=np.int32)
        self.acct_p_short_rows_o = np.zeros(self.n_banks, dtype=np.float64)
        self.acct_p_short_rows_b = np.zeros(self.n_banks, dtype=np.float64)
        vf_path = os.path.join(ref_dir, "acct_var_first.json")
        if os.path.exists(vf_path):
            with open(vf_path, "r", encoding="utf-8") as f:
                vf = json.load(f)
            bic_idx = {b: i for i, b in enumerate(self.bic_list)}
            for b, vals in vf.items():
                if b in bic_idx:
                    self.acct_p_short[bic_idx[b]] = float(vals[0])
                    self.acct_run_max[bic_idx[b]] = int(vals[1])
                    self.acct_p_short_rows_o[bic_idx[b]] = float(vals[2]) if len(vals) > 3 else float(vals[0])
                    self.acct_p_short_rows_b[bic_idx[b]] = float(vals[3]) if len(vals) > 3 else float(vals[0])

        # 4. Daily FX
        fx_npz = np.load(os.path.join(ref_dir, "world_fx.npz"))
        self.fx_rates = fx_npz["fx_rates"].astype(np.float64)
        self.day0_epoch = int(fx_npz["day0_epoch"])
        self.n_days = int(self.fx_rates.shape[1])

        # 5. Corridors, residual tail corridors, currency preference, & exact mirrored Beneficiary addr_cc matrix
        cor_npz = np.load(os.path.join(ref_dir, "world_corridors.npz"))
        self.w_cc_ccy = cor_npz["w_cc_ccy"].astype(np.float64)
        self.w_off = cor_npz["w_off"].astype(np.float64)
        self.cc_corr = cor_npz["cc_corr"].astype(np.float64)
        self.cc_corr_tail = cor_npz["cc_corr_tail"].astype(np.float64)
        b_mirror_raw = cor_npz["b_mirror_cc"].astype(np.float64)

        glob_tail_cc = self._norm(self.cc_corr_tail.sum(axis=0))
        self.cc_corr_tail_probs = np.empty_like(self.cc_corr_tail)
        for ci in range(self.n_cc):
            s = self.cc_corr_tail[ci].sum()
            self.cc_corr_tail_probs[ci] = self.cc_corr_tail[ci] / s if s > 0 else glob_tail_cc

        glob_mirror = self._norm(b_mirror_raw.sum(axis=0))
        self.b_mirror_probs = np.empty_like(b_mirror_raw)
        for ci in range(self.n_cc):
            s = b_mirror_raw[ci].sum()
            if s >= 10:
                self.b_mirror_probs[ci] = b_mirror_raw[ci] / s
            else:
                self.b_mirror_probs[ci] = self._norm(b_mirror_raw[ci] + 5.0 * glob_mirror)

        def _norm_mirror_mat(raw_m: np.ndarray, fb_mat: np.ndarray) -> np.ndarray:
            out_m = np.empty((self.n_cc, self.n_cc), dtype=np.float64)
            for ci in range(self.n_cc):
                s = raw_m[ci].sum()
                if s >= 20:
                    out_m[ci] = raw_m[ci] / s
                elif s > 0:
                    out_m[ci] = self._norm(raw_m[ci] + 10.0 * fb_mat[ci])
                else:
                    out_m[ci] = fb_mat[ci]
            return out_m

        self.b_mirror_probs_B = (
            _norm_mirror_mat(cor_npz["b_mirror_cc_B"].astype(np.float64), self.b_mirror_probs)
            if "b_mirror_cc_B" in cor_npz.files
            else self.b_mirror_probs
        )
        self.b_mirror_probs_C = (
            _norm_mirror_mat(cor_npz["b_mirror_cc_C"].astype(np.float64), self.b_mirror_probs)
            if "b_mirror_cc_C" in cor_npz.files
            else self.b_mirror_probs
        )

        glob_off = self.w_off.sum(axis=0)
        glob_off = self._norm(glob_off if glob_off.sum() > 0 else np.ones(self.n_ccy))
        self.w_off_probs = np.empty_like(self.w_off)
        self.cc_nonhome_rate = np.full(self.n_cc, 0.066, dtype=np.float64)
        for ci in range(self.n_cc):
            row = self.w_off[ci]
            s = row.sum()
            if s >= 20:
                self.w_off_probs[ci] = self._norm(row + 1.0 * glob_off)
            else:
                self.w_off_probs[ci] = self._norm(row + 15.0 * glob_off)
            tot_c = self.w_cc_ccy[ci].sum()
            if tot_c >= 50:
                home_c = self.w_cc_ccy[ci, self.cc_home_ccy_id[ci]]
                self.cc_nonhome_rate[ci] = float(np.clip(1.0 - home_c / tot_c, 0.012, 0.55))
        self.w_off_cdf = np.cumsum(self.w_off_probs, axis=1)
        self.w_off_cdf[:, -1] = 1.0
        self.w_off_pow = np.power(np.maximum(self.w_off_probs, 1e-9), 0.58)

        # 6. Covered pairs & edge delays
        cov_npz = np.load(os.path.join(ref_dir, "world_covered.npz"))
        cu = cov_npz["u"].astype(np.uint32)
        cv = cov_npz["v"].astype(np.uint32)
        cd = cov_npz["delay_ds"].astype(np.float32) / 10.0
        is_tx = cov_npz["is_tx_cov"].astype(np.uint8)
        all_keys = (cu << 16) | cv
        order_all = np.argsort(all_keys)
        self.cov_edge_keys = all_keys[order_all]
        self.cov_edge_delay_s = cd[order_all]
        self.tx_cov_keys = np.sort(all_keys[is_tx == 1])

        # 7. CSR Endpoint graph (ALL w>=2 + ALL Covered pairs = 96.1% of 10M traffic!)
        ep_npz = np.load(os.path.join(ref_dir, "world_ep_graph.npz"))
        self.ep_indptr = ep_npz["indptr"].astype(np.int64)
        self.ep_col = ep_npz["col_idx"].astype(np.int32)
        self.ep_w = ep_npz["weight"].astype(np.float64)
        self.ep_p_tail = ep_npz["p_tail"].astype(np.float64)
        # Fast sorted uint32 edge-key lookup so residual w=1 tail never collides onto existing w>=2 CSR edges!
        deg_csr = np.diff(self.ep_indptr)
        u_rep = np.repeat(np.arange(self.n_banks, dtype=np.uint32), deg_csr)
        self.ep_edge_keys = np.sort((u_rep << 16) | self.ep_col.astype(np.uint32))
        self.ben_tail_probs_glob = self._norm(self.ben_tail_cnt)

        # 8. Calendar, rounding, anomalies
        with open(os.path.join(ref_dir, "world_calendar_anom.json"), "r", encoding="utf-8") as f:
            self.cal_anom = json.load(f)

        # 9. Text grammar
        with open(os.path.join(ref_dir, "world_text_grammar.json"), "r", encoding="utf-8") as f:
            self.text_grammar = json.load(f)

    @staticmethod
    def _norm(arr: np.ndarray) -> np.ndarray:
        a = np.maximum(np.asarray(arr, dtype=np.float64), 0.0)
        s = a.sum()
        return a / s if s > 0 else np.full(len(a), 1.0 / max(1, len(a)), dtype=np.float64)

    def has_ep_edge(self, u: np.ndarray, v: np.ndarray) -> np.ndarray:
        keys = (u.astype(np.uint32) << 16) | v.astype(np.uint32)
        idx = np.searchsorted(self.ep_edge_keys, keys)
        idx_c = np.minimum(idx, len(self.ep_edge_keys) - 1)
        return self.ep_edge_keys[idx_c] == keys

    def lookup_tx_covered(self, u: np.ndarray, v: np.ndarray) -> np.ndarray:
        keys = (u.astype(np.uint32) << 16) | v.astype(np.uint32)
        idx = np.searchsorted(self.tx_cov_keys, keys)
        idx_c = np.minimum(idx, len(self.tx_cov_keys) - 1)
        return self.tx_cov_keys[idx_c] == keys

    def lookup_cov_edge_delay(self, u: np.ndarray, v: np.ndarray) -> np.ndarray:
        keys = (u.astype(np.uint32) << 16) | v.astype(np.uint32)
        idx = np.searchsorted(self.cov_edge_keys, keys)
        idx_c = np.minimum(idx, len(self.cov_edge_keys) - 1)
        hit = self.cov_edge_keys[idx_c] == keys
        return np.where(hit, self.cov_edge_delay_s[idx_c], 0.0).astype(np.float32)

    def format_account(self, bank_id: int, cid: int) -> str:
        """Format synthetic _FAKE_ account matching bank's IBAN or non-IBAN mask (0 original overlaps)."""
        if self.bank_is_iban[bank_id]:
            cc = self.bank_cc_str[bank_id]
            bnum = self.bank_num_str[bank_id]
            chk = cid % 97
            return f"_FAKE_{cc}{chk:02d}{bnum}{cid:014d}"
        mask = self.bank_masks[bank_id]
        slots = self.bank_mask_slots[bank_id]
        if not slots:
            return f"_FAKE_{cid:010d}"
        chars = list(mask)
        n_s = len(slots)
        val = ((cid * 2654435761) ^ 0x5A5A5) if self.bank_mask_scramble[bank_id] else cid
        digits = f"{val:0{n_s}d}"[-n_s:]
        for pos, dg in zip(slots, digits):
            chars[pos] = dg
        mx = self.acct_run_max[bank_id]
        if mx > 0 and slots[0] == 0:
            run = 0
            while run < len(mask) and mask[run] == "#":
                run += 1
            # v33: the bank's real share of accounts whose leading number is one digit shorter (p_short),
            # decided per customer; the leading number never starts with '0' (unpadded, as in real data).
            u_short = (((cid * 2246822519) ^ (cid >> 13)) & 0xFFFFF) / 1048576.0
            lead = mx - 1 if (mx > 1 and u_short < self.acct_p_short[bank_id]) else mx
            full = ["#"] * lead + list(mask[run:])
            f_slots = [i for i, ch in enumerate(full) if ch == "#"]
            dg = f"{val:0{len(f_slots)}d}"[-len(f_slots):]
            for pos, d in zip(f_slots, dg):
                full[pos] = d
            if full[0] == "0":
                full[0] = str(1 + (val // 7) % 9)
            chars = full
        return "_FAKE_" + "".join(chars)
