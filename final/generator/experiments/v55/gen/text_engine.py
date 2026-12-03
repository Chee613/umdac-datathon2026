"""Phase 5 v13 High-Fidelity MT103 DETAILS & TOKENS Engine.

Upgrades in v13:
  - Exact deterministic stratified quota Faker pools (Hamilton largest-remainder allocation from
    raw_pool=850 -> pool_size=500 across ALL 229 countries with Empirical Bayes shrinkage) ->
    eliminates Monte Carlo resampling noise on business/first_name/last_name/street/city/post_code/kw!
  - True <other_words:2> Street vs Postcode model (cc_st_ow2 & cc_pc_ow2 per role): keeps genuine
    streets & postcodes in DETAILS while faithfully tokenizing US/CA/SA/DK/ZA/etc. streets & postcodes!
  - Separate 4-role TRUE UNMASKED SCPK (O_B, O_C, B_B, B_C) preserving exact O_C vs O_B city rates
    and exact B_B/B_C empty rates!
  - Volume-Stratified Randomized Latin Hypercube Sampling (QMC variance reduction) in
    prepare_ordering_account_cache(): 100% independent fresh random Faker profiles per account,
    while eliminating mega-account Monte Carlo variance across every country!
  - Expanded noise grammar (top-200 patterns, top-100 chr masks, exact length-matched other_word vocab)
  - Fixed s123 L1/L2 (exact MT103 4-line wrap/truncation, independent line3_ow, full C-name DETAILS)
  - Deterministic across PYTHONHASHSEED (guards upstream Faker it_IT.cities set-ordering bug)
"""

from __future__ import annotations

from bisect import bisect_right
import gc
import json
import lzma
from pathlib import Path
import os
import re
import numpy as np
import polars as pl
from anyascii import anyascii

from .world import World
from . import text_calib as _TC

_CTRL_CLEAN = re.compile(r"[\r\n\t]+")
_MULTI_SPACE = re.compile(r"  +")
_HERD_OW_RE = re.compile(r"<other_words:(\d+)>")
_HERD_BIZ_RE = re.compile(r"<business:(\d+)>")
_HERD_KW_RE = re.compile(r"<company_keyword:(\d+)>")
_HERD_PC_RE = re.compile(r"<post_code:[A-Z]{2}:(\d+)>")
_HERD_ST_RE = re.compile(r"<street:(\d+)>")
_HERD_CI_RE = re.compile(r"<city:[A-Z]{2}:(\d+)>")
_HERD_FN_RE = re.compile(r"<first_name:(\d+)>")
_HERD_LN_RE = re.compile(r"<last_name:(\d+)>")
_HERD_CHR_RE = re.compile(r"<chr:([^>]+)>")
_CJK_LOCALES = {"zh_CN", "zh_TW", "ja_JP"}
_ZH_LOCALES = {"zh_CN", "zh_TW"}

KW_BY_LEN: dict[int, list[str]] = {
    2: ["SI", "AG", "SA", "BV", "NV", "AB", "OY", "AS", "KG", "CV", "PT", "CO", "KK"],
    3: ["LLC", "INC", "LTD", "PLC", "SPA", "TBK", "S/A", "OAO", "ZAO", "OOO", "SAS", "LIN"],
    4: ["GMBH", "SARL", "S.A.", "S.L.", "SONS", "CORP", "LTDA", "CRUZ", "EURL", "K.K."],
    5: ["GROUP", "S.R.L", "LTDA.", "S.A.S", "D.O.O", "TRUST", "SMITH", "WANG.", "PEREZ"],
    6: ["S.A.R.", "HOLDG.", "GLOBAL", "MULLER", "SANTOS", "GARCIA", "WERNER", "PARTN."],
    7: ["LIMITED", "COMPANY", "MUELLER", "MIRANDA", "SINEOJI", "PARTNER", "TRADING"],
    8: ["HOLDINGS", "VENTURES", "SERVICES", "CAPITAL.", "SOLUTNS.", "INDUSTRY"],
    9: ["ENTERPRIS", "LOGISTICS", "PARTNERS.", "SOLUTIONS", "FINANCIAL"],
    10: ["INVESTMENT", "BIRIUKOV>>", "TECHNOLOGY", "MANAGEMENT", "COMMERCIAL"],
}


def _is_cjk_char(ch: str) -> bool:
    o = ord(ch)
    return o >= 0x2E80 and not (0xAC00 <= o <= 0xD7AF)


def _transliterate_swift(s: str, cjk_space: bool) -> str:
    """Reproduce Swift's unidecode behavior: per-character trailing space on Han/Kanji/Kana, keep commas, Arabic ة->'@'."""
    s = s.replace("ة", "@")
    if cjk_space:
        parts: list[str] = []
        for ch in s:
            if _is_cjk_char(ch):
                t = anyascii(ch).strip()
                if t:
                    parts.append(t + " ")
            else:
                parts.append(anyascii(ch))
        out = "".join(parts).upper()
        out = _CTRL_CLEAN.sub(" ", out).lstrip()
        return out
    out = anyascii(s).upper()
    out = _CTRL_CLEAN.sub(" ", out)
    out = _MULTI_SPACE.sub(" ", out).strip()
    return out


# v49: two characters Swift's transliteration keeps and anyascii does not. Real DETAILS spell Arabic alef maqsura
# (ى) as "~" ("MWS~", "YHY~", "BSHR~") where anyascii gives "a", and the Japanese repeat mark (々) as '"'
# ('ZUO "MU', 'JUN JIU "JING TING') where anyascii gives "-" (then a CJK space). Neither character appeared in
# v47 output, which made them the largest parts of the DETAILS character-mix gap. Anyascii drops plain alef (ا),
# so in Arabic-script pools a word whose only vowel is a final A came from ى; Latin words (VISTA, PLAZA) are kept.
SWIFT_TRANSLIT_FIX = True
_AR_FINAL_A = re.compile(r"(?<![A-Z`'@~])([^AEIOU\s]*[^AEIOU\s])A(?![A-Z`'@~])")
_JA_REPEAT = re.compile(r"(?<= )- (?=[A-Z])")


# Hebrew: anyascii writes both alef and ayin as "'" and bet as "V"; Swift's text has A, ` and B (v47 Israeli rows had
# 1,823 apostrophes per 300k rows vs 28 real, and 7 backticks vs 385). ref/world_translit_fix.json maps each
# anyascii-spelled Faker he_IL word to the spelling that matches real Israeli DETAILS (letter map chosen as the one
# that reproduces the most real words: alef A, bet B, vav V, het H, kaf KH, ayin `, qof K, shin SH, tsadi TS).
_WORD_FIX: dict[str, dict[str, str]] = {}
_WORD_SPLIT = re.compile(r"([A-Z`'\"~@]+)")


def _load_word_fix(ref_dir: Path) -> None:
    p = ref_dir / "world_translit_fix.json"
    if p.is_file() and not _WORD_FIX:
        with open(p, encoding="utf-8") as f_w:
            _WORD_FIX.update(json.load(f_w))


def _swift_fix_str(loc: str, s: str) -> str:
    if loc.startswith("ar_"):
        return _AR_FINAL_A.sub(r"\1~", s)
    if loc == "ja_JP":
        return _JA_REPEAT.sub('"', s)
    wf = _WORD_FIX.get(loc)
    if wf:
        return _WORD_SPLIT.sub(lambda m: wf.get(m.group(1), m.group(1)), s)
    return s


def _apply_swift_translit_fix(loc: str, bp: dict) -> None:
    if not (loc.startswith("ar_") or loc == "ja_JP" or loc in _WORD_FIX):
        return
    for k in ("fn", "ln", "biz", "st", "ci"):
        bp[k] = [_swift_fix_str(loc, s) for s in bp[k]]
    bp["biz_kw"] = [tuple(_swift_fix_str(loc, x) for x in p) for p in bp["biz_kw"]]
    bp["kw_by_len"] = {L: [_swift_fix_str(loc, x) if isinstance(x, str) else x for x in v]
                       for L, v in bp["kw_by_len"].items()}


def _clean_ascii(s: str, fallback: str, cjk_space: bool = False) -> str:
    t = _transliterate_swift(s, cjk_space=cjk_space)
    return t if t.strip() else fallback


def _mask_chr(s: str) -> str:
    out = []
    for ch in s:
        if "0" <= ch <= "9":
            out.append("9")
        elif ("A" <= ch <= "Z") or ("a" <= ch <= "z"):
            out.append("A")
        else:
            out.append(ch)
    return "".join(out)


def _acct_to_token(acct_body: str, is_iban: bool, double_slash: bool) -> tuple[str, str]:
    if is_iban:
        tok_core = f"<iban:{len(acct_body)}>"
    else:
        tok_core = f"<chr:{_mask_chr(acct_body)}>"
    if double_slash:
        return f"//{acct_body}", f"/<separator:/>{tok_core}"
    return f"/{acct_body}", f"/{tok_core}"


def _wrap_mt103_continuous(text: str, tok_str: str, width: int = 35) -> tuple[str, str]:
    """Swift's exact continuous 35-char hard-wrapper over (body + '\\n' + noise)."""
    n = len(text)
    if n <= width:
        return text, tok_str
    lines: list[str] = []
    lb_tags: list[str] = []
    pos = 0
    step = 1
    while pos < n:
        if pos + width >= n:
            lines.append(text[pos:])
            break
        end = pos + width
        c_end = text[end]
        c_prev = text[end - 1]
        if c_end == " ":
            lines.append(text[pos:end].rstrip(" "))
            pos = end + 1
            while pos < n and text[pos] == " ":
                pos += 1
        elif c_end == "\n":
            lines.append(text[pos:end].rstrip(" "))
            pos = end + 1
        elif c_prev == " ":
            lines.append(text[pos:end].rstrip(" "))
            pos = end
            while pos < n and text[pos] == " ":
                pos += 1
        else:
            lines.append(text[pos:end].rstrip(" "))
            if step <= 4:
                lb_tags.append(f"<line_break:{step * width}>")
            pos = end
        step += 1
    out = "\n".join(lines)
    while "\n\n" in out:  # v34: a break right after an existing newline must not leave an empty line
        out = out.replace("\n\n", "\n")
    return out, ("".join(lb_tags) + tok_str) if lb_tags else tok_str


ROW_HERD_CANDIDATES = 3  # v36: renders per row for per-row target herding

_FIT_LETTERS = "EEAAARRRIIIOOOOTTTNNNSSSLLLDDCCUUMMMHHBBPPGGKKFFWWVVYYZZJXQ"


def _char_cls(ch: str) -> str:
    if ch == " ":
        return "S"
    if ch == "\n":
        return "N"
    if ch.isascii() and ch.isalpha():
        return "L"
    if ch.isdigit():
        return "D"
    return "P"


def _render_base_det(ad: str, bd: str, bt: str, md: int) -> str:
    """Base ordering DETAILS (no per-row noise) exactly as render_ordering_chunk would emit it."""
    if md < 2:
        return bd
    w_d, _ = _wrap_mt103_continuous(bd, bt, width=35)
    return f"{ad}\n{w_d}" if ad else w_d


def _fit_editable(chars: list[str], bic_s: str) -> list[bool]:
    """Positions the fitter may change: never the account line, BIC lines, '1/'-'3/' prefixes or '3/CC/'."""
    editable = [True] * len(chars)
    pos = 0
    for line in "".join(chars).split("\n"):
        ln = len(line)
        if line.startswith("/") or line == bic_s:
            for k in range(pos, pos + ln):
                editable[k] = False
        elif line[:2] in ("1/", "2/", "3/"):
            prot = 5 if (line.startswith("3/") and len(line) >= 5 and line[4] == "/") else 2
            for k in range(pos, pos + min(prot, ln)):
                editable[k] = False
        pos += ln + 1
    for k, ch in enumerate(chars):
        if ch in "<>":
            editable[k] = False
    return editable


MAX_LEN_FIT = 80  # v36: iterations of the length fit (no cap on the length gap)


def _fit_char_mix(ad: str, bd: str, bt: str, md: int, tgt: tuple, bic_s: str, salt: int) -> str:
    """v32: swap characters inside the fake name/address words of `bd` until the account's base DETAILS
    has the real account's (length, letters, spaces, digits, punct). TOKENS are unchanged;
    structure (account line, '1/'-'3/' prefixes, '3/CC/', BIC lines) is never touched.
    v34: first fixes the total length (the 35-char wrap can shift it by a few characters) by deleting or
    doubling a letter inside a fake word, then fits the character mix at that length."""
    t_len = int(tgt[0])
    want = {"L": int(tgt[1]), "S": int(tgt[2]), "D": int(tgt[3]), "P": int(tgt[4])}
    chars = list(bd)
    x = salt & 0x7FFFFFFF
    for _ in range(MAX_LEN_FIT):
        full = _render_base_det(ad, "".join(chars), bt, md)
        d_len = t_len - len(full)
        if d_len == 0:
            break
        editable = _fit_editable(chars, bic_s)
        cand = [k for k in range(1, len(chars) - 1) if editable[k] and _char_cls(chars[k]) == "L"
                and _char_cls(chars[k - 1]) == "L" and _char_cls(chars[k + 1]) == "L"]
        if not cand:
            cand = [k for k in range(len(chars)) if editable[k] and _char_cls(chars[k]) in ("L", "D")]
        if not cand:
            break
        x = (x * 1103515245 + 12345) & 0x7FFFFFFF
        k = cand[x % len(cand)]
        if d_len < 0:
            del chars[k]
        else:
            chars.insert(k, chars[k])
    n = len(chars)
    editable = _fit_editable(chars, bic_s)
    for _ in range(4):
        full = _render_base_det(ad, "".join(chars), bt, md)
        if len(full) != t_len:
            break
        have = {"L": 0, "S": 0, "D": 0, "P": 0}
        for ch in full:
            c = _char_cls(ch)
            if c in have:
                have[c] += 1
        delta = {c: want[c] - have[c] for c in have}
        if all(v == 0 for v in delta.values()):
            break
        gives = [c for c in ("P", "D", "S", "L") for _ in range(max(0, -delta[c]))]
        takes = [c for c in ("S", "P", "D", "L") for _ in range(max(0, delta[c]))]
        changed = False
        for src, dst in zip(gives, takes):
            cand = []
            for k in range(n):
                if not editable[k] or _char_cls(chars[k]) != src:
                    continue
                left = chars[k - 1] if k > 0 else "\n"
                right = chars[k + 1] if k + 1 < n else "\n"
                if dst == "S" and (left in " \n" or right in " \n" or _char_cls(left) == "P"):
                    continue  # a new space must split a word, never double up
                cand.append(k)
            if not cand:
                continue
            if dst == "P":
                ends = [k for k in cand if (k + 1 >= n or chars[k + 1] in " \n")]
                cand = ends or cand
            x = (x * 1103515245 + 12345) & 0x7FFFFFFF
            k = cand[x % len(cand)]
            if dst == "S":
                chars[k] = " "
            elif dst == "P":
                if k + 1 >= n or chars[k + 1] in " \n":
                    chars[k] = "," if ((x >> 8) % 100) < 35 else "."
                else:
                    chars[k] = "-"
            elif dst == "D":
                chars[k] = str(x % 10)
            else:
                chars[k] = _FIT_LETTERS[x % len(_FIT_LETTERS)]
            changed = True
        if not changed:
            break
    return "".join(chars)


def _fill_mask_digits(mask: str, rng_int: int) -> str:
    out = []
    x = rng_int
    for ch in mask:
        if ch == "9":
            out.append(chr(48 + (x % 10)))
            x = (x * 1103515245 + 12345) & 0x7FFFFFFF
        elif ch == "A":
            out.append(chr(65 + (x % 26)))
            x = (x * 1103515245 + 12345) & 0x7FFFFFFF
        else:
            out.append(ch)
    return "".join(out)


def _to_cdf_list(probs: list[float]) -> list[float]:
    tot = sum(max(0.0, p) for p in probs) or 1.0
    cdf: list[float] = []
    acc = 0.0
    for p in probs:
        acc += max(0.0, p) / tot
        cdf.append(acc)
    if cdf:
        cdf[-1] = 1.0
    return cdf


def _make_faker_deterministic(loc: str, seed_val: int):
    from faker import Faker  # lazy fallback when world_faker_pools.npz is absent

    fk = Faker(loc)
    fk.seed_instance(seed_val)
    # Guard against upstream Faker providers (e.g. it_IT.cities) built from list(set(...)) at import time
    for prov in fk.providers:
        c_attr = getattr(prov, "cities", None)
        if isinstance(c_attr, list) and c_attr and isinstance(c_attr[0], str):
            prov.cities = sorted(c_attr)
    return fk


_SKEL_TAG_START_RE = re.compile(
    r"<(?:business|chr|city|company_keyword|country_code|country_name|first_name|iban|last_name|numerical|other_words|post_code|separator|street):"
)


def _split_skeleton_line(line: str) -> list[tuple[bool, str]]:
    """Split a TOKEN line into (is_tag, content) segments, handling rare '<chr:...<<...>>' cleanly."""
    segs: list[tuple[bool, str]] = []
    starts = [m.start() for m in _SKEL_TAG_START_RE.finditer(line)]
    if not starts:
        return [(False, line)] if line else []
    n_line = len(line)
    cur = 0
    for idx, st in enumerate(starts):
        if st > cur:
            segs.append((False, line[cur:st]))
        nxt = starts[idx + 1] if (idx + 1 < len(starts)) else n_line
        chunk = line[st:nxt]
        # Normal tags close cleanly at the first '>' unless guillemet/chr
        if chunk.startswith("<chr:") or chunk.startswith("<separator:"):
            # Search right-to-left skipping trailing '1/', '2/', '3/', spaces
            end_gt = chunk.rfind(">")
            if end_gt > 0:
                segs.append((True, chunk[1:end_gt]))
                cur = st + end_gt + 1
            else:
                trimmed = chunk.rstrip(" ")
                segs.append((True, trimmed[1:]))
                cur = st + len(trimmed)
        else:
            gt = chunk.find(">")
            if gt > 0:
                segs.append((True, chunk[1:gt]))
                cur = st + gt + 1
            else:
                segs.append((False, chunk))
                cur = nxt
    if cur < n_line:
        segs.append((False, line[cur:]))
    return segs


def _tilt_score(x, tilt: dict[str, float]) -> float:
    s = (x[0] + x[1]) if isinstance(x, tuple) else x
    return sum(tilt.get(ch, 0.0) for ch in s)


def _stratify_pool_by_len(
    items: list,
    target_probs: dict[str, float],
    out_size: int,
    rng: np.random.Generator,
    key_fn=len,
    donor_by_len: dict[int, list] | None = None,
    donor_min_p: float = 0.0012,
    tilt: dict[str, float] | None = None,
) -> list:
    """Exact deterministic Hamilton largest-remainder quota allocation over genuine Faker items
    (with genuine cross-locale Faker donor fallback ONLY for zero-support tail lengths!).

    v37: with `tilt` (char -> log weight), items inside each length bucket are drawn by weighted sampling
    without replacement, weight exp(sum of the item's character tilts), so pools lean toward the real
    letter/digit mix. Strings are never edited."""
    if not items:
        return []
    if not target_probs:
        idx = rng.integers(0, len(items), size=out_size)
        return [items[int(i)] for i in idx]

    by_len: dict[int, list] = {}
    for x in items:
        L = key_fn(x)
        by_len.setdefault(L, []).append(x)

    # Fill any target length L missing from this locale using genuine cross-locale Faker donors
    if donor_by_len:
        for L_str, p_v in target_probs.items():
            if not L_str.isdigit() or float(p_v) < donor_min_p:
                continue
            L_i = int(L_str)
            if L_i not in by_len and L_i in donor_by_len:
                by_len[L_i] = donor_by_len[L_i]

    avail_lens = sorted(by_len.keys())
    raw_w = np.array([float(target_probs.get(str(L), 0.00010)) for L in avail_lens], dtype=np.float64)
    ws = raw_w.sum()
    if ws <= 0:
        raw_w = np.ones(len(avail_lens), dtype=np.float64)
        ws = float(len(avail_lens))
    exact = (raw_w / ws) * out_size
    quotas = np.floor(exact).astype(np.int64)
    rem = out_size - int(quotas.sum())
    if rem > 0:
        frac = exact - quotas
        top_idx = np.argsort(-frac, kind="mergesort")[:rem]
        quotas[top_idx] += 1

    # Return items ordered by ascending length L (randomized WITHIN each length bucket!)
    # so uniform draws are identically distributed while QMC LHS gets true length quantile stratification!
    out: list = []
    for L, q in zip(avail_lens, quotas.tolist()):
        if q <= 0:
            continue
        bucket = by_len[L]
        nb = len(bucket)
        if tilt:
            sc = np.fromiter((_tilt_score(x, tilt) for x in bucket), dtype=np.float64, count=nb)
            keys = np.log(rng.random(nb) + 1e-300) * np.exp(-sc)
            b_perm = np.argsort(-keys, kind="mergesort")
        else:
            b_perm = rng.permutation(nb)
        for k in range(q):
            out.append(bucket[int(b_perm[k % nb])])

    return out


