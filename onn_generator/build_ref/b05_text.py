"""Station 6 builder: text grammar (aggregate probability tables, vocabularies, locale mixtures).

Inputs: data/payments.parquet (random 2M-row subset, same seed as analysis/a11), analysis/out/text_vocab.json
(observed strings per address country and tag, from a12). Output: build_ref/work/text_grammar.json.
Stores: style mix, account-line variants, BIC masking, name skeletons per (role, type), address
skeletons per address country, noise-line skeletons, structured 1/2/3 skeletons, word vocabularies
(finance/stop words are explicit Swift vocabularies), length PMFs, English country names, Faker locale
mixtures per (country, component), beneficiary mirror-country tables P(X | bank country, type)."""
import json
import os
import re
import time
from collections import Counter, defaultdict

import numpy as np
import polars as pl
from anyascii import anyascii
from faker import Faker
from faker.config import AVAILABLE_LOCALES

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PQ = os.path.join(ROOT, "data", "payments.parquet")
WORK = os.path.join(os.path.dirname(__file__), "work")
AOUT = os.path.join(os.path.dirname(__file__), "..", "analysis", "out")
t0 = time.time()
TAG = re.compile(r"<([a-z_]+)(?::([^>]*))?>")
ADDR_T = {"street", "post_code", "city", "country_code", "country_name"}
NAME_T = {"first_name", "last_name", "business", "company_keyword"}

rng = np.random.default_rng(11)
n_all = pl.scan_parquet(PQ).select(pl.len()).collect().item()
idx = np.sort(rng.choice(n_all, 2_000_000, replace=False))
df = pl.scan_parquet(PQ).with_row_index("i").filter(pl.col("i").is_in(idx)).select(
    "ORDERING_TOKENS", "BENEFICIARY_TOKENS", "ORDERING_DETAILS", "BENEFICIARY_DETAILS", "ORDERING_TYPE",
    "BENEFICIARY_TYPE", "ORDERING_BIC8", "BENEFICIARY_BIC8", "ORDERING_ACCOUNT").collect()
print(f"loaded {df.height:,} rows ({time.time()-t0:.0f}s)")


def gen_tag(m):
    t, p = m.group(1), m.group(2)
    if t in ("post_code", "city", "country_code", "country_name"):
        return f"<{t}>"
    if t == "chr":
        return f"<chr:{p}>" if p is not None and len(p) <= 6 else "<chr:L>"
    if t == "other_words":
        return "<other_words:2>" if p == "2" else "<other_words>"
    if t in ("separator",):
        return f"<separator:{p}>"
    if t in ("finance_word", "stop_word", "numerical", "other_word", "first_name", "last_name", "business",
             "company_keyword", "street", "iban"):
        return f"<{t}>"
    return m.group(0)


def generalize(s):
    return TAG.sub(gen_tag, s)


def split_name_addr(body):
    """split generalized body tokens at the first address tag; returns (name_sk, addr_sk)."""
    ms = list(TAG.finditer(body))
    seen_name = False
    for m in ms:
        t, p = m.group(1), m.group(2)
        if t in NAME_T:
            seen_name = True
        if t in ADDR_T or (t == "other_words" and p == "2") or (t == "chr" and p and "9" in p and seen_name):
            a = m.start()
            return body[:a].rstrip(" "), body[a:]
    return body, ""


style_c = defaultdict(Counter)
dslash = defaultdict(Counter)
bic_mask = defaultdict(Counter)
name_c = defaultdict(Counter)
addr_c = defaultdict(Counter)
noise_c = defaultdict(Counter)
noise_on = defaultdict(Counter)
s123_c = defaultdict(Counter)
fw, sw = Counter(), Counter()
lens = defaultdict(Counter)
chr_long = Counter()
noise_chr = Counter()
house_chr = Counter()
mirror = defaultdict(Counter)

