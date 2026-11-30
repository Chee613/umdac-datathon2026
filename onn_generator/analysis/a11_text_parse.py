"""Phase 1/4 text grammar extraction. Parses TOKENS of a random 2M-row subset of the 10M rows into
  style (bic_bare / acct_bic / s123 / acct_free / free), account-line kind, name skeleton, address
  skeleton, address country X, noise-line skeleton, wrap markers
and writes out/text_parsed.parquet for the grammar builder and the rule checks."""
import re

import numpy as np
import polars as pl
from _db import PQ, OUT

TAG = re.compile(r"<([a-z_]+)(?::([^>]*))?>")
ADDR = {"street", "post_code", "city", "country_code", "country_name"}
NAME = {"first_name", "last_name", "business", "company_keyword"}

rng = np.random.default_rng(11)
n_all = pl.scan_parquet(PQ).select(pl.len()).collect().item()
idx = np.sort(rng.choice(n_all, 2_000_000, replace=False))
df = pl.scan_parquet(PQ).with_row_index("i").filter(pl.col("i").is_in(idx)).select(
    "ORDERING_TOKENS", "BENEFICIARY_TOKENS", "ORDERING_DETAILS", "BENEFICIARY_DETAILS", "ORDERING_TYPE",
    "BENEFICIARY_TYPE", "ORDERING_BIC8", "BENEFICIARY_BIC8", "ORDERING_ACCOUNT", "BENEFICIARY_ACCOUNT").collect()


def tags_of(s):
    return [(m.group(1), m.group(2)) for m in TAG.finditer(s)]


def parse(tok: str, det: str):
    lines = tok.split("\n")
    dl = det.split("\n")
    r = {"n_tok_lines": len(lines), "n_det_lines": len(dl)}
    if len(lines) == 1 and "<" in tok and not any(t in ADDR | NAME for t, _ in tags_of(tok)) and len(det) == 8:
        r["style"] = "bic_bare"; r["bic_tok"] = tok
        return r
    acct = None
    rest = lines
    if lines[0].startswith("/") and not lines[0].startswith("1/"):
        acct = lines[0]; rest = lines[1:]
    elif lines[0].startswith("<line_break") is False and lines[0].startswith("<other_words") and len(dl) >= 2 and dl[0].startswith("/"):
        acct = lines[0]; rest = lines[1:]
    r["acct_tok"] = acct
    if rest and re.match(r"^1/", rest[0]) or (rest and any(re.match(r"^[23]/", x) for x in rest)):
        r["style"] = "s123"
        r["s123"] = "\n".join(rest)
        return r
    if acct is not None and len(rest) == 1 and len(dl) == 2 and len(dl[1]) == 8 and not any(t in ADDR | NAME for t, _ in tags_of(rest[0])):
        r["style"] = "acct_bic"; r["bic_tok"] = rest[0]
        return r
    r["style"] = "acct_free" if acct is not None else "free"
    body = rest[0] if rest else ""
    noise = "\n".join(rest[1:]) if len(rest) > 1 else ""
    lb = re.findall(r"<line_break:(\d+)>", body)
    r["n_lb"] = len(lb)
    body = re.sub(r"<line_break:\d+>", "", body)
    tg = tags_of(body)
    # split name / address: address starts at first ADDR tag or first digit-chr after a name tag
    cut = len(tg)
    seen_name = False
    for i, (t, p) in enumerate(tg):
        if t in NAME:
            seen_name = True
        if t in ADDR or (t == "chr" and p and any(ch == "9" for ch in p) and seen_name) or (t == "other_words" and p == "2"):
            cut = i
            break
    X = None
    for t, p in tg:
        if t in ("post_code", "city", "country_name") and p:
            X = p.split(":")[0]; break
        if t == "country_code" and p:
            X = p; break
    r["X"] = X

    def gen(tlist):
        out = []
        for t, p in tlist:
            if t == "chr":
                out.append("chr:" + p if p and len(p) <= 6 else "chr:L")
            elif t in ("separator",):
                out.append(f"sep:{p}")
            elif t == "other_words" and p == "2":
                out.append("ow2")
            elif t in ("country_name",):
                out.append("country_name")
            elif t in ("post_code", "city", "country_code"):
                out.append(t)
            else:
                out.append(t)
        return " ".join(out)
    r["name_sk"] = gen(tg[:cut])
    r["addr_sk"] = gen(tg[cut:])
    r["noise_sk"] = re.sub(r":\d+>", ">", noise)
    r["noise_tok"] = noise
    return r


rows = []
for role, tc, dc, ty, bic, ac in (("O", "ORDERING_TOKENS", "ORDERING_DETAILS", "ORDERING_TYPE", "ORDERING_BIC8", "ORDERING_ACCOUNT"),
                                  ("B", "BENEFICIARY_TOKENS", "BENEFICIARY_DETAILS", "BENEFICIARY_TYPE", "BENEFICIARY_BIC8", "BENEFICIARY_ACCOUNT")):
    for tok, det, t, b, a in zip(df[tc].to_list(), df[dc].to_list(), df[ty].to_list(), df[bic].to_list(), df[ac].to_list()):
        r = parse(tok, det)
        r.update({"role": role, "type": t, "bcc": b[4:6], "acct": a})
        rows.append(r)
out = pl.DataFrame(rows, infer_schema_length=None)
out.write_parquet(f"{OUT}/text_parsed.parquet")
print(out.group_by(["role", "style"]).len().sort(["role", "len"], descending=[False, True]))
print("X missing share (free/acct_free):", out.filter(pl.col("style").is_in(["free", "acct_free"]))["X"].is_null().mean())
o = out.filter((pl.col("role") == "O") & pl.col("X").is_not_null())
print("ordering X == bank country:", (o["X"] == o["bcc"]).mean())
b = out.filter((pl.col("role") == "B") & pl.col("X").is_not_null())
print("beneficiary X == bank country:", (b["X"] == b["bcc"]).mean())