TAG_COUNT_MAX = {"stop_word": 4, "finance_word": 3, "other_word": 3, "other_words": 4}  # v42: real per-row maxima
TAIL_MAX = 64      # v40: max length-tail items appended after the pool_size stratified items per field
P_TAIL_CAND = 0.04  # v40: chance that a herding candidate's field draws from the tail
TAIL_DIMS = (0, 1, 2, 3, 4, 6, 7)  # fn, ln, fn2, ln2, biz, st, ci (not company keyword, dim 5)
TAIL_RANGES = {"fn": (1, 24), "ln": (1, 41), "biz": (2, 90), "st": (2, 65), "ci": (2, 54)}


def _make_len_tails(
    items: list,
    lo: int,
    hi: int,
    rng: np.random.Generator,
    cap: int,
    real_short: dict[int, list] | None = None,
) -> list:
    """v40/v51: one synthetic item for each length in [lo, hi] that the stratified pool lacks. Long ones join two
    pool items with a space; short ones use genuine real short items across pools instead of prefix chops."""
    if not items:
        return []
    by_len: dict[int, list] = {}
    for x in dict.fromkeys(items):
        by_len.setdefault(len(x), []).append(x)
    shortest = min(by_len)
    out: list = []
    for L in range(lo, hi + 1):
        if L in by_len:
            continue
        if L < shortest:
            cand_s = real_short.get(L) if real_short else None
            if cand_s:
                s = cand_s[int(rng.integers(len(cand_s)))]
            else:
                src = by_len[shortest][int(rng.integers(len(by_len[shortest])))]
                s = src[:L]
        else:
            s = None
            has_lt_a = False
            for _ in range(40):
                a = items[int(rng.integers(len(items)))]
                has_lt_a = "<" in a
                rest = L - len(a) - 1
                if rest in by_len:
                    cands_b = [x for x in by_len[rest] if not (has_lt_a and "<" in x)]
                    if cands_b:
                        s = f"{a} {cands_b[int(rng.integers(len(cands_b)))]}"
                        break
            if s is None:
                s = items[int(rng.integers(len(items)))]
                while len(s) < L:
                    add_s = items[int(rng.integers(len(items)))]
                    if "<" in s and "<" in add_s:
                        add_s = add_s.replace("<", "").replace(">", "")
                    s = f"{s} {add_s}"
                s = s[:L].rstrip()
        if s:
            out.append(s)
        if len(out) >= cap:
            break
    return out


def _cand_profiles(rng: np.random.Generator, n: int, ps: int, dtype=np.uint16) -> np.ndarray:
    """v40: (n, 8) candidate profile indices; each tail-capable field draws a tail slot with P_TAIL_CAND."""
    arr = rng.integers(0, ps, size=(n, 8)).astype(dtype)
    if n:
        m = rng.random((n, 8)) < P_TAIL_CAND
        m[:, [d for d in range(8) if d not in TAIL_DIMS]] = False
        k = int(m.sum())
        if k:
            arr[m] = (ps + rng.integers(0, TAIL_MAX, size=k)).astype(dtype)
    return arr


def _parse_scpk_entry(entry: dict) -> tuple[list[tuple[bool, bool, bool, int]], list[float]]:
    parsed_v = []
    for s_code in entry["values"]:
        parsed_v.append((
            s_code[0] == "S",
            s_code[1] == "C",
            s_code[2] == "P",
            1 if s_code[3] == "K" else (2 if s_code[3] == "N" else 0),
        ))
    return parsed_v, _to_cdf_list(entry["probs"])


def _parse_len_dict_to_cdf(d: dict[str, float]) -> tuple[list[int], list[float]]:
    items = sorted(((int(k), float(v)) for k, v in d.items() if k.isdigit()), key=lambda x: -x[1])
    vals = [k for k, _ in items]
    probs = [v for _, v in items]
    return vals, _to_cdf_list(probs)


def _volume_balanced_u(
    rng: np.random.Generator,
    vols: np.ndarray,
    lo_safe: float = 0.12,
    hi_safe: float = 0.88,
    n_bins: int = 100,
    mega_thresh: int = 200,
) -> np.ndarray:
    """Volume-balanced randomized quantile allocation for heavy-tailed accounts.

    Preserves exact 1M-row volume-weighted Uniform(0,1) across all quantile bins
    (including extreme tails) while preventing single mega-accounts from creating
    Dirac delta spikes in low-probability tail bins.
    """
    m = len(vols)
    if m == 0:
        return np.empty(0, dtype=np.float32)
    tot_v = float(vols.sum())
    if m < 6 or tot_v < 200.0:
        return rng.random(m).astype(np.float32)

    out = np.empty(m, dtype=np.float32)
    bin_cap = tot_v / n_bins
    cap = np.full(n_bins, bin_cap, dtype=np.float64)
    big_thresh = max(25.0, 0.25 * bin_cap)
    big_idx = np.where(vols >= big_thresh)[0]
    small_idx = np.where(vols < big_thresh)[0]

    if len(big_idx) > 0:
        order = big_idx[np.argsort(-vols[big_idx], kind="mergesort")]
        lo_b = max(0, int(round(lo_safe * n_bins)))
        hi_b = min(n_bins, int(round(hi_safe * n_bins)))
        lo_t = max(lo_b, int(round(0.16 * n_bins))) if (lo_safe > 0.0 and hi_safe < 1.0) else lo_b
        hi_t = min(hi_b, int(round(0.84 * n_bins))) if (lo_safe > 0.0 and hi_safe < 1.0) else hi_b
        for idx in order.tolist():
            v = float(vols[idx])
            b = -1
            if v >= 1200.0 and hi_t > lo_t:
                sw = np.maximum(cap[lo_t:hi_t], 0.0)
                st = float(sw.sum())
                if st > 0.0:
                    b = lo_t + int(np.searchsorted(np.cumsum(sw), rng.random() * st, side="right"))
                    if b >= hi_t:
                        b = hi_t - 1
            if b < 0 and v >= mega_thresh and hi_b > lo_b:
                sw = np.maximum(cap[lo_b:hi_b], 0.0)
                st = float(sw.sum())
                if st > 0.0:
                    b = lo_b + int(np.searchsorted(np.cumsum(sw), rng.random() * st, side="right"))
                    if b >= hi_b:
                        b = hi_b - 1
            if b < 0:
                wa = np.maximum(cap, 0.0)
                wt = float(wa.sum())
                if wt > 0.0:
                    b = int(np.searchsorted(np.cumsum(wa), rng.random() * wt, side="right"))
                    if b >= n_bins:
                        b = n_bins - 1
                else:
                    b = int(rng.integers(lo_b, hi_b)) if hi_b > lo_b else int(rng.integers(0, n_bins))

            out[idx] = np.float32((b + rng.random()) / n_bins)
            rem = v
            tk = min(cap[b], rem)
            cap[b] -= tk
            rem -= tk
            step = 1
            while rem > 1e-6 and step < n_bins:
                nb1 = b - step
                if nb1 >= 0 and cap[nb1] > 0.0 and rem > 1e-6:
                    tk = min(cap[nb1], rem)
                    cap[nb1] -= tk
                    rem -= tk
                nb2 = b + step
                if nb2 < n_bins and cap[nb2] > 0.0 and rem > 1e-6:
                    tk = min(cap[nb2], rem)
                    cap[nb2] -= tk
                    rem -= tk
                step += 1

    n_sm = len(small_idx)
    if n_sm > 0:
        w_rem = np.maximum(cap, 0.0)
        wt = float(w_rem.sum())
        if wt > 0.0:
            cdf_r = np.cumsum(w_rem) / wt
            cdf_r[-1] = 1.0
            bins_sm = np.searchsorted(cdf_r, rng.random(n_sm), side="right").clip(0, n_bins - 1)
            out[small_idx] = ((bins_sm + rng.random(n_sm)) / n_bins).astype(np.float32)
        else:
            out[small_idx] = rng.random(n_sm).astype(np.float32)
    return out


def _extract_herd_bins(
    ad: str,
    at: str,
    bd: str,
    bt: str,
    md: int,
    nd_sample: str = "",
    nt_sample: str = "",
) -> tuple[int, ...]:
    """Extract EXACT 32-feature one-hot bin indices (incl. style, chr_len, and md==3 post-noise!)."""
    if md >= 2:
        comb_d = f"{bd}\n{nd_sample}" if (md == 3 and nd_sample) else bd
        comb_t = f"{bt}\n{nt_sample}" if (md == 3 and nt_sample) else bt
        w_d, w_t = _wrap_mt103_continuous(comb_d, comb_t, width=35)
        d = f"{ad}\n{w_d}" if ad else w_d
        t = f"{at}\n{w_t}" if at else w_t
        st_cls = 4 if ad else 2
    else:
        d, t = bd, bt
        if md == 1:
            st_cls = 3
        else:
            st_cls = 1 if "\n" in d else 0

    dd = dlet = dsp = dpct = dnl = 0
    for ch in d:
        if "0" <= ch <= "9":
            dd += 1
        elif ("A" <= ch <= "Z") or ("a" <= ch <= "z"):
            dlet += 1
        elif ch == " ":
            dsp += 1
        elif ch == "\n":
            dnl += 1
        else:
            dpct += 1

    td = tlet = tsp = tpct = ttag = tnl = 0
    for ch in t:
        if "0" <= ch <= "9":
            td += 1
        elif ("A" <= ch <= "Z") or ("a" <= ch <= "z"):
            tlet += 1
        elif ch == " ":
            tsp += 1
        elif ch == "<":
            ttag += 1
            tpct += 1
        elif ch == "\n":
            tnl += 1
        else:
            tpct += 1

    ow_m = _HERD_OW_RE.findall(t)
    ow_cnt = min(3, len(ow_m))
    ow_l = min(38, int(ow_m[0])) if ow_m else 0

    m_biz = _HERD_BIZ_RE.search(t) if "<business:" in t else None
    biz_l = min(31, int(m_biz.group(1))) if m_biz else 0

    m_kw = _HERD_KW_RE.search(t) if "<company_keyword:" in t else None
    kw_l = min(11, int(m_kw.group(1))) if m_kw else 0

    m_pc = _HERD_PC_RE.search(t) if "<post_code:" in t else None
    pc_l = min(11, int(m_pc.group(1))) if m_pc else 0

    m_st = _HERD_ST_RE.search(t) if "<street:" in t else None
    st_l = min(31, int(m_st.group(1))) if m_st else 0

    m_ci = _HERD_CI_RE.search(t) if "<city:" in t else None
    ci_l = min(25, int(m_ci.group(1))) if m_ci else 0

    m_fn = _HERD_FN_RE.search(t) if "<first_name:" in t else None
    fn_l = min(18, int(m_fn.group(1))) if m_fn else 0

    m_ln = _HERD_LN_RE.search(t) if "<last_name:" in t else None
    ln_l = min(18, int(m_ln.group(1))) if m_ln else 0

    chr_ms = _HERD_CHR_RE.findall(t) if "<chr:" in t else []
    chr_cnt = min(3, len(chr_ms))
    chr_l = min(24, len(chr_ms[0])) if chr_ms else 0

    lb_flag = 1 if "<line_break:" in t else 0
    sep_flag = 1 if "<separator:" in t else 0
    ib_flag = 1 if "<iban:" in t else 0
    cc_m = 1 if "<country_code:" in t else (2 if "<country_name:" in t else 0)
    md3_f = 1 if md == 3 else 0

    # Total bins = 984 (32 disjoint 1-of-M 1-unit exact feature groups -> ZERO sparsity bias!)
    return (
        min(109, len(d)),                     # 0..109   (110) det_len (1-unit exact)
        110 + min(179, len(t)),               # 110..289 (180) tok_len (1-unit exact)
        290 + min(44, dd),                    # 290..334 (45)  det_digits
        335 + min(35, td),                    # 335..370 (36)  tok_digits
        371 + min(89, dlet),                  # 371..460 (90)  det_letters (1-unit exact)
        461 + min(119, tlet),                 # 461..580 (120) tok_letters (1-unit exact)
        581 + min(64, tpct),                  # 581..645 (65)  tok_punct (1-unit exact)
        646 + min(14, dpct),                  # 646..660 (15)  det_punct
        661 + min(15, dsp),                   # 661..676 (16)  det_spaces
        677 + min(11, tsp),                   # 677..688 (12)  tok_spaces
        689 + min(15, len(d.split())),        # 689..704 (16)  det_words
        705 + min(15, len(t.split())),        # 705..720 (16)  tok_words
        721 + min(13, ttag),                  # 721..734 (14)  tok_tags
        735 + min(4, dnl),                    # 735..739 (5)   det_lines
        740 + min(3, tnl),                    # 740..743 (4)   tok_lines
        744 + ow_l,                           # 744..782 (39)  ow_len (0=absent)
        783 + biz_l,                          # 783..814 (32)  biz_len (0=absent)
        815 + kw_l,                           # 815..826 (12)  kw_len (0=absent)
        827 + pc_l,                           # 827..838 (12)  pc_len (0=absent)
        839 + st_l,                           # 839..870 (32)  st_len (0=absent)
        871 + ci_l,                           # 871..896 (26)  ci_len (0=absent)
        897 + fn_l,                           # 897..915 (19)  fn_len (0=absent)
        916 + ln_l,                           # 916..934 (19)  ln_len (0=absent)
        935 + ow_cnt,                         # 935..938 (4)   ow_cnt
        939 + chr_cnt,                        # 939..942 (4)   chr_cnt
        943 + lb_flag,                        # 943..944 (2)   line_break
        945 + sep_flag,                       # 945..946 (2)   separator
        947 + ib_flag,                        # 947..948 (2)   iban
        949 + cc_m,                           # 949..951 (3)   country_code/name
        952 + md3_f,                          # 952..953 (2)   md3_flag
        954 + st_cls,                         # 954..958 (5)   text style class
        959 + chr_l,                          # 959..983 (25)  chr_len (0=absent)
    )


def _build_live_base_pools(unique_locales: list[str], raw_pool: int, seed: int) -> list[dict]:
    """Build raw Faker pools live (used only when ref/world_faker_pools.npz is absent)."""
    from faker import Faker

    Faker.seed(seed)
    fb_fk = _make_faker_deterministic("en_US", seed)
    fb_fn = [_clean_ascii(fb_fk.first_name(), "JOHN") for _ in range(raw_pool)]
    fb_ln = [_clean_ascii(fb_fk.last_name(), "SMITH") for _ in range(raw_pool)]
    fb_st = [_clean_ascii(fb_fk.street_name(), "MAIN ST") for _ in range(raw_pool)]
    fb_ci = [_clean_ascii(fb_fk.city(), "NEW YORK") for _ in range(raw_pool)]
    fb_pc = [_clean_ascii(fb_fk.postcode(), "10001") for _ in range(raw_pool)]

    base_pools: list[dict] = []
    for li, loc_spec in enumerate(unique_locales):
        sub_locs = loc_spec[4:].split("+") if loc_spec.startswith("mix:") else [loc_spec]
        is_cjk = any(sl in _CJK_LOCALES for sl in sub_locs)
        is_zh = any(sl in _ZH_LOCALES for sl in sub_locs)
        is_jp = any(sl == "ja_JP" for sl in sub_locs)

        fks = []
        for si_l, sl in enumerate(sub_locs):
            try:
                fks.append(_make_faker_deterministic(sl, seed + li * 37 + si_l * 131))
            except Exception:
                pass
        if not fks:
            base_pools.append(
                {
                    "fn": fb_fn, "ln": fb_ln, "biz": fb_ln, "biz_kw": [(w, "LTD") for w in fb_ln],
                    "kw_by_len": KW_BY_LEN, "st": fb_st, "ci": fb_ci, "pc": fb_pc,
                    "is_cjk": is_cjk, "is_zh": is_zh,
                }
            )
            continue

        fn_l, ln_l, biz_l, biz_kw_l, st_l, ci_l, pc_l = [], [], [], [], [], [], []
        loc_kw_by_len: dict[int, list[str]] = {L: list(vals) for L, vals in KW_BY_LEN.items()}
        n_fks = len(fks)
        for j in range(raw_pool):
            fk = fks[j % n_fks]
            try:
                fn_l.append(_clean_ascii(fk.first_name(), fb_fn[j], cjk_space=is_cjk))
            except Exception:
                fn_l.append(fb_fn[j])
            try:
                ln_l.append(_clean_ascii(fk.last_name(), fb_ln[j], cjk_space=is_cjk))
            except Exception:
                ln_l.append(fb_ln[j])

            try:
                raw_co = _clean_ascii(fk.company(), fb_ln[j], cjk_space=is_cjk)
                toks = raw_co.split()
                if is_cjk:
                    if j % 10 < 5:
                        biz_l.append(raw_co)
                    elif j % 10 < 7 and len(toks) >= 2:
                        biz_l.append(" ".join(toks[:-1]))
                    elif toks:
                        biz_l.append(toks[0].strip() or raw_co)
                    else:
                        biz_l.append(raw_co)
                    if len(toks) >= 3:
                        stem = " ".join(toks[:-1]) if (j % 2 == 0) else toks[0].strip()
                        suf = toks[-1]
                    elif len(toks) == 2:
                        stem = toks[0].strip() or raw_co
                        suf = toks[1]
                    else:
                        stem = raw_co
                        suf = "SI"
                    biz_kw_l.append((stem or raw_co, suf))
                else:
                    if len(toks) >= 2:
                        if "<<" in raw_co:
                            suf_ru = toks[0].rstrip(",")
                            stem_ru = " ".join(toks[1:]).strip() or raw_co
                            clean_ws = [w.strip("<>.,") for w in toks[1:] if len(w.strip("<>.,")) >= 2]
                            t_short_ru = min(clean_ws, key=len) if clean_ws else suf_ru
                            mod10 = j % 10
                            if mod10 < 6:
                                biz_l.append(raw_co)
                            elif mod10 < 9:
                                biz_l.append(stem_ru)
                            else:
                                biz_l.append(t_short_ru if (j % 20 < 10) else suf_ru)
                            biz_kw_l.append((stem_ru, suf_ru))
                            if 2 <= len(suf_ru) <= 10:
                                loc_kw_by_len[len(suf_ru)].append(suf_ru)
                        else:
                            stem_full = " ".join(toks[:-1]).rstrip(",") or toks[0]
                            t0_clean = toks[0]
                            t_short = min((w.rstrip(",.") for w in toks if len(w.rstrip(",.")) >= 2), key=len, default=t0_clean)
                            suf = toks[-1]
                            mod10 = j % 10
                            if mod10 < 4:
                                biz_l.append(raw_co)
                            elif mod10 < 6:
                                biz_l.append(stem_full)
                            elif mod10 < 8:
                                biz_l.append(t0_clean or raw_co)
                            else:
                                biz_l.append(t_short or t0_clean or raw_co)
                            biz_kw_l.append((stem_full if (j % 2 == 0) else (t0_clean or stem_full), suf))
                            if 2 <= len(suf) <= 10:
                                loc_kw_by_len[len(suf)].append(suf)
                    else:
                        biz_l.append(raw_co)
                        kw_pick = KW_BY_LEN[2][j % len(KW_BY_LEN[2])] if (j % 3 == 0) else KW_BY_LEN[3][j % len(KW_BY_LEN[3])]
                        biz_kw_l.append((raw_co, kw_pick))
            except Exception:
                biz_l.append(fb_ln[j])
                biz_kw_l.append((fb_ln[j], "LTD"))

            try:
                suf = _clean_ascii(fk.company_suffix(), "", cjk_space=False)
                if suf and 2 <= len(suf) <= 10:
                    loc_kw_by_len[len(suf)].append(suf)
            except Exception:
                pass

            try:
                st_val = _clean_ascii(fk.street_name(), fb_st[j], cjk_space=is_cjk)
                if is_jp and "STREET" not in st_val and (j % 3 == 0):
                    st_val = st_val.rstrip() + "  STREET"
                st_l.append(st_val)
            except Exception:
                st_l.append(fb_st[j])
            try:
                ci_l.append(_clean_ascii(fk.city(), fb_ci[j], cjk_space=is_cjk))
            except Exception:
                ci_l.append(fb_ci[j])
            try:
                pc_l.append(_clean_ascii(fk.postcode(), fb_pc[j], cjk_space=False))
            except Exception:
                pc_l.append(fb_pc[j])

        base_pools.append(
            {
                "fn": fn_l, "ln": ln_l, "biz": biz_l, "biz_kw": biz_kw_l,
                "kw_by_len": loc_kw_by_len, "st": st_l, "ci": ci_l, "pc": pc_l,
                "is_cjk": is_cjk, "is_zh": is_zh,
            }
        )
    return base_pools


