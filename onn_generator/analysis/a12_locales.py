"""Phase 4 / Station 6: which Faker locale produced each country's names, streets and cities?

1. Align single-line text bodies (no wrap, no noise line) of the parsed 2M-row subset: walk the TOKENS
   tags and slice the DETAILS line by the tag lengths -> observed strings per (address country X, tag).
2. For every Faker locale, generate pools (first/last names, companies, streets, cities, postcodes),
   transliterate with anyascii and uppercase (as the data are).
3. Score locale L for country X by count-weighted coverage of X's observed first names, last names,
   street words and cities by L's pools. Report best and runner-up; mixtures show up as two good locales.
Writes out/locale_scores.json and out/text_vocab.json (observed strings per X/tag, counts)."""
import json
import re
from collections import Counter, defaultdict

import polars as pl
from anyascii import anyascii
from faker import Faker
from faker.config import AVAILABLE_LOCALES
from _db import PQ, OUT

TAG = re.compile(r"<([a-z_]+)(?::([^>]*))?>|([^<]+)")
d = pl.read_parquet(f"{OUT}/text_parsed.parquet")
# need DETAILS: re-read the same subset rows (same seed / order as a11)
import numpy as np
rng = np.random.default_rng(11)
n_all = pl.scan_parquet(PQ).select(pl.len()).collect().item()
idx = np.sort(rng.choice(n_all, 2_000_000, replace=False))
raw = pl.scan_parquet(PQ).with_row_index("i").filter(pl.col("i").is_in(idx)).select(
    "ORDERING_TOKENS", "BENEFICIARY_TOKENS", "ORDERING_DETAILS", "BENEFICIARY_DETAILS").collect()
obs = defaultdict(lambda: defaultdict(Counter))  # X -> tag -> Counter(strings)
ok = bad = 0
for tc, dc in (("ORDERING_TOKENS", "ORDERING_DETAILS"), ("BENEFICIARY_TOKENS", "BENEFICIARY_DETAILS")):
    for tok, det in zip(raw[tc].to_list(), raw[dc].to_list()):
        tl = tok.split("\n"); dl = det.split("\n")
        if len(tl) != len(dl):
            continue
        for tline, dline in zip(tl, dl):
            if "<line_break" in tline or "<truncation" in tline:
                continue
            pos = 0; good = True; pieces = []; X = None
            for m in TAG.finditer(tline):
                t, p, lit = m.group(1), m.group(2), m.group(3)
                if lit is not None:
                    if dline[pos:pos + len(lit)] != lit:
                        good = False; break
                    pos += len(lit); continue
                if t == "country_name":
                    s = dline[pos:]
                    if " " in s and False:
                        pass
                    nxt = len(dline)
                    pieces.append((t, s)); pos = nxt
                    X = p.split(":")[0]; continue
                if t == "country_code":
                    ln = 2; X = p
                elif t in ("city", "post_code"):
                    cc, ln = p.split(":"); ln = int(ln); X = cc
                elif t in ("chr", "finance_word", "stop_word"):
                    ln = len(p)
                elif t == "separator":
                    ln = len(p)
                else:
                    try:
                        ln = int(p)
                    except (TypeError, ValueError):
                        good = False; break
                pieces.append((t, dline[pos:pos + ln])); pos += ln
            if not good or pos != len(dline) or X is None:
                bad += good is False; continue
            ok += 1
            for t, s in pieces:
                if t in ("first_name", "last_name", "street", "city", "business", "company_keyword", "other_words", "post_code", "country_name"):
                    obs[X][t][s] += 1
print(f"aligned lines {ok:,} (misaligned {bad:,}); countries with data {len(obs)}")


def up(s):
    return anyascii(s).upper()


pools = {}
for L in sorted(AVAILABLE_LOCALES):
    f = Faker(L)
    f.seed_instance(1)
    P = {}
    for name, fn in (("first_name", "first_name"), ("last_name", "last_name"), ("city", "city"), ("street", "street_name"),
                     ("company", "company"), ("postcode", "postcode")):
        try:
            P[name] = set(up(getattr(f, fn)()) for _ in range(4000 if name != "postcode" else 200))
        except Exception:
            P[name] = set()
    P["street_words"] = set(w for s in P["street"] for w in s.split())
    pools[L] = P
print("pools built for", len(pools), "locales")

scores = {}
for X, tags in obs.items():
    res = []
    fn = tags.get("first_name", Counter()); ln = tags.get("last_name", Counter()); ct = tags.get("city", Counter())
    sw = Counter()
    for s, c in tags.get("street", Counter()).items():
        for w in s.split():
            sw[w] += c
    tot = {k: sum(v.values()) for k, v in (("fn", fn), ("ln", ln), ("ct", ct), ("sw", sw))}
    for L, P in pools.items():
        cov = {}
        for k, cnt, pool in (("fn", fn, P["first_name"]), ("ln", ln, P["last_name"]), ("ct", ct, P["city"]), ("sw", sw, P["street_words"])):
            if tot[k] >= 20:
                cov[k] = sum(c for s, c in cnt.items() if s in pool) / tot[k]
        if cov:
            res.append((sum(cov.values()) / len(cov), L, cov))
    res.sort(key=lambda r: -r[0])
    scores[X] = {"n": tot, "top": [(round(s, 3), L, {k: round(v, 3) for k, v in c.items()}) for s, L, c in res[:4]]}
for X in sorted(scores, key=lambda x: -sum(scores[x]["n"].values()))[:80]:
    t = scores[X]["top"]
    print(X, scores[X]["n"], t[:2])
json.dump(scores, open(f"{OUT}/locale_scores.json", "w"), indent=1)
vocab = {X: {t: dict(c.most_common(3000)) for t, c in tags.items()} for X, tags in obs.items()}
json.dump(vocab, open(f"{OUT}/text_vocab.json", "w"))
