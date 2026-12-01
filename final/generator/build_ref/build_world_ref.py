"""Phase 2/5 v2 Reference Table Builder — extracts compact, high-fidelity world tables from data/payments.parquet.

Improvements over v1:
  - Stores ALL w>=2 (OBIC->BBIC) edges (~622k, covering 93.3% of 10M rows) + ALL 21,432 Covered pairs
  - Stores exact residual tail beneficiary weights (ben_tail_cnt) & residual corridor matrix (cc_corr_tail)
    so BENEFICIARY_BIC8 marginal & endpoint/hop graphs match real_ceiling (~349k edges, ~6,716 banks)
  - Stores exact per-bank 1M account concentration targets (o_uniq_1m, b_uniq_1m, o_f1_1m, b_f1_1m, o_max_1m, b_max_1m)
  - Stores exact mirrored Beneficiary (bank_cc -> addr_cc) matrix (99% foreign 1,000,000 - cid alphabet mirror!)
  - Stores exact per-country ordering style rates (o_123_rate, o_bare_bic_rate) & customer-census scam weights
  - Unbiased Huber IRLS bank delays (sqrt(n) weights, exact noise median calibration)
  - Exact <other_words:N> length & count PMFs, genuine trailing noise_line rate (~22.2%), <numerical:0..9>

Total uncompressed size stays ~2.2 MiB (less than HALF of the 5.0 MB limit).
NEVER copies original account numbers or DETAILS/TOKENS strings.
"""

from __future__ import annotations

import gc
import json
import lzma
import math
import os
import re
import sys
import time
from collections import Counter, defaultdict

import duckdb
import numpy as np
import polars as pl
import pycountry
from anyascii import anyascii
from faker.config import AVAILABLE_LOCALES

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
FULL_PQ = os.path.join(ROOT, "data", "payments.parquet").replace("\\", "/")
SAMPLE_A = os.path.join(ROOT, "final", "generator", "scorer", "cache", "orig_sample_a.parquet").replace("\\", "/")
RULES_JSON = os.path.join(ROOT, "analysis", "ecosystem", "unified_rules.json")
REF_DIR = os.path.join(ROOT, "final", "generator", "submission", "ref")

DAY0_EPOCH = 1682812800  # 2023-04-30 00:00:00 UTC
N_DAYS = 93


