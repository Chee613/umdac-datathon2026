"""Station 6 builder (add-on): tag-length PMFs by role for business / company_keyword / other_words /
first_name / last_name (1M random rows of the 10M), and the company-keyword vocabulary per address
country (from analysis/out/text_vocab.json; a closed Swift/Faker vocabulary, not personal data).
Updates build_ref/work/text_grammar.json."""
import json
import os
import re
from collections import Counter, defaultdict

import numpy as np
import polars as pl

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PQ = os.path.join(ROOT, "data", "payments.parquet")
WORK = os.path.join(os.path.dirname(__file__), "work")
AOUT = os.path.join(os.path.dirname(__file__), "..", "analysis", "out")
G = json.load(open(os.path.join(WORK, "text_grammar.json")))
rng = np.random.default_rng(29)
idx = np.sort(rng.choice(10_000_000, 3_000_000, replace=False))
df = pl.scan_parquet(PQ).with_row_index("i").filter(pl.col("i").is_in(idx)).select("ORDERING_TOKENS", "BENEFICIARY_TOKENS").collect()
lens = defaultdict(Counter)
for role, col in (("O", "ORDERING_TOKENS"), ("B", "BENEFICIARY_TOKENS")):
    for s in df[col].to_list():
        name_part = True
        mx = re.search(r"<(?:country_code|city|post_code|country_name):([A-Z]{2})", s)
        X = mx.group(1) if mx else None
        for m in re.finditer(r"<([a-z_]+)(?::([^>]*))?>", s):
            t, p = m.group(1), m.group(2)
            if t in ("street", "city", "post_code", "country_code", "country_name"):
                name_part = False
            if t in ("business", "company_keyword", "first_name", "last_name") and p and p.isdigit():
                lens[f"{role}_{t}"][int(p)] += 1
                if t == "business" and X:
                    lens[f"{role}_{t}_{X}"][int(p)] += 1
            if t == "other_words" and p and p.isdigit() and p != "2":
                lens[f"{role}_other_words_{'name' if name_part else 'addr'}"][int(p)] += 1
for k, c in lens.items():
    if k.count("_") >= 2 and k.split("_")[-1].isupper() and sum(c.values()) < 200:
        continue
    G["len"][k] = dict(c)
vocab = json.load(open(os.path.join(AOUT, "text_vocab.json")))
kw_glob = Counter()
kw = {}
for X, v in vocab.items():
    c = Counter(v.get("company_keyword", {}))
    kw_glob.update(c)
    if sum(c.values()) >= 20:
        kw[X] = dict(c.most_common(150))
kw["__ALL__"] = dict(kw_glob.most_common(1500))
G["kw_vocab"] = kw
json.dump(G, open(os.path.join(WORK, "text_grammar.json"), "w"))
for k in sorted(lens):
    c = lens[k]; t = sum(c.values())
    print(k, t, "mean %.2f" % (sum(a * b for a, b in c.items()) / t))
print("keyword vocab countries:", len(kw) - 1, "top global:", kw_glob.most_common(12))