for role, tc, dc, tyc, bc in (("O", "ORDERING_TOKENS", "ORDERING_DETAILS", "ORDERING_TYPE", "ORDERING_BIC8"),
                              ("B", "BENEFICIARY_TOKENS", "BENEFICIARY_DETAILS", "BENEFICIARY_TYPE", "BENEFICIARY_BIC8")):
    for tok, det, ty, bic in zip(df[tc].to_list(), df[dc].to_list(), df[tyc].to_list(), df[bc].to_list()):
        tl = tok.split("\n"); dl = det.split("\n")
        for m in TAG.finditer(tok):
            t, p = m.group(1), m.group(2)
            if t == "finance_word": fw[p] += 1
            elif t == "stop_word": sw[p] += 1
            elif t in ("numerical", "other_word") and p is not None and p.isdigit(): lens[f"{role}_{t}"][int(p)] += 1
        X = None
        for m in TAG.finditer(tok):
            t, p = m.group(1), m.group(2)
            if t in ("post_code", "city", "country_name") and p:
                X = p.split(":")[0]; break
            if t == "country_code" and p:
                X = p; break
        if role == "B" and X is not None:
            mirror[f"{bic[4:6]}|{ty}"][X] += 1
        # style
        if len(tl) == 1 and len(det) == 8 and not any(m.group(1) in NAME_T | ADDR_T for m in TAG.finditer(tok)):
            style_c[role]["bic_bare"] += 1
            bic_mask[role + "_bare"]["ow8" if tok.startswith("<other_words") else "chr"] += 1
            continue
        acct = None; rest = tl
        if tl[0].startswith("/") and not tl[0].startswith("1/"):
            acct = tl[0]; rest = tl[1:]
            dslash[role]["sep" if acct.startswith("/<separator:/>") or acct.startswith("/<chr:/") else "single"] += 1
        if rest and any(re.match(r"^(<line_break:\d+>)?[123]/", x) for x in rest):
            style_c[role]["s123" if acct is not None else "s123_noacct"] += 1
            sk = "\n".join(generalize(re.sub(r"<line_break:\d+>|<truncation:\d+>", "", x)) for x in rest)
            s123_c[f"{role}_{ty}"][sk] += 1
            if X is not None:
                s123_c[f"{role}_{ty}_{X}"][sk] += 1
            continue
        if acct is not None and len(rest) == 1 and len(dl) == 2 and len(dl[1]) == 8 and not any(
                m.group(1) in NAME_T | ADDR_T for m in TAG.finditer(rest[0])):
            style_c[role]["acct_bic"] += 1
            bic_mask[role + "_acct"]["ow8" if rest[0].startswith("<other_words") else "chr"] += 1
            continue
        st = "acct_free" if acct is not None else "free"
        style_c[role][st] += 1
        body = re.sub(r"<line_break:\d+>", "", rest[0]) if rest else ""
        noise = "\n".join(rest[1:])
        g = generalize(body)
        nm, ad = split_name_addr(g)
        name_c[f"{role}_{ty}"][nm] += 1
        if X is not None:
            name_c[f"{role}_{ty}_{X}"][nm] += 1
        if X is not None:
            addr_c[X][ad] += 1
        addr_c["__ALL__"][ad] += 1
        noise_on[role]["yes" if noise else "no"] += 1
        if noise:
            noise_c[role][generalize(noise).replace("<chr:L>", "<chr:L>")] += 1
            for m in TAG.finditer(noise):
                if m.group(1) == "chr":
                    noise_chr[m.group(2)] += 1
        for m in TAG.finditer(body):
            t, p = m.group(1), m.group(2)
            if t == "other_words" and p != "2":
                lens["other_words"][int(p)] += 1
            if t == "chr" and p is not None:
                if len(p) > 6:
                    chr_long[p] += 1
                elif "9" in p:
                    house_chr[p] += 1
print(f"parsed ({time.time()-t0:.0f}s)")


def top(counter, k, min_n=1):
    return [[s, n] for s, n in counter.most_common(k) if n >= min_n]


G = {
    "style": {r: dict(c) for r, c in style_c.items()},
    "dslash": {r: dict(c) for r, c in dslash.items()},
    "bic_mask": {r: dict(c) for r, c in bic_mask.items()},
    "name_sk": {k: top(c, 120 if k.count("_") == 1 else 30, 3) for k, c in name_c.items()
                if k.count("_") == 1 or sum(c.values()) >= 300},
    "addr_sk": {k: top(c, 60 if k != "__ALL__" else 400, 2) for k, c in addr_c.items()},
    "noise_on": {r: dict(c) for r, c in noise_on.items()},
    "noise_sk": {r: top(c, 300, 3) for r, c in noise_c.items()},
    "s123_sk": {k: top(c, 150 if k.count("_") == 1 else 25, 3) for k, c in s123_c.items()
                if k.count("_") == 1 or sum(c.values()) >= 300},
    "fw": dict(fw), "sw": dict(sw),
    "len": {k: dict(c) for k, c in lens.items()},
    "chr_long": top(chr_long, 400, 2), "noise_chr": top(noise_chr, 600, 2), "house_chr": top(house_chr, 300, 2),
    "mirror": {k: dict(c) for k, c in mirror.items() if sum(c.values()) >= 5},
}

# ---- English country names (as rendered) and locale mixtures per (country, component) ----
vocab = json.load(open(os.path.join(AOUT, "text_vocab.json")))
G["country_name"] = {X: max(v["country_name"].items(), key=lambda kv: kv[1])[0]
                     for X, v in vocab.items() if v.get("country_name")}


def up(s):
    return anyascii(s).upper()


G["locale"] = json.load(open(os.path.join(WORK, "text_grammar.json")))["locale"] if os.path.exists(os.path.join(WORK, "text_grammar.json")) else {}
json.dump(G, open(os.path.join(WORK, "text_grammar.json"), "w"))
print(f"wrote text_grammar.json ({os.path.getsize(os.path.join(WORK, 'text_grammar.json')):,} B, {time.time()-t0:.0f}s)")

