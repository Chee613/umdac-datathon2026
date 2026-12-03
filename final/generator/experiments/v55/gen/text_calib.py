"""v36: row-level text feature bins shared by the reference builder and the generator.

Every feature is a 1-unit exact bin of a per-row text statistic (character classes, words, lines, tags)
or of a tag payload length, computed from the final DETAILS/TOKENS strings. Stored targets are
row-share histograms over these bins for the real ordering text (aggregate counts only, no strings).
"""

from __future__ import annotations

import re

_TAG_RE = re.compile(r"<([^>:]+)(?::([^>]+))?>")
_NUM_TAGS = ("iban", "street", "business", "company_keyword", "other_words", "other_word", "last_name",
             "first_name", "numerical", "truncation", "line_break")
_CC_TAGS = ("city", "post_code")
_STR_TAGS = ("chr", "finance_word", "stop_word")

# (name, cap) for per-row base statistics; bins are 0..cap (values above cap go to cap)
_DET_STATS = (("d_len", 129), ("d_let", 99), ("d_dig", 49), ("d_sp", 19), ("d_pun", 24), ("d_wd", 19),
              ("d_ln", 6), ("d_sty", 3), ("d_tags", 4))
_TOK_STATS = (("t_len", 219), ("t_let", 139), ("t_dig", 44), ("t_sp", 14), ("t_pun", 79), ("t_wd", 19),
              ("t_ln", 6), ("t_tags", 24))
# per-row tag counts (0..4) and payload-length bins for each occurrence
_CNT_TAGS = ("other_words", "numerical", "line_break", "chr", "business", "first_name", "last_name", "street",
             "city", "post_code", "company_keyword", "iban", "country_code", "country_name", "separator",
             "truncation", "finance_word", "other_word", "stop_word")
# v38: caps raised to cover the real maxima (v36 caps lumped 1-3% of business / company_keyword / city
# lengths into the top bin, so herding could not see those lengths and over-filled them)
_LEN_TAGS = (("other_words", 75), ("numerical", 20), ("line_break", 140), ("chr", 40), ("business", 90),
             ("first_name", 24), ("last_name", 41), ("street", 65), ("city", 54), ("post_code", 12),
             ("company_keyword", 30), ("iban", 34), ("truncation", 40), ("finance_word", 30),
             ("other_word", 30), ("stop_word", 12))

GROUPS: list[tuple[str, int]] = []
GROUPS += [(n, c + 1) for n, c in _DET_STATS]
GROUPS += [(n, c + 1) for n, c in _TOK_STATS]
GROUPS += [(f"cnt[{t}]", 5) for t in _CNT_TAGS]
GROUPS += [(f"len[{t}]", c + 1) for t, c in _LEN_TAGS]
OFFS: dict[str, int] = {}
_o = 0
for _n, _sz in GROUPS:
    OFFS[_n] = _o
    _o += _sz
N_BINS = _o
_CAP = {n: sz - 1 for n, sz in GROUPS}
_CNT_IDX = {t: OFFS[f"cnt[{t}]"] for t in _CNT_TAGS}
_LEN_IDX = {t: (OFFS[f"len[{t}]"], c) for t, c in _LEN_TAGS}


class _ClsMap(dict):
    """str.translate table: digit->'0', ASCII letter->'a', space->' ', other whitespace->'', else->'.'."""

    def __missing__(self, code: int) -> str:
        ch = chr(code)
        if "0" <= ch <= "9":
            v = "0"
        elif ("A" <= ch <= "Z") or ("a" <= ch <= "z"):
            v = "a"
        elif ch == " ":
            v = " "
        elif ch.isspace():
            v = ""
        else:
            v = "."
        self[code] = v
        return v


_CLS = _ClsMap()


def _stats(s: str) -> tuple[int, int, int, int, int]:
    c = s.translate(_CLS)
    return c.count("0"), c.count("a"), c.count(" "), c.count("."), len(s.split())


def _style(d: str) -> int:
    if "\n" not in d:
        return 0
    if d.startswith("1/") or "\n1/" in d:
        return 2
    return 3 if d.startswith("/") else 1


def row_bins(d: str, t: str) -> list[int]:
    """Bin indices (with repeats for repeated tags) of one row's (DETAILS, TOKENS)."""
    out: list[int] = []
    dg, lt, sp, pu, wd = _stats(d)
    vals = (len(d), lt, dg, sp, pu, wd, d.count("\n"), _style(d), d.count("<"))
    for (n, _c), v in zip(_DET_STATS, vals):
        out.append(OFFS[n] + min(_CAP[n], v))
    dg, lt, sp, pu, wd = _stats(t)
    vals = (len(t), lt, dg, sp, pu, wd, t.count("\n"), t.count("<"))
    for (n, _c), v in zip(_TOK_STATS, vals):
        out.append(OFFS[n] + min(_CAP[n], v))
    cnt: dict[str, int] = {}
    if "<" in t:
        for m in _TAG_RE.finditer(t):
            tg = m.group(1)
            pl = m.group(2)
            cnt[tg] = cnt.get(tg, 0) + 1
            li = _LEN_IDX.get(tg)
            if li is None or pl is None:
                continue
            if tg in _CC_TAGS:
                parts = pl.rsplit(":", 1)
                if len(parts) != 2 or not parts[1].isdigit():
                    continue
                v = int(parts[1])
            elif tg in _STR_TAGS:
                v = len(pl)
            else:
                v = int(pl) if pl.isdigit() else len(pl)
            out.append(li[0] + min(li[1], v))
    for tg, base in _CNT_IDX.items():
        out.append(base + min(4, cnt.get(tg, 0)))
    return out


