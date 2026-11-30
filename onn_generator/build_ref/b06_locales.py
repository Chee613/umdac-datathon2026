"""Station 6: Faker locale mixture per (address country, component), recomputed with
  * the generator's own transliteration (anyascii; CJK ideographs one syllable + space, unidecode style),
  * space-insensitive matching, word-level coverage for streets and cities (open-ended Faker formats),
  * preference for the country's own locale (xx_CC) when within 20 % of the best coverage,
  * en_US / en_GB preferred over other English-fallback locales on ties.
Updates build_ref/work/text_grammar.json["locale"]."""
import json
import os
import sys
from collections import Counter

from faker import Faker
from faker.config import AVAILABLE_LOCALES

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "submission"))
from gen.text import translit, _sanitize_faker  # noqa: E402

WORK = os.path.join(HERE, "work")
AOUT = os.path.join(HERE, "..", "analysis", "out")
vocab = json.load(open(os.path.join(AOUT, "text_vocab.json")))
G = json.load(open(os.path.join(WORK, "text_grammar.json")))


def norm(s):
    return s.replace(" ", "")


pools = {}
for L in sorted(AVAILABLE_LOCALES):
    f = Faker(L); _sanitize_faker(f); f.seed_instance(1)
    P = {}
    for comp, fn in (("first_name", "first_name"), ("last_name", "last_name"), ("city", "city"), ("street", "street_name")):
        try:
            vals = [translit(getattr(f, fn)()).strip() for _ in range(5000)]
        except Exception:
            vals = []
        if comp in ("city", "street"):
            P[comp] = set(w for v in vals for w in v.split())
        else:
            P[comp] = set(norm(v) for v in vals)
    pools[L] = P
print("pools ready")
PREF = {"en_US": 3, "en_GB": 2, "en": 1}
loc = {}
for X, v in vocab.items():
    loc[X] = {}
    own = [L for L in AVAILABLE_LOCALES if L.endswith("_" + X)]
    for comp in ("first_name", "last_name", "city", "street"):
        obs = Counter()
        for s, c in v.get(comp, {}).items():
            if comp in ("city", "street"):
                for w in s.split():
                    obs[w] += c
            else:
                obs[norm(s)] += c
        tot = sum(obs.values())
        if tot < 20:
            continue
        remaining = dict(obs)
        mix = []
        for it in range(3):
            cov = {L: sum(c for s, c in remaining.items() if s in P[comp]) for L, P in pools.items()}
            best = max(cov.values())
            if best / tot < (0.05 if mix else 0.02):
                break
            cands = [L for L in cov if cov[L] >= 0.8 * best] if it == 0 else [L for L in cov if cov[L] == best]
            ownc = [L for L in cands if L in own]
            if ownc:
                bl = max(ownc, key=lambda L: cov[L])
            else:
                top = [L for L in cands if cov[L] >= best * 0.999] or cands
                bl = max(top, key=lambda L: (PREF.get(L, 0), cov[L]))
            mix.append([bl, cov[bl] / tot])
            remaining = {s: c for s, c in remaining.items() if s not in pools[bl][comp]}
        if mix:
            loc[X][comp] = mix
G["locale"] = loc
json.dump(G, open(os.path.join(WORK, "text_grammar.json"), "w"))
for X in ("US", "GB", "CA", "CN", "JP", "HK", "TW", "KR", "IN", "CH", "BE", "MA", "NG", "DE", "JE", "KY", "IM"):
    print(X, {k: [(a, round(b, 2)) for a, b in m] for k, m in loc.get(X, {}).items()})