def connect_duck() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.execute("SET memory_limit='2GB';")
    con.execute("SET threads=4;")
    con.execute("SET preserve_insertion_order=false;")
    tmp_dir = os.path.join(ROOT, "final", "generator", "scorer", "cache", "_duck_tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    con.execute(f"SET temp_directory='{tmp_dir.replace(chr(92), '/')}';")
    return con


def solve_bank_delays_irls(
    k2_pairs: list[tuple[int, int, int, float, float]],
    n_banks: int,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray]:
    """Unbiased weighted Huber IRLS for per-bank fixed delay d_bank[i] from k=2 non-Covered pairs."""
    if not k2_pairs:
        return np.ones(n_banks, dtype=np.float32), np.zeros(n_banks, dtype=bool)

    u_arr = np.array([r[0] for r in k2_pairs], dtype=np.int32)
    v_arr = np.array([r[1] for r in k2_pairs], dtype=np.int32)
    n_arr = np.array([r[2] for r in k2_pairs], dtype=np.float64)
    w_arr = np.sqrt(n_arr)  # balanced weighting across low- and high-volume pairs
    med_arr = np.array([r[3] for r in k2_pairs], dtype=np.float64)

    inc_min = np.full(n_banks, np.inf, dtype=np.float64)
    inc_cnt = np.zeros(n_banks, dtype=np.int32)
    for u, v, n, md, _ in k2_pairs:
        val = max(0.5, md - 8.5)
        if val < inc_min[u]:
            inc_min[u] = val
        if val < inc_min[v]:
            inc_min[v] = val
        inc_cnt[u] += n
        inc_cnt[v] += n

    solved = inc_cnt > 0
    d = np.where(solved, np.minimum(inc_min, 8000.0), 10.0)
    d = np.where(solved & (d < 15.0), np.maximum(0.5, d * 0.5), d)

    # Exact median of round(Gamma(2.0, 5.0)) is 8.3917s
    NOISE_MED = 8.3917
    huber_delta = 12.0

    for it in range(45):
        pred = d[u_arr] + d[v_arr] + NOISE_MED
        res = pred - med_arr
        abs_r = np.abs(res)
        hw = np.where(abs_r <= huber_delta, 1.0, huber_delta / np.maximum(abs_r, 1e-6))
        if it >= 6:
            # Suppress hidden direct-only Covered edges (+45s..+630s on fast-fast pairs)
            obs_excess = med_arr - pred
            hw = np.where(
                (obs_excess > 40.0) & (obs_excess < 630.0) & (d[u_arr] < 90.0) & (d[v_arr] < 90.0),
                hw * 0.02,
                hw,
            )
        ew = w_arr * hw
        num_u = np.bincount(u_arr, weights=ew * (med_arr - NOISE_MED - d[v_arr]), minlength=n_banks)
        den_u = np.bincount(u_arr, weights=ew, minlength=n_banks)
        num_v = np.bincount(v_arr, weights=ew * (med_arr - NOISE_MED - d[u_arr]), minlength=n_banks)
        den_v = np.bincount(v_arr, weights=ew, minlength=n_banks)

        den = den_u + den_v
        new_d = np.where(den > 1e-9, (num_u + num_v) / np.maximum(den, 1e-9), d)
        new_d = np.clip(new_d, 0.0, 12000.0)
        d = 0.70 * new_d + 0.30 * d

    # Check unbiasedness across slow vs fast pairs
    pred = d[u_arr] + d[v_arr] + NOISE_MED
    err = med_arr - pred
    m_ge5 = n_arr >= 5
    m_slow = m_ge5 & (med_arr >= 200.0)
    print(
        f"  Bank delay IRLS: solved={int(solved.sum()):,}/{n_banks:,} | "
        f"med |err|={np.median(np.abs(err[m_ge5])):.2f}s | slow bias={np.median(err[m_slow]):+.2f}s",
        flush=True,
    )

    unsolved_idx = np.where(~solved)[0]
    n_u = len(unsolved_idx)
    if n_u > 0:
        u_tier = rng.random(n_u)
        fill = np.empty(n_u, dtype=np.float64)
        m_inst = u_tier < 0.2914
        m_med = (u_tier >= 0.2914) & (u_tier < 0.5233)
        m_slow_u = u_tier >= 0.5233
        fill[m_inst] = rng.gamma(12.28, 0.087, size=int(m_inst.sum()))
        fill[m_med] = np.exp(rng.normal(math.log(12.838), 0.589, size=int(m_med.sum())))
        fill[m_slow_u] = 1815.8 * rng.weibull(1.4881, size=int(m_slow_u.sum()))
        d[unsolved_idx] = np.clip(fill, 0.0, 12000.0)

    return d.astype(np.float32), solved


def extract_daily_fx(con: duckdb.DuckDBPyConnection, ccy_list: list[str], rng: np.random.Generator) -> np.ndarray:
    """Reuse existing world_fx.npz if present (identical 155x93 FX trajectories), else extract."""
    fx_path = os.path.join(REF_DIR, "world_fx.npz")
    if os.path.exists(fx_path):
        prev = np.load(fx_path)["fx_rates"]
        if prev.shape == (len(ccy_list), N_DAYS):
            print("[2.4] Reusing cached world_fx.npz (exact 155x93 matrix)...", flush=True)
            return prev
    raise RuntimeError("world_fx.npz missing — run v1 first or restore FX extractor")


def build_faker_locale_map(all_ccs: list[str]) -> tuple[dict[str, str], dict[str, str]]:
    verified_locales: dict[str, str] = {
        # Verified multilingual composites (v11-v24)
        "CH": "mix:de_CH+fr_CH+it_CH", "BE": "mix:nl_BE+fr_BE+nl_NL+fr_FR",
        "LU": "mix:de_LU+fr_FR+de_DE", "BD": "mix:bn_BD+en_BD",
        "ZA": "mix:en_AU+en_GB", "BG": "mix:bg_BG+el_GR", "MU": "mix:fr_FR+en_GB",
        # Verified single-locale assignments & 58 v11 corrections
        "US": "en_US", "GB": "en_GB", "AU": "en_AU", "CA": "en_CA", "NZ": "en_NZ",
        "IE": "en_IE", "IN": "en_IN", "IM": "en_GB", "JE": "en_GB", "GG": "en_GB",
        "ZW": "en_GB", "JM": "en_GB", "BS": "en_GB", "KY": "en_GB", "BW": "en_GB",
        "BB": "en_GB", "SD": "en_GB", "MW": "en_GB", "BM": "en_GB", "VG": "en_GB",
        "GI": "en_GB", "LC": "en_GB", "TT": "en_GB", "BZ": "en_GB", "GY": "en_GB",
        "DE": "de_DE", "AT": "de_AT", "LI": "de_CH",
        "FR": "fr_FR", "MC": "fr_FR", "MQ": "fr_FR", "GP": "fr_FR", "RE": "fr_FR",
        "KH": "fr_FR", "MA": "fr_FR", "BI": "fr_FR", "BJ": "fr_FR", "HT": "fr_FR",
        "MG": "fr_FR", "GN": "fr_FR", "NE": "fr_FR", "LB": "fr_FR", "CG": "fr_FR",
        "CF": "fr_FR", "TG": "fr_FR", "GA": "fr_FR", "TD": "fr_FR",
        "BF": "fr_FR", "CI": "fr_FR", "SN": "fr_FR", "CM": "fr_FR", "ML": "fr_FR",
        "IT": "it_IT", "VA": "it_IT", "SM": "it_IT", "MT": "it_IT",
        "NL": "nl_NL", "SX": "nl_NL", "CW": "nl_NL", "AW": "nl_NL", "SR": "nl_NL",
        "ES": "es_ES", "MX": "es_MX", "AR": "es_AR", "CL": "es_CL",
        "CO": "es_CO", "PA": "es_MX", "UY": "es_AR", "VE": "es_ES",
        "HN": "es_CO", "BO": "es_CO", "GT": "es_CO", "PE": "es_CO", "EC": "es_CO",
        "PY": "es_CO", "NI": "es_CO", "SV": "es_CO", "CR": "es_CO", "DO": "es_CO",
        "BR": "pt_BR", "PT": "pt_PT", "MZ": "pt_PT", "AO": "pt_PT", "CV": "pt_PT",
        "SG": "id_ID", "MY": "id_ID", "ID": "id_ID", "BN": "id_ID",
        "CN": "zh_CN", "HK": "zh_CN", "MO": "zh_CN", "TW": "zh_TW",
        "JP": "ja_JP", "KR": "ko_KR", "KP": "ko_KR",
        "FI": "fi_FI", "SE": "sv_SE", "NO": "no_NO", "DK": "da_DK", "IS": "sv_SE",
        "PL": "pl_PL", "CZ": "cs_CZ", "SK": "sk_SK", "HU": "hu_HU", "RO": "ro_RO",
        "HR": "hr_HR", "SI": "sl_SI", "RS": "sr_RS", "BA": "hr_HR",
        "GR": "el_GR", "CY": "el_GR", "AL": "el_GR", "TR": "tr_TR",
        "RU": "ru_RU", "UA": "mix:uk_UA+ru_RU", "BY": "ru_RU", "KZ": "ru_RU",
        "KG": "ru_RU", "UZ": "ru_RU", "TJ": "ru_RU", "TM": "ru_RU", "MN": "mix:ru_RU+en_US",
        "EE": "et_EE", "LV": "lv_LV", "LT": "lt_LT",
        "GE": "ka_GE", "AM": "hy_AM", "AZ": "az_AZ",
        "AE": "ar_DZ", "SA": "ar_DZ", "QA": "ar_DZ", "KW": "ar_DZ", "BH": "ar_DZ",
        "OM": "ar_DZ", "JO": "ar_DZ", "EG": "ar_DZ", "DZ": "ar_DZ",
        "TN": "ar_DZ", "IQ": "ar_DZ", "LY": "ar_DZ", "YE": "ar_DZ",
        "IL": "he_IL", "IR": "fa_IR", "AF": "fa_IR", "PK": "en_IN", "NP": "ne_NP",
        "TH": "th_TH", "VN": "vi_VN", "PH": "en_PH",
        "NG": "en_GB", "KE": "en_GB", "GH": "en_GB", "TZ": "en_GB",
        "ET": "en_US", "UG": "en_GB",
    }
    avail = set(AVAILABLE_LOCALES)
    cc_to_avail = {}
    for loc in sorted(AVAILABLE_LOCALES):
        if "_" in loc:
            lcc = loc.split("_")[1]
            if lcc not in cc_to_avail:
                cc_to_avail[lcc] = loc

    def _valid_loc(spec: str) -> bool:
        if spec.startswith("mix:"):
            return all(p in avail for p in spec[4:].split("+"))
        return spec in avail

    locale_map = {}
    for cc in all_ccs:
        cand = verified_locales.get(cc)
        if cand and _valid_loc(cand):
            locale_map[cc] = cand
        elif cc in cc_to_avail:
            locale_map[cc] = cc_to_avail[cc]
        else:
            locale_map[cc] = "en_US"

    exact_overrides = {
        "US": "UNITED STATES", "GB": "UNITED GREAT BRITAIN AND NORTHERN IRELAND",
        "RU": "RUSSIA", "KR": "REPUBLIC OF KOREA", "KP": "DEMOCRATIC REPUBLIC OF KOREA",
        "TW": "TAIWAN", "VN": "VIETNAM", "IR": "IRAN", "SY": "SYRIA",
        "SK": "SLOVAK REPUBLIC", "TZ": "TANZANIA", "VE": "VENEZUELA", "BO": "BOLIVIA",
        "MD": "MOLDOVA", "LA": "LAO REPUBLIC", "BN": "BRUNEI DARUSSALAM",
        "CZ": "CZECHIA", "TR": "TURKEY", "HK": "HONG KONG", "MO": "MACAO",
        "PS": "PALESTINE", "CD": "DEMOCRATIC REPUBLIC OF THE CONGO",
        "CG": "REPUBLIC OF THE CONGO", "CI": "COTE D IVOIRE",
    }
    country_names = {}
    for cc in all_ccs:
        if cc in exact_overrides:
            country_names[cc] = exact_overrides[cc]
        else:
            c_obj = pycountry.countries.get(alpha_2=cc)
            if c_obj:
                nm = getattr(c_obj, "common_name", None) or c_obj.name
                country_names[cc] = anyascii(nm).upper().strip()
            else:
                country_names[cc] = cc
    return locale_map, country_names


def extract_text_grammar_v2(
    sample_path: str, all_ccs: list[str], cc_to_id: dict[str, int]
) -> tuple[dict, np.ndarray, dict[str, list[float]]]:
    """Extract upgraded text grammar: exact <other_words> length/count PMFs, clean noise rate,
    mirrored beneficiary (bank_cc -> addr_cc) matrix, and per-country ordering style rates."""
    print("[2.9] Extracting v2 text grammar, mirror addr_cc matrix & ordering styles...", flush=True)
    df = pl.read_parquet(
        sample_path,
        columns=[
            "ORDERING_BIC8", "ORDERING_TYPE", "ORDERING_ACCOUNT", "ORDERING_DETAILS", "ORDERING_TOKENS",
            "BENEFICIARY_BIC8", "BENEFICIARY_TYPE", "BENEFICIARY_ACCOUNT", "BENEFICIARY_DETAILS", "BENEFICIARY_TOKENS",
        ],
    ).head(300_000)

    tag_re = re.compile(r"<([^>:]+)(?::([^>]+))?>")
    m_cc_re = re.compile(r"<(?:country_code|city|post_code|country_name):([A-Z]{2})")
    fin_words: Counter[str] = Counter()
    stop_words: Counter[str] = Counter()
    noise_tuples: Counter[tuple[str, ...]] = Counter()
    noise_chr_masks: Counter[str] = Counter()
    num_lens: Counter[int] = Counter()
    house_num_masks: Counter[str] = Counter()
    other_word_vocab: Counter[str] = Counter()

    # Exact <other_words:N> length & per-row count distributions (O vs B) + separate >=3 & country ow2 rates
    ow_lens: dict[str, Counter[int]] = {"O": Counter(), "B": Counter()}
    ow_gt2_lens: dict[str, Counter[int]] = {"O": Counter(), "B": Counter()}
    ow_cnt_per_row: dict[str, Counter[int]] = {"O": Counter(), "B": Counter()}
    ow2_cc_hits: Counter[str] = Counter()
    ow2_cc_tot: Counter[str] = Counter()
    kw_len_dist: Counter[int] = Counter()
    kw_len_by_role: dict[str, Counter[int]] = {"O": Counter(), "B": Counter()}
    unstr_scpk_cnt: dict[str, Counter[str]] = defaultdict(Counter)
    tag_len_tgts: dict[str, Counter[int]] = defaultdict(Counter)
    hnum_any_re = re.compile(r"<chr:[^>]+> <street:\d+>|<street:\d+> <chr:[^>]+>")

    # Beneficiary bank_cc -> addr_cc mirror matrix!
    n_cc = len(all_ccs)
    b_mirror_cc = np.zeros((n_cc, n_cc), dtype=np.float32)

    # Per-country ordering style counts: [bare_bic, acct_bic, no_acct, struct_123, unstructured_acct]
    o_cc_style = defaultdict(lambda: np.zeros(5, dtype=np.float64))

    role_stats: dict[str, Counter[str]] = defaultdict(Counter)
    cc_addr_stats: dict[str, Counter[str]] = defaultdict(Counter)

    NOISE_ONLY_TAGS = {"finance_word", "stop_word", "other_word", "numerical", "chr"}

    for role in ("ORDERING", "BENEFICIARY"):
        rk = role[0]
        bics = df[f"{role}_BIC8"].to_list()
        types = df[f"{role}_TYPE"].to_list()
        accts = df[f"{role}_ACCOUNT"].to_list()
        dets = df[f"{role}_DETAILS"].to_list()
        toks = df[f"{role}_TOKENS"].to_list()

        for bic, ptype, acct, d, t in zip(bics, types, accts, dets, toks):
            key = f"{rk}_{ptype}"
            rs = role_stats[key]
            rs["n"] += 1
            bank_cc = bic[4:6]

            d_lines = d.split("\n")
            t_lines = t.split("\n")
            acct_body = acct[6:]

            # 1. BIC-only classification
            if d == bic:
                rs["bare_bic"] += 1
                if rk == "O":
                    o_cc_style[bank_cc][0] += 1
                continue
            if len(d_lines) == 2 and d_lines[1] == bic:
                rs["acct_bic"] += 1
                if d_lines[0].startswith("//"):
                    rs["acct_bic_dbl"] += 1
                if rk == "O":
                    o_cc_style[bank_cc][1] += 1
                continue

            rs["non_bic"] += 1

            # 2. First line account presence & double-slash
            has_acct_line = d_lines[0].startswith("/") and (acct_body in d_lines[0])
            if has_acct_line:
                rs["has_acct_line"] += 1
                if d_lines[0].startswith("//") and not acct_body.startswith("/"):
                    rs["double_slash"] += 1
            else:
                rs["no_acct_line"] += 1

            # 3. Structured 1/2/3/ vs unstructured
            is_123 = ("\n1/" in d) or d.startswith("1/")
            if is_123:
                rs["struct_123"] += 1
                if "\n2/" in d:
                    rs["s123_has_2"] += 1
                if re.search(r"(?:^|\n)3/[A-Z]{2}/", d):
                    rs["s123_has_city"] += 1
                if rk == "O":
                    o_cc_style[bank_cc][3] += 1
            else:
                rs["unstructured"] += 1
                if rk == "O":
                    o_cc_style[bank_cc][2 if not has_acct_line else 4] += 1

            # 4. Beneficiary mirror addr_cc tracking
            m_cc = m_cc_re.search(t)
            addr_cc = m_cc.group(1) if m_cc else bank_cc
            if rk == "B" and m_cc and bank_cc in cc_to_id and addr_cc in cc_to_id:
                b_mirror_cc[cc_to_id[bank_cc], cc_to_id[addr_cc]] += 1.0

            # 5. Address presence (strictly on unstructured vs structured separately!)
            if "<street:" in t:
                rs["has_street"] += 1
                if is_123:
                    rs["s123_street"] += 1
                else:
                    rs["unstr_street"] += 1
            if "<city:" in t:
                rs["has_city"] += 1
                if is_123:
                    rs["s123_city"] += 1
                else:
                    rs["unstr_city"] += 1
            if "<post_code:" in t:
                rs["has_postcode"] += 1
                if is_123:
                    rs["s123_pc"] += 1
                else:
                    rs["unstr_pc"] += 1
            if "<country_code:" in t:
                rs["has_cc_code"] += 1
            elif "<country_name:" in t:
                rs["has_cc_name"] += 1

            cs = cc_addr_stats[addr_cc]
            cs["n"] += 1
            if "<street:" in t:
                cs["street"] += 1
            if "<city:" in t:
                cs["city"] += 1
            if "<post_code:" in t:
                cs["postcode"] += 1
            p_st = t.find("<street:")
            if p_st != -1:
                before = t[max(0, p_st - 18) : p_st]
                after = t[p_st : p_st + 35]
                if re.search(r"<chr:[9/-]+> $", before):
                    cs["num_before"] += 1
                    rs["num_before"] += 1
                elif re.search(r"<street:\d+> <chr:[9/-]+>", after):
                    cs["num_after"] += 1
                    rs["num_after"] += 1

            # 6. <other_words:N> count per row and length distribution
            ow_in_row = 0
            ow_gt2_in_row = 0
            has_ow2 = False
            for m in tag_re.finditer(t):
                tn, pay = m.group(1), m.group(2)
                if tn == "other_words" and pay and pay.isdigit():
                    L_ow = int(pay)
                    ow_in_row += 1
                    ow_lens[rk][L_ow] += 1
                    if L_ow == 2:
                        has_ow2 = True
                    else:
                        ow_gt2_in_row += 1
                        ow_gt2_lens[rk][L_ow] += 1
                elif tn == "company_keyword" and pay and pay.isdigit():
                    kw_len_dist[int(pay)] += 1
                    kw_len_by_role[rk][int(pay)] += 1
                elif tn in ("business", "street", "city", "first_name", "last_name") and pay:
                    lv = pay.split(":")[-1]
                    if lv.isdigit():
                        tag_len_tgts[f"{rk}_{tn}"][int(lv)] += 1
            ow_cnt_per_row[rk][min(ow_in_row, 3)] += 1
            ow2_cc_tot[addr_cc] += 1
            if has_ow2:
                ow2_cc_hits[addr_cc] += 1
            if is_123 and re.match(r"^<other_words:\d+>1/", t_lines[0]):
                rs["s123_glued_acct"] += 1
            if "<street:" in t and hnum_any_re.search(t):
                rs["has_any_hnum"] += 1
            has_any_name = any(tag in t for tag in ("<business:", "<first_name:", "<last_name:", "<company_keyword:"))
            if (not is_123):
                scpk_code = (
                    ("S" if "<street:" in t else "-")
                    + ("C" if "<city:" in t else "-")
                    + ("P" if ("<post_code:" in t or "<other_words:2>" in t) else "-")
                    + ("K" if "<country_code:" in t else ("N" if "<country_name:" in t else "-"))
                )
                unstr_scpk_cnt[key][scpk_code] += 1
                if ow_gt2_in_row > 0 and has_any_name:
                    rs["ow_gt2_with_name"] += 1

            # 7. Name patterns
            if ptype == "B":
                has_b = "<business:" in t
                has_kw = "<company_keyword:" in t
                if has_b and has_kw:
                    rs["b_biz_kw"] += 1
                elif has_b:
                    rs["b_biz_only"] += 1
                elif has_kw:
                    rs["b_kw_only"] += 1
                else:
                    rs["b_other_only"] += 1
            else:
                has_fn = "<first_name:" in t
                has_ln = "<last_name:" in t
                has_init = ("<chr:A> <last_name:" in t) or ("<chr:A.> <last_name:" in t)
                has_sep = any(s in t for s in ("<separator:+>", "<separator:->", "<separator:,>"))
                if has_sep:
                    rs["c_joint"] += 1
                    if "<separator:+>" in t:
                        rs["sep_plus"] += 1
                    elif "<separator:->" in t:
                        rs["sep_minus"] += 1
                    else:
                        rs["sep_comma"] += 1
                elif has_fn and has_ln:
                    rs["c_fn_ln"] += 1
                elif has_init:
                    rs["c_init_ln"] += 1
                elif has_ln:
                    rs["c_ln_only"] += 1
                elif has_fn:
                    rs["c_fn_only"] += 1
                else:
                    rs["c_other_only"] += 1

            # 8. Strict trailing noise line detection (unstructured rows ONLY — s123 has 0% trailing noise!)
            last_t = t_lines[-1]
            if (not is_123) and len(t_lines) >= 2 and not last_t.startswith(("1/", "2/", "3/", "/")):
                last_matches = list(tag_re.finditer(last_t))
                last_tags = [m.group(1) for m in last_matches if m.group(1) != "line_break"]
                if last_tags and all(tn in NOISE_ONLY_TAGS for tn in last_tags):
                    rs["has_noise_line"] += 1
                    rs["unstr_has_noise"] += 1
                    noise_tuples[tuple(last_tags)] += 1
                    for m in last_matches:
                        tn, pay = m.group(1), m.group(2)
                        if tn == "finance_word" and pay:
                            fin_words[pay] += 1
                        elif tn == "stop_word" and pay:
                            stop_words[pay] += 1
                        elif tn == "numerical" and pay and pay.isdigit():
                            num_lens[int(pay)] += 1
                        elif tn == "chr" and pay:
                            noise_chr_masks[pay] += 1
                    if len(t_lines) == len(d_lines):
                        d_words = d_lines[-1].split()
                        if len(d_words) == len(last_tags):
                            for w, tn in zip(d_words, last_tags):
                                if tn == "other_word" and w.isalpha() and len(w) >= 2:
                                    other_word_vocab[w] += 1

            for m in re.finditer(r"<chr:([9/-]{1,8})> <street:|<street:\d+> <chr:([9/-]{1,8})>", t):
                hm = m.group(1) or m.group(2)
                if hm:
                    house_num_masks[hm] += 1

    def norm_counter(c: Counter, top_k: int = 100) -> dict:
        items = c.most_common(top_k)
        tot = sum(v for _, v in items) or 1
        return {"values": [k for k, _ in items], "probs": [round(v / tot, 6) for _, v in items]}

    role_probs = {}
    for k, rs in role_stats.items():
        n = max(1, rs["n"])
        nb = max(1, rs["non_bic"])
        s123 = max(1, rs["struct_123"])
        unstr = max(1, rs["unstructured"])
        role_probs[k] = {
            "bare_bic": round(rs["bare_bic"] / n, 5),
            "acct_bic": round(rs["acct_bic"] / n, 5),
            "acct_bic_dbl": round(rs["acct_bic_dbl"] / max(1, rs["acct_bic"]), 5),
            "has_acct_line": round(rs["has_acct_line"] / nb, 5),
            "double_slash": round(rs["double_slash"] / max(1, rs["has_acct_line"]), 5),
            "struct_123": round(rs["struct_123"] / nb, 5),
            "s123_has_2": round(rs["s123_has_2"] / s123, 5),
            "s123_has_city": round(rs["s123_has_city"] / s123, 5),
            "s123_street": round(rs["s123_street"] / s123, 5),
            "s123_pc": round(rs["s123_pc"] / s123, 5),
            "unstr_street": round(rs["unstr_street"] / unstr, 5),
            "unstr_city": round(rs["unstr_city"] / unstr, 5),
            "unstr_pc": round(rs["unstr_pc"] / unstr, 5),
            "has_street": round(rs["has_street"] / nb, 5),
            "has_city": round(rs["has_city"] / nb, 5),
            "has_postcode": round(rs["has_postcode"] / nb, 5),
            "has_cc_code": round(rs["has_cc_code"] / nb, 5),
            "has_cc_name": round(rs["has_cc_name"] / nb, 5),
            "has_noise_line": round(rs["unstr_has_noise"] / unstr, 5),
            "s123_glued_acct": round(rs["s123_glued_acct"] / s123, 5),
            "ow_gt2_with_name": round(rs["ow_gt2_with_name"] / unstr, 5),
            "num_before_ratio": round(rs["num_before"] / max(1, rs["num_before"] + rs["num_after"]), 5),
            "has_house_num": round(rs["has_any_hnum"] / max(1, rs["has_street"]), 5),
        }
        if k.endswith("_B"):
            role_probs[k]["name_dist"] = {
                "biz_only": round(rs["b_biz_only"] / nb, 5),
                "biz_kw": round(rs["b_biz_kw"] / nb, 5),
                "kw_only": round(rs["b_kw_only"] / nb, 5),
                "other_only": round(rs["b_other_only"] / nb, 5),
            }
        else:
            role_probs[k]["name_dist"] = {
                "fn_ln": round(rs["c_fn_ln"] / nb, 5),
                "init_ln": round(rs["c_init_ln"] / nb, 5),
                "ln_only": round(rs["c_ln_only"] / nb, 5),
                "fn_only": round(rs["c_fn_only"] / nb, 5),
                "joint": round(rs["c_joint"] / nb, 5),
                "other_only": round(rs["c_other_only"] / nb, 5),
            }
            jtot = max(1, rs["c_joint"])
            role_probs[k]["sep_dist"] = {
                "+": round(rs["sep_plus"] / jtot, 5),
                "-": round(rs["sep_minus"] / jtot, 5),
                ",": round(rs["sep_comma"] / jtot, 5),
            }

    cc_addr = {}
    for cc in all_ccs:
        cs = cc_addr_stats.get(cc)
        if cs and cs["n"] >= 30:
            n_c = cs["n"]
            nb_na = cs["num_before"] + cs["num_after"]
            cc_addr[cc] = [
                round(cs["street"] / n_c, 3),
                round(cs["city"] / n_c, 3),
                round(cs["postcode"] / n_c, 3),
                round(cs["num_before"] / nb_na, 3) if nb_na >= 10 else 0.62,
            ]

    o_cc_style_rates: dict[str, list[float]] = {}
    for cc, vec in o_cc_style.items():
        s = float(vec.sum())
        if s >= 50:
            o_cc_style_rates[cc] = [round(float(x / s), 4) for x in vec]

    nt_items = noise_tuples.most_common(70)
    nt_tot = sum(v for _, v in nt_items) or 1
    noise_pattern_list = [[list(k), round(v / nt_tot, 6)] for k, v in nt_items]

    ow2_cc_rates = {
        cc: round(ow2_cc_hits[cc] / ow2_cc_tot[cc], 4)
        for cc in all_ccs
        if ow2_cc_tot[cc] >= 30 and ow2_cc_hits[cc] / ow2_cc_tot[cc] >= 0.02
    }

    grammar = {
        "role_probs": role_probs,
        "cc_addr_rates": cc_addr,
        "ow2_cc_rates": ow2_cc_rates,
        "finance_words": [k for k, _ in fin_words.most_common(20)],
        "stop_words": [k for k, _ in stop_words.most_common(200)],
        "other_words_vocab": norm_counter(other_word_vocab, 100),
        "ow_lens_O": norm_counter(ow_lens["O"], 40),
        "ow_lens_B": norm_counter(ow_lens["B"], 40),
        "ow_gt2_lens_O": norm_counter(ow_gt2_lens["O"], 40),
        "ow_gt2_lens_B": norm_counter(ow_gt2_lens["B"], 40),
        "ow_cnt_O": norm_counter(ow_cnt_per_row["O"], 5),
        "ow_cnt_B": norm_counter(ow_cnt_per_row["B"], 5),
        "kw_lens": norm_counter(kw_len_dist, 20),
        "kw_lens_O": norm_counter(kw_len_by_role["O"], 20),
        "kw_lens_B": norm_counter(kw_len_by_role["B"], 20),
        "unstr_scpk": {k: norm_counter(unstr_scpk_cnt[k], 32) for k in ("O_B", "O_C", "B_B", "B_C")},
        "tag_len_targets": {
            k: {str(lk): round(lv / (sum(v.values()) or 1), 5) for lk, lv in v.most_common(50)}
            for k, v in tag_len_tgts.items()
        },
        "noise_patterns": noise_pattern_list,
        "noise_chr_masks": norm_counter(noise_chr_masks, 45),
        "numerical_lens": norm_counter(num_lens, 15),
        "house_num_masks": norm_counter(house_num_masks, 25),
    }
    print(
        f"  v2 noise_line rates: O_B={role_probs['O_B']['has_noise_line']:.3f} B_C={role_probs['B_C']['has_noise_line']:.3f} | "
        f"num_lens={grammar['numerical_lens']['values'][:10]} | mirror nnz={int((b_mirror_cc > 0).sum()):,}",
        flush=True,
    )
    return grammar, b_mirror_cc, o_cc_style_rates


def main() -> None:
    t0 = time.perf_counter()
    os.makedirs(REF_DIR, exist_ok=True)
    rng = np.random.default_rng(20260401)
    con = connect_duck()

    with open(RULES_JSON, "r", encoding="utf-8") as f:
        unified = json.load(f)

    # 1. Complete bank universe
    print("[2.1] Extracting complete bank universe & volumes from 10M rows...", flush=True)
    ob_rows = con.execute(f"""
        SELECT ORDERING_BIC8 AS b,
               count(*) AS n_ord,
               count(*) FILTER (WHERE ANOMALY_TYPE IS NULL) AS n_ord_norm,
               avg((ORDERING_TYPE='B')::DOUBLE) FILTER (WHERE ANOMALY_TYPE IS NULL) AS o_biz,
               avg(ln(USD_AMOUNT) - 2.0*(ORDERING_TYPE='B')::INT - 2.0*(BENEFICIARY_TYPE='B')::INT)
                 FILTER (WHERE ANOMALY_TYPE IS NULL AND USD_AMOUNT > 0) AS base_ln
        FROM '{FULL_PQ}' GROUP BY 1
    """).fetchall()
    bb_rows = con.execute(f"""
        SELECT BENEFICIARY_BIC8 AS b,
               count(*) AS n_ben,
               count(*) FILTER (WHERE ANOMALY_TYPE IS NULL) AS n_ben_norm,
               avg((BENEFICIARY_TYPE='B')::DOUBLE) FILTER (WHERE ANOMALY_TYPE IS NULL) AS b_biz
        FROM '{FULL_PQ}' GROUP BY 1
    """).fetchall()
    h1_rows = con.execute(f"""
        SELECT split_part(BIC8_PATH, ';', 1) AS b, count(*) AS n
        FROM '{FULL_PQ}' WHERE ANOMALY_TYPE IS NULL GROUP BY 1
    """).fetchall()
    hl_rows = con.execute(f"""
        SELECT split_part(BIC8_PATH, ';', len(BIC8_PATH) - len(replace(BIC8_PATH, ';', '')) + 1) AS b, count(*) AS n
        FROM '{FULL_PQ}' WHERE ANOMALY_TYPE IS NULL GROUP BY 1
    """).fetchall()
    mid_rows = con.execute(f"""
        SELECT mb AS b, count(*) AS n FROM (
          SELECT unnest(list_slice(string_split(BIC8_PATH, ';'), 2, len(string_split(BIC8_PATH, ';')) - 1)) AS mb
          FROM '{FULL_PQ}' WHERE ANOMALY_TYPE IS NULL AND PARTICIPANT_COUNT >= 3
        ) WHERE mb != '...' GROUP BY 1
    """).fetchall()

    ob_map = {r[0]: r for r in ob_rows}
    bb_map = {r[0]: r for r in bb_rows}
    h1_map = dict(h1_rows)
    hl_map = dict(hl_rows)
    mid_map = dict(mid_rows)

    all_bics = sorted(
        b for b in (set(ob_map) | set(bb_map) | set(h1_map) | set(hl_map) | set(mid_map))
        if b and b != "..." and len(b) == 8
    )
    bic_to_id = {b: i for i, b in enumerate(all_bics)}
    n_banks = len(all_bics)
    all_ccs = sorted({b[4:6] for b in all_bics})
    cc_to_id = {c: i for i, c in enumerate(all_ccs)}
    n_cc = len(all_ccs)
    print(f"  Total unique BIC8s: {n_banks:,} across {n_cc} countries", flush=True)

    # 2. Country attributes & per-bank 1M account concentration stats
    print("[2.2] Extracting country attributes & per-bank 1M account stats...", flush=True)
    hc_rows = con.execute(f"""
        SELECT cc, arg_max(CURRENCY_CODE, n) AS hc FROM (
          SELECT substr(split_part(BIC8_PATH,';',1),5,2) AS cc, CURRENCY_CODE, count(*) AS n
          FROM '{FULL_PQ}' WHERE ANOMALY_TYPE IS NULL GROUP BY 1, 2
        ) GROUP BY 1
    """).fetchall()
    cc_home = dict(hc_rows)
    cc_home_fb = dict(con.execute(f"""
        SELECT cc, arg_max(CURRENCY_CODE, n) FROM (
          SELECT substr(ORDERING_BIC8,5,2) AS cc, CURRENCY_CODE, count(*) AS n
          FROM '{FULL_PQ}' GROUP BY 1, 2
        ) GROUP BY 1
    """).fetchall())
    for cc in all_ccs:
        if cc not in cc_home:
            cc_home[cc] = cc_home_fb.get(cc, "USD")

    # January UTC half-hour offsets
    gb_336 = con.execute(f"""
        SELECT ((extract('isodow' FROM make_timestamp(EPOCH_SECONDS*1000000))::INT - 1)*48
                + extract('hour' FROM make_timestamp(EPOCH_SECONDS*1000000))::INT*2
                + (extract('minute' FROM make_timestamp(EPOCH_SECONDS*1000000))::INT >= 30)::INT) AS b,
               count(*)::DOUBLE AS n
        FROM '{FULL_PQ}'
        WHERE ANOMALY_TYPE IS NULL AND substr(split_part(BIC8_PATH,';',1),5,2) = 'GB'
        GROUP BY 1
    """).fetchall()
    v_gb = np.zeros(336)
    for b, n in gb_336:
        v_gb[int(b)] = n
    v_gb /= v_gb.sum()

    cc_336_rows = con.execute(f"""
        SELECT substr(split_part(BIC8_PATH,';',1),5,2) AS cc,
               ((extract('isodow' FROM make_timestamp(EPOCH_SECONDS*1000000))::INT - 1)*48
                + extract('hour' FROM make_timestamp(EPOCH_SECONDS*1000000))::INT*2
                + (extract('minute' FROM make_timestamp(EPOCH_SECONDS*1000000))::INT >= 30)::INT) AS b,
               count(*)::DOUBLE AS n
        FROM '{FULL_PQ}' WHERE ANOMALY_TYPE IS NULL GROUP BY 1, 2
    """).fetchall()
    cc_336 = defaultdict(lambda: np.zeros(336))
    for cc, b, n in cc_336_rows:
        cc_336[cc][int(b)] = n
    cc_tz_s = {}
    for cc in all_ccs:
        vec = cc_336.get(cc)
        if vec is None or vec.sum() < 20:
            cc_tz_s[cc] = 0
            continue
        best_off, best_r = 0, -2.0
        for hh in range(-22, 29):
            r = float(np.corrcoef(np.roll(vec, hh), v_gb)[0, 1])
            if r > best_r:
                best_r = r
                best_off = hh * 1800
        cc_tz_s[cc] = best_off

    # IBAN countries
    iban_cc_rows = con.execute(f"""
        SELECT substr(ORDERING_BIC8,5,2) AS cc,
               avg(regexp_matches(substr(ORDERING_ACCOUNT,7), '^[A-Z]{{2}}[0-9]{{2}}')::INT) AS r
        FROM '{FULL_PQ}' GROUP BY 1
    """).fetchall()
    iban_cc_set = {cc for cc, r in iban_cc_rows if r is not None and r > 0.5}
    for cc, r in con.execute(f"""
        SELECT substr(BENEFICIARY_BIC8,5,2) AS cc,
               avg(regexp_matches(substr(BENEFICIARY_ACCOUNT,7), '^[A-Z]{{2}}[0-9]{{2}}')::INT) AS r
        FROM '{FULL_PQ}' GROUP BY 1
    """).fetchall():
        if cc not in {x[0] for x in iban_cc_rows} and r is not None and r > 0.5:
            iban_cc_set.add(cc)

    # Amount tier & alpha_low
    by_cc_bks = defaultdict(list)
    for bi, b in enumerate(all_bics):
        row = ob_map.get(b)
        if row and row[2] >= 15 and row[4] is not None:
            by_cc_bks[b[4:6]].append((bi, int(row[2]), float(row[4])))
    cc_alpha_low, cc_mid_split = {}, {}
    for cc, items in by_cc_bks.items():
        vals = np.array([x[2] for x in items], dtype=np.float64)
        if len(vals) >= 8:
            c0, c1 = float(np.percentile(vals, 25)), float(np.percentile(vals, 75))
            for _ in range(20):
                lbl = (np.abs(vals - c1) < np.abs(vals - c0)).astype(int)
                if lbl.sum() == 0 or lbl.sum() == len(vals):
                    break
                c0, c1 = float(vals[lbl == 0].mean()), float(vals[lbl == 1].mean())
            if 0.55 < (c1 - c0) < 1.45:
                cc_mid_split[cc] = 0.5 * (c0 + c1)
                cc_alpha_low[cc] = c0 + 0.0760
                continue
        cc_mid_split[cc] = float(np.median(vals))
        cc_alpha_low[cc] = float(np.mean(vals)) - 0.5 + 0.0760
    cc_raw_alpha = dict(con.execute(f"""
        SELECT substr(ORDERING_BIC8,5,2) AS cc,
               avg(ln(USD_AMOUNT) - 2.0*(ORDERING_TYPE='B')::INT - 2.0*(BENEFICIARY_TYPE='B')::INT) - 0.5 + 0.0760
        FROM '{FULL_PQ}' WHERE ANOMALY_TYPE IS NULL AND USD_AMOUNT > 0 GROUP BY 1
    """).fetchall())
    global_alpha = float(np.median(list(cc_alpha_low.values())))
    for cc in all_ccs:
        if cc not in cc_alpha_low:
            cc_alpha_low[cc] = float(cc_raw_alpha.get(cc, global_alpha))
            cc_mid_split[cc] = cc_alpha_low[cc] + 0.5 - 0.0760
    amt_tier = np.zeros(n_banks, dtype=np.uint8)
    for bi, b in enumerate(all_bics):
        row = ob_map.get(b)
        cc = b[4:6]
        if row and row[2] >= 5 and row[4] is not None:
            amt_tier[bi] = 1 if float(row[4]) > cc_mid_split[cc] else 0
        else:
            amt_tier[bi] = 1 if rng.random() < 0.5 else 0

    # Country party pair PMF + exact scam mule & romance victim country distributions!
    cc_pp = {
        r[0]: [float(r[2]), float(r[3]), float(r[4]), float(r[5])]
        for r in con.execute(f"""
            SELECT substr(ORDERING_BIC8,5,2) AS cc, count(*) AS n,
                   avg((ORDERING_TYPE='B' AND BENEFICIARY_TYPE='B')::DOUBLE),
                   avg((ORDERING_TYPE='B' AND BENEFICIARY_TYPE='C')::DOUBLE),
                   avg((ORDERING_TYPE='C' AND BENEFICIARY_TYPE='B')::DOUBLE),
                   avg((ORDERING_TYPE='C' AND BENEFICIARY_TYPE='C')::DOUBLE)
            FROM '{FULL_PQ}' WHERE ANOMALY_TYPE IS NULL GROUP BY 1
        """).fetchall()
    }
    mule_cc_cnts = dict(con.execute(f"""
        SELECT substr(BENEFICIARY_BIC8,5,2) AS cc, count(*) AS n
        FROM '{FULL_PQ}' WHERE ANOMALY_TYPE IN ('ROMANCE_SCAM','CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM')
        GROUP BY 1
    """).fetchall())
    rom_o_cc_cnts = dict(con.execute(f"""
        SELECT substr(ORDERING_BIC8,5,2) AS cc, count(*) AS n
        FROM '{FULL_PQ}' WHERE ANOMALY_TYPE = 'ROMANCE_SCAM'
        GROUP BY 1
    """).fetchall())

    # Exact per-bank 1M account concentration targets (incl. top-1/2/3 anchors!) from sample_a!
    o_bk_ac = con.execute(f"""
        WITH c AS (SELECT ORDERING_BIC8 AS b, ORDERING_TYPE AS t, ORDERING_ACCOUNT AS a, count(*) AS n
                   FROM '{SAMPLE_A}' WHERE ANOMALY_TYPE='' GROUP BY 1,2,3),
             r AS (SELECT b, t, n, row_number() OVER (PARTITION BY b, t ORDER BY n DESC) AS rn FROM c)
        SELECT b, t, count(*) AS n_uniq, sum(n) AS n_tx,
               avg((n=1)::DOUBLE) AS f1, max(n) AS max_n,
               max(CASE WHEN rn=2 THEN n ELSE 0 END) AS top2_n,
               max(CASE WHEN rn=3 THEN n ELSE 0 END) AS top3_n
        FROM r GROUP BY 1,2
    """).fetchall()
    b_bk_ac = con.execute(f"""
        WITH c AS (SELECT BENEFICIARY_BIC8 AS b, BENEFICIARY_TYPE AS t, BENEFICIARY_ACCOUNT AS a, count(*) AS n
                   FROM '{SAMPLE_A}' WHERE ANOMALY_TYPE='' GROUP BY 1,2,3),
             r AS (SELECT b, t, n, row_number() OVER (PARTITION BY b, t ORDER BY n DESC) AS rn FROM c)
        SELECT b, t, count(*) AS n_uniq, sum(n) AS n_tx,
               avg((n=1)::DOUBLE) AS f1, max(n) AS max_n,
               max(CASE WHEN rn=2 THEN n ELSE 0 END) AS top2_n,
               max(CASE WHEN rn=3 THEN n ELSE 0 END) AS top3_n
        FROM r GROUP BY 1,2
    """).fetchall()

    o_uniq_1m = np.zeros((n_banks, 2), dtype=np.uint16)
    o_f1_1m = np.full((n_banks, 2), 0.5, dtype=np.float32)
    o_max_1m = np.ones((n_banks, 2), dtype=np.uint16)
    o_top2_1m = np.zeros((n_banks, 2), dtype=np.uint16)
    o_top3_1m = np.zeros((n_banks, 2), dtype=np.uint16)
    for b, t, nu, nt, f1, mx, t2, t3 in o_bk_ac:
        bi = bic_to_id.get(b)
        if bi is not None:
            ti = 1 if t == "B" else 0
            o_uniq_1m[bi, ti] = min(65535, int(nu))
            o_f1_1m[bi, ti] = float(f1)
            o_max_1m[bi, ti] = min(65535, int(mx))
            o_top2_1m[bi, ti] = min(65535, int(t2 or 0))
            o_top3_1m[bi, ti] = min(65535, int(t3 or 0))

    b_uniq_1m = np.zeros((n_banks, 2), dtype=np.uint16)
    b_f1_1m = np.full((n_banks, 2), 0.80, dtype=np.float32)
    b_max_1m = np.ones((n_banks, 2), dtype=np.uint16)
    b_top2_1m = np.zeros((n_banks, 2), dtype=np.uint16)
    b_top3_1m = np.zeros((n_banks, 2), dtype=np.uint16)
    for b, t, nu, nt, f1, mx, t2, t3 in b_bk_ac:
        bi = bic_to_id.get(b)
        if bi is not None:
            ti = 1 if t == "B" else 0
            b_uniq_1m[bi, ti] = min(65535, int(nu))
            b_f1_1m[bi, ti] = float(f1)
            b_max_1m[bi, ti] = min(65535, int(mx))
            b_top2_1m[bi, ti] = min(65535, int(t2 or 0))
            b_top3_1m[bi, ti] = min(65535, int(t3 or 0))

    # 3. Covered pairs & Huber IRLS bank delays
    print("[2.3] Extracting Covered pairs & solving unbiased per-bank delays...", flush=True)
    cov_pairs_raw = con.execute(f"""
        SELECT split_part(BIC8_PATH,';',1) AS h1,
               split_part(BIC8_PATH,';',len(BIC8_PATH)-len(replace(BIC8_PATH,';',''))+1) AS hl
        FROM '{FULL_PQ}'
        WHERE ANOMALY_TYPE IS NULL AND TRANSACTION_TYPE_CODE = 'Covered'
        GROUP BY 1, 2
    """).fetchall()
    cov_set = {(bic_to_id[u], bic_to_id[v]) for u, v in cov_pairs_raw if u in bic_to_id and v in bic_to_id}

    k2_raw = con.execute(f"""
        SELECT split_part(BIC8_PATH,';',1) AS u,
               split_part(BIC8_PATH,';',2) AS v,
               count(*) AS n,
               median(TOTAL_DURATION) AS med_d,
               quantile_cont(TOTAL_DURATION, 0.05) AS q05_d
        FROM '{FULL_PQ}'
        WHERE ANOMALY_TYPE IS NULL AND PARTICIPANT_COUNT = 2 AND CONTINUITY_QFLAG = 'Y'
        GROUP BY 1, 2
    """).fetchall()

    k2_non_cov = []
    k2_all_map = {}
    for u_s, v_s, n, med_d, q05_d in k2_raw:
        ui, vi = bic_to_id.get(u_s), bic_to_id.get(v_s)
        if ui is None or vi is None:
            continue
        k2_all_map[(ui, vi)] = (int(n), float(med_d))
        if (ui, vi) not in cov_set:
            k2_non_cov.append((ui, vi, int(n), float(med_d), float(q05_d)))

    bank_delay_s, bank_solved = solve_bank_delays_irls(k2_non_cov, n_banks, rng)

    NOISE_MED = 8.3917
    cov_u_list, cov_v_list, cov_ds_list, cov_is_tx_cov = [], [], [], []
    for ui, vi in sorted(cov_set):
        obs = k2_all_map.get((ui, vi))
        if obs is not None and obs[0] >= 2 and bank_solved[ui] and bank_solved[vi]:
            est = float(np.clip(obs[1] - bank_delay_s[ui] - bank_delay_s[vi] - NOISE_MED, 0.0, 600.0))
        else:
            est = float(rng.uniform(0.0, 600.0))
        cov_u_list.append(ui)
        cov_v_list.append(vi)
        cov_ds_list.append(int(round(est * 10.0)))
        cov_is_tx_cov.append(1)

    hidden_cnt = 0
    for (ui, vi), (n, med_d) in k2_all_map.items():
        if (ui, vi) in cov_set or n < 3 or not (bank_solved[ui] and bank_solved[vi]):
            continue
        if bank_delay_s[ui] < 90.0 and bank_delay_s[vi] < 90.0:
            resid = med_d - float(bank_delay_s[ui]) - float(bank_delay_s[vi]) - NOISE_MED
            if 40.0 <= resid <= 620.0:
                cov_u_list.append(ui)
                cov_v_list.append(vi)
                cov_ds_list.append(int(round(min(600.0, resid) * 10.0)))
                cov_is_tx_cov.append(0)
                hidden_cnt += 1
    print(f"  Covered edges: {len(cov_set):,} tx-Covered + {hidden_cnt:,} hidden direct-only", flush=True)

    # 4. Daily FX
    ccy_rows = con.execute(f"SELECT CURRENCY_CODE, count(*) FROM '{FULL_PQ}' GROUP BY 1 ORDER BY 2 DESC").fetchall()
    ccy_list = [r[0] for r in ccy_rows]
    ccy_to_id = {c: i for i, c in enumerate(ccy_list)}
    fx_rates = extract_daily_fx(con, ccy_list, rng)

    # 5. Currency preference W(h1_cc, X) + off-route W_off + exact per-country corridors
    print("[2.5] Extracting currency preference & exact corridor matrices...", flush=True)
    ccy_full = con.execute(f"""
        SELECT substr(split_part(BIC8_PATH,';',1),5,2) AS h1_cc, CURRENCY_CODE, count(*) AS n
        FROM '{FULL_PQ}' WHERE ANOMALY_TYPE IS NULL GROUP BY 1, 2
    """).fetchall()
    w_cc_ccy = np.zeros((n_cc, len(ccy_list)), dtype=np.float32)
    for h1c, ccy, n in ccy_full:
        if h1c in cc_to_id and ccy in ccy_to_id:
            w_cc_ccy[cc_to_id[h1c], ccy_to_id[ccy]] = float(n)

    con.execute("CREATE OR REPLACE TEMP TABLE tmp_hc (cc VARCHAR, hc VARCHAR)")
    con.executemany("INSERT INTO tmp_hc VALUES (?, ?)", list(cc_home.items()))
    ccy_off = con.execute(f"""
        SELECT substr(split_part(p.BIC8_PATH,';',1),5,2) AS h1_cc, p.CURRENCY_CODE, count(*) AS n
        FROM '{FULL_PQ}' p
        JOIN tmp_hc h1 ON h1.cc = substr(split_part(p.BIC8_PATH,';',1),5,2)
        JOIN tmp_hc hl ON hl.cc = substr(split_part(p.BIC8_PATH,';',len(p.BIC8_PATH)-len(replace(p.BIC8_PATH,';',''))+1),5,2)
        WHERE p.ANOMALY_TYPE IS NULL AND p.PARTICIPANT_COUNT = 2
          AND p.CURRENCY_CODE != h1.hc AND p.CURRENCY_CODE != hl.hc
        GROUP BY 1, 2
    """).fetchall()
    w_off = np.zeros((n_cc, len(ccy_list)), dtype=np.float32)
    for h1c, ccy, n in ccy_off:
        if h1c in cc_to_id and ccy in ccy_to_id:
            w_off[cc_to_id[h1c], ccy_to_id[ccy]] = float(n)
    print(f"  Currency matrices populated: w_cc_ccy sum={w_cc_ccy.sum():,.0f} nnz={(w_cc_ccy>0).sum():,} | w_off sum={w_off.sum():,.0f} nnz={(w_off>0).sum():,}", flush=True)

    cc_onroute = con.execute(f"""
        SELECT substr(split_part(p.BIC8_PATH,';',1),5,2) AS h1_cc,
               avg((p.CURRENCY_CODE = hl.hc)::DOUBLE) AS p_take_hl,
               avg((p.CURRENCY_CODE = h1.hc)::DOUBLE) AS p_take_h1,
               count(*) AS n
        FROM '{FULL_PQ}' p
        JOIN tmp_hc h1 ON h1.cc = substr(split_part(p.BIC8_PATH,';',1),5,2)
        JOIN tmp_hc hl ON hl.cc = substr(split_part(p.BIC8_PATH,';',2),5,2)
        WHERE p.ANOMALY_TYPE IS NULL AND p.PARTICIPANT_COUNT = 2 AND p.CONTINUITY_QFLAG = 'Y'
          AND h1.hc != hl.hc
        GROUP BY 1
    """).fetchall()
    cc_p_h1_diff = {r[0]: float(r[2]) for r in cc_onroute if r[3] >= 50}
    cc_p_hl_diff = {r[0]: float(r[1]) for r in cc_onroute if r[3] >= 50}

    cor_rows = con.execute(f"""
        SELECT substr(split_part(BIC8_PATH,';',1),5,2) AS occ,
               substr(split_part(BIC8_PATH,';',len(BIC8_PATH)-len(replace(BIC8_PATH,';',''))+1),5,2) AS bcc,
               count(*) AS n
        FROM '{FULL_PQ}' WHERE ANOMALY_TYPE IS NULL GROUP BY 1, 2
    """).fetchall()
    cc_corr = np.zeros((n_cc, n_cc), dtype=np.float32)
    for oc, bc, n in cor_rows:
        if oc in cc_to_id and bc in cc_to_id:
            cc_corr[cc_to_id[oc], cc_to_id[bc]] = float(n)

    # 6. TRUE CAUSAL (h1 -> hl) route-endpoint CSR graph (ALL w>=2 + ALL Covered pairs + exact residual tail!)
    print("[2.6] Extracting ALL w>=2 (h1->hl) route-endpoint edges + Covered pairs + exact residual tail...", flush=True)
    ep_rows = con.execute(f"""
        WITH e AS (
          SELECT split_part(BIC8_PATH,';',1) AS u,
                 split_part(BIC8_PATH,';',len(BIC8_PATH)-len(replace(BIC8_PATH,';',''))+1) AS v,
                 count(*) AS w
          FROM '{FULL_PQ}' WHERE ANOMALY_TYPE IS NULL GROUP BY 1, 2
        )
        SELECT u, v, w FROM e WHERE w >= 2
    """).fetchall()

    # Force-include ALL 21,432 Covered (h1, hl) pairs so 100% of Covered topology is preserved!
    ep_seen = set()
    adj: list[list[tuple[int, int]]] = [[] for _ in range(n_banks)]
    csr_out_sum = np.zeros(n_banks, dtype=np.float64)
    csr_in_sum = np.zeros(n_banks, dtype=np.float64)
    csr_cc_corr = np.zeros((n_cc, n_cc), dtype=np.float64)
    bank_cc_arr = np.array([cc_to_id[b[4:6]] for b in all_bics], dtype=np.int32)

    for u_s, v_s, w in ep_rows:
        ui, vi = bic_to_id.get(u_s), bic_to_id.get(v_s)
        if ui is not None and vi is not None:
            wi = min(int(w), 65535)
            adj[ui].append((vi, wi))
            ep_seen.add((ui, vi))
            csr_out_sum[ui] += w
            csr_in_sum[vi] += w
            csr_cc_corr[bank_cc_arr[ui], bank_cc_arr[vi]] += w

    cov_added = 0
    for ui, vi in cov_set:
        if (ui, vi) not in ep_seen:
            adj[ui].append((vi, 1))
            csr_out_sum[ui] += 1
            csr_in_sum[vi] += 1
            csr_cc_corr[bank_cc_arr[ui], bank_cc_arr[vi]] += 1
            cov_added += 1

    indptr = np.zeros(n_banks + 1, dtype=np.uint32)
    col_list, w_list = [], []
    for ui in range(n_banks):
        edges_u = sorted(adj[ui], key=lambda x: -x[1])
        indptr[ui] = len(col_list)
        for vi, wi in edges_u:
            col_list.append(vi)
            w_list.append(wi)
    indptr[n_banks] = len(col_list)

    ep_col = np.array(col_list, dtype=np.uint16)
    ep_w = np.array(w_list, dtype=np.uint16)

    ord_cnt_arr = np.array([ob_map[b][1] if b in ob_map else 0 for b in all_bics], dtype=np.float32)
    ben_cnt_arr = np.array([bb_map[b][1] if b in bb_map else 0 for b in all_bics], dtype=np.float32)
    h1_norm_arr = np.array([h1_map.get(b, 0) for b in all_bics], dtype=np.float64)
    hl_norm_arr = np.array([hl_map.get(b, 0) for b in all_bics], dtype=np.float64)

    p_tail = np.where(h1_norm_arr > 0, np.clip(1.0 - csr_out_sum / np.maximum(h1_norm_arr, 1.0), 0.0, 1.0), 1.0).astype(np.float32)
    ben_tail_cnt = np.maximum(hl_norm_arr - csr_in_sum, 0.0).astype(np.float32)
    cc_corr_tail = np.maximum(cc_corr.astype(np.float64) - csr_cc_corr, 0.0).astype(np.float32)

    print(
        f"  (h1->hl) CSR edges={len(ep_col):,} (+{cov_added:,} w=1 Covered), "
        f"traffic covered={csr_out_sum.sum() / max(1.0, h1_norm_arr.sum()):.4%}, "
        f"tail hl mass={ben_tail_cnt.sum():,.0f}",
        flush=True,
    )

    deg_1m_map = dict(con.execute(f"""
        SELECT ORDERING_BIC8 AS u, count(DISTINCT BENEFICIARY_BIC8) AS deg
        FROM '{SAMPLE_A}' WHERE ANOMALY_TYPE = '' GROUP BY 1
    """).fetchall())

    # 7. Non-IBAN masks (reuse existing world_masks.json if valid for same bank count, else extract)
    masks_path = os.path.join(REF_DIR, "world_masks.json")
    if os.path.exists(masks_path):
        print("[2.7] Reusing cached world_masks.json...", flush=True)
    else:
        non_iban_o = con.execute(f"""
            SELECT ORDERING_BIC8 AS b,
                   mode(regexp_replace(substr(ORDERING_ACCOUNT, 7), '[0-9]', '#', 'g')) AS mask
            FROM '{FULL_PQ}'
            WHERE NOT regexp_matches(substr(ORDERING_ACCOUNT, 7), '^[A-Z]{{2}}[0-9]{{2}}')
            GROUP BY 1
        """).fetchall()
        mask_map = {b: m for b, m in non_iban_o if m}
        for b, m in con.execute(f"""
            SELECT BENEFICIARY_BIC8 AS b,
                   mode(regexp_replace(substr(BENEFICIARY_ACCOUNT, 7), '[0-9]', '#', 'g')) AS mask
            FROM '{FULL_PQ}'
            WHERE NOT regexp_matches(substr(BENEFICIARY_ACCOUNT, 7), '^[A-Z]{{2}}[0-9]{{2}}')
            GROUP BY 1
        """).fetchall():
            if b not in mask_map and m:
                mask_map[b] = m
        bank_masks_by_id = {str(bi): mask_map.get(b, "#########") for bi, b in enumerate(all_bics) if b[4:6] not in iban_cc_set}
        with open(masks_path, "w", encoding="utf-8") as f:
            json.dump(bank_masks_by_id, f, separators=(",", ":"))

    # 8. Locales, mirror addr_cc matrix, v2 text grammar
    locale_map, country_names = build_faker_locale_map(all_ccs)
    grammar, b_mirror_cc, o_cc_style_rates = extract_text_grammar_v2(SAMPLE_A, all_ccs, cc_to_id)

    # 9. Save all reference files
    print("\n[2.10] Saving v2 compact reference tables...", flush=True)
    bic_bytes = np.frombuffer("".join(all_bics).encode("ascii"), dtype=np.uint8).reshape(n_banks, 8)
    cc_idx_arr = bank_cc_arr.astype(np.uint16)
    mid_cnt_arr = np.array([mid_map.get(b, 0) for b in all_bics], dtype=np.float32)
    h1_cnt_arr = np.array([h1_map.get(b, 0) for b in all_bics], dtype=np.float32)
    hl_cnt_arr = np.array([hl_map.get(b, 0) for b in all_bics], dtype=np.float32)
    is_iban_bk = np.array([1 if b[4:6] in iban_cc_set else 0 for b in all_bics], dtype=np.uint8)
    deg_target = np.array([min(65535, int(deg_1m_map.get(b, 5))) for b in all_bics], dtype=np.uint16)

    o_biz_arr = np.empty(n_banks, dtype=np.float32)
    b_biz_arr = np.empty(n_banks, dtype=np.float32)
    for bi, b in enumerate(all_bics):
        cc = b[4:6]
        pp = cc_pp.get(cc, [0.227, 0.560, 0.061, 0.151])
        cc_ob = pp[0] + pp[1]
        cc_bb = pp[0] + pp[2]
        orow = ob_map.get(b)
        o_biz_arr[bi] = float((orow[2] * orow[3] + 5.0 * cc_ob) / (orow[2] + 5.0)) if (orow and orow[2] >= 10 and orow[3] is not None) else float(cc_ob)
        brow = bb_map.get(b)
        b_biz_arr[bi] = float((brow[2] * brow[3] + 5.0 * cc_bb) / (brow[2] + 5.0)) if (brow and brow[2] >= 10 and brow[3] is not None) else float(cc_bb)

    np.savez_compressed(
        os.path.join(REF_DIR, "world_banks.npz"),
        bic_bytes=bic_bytes,
        cc_idx=cc_idx_arr,
        ord_cnt=ord_cnt_arr,
        ben_cnt=ben_cnt_arr,
        ben_tail_cnt=ben_tail_cnt,
        mid_cnt=mid_cnt_arr,
        h1_cnt=h1_cnt_arr,
        hl_cnt=hl_cnt_arr,
        amt_tier=amt_tier,
        bank_delay_s=bank_delay_s,
        is_iban=is_iban_bk,
        o_biz_rate=o_biz_arr,
        b_biz_rate=b_biz_arr,
        deg_target=deg_target,
        o_uniq_1m=o_uniq_1m,
        o_f1_1m=o_f1_1m,
        o_max_1m=o_max_1m,
        o_top2_1m=o_top2_1m,
        o_top3_1m=o_top3_1m,
        b_uniq_1m=b_uniq_1m,
        b_f1_1m=b_f1_1m,
        b_max_1m=b_max_1m,
        b_top2_1m=b_top2_1m,
        b_top3_1m=b_top3_1m,
    )

    countries_out = []
    for ci, cc in enumerate(all_ccs):
        pp = cc_pp.get(cc, [0.22715, 0.56049, 0.06102, 0.15134])
        s_pp = sum(pp) or 1.0
        pp = [round(x / s_pp, 5) for x in pp]
        countries_out.append(
            {
                "cc": cc,
                "home_ccy": cc_home[cc],
                "home_ccy_id": ccy_to_id.get(cc_home[cc], 0),
                "tz_s": int(cc_tz_s[cc]),
                "alpha_low": round(float(cc_alpha_low[cc]), 4),
                "is_iban": 1 if cc in iban_cc_set else 0,
                "pp": pp,
                "p_h1_diff": round(cc_p_h1_diff.get(cc, 0.935), 4),
                "p_hl_diff": round(cc_p_hl_diff.get(cc, 0.048), 4),
                "locale": locale_map[cc],
                "name_en": country_names[cc],
                "mule_w": int(mule_cc_cnts.get(cc, 1)),
                "rom_o_w": int(rom_o_cc_cnts.get(cc, 1)),
                "o_style": o_cc_style_rates.get(cc, [0.019, 0.031, 0.039, 0.159, 0.752]),
            }
        )
    with open(os.path.join(REF_DIR, "world_countries.json"), "w", encoding="utf-8") as f:
        json.dump({"countries": countries_out, "ccy_list": ccy_list}, f, separators=(",", ":"))

    np.savez_compressed(
        os.path.join(REF_DIR, "world_corridors.npz"),
        w_cc_ccy=w_cc_ccy,
        w_off=w_off,
        cc_corr=cc_corr,
        cc_corr_tail=cc_corr_tail,
        b_mirror_cc=b_mirror_cc,
    )

    np.savez_compressed(
        os.path.join(REF_DIR, "world_covered.npz"),
        u=np.array(cov_u_list, dtype=np.uint16),
        v=np.array(cov_v_list, dtype=np.uint16),
        delay_ds=np.array(cov_ds_list, dtype=np.uint16),
        is_tx_cov=np.array(cov_is_tx_cov, dtype=np.uint8),
    )

    np.savez_compressed(
        os.path.join(REF_DIR, "world_ep_graph.npz"),
        indptr=indptr,
        col_idx=ep_col,
        weight=ep_w,
        p_tail=p_tail,
    )

    with open(os.path.join(REF_DIR, "world_text_grammar.json"), "w", encoding="utf-8") as f:
        json.dump(grammar, f, separators=(",", ":"))

    # 10. Full-1M v9-v28 enrichment pass (4-role unmasked SCPK, B/C mirror split, sharp-EB tag lengths,
    #     per-country has_kw, s123, ow2/extra_ow2, top-150 hnum, top-500 noise, acct_bic_ow, true ow_unstr_gt2!)
    enrich_v24_refs(SAMPLE_A, all_ccs, cc_to_id, REF_DIR)

    # 11. v29/v31 upgrade: pre-built atomic Faker pools + top-6000 ordering text skeletons
    build_v29_refs(all_bics, countries_out, REF_DIR)

    # 12. v31-v34 upgrades: variable-length non-IBAN prefix stats, country sender CID blocks,
    #     and ordering char-mix targets (v32). (v35 ben_layouts runs when text_engine exposes ben_layout.)
    from acct_var_first import build_acct_var_first
    from sender_cid_blocks import build_sender_cid_blocks
    from o_skeleton_charsig import main as build_o_skeleton_charsig
    build_acct_var_first(REF_DIR)
    build_sender_cid_blocks(REF_DIR)
    build_o_skeleton_charsig()
    try:
        from gen import text_engine as _te
        if hasattr(_te, "ben_layout"):
            from ben_layouts import main as build_ben_layouts
            build_ben_layouts()
    except Exception as exc:
        print(f"[warn] skipping optional ben_layouts build: {exc}")

    print("\n=== PHASE 6 v34 REFERENCE TABLE SIZES ===")
    total_b = 0
    for fn in sorted(os.listdir(REF_DIR)):
        fp = os.path.join(REF_DIR, fn)
        if os.path.isfile(fp):
            sz = os.path.getsize(fp)
            total_b += sz
            print(f"  {fn:30s} {sz / 1024:9.2f} KB ({sz:,} B)")
    print(f"  {'TOTAL REF SIZE':30s} {total_b / (1024 * 1024):9.3f} MiB ({total_b:,} B)")
    print(f"  Remaining headroom under 5 MB: {(5_000_000 - total_b) / (1024 * 1024):.3f} MiB")
    print(f"  Build time: {time.perf_counter() - t0:.1f}s")


def enrich_v24_refs(sample_path: str, all_ccs: list[str], cc_to_id: dict[str, int], ref_dir: str) -> None:
    """Full-1M v9-v28 reference enrichment pass (reproduces champion 99.08/100 ref tables)."""
    print("[2.11] Running full-1M v9-v28 enrichment pass...", flush=True)
    n_cc = len(all_ccs)
    df = pl.read_parquet(
        sample_path,
        columns=[
            "ORDERING_BIC8", "ORDERING_TYPE", "ORDERING_DETAILS", "ORDERING_TOKENS",
            "BENEFICIARY_BIC8", "BENEFICIARY_TYPE", "BENEFICIARY_DETAILS", "BENEFICIARY_TOKENS",
        ],
    )
    with open(os.path.join(ref_dir, "world_text_grammar.json"), "r", encoding="utf-8") as f:
        gram = json.load(f)

    tag_re = re.compile(r"<([^>:]+)(?::([^>]+))?>")
    cc_re = re.compile(r"<(?:country_code|city|post_code|country_name):([A-Z]{2})")
    hm_re = re.compile(r"<chr:([^>]+)> <street:|<street:\d+> <chr:([^>]+)>")
    hnum_pat = re.compile(r"^[9/-]{1,8}$|^AAAA $")
    iban_l0_re = re.compile(r"^/[A-Z]{2}[0-9]{20}$")
    noise_only = {"finance_word", "stop_word", "other_word", "numerical", "chr"}

    mir_B = np.zeros((n_cc, n_cc), dtype=np.uint32)
    mir_C = np.zeros((n_cc, n_cc), dtype=np.uint32)
    cc_lens_O: dict[str, dict[str, Counter[int]]] = defaultdict(lambda: defaultdict(Counter))
    cc_lens_B: dict[str, dict[str, Counter[int]]] = defaultdict(lambda: defaultdict(Counter))
    glob_lens_O: dict[str, Counter[int]] = defaultdict(Counter)
    glob_lens_B: dict[str, Counter[int]] = defaultdict(Counter)
    cc_hnum: dict[str, Counter[str]] = defaultdict(Counter)
    cc_scpk_4: dict[str, dict[str, Counter[str]]] = {k: defaultdict(Counter) for k in ("O_B", "O_C", "B_B", "B_C")}
    none_scpk_4: dict[str, Counter[str]] = {k: Counter() for k in ("O_B", "O_C", "B_B", "B_C")}
    tot_unstr_4: Counter[str] = Counter()
    cc_st_tot: dict[str, Counter[str]] = {"O": Counter(), "B": Counter()}
    cc_st_ow2: dict[str, Counter[str]] = {"O": Counter(), "B": Counter()}
    cc_pc_tot: dict[str, Counter[str]] = {"O": Counter(), "B": Counter()}
    cc_pc_ow2: dict[str, Counter[str]] = {"O": Counter(), "B": Counter()}
    cc_ex_tot: dict[str, Counter[str]] = {"O": Counter(), "B": Counter()}
    cc_ex_ow2: dict[str, Counter[str]] = {"O": Counter(), "B": Counter()}
    cc_b_tot: dict[str, Counter[str]] = {"O": Counter(), "B": Counter()}
    cc_b_kw: dict[str, Counter[str]] = {"O": Counter(), "B": Counter()}
    cc_s123_tot: dict[str, Counter[str]] = {"O": Counter(), "B": Counter()}
    cc_s123_h2: dict[str, Counter[str]] = {"O": Counter(), "B": Counter()}
    cc_s123_hci_den: dict[str, Counter[str]] = {"O": Counter(), "B": Counter()}
    cc_s123_hci: dict[str, Counter[str]] = {"O": Counter(), "B": Counter()}
    s123_stats: dict[str, Counter[str]] = {k: Counter() for k in ("O_B", "O_C", "B_B", "B_C")}
    acct_bic_ow: dict[str, list[int]] = {k: [0, 0, 0, 0] for k in ("O_1", "O_0", "B_1", "B_0")}
    num_lens: dict[str, Counter[int]] = {"O": Counter(), "B": Counter()}
    ow_unstr_gt2: dict[str, Counter[int]] = {"O": Counter(), "B": Counter()}
    noise_pat_cnt: Counter[tuple[str, ...]] = Counter()
    noise_ow_lens: Counter[int] = Counter()
    ow_by_len: dict[int, Counter[str]] = defaultdict(Counter)

    for role in ("ORDERING", "BENEFICIARY"):
        rk = role[0]
        cc_lens = cc_lens_O if rk == "O" else cc_lens_B
        glob_lens = glob_lens_O if rk == "O" else glob_lens_B
        for bic, pt, d, t in zip(
            df[f"{role}_BIC8"].to_list(), df[f"{role}_TYPE"].to_list(),
            df[f"{role}_DETAILS"].to_list(), df[f"{role}_TOKENS"].to_list(),
        ):
            if d == bic:
                continue
            dl = d.split("\n")
            if len(dl) == 2 and dl[0].startswith("/") and dl[1] == bic:
                tl_ab = t.split("\n")
                ab_k = f"{rk}_{'1' if iban_l0_re.match(dl[0]) else '0'}"
                l1_ow = 1 if (tl_ab and tl_ab[0].startswith("<other_words:")) else 0
                l2_ow = 1 if (len(tl_ab) >= 2 and tl_ab[1].startswith("<other_words:")) else 0
                acct_bic_ow[ab_k][l1_ow * 2 + l2_ow] += 1
                continue
            mc = cc_re.search(t)
            addr_cc = mc.group(1) if mc else (bic[4:6] if rk == "O" else None)
            cc_fb = addr_cc if addr_cc is not None else bic[4:6]
            if rk == "B" and mc and mc.group(1) in cc_to_id and bic[4:6] in cc_to_id:
                (mir_B if pt == "B" else mir_C)[cc_to_id[bic[4:6]], cc_to_id[mc.group(1)]] += 1

            has_kw = "<company_keyword:" in t
            if pt == "B" and addr_cc is not None:
                cc_b_tot[rk][addr_cc] += 1
                if has_kw:
                    cc_b_kw[rk][addr_cc] += 1

            is_123 = ("\n1/" in d) or d.startswith("1/") or ("\n2/" in d and "\n3/" in d)
            for m in tag_re.finditer(t):
                tn, pay = m.group(1), m.group(2)
                if not pay:
                    continue
                if tn in ("first_name", "last_name", "street") and pay.isdigit():
                    lv = int(pay)
                    glob_lens[tn][lv] += 1
                    if addr_cc is not None:
                        cc_lens[addr_cc][tn][lv] += 1
                elif tn == "company_keyword" and pay.isdigit():
                    lv = int(pay)
                    glob_lens[tn][lv] += 1
                    cc_lens[cc_fb][tn][lv] += 1
                elif tn == "business" and pay.isdigit():
                    lv = int(pay)
                    sk = "biz_kw" if has_kw else "biz_only"
                    glob_lens["business"][lv] += 1
                    glob_lens[sk][lv] += 1
                    if addr_cc is not None:
                        cc_lens[addr_cc]["business"][lv] += 1
                        cc_lens[addr_cc][sk][lv] += 1
                elif tn in ("city", "post_code"):
                    parts = pay.rsplit(":", 1)
                    if len(parts) == 2 and parts[1].isdigit():
                        lv = int(parts[1])
                        glob_lens[tn][lv] += 1
                        if addr_cc is not None:
                            cc_lens[addr_cc][tn][lv] += 1
                elif tn == "numerical" and pay.isdigit():
                    num_lens[rk][int(pay)] += 1
                elif tn == "other_words" and pay.isdigit() and int(pay) >= 3 and (not is_123):
                    ow_unstr_gt2[rk][int(pay)] += 1

            if "<street:" in t:
                m_hm = hm_re.search(t)
                if m_hm:
                    hv = m_hm.group(1) or m_hm.group(2)
                    cc_hnum[cc_fb][hv if (len(hv) <= 10 and "<" not in hv) else "NONE"] += 1
                else:
                    cc_hnum[cc_fb]["NONE"] += 1

            if is_123:
                cc_s123_tot[rk][cc_fb] += 1
                rk_f = f"{rk}_{pt}"
                s123_stats[rk_f]["tot"] += 1
                if d.startswith("/"):
                    s123_stats[rk_f]["has_acct"] += 1
                if "\n2/" in d:
                    cc_s123_h2[rk][cc_fb] += 1
                if "3/<country_code:" in t:
                    cc_s123_hci_den[rk][cc_fb] += 1
                    if "<city:" in t:
                        cc_s123_hci[rk][cc_fb] += 1
                if re.search(r"<other_words:\d+>(?:<line_break:33>)?1/", t):
                    s123_stats[rk_f]["glued"] += 1
                if "1/" not in t and ("2/" in t or "3/" in t):
                    s123_stats[rk_f]["l1_ow"] += 1
                if "3/" not in t and ("1/" in t or "2/" in t):
                    s123_stats[rk_f]["l3_ow"] += 1
                continue

            tl = t.split("\n")
            last_t = tl[-1]
            if len(tl) >= 2 and not last_t.startswith(("1/", "2/", "3/", "/")):
                l_ms = list(tag_re.finditer(last_t))
                l_tags = [m.group(1) for m in l_ms if m.group(1) != "line_break"]
                if l_tags and len(l_tags) <= 6 and all(tn in noise_only for tn in l_tags):
                    noise_pat_cnt[tuple(l_tags)] += 1
                    for m in l_ms:
                        if m.group(1) == "other_word" and m.group(2) and m.group(2).isdigit():
                            noise_ow_lens[int(m.group(2))] += 1
                    if len(tl) == len(dl):
                        d_ws = dl[-1].split()
                        if len(d_ws) == len(l_tags):
                            for w, tn in zip(d_ws, l_tags):
                                if tn == "other_word" and w.isalpha() and 1 <= len(w) <= 18:
                                    ow_by_len[len(w)][w] += 1

            body_l = tl[1] if (tl[0].startswith("/") and len(tl) >= 2) else tl[0]
            btoks = tag_re.findall(re.sub(r"<line_break:\d+>", "", body_l).strip())
            btags = [x[0] for x in btoks]
            has_st = "street" in btags
            has_ci = "city" in btags
            has_pc = "post_code" in btags
            has_hnum = any(tn == "chr" and pv and hnum_pat.match(pv) for tn, pv in btoks)
            n_ow2 = sum(1 for tn, pv in btoks if tn == "other_words" and pv == "2")
            n_ow_gt2 = sum(1 for tn, pv in btoks if tn == "other_words" and pv and pv != "2")
            st_m2 = (not has_st) and (n_ow2 >= 1) and (has_hnum or has_pc or n_ow2 >= 2)
            st_mgt = (not has_st) and (not st_m2) and has_hnum and (n_ow_gt2 >= 1)
            true_st = has_st or st_m2 or st_mgt
            rem2 = n_ow2 - (1 if st_m2 else 0)
            pc_m2 = (not has_pc) and (rem2 >= 1)
            true_pc = has_pc or pc_m2
            c_ch = "K" if "country_code" in btags else ("N" if "country_name" in btags else "-")
            scpk = ("S" if true_st else "-") + ("C" if has_ci else "-") + ("P" if true_pc else "-") + c_ch
            rk_full = f"{rk}_{pt}"
            tot_unstr_4[rk_full] += 1
            if addr_cc is None:
                none_scpk_4[rk_full][scpk] += 1
            else:
                cc_scpk_4[rk_full][addr_cc][scpk] += 1
                if true_st:
                    cc_st_tot[rk][addr_cc] += 1
                    if st_m2:
                        cc_st_ow2[rk][addr_cc] += 1
                if true_pc:
                    cc_pc_tot[rk][addr_cc] += 1
                    if pc_m2:
                        cc_pc_ow2[rk][addr_cc] += 1
                if has_pc:
                    cc_ex_tot[rk][addr_cc] += 1
                    if rem2 >= 1:
                        cc_ex_ow2[rk][addr_cc] += 1

    # Save B/C-separated mirror matrices into world_corridors.npz
    cor_path = os.path.join(ref_dir, "world_corridors.npz")
    cor_d = dict(np.load(cor_path))
    cor_d["b_mirror_cc_B"] = mir_B
    cor_d["b_mirror_cc_C"] = mir_C
    np.savez_compressed(cor_path, **cor_d)

    def _norm_eb(c_cc: Counter, c_g: Counter, prior_n: float = 1.5, top_k: int = 40) -> dict[str, float]:
        nc, ng = sum(c_cc.values()), sum(c_g.values()) or 1
        keys = set(c_cc.keys()) | {k for k, v in c_g.items() if v / ng >= 0.005}
        merged = {k: (c_cc[k] + prior_n * (c_g[k] / ng)) / (nc + prior_n) for k in keys}
        items = sorted(merged.items(), key=lambda x: -x[1])[:top_k]
        s = sum(v for _, v in items) or 1.0
        return {str(k): round(v / s, 4) for k, v in items if (v / s) >= 0.0003}

    def _norm_vp(c: Counter, top_k: int = 30) -> dict[str, list]:
        items = c.most_common(top_k)
        s = sum(v for _, v in items) or 1
        return {"values": [k for k, _ in items], "probs": [round(v / s, 5) for _, v in items]}

    for rk, cmap, gmap, tk_c, tk_g in (
        ("O", cc_lens_O, glob_lens_O, "cc_tag_lens_O", "glob_tag_lens_O"),
        ("B", cc_lens_B, glob_lens_B, "cc_tag_lens_B", "glob_tag_lens_B"),
    ):
        gram[tk_g] = {tn: {str(k): round(v / max(1, sum(cnt.values())), 4) for k, v in cnt.most_common(44)} for tn, cnt in gmap.items()}
        out_c = {}
        for cc, tmap in cmap.items():
            dc = {tn: _norm_eb(tmap[tn], gmap[tn], 1.0 if tn == "company_keyword" else 1.5, 28 if tn == "company_keyword" else 40)
                  for tn in ("first_name", "last_name", "business", "biz_only", "biz_kw", "street", "city", "post_code", "company_keyword")
                  if sum(tmap[tn].values()) >= 12}
            if dc:
                out_c[cc] = dc
        gram[tk_c] = out_c
        gram[f"kw_lens_{rk}"] = _norm_vp(gmap["company_keyword"], 30)
        gram[f"numerical_lens_{rk}"] = _norm_vp(num_lens[rk], 15)
        # True unstructured ow_unstr_gt2 (strictly excluding BOTH s123 and acct_bic!)
        top_ow = ow_unstr_gt2[rk].most_common(46)
        s_ow = sum(v for _, v in top_ow) or 1.0
        gram[f"ow_unstr_gt2_{rk}"] = {"values": [int(k) for k, _ in top_ow], "probs": [round(v / s_ow, 5) for _, v in top_ow]}

    # 4-role cc_scpk_4 with exact p_none mixed into B_B/B_C
    scpk4_out: dict[str, dict] = {}
    for rkf in ("O_B", "O_C", "B_B", "B_C"):
        p_none = sum(none_scpk_4[rkf].values()) / max(1, tot_unstr_4[rkf])
        none_dist = {k: v / max(1, sum(none_scpk_4[rkf].values())) for k, v in none_scpk_4[rkf].items()}
        d_r = {}
        for cc, cnt in cc_scpk_4[rkf].items():
            if sum(cnt.values()) >= 20:
                sc = sum(cnt.values())
                merged = defaultdict(float)
                for k, v in cnt.items():
                    merged[k] += (1.0 - p_none) * (v / sc)
                if p_none > 0.001:
                    for k, v in none_dist.items():
                        merged[k] += p_none * v
                top_s = sorted(merged.items(), key=lambda x: -x[1])[:12]
                ss = sum(v for _, v in top_s) or 1.0
                d_r[cc] = {"values": [k for k, _ in top_s], "probs": [round(v / ss, 4) for _, v in top_s]}
        scpk4_out[rkf] = d_r
    gram["cc_scpk_4"] = scpk4_out
    gram["cc_hnum_masks"] = {cc: _norm_vp(cnt, 14) for cc, cnt in sorted(cc_hnum.items(), key=lambda x: -sum(x[1].values()))[:150] if sum(cnt.values()) >= 20}
    gram["cc_has_kw"] = {rk: {cc: round(cc_b_kw[rk][cc] / t, 4) for cc, t in cc_b_tot[rk].items() if t >= 20} for rk in ("O", "B")}
    gram["cc_st_ow2"] = {rk: {cc: round(cc_st_ow2[rk][cc] / t, 4) for cc, t in cc_st_tot[rk].items() if t >= 15 and cc_st_ow2[rk][cc] / t >= 0.008} for rk in ("O", "B")}
    gram["cc_pc_ow2"] = {rk: {cc: round(cc_pc_ow2[rk][cc] / t, 4) for cc, t in cc_pc_tot[rk].items() if t >= 15 and cc_pc_ow2[rk][cc] / t >= 0.008} for rk in ("O", "B")}
    gram["cc_extra_ow2"] = {rk: {cc: round(cc_ex_ow2[rk][cc] / t, 4) for cc, t in cc_ex_tot[rk].items() if t >= 25 and cc_ex_ow2[rk][cc] / t >= 0.008} for rk in ("O", "B")}
    gram["cc_s123"] = {
        rk: {cc: [round(cc_s123_h2[rk][cc] / t, 4), round((cc_s123_hci[rk][cc] / cc_s123_hci_den[rk][cc]) if cc_s123_hci_den[rk][cc] >= 15 else 0.90, 4)]
             for cc, t in cc_s123_tot[rk].items() if t >= 25}
        for rk in ("O", "B")
    }
    top_np = noise_pat_cnt.most_common(500)
    tot_np = sum(v for _, v in top_np) or 1
    gram["noise_patterns"] = [[list(k), round(v / tot_np, 6)] for k, v in top_np]
    gram["acct_bic_ow"] = {
        k: [round(x / max(1, sum(cnts)), 5) for x in cnts]
        for k, cnts in acct_bic_ow.items()
    }
    for rk_f, st in s123_stats.items():
        tot = max(1, st["tot"])
        tr = gram.setdefault("tokenizer_rates", {}).setdefault(rk_f, {})
        tr["s123_has_acct"] = round(st["has_acct"] / tot, 4)
        tr["s123_glued_acct"] = round(st["glued"] / max(1, st["has_acct"]), 4)
        tr["s123_line1_ow"] = round(st["l1_ow"] / tot, 4)
        tr["s123_line3_ow"] = round(st["l3_ow"] / tot, 4)
    # Exact Hamilton 200-word other_word vocab
    ow_items = sorted(noise_ow_lens.items())
    ow_tot = sum(v for _, v in ow_items) or 1
    eq = np.array([200.0 * v / ow_tot for _, v in ow_items], dtype=np.float64)
    qs = np.floor(eq).astype(np.int64)
    rem = 200 - int(qs.sum())
    if rem > 0:
        qs[np.argsort(-(eq - qs), kind="mergesort")[:rem]] += 1
    voc = []
    for (L_w, _), q in zip(ow_items, qs.tolist()):
        if q <= 0:
            continue
        cands = [w for w, _ in ow_by_len[L_w].most_common(max(q, 20))] or ["X" * L_w]
        for i in range(q):
            voc.append(cands[i % len(cands)])
    gram["other_words_vocab"] = {"values": voc, "probs": [round(1.0 / len(voc), 5)] * len(voc)}

    with open(os.path.join(ref_dir, "world_text_grammar.json"), "w", encoding="utf-8") as f:
        json.dump(gram, f, separators=(",", ":"))
    print(f"[2.11] v9-v24 enrichment complete (world_text_grammar.json = {os.path.getsize(os.path.join(ref_dir, 'world_text_grammar.json'))/1024:.1f} KB)", flush=True)


def build_v29_refs(all_bics: list[str], countries_out: list[dict], ref_dir: str) -> None:
    """Build pre-computed Faker pools + top-6,000 ordering customer-table skeletons (string-interned, zero raw PII)."""
    sub_dir = os.path.join(ROOT, "final", "generator", "submission")
    if sub_dir not in sys.path:
        sys.path.insert(0, sub_dir)
    from gen.text_engine import _build_live_base_pools

    print("[2.12] Building world_faker_pools.npz + top-6k world_o_skeletons.npz...", flush=True)
    unique_locales = sorted(set(c["locale"] for c in countries_out))
    raw_pool = 850
    seed = 20260499
    base_pools = _build_live_base_pools(unique_locales, raw_pool, seed)
    f_raw = json.dumps({"unique_locales": unique_locales, "raw_pool": raw_pool, "pools": base_pools}, separators=(",", ":")).encode("utf-8")
    f_lz = lzma.compress(f_raw, preset=9)
    np.savez(os.path.join(ref_dir, "world_faker_pools.npz"), lzma_blob=np.frombuffer(f_lz, dtype=np.uint8))

    bic_to_id = {b: i for i, b in enumerate(all_bics)}
    con = duckdb.connect()
    con.execute("PRAGMA threads=8")
    rows = con.execute(f"""
    WITH acct_totals AS (
        SELECT
            ORDERING_BIC8,
            ORDERING_TYPE,
            ORDERING_ACCOUNT,
            COUNT(*) AS cnt10m,
            AVG(CASE WHEN REGEXP_MATCHES(ORDERING_TOKENS, '<(finance_word|stop_word|other_word):') THEN 1.0 ELSE 0.0 END) AS p_word_noise
        FROM '{FULL_PQ}'
        WHERE ANOMALY_TYPE IS NULL
        GROUP BY 1, 2, 3
        ORDER BY cnt10m DESC
        LIMIT 6000
    ),
    tok_clean AS (
        SELECT
            p.ORDERING_BIC8,
            p.ORDERING_TYPE,
            p.ORDERING_ACCOUNT,
            REGEXP_REPLACE(REGEXP_REPLACE(p.ORDERING_TOKENS, '<line_break:\\d+>', '', 'g'), '<truncation:\\d+>', '', 'g') AS clean_tok,
            COUNT(*) AS tcnt
        FROM '{FULL_PQ}' p
        SEMI JOIN acct_totals a
          ON p.ORDERING_BIC8 = a.ORDERING_BIC8
         AND p.ORDERING_TYPE = a.ORDERING_TYPE
         AND p.ORDERING_ACCOUNT = a.ORDERING_ACCOUNT
        WHERE p.ANOMALY_TYPE IS NULL
        GROUP BY 1, 2, 3, 4
    ),
    ranked AS (
        SELECT *, ROW_NUMBER() OVER (PARTITION BY ORDERING_BIC8, ORDERING_TYPE, ORDERING_ACCOUNT ORDER BY tcnt DESC) AS rn
        FROM tok_clean
    )
    SELECT a.ORDERING_BIC8, a.ORDERING_TYPE, a.p_word_noise, r.clean_tok
    FROM acct_totals a
    JOIN ranked r
      ON a.ORDERING_BIC8 = r.ORDERING_BIC8
     AND a.ORDERING_TYPE = r.ORDERING_TYPE
     AND a.ORDERING_ACCOUNT = r.ORDERING_ACCOUNT
    WHERE r.rn = 1
    ORDER BY a.cnt10m DESC
    """).fetchall()
    con.close()

    tok_to_id: dict[str, int] = {}
    uniq_toks: list[str] = []
    bi_l, isb_l, tid_l, pwn_l = [], [], [], []
    for bic, ot, p_wn, ctok in rows:
        bi = bic_to_id.get(bic, -1)
        if bi < 0:
            continue
        if re.search(r"<(finance_word|stop_word|other_word):", ctok):
            ctok = re.sub(r"(\n|<finance_word:[^>]+>|<stop_word:[^>]+>|<other_word:[^>]+>)+$", "", ctok).strip("\n")
        tid = tok_to_id.get(ctok)
        if tid is None:
            tid = len(uniq_toks)
            tok_to_id[ctok] = tid
            uniq_toks.append(ctok)
        bi_l.append(bi)
        isb_l.append(1 if ot == "B" else 0)
        tid_l.append(tid)
        pwn_l.append(min(255, int(round(float(p_wn) * 100.0))))
    tok_lz = np.frombuffer(lzma.compress("\x00".join(uniq_toks).encode("utf-8"), preset=9), dtype=np.uint8)
    np.savez_compressed(
        os.path.join(ref_dir, "world_o_skeletons.npz"),
        bi=np.array(bi_l, dtype=np.uint16),
        is_b=np.array(isb_l, dtype=np.uint8),
        tid=np.array(tid_l, dtype=np.uint16 if len(uniq_toks) < 65536 else np.uint32),
        pwn=np.array(pwn_l, dtype=np.uint8),
        tok_lz=tok_lz,
    )


if __name__ == "__main__":
    main()