class TextEngine:
    """Fast bisect-driven v13 MT103 text & token generator with exact stratified Faker pools & QMC O-cache."""

    def __init__(self, world: World, seed: int = 20260499, pool_size: int = 500, raw_pool: int = 850) -> None:
        self.world = world
        self.gram = world.text_grammar
        self.pool_size = pool_size
        t_rng = np.random.default_rng(seed + 777)

        unique_locales = sorted(set(world.cc_locale))
        self.loc_to_id = {loc: i for i, loc in enumerate(unique_locales)}

        ref_dir = Path(__file__).resolve().parent.parent / "ref"
        faker_npz_path = ref_dir / "world_faker_pools.npz"
        base_pools: list[dict] | None = None
        if faker_npz_path.is_file():
            with np.load(faker_npz_path, allow_pickle=False) as fz:
                f_data = json.loads(lzma.decompress(bytes(fz["lzma_blob"])))
            if f_data.get("unique_locales") == unique_locales:
                base_pools = []
                for bp_raw in f_data["pools"]:
                    base_pools.append(
                        {
                            "fn": bp_raw["fn"],
                            "ln": bp_raw["ln"],
                            "biz": bp_raw["biz"],
                            "biz_kw": [tuple(x) for x in bp_raw["biz_kw"]],
                            "kw_by_len": {int(k): v for k, v in bp_raw["kw_by_len"].items()},
                            "st": bp_raw["st"],
                            "ci": bp_raw["ci"],
                            "pc": bp_raw["pc"],
                            "is_cjk": bool(bp_raw["is_cjk"]),
                            "is_zh": bool(bp_raw["is_zh"]),
                        }
                    )
        if base_pools is None:
            base_pools = _build_live_base_pools(unique_locales, raw_pool, seed)
        if SWIFT_TRANSLIT_FIX:
            _load_word_fix(ref_dir)
            for loc, bp in zip(unique_locales, base_pools):
                _apply_swift_translit_fix(loc, bp)

        # Build global genuine cross-locale Faker donor buckets by length (fills rare zero-support tail lengths!)
        donors: dict[str, dict[int, list]] = {
            "fn": {1: ["A", "J", "M", "S", "L", "K", "D", "R"]},
            "ln": {1: ["L", "W", "M", "K", "C"]},
            "biz": {},
            "biz_kw": {},
            "st": {},
            "ci": {},
        }
        for bp in base_pools:
            for fk_name in ("fn", "ln", "biz", "st", "ci"):
                dm = donors[fk_name]
                for s_v in bp[fk_name]:
                    L_v = len(s_v)
                    bkt = dm.setdefault(L_v, [])
                    if len(bkt) < 40:
                        bkt.append(s_v)
            dm_bk = donors["biz_kw"]
            for p_v in bp["biz_kw"]:
                L_v = len(p_v[0])
                bkt = dm_bk.setdefault(L_v, [])
                if len(bkt) < 40:
                    bkt.append(p_v)

        # Build EXACT deterministic stratified quota Faker pools for ALL 229 countries (O & B separately, biz_only vs biz_kw)!
        cc_len_O: dict[str, dict[str, dict[str, float]]] = self.gram.get("cc_tag_lens_O", {})
        cc_len_B: dict[str, dict[str, dict[str, float]]] = self.gram.get("cc_tag_lens_B", {})
        glob_len_O: dict[str, dict[str, float]] = self.gram.get("glob_tag_lens_O", {})
        glob_len_B: dict[str, dict[str, float]] = self.gram.get("glob_tag_lens_B", {})

        self.cc_pools_O: list[dict] = []
        self.cc_pools_B: list[dict] = []
        self.cc_kw_O: list[tuple[list[int], list[float]] | None] = [None] * world.n_cc
        self.cc_kw_B: list[tuple[list[int], list[float]] | None] = [None] * world.n_cc

        # v37: per-side character tilt for pool picks (ref/world_char_tilt.json; see build_ref/char_tilt.py)
        tilt_by_side: dict[str, dict[str, float] | None] = {"O": None, "B": None}
        tilt_path = ref_dir / "world_char_tilt.json"
        if tilt_path.is_file():
            with open(tilt_path, encoding="utf-8") as f_t:
                t_cfg = json.load(f_t)
            k_t = float(t_cfg.get("k", 1.0))
            for sd in ("O", "B"):
                if sd in t_cfg and k_t != 0.0:
                    tilt_by_side[sd] = {c: k_t * float(v) for c, v in t_cfg[sd].items()}

        def _build_strat_pool(bp: dict, ct: dict[str, dict[str, float]], g_fb: dict[str, dict[str, float]], tl=None) -> dict:
            biz_o_tgt = ct.get("biz_only", ct.get("business", g_fb.get("biz_only", g_fb.get("business", {}))))
            biz_k_tgt = ct.get("biz_kw", ct.get("business", g_fb.get("biz_kw", g_fb.get("business", {}))))
            return {
                "fn": _stratify_pool_by_len(bp["fn"], ct.get("first_name", g_fb.get("first_name", {})), pool_size, t_rng, tilt=tl, donor_by_len=donors["fn"]),
                "ln": _stratify_pool_by_len(bp["ln"], ct.get("last_name", g_fb.get("last_name", {})), pool_size, t_rng, tilt=tl, donor_by_len=donors["ln"]),
                "biz": _stratify_pool_by_len(bp["biz"], biz_o_tgt, pool_size, t_rng, tilt=tl, donor_by_len=donors["biz"]),
                "biz_kw": _stratify_pool_by_len(
                    bp["biz_kw"], biz_k_tgt, pool_size, t_rng, tilt=tl, key_fn=lambda p: len(p[0]), donor_by_len=donors["biz_kw"]
                ),
                "kw_by_len": bp["kw_by_len"],
                "st": _stratify_pool_by_len(bp["st"], ct.get("street", g_fb.get("street", {})), pool_size, t_rng, tilt=tl, donor_by_len=donors["st"], donor_min_p=0.0012),
                "ci": _stratify_pool_by_len(bp["ci"], ct.get("city", g_fb.get("city", {})), pool_size, t_rng, tilt=tl, donor_by_len=donors["ci"], donor_min_p=0.005),
                "pc": _stratify_pool_by_len(bp["pc"], ct.get("post_code", g_fb.get("post_code", {})), pool_size, t_rng, tilt=tl),
                "is_cjk": bp["is_cjk"],
                "is_zh": bp["is_zh"],
            }

        for ci, cc in enumerate(world.cc_list):
            bp = base_pools[self.loc_to_id[world.cc_locale[ci]]]
            for target_list, len_map, g_fb, kw_list, tl_side in (
                (self.cc_pools_O, cc_len_O, glob_len_O, self.cc_kw_O, tilt_by_side["O"]),
                (self.cc_pools_B, cc_len_B, glob_len_B, self.cc_kw_B, tilt_by_side["B"]),
            ):
                ct = len_map.get(cc, {})
                if "company_keyword" in ct:
                    kw_list[ci] = _parse_len_dict_to_cdf(ct["company_keyword"])
                target_list.append(_build_strat_pool(bp, ct, g_fb, tl_side))

        # Plain Python lists for ultra-fast bisect_right inside 1M loops
        self.fin_words: list[str] = self.gram["finance_words"]
        self.stop_words: list[str] = self.gram["stop_words"]
        self.other_words_voc: list[str] = self.gram["other_words_vocab"]["values"]

        self.noise_pats: list[list[str]] = [p[0] for p in self.gram["noise_patterns"]]
        self.noise_pat_cdf: list[float] = _to_cdf_list([p[1] for p in self.gram["noise_patterns"]])

        wn_items = [
            p for p in self.gram["noise_patterns"]
            if any(t in ("finance_word", "stop_word", "other_word") for t in p[0]) and ("numerical" not in p[0])
        ]
        if not wn_items:
            wn_items = [[["finance_word"], 0.5], [["stop_word"], 0.25], [["other_word"], 0.25]]
        self.word_noise_pats: list[list[str]] = [p[0] for p in wn_items]
        self.word_noise_pat_cdf: list[float] = _to_cdf_list([p[1] for p in wn_items])
        self.n_wnpats = len(self.word_noise_pats)

        self.noise_chr_vals: list[str] = self.gram["noise_chr_masks"]["values"]
        self.noise_chr_cdf: list[float] = _to_cdf_list(self.gram["noise_chr_masks"]["probs"])

        nl_o = self.gram.get("numerical_lens_O", self.gram["numerical_lens"])
        nl_b = self.gram.get("numerical_lens_B", self.gram["numerical_lens"])
        self.num_lens_O: list[int] = [int(v) for v in nl_o["values"]]
        self.num_len_O_cdf: list[float] = _to_cdf_list(nl_o["probs"])
        self.num_lens_B: list[int] = [int(v) for v in nl_b["values"]]
        self.num_len_B_cdf: list[float] = _to_cdf_list(nl_b["probs"])

        # Per-country B-type company_keyword probability (O & B separately!)
        hkw_map = self.gram.get("cc_has_kw", {"O": {}, "B": {}})
        self.cc_has_kw_O: list[float | None] = [hkw_map.get("O", {}).get(cc) for cc in world.cc_list]
        self.cc_has_kw_B: list[float | None] = [hkw_map.get("B", {}).get(cc) for cc in world.cc_list]

        self.hnum_vals: list[str] = self.gram["house_num_masks"]["values"]
        self.hnum_cdf: list[float] = _to_cdf_list(self.gram["house_num_masks"]["probs"])

        # Per-country exact house number masks (top-90 countries: includes 'NONE' + exact <chr:...> masks!)
        cc_hm_raw = self.gram.get("cc_hnum_masks", {})
        self.cc_hnum_vals: list[list[str] | None] = [None] * world.n_cc
        self.cc_hnum_cdf: list[list[float] | None] = [None] * world.n_cc
        for ci, cc in enumerate(world.cc_list):
            if cc in cc_hm_raw:
                self.cc_hnum_vals[ci] = cc_hm_raw[cc]["values"]
                self.cc_hnum_cdf[ci] = _to_cdf_list(cc_hm_raw[cc]["probs"])

        # Exact clean unstructured <other_words:>=3> length CDFs (full 1M incl. no_cc rows!)
        def _load_ow(key: str, fb_key: str) -> tuple[list[int], list[float]]:
            src = self.gram.get(key, self.gram.get(fb_key, self.gram["ow_lens_O"]))
            return [int(v) for v in src["values"]], _to_cdf_list(src["probs"])

        self.ow_unstr_O, self.ow_unstr_O_cdf = _load_ow("ow_unstr_gt2_O", "ow_gt2_lens_O")
        self.ow_unstr_B, self.ow_unstr_B_cdf = _load_ow("ow_unstr_gt2_B", "ow_gt2_lens_B")

        # Per-country structured 1/2/3/ (has_2, has_city) rates (O & B separately — fixes IM/JE/KY/FI!)
        s123_map = self.gram.get("cc_s123", {"O": {}, "B": {}})
        self.cc_s123_O: list[tuple[float, float] | None] = [
            (float(s123_map["O"][cc][0]), float(s123_map["O"][cc][1])) if cc in s123_map.get("O", {}) else None
            for cc in world.cc_list
        ]
        self.cc_s123_B: list[tuple[float, float] | None] = [
            (float(s123_map["B"][cc][0]), float(s123_map["B"][cc][1])) if cc in s123_map.get("B", {}) else None
            for cc in world.cc_list
        ]

        self.tok_rates: dict[str, dict] = self.gram.get("tokenizer_rates", {})

        # Exact full-10M acct_bic 4-state <other_words> masking CDFs (O/B x IBAN/non-IBAN)
        ab_ow_raw = self.gram.get("acct_bic_ow", {})
        self.ab_ow_cdf: dict[str, list[float]] = {
            k: _to_cdf_list(ab_ow_raw.get(k, fb))
            for k, fb in (
                ("O_1", [0.79628, 0.10904, 0.08240, 0.01228]),
                ("O_0", [0.81178, 0.08405, 0.09835, 0.00581]),
                ("B_1", [0.74600, 0.15371, 0.08543, 0.01487]),
                ("B_0", [0.80396, 0.09921, 0.08700, 0.00983]),
            )
        }

        # True <other_words:2> Street, Postcode & Extra (hnum/city) masking rates per country (O & B separately!)
        st_ow2_map = self.gram.get("cc_st_ow2", {"O": {}, "B": {}})
        pc_ow2_map = self.gram.get("cc_pc_ow2", {"O": {}, "B": {}})
        ex_ow2_map = self.gram.get("cc_extra_ow2", {"O": {}, "B": {}})
        self.cc_st_ow2_O: list[float] = [float(st_ow2_map.get("O", {}).get(cc, 0.0)) for cc in world.cc_list]
        self.cc_st_ow2_B: list[float] = [float(st_ow2_map.get("B", {}).get(cc, 0.0)) for cc in world.cc_list]
        self.cc_pc_ow2_O: list[float] = [float(pc_ow2_map.get("O", {}).get(cc, 0.0)) for cc in world.cc_list]
        self.cc_pc_ow2_B: list[float] = [float(pc_ow2_map.get("B", {}).get(cc, 0.0)) for cc in world.cc_list]
        self.cc_ex_ow2_O: list[float] = [float(ex_ow2_map.get("O", {}).get(cc, 0.0)) for cc in world.cc_list]
        self.cc_ex_ow2_B: list[float] = [float(ex_ow2_map.get("B", {}).get(cc, 0.0)) for cc in world.cc_list]

        kw_o = self.gram.get("kw_lens_O", self.gram["kw_lens"])
        kw_b = self.gram.get("kw_lens_B", self.gram["kw_lens"])
        self.kw_len_O: list[int] = [int(v) for v in kw_o["values"]]
        self.kw_len_O_cdf: list[float] = _to_cdf_list(kw_o["probs"])
        self.kw_len_B: list[int] = [int(v) for v in kw_b["values"]]
        self.kw_len_B_cdf: list[float] = _to_cdf_list(kw_b["probs"])

        # Role-level fallback SCPK + 4-role per-country TRUE UNMASKED SCPK (O_B, O_C, B_B, B_C)!
        self.unstr_scpk_vals: dict[str, list[tuple[bool, bool, bool, int]]] = {}
        self.unstr_scpk_cdf: dict[str, list[float]] = {}
        scpk_map = self.gram.get("unstr_scpk", {})
        for rk_full in ("O_B", "O_C", "B_B", "B_C"):
            entry = scpk_map.get(rk_full)
            if entry:
                v, c = _parse_scpk_entry(entry)
                self.unstr_scpk_vals[rk_full] = v
                self.unstr_scpk_cdf[rk_full] = c
            else:
                self.unstr_scpk_vals[rk_full] = [(True, True, True, 1)]
                self.unstr_scpk_cdf[rk_full] = [1.0]

        cc_scpk_4_raw = self.gram.get("cc_scpk_4", {})
        self.cc_scpk_vals: dict[str, list[list[tuple[bool, bool, bool, int]] | None]] = {}
        self.cc_scpk_cdf: dict[str, list[list[float] | None]] = {}
        for rk_full in ("O_B", "O_C", "B_B", "B_C"):
            r_dict = cc_scpk_4_raw.get(rk_full, {})
            v_arr: list[list[tuple[bool, bool, bool, int]] | None] = [None] * world.n_cc
            c_arr: list[list[float] | None] = [None] * world.n_cc
            for ci, cc in enumerate(world.cc_list):
                if cc in r_dict:
                    v, c = _parse_scpk_entry(r_dict[cc])
                    v_arr[ci] = v
                    c_arr[ci] = c
            self.cc_scpk_vals[rk_full] = v_arr
            self.cc_scpk_cdf[rk_full] = c_arr

        cc_rates = self.gram["cc_addr_rates"]
        self.cc_addr_list: list[tuple[float, float, float, float]] = []
        for cc in world.cc_list:
            if cc in cc_rates:
                r = cc_rates[cc]
                self.cc_addr_list.append((float(r[0]), float(r[1]), float(r[2]), float(r[3])))
            else:
                self.cc_addr_list.append((0.75, 0.70, 0.47, 0.63))

        self.cc_o_style_cdfs: list[list[float]] = [_to_cdf_list(row.tolist()) for row in world.cc_o_style]
        self.role_cfg = self.gram["role_probs"]
        self.n_fin = len(self.fin_words)
        self.n_stop = len(self.stop_words)
        self.n_ow_voc = len(self.other_words_voc)
        self.n_npats = len(self.noise_pats)
        self.n_nchr = len(self.noise_chr_vals)
        self.n_nlens_O = len(self.num_lens_O)
        self.n_nlens_B = len(self.num_lens_B)
        self.n_hnum = len(self.hnum_vals)

        self._ow_filler_words = [
            "NORTH", "SOUTH", "EAST", "WEST", "CENTRAL", "METRO", "UNIT", "SUITE", "FLOOR",
            "BLOCK", "TOWER", "PLAZA", "CENTER", "PARK", "SQUARE", "DISTRICT", "BUILDING",
            "OFFICE", "BRANCH", "CORP", "HOLDINGS", "GLOBAL", "VENTURES", "PARTNERS", "TRADING",
        ]

        # Build length-indexed Faker lookup buckets for exact customer-table skeleton realization
        self._cc_to_id: dict[str, int] = dict(world.cc_to_id)
        self._cc_names: list[str] = list(world.cc_name_en)
        self._base_pools_raw = base_pools
        self._bp_len: list[dict[str, dict[int, list[str]]]] = []
        self._glob_len: dict[str, dict[int, list[str]]] = {
            "fn": {1: ["A", "J", "M", "S", "L", "K", "D", "R"]},
            "ln": {1: ["L", "W", "M", "K", "C"]},
            "biz": {},
            "st": {},
            "ci": {},
            "pc": {},
            "kw": {L: list(v) for L, v in KW_BY_LEN.items()},
        }
        for bp in base_pools:
            loc_idx: dict[str, dict[int, list[str]]] = {}
            for fld in ("fn", "ln", "biz", "st", "ci", "pc"):
                d_loc: dict[int, list[str]] = {}
                d_g = self._glob_len[fld]
                for s_v in bp[fld]:
                    lv = len(s_v)
                    d_loc.setdefault(lv, []).append(s_v)
                    gb = d_g.setdefault(lv, [])
                    if len(gb) < 120:
                        gb.append(s_v)
                loc_idx[fld] = d_loc
            loc_idx["kw"] = {L: list(vals) for L, vals in bp["kw_by_len"].items()}
            for L, vals in bp["kw_by_len"].items():
                gb_kw = self._glob_len["kw"].setdefault(L, [])
                for wv in vals:
                    if len(gb_kw) < 120:
                        gb_kw.append(wv)
            self._bp_len.append(loc_idx)

        # Length-indexed other_words lookup (covers L=1..45 deterministically in O(1))
        ow_pool = list(dict.fromkeys(self.other_words_voc + self._ow_filler_words))
        self._ow_by_len: dict[int, list[str]] = {}
        for w in ow_pool:
            b = self._ow_by_len.setdefault(len(w), [])
            if len(b) < 60:
                b.append(w)
        n_owp = len(ow_pool)
        for i_w in range(min(n_owp, 140)):
            w1 = ow_pool[i_w]
            for j_w in range(min(n_owp, 140)):
                cand2 = f"{w1} {ow_pool[(i_w * 7 + j_w) % n_owp]}"
                l2 = len(cand2)
                if l2 <= 45:
                    b2 = self._ow_by_len.setdefault(l2, [])
                    if len(b2) < 40:
                        b2.append(cand2)
        for i_w in range(1, 52):
            if i_w not in self._ow_by_len:
                w1 = ow_pool[i_w % n_owp]
                while len(w1) < i_w:
                    w2 = ow_pool[(len(w1) * 11 + i_w) % n_owp]
                    if len(w1) + 1 + len(w2) <= i_w:
                        w1 = f"{w1} {w2}"
                    else:
                        rem = i_w - len(w1)
                        w1 = (w1 + " " + w2[: rem - 1]) if rem >= 2 else (w1 + "X")
                self._ow_by_len[i_w] = [w1[:i_w]]

        # Load top-N customer-table ordering text skeletons (zero customer names/accounts stored)
        # Each entry: (token skeleton, word-noise prob, char-mix target or None).
        # v32: target = (length, letters, spaces, digits, punct) of the real account's base DETAILS (counts only).
        self.o_skel_by_cell: dict[tuple[int, int], list[tuple[str, float, tuple | None]]] = {}
        skel_npz_path = ref_dir / "world_o_skeletons.npz"
        if skel_npz_path.is_file():
            with np.load(skel_npz_path, allow_pickle=False) as sz:
                if "tok_lz" in sz.files:
                    uniq_toks = lzma.decompress(bytes(sz["tok_lz"])).decode("utf-8").split("\x00")
                    n_sk = len(sz["bi"])
                    tgt_l = [tuple(t) if t[0] > 0 else None for t in sz["tgt"].tolist()] if "tgt" in sz.files else [None] * n_sk
                    for bi, is_b, tid, pwn_pct, tg in zip(
                        sz["bi"].tolist(), sz["is_b"].tolist(), sz["tid"].tolist(), sz["pwn"].tolist(), tgt_l
                    ):
                        self.o_skel_by_cell.setdefault((bi, is_b), []).append((uniq_toks[tid], pwn_pct * 0.01, tg))
                else:
                    sk_items = json.loads(lzma.decompress(bytes(sz["lzma_blob"])))
                    for bi, is_b, _cnt, ctok, p_wn in sk_items:
                        self.o_skel_by_cell.setdefault((int(bi), int(is_b)), []).append((str(ctok), float(p_wn), None))

        # v36: real row-share histograms of ordering text features (gen/text_calib.py bins; counts only)
        self.o_text_target = None
        self.b_text_target = None
        self._row_herds: dict = {}
        self.n_rows_total = 1_000_000
        tt_path = ref_dir / "world_text_targets.json"
        if tt_path.is_file():
            with open(tt_path, "r", encoding="utf-8") as f_tt:
                tt = json.load(f_tt)
            if tt.get("n_bins") == _TC.N_BINS:
                self.o_text_target = tt["ordering"]
                self.b_text_target = tt.get("beneficiary")

        # v40: append rare-length tail items after the pool_size stratified items (own RNG stream). Normal draws
        # (indices < pool_size) never reach them; only herding candidates do, when the real histograms ask.
        # v41: only lengths with >= 3 expected real rows per 1M (per side), so herding cannot place lengths a
        # 1M real sample almost never contains.
        tail_rng = np.random.default_rng(seed + 4040)
        fld_tag = {"fn": "first_name", "ln": "last_name", "biz": "business", "st": "street", "ci": "city"}
        for plist, tgt in ((self.cc_pools_O, self.o_text_target), (self.cc_pools_B, self.b_text_target)):
            ok_lens: dict[str, set | None] = {}
            for fld, tag in fld_tag.items():
                if tgt is None or f"len[{tag}]" not in _TC.OFFS:
                    ok_lens[fld] = None
                    continue
                o_b = _TC.OFFS[f"len[{tag}]"]
                cap_b = dict(_TC.GROUPS)[f"len[{tag}]"] - 1
                ok_lens[fld] = {L for L in range(cap_b) if tgt[o_b + L] >= 3e-6}
            short_map: dict[str, dict[int, list]] = {f: {} for f in TAIL_RANGES}
            for pool_d in plist:
                for f in TAIL_RANGES:
                    for x in pool_d[f]:
                        lx = len(x)
                        if lx <= 6:
                            short_map[f].setdefault(lx, []).append(x)
            for pool_d in plist:
                for fld, (lo_t, hi_t) in TAIL_RANGES.items():
                    tl_items = _make_len_tails(pool_d[fld], lo_t, hi_t, tail_rng, TAIL_MAX, short_map[fld])
                    if ok_lens[fld] is not None:
                        tl_items = [x for x in tl_items if len(x) in ok_lens[fld]]
                    pool_d[fld] = list(pool_d[fld]) + tl_items

        # v46: the unstructured <other_words> length tables were trimmed (ordering <= 52, beneficiary <= 48, real up
        # to ~75). Extend each with the held-out real tail, scaled to the table where the two overlap.
        for side, tgt in (("O", self.o_text_target), ("B", self.b_text_target)):
            if tgt is None or "len[other_words]" not in _TC.OFFS:
                continue
            vals = self.ow_unstr_O if side == "O" else self.ow_unstr_B
            cdf = self.ow_unstr_O_cdf if side == "O" else self.ow_unstr_B_cdf
            probs = [cdf[0]] + [cdf[i] - cdf[i - 1] for i in range(1, len(cdf))]
            pm = dict(zip(vals, probs))
            o_b = _TC.OFFS["len[other_words]"]
            cap_b = dict(_TC.GROUPS)["len[other_words]"] - 1
            vmax = max(vals)
            ov = [L for L in range(max(3, vmax - 7), vmax + 1) if L in pm and tgt[o_b + L] > 0]
            if not ov:
                continue
            r = sum(pm[L] for L in ov) / sum(tgt[o_b + L] for L in ov)
            new = {L: r * tgt[o_b + L] for L in range(vmax + 1, cap_b) if tgt[o_b + L] >= 3e-6}
            if not new:
                continue
            v2 = list(vals) + list(new.keys())
            c2 = _to_cdf_list(probs + list(new.values()))
            if side == "O":
                self.ow_unstr_O, self.ow_unstr_O_cdf = v2, c2
            else:
                self.ow_unstr_B, self.ow_unstr_B_cdf = v2, c2

    def _render_ord_row(self, ad: str, at: str, bd: str, bt: str, md: int, is_b: bool,
                        u_noise: float, u_pat: float, seed: int) -> tuple[str, str]:
        """One ordering row exactly as render_ordering_chunk would emit it."""
        if md < 2:
            return bd, bt
        if md >= 10:
            same_ln = md >= 110
            p_n = ((md - 110) if same_ln else (md - 10)) * 0.01
            return self._finalize_unstructured(ad, at, bd, bt, u_noise, p_n, u_pat, seed,
                                               same_line_noise=same_ln, word_only=True)
        if md == 3:
            p_n = 1.0
        else:
            p_n = max(0.0, (self.role_cfg["O_B" if is_b else "O_C"]["has_noise_line"] - 0.265) / 0.735)
        return self._finalize_unstructured(ad, at, bd, bt, u_noise, p_n, u_pat, seed)

    def _render_ord_acct_draws(self, ad, at, bd, bt, md, is_b, n_draw, rng_c, out_d, out_t) -> int:
        """Append expected per-row renders of one ordering account while preserving exact rng_c draw order."""
        nd = 1 if md < 2 else n_draw
        us = rng_c.random((nd, 2)).tolist()
        sds = rng_c.integers(1, 0x7FFFFFFF, size=nd).tolist()
        for k in range(nd):
            d, t = self._render_ord_row(ad, at, bd, bt, md, is_b, us[k][0], us[k][1], sds[k])
            out_d.append(d)
            out_t.append(t)
        return nd

    def _target_herd_ordering(self, o_acct_strs, ob_list, ot_list, oc_list, o_acct_vol, skel_matched,
                              acct_det, acct_tok, body_det, body_tok, modes) -> None:
        """v36 target herding: heavy non-skeleton ordering accounts choose among model candidates so that
        ALL rows together match the real population histograms of row-level text features (char classes,
        words, lines, tag counts and tag lengths). The fixed part (skeleton and small accounts) is measured
        from their own renders, so the heavy accounts absorb the rest of the model's bias."""
        # v47: herd non-skeleton ordering accounts down to 6 rows (was 15), 16 candidates (was 24), so many more
        # ordering rows can reach the rare-length tails added in v40/v41.
        herd_min, n_cand, n_draw, floor = 6, 16, 3, 200.0
        vol = o_acct_vol.astype(np.float64)
        n_rows = float(vol.sum())
        herd_mask = (o_acct_vol >= herd_min) & (~skel_matched)
        heavy_ids = np.where(herd_mask)[0]
        if len(heavy_ids) < 8:
            return
        heavy_ids = heavy_ids[np.argsort(-o_acct_vol[heavy_ids], kind="mergesort")]
        rng_c = np.random.default_rng(20260401 + 3636)
        bic_list = self.world.bic_list
        bank_is_iban = self.world.bank_is_iban.tolist()

        # Fixed part: every non-herded account's expected rows (batched through Polars bins_long)
        F = np.zeros(_TC.N_BINS, dtype=np.float64)
        fx_d: list[str] = []
        fx_t: list[str] = []
        fx_w: list[float] = []

        def _flush_fixed() -> None:
            if not fx_d:
                return
            er, eb = _TC.bins_long(fx_d, fx_t)
            np.add.at(F, eb, np.asarray(fx_w, dtype=np.float64)[er])
            fx_d.clear()
            fx_t.clear()
            fx_w.clear()

        for aid in np.where(~herd_mask & (o_acct_vol > 0))[0].tolist():
            v = float(vol[aid])
            nd = int(min(n_draw, max(1, o_acct_vol[aid])))
            nd_eff = self._render_ord_acct_draws(
                acct_det[aid], acct_tok[aid], body_det[aid], body_tok[aid],
                int(modes[aid]), bool(ot_list[aid]), nd, rng_c, fx_d, fx_t)
            fx_w.extend([v / nd_eff] * nd_eff)
            if len(fx_d) >= 100_000:
                _flush_fixed()
        _flush_fixed()
        T_all = [x * n_rows for x in self.o_text_target]
        T = np.asarray(T_all, dtype=np.float64) - F
        w = np.asarray(_TC.weight_vector(T_all, floor), dtype=np.float64)

        # Candidates for herded accounts (current text kept as candidate 0), batched in blocks of 2000 accounts
        p_perm_noise = 0.265
        ps = self.pool_size
        cand_txt: list = []
        cand_idx: list = []
        cand_val: list = []
        heavy_l = heavy_ids.tolist()
        batch_h = 2000
        for h0 in range(0, len(heavy_l), batch_h):
            h_chunk = heavy_l[h0:h0 + batch_h]
            cd_d: list[str] = []
            cd_t: list[str] = []
            cd_slot: list[int] = []
            cd_w: list[float] = []
            for h_loc, aid in enumerate(h_chunk):
                bi = ob_list[aid]
                is_b = bool(ot_list[aid])
                v = float(vol[aid])
                txts = [(acct_det[aid], acct_tok[aid], body_det[aid], body_tok[aid], int(modes[aid]))]
                u_c = rng_c.random((n_cand - 1, 17)).tolist()
                up_c = rng_c.random(n_cand - 1).tolist()
                pr_c = _cand_profiles(rng_c, n_cand - 1, ps, np.int64).tolist()
                sd_c = rng_c.integers(1, 0x7FFFFFFF, size=n_cand - 1, dtype=np.int64).tolist()
                for k in range(n_cand - 1):
                    ad, at, bd, bt, md = self._build_party_base(
                        role_key="O_B" if is_b else "O_C", addr_cc_id=oc_list[aid], bank_cc_id=oc_list[aid],
                        is_B=is_b, bic_str=bic_list[bi], acct_body=o_acct_strs[aid][6:],
                        is_iban=bool(bank_is_iban[bi]), prof_idxs=tuple(pr_c[k]), u_tuple=tuple(u_c[k]),
                        r_seed_int=sd_c[k])
                    txts.append((ad, at, bd, bt, 3 if (md == 2 and up_c[k] < p_perm_noise) else md))
                base_s = h_loc * n_cand
                for k, (ad, at, bd, bt, md) in enumerate(txts):
                    nd_eff = self._render_ord_acct_draws(ad, at, bd, bt, md, is_b, n_draw, rng_c, cd_d, cd_t)
                    cd_slot.extend([base_s + k] * nd_eff)
                    cd_w.extend([v / nd_eff] * nd_eff)
                cand_txt.append(txts)
            er, eb = _TC.bins_long(cd_d, cd_t)
            n_slots = len(h_chunk) * n_cand
            if len(er):
                slots_e = np.asarray(cd_slot, dtype=np.int64)[er]
                ws_e = np.asarray(cd_w, dtype=np.float64)[er]
                keys = slots_e * _TC.N_BINS + eb
                order = np.argsort(keys)
                ks = keys[order]
                ws = ws_e[order]
                is_new = np.empty(len(ks), dtype=bool)
                is_new[0] = True
                is_new[1:] = ks[1:] != ks[:-1]
                starts = np.flatnonzero(is_new)
                uk = ks[starts]
                sums = np.add.reduceat(ws, starts)
                uslot = uk // _TC.N_BINS
                ubin = uk % _TC.N_BINS
                sb = np.searchsorted(uslot, np.arange(n_slots + 1))
            else:
                ubin = np.empty(0, dtype=np.int64)
                sums = np.empty(0, dtype=np.float64)
                sb = np.zeros(n_slots + 1, dtype=np.int64)
            for h_loc in range(len(h_chunk)):
                base_s = h_loc * n_cand
                ci_l, cv_l = [], []
                for k in range(n_cand):
                    s0, s1 = int(sb[base_s + k]), int(sb[base_s + k + 1])
                    ci_l.append(ubin[s0:s1])
                    cv_l.append(sums[s0:s1])
                cand_idx.append(ci_l)
                cand_val.append(cv_l)

        # Greedy herding toward the residual target, then coordinate-descent polishing
        S = np.zeros(_TC.N_BINS, dtype=np.float64)
        n_h = len(heavy_ids)
        V_h = float(vol[heavy_ids].sum())
        placed = 0.0
        chosen = [0] * n_h
        for h in range(n_h):
            v = float(vol[heavy_ids[h]])
            frac = (placed + v) / V_h
            best, best_sc = 0, 1e300
            for k in range(len(cand_idx[h])):
                ix = cand_idx[h][k]
                a = cand_val[h][k]
                sc = float(np.dot(w[ix], a * (2.0 * (S[ix] - frac * T[ix]) + a)))
                if sc < best_sc:
                    best, best_sc = k, sc
            chosen[h] = best
            S[cand_idx[h][best]] += cand_val[h][best]
            placed += v
        for _ in range(6):
            n_changed = 0
            for h in range(n_h):
                old_k = chosen[h]
                S[cand_idx[h][old_k]] -= cand_val[h][old_k]
                best, best_sc = old_k, 1e300
                for k in range(len(cand_idx[h])):
                    ix = cand_idx[h][k]
                    a = cand_val[h][k]
                    sc = float(np.dot(w[ix], a * (2.0 * (S[ix] - T[ix]) + a)))
                    if sc < best_sc:
                        best, best_sc = k, sc
                chosen[h] = best
                n_changed += best != old_k
                S[cand_idx[h][best]] += cand_val[h][best]
            if n_changed == 0:
                break
        for h, aid in enumerate(heavy_ids.tolist()):
            ad, at, bd, bt, md = cand_txt[h][chosen[h]]
            acct_det[aid], acct_tok[aid], body_det[aid], body_tok[aid] = ad, at, bd, bt
            modes[aid] = md
        cand_txt.clear()
        cand_idx.clear()
        cand_val.clear()
        gc.collect()

    def _make_kw_fallback(self, target_len: int, salt: int) -> str:
        words = self._ow_filler_words
        n_w = len(words)
        out = words[salt % n_w]
        k = 1
        while len(out) < target_len:
            w = words[(salt * 7 + k * 13) % n_w]
            if len(out) + 1 + len(w) <= target_len:
                out = f"{out} {w}"
            else:
                rem = target_len - len(out)
                out = (out + " " + w[: rem - 1]) if rem >= 2 else (out + "S")
            k += 1
        return out[:target_len]

    def _pick_exact_len(self, loc_id: int, field: str, target_len: int, salt: int) -> str:
        """Pick or compose an exact-length synthetic word/phrase from Faker pools."""
        if target_len <= 0:
            return ""
        loc_bkt = self._bp_len[loc_id][field].get(target_len)
        if loc_bkt:
            return loc_bkt[salt % len(loc_bkt)]
        glob_bkt = self._glob_len[field].get(target_len)
        if glob_bkt:
            return glob_bkt[salt % len(glob_bkt)]
        if field == "kw":
            return self._make_kw_fallback(target_len, salt)
        if field == "pc":
            return _fill_mask_digits("9" * target_len, salt + 17)
        raw_list = self._base_pools_raw[loc_id].get(field) or self._glob_len[field].get(6) or self._ow_filler_words
        n_rl = len(raw_list)
        out = raw_list[salt % n_rl]
        k = 1
        while len(out) < target_len and k < 8:
            w = raw_list[(salt * 5 + k * 13) % n_rl]
            out = f"{out} {w}"
            k += 1
        if len(out) >= target_len:
            res = out[:target_len]
            if res.endswith(" "):
                res = res[:-1] + "X"
            return res
        return out + ("X" * (target_len - len(out)))

    def _pick_ow_exact(self, target_len: int, salt: int) -> str:
        bkt = self._ow_by_len.get(target_len)
        if bkt:
            return bkt[salt % len(bkt)]
        n_ow = self.n_ow_voc
        out = self.other_words_voc[salt % n_ow]
        k = 1
        while len(out) < target_len:
            w = self.other_words_voc[(salt * 7 + k * 17) % n_ow]
            if len(out) + 1 + len(w) <= target_len:
                out = f"{out} {w}"
            else:
                rem = target_len - len(out)
                out = (out + " " + w[: rem - 1]) if rem >= 2 else (out + "X")
            k += 1
        res = out[:target_len]
        return (res[:-1] + "X") if res.endswith(" ") else res

    def _fill_skeleton_line(self, line: str, bank_loc_id: int, salt: int) -> tuple[str, str]:
        """Realize one tokenized line with fresh synthetic length-exact Faker strings."""
        segs = _split_skeleton_line(line)
        d_parts: list[str] = []
        t_parts: list[str] = []
        x = (salt ^ 0x5A5A5A5A) & 0x7FFFFFFF
        for idx, (is_tag, content) in enumerate(segs):
            if not is_tag:
                d_parts.append(content)
                t_parts.append(content)
                continue
            x = (x * 1103515245 + 12345 + idx) & 0x7FFFFFFF
            if content.startswith("business:"):
                tl = int(content[9:])
                s = self._pick_exact_len(bank_loc_id, "biz", tl, x)
                d_parts.append(s)
                t_parts.append(f"<business:{len(s)}>")
            elif content.startswith("first_name:"):
                tl = int(content[11:])
                s = self._pick_exact_len(bank_loc_id, "fn", tl, x)
                d_parts.append(s)
                t_parts.append(f"<first_name:{len(s)}>")
            elif content.startswith("last_name:"):
                tl = int(content[10:])
                s = self._pick_exact_len(bank_loc_id, "ln", tl, x)
                d_parts.append(s)
                t_parts.append(f"<last_name:{len(s)}>")
            elif content.startswith("company_keyword:"):
                tl = int(content[16:])
                s = self._pick_exact_len(bank_loc_id, "kw", tl, x)
                d_parts.append(s)
                t_parts.append(f"<company_keyword:{len(s)}>")
            elif content.startswith("street:"):
                tl = int(content[7:])
                s = self._pick_exact_len(bank_loc_id, "st", tl, x)
                d_parts.append(s)
                t_parts.append(f"<street:{len(s)}>")
            elif content.startswith("city:"):
                parts = content.split(":")
                cc_tag = parts[1]
                tl = int(parts[2])
                cid = self._cc_to_id.get(cc_tag, -1)
                loc_c = self.loc_to_id[self.world.cc_locale[cid]] if cid >= 0 else bank_loc_id
                s = self._pick_exact_len(loc_c, "ci", tl, x)
                d_parts.append(s)
                t_parts.append(f"<city:{cc_tag}:{len(s)}>")
            elif content.startswith("post_code:"):
                parts = content.split(":")
                cc_tag = parts[1]
                tl = int(parts[2])
                cid = self._cc_to_id.get(cc_tag, -1)
                loc_c = self.loc_to_id[self.world.cc_locale[cid]] if cid >= 0 else bank_loc_id
                s = self._pick_exact_len(loc_c, "pc", tl, x)
                d_parts.append(s)
                t_parts.append(f"<post_code:{cc_tag}:{len(s)}>")
            elif content.startswith("country_code:"):
                cc_tag = content[13:]
                d_parts.append(cc_tag)
                t_parts.append(f"<country_code:{cc_tag}>")
            elif content.startswith("country_name:"):
                parts = content.split(":")
                cc_tag = parts[1]
                cid = self._cc_to_id.get(cc_tag, -1)
                cname = self._cc_names[cid] if cid >= 0 else cc_tag
                d_parts.append(cname)
                t_parts.append(f"<{content}>")
            elif content.startswith("other_words:"):
                tl = int(content[12:])
                s = self._pick_ow_exact(tl, x)
                d_parts.append(s)
                t_parts.append(f"<other_words:{len(s)}>")
            elif content.startswith("chr:"):
                mk = content[4:]
                s = _fill_mask_digits(mk, x)
                d_parts.append(s)
                t_parts.append(f"<chr:{mk}>")
            elif content.startswith("numerical:"):
                nl = int(content[10:])
                if nl <= 0:
                    s = ""
                else:
                    lo = 10 ** (nl - 1) if nl > 1 else 0
                    hi = (10 ** nl) - 1
                    s = str(lo + (x % max(1, hi - lo + 1)))
                d_parts.append(s)
                t_parts.append(f"<numerical:{len(s)}>")
            elif content.startswith("separator:"):
                sep_s = content[10:]
                d_parts.append(sep_s)
                t_parts.append(f"<separator:{sep_s}>")
            else:
                d_parts.append("")
                t_parts.append(f"<{content}>")
        return "".join(d_parts), "".join(t_parts)

    def _build_party_from_skeleton(
        self,
        clean_tok: str,
        p_word_noise: float,
        addr_cc_id: int,
        bic_str: str,
        acct_body: str,
        is_iban: bool,
        salt: int,
    ) -> tuple[str, str, str, str, int]:
        """Build synthetic ordering party matching a top customer-table skeleton with fresh Faker values."""
        lines = clean_tok.split("\n")
        bank_loc_id = self.loc_to_id[self.world.cc_locale[addr_cc_id]]

        # 1. Bare BIC
        if len(lines) == 1 and ("<business:" not in clean_tok) and ("<first_name:" not in clean_tok) and ("<other_words:" not in clean_tok) and (not clean_tok.startswith("/")):
            return "", "", bic_str, f"<chr:{_mask_chr(bic_str)}>", 0

        # 1b. Glued account masked as <other_words:L>1/... (real DETAILS has acct_det + "\n1/...")
        glued_m = re.match(r"^<other_words:(\d+)>(1/.*)$", clean_tok, re.DOTALL)
        if glued_m:
            has_acct_line = True
            acct_det, acct_tok = _acct_to_token(acct_body, is_iban, False)
            rest_tok = glued_m.group(2)
            body_lines = rest_tok.split("\n")
            is_glued = True
        else:
            is_glued = False
            # 2. Leading account line if present
            has_acct_line = lines[0].startswith("/") and ("<iban:" in lines[0] or "<chr:" in lines[0])
            if has_acct_line:
                dbl = lines[0].startswith("/<separator:/>")
                acct_det, acct_tok = _acct_to_token(acct_body, is_iban, dbl)
                body_lines = lines[1:]
            else:
                acct_det, acct_tok = "", ""
                body_lines = lines

        # 3. Acct + BIC (only 1 non-acct line, no name/address tags)
        if (not is_glued) and has_acct_line and len(body_lines) == 1:
            bl0 = body_lines[0]
            if (
                ("<business:" not in bl0) and ("<first_name:" not in bl0) and ("<last_name:" not in bl0)
                and ("<street:" not in bl0) and ("<city:" not in bl0) and ("<country_" not in bl0)
                and ("<company_keyword:" not in bl0) and ("<numerical:" not in bl0) and ("<post_code:" not in bl0)
            ):
                bt_line = f"<other_words:{len(bic_str)}>" if bl0.startswith("<other_words:") else f"<chr:{_mask_chr(bic_str)}>"
                return "", "", f"{acct_det}\n{bic_str}", f"{acct_tok}\n{bt_line}", 1

        # 4. Structured 1/2/3/ detection (including masked-1/ <other_words:L> before \n2/ or \n3/)
        is_123 = is_glued or any(bl.startswith(("1/", "2/", "3/")) for bl in body_lines)
        bd_list: list[str] = []
        bt_list: list[str] = []
        cc_str = self.world.cc_list[addr_cc_id]
        n_bl = len(body_lines)
        for l_idx, bl in enumerate(body_lines):
            if is_123:
                ow_m = re.fullmatch(r"<other_words:(\d+)>", bl)
                if ow_m:
                    tl = int(ow_m.group(1))
                    if l_idx == 0 and has_acct_line and tl >= 4:
                        # Line 1 masked as <other_words:L> in TOKENS -> "1/<biz>" of exact length L in DETAILS!
                        ld = "1/" + self._pick_exact_len(bank_loc_id, "biz", tl - 2, salt + 19)
                        bd_list.append(ld)
                        bt_list.append(f"<other_words:{len(ld)}>")
                        continue
                    if l_idx == n_bl - 1 and tl >= 7:
                        # Line 3 masked as <other_words:L> in TOKENS -> "3/<CC>/<CITY>" of exact length L in DETAILS!
                        ld = f"3/{cc_str}/" + self._pick_exact_len(bank_loc_id, "ci", tl - 5, salt + 43)
                        bd_list.append(ld)
                        bt_list.append(f"<other_words:{len(ld)}>")
                        continue
            ld, lt = self._fill_skeleton_line(bl, bank_loc_id, salt + l_idx * 97)
            bd_list.append(ld)
            bt_list.append(lt)
        body_det = "\n".join(bd_list)
        body_tok = "\n".join(bt_list)

        # Structured 1/2/3/: MT103 4-line wrap/truncation, zero 35-char continuous wrap, zero noise
        if is_123:
            l1_wrapped = False
            bd_out: list[str] = []
            bt_out: list[str] = []
            for ld, lt in zip(bd_list, bt_list):
                if ld.startswith("1/") and len(ld) > 35:
                    b1 = ld[2:]
                    bd_out.append(f"1/{b1[:33]}\n1/{b1[33:66]}")
                    bt_out.append(f"<line_break:33>{lt}")
                    l1_wrapped = True
                elif ld.startswith("2/") and len(ld) > 35:
                    b2 = ld[2:]
                    if l1_wrapped:
                        bd_out.append(f"2/{b2[:33]}")
                        bt_out.append(f"<truncation:33>{lt}")
                    else:
                        bd_out.append(f"2/{b2[:33]}\n{b2[33:66]}")
                        bt_out.append(f"<line_break:33>{lt}")
                elif ld:
                    bd_out.append(ld)
                    bt_out.append(lt)
                else:
                    bt_out.append(lt)
            body_det = "\n".join(bd_out)
            body_tok = "\n".join(bt_out)
            if is_glued:
                full_d = f"{acct_det}\n{body_det}"
                full_t = f"<other_words:{len(acct_det) + 1}>{body_tok}"
                return "", "", full_d, full_t, 1
            full_d = f"{acct_det}\n{body_det}" if acct_det else body_det
            full_t = f"{acct_tok}\n{body_tok}" if acct_tok else body_tok
            return "", "", full_d, full_t, 1

        # Unstructured skeleton: omit empty trailing <numerical:0> newline from DETAILS while keeping TOKENS exact!
        bd_nonempty = [ld for ld in bd_list if ld]
        body_det = "\n".join(bd_nonempty) if bd_nonempty else "\n".join(bd_list)
        body_tok = "\n".join(bt_list)
        pn_pct = min(99, max(0, int(round(p_word_noise * 100.0))))
        same_line_tail = (
            len(body_lines) >= 2
            and body_lines[-1].startswith(("<numerical:", "<chr:"))
            and body_lines[-1] != "<numerical:0>"
        )
        md = (110 + pn_pct) if same_line_tail else (10 + pn_pct)
        return acct_det, acct_tok, body_det, body_tok, md

    def _make_noise_line(self, r_u: float, r_int: int, is_ord: bool = True, word_only: bool = False) -> tuple[str, str]:
        x = r_int
        if word_only:
            p_idx = bisect_right(self.word_noise_pat_cdf, min(0.999999, r_u))
            if p_idx >= self.n_wnpats:
                p_idx = self.n_wnpats - 1
            pat = self.word_noise_pats[p_idx]
        elif r_u >= 0.9957:
            # Untruncated long noise tail (k=5..8 words, 0.43% lost by top-500 combinatorics; max 1 numerical!)
            u_k = (r_u - 0.9957) / 0.0043
            k_len = 5 if u_k < 0.419 else (6 if u_k < 0.768 else (7 if u_k < 0.954 else 8))
            pat: list[str] = []
            has_num = False
            for _ in range(k_len):
                x = (x * 1103515245 + 12345) & 0x7FFFFFFF
                u_t = (x % 1000) * 0.001
                if u_t < 0.435:
                    pat.append("stop_word")
                elif u_t < 0.700:
                    pat.append("finance_word")
                elif u_t < 0.895:
                    pat.append("other_word")
                elif u_t < 0.965 or has_num:
                    pat.append("chr")
                else:
                    pat.append("numerical")
                    has_num = True
        else:
            p_idx = bisect_right(self.noise_pat_cdf, r_u / 0.9957)
            if p_idx >= self.n_npats:
                p_idx = self.n_npats - 1
            pat = self.noise_pats[p_idx]

        d_parts: list[str] = []
        t_parts: list[str] = []
        for tag in pat:
            x = (x * 1103515245 + 12345) & 0x7FFFFFFF
            if tag == "finance_word":
                w = self.fin_words[x % self.n_fin]
                d_parts.append(w.upper())
                t_parts.append(f"<finance_word:{w}>")
            elif tag == "stop_word":
                w = self.stop_words[x % self.n_stop]
                d_parts.append(w.upper())
                t_parts.append(f"<stop_word:{w}>")
            elif tag == "other_word":
                w = self.other_words_voc[x % self.n_ow_voc]
                d_parts.append(w)
                t_parts.append(f"<other_word:{len(w)}>")
            elif tag == "numerical":
                u2 = (x % 10000) * 0.0001
                if is_ord:
                    ni = bisect_right(self.num_len_O_cdf, u2)
                    nl = self.num_lens_O[min(ni, self.n_nlens_O - 1)]
                else:
                    ni = bisect_right(self.num_len_B_cdf, u2)
                    nl = self.num_lens_B[min(ni, self.n_nlens_B - 1)]
                if nl <= 0:
                    d_parts.append("")
                    t_parts.append("<numerical:0>")
                else:
                    x = (x * 1103515245 + 12345) & 0x7FFFFFFF
                    lo = 10 ** (nl - 1) if nl > 1 else 0
                    hi = (10 ** nl) - 1
                    num_s = str(lo + (x % max(1, hi - lo + 1)))
                    d_parts.append(num_s)
                    t_parts.append(f"<numerical:{len(num_s)}>")
            else:
                u2 = (x % 10000) * 0.0001
                ci = bisect_right(self.noise_chr_cdf, u2)
                if ci >= self.n_nchr:
                    ci = self.n_nchr - 1
                mk = self.noise_chr_vals[ci]
                x = (x * 1103515245 + 12345) & 0x7FFFFFFF
                lit = _fill_mask_digits(mk, x)
                d_parts.append(lit)
                t_parts.append(f"<chr:{mk}>")
        return " ".join(d_parts), " ".join(t_parts)

    def _build_party_base(
        self,
        role_key: str,
        addr_cc_id: int,
        bank_cc_id: int,
        is_B: int,
        bic_str: str,
        acct_body: str,
        is_iban: bool,
        prof_idxs: tuple[int, int, int, int, int, int, int, int],
        u_tuple: tuple[float, ...],
        r_seed_int: int,
    ) -> tuple[str, str, str, str, int]:
        cfg = self.role_cfg[role_key]
        tr = self.tok_rates.get(role_key, {})
        is_ord = role_key[0] == "O"
        u0, u1, u2, u3, u4, u5, u6, u7, u8, u9, u10, u11, u12, u13, u14, u15, u16 = u_tuple

        # 1. Style decision
        if is_ord:
            st_code = bisect_right(self.cc_o_style_cdfs[bank_cc_id], u0)
            if st_code >= 5:
                st_code = 4
            if st_code == 0:
                return "", "", bic_str, f"<chr:{_mask_chr(bic_str)}>", 0
            if st_code == 1:
                dbl = u1 < cfg["acct_bic_dbl"]
                a_det, a_tok = _acct_to_token(acct_body, is_iban, dbl)
                u_ab = (((r_seed_int * 2654435761) >> 8) & 0xFFFF) / 65536.0
                ab_st = bisect_right(self.ab_ow_cdf["O_1" if is_iban else "O_0"], u_ab)
                if ab_st >= 4:
                    ab_st = 3
                l1_t = f"<other_words:{len(a_det)}>" if (ab_st >= 2) else a_tok
                l2_t = f"<other_words:{len(bic_str)}>" if (ab_st & 1) else f"<chr:{_mask_chr(bic_str)}>"
                return "", "", f"{a_det}\n{bic_str}", f"{l1_t}\n{l2_t}", 0
            is_123 = st_code == 3
            has_acct = (st_code != 2) and (not is_123 or u1 < tr.get("s123_has_acct", 0.968))
        else:
            p_bare = cfg["bare_bic"]
            p_ab = cfg["acct_bic"]
            if u0 < p_bare:
                return "", "", bic_str, f"<chr:{_mask_chr(bic_str)}>", 0
            if u0 < p_bare + p_ab:
                dbl = u1 < cfg["acct_bic_dbl"]
                a_det, a_tok = _acct_to_token(acct_body, is_iban, dbl)
                u_ab = (((r_seed_int * 2654435761) >> 8) & 0xFFFF) / 65536.0
                ab_st = bisect_right(self.ab_ow_cdf["B_1" if is_iban else "B_0"], u_ab)
                if ab_st >= 4:
                    ab_st = 3
                l1_t = f"<other_words:{len(a_det)}>" if (ab_st >= 2) else a_tok
                l2_t = f"<other_words:{len(bic_str)}>" if (ab_st & 1) else f"<chr:{_mask_chr(bic_str)}>"
                return "", "", f"{a_det}\n{bic_str}", f"{l1_t}\n{l2_t}", 0
            is_123 = u13 < cfg["struct_123"]
            p_ha = tr.get("s123_has_acct", 0.960) if is_123 else cfg["has_acct_line"]
            if is_iban:
                p_ha -= 0.0021
            has_acct = u1 < p_ha

        # 2. Strictly role-separated exact stratified per-country Faker pool
        pool = (self.cc_pools_O if is_ord else self.cc_pools_B)[addr_cc_id]
        is_zh = pool["is_zh"]
        cc_str = self.world.cc_list[addr_cc_id]
        cc_name = self.world.cc_name_en[addr_cc_id]

        i_fn, i_ln, i_fn2, i_ln2, i_biz, i_kw, i_st, i_ci = prof_idxs
        ps = self.pool_size
        # v40: indices >= ps address the rare-length tail (falls back to % ps when the tail is shorter)
        p_fn, p_ln, p_biz, p_st, p_ci = pool["fn"], pool["ln"], pool["biz"], pool["st"], pool["ci"]
        fn = p_fn[i_fn] if i_fn < len(p_fn) else p_fn[i_fn % ps]
        ln = p_ln[i_ln] if i_ln < len(p_ln) else p_ln[i_ln % ps]
        fn2 = p_fn[i_fn2] if i_fn2 < len(p_fn) else p_fn[i_fn2 % ps]
        ln2 = p_ln[i_ln2] if i_ln2 < len(p_ln) else p_ln[i_ln2 % ps]
        biz = p_biz[i_biz] if i_biz < len(p_biz) else p_biz[i_biz % ps]
        bk_stem, _ = pool["biz_kw"][i_biz % ps]
        kw_by_len = pool["kw_by_len"]
        st = p_st[i_st] if i_st < len(p_st) else p_st[i_st % ps]
        ci = p_ci[i_ci] if i_ci < len(p_ci) else p_ci[i_ci % ps]
        pc = pool["pc"][((i_ci % ps) * 7 + (i_st % ps)) % ps]

        # 3. Account line
        dbl = u2 < cfg["double_slash"]
        acct_det, acct_tok = _acct_to_token(acct_body, is_iban, dbl) if has_acct else ("", "")

        ow_vals, ow_cdf = (self.ow_unstr_O, self.ow_unstr_O_cdf) if is_ord else (self.ow_unstr_B, self.ow_unstr_B_cdf)

        # Deterministic sub-rolls from r_seed_int (+ volume-balanced u16 for <other_words:L> length!)
        s1 = (r_seed_int * 1103515245 + 12345) & 0x7FFFFFFF
        s2 = (s1 * 1103515245 + 12345) & 0x7FFFFFFF
        s3 = (s2 * 1103515245 + 12345) & 0x7FFFFFFF
        s4 = (s3 * 1103515245 + 12345) & 0x7FFFFFFF
        u_ow_nm = u16
        u_st_m = (s2 & 0xFFFF) / 65536.0
        u_mid_m = (s3 & 0xFFFF) / 65536.0
        u_tail_m = (s4 & 0xFFFF) / 65536.0

        # 4. Name block (0% B/C contamination, genuine Faker names in DETAILS!)
        nd = cfg["name_dist"]
        is_biz_only = False
        if is_B:
            p_oth = nd["other_only"]
            p_kw_cc = (self.cc_has_kw_O if is_ord else self.cc_has_kw_B)[addr_cc_id]
            if p_kw_cc is not None:
                p_kw_tot = min(1.0 - p_oth - 0.05, max(0.02, p_kw_cc))
                kw_only_share = nd["kw_only"] / max(1e-6, nd["biz_kw"] + nd["kw_only"])
                p_bk = p_kw_tot * (1.0 - kw_only_share)
                p_ko = p_kw_tot * kw_only_share
                c1 = max(0.05, 1.0 - p_oth - p_kw_tot)
                c2 = c1 + p_bk
                c3 = c2 + p_ko
            else:
                c1 = nd["biz_only"]
                c2 = c1 + nd["biz_kw"]
                c3 = c2 + nd["kw_only"]
            if u3 < c1:
                name_d, name_t = biz, f"<business:{len(biz)}>"
                is_biz_only = True
            elif u3 < c3:
                cc_kw_entry = (self.cc_kw_O if is_ord else self.cc_kw_B)[addr_cc_id]
                if cc_kw_entry is not None:
                    kw_vals, kw_cdf = cc_kw_entry
                else:
                    kw_vals, kw_cdf = (self.kw_len_O, self.kw_len_O_cdf) if is_ord else (self.kw_len_B, self.kw_len_B_cdf)
                ki = bisect_right(kw_cdf, u4)
                L_kw = kw_vals[min(ki, len(kw_vals) - 1)]
                if L_kw in kw_by_len:
                    cand_l = kw_by_len[L_kw]
                    k_s = cand_l[i_kw % len(cand_l)]
                elif L_kw <= 1:
                    k_s = "S"
                else:
                    k_s = self._make_kw_fallback(L_kw, r_seed_int ^ 0x1357)
                if u3 < c2:
                    name_d = f"{bk_stem} {k_s}"
                    name_t = f"<business:{len(bk_stem)}> <company_keyword:{len(k_s)}>"
                else:
                    name_d = f"{bk_stem} {k_s}"
                    L_ow = ow_vals[min(bisect_right(ow_cdf, u_ow_nm), len(ow_vals) - 1)]
                    name_t = f"<other_words:{L_ow}> <company_keyword:{len(k_s)}>"
            else:
                name_d = biz
                L_ow = ow_vals[min(bisect_right(ow_cdf, u_ow_nm), len(ow_vals) - 1)]
                name_t = f"<other_words:{L_ow}>"
        else:
            _d_fn = 0.0065 if (not is_ord) else 0.0
            c1 = nd["fn_ln"] - _d_fn
            c2 = c1 + nd["init_ln"]
            c3 = c2 + nd["ln_only"]
            c4 = c3 + nd["fn_only"] + _d_fn
            c5 = c4 + nd["joint"]
            if u3 < c1:
                # Real TOKENS never put <first_name> after <last_name> (0.01% of tag pairs): no reversed variant.
                name_d, name_t = f"{fn} {ln}", f"<first_name:{len(fn)}> <last_name:{len(ln)}>"
            elif u3 < c2:
                init_c = fn[0] if fn else "A"
                name_d, name_t = f"{init_c} {ln}", f"<chr:A> <last_name:{len(ln)}>"
            elif u3 < c3:
                if u4 < 0.56:
                    name_d = f"{fn} {ln}"
                    if is_123:
                        name_t = f"<last_name:{len(ln)}>"
                    else:
                        L_ow = ow_vals[min(bisect_right(ow_cdf, u_ow_nm), len(ow_vals) - 1)]
                        name_t = f"<other_words:{L_ow}> <last_name:{len(ln)}>"
                else:
                    name_d, name_t = ln, f"<last_name:{len(ln)}>"
            elif u3 < c4:
                if is_123:
                    name_d, name_t = f"{fn} {ln}", f"<first_name:{len(fn)}> <last_name:{len(ln)}>"
                else:
                    # Real <first_name> is always followed by <last_name> or <other_words>: never a lone first name.
                    name_d = f"{fn} {ln}"
                    L_ow = ow_vals[min(bisect_right(ow_cdf, u_ow_nm), len(ow_vals) - 1)]
                    name_t = f"<first_name:{len(fn)}> <other_words:{L_ow}>"
            elif u3 < c5:
                sd = cfg["sep_dist"]
                sep_c = "+" if u4 < sd["+"] else ("-" if u4 < sd["+"] + sd["-"] else ",")
                js = tr.get("c_joint_split", {"ln_only": 0.535, "fn_ln": 0.26, "init_ln": 0.205})
                p_jl = js["ln_only"]
                p_jf = p_jl + js["fn_ln"]
                # Swift exact separator spacing: ~65% glued ('SMITH-JONES'), ~35% spaced ('SMITH - JONES')!
                glued_sep = ((s1 >> 16) % 100) < (66 if sep_c == "-" else (64 if sep_c == "+" else 50))
                sp_d = sep_c if glued_sep else f" {sep_c} "
                sp_t = f"<separator:{sep_c}>" if glued_sep else f" <separator:{sep_c}> "
                if u5 < p_jl:
                    name_d = f"{ln}{sp_d}{ln2}"
                    name_t = f"<last_name:{len(ln)}>{sp_t}<last_name:{len(ln2)}>"
                elif u5 < p_jf:
                    name_d = f"{fn} {ln}{sp_d}{fn2} {ln2}"
                    name_t = f"<first_name:{len(fn)}> <last_name:{len(ln)}>{sp_t}<first_name:{len(fn2)}> <last_name:{len(ln2)}>"
                else:
                    init1 = fn[0] if fn else "A"
                    init2 = fn2[0] if fn2 else "B"
                    name_d = f"{init1} {ln}{sp_d}{init2} {ln2}"
                    name_t = f"<chr:A> <last_name:{len(ln)}>{sp_t}<chr:A> <last_name:{len(ln2)}>"
            else:
                L_ow = ow_vals[min(bisect_right(ow_cdf, u_ow_nm), len(ow_vals) - 1)]
                if (not is_123) and (((s1 >> 8) % 100) < (20 if is_ord else 24)):
                    # Swift init_ln where last_name was masked as <other_words:L> (e.g. 'J LEE' -> '<chr:A> <other_words:L>')
                    init_c = fn[0] if fn else "A"
                    name_d = f"{init_c} {ln}"
                    name_t = f"<chr:A> <other_words:{L_ow}>"
                else:
                    name_d = f"{fn} {ln}"
                    name_t = f"<other_words:{L_ow}>"

        # 5. Address components — per-country s123 & 4-role per-country TRUE UNMASKED 24-state joint SCPK!
        cr_st, cr_ci, cr_pc, cr_nb = self.cc_addr_list[addr_cc_id]
        cc_mode = 0
        if is_123:
            s123_cc = (self.cc_s123_O if is_ord else self.cc_s123_B)[addr_cc_id]
            p_h2 = s123_cc[0] if s123_cc is not None else cfg["s123_has_2"]
            p_hci = s123_cc[1] if s123_cc is not None else cfg["s123_has_city"]
            has_l2 = u14 < p_h2
            has_st = has_l2 and (u7 < min(0.98, cfg["s123_street"] / max(0.05, cfg["s123_has_2"])))
            has_pc = has_l2 and (u9 < min(0.95, cfg["s123_pc"] / max(0.05, cfg["s123_has_2"]))) and (cr_pc >= 0.05)
            if has_l2 and (not has_st) and (not has_pc):
                has_st = True
            has_ci = u15 < p_hci
        else:
            c_vals = self.cc_scpk_vals[role_key][addr_cc_id]
            if c_vals is not None:
                c_cdf = self.cc_scpk_cdf[role_key][addr_cc_id]
                si = bisect_right(c_cdf, u7)
                if si >= len(c_vals):
                    si = len(c_vals) - 1
                has_st, has_ci, has_pc, cc_mode = c_vals[si]
            else:
                scpk_vals = self.unstr_scpk_vals[role_key]
                scpk_cdf = self.unstr_scpk_cdf[role_key]
                si = bisect_right(scpk_cdf, u7)
                if si >= len(scpk_vals):
                    si = len(scpk_vals) - 1
                has_st, has_ci, has_pc, cc_mode = scpk_vals[si]
                if has_pc and cr_pc < 0.05:
                    has_pc = False

        # House number if street present — PER-COUNTRY EXACT MASKS (top-150 countries)!
        hnum_d, hnum_t = "", ""
        if has_st:
            hm_vals = self.cc_hnum_vals[addr_cc_id]
            if hm_vals is not None:
                hm_cdf = self.cc_hnum_cdf[addr_cc_id]
                hi_m = bisect_right(hm_cdf, u11)
                if hi_m >= len(hm_vals):
                    hi_m = len(hm_vals) - 1
                hmask = hm_vals[hi_m]
                if hmask == "NONE" and is_123 and (((r_seed_int >> 7) % 100) < 62):
                    # Swift s123 2/ lines retain ~94% house numbers (unstr tokenizer masks ~10% into NONE!)
                    non_none = [m for m in hm_vals if m != "NONE"]
                    if non_none:
                        hmask = non_none[r_seed_int % len(non_none)]
                if hmask != "NONE":
                    if hmask == "AAAA ":
                        hnum_d = chr(65 + (r_seed_int % 26)) + "ZUO "
                        hnum_t = "<chr:AAAA >"
                    else:
                        hnum_d = _fill_mask_digits(hmask, r_seed_int)
                        hnum_t = f"<chr:{hmask}>"
            else:
                p_hn = 0.94 if is_123 else (cfg["has_house_num"] if is_zh else min(0.92, cfg["has_house_num"] + 0.03))
                if u10 < p_hn:
                    if is_zh and (r_seed_int % 5 != 0):
                        hnum_d = chr(65 + (r_seed_int % 26)) + "ZUO "
                        hnum_t = "<chr:AAAA >"
                    else:
                        hi_m = bisect_right(self.hnum_cdf, u11)
                        if hi_m >= self.n_hnum:
                            hi_m = self.n_hnum - 1
                        hmask = self.hnum_vals[hi_m]
                        hnum_d = _fill_mask_digits(hmask, r_seed_int)
                        hnum_t = f"<chr:{hmask}>"

        # Build street DETAILS & apply Swift's exact lossy tokenizer (INCLUDING true <other_words:2> street/hnum/city masking!)
        p_st_ow2 = (self.cc_st_ow2_O if is_ord else self.cc_st_ow2_B)[addr_cc_id]
        p_pc_ow2 = (self.cc_pc_ow2_O if is_ord else self.cc_pc_ow2_B)[addr_cc_id]
        p_ex_ow2 = (self.cc_ex_ow2_O if is_ord else self.cc_ex_ow2_B)[addr_cc_id]

        s5 = (s4 * 1103515245 + 12345) & 0x7FFFFFFF
        u_ex_ow2 = (s5 & 0xFFFF) / 65536.0
        st_was_ow2 = False

        if has_st:
            st_tok_core = f"<street:{len(st)}>"
            p_st_gt2 = tr.get("p_st_mask_gt2", 0.045)
            p_mid_base = tr.get("p_ow_mid_nm_st", 0.095)
            p_tail_base = tr.get("p_ow_tail_after_st", 0.028)
            pre_ow_tok = ""
            extra_suf_d = ""
            # Avoid impossible 8-word stacking ONLY when multi-token name + full SCPK!
            full_multi = (not is_biz_only) and has_pc and has_ci

            if (not is_123) and u_st_m < p_st_ow2:
                # True Swift US/CA/SA/DK/ZA rule: genuine street in DETAILS, tokenized as <other_words:2>, hnum intact!
                st_tok_core = "<other_words:2>"
                st_was_ow2 = True
                hnum_tok_use = hnum_t
            elif (not is_123) and u_st_m < p_st_ow2 + p_st_gt2:
                # Genuine street in DETAILS + hnum intact, street tokenized as <other_words:L>!
                L_sm = ow_vals[min(bisect_right(ow_cdf, u6), len(ow_vals) - 1)]
                st_tok_core = f"<other_words:{L_sm}>"
                hnum_tok_use = hnum_t
            elif (not is_123) and (not full_multi) and u_mid_m < p_mid_base * ((0.70 if is_ord else 0.62) if hnum_d else (1.58 if is_ord else 1.50)):
                L_md = ow_vals[min(bisect_right(ow_cdf, u6), len(ow_vals) - 1)]
                if hnum_d and ((s3 >> 16) % 100 < 8):
                    hnum_tok_use = f"<other_words:{L_md}>"
                else:
                    hnum_tok_use = hnum_t
                    pre_ow_tok = f"<other_words:{L_md}> "
                    if is_biz_only and ((s3 >> 10) % 100 < 45):
                        s_cand = KW_BY_LEN[2 + (r_seed_int % 3)]
                        extra_suf_d = s_cand[i_kw % len(s_cand)] + " "
            else:
                hnum_tok_use = hnum_t

            # Swift rule: when hmask was NONE (tokenizer masked hnum as <other_words:2>), keep real hnum in DETAILS!
            ex_ow2_done = False
            if (not is_123) and (not st_was_ow2) and (not hnum_d) and p_ex_ow2 > 0.0 and u_ex_ow2 < min(0.88, p_ex_ow2 * (1.92 if is_ord else 2.35)):
                hnum_d = str(100 + ((s5 >> 16) % 9899))
                hnum_tok_use = "<other_words:2>"
                ex_ow2_done = True

            if hnum_d:
                if u12 < cr_nb:
                    st_d = f"{extra_suf_d}{hnum_d} {st}"
                    if pre_ow_tok and ((s3 >> 19) % 100 < 6):
                        st_t = f"{hnum_tok_use} {pre_ow_tok}{st_tok_core}"
                    else:
                        st_t = f"{pre_ow_tok}{hnum_tok_use} {st_tok_core}"
                else:
                    st_d = f"{extra_suf_d}{st} {hnum_d}"
                    st_t = f"{pre_ow_tok}{st_tok_core} {hnum_tok_use}"
            else:
                if (not is_123) and (not ex_ow2_done) and (((s5 >> 10) % 100) < 46):
                    # Swift UA/MY/VN/KR/etc. rule: street has embedded house-number digits in DETAILS absorbed into <street:L>!
                    emb_hn = str(10 + ((s5 >> 18) % 980))
                    st_d = f"{extra_suf_d}{emb_hn} {st}" if u12 < cr_nb else f"{extra_suf_d}{st} {emb_hn}"
                else:
                    st_d = f"{extra_suf_d}{st}"
                st_t = f"{pre_ow_tok}{st_tok_core}"

            # Post-street <other_words:L> (never stack to 8 words on multi-token name + full SCPK!)
            if (not is_123) and (not full_multi) and u_tail_m < p_tail_base * ((0.95 if (is_ord and hnum_d and u12 >= cr_nb) else (1.55 if is_ord else (0.72 if (hnum_d and u12 >= cr_nb) else 1.68)))):
                L_tl = ow_vals[min(bisect_right(ow_cdf, ((s4 >> 16) & 0x7FFF) / 32768.0), len(ow_vals) - 1)]
                st_t = f"{st_t} <other_words:{L_tl}>"
        else:
            st_d, st_t = "", ""
            ex_ow2_done = False

        # Postcode & true per-country <other_words:2> postcode masking
        ow2_roll = ((r_seed_int * 17 + 4099) & 0xFFFF) / 65536.0
        pc_d, pc_t = "", ""
        if has_pc and pc:
            pc_d = pc
            if (not is_123) and p_pc_ow2 > 0.0 and ow2_roll < p_pc_ow2:
                pc_t = "<other_words:2>"
            else:
                pc_t = f"<post_code:{cc_str}:{len(pc)}>"

        # 6. Assemble Structured 1/2/3/ vs Unstructured
        if is_123:
            d_lines: list[str] = []
            t_lines: list[str] = []
            glued_ow = has_acct and (u6 < tr.get("s123_glued_acct", 0.085))
            if has_acct:
                d_lines.append(acct_det)
                if not glued_ow:
                    t_lines.append(acct_tok)

            glued_prefix = f"<other_words:{len(acct_det) + 1}>" if glued_ow else ""
            l1_wrapped = len(name_d) > 33
            # Swift s123 rule: other_only + exact role-specific extra 1/ masking -> <other_words:len(l1)>!
            p_l1_ex = 54 if (is_ord and is_B) else (50 if is_ord else (66 if is_B else 45))
            l1_ow = (not l1_wrapped) and (
                name_t.startswith("<other_words:") or (((s2 >> 8) % 1000) < p_l1_ex)
            )
            if l1_wrapped:
                d_lines.append(f"1/{name_d[:33]}\n1/{name_d[33:66]}")
                t_lines.append(f"{glued_prefix}<line_break:33>1/{name_t}")
            elif l1_ow:
                l1_d_full = "1/" + name_d
                d_lines.append(l1_d_full)
                t_lines.append(f"{glued_prefix}<other_words:{len(l1_d_full)}>")
            else:
                d_lines.append("1/" + name_d)
                t_lines.append(f"{glued_prefix}1/{name_t}")

            if st_d or pc_t:
                l2_d_parts, l2_t_parts = [], []
                if st_d:
                    l2_d_parts.append(st_d)
                    l2_t_parts.append(st_t)
                if pc_t:
                    l2_d_parts.append(pc_d)
                    l2_t_parts.append(pc_t)
                l2_d = " ".join(l2_d_parts)
                l2_t = " ".join(l2_t_parts)
                if len(l2_d) > 33:
                    if l1_wrapped:
                        d_lines.append("2/" + l2_d[:33])
                        t_lines.append("<truncation:33>2/" + l2_t)
                    else:
                        d_lines.append(f"2/{l2_d[:33]}\n{l2_d[33:66]}")
                        t_lines.append("<line_break:33>2/" + l2_t)
                else:
                    d_lines.append("2/" + l2_d)
                    t_lines.append("2/" + l2_t)

            if has_ci and ci:
                l3_d = f"3/{cc_str}/{ci}"
                l3_t = f"3/<country_code:{cc_str}>/<city:{cc_str}:{len(ci)}>"
            else:
                l3_d = f"3/{cc_str}"
                l3_t = f"3/<country_code:{cc_str}>"
            d_lines.append(l3_d)
            if u8 < tr.get("s123_line3_ow", 0.10):
                t_lines.append(f"<other_words:{len(l3_d)}>")
            else:
                t_lines.append(l3_t)

            return "", "", "\n".join(d_lines), "\n".join(t_lines), 1

        body_d: list[str] = [name_d]
        body_t: list[str] = [name_t]
        if st_d:
            body_d.append(st_d)
            body_t.append(st_t)
        elif has_pc and has_ci:
            # 100% of -CPK / -CPN rows have a real street + house number in DETAILS (street masked as <other_words:L>,
            # and ~45-55% preserve <chr:hmask> in TOKENS matching exact OTHER_BODY <chr:> count!)
            L_ms = ow_vals[min(bisect_right(ow_cdf, u_ow_nm), len(ow_vals) - 1)]
            hm_v = self.cc_hnum_vals[addr_cc_id]
            if hm_v is not None:
                non_n = [m for m in hm_v if m != "NONE"]
                hmk = non_n[r_seed_int % len(non_n)] if non_n else "999"
            else:
                hmk = self.hnum_vals[bisect_right(self.hnum_cdf, u11) % self.n_hnum]
            hn_m = (chr(65 + (r_seed_int % 26)) + "ZUO ") if hmk == "AAAA " else _fill_mask_digits(hmk, r_seed_int)
            if u12 < cr_nb:
                body_d.append(f"{hn_m} {st}")
                if ((s2 >> 16) % 100) < (55 if is_ord else 45):
                    body_t.append(f"<chr:{hmk}> <other_words:{L_ms}>")
                else:
                    body_t.append(f"<other_words:{L_ms}>")
            else:
                body_d.append(f"{st} {hn_m}")
                if ((s2 >> 16) % 100) < (55 if is_ord else 45):
                    body_t.append(f"<other_words:{L_ms}> <chr:{hmk}>")
                else:
                    body_t.append(f"<other_words:{L_ms}>")
        ex_ow2_city = (not ex_ow2_done) and (not st_was_ow2) and (not has_ci) and bool(pc_t) and (pc_t != "<other_words:2>") and (p_ex_ow2 > 0.0) and (u_ex_ow2 < p_ex_ow2 * 0.45)
        if pc_t:
            body_d.append(pc_d)
            body_t.append(pc_t)
        if has_ci and ci:
            body_d.append(ci)
            body_t.append(f"<city:{cc_str}:{len(ci)}>")
        elif ex_ow2_city and ci:
            # Genuine city in DETAILS masked as <other_words:2> in TOKENS (zero redundant stacking!)
            body_d.append(ci)
            body_t.append("<other_words:2>")

        if cc_mode == 1:
            body_d.append(cc_str)
            body_t.append(f"<country_code:{cc_str}>")
        elif cc_mode == 2:
            body_d.append(cc_name)
            body_t.append(f"<country_name:{cc_str}:en-gb>")

        return acct_det, acct_tok, " ".join(body_d), " ".join(body_t), 2

    def _finalize_unstructured(
        self,
        acct_det: str,
        acct_tok: str,
        body_det: str,
        body_tok: str,
        u_noise: float,
        p_noise: float,
        u_pat: float,
        r_seed_int: int,
        is_ord: bool = True,
        same_line_noise: bool = False,
        word_only: bool = False,
    ) -> tuple[str, str]:
        if u_noise < p_noise:
            nd, nt = self._make_noise_line(u_pat, r_seed_int, is_ord=is_ord, word_only=word_only)
            sep = " " if same_line_noise else "\n"
            comb_d = f"{body_det}{sep}{nd}"
            comb_t = f"{body_tok}{sep}{nt}"
        else:
            comb_d = body_det
            comb_t = body_tok
        w_d, w_t = _wrap_mt103_continuous(comb_d, comb_t, width=35)
        if acct_det:
            return f"{acct_det}\n{w_d}", f"{acct_tok}\n{w_t}"
        return w_d, w_t

    def prepare_ordering_account_cache(
        self,
        rng: np.random.Generator,
        o_acct_strs: list[str],
        o_acct_bank: np.ndarray,
        o_acct_is_B: np.ndarray,
        o_acct_cc: np.ndarray,
        o_acct_vol: np.ndarray | None = None,
    ) -> tuple[list[str], list[str], list[str], list[str], np.ndarray]:
        """Cache account-fixed ordering base using Volume-Stratified Randomized Latin Hypercube Sampling (QMC).

        Within each (country, B/C) group, sorts accounts by descending volume and draws independently
        permuted Latin Hypercube uniforms in strata of 10 -> 100% independent fresh random Faker profiles
        with 10x lower mega-account Monte Carlo variance!
        """
        n_oa = len(o_acct_strs)
        acct_det: list[str] = [""] * n_oa
        acct_tok: list[str] = [""] * n_oa
        body_det: list[str] = [""] * n_oa
        body_tok: list[str] = [""] * n_oa
        modes = np.zeros(n_oa, dtype=np.uint8)

        # Allocate compact IID arrays for small accounts (vol < 15 -> 100% ZERO-BIAS IID, zero double-counting
        # with Herding on vol >= 15!). Only fall back to _volume_balanced_u when o_acct_vol is None.
        u_all_arr = rng.random((n_oa, 17), dtype=np.float32)
        u_perm_arr = rng.random(n_oa, dtype=np.float32)
        prof_arr = rng.integers(0, self.pool_size, size=(n_oa, 8), dtype=np.int32)
        seeds_arr = rng.integers(1, 0x7FFFFFFF, size=n_oa, dtype=np.int64)

        bic_list = self.world.bic_list
        bank_is_iban = self.world.bank_is_iban.tolist()
        ob_list = o_acct_bank.tolist()
        ot_list = o_acct_is_B.tolist()
        oc_list = o_acct_cc.tolist()

        p_perm_noise = 0.265
        batch = 25_000
        for lo in range(0, n_oa, batch):
            hi = min(n_oa, lo + batch)
            prof_i = prof_arr[lo:hi].tolist()
            u_all = u_all_arr[lo:hi].tolist()
            u_perm = u_perm_arr[lo:hi].tolist()
            seeds = seeds_arr[lo:hi].tolist()
            for j in range(hi - lo):
                aid = lo + j
                bi = ob_list[aid]
                is_b = ot_list[aid]
                cc_id = oc_list[aid]
                ad, at, bd, bt, md = self._build_party_base(
                    role_key="O_B" if is_b else "O_C",
                    addr_cc_id=cc_id,
                    bank_cc_id=cc_id,
                    is_B=is_b,
                    bic_str=bic_list[bi],
                    acct_body=o_acct_strs[aid][6:],
                    is_iban=bool(bank_is_iban[bi]),
                    prof_idxs=tuple(prof_i[j]),
                    u_tuple=tuple(u_all[j]),
                    r_seed_int=seeds[j],
                )
                acct_det[aid] = ad
                acct_tok[aid] = at
                body_det[aid] = bd
                body_tok[aid] = bt
                modes[aid] = 3 if (md == 2 and u_perm[j] < p_perm_noise) else md

        # Match top customer-table ordering skeletons 1-to-1 per (bank, is_B) sorted by descending volume
        skel_matched = np.zeros(n_oa, dtype=bool)
        if o_acct_vol is not None and self.o_skel_by_cell:
            cell_accts: dict[tuple[int, int], list[int]] = {}
            for aid in range(n_oa):
                ck = (ob_list[aid], ot_list[aid])
                if ck in self.o_skel_by_cell:
                    cell_accts.setdefault(ck, []).append(aid)
            for ck, sk_list in self.o_skel_by_cell.items():
                aids_c = cell_accts.get(ck)
                if not aids_c:
                    continue
                aids_c.sort(key=lambda a: -int(o_acct_vol[a]))
                lim = min(len(aids_c), len(sk_list))
                bi = ck[0]
                bic_s = bic_list[bi]
                is_ib = bool(bank_is_iban[bi])
                for k_s in range(lim):
                    aid = aids_c[k_s]
                    clean_tok, p_wn, c_tgt = sk_list[k_s]
                    ad, at, bd, bt, md = self._build_party_from_skeleton(
                        clean_tok=clean_tok,
                        p_word_noise=p_wn,
                        addr_cc_id=oc_list[aid],
                        bic_str=bic_s,
                        acct_body=o_acct_strs[aid][6:],
                        is_iban=is_ib,
                        salt=int(seeds_arr[aid]),
                    )
                    if c_tgt is not None and md != 0:
                        bd = _fit_char_mix(ad, bd, bt, md, c_tgt, bic_s, int(seeds_arr[aid]))
                    acct_det[aid] = ad
                    acct_tok[aid] = at
                    body_det[aid] = bd
                    body_tok[aid] = bt
                    modes[aid] = md
                    skel_matched[aid] = True

        # Self-Consistent 1-Unit Fine-Bin QMC Kernel Herding on remaining heavy-tail ordering accounts (vol >= 15):
        # Draws C=24 independent random model candidates per heavy account and selects the
        # super-sample minimizing Pearson chi^2 / JSD discrepancy across 32 exact 1-unit one-hot
        # feature groups (100% unbiased with IID small accounts vol < 15; ZERO reference-data leakage!).
        if o_acct_vol is not None and self.o_text_target is not None:
            self._target_herd_ordering(o_acct_strs, ob_list, ot_list, oc_list, o_acct_vol, skel_matched,
                                       acct_det, acct_tok, body_det, body_tok, modes)
        elif o_acct_vol is not None:
            heavy_ids = np.where((o_acct_vol >= 15) & (~skel_matched))[0]
            if len(heavy_ids) >= 8:
                heavy_ids = heavy_ids[np.argsort(-o_acct_vol[heavy_ids], kind="mergesort")]
                n_h = len(heavy_ids)
                n_cand = 24
                n_bins_h = 984
                herd_rng = np.random.default_rng(20260401 + 919)
                ps = self.pool_size

                cand_profs: list[list[tuple[str, str, str, str, int]]] = []
                cand_bins: list[list[tuple[int, ...]]] = []
                h_vols = o_acct_vol[heavy_ids].astype(np.float64)
                T_vec = np.zeros(n_bins_h, dtype=np.float64)

                for h_i, aid in enumerate(heavy_ids.tolist()):
                    bi = ob_list[aid]
                    is_b = ot_list[aid]
                    cc_id = oc_list[aid]
                    rk_h = "O_B" if is_b else "O_C"
                    bic_h = bic_list[bi]
                    ab_h = o_acct_strs[aid][6:]
                    ib_h = bool(bank_is_iban[bi])
                    v_h = float(h_vols[h_i])
                    inv_c_v = v_h / n_cand

                    u_c = herd_rng.random((n_cand, 17)).tolist()
                    up_c = herd_rng.random(n_cand).tolist()
                    pr_c = herd_rng.integers(0, ps, size=(n_cand, 8)).tolist()
                    sd_c = herd_rng.integers(1, 0x7FFFFFFF, size=n_cand, dtype=np.int64).tolist()

                    c_p_list: list[tuple[str, str, str, str, int]] = []
                    c_b_list: list[tuple[int, ...]] = []
                    for ci_k in range(n_cand):
                        ad, at, bd, bt, md = self._build_party_base(
                            role_key=rk_h,
                            addr_cc_id=cc_id,
                            bank_cc_id=cc_id,
                            is_B=is_b,
                            bic_str=bic_h,
                            acct_body=ab_h,
                            is_iban=ib_h,
                            prof_idxs=tuple(pr_c[ci_k]),
                            u_tuple=tuple(u_c[ci_k]),
                            r_seed_int=sd_c[ci_k],
                        )
                        md_eff = 3 if (md == 2 and up_c[ci_k] < p_perm_noise) else md
                        c_p_list.append((ad, at, bd, bt, md_eff))
                        if md_eff == 3:
                            nd_s, nt_s = self._make_noise_line(up_c[ci_k], sd_c[ci_k], is_ord=True)
                        else:
                            nd_s, nt_s = "", ""
                        b_tup = _extract_herd_bins(ad, at, bd, bt, md_eff, nd_s, nt_s)
                        c_b_list.append(b_tup)
                        for bi_x in b_tup:
                            T_vec[bi_x] += inv_c_v
                    cand_profs.append(c_p_list)
                    cand_bins.append(c_b_list)

                w_arr = 1.0 / np.maximum(T_vec, 200.0)
                # Emphasize exact 1-unit char_len, letter_count, digits, punct
                w_arr[0:661] *= 2.5
                w_arr[0:290] *= 1.25
                w_arr[735:744] *= 2.5
                # Exact conditional-denominator weights on non-zero tag_len bins (leave 0=absent bin at 1.0x!)
                # Prevents mega-accounts from ever spiking conditional tag_len distributions (kw, ow, biz, fn, ln, ci)
                w_arr[745:783] = 2.8 / np.maximum(T_vec[745:783], 80.0)   # ow_len
                w_arr[784:815] = 2.5 / np.maximum(T_vec[784:815], 80.0)   # biz_len
                w_arr[816:827] = 5.5 / np.maximum(T_vec[816:827], 40.0)   # kw_len (high conditional sensitivity!)
                w_arr[828:839] = 2.5 / np.maximum(T_vec[828:839], 80.0)   # pc_len
                w_arr[840:871] = 2.0 / np.maximum(T_vec[840:871], 80.0)   # st_len
                w_arr[872:897] = 2.2 / np.maximum(T_vec[872:897], 80.0)   # ci_len
                w_arr[898:916] = 3.5 / np.maximum(T_vec[898:916], 60.0)   # fn_len
                w_arr[917:935] = 3.5 / np.maximum(T_vec[917:935], 60.0)   # ln_len
                w_arr[935:959] *= 2.5
                w_arr[960:984] = 2.0 / np.maximum(T_vec[960:984], 80.0)   # chr_len
                w_vec = w_arr.tolist()
                T_list = T_vec.tolist()
                S_list = [0.0] * n_bins_h
                V_heavy = float(h_vols.sum())
                V_placed = 0.0
                chosen_c = [0] * n_h

                # Pass 0: Greedy Kernel Herding in descending volume order
                for h_i in range(n_h):
                    v_h = float(h_vols[h_i])
                    frac = (V_placed + v_h) / V_heavy
                    best_c = 0
                    best_sc = 1e30
                    c_bl = cand_bins[h_i]
                    for ci_k in range(n_cand):
                        sc = 0.0
                        for bi_x in c_bl[ci_k]:
                            sc += w_vec[bi_x] * (2.0 * (S_list[bi_x] - frac * T_list[bi_x]) + v_h)
                        if sc < best_sc:
                            best_sc = sc
                            best_c = ci_k
                    chosen_c[h_i] = best_c
                    for bi_x in c_bl[best_c]:
                        S_list[bi_x] += v_h
                    V_placed += v_h

                # Passes 1-6: Coordinate-descent polishing against exact final expectation T
                for _ in range(6):
                    for h_i in range(n_h):
                        v_h = float(h_vols[h_i])
                        c_bl = cand_bins[h_i]
                        old_c = chosen_c[h_i]
                        for bi_x in c_bl[old_c]:
                            S_list[bi_x] -= v_h
                        best_c = old_c
                        best_sc = 1e30
                        for ci_k in range(n_cand):
                            sc = 0.0
                            for bi_x in c_bl[ci_k]:
                                sc += w_vec[bi_x] * (2.0 * (S_list[bi_x] - T_list[bi_x]) + v_h)
                            if sc < best_sc:
                                best_sc = sc
                                best_c = ci_k
                        chosen_c[h_i] = best_c
                        for bi_x in c_bl[best_c]:
                            S_list[bi_x] += v_h

                for h_i, aid in enumerate(heavy_ids.tolist()):
                    ad, at, bd, bt, md_eff = cand_profs[h_i][chosen_c[h_i]]
                    acct_det[aid] = ad
                    acct_tok[aid] = at
                    body_det[aid] = bd
                    body_tok[aid] = bt
                    modes[aid] = md_eff

        return acct_det, acct_tok, body_det, body_tok, modes

    def prepare_beneficiary_profiles(
        self,
        rng: np.random.Generator,
        n_ba: int,
        b_acct_addr_cc: np.ndarray | None = None,
        b_acct_is_B: np.ndarray | None = None,
        b_acct_vol: np.ndarray | None = None,
    ) -> np.ndarray:
        """Prepare per-account beneficiary Faker profile indices with volume-balanced QMC
        + self-consistent expected-marginal Herding on heavy B business accounts (vol >= 20)."""
        arr = np.empty((n_ba, 9), dtype=np.uint16)
        arr[:, :8] = rng.integers(0, self.pool_size, size=(n_ba, 8), dtype=np.uint16)
        arr[:, 8] = rng.integers(0, 1000, size=n_ba, dtype=np.uint16)

        if b_acct_vol is not None and b_acct_addr_cc is not None and b_acct_is_B is not None:
            ps = self.pool_size
            grp_key = b_acct_addr_cc.astype(np.int64) * 2 + b_acct_is_B.astype(np.int64)
            order_g = np.argsort(grp_key, kind="mergesort")
            g_sorted = grp_key[order_g]
            n_grps = self.world.n_cc * 2
            g_cnts = np.bincount(g_sorted, minlength=n_grps)
            g_offs = np.zeros(n_grps + 1, dtype=np.int64)
            np.cumsum(g_cnts, out=g_offs[1:])

            for gi in range(n_grps):
                lo, hi = int(g_offs[gi]), int(g_offs[gi + 1])
                if hi - lo < 6:
                    continue
                aids = order_g[lo:hi]
                vols = b_acct_vol[aids]
                if int(vols.sum()) < 150:
                    continue
                for pdim in (0, 1, 4, 6, 7):  # fn, ln, biz, st, ci
                    u_p = _volume_balanced_u(rng, vols, 0.12, 0.88, n_bins=100, mega_thresh=50)
                    arr[aids, pdim] = np.floor(u_p * ps).astype(np.uint16).clip(0, ps - 1)
                u_s = _volume_balanced_u(rng, vols, 0.00, 0.85, n_bins=100, mega_thresh=50)
                arr[aids, 8] = np.floor(u_s * 1000.0).astype(np.uint16).clip(0, 999)

            # Self-consistent expected-marginal Kernel Herding on heavy B business accounts (vol >= 20):
            # Balances BOTH biz_only and biz_kw lengths weighted by per-country p_kw (ZERO reference leakage!).
            heavy_b = np.where((b_acct_is_B == 1) & (b_acct_vol >= 15))[0]
            if len(heavy_b) >= 8:
                heavy_b = heavy_b[np.argsort(-b_acct_vol[heavy_b], kind="mergesort")]
                n_hb = len(heavy_b)
                n_cb = 24
                max_bl = 64
                bh_rng = np.random.default_rng(20260401 + 1777)
                hb_vols = b_acct_vol[heavy_b].astype(np.float64)
                hb_ccs = b_acct_addr_cc[heavy_b].tolist()

                cand_idx_l: list[list[int]] = []
                cand_feat_l: list[list[tuple[int, float, int, float]]] = []
                T_b = np.zeros(max_bl, dtype=np.float64)
                p_kw_def = self.role_cfg["B_B"]["name_dist"]["biz_kw"] / max(
                    1e-6, self.role_cfg["B_B"]["name_dist"]["biz_only"] + self.role_cfg["B_B"]["name_dist"]["biz_kw"]
                )

                for hi_b, aid in enumerate(heavy_b.tolist()):
                    cc_id = hb_ccs[hi_b]
                    pool_b = self.cc_pools_B[cc_id]
                    p_kw_c = self.cc_has_kw_B[cc_id]
                    p_kw = float(p_kw_c) if p_kw_c is not None else float(p_kw_def)
                    p_kw = min(0.85, max(0.05, p_kw))
                    p_bo = 1.0 - p_kw
                    v_h = float(hb_vols[hi_b])
                    inv_cv = v_h / n_cb

                    c_idxs = bh_rng.integers(0, ps, size=n_cb).tolist()
                    c_feats: list[tuple[int, float, int, float]] = []
                    for ci_idx in c_idxs:
                        l1 = min(max_bl - 1, len(pool_b["biz"][ci_idx]))
                        l2 = min(max_bl - 1, len(pool_b["biz_kw"][ci_idx][0]))
                        c_feats.append((l1, p_bo, l2, p_kw))
                        T_b[l1] += inv_cv * p_bo
                        T_b[l2] += inv_cv * p_kw
                    cand_idx_l.append(c_idxs)
                    cand_feat_l.append(c_feats)

                wb = (1.0 / np.maximum(T_b, 80.0)).tolist()
                Tb_l = T_b.tolist()
                Sb_l = [0.0] * max_bl
                Vb_tot = float(hb_vols.sum())
                Vb_pl = 0.0
                ch_b = [0] * n_hb

                for hi_b in range(n_hb):
                    v_h = float(hb_vols[hi_b])
                    frac = (Vb_pl + v_h) / Vb_tot
                    best_k = 0
                    best_sc = 1e30
                    cfl = cand_feat_l[hi_b]
                    for k_c in range(n_cb):
                        l1, w1, l2, w2 = cfl[k_c]
                        if l1 == l2:
                            sc = wb[l1] * (2.0 * (Sb_l[l1] - frac * Tb_l[l1]) + v_h) * v_h
                        else:
                            d1 = v_h * w1
                            d2 = v_h * w2
                            sc = (
                                wb[l1] * (2.0 * (Sb_l[l1] - frac * Tb_l[l1]) + d1) * d1
                                + wb[l2] * (2.0 * (Sb_l[l2] - frac * Tb_l[l2]) + d2) * d2
                            )
                        if sc < best_sc:
                            best_sc = sc
                            best_k = k_c
                    ch_b[hi_b] = best_k
                    l1, w1, l2, w2 = cfl[best_k]
                    Sb_l[l1] += v_h * w1
                    Sb_l[l2] += v_h * w2
                    Vb_pl += v_h

                for _ in range(4):
                    for hi_b in range(n_hb):
                        v_h = float(hb_vols[hi_b])
                        cfl = cand_feat_l[hi_b]
                        old_k = ch_b[hi_b]
                        ol1, ow1, ol2, ow2 = cfl[old_k]
                        Sb_l[ol1] -= v_h * ow1
                        Sb_l[ol2] -= v_h * ow2
                        best_k = old_k
                        best_sc = 1e30
                        for k_c in range(n_cb):
                            l1, w1, l2, w2 = cfl[k_c]
                            if l1 == l2:
                                sc = wb[l1] * (2.0 * (Sb_l[l1] - Tb_l[l1]) + v_h) * v_h
                            else:
                                d1 = v_h * w1
                                d2 = v_h * w2
                                sc = (
                                    wb[l1] * (2.0 * (Sb_l[l1] - Tb_l[l1]) + d1) * d1
                                    + wb[l2] * (2.0 * (Sb_l[l2] - Tb_l[l2]) + d2) * d2
                                )
                            if sc < best_sc:
                                best_sc = sc
                                best_k = k_c
                        ch_b[hi_b] = best_k
                        l1, w1, l2, w2 = cfl[best_k]
                        Sb_l[l1] += v_h * w1
                        Sb_l[l2] += v_h * w2

                for hi_b, aid in enumerate(heavy_b.tolist()):
                    arr[aid, 4] = np.uint16(cand_idx_l[hi_b][ch_b[hi_b]])

            # v52: Self-consistent expected-marginal Kernel Herding on heavy Beneficiary last_name (vol >= 15)
            heavy_ln = np.where(b_acct_vol >= 15)[0]
            if len(heavy_ln) >= 8:
                heavy_ln = heavy_ln[np.argsort(-b_acct_vol[heavy_ln], kind="mergesort")]
                n_hl = len(heavy_ln)
                n_cl = 16
                max_ll = 42
                lh_rng = np.random.default_rng(20260401 + 1993)
                hl_vols = b_acct_vol[heavy_ln].astype(np.float64)
                hl_ccs = b_acct_addr_cc[heavy_ln].tolist()
                cand_il: list[list[int]] = []
                cand_ll: list[list[int]] = []
                T_l = np.zeros(max_ll, dtype=np.float64)
                for hi_l, _ in enumerate(heavy_ln.tolist()):
                    pool_ln = self.cc_pools_B[hl_ccs[hi_l]]["ln"]
                    v_h = float(hl_vols[hi_l])
                    inv_cl = v_h / n_cl
                    c_ix = lh_rng.integers(0, ps, size=n_cl).tolist()
                    c_ln = [min(max_ll - 1, len(pool_ln[ci_i])) for ci_i in c_ix]
                    for lv in c_ln:
                        T_l[lv] += inv_cl
                    cand_il.append(c_ix)
                    cand_ll.append(c_ln)
                wl = (1.0 / np.maximum(T_l, 80.0)).tolist()
                Tl_l = T_l.tolist()
                Sl_l = [0.0] * max_ll
                Vl_tot = float(hl_vols.sum())
                Vl_pl = 0.0
                ch_l = [0] * n_hl
                for hi_l in range(n_hl):
                    v_h = float(hl_vols[hi_l])
                    frac = (Vl_pl + v_h) / Vl_tot
                    best_k = 0
                    best_sc = 1e30
                    cl_row = cand_ll[hi_l]
                    for k_c in range(n_cl):
                        lv = cl_row[k_c]
                        sc = wl[lv] * (2.0 * (Sl_l[lv] - frac * Tl_l[lv]) + v_h)
                        if sc < best_sc:
                            best_sc = sc
                            best_k = k_c
                    ch_l[hi_l] = best_k
                    Sl_l[cl_row[best_k]] += v_h
                    Vl_pl += v_h
                for _ in range(3):
                    for hi_l in range(n_hl):
                        v_h = float(hl_vols[hi_l])
                        cl_row = cand_ll[hi_l]
                        old_k = ch_l[hi_l]
                        Sl_l[cl_row[old_k]] -= v_h
                        best_k = old_k
                        best_sc = 1e30
                        for k_c in range(n_cl):
                            lv = cl_row[k_c]
                            sc = wl[lv] * (2.0 * (Sl_l[lv] - Tl_l[lv]) + v_h)
                            if sc < best_sc:
                                best_sc = sc
                                best_k = k_c
                        ch_l[hi_l] = best_k
                        Sl_l[cl_row[best_k]] += v_h
                for hi_l, aid in enumerate(heavy_ln.tolist()):
                    arr[aid, 1] = np.uint16(cand_il[hi_l][ch_l[hi_l]])

        return arr

    def _render_ord_rows(
        self,
        rng: np.random.Generator,
        oa_ids: np.ndarray,
        o_is_B_chunk: np.ndarray,
        o_cache: tuple[list[str], list[str], list[str], list[str], np.ndarray],
    ) -> tuple[list[str], list[str]]:
        o_acct_det, o_acct_tok, o_body_det, o_body_tok, o_modes = o_cache
        m = len(oa_ids)
        u_noise = rng.random(m).tolist()
        u_pat = rng.random(m).tolist()
        seeds = rng.integers(1, 0x7FFFFFFF, size=m, dtype=np.int64).tolist()
        p_n_B = max(0.0, (self.role_cfg["O_B"]["has_noise_line"] - 0.265) / 0.735)
        p_n_C = max(0.0, (self.role_cfg["O_C"]["has_noise_line"] - 0.265) / 0.735)

        oa_l = oa_ids.tolist()
        ob_l = o_is_B_chunk.tolist()
        md_l = o_modes[oa_ids].tolist()

        dets: list[str] = [""] * m
        toks: list[str] = [""] * m
        for i in range(m):
            aid = oa_l[i]
            md = md_l[i]
            if md < 2:
                dets[i] = o_body_det[aid]
                toks[i] = o_body_tok[aid]
            elif md >= 10:
                same_ln = md >= 110
                p_n = ((md - 110) if same_ln else (md - 10)) * 0.01
                d, t = self._finalize_unstructured(
                    o_acct_det[aid],
                    o_acct_tok[aid],
                    o_body_det[aid],
                    o_body_tok[aid],
                    u_noise[i],
                    p_n,
                    u_pat[i],
                    seeds[i],
                    same_line_noise=same_ln,
                    word_only=True,
                )
                dets[i] = d
                toks[i] = t
            else:
                p_n = 1.0 if md == 3 else (p_n_B if ob_l[i] else p_n_C)
                d, t = self._finalize_unstructured(
                    o_acct_det[aid],
                    o_acct_tok[aid],
                    o_body_det[aid],
                    o_body_tok[aid],
                    u_noise[i],
                    p_n,
                    u_pat[i],
                    seeds[i],
                )
                dets[i] = d
                toks[i] = t
        return dets, toks

    def render_ordering_chunk(self, rng, oa_ids, o_is_B_chunk, o_cache) -> tuple[list[str], list[str]]:
        """Ordering rows; v36: per-row target herding over n_cand draws of the per-payment noise line."""
        dets, toks = self._render_ord_rows(rng, oa_ids, o_is_B_chunk, o_cache)
        n_cand = ROW_HERD_CANDIDATES
        if self.o_text_target is None or n_cand <= 1:
            return dets, toks
        hb = self._row_herd_state("o", self.o_text_target, 6161)
        m = len(oa_ids)
        all_d, all_t = list(dets), list(toks)
        for _k in range(n_cand - 1):
            d_k, t_k = self._render_ord_rows(hb["rng"], oa_ids, o_is_B_chunk, o_cache)
            all_d.extend(d_k)
            all_t.extend(t_k)
        return self._row_herd_pick(hb, all_d, all_t, m, n_cand)

    def render_beneficiary_chunk(
        self,
        rng: np.random.Generator,
        ba_ids: np.ndarray,
        b_acct_strs: list[str],
        b_acct_bank: np.ndarray,
        b_acct_is_B: np.ndarray,
        b_acct_addr_cc: np.ndarray,
        b_prof_idxs: np.ndarray,
    ) -> tuple[list[str], list[str]]:
        m = len(ba_ids)
        u_all = rng.random((m, 17)).tolist()
        u_noise = rng.random(m).tolist()
        u_pat = rng.random(m).tolist()
        seeds = rng.integers(1, 0x7FFFFFFF, size=m, dtype=np.int64).tolist()
        args = (ba_ids, b_acct_strs, b_acct_bank, b_acct_is_B, b_acct_addr_cc, b_prof_idxs)
        dets, toks = self._render_ben_rows(*args, u_all, u_noise, u_pat, seeds)
        n_cand = ROW_HERD_CANDIDATES
        if self.b_text_target is None or n_cand <= 1:
            return dets, toks
        hb = self._row_herd_state("b", self.b_text_target, 5151)
        c_rng = hb["rng"]
        all_d, all_t = list(dets), list(toks)
        # v39: rows whose account appears only once may also swap profile (name, street, city...) between
        # candidates: no other row shows that account, so per-account consistency is unaffected.
        b_vol = getattr(self, "b_acct_vol", None)
        single = None if b_vol is None else np.flatnonzero(b_vol[ba_ids] == 1)
        if single is not None and len(single):
            ps = self.pool_size
            loc = np.arange(m, dtype=np.int64)
            c_strs = [b_acct_strs[int(a)] for a in ba_ids.tolist()]
            c_bank, c_isb, c_cc = b_acct_bank[ba_ids], b_acct_is_B[ba_ids], b_acct_addr_cc[ba_ids]
        for _k in range(n_cand - 1):
            if single is not None and len(single):
                prof_k = b_prof_idxs[ba_ids].copy()
                prof_k[single, :8] = _cand_profiles(c_rng, len(single), ps)
                prof_k[single, 8] = c_rng.integers(0, 1000, size=len(single), dtype=np.uint16)
                args_k = (loc, c_strs, c_bank, c_isb, c_cc, prof_k)
            else:
                args_k = args
            d_k, t_k = self._render_ben_rows(
                *args_k, c_rng.random((m, 17)).tolist(), c_rng.random(m).tolist(), c_rng.random(m).tolist(),
                c_rng.integers(1, 0x7FFFFFFF, size=m, dtype=np.int64).tolist())
            all_d.extend(d_k)
            all_t.extend(t_k)
        return self._row_herd_pick(hb, all_d, all_t, m, n_cand)

    def _row_herd_state(self, key: str, target: list, salt: int) -> dict:
        st = self._row_herds.get(key)
        if st is None:
            n_tot = float(self.n_rows_total)
            T_x = np.asarray(target, dtype=np.float64) * n_tot
            w_x = np.asarray(_TC.weight_vector(T_x.tolist(), 200.0))
            st = {"T": T_x, "w": w_x, "S": np.zeros(_TC.N_BINS), "done": 0, "N": n_tot,
                  "rng": np.random.default_rng(20260401 + salt)}
            self._row_herds[key] = st
        return st

    def _row_herd_pick(self, hb: dict, all_d: list, all_t: list, m: int, n_cand: int) -> tuple[list, list]:
        """v36 per-row target herding: all_d/all_t hold n_cand renders of the same m rows (candidate-major);
        for each row keep the render that moves the running feature histogram closest to the real one."""
        e_row, e_bin, cnt_mat, t_pos = _TC.bins_long(all_d, all_t, return_cnt=True)
        # v42: Swift's noise lines never carry more than 4 stop words / 3 finance words / 3 single other words,
        # and rows never more than 4 <other_words> spans; a candidate above any of these is only kept if every
        # candidate of that row is (count values real data never has cost a lot of JSD).
        viol = None
        if TAG_COUNT_MAX:
            v_any = np.zeros(len(all_t), dtype=bool)
            for tg, mx in TAG_COUNT_MAX.items():
                v_any |= (cnt_mat[t_pos[tg]] > mx)
            if v_any.any():
                viol = v_any.reshape(n_cand, m).astype(np.float64)
        cand_k = e_row // m
        r_in = e_row % m
        order = np.argsort(r_in, kind="stable")
        r_in, cand_k, e_bin = r_in[order], cand_k[order], e_bin[order]
        bounds = np.searchsorted(r_in, np.arange(0, m + 1))
        S, T, w = hb["S"], hb["T"], hb["w"]
        batch = 200
        pick = np.zeros(m, dtype=np.int64)
        for r0 in range(0, m, batch):
            r1 = min(m, r0 + batch)
            lo, hi = bounds[r0], bounds[r1]
            bb = e_bin[lo:hi]
            frac = (hb["done"] + r0 + 0.5 * (r1 - r0)) / hb["N"]
            vals = w[bb] * (2.0 * (S[bb] - frac * T[bb]) + 1.0)
            key = cand_k[lo:hi] * (r1 - r0) + (r_in[lo:hi] - r0)
            sc = np.bincount(key, weights=vals, minlength=n_cand * (r1 - r0)).reshape(n_cand, r1 - r0)
            if viol is not None:
                sc = sc + viol[:, r0:r1] * 1e12
            best = np.argmin(sc, axis=0)
            pick[r0:r1] = best
            keep = cand_k[lo:hi] == best[r_in[lo:hi] - r0]
            np.add.at(S, bb[keep], 1.0)
        hb["done"] += m
        out_d = [all_d[int(k) * m + i] for i, k in enumerate(pick.tolist())]
        out_t = [all_t[int(k) * m + i] for i, k in enumerate(pick.tolist())]
        return out_d, out_t

    def _ben_expected_bins(self, rng_h, ids, b_acct_strs, b_acct_bank, b_acct_is_B, b_acct_addr_cc, prof,
                           n_draw: int):
        """Render n_draw rows per account id (profiles from `prof`) and return (row->id index, bin) pairs."""
        rep = np.repeat(np.asarray(ids, dtype=np.int64), n_draw)
        m = len(rep)
        d, t = self._render_ben_rows(
            rep, b_acct_strs, b_acct_bank, b_acct_is_B, b_acct_addr_cc, prof,
            rng_h.random((m, 17)).tolist(), rng_h.random(m).tolist(), rng_h.random(m).tolist(),
            rng_h.integers(1, 0x7FFFFFFF, size=m, dtype=np.int64).tolist())
        e_row, e_bin = _TC.bins_long(d, t)
        return e_row // n_draw, e_bin

    def herd_beneficiary_profiles(self, b_prof_idxs, b_acct_strs, b_acct_bank, b_acct_is_B, b_acct_addr_cc,
                                  b_acct_vol, herd_min: int = 8, n_cand: int = 16, n_draw: int = 2) -> None:
        """v38 target herding for beneficiary accounts (in place on b_prof_idxs).

        A beneficiary account keeps one Faker profile (name, street, city, business...) for all its rows, so
        per-row herding cannot move tag lengths. Heavy accounts (vol >= herd_min) therefore choose among
        n_cand profiles (current one first) so that ALL beneficiary rows together match the real row-share
        histograms in world_text_targets.json. Light accounts form the fixed part, measured from one render
        each. Uses its own RNG streams, so no other column changes."""
        if self.b_text_target is None:
            return
        vol = np.asarray(b_acct_vol, dtype=np.int64)
        n_rows = float(vol.sum())
        heavy = np.where(vol >= herd_min)[0]
        if len(heavy) < 8:
            return
        heavy = heavy[np.argsort(-vol[heavy], kind="mergesort")]
        light = np.where((vol > 0) & (vol < herd_min))[0]
        rng_h = np.random.default_rng(20260401 + 3838)
        NB = _TC.N_BINS
        batch = 40_000

        # Fixed part: light accounts, one render each, weighted by volume
        F = np.zeros(NB, dtype=np.float64)
        for b0 in range(0, len(light), batch):
            ids = light[b0:b0 + batch]
            r_i, b_i = self._ben_expected_bins(rng_h, ids, b_acct_strs, b_acct_bank, b_acct_is_B, b_acct_addr_cc,
                                               b_prof_idxs, 1)
            F += np.bincount(b_i, weights=vol[ids][r_i].astype(np.float64), minlength=NB)
        T_all = np.asarray(self.b_text_target, dtype=np.float64) * n_rows
        T = T_all - F
        w = np.asarray(_TC.weight_vector(T_all.tolist(), 200.0), dtype=np.float64)

        # Candidate profiles for heavy accounts: candidate 0 = current profile
        n_h = len(heavy)
        ps = self.pool_size
        cand = np.empty((n_h, n_cand, 9), dtype=np.uint16)
        cand[:, 0, :] = b_prof_idxs[heavy]
        cand[:, 1:, :8] = _cand_profiles(rng_h, n_h * (n_cand - 1), ps).reshape(n_h, n_cand - 1, 8)
        cand[:, 1:, 8] = rng_h.integers(0, 1000, size=(n_h, n_cand - 1), dtype=np.uint16)
        # v52: prevent any heavy account from taking a rare long-business slot (L>=49) whose global
        # 1M budget T_all is smaller than 1.2 * account volume (stops single-account L=56 JSD spikes).
        off_biz, mx_biz = _TC._LEN_IDX["business"]
        guard_rng = np.random.default_rng(20260401 + 3839)
        for hi_g, aid_g in enumerate(heavy.tolist()):
            pb_g = self.cc_pools_B[int(b_acct_addr_cc[aid_g])]["biz"]
            nb_g = len(pb_g)
            v_g = float(vol[aid_g])
            lim_g = 1.2 * v_g
            hi_pool = min(ps, nb_g)
            for kc_g in range(n_cand):
                cur_g = int(cand[hi_g, kc_g, 4])
                lb_g = len(pb_g[cur_g % nb_g])
                if lb_g >= 49 and T_all[off_biz + min(mx_biz, lb_g)] < lim_g:
                    for _tg in range(40):
                        ci_g = int(guard_rng.integers(0, hi_pool))
                        lc_g = len(pb_g[ci_g])
                        if lc_g < 49 or T_all[off_biz + min(mx_biz, lc_g)] >= lim_g:
                            cand[hi_g, kc_g, 4] = ci_g
                            break
        flat_prof = cand.reshape(n_h * n_cand, 9)
        p_of = np.repeat(heavy, n_cand)  # pseudo-account -> real account
        p_strs = [b_acct_strs[int(a)] for a in p_of.tolist()]
        p_bank, p_isb, p_cc = b_acct_bank[p_of], b_acct_is_B[p_of], b_acct_addr_cc[p_of]

        # Sparse expected bin counts per pseudo-account, stored flat (offsets) to keep memory low
        n_p = n_h * n_cand
        bins_parts, vals_parts, pid_parts = [], [], []
        pb = max(1, batch // n_draw)
        for p0 in range(0, n_p, pb):
            ids = np.arange(p0, min(n_p, p0 + pb), dtype=np.int64)
            r_i, b_i = self._ben_expected_bins(rng_h, ids, p_strs, p_bank, p_isb, p_cc, flat_prof, n_draw)
            uk, cnt = np.unique(ids[r_i] * NB + b_i, return_counts=True)
            pid = uk // NB
            pid_parts.append(pid)
            bins_parts.append((uk % NB).astype(np.int32))
            vals_parts.append((cnt * (vol[p_of[pid]] / n_draw)).astype(np.float64))
        all_pid = np.concatenate(pid_parts)
        all_bins = np.concatenate(bins_parts)
        all_vals = np.concatenate(vals_parts)
        del pid_parts, bins_parts, vals_parts, p_strs
        offs = np.searchsorted(all_pid, np.arange(n_p + 1)).tolist()
        del all_pid
        cand_idx = [all_bins[offs[p]:offs[p + 1]] for p in range(n_p)]
        cand_val = [all_vals[offs[p]:offs[p + 1]] for p in range(n_p)]

        # Greedy herding toward the residual target, then coordinate-descent polishing
        S = np.zeros(NB, dtype=np.float64)
        V_h = float(vol[heavy].sum())
        placed = 0.0
        chosen = [0] * n_h
        for h in range(n_h):
            v = float(vol[heavy[h]])
            frac = (placed + v) / V_h
            best, best_sc = 0, 1e300
            for k in range(n_cand):
                ix = cand_idx[h * n_cand + k]
                a = cand_val[h * n_cand + k]
                sc = float(np.dot(w[ix], a * (2.0 * (S[ix] - frac * T[ix]) + a)))
                if sc < best_sc:
                    best, best_sc = k, sc
            chosen[h] = best
            S[cand_idx[h * n_cand + best]] += cand_val[h * n_cand + best]
            placed += v
        for _ in range(6):
            n_changed = 0
            for h in range(n_h):
                old_k = chosen[h]
                S[cand_idx[h * n_cand + old_k]] -= cand_val[h * n_cand + old_k]
                best, best_sc = old_k, 1e300
                for k in range(n_cand):
                    ix = cand_idx[h * n_cand + k]
                    a = cand_val[h * n_cand + k]
                    sc = float(np.dot(w[ix], a * (2.0 * (S[ix] - T[ix]) + a)))
                    if sc < best_sc:
                        best, best_sc = k, sc
                chosen[h] = best
                n_changed += best != old_k
                S[cand_idx[h * n_cand + best]] += cand_val[h * n_cand + best]
            if n_changed == 0:
                break
        ch = np.asarray(chosen, dtype=np.int64)
        b_prof_idxs[heavy] = cand[np.arange(n_h), ch]
        self.b_herd_stats = (n_h, int((ch != 0).sum()))
        del cand, flat_prof, cand_idx, cand_val
        gc.collect()

    def _render_ben_rows(self, ba_ids, b_acct_strs, b_acct_bank, b_acct_is_B, b_acct_addr_cc, b_prof_idxs,
                         u_all, u_noise, u_pat, seeds) -> tuple[list[str], list[str]]:
        m = len(ba_ids)
        bic_list = self.world.bic_list
        bank_is_iban = self.world.bank_is_iban.tolist()
        bank_cc_list = self.world.bank_cc.tolist()
        p_n_B = min(0.95, self.role_cfg["B_B"]["has_noise_line"] + 0.0075)
        p_n_C = self.role_cfg["B_C"]["has_noise_line"]
        p_n_C_nonib = min(0.95, p_n_C + 0.0055)

        ba_l = ba_ids.tolist()
        bb_l = b_acct_bank[ba_ids].tolist()
        bt_l = b_acct_is_B[ba_ids].tolist()
        bc_l = b_acct_addr_cc[ba_ids].tolist()
        prof_l = b_prof_idxs[ba_ids].tolist()

        dets: list[str] = [""] * m
        toks: list[str] = [""] * m
        for i in range(m):
            aid = ba_l[i]
            bi = bb_l[i]
            is_b = bt_l[i]
            p_row = prof_l[i]
            u_row = u_all[i]
            if u_row[15] < 0.34:
                u_row[7] = p_row[8] * 0.001
            ad, at, bd, bt, md = self._build_party_base(
                role_key="B_B" if is_b else "B_C",
                addr_cc_id=bc_l[i],
                bank_cc_id=bank_cc_list[bi],
                is_B=is_b,
                bic_str=bic_list[bi],
                acct_body=b_acct_strs[aid][6:],
                is_iban=bool(bank_is_iban[bi]),
                prof_idxs=(p_row[0], p_row[1], p_row[2], p_row[3], p_row[4], p_row[5], p_row[6], p_row[7]),
                u_tuple=tuple(u_row),
                r_seed_int=seeds[i],
            )
            if md != 2:
                dets[i] = bd
                toks[i] = bt
            else:
                p_n = p_n_B if is_b else (p_n_C if bank_is_iban[bi] else p_n_C_nonib)
                d, t = self._finalize_unstructured(ad, at, bd, bt, u_noise[i], p_n, u_pat[i], seeds[i] ^ 0x5A3C19, is_ord=False)
                dets[i] = d
                toks[i] = t
        return dets, toks