def weight_vector(target: list[float], floor: float) -> list[float]:
    """Chi-square weights per bin, normalised per feature group so every scored distribution counts the
    same however many rows carry it: w = (N / N_g) / max(T, floor * N_g / N)."""
    w = [0.0] * N_BINS
    n_rows = max(1e-9, sum(target[OFFS["d_len"]:OFFS["d_len"] + _CAP["d_len"] + 1]))
    for n, sz in GROUPS:
        o = OFFS[n]
        n_g = sum(target[o:o + sz])
        if n_g <= 0:
            continue
        g = n_g / n_rows
        fl = max(5.0, floor * g)
        for b in range(o, o + sz):
            w[b] = 1.0 / (g * max(target[b], fl))
    return w


def bins_long(dets: list[str], toks: list[str], return_cnt: bool = False):
    """Vectorised row_bins for many rows: returns (row index array, bin index array), one entry per bin hit."""
    import numpy as np
    import polars as pl

    n = len(dets)
    df = pl.DataFrame({"d": dets, "t": toks}, schema={"d": pl.String, "t": pl.String})
    pun = r"[^A-Za-z0-9\s]"
    cols = []
    for side, stats in (("d", _DET_STATS), ("t", _TOK_STATS)):
        c = pl.col(side)
        exprs = {
            "len": c.str.len_chars(), "let": c.str.count_matches(r"[A-Za-z]"), "dig": c.str.count_matches(r"[0-9]"),
            "sp": c.str.count_matches(" ", literal=True), "pun": c.str.count_matches(pun),
            "wd": c.str.count_matches(r"\S+"), "ln": c.str.count_matches("\n", literal=True),
        }
        if side == "d":
            exprs["tags"] = c.str.count_matches("<", literal=True)
            exprs["sty"] = (pl.when(~c.str.contains("\n", literal=True)).then(0)
                            .when(c.str.starts_with("1/") | c.str.contains("\n1/", literal=True)).then(2)
                            .when(c.str.starts_with("/")).then(3).otherwise(1))
        else:
            exprs["tags"] = c.str.count_matches("<", literal=True)
        for name, cap in stats:
            key = name.split("_", 1)[1]
            cols.append((pl.min_horizontal(exprs[key].cast(pl.Int64), pl.lit(cap)) + OFFS[name]).alias(name))
    wide = df.select(cols).to_numpy()
    rows_a = np.repeat(np.arange(n, dtype=np.int64), wide.shape[1])
    bins_a = wide.reshape(-1).astype(np.int64)

    # Same non-overlapping matches as the scorer's TAG_RE.finditer
    all_tags = (df.select(pl.int_range(0, n, dtype=pl.Int64).alias("r"),
                          pl.col("t").str.extract_all(r"<[^>:]+(?::[^>]+)?>").alias("m"))
                .explode("m").drop_nulls("m")
                .select("r", pl.col("m").str.extract(r"^<([^>:]+)", 1).alias("nm"),
                        pl.col("m").str.extract(r"^<[^>:]+:([^>]+)>$", 1).alias("p")))
    cnt_df = all_tags.filter(pl.col("nm").is_in(list(_CNT_TAGS))).group_by("r", "nm").len()
    cnt_r, cnt_nm, cnt_c = cnt_df["r"].to_numpy(), cnt_df["nm"].to_list(), cnt_df["len"].to_numpy()
    cnt_mat = np.zeros((len(_CNT_TAGS), n), dtype=np.int64)
    t_pos = {tg: i for i, tg in enumerate(_CNT_TAGS)}
    cnt_mat[np.fromiter((t_pos[x] for x in cnt_nm), dtype=np.int64, count=len(cnt_nm)), cnt_r] = cnt_c
    cnt_bins = np.minimum(cnt_mat, 4) + np.asarray([_CNT_IDX[tg] for tg in _CNT_TAGS], dtype=np.int64)[:, None]
    rows_a = np.concatenate([rows_a, np.tile(np.arange(n, dtype=np.int64), len(_CNT_TAGS))])
    bins_a = np.concatenate([bins_a, cnt_bins.reshape(-1)])

    tg_df = all_tags.filter(pl.col("nm").is_in(list(_LEN_IDX.keys())) & pl.col("p").is_not_null())
    if tg_df.height:
        val = (pl.when(pl.col("nm").is_in(list(_CC_TAGS))).then(pl.col("p").str.extract(r":(\d+)$", 1).cast(pl.Int64, strict=False))
               .when(pl.col("nm").is_in(list(_STR_TAGS))).then(pl.col("p").str.len_chars().cast(pl.Int64))
               .when(pl.col("p").str.contains(r"^\d+$")).then(pl.col("p").cast(pl.Int64, strict=False))
               .otherwise(pl.col("p").str.len_chars().cast(pl.Int64)))
        base = pl.col("nm").replace_strict({k: v[0] for k, v in _LEN_IDX.items()}, return_dtype=pl.Int64)
        capx = pl.col("nm").replace_strict({k: v[1] for k, v in _LEN_IDX.items()}, return_dtype=pl.Int64)
        tg_df = tg_df.select("r", (base + pl.min_horizontal(val, capx)).alias("b")).drop_nulls("b")
        rows_a = np.concatenate([rows_a, tg_df["r"].to_numpy()])
        bins_a = np.concatenate([bins_a, tg_df["b"].to_numpy()])
    if return_cnt:
        return rows_a, bins_a, cnt_mat, t_pos
    return rows_a, bins_a
