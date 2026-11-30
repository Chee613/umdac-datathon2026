"""Station 6 text engine: MT103-style DETAILS and slot-by-slot TOKENS built from the same pieces.

* Identity per customer unit: name and address pieces drawn from Faker pools of the address country's
  locale mixture (per component), transliterated like the original (anyascii, CJK one syllable + space).
  Ordering: country = bank country, text rendered ONCE per ordering account (account-fixed).
  Beneficiary: country = mirror country ~ P(X | bank country, type), fixed per account; re-rendered per
  payment (style, components, order, noise change; identity stays).
* Renderer: style (BIC-only bare / account+BIC / structured 1/2/3 / free with or without account line),
  name skeleton per (role, type), address skeleton per country, noise line, continuous 35-char wrap of
  body + newline + noise with <line_break:35k> markers on mid-word breaks.
Faker is never called per row: pools are built once per locale with a fixed seed."""
import bisect
import json
import os
import random
import re

import numpy as np
from anyascii import anyascii

ABL = set(x for x in os.environ.get("MYGEN_ABLATE", "").split(",") if x)

TAG = re.compile(r"<([a-z_]+)(?::([^>]*))?>")
_TAGS = ["chr", "street", "business", "city", "country_code", "line_break", "iban", "post_code", "other_words",
         "country_name", "company_keyword", "last_name", "first_name", "finance_word", "separator", "numerical",
         "stop_word", "other_word", "truncation"]
LET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
POOL_N = 1500


# The original text was transliterated unidecode-style (data: KOLOMIIA from Kolomyia in Cyrillic, NADIYI,
# SHRY@ for Arabic ta marbuta). Where anyascii differs, override (unidecode is not an allowed library).
_TRANS = {chr(0x439): "i", chr(0x419): "I", chr(0x44E): "iu", chr(0x42E): "Iu", chr(0x44F): "ia", chr(0x42F): "Ia",
          chr(0x457): "yi", chr(0x407): "Yi", chr(0x451): "io", chr(0x401): "Io", chr(0x44A): '"', chr(0x42A): '"',
          chr(0x629): "@"}


def translit(s: str) -> str:
    out = []
    for ch in s:
        o = ord(ch)
        if 0x3400 <= o <= 0x9FFF or 0xF900 <= o <= 0xFAFF:
            out.append(anyascii(ch).capitalize() + " ")
        elif ch in _TRANS and "anyascii_only" not in ABL:
            out.append(_TRANS[ch])
        else:
            out.append(anyascii(ch))
    return "".join(out).upper()


def _is_cjk(ch: str) -> bool:
    o = ord(ch)
    return 0x3400 <= o <= 0x9FFF or 0xF900 <= o <= 0xFAFF


def _mask(s: str) -> str:
    return "".join("9" if c.isdigit() else ("A" if c.isalpha() else c) for c in s)


def _fill_mask(mask: str, rng) -> str:
    out = []
    for c in mask:
        if c == "9":
            out.append(str(rng.integers(0, 10)))
        elif c == "A":
            out.append(LET[rng.integers(0, 26)])
        else:
            out.append(c)
    return "".join(out)


class _R(random.Random):
    """Python Mersenne-Twister with a numpy-like integers(lo, hi); seeded with an int, so it does not
    depend on PYTHONHASHSEED. Far cheaper than numpy Generators for scalar draws."""
    def integers(self, lo, hi):
        return self.randrange(lo, hi)


def _seed(*parts):
    s = 1469598103934665603
    for p in parts:
        s = ((s ^ (int(p) & 0xFFFFFFFFFFFF)) * 1099511628211) & 0xFFFFFFFFFFFFFFFF
    return s


class _Pick:
    """Weighted sampler over a list of (item, weight)."""
    def __init__(self, items, weights):
        self.items = list(items)
        w = np.asarray(weights, np.float64)
        self.cdf = np.cumsum(w / w.sum()).tolist()
        self.n = len(self.items) - 1

    def __call__(self, rng):
        return self.items[min(bisect.bisect_left(self.cdf, rng.random()), self.n)]


def _sanitize_faker(f):
    """Make provider word lists order-deterministic (some are built from sets at import time, so their
    order depends on PYTHONHASHSEED). Sorting a uniformly-sampled list does not change its distribution."""
    for prov in f.providers:
        for name in dir(type(prov)):
            if name.startswith("_"):
                continue
            try:
                val = getattr(prov, name)
            except Exception:
                continue
            if isinstance(val, (list, tuple)) and len(val) > 1 and all(isinstance(x, str) for x in val):
                try:
                    setattr(prov, name, sorted(val))
                except Exception:
                    pass


class Pools:
    def __init__(self, seed):
        self.seed = seed
        self.cache = {}

    def get(self, locale, comp):
        key = (locale, comp)
        if key not in self.cache:
            from faker import Faker
            f = Faker(locale)
            _sanitize_faker(f)
            f.seed_instance(self.seed + sum(map(ord, locale)) * 31 + sum(map(ord, comp)))
            fn = {"first_name": f.first_name, "last_name": f.last_name, "city": f.city, "street": f.street_name,
                  "company": f.company, "postcode": f.postcode}[comp]
            vals = []
            for _ in range(POOL_N * (3 if comp in ("company", "last_name") else 1)):
                try:
                    raw = fn()
                    v = translit(raw).lstrip()
                    if not (raw and _is_cjk(raw[-1])):
                        v = v.rstrip()
                    vals.append(v)
                except Exception:
                    vals.append("")
            vals = [v for v in vals if v] or ["X"]
            self.cache[key] = vals
        return self.cache[key]


class TextEngine:
    def __init__(self, W, T, o_body, o_ib, b_body, b_ib, ref_dir, seed):
        self.W, self.T = W, T
        self.o_body, self.o_ib, self.b_body, self.b_ib = o_body, o_ib, b_body, b_ib
        G = json.load(open(os.path.join(ref_dir, "text_grammar.json"), encoding="utf-8"))
        self.G = G
        self.seed = seed
        self.pools = Pools(seed)
        self.style = {r: _Pick(list(G["style"][r].keys()), list(G["style"][r].values())) for r in ("O", "B")}
        self.name_sk = {k: _Pick([s for s, _ in v], [n for _, n in v]) for k, v in G["name_sk"].items()}
        self.addr_glob = _Pick([s for s, _ in G["addr_sk"]["__ALL__"]], [n for _, n in G["addr_sk"]["__ALL__"]])
        self.addr_sk = {k: _Pick([s for s, _ in v], [n for _, n in v]) for k, v in G["addr_sk"].items()
                        if k != "__ALL__" and sum(n for _, n in v) >= 30}
        allsk = dict((s, n) for s, n in G["addr_sk"]["__ALL__"])
        self.p_addr_empty = allsk.get("", 0) / sum(allsk.values())
        self.s123 = {k: _Pick([s for s, _ in v], [n for _, n in v]) for k, v in G["s123_sk"].items()}
        self.noise = {r: _Pick([s for s, _ in v], [n for _, n in v]) for r, v in G["noise_sk"].items()}
        self.noise_on = {r: G["noise_on"][r].get("yes", 0) / sum(G["noise_on"][r].values()) for r in ("O", "B")}
        ds = G["dslash"]
        self.p_dslash = {r: ds[r].get("sep", 0) / sum(ds[r].values()) for r in ("O", "B")}
        bm = G["bic_mask"]
        self.p_ow8 = {k: v.get("ow8", 0) / sum(v.values()) for k, v in bm.items()}
        self.fw = _Pick(list(G["fw"].keys()), list(G["fw"].values()))
        self.sw = _Pick(list(G["sw"].keys()), list(G["sw"].values()))
        self.lens = {k: _Pick([int(a) for a in v.keys()], list(v.values())) for k, v in G["len"].items()}
        self.chr_long = _Pick([s for s, _ in G["chr_long"]], [n for _, n in G["chr_long"]])
        self.noise_chr = _Pick([s for s, _ in G["noise_chr"]], [n for _, n in G["noise_chr"]])
        self.house_glob = _Pick([s for s, _ in G["house_chr"]], [n for _, n in G["house_chr"]])
        self.cname = G["country_name"]
        self.loc = G["locale"]
        self.mirror = {}
        for k, v in G["mirror"].items():
            self.mirror[k] = _Pick(list(v.keys()), list(v.values()))
        self.house_by_x = {}
        self._biz = {}
        self._skc = {}
        # keyword vocabulary was harvested from unwrapped single-line bodies, which under-represents long
        # keywords; reweight by token-level length PMF / vocabulary length PMF (both global, B role)
        vl, tl = {}, {}
        for k, n in G["kw_vocab"]["__ALL__"].items():
            vl[len(k)] = vl.get(len(k), 0) + n
        for k, n in G["len"]["B_company_keyword"].items():
            tl[int(k)] = tl.get(int(k), 0) + n
        sv, st_ = sum(vl.values()), sum(tl.values())
        corr = {L: (tl.get(L, 0) / st_) / (vl[L] / sv) for L in vl}
        self.kw = {X: _Pick(list(v.keys()), [n * corr.get(len(k), 1.0) + 1e-9 for k, n in v.items()])
                   for X, v in G["kw_vocab"].items()}
        self._o_cache = {}
        self._ident = {}

    # ------------------------------------------------------------ identities
    def _locale_for(self, X, comp):
        if "no_locale_fix" in ABL:   # naive: locale named after the country if Faker has one, else en_US
            from faker.config import AVAILABLE_LOCALES
            own = [l for l in AVAILABLE_LOCALES if l.endswith("_" + X)]
            return [(own[0] if own else "en_US", 1.0)]
        L = self.loc.get(X, {})
        m = L.get(comp) or L.get("street") or L.get("city") or L.get("last_name") or L.get("first_name")
        if not m:
            return [("en_US", 1.0)]
        return [(a, b) for a, b in m]

    def _draw(self, X, comp, rng):
        src = {"company": "last_name", "postcode": "street"}.get(comp, comp)
        mix = self._locale_for(X, src)
        if len(mix) == 1:
            loc = mix[0][0]
        else:
            tot = sum(b for _, b in mix); u = rng.random() * tot; acc = 0.0; loc = mix[-1][0]
            for a, b in mix:
                acc += b
                if u < acc:
                    loc = a; break
        try:
            pool = self.pools.get(loc, comp)
        except Exception:
            pool = self.pools.get("en_US", comp)
        return pool[int(rng.integers(0, len(pool)))]

    def _house(self, X, rng):
        if X not in self.house_by_x:
            sk = self.G["addr_sk"].get(X)
            c = {}
            if sk:
                for s, n in sk:
                    for m in TAG.finditer(s):
                        if m.group(1) == "chr" and m.group(2) and "9" in m.group(2) and m.group(2) != "L":
                            c[m.group(2)] = c.get(m.group(2), 0) + n
            self.house_by_x[X] = _Pick(list(c.keys()), list(c.values())) if c else self.house_glob
        return _fill_mask(self.house_by_x[X](rng), rng)

    def _biz_by_len(self, X, L, rng):
        key = X
        if key not in self._biz:
            by = {}
            src = {"company": "last_name"}
            for comp in ("company", "last_name"):
                for loc, _w in self._locale_for(X, "last_name"):
                    for v in self.pools.get(loc, comp):
                        parts = v.split(" ")
                        if comp == "company" and len(parts) > 1 and parts[-1].replace(".", "").isalpha() and len(parts[-1]) <= 6:
                            v = " ".join(parts[:-1]).rstrip(",")
                        by.setdefault(len(v), []).append(v)
            self._biz[key] = by
        by = self._biz[key]
        for _ in range(8):           # redraw the target length if this country's pool lacks it
            Lx = L(rng)
            if Lx in by:
                c = by[Lx]
                break
        else:
            near = min(by.keys(), key=lambda k: abs(k - Lx))
            c = by[near]
        return c[int(rng.integers(0, len(c)))]

    def _ow_text(self, X, L, rng):
        words = []
        n = 0
        while n < L:
            w = self._draw(X, "last_name" if rng.random() < 0.5 else "street", rng)
            w = w.split(" ")[int(rng.integers(0, len(w.split(" "))))] or "A"
            words.append(w); n += len(w) + 1
        s = " ".join(words)[:L].rstrip(" ")
        while len(s) < L:
            s += LET[int(rng.integers(0, 26))]
        return s

    def identity(self, X, is_b, rng, role="B"):
        comp = kw = ""
        if is_b:
            comp = self._biz_by_len(X, self.lens.get(f"{role}_business_{X}") or self.lens[f"{role}_business"], rng)
            kv = self.kw.get(X) or self.kw["__ALL__"]
            kw = kv(rng)
        return {
            "X": X, "first": self._draw(X, "first_name", rng), "last": self._draw(X, "last_name", rng),
            "last2": self._draw(X, "last_name", rng), "first2": self._draw(X, "first_name", rng),
            "biz": comp, "kw": kw, "street": self._draw(X, "street", rng), "city": self._draw(X, "city", rng),
            "post": self._draw(X, "postcode", rng), "house": self._house(X, rng),
            "own": self._ow_text(X, self.lens[f"{role}_other_words_name"](rng), rng),
            "owa": self._ow_text(X, self.lens[f"{role}_other_words_addr"](rng), rng),
        }

    # ------------------------------------------------------------ pieces
    def _piece(self, tag, pay, idn, part, prev, nxt, rng, role):
        """Return (detail_text, token_text) for one generalized tag."""
        X = idn["X"]
        if tag == "first_name":
            t = idn["first"] if prev != "first_name_used" else idn["first2"]; return t, f"<first_name:{len(t)}>"
        if tag == "last_name":
            t = idn["last"] if prev != "last_name_used" else idn["last2"]; return t, f"<last_name:{len(t)}>"
        if tag == "business":
            t = idn["biz"] or idn["last"]; return t, f"<business:{len(t)}>"
        if tag == "company_keyword":
            t = idn["kw"] or "LTD"; return t, f"<company_keyword:{len(t)}>"
        if tag == "street":
            t = idn["street"]; return t, f"<street:{len(t)}>"
        if tag == "city":
            t = idn["city"]; return t, f"<city:{X}:{len(t)}>"
        if tag == "post_code":
            t = idn["post"]; return t, f"<post_code:{X}:{len(t)}>"
        if tag == "country_code":
            return X, f"<country_code:{X}>"
        if tag == "country_name":
            return self.cname.get(X, X), f"<country_name:{X}:en-gb>"
        if tag == "separator":
            return pay, f"<separator:{pay}>"
        if tag == "other_words":
            if pay == "2":
                t = idn["street"]; return t, "<other_words:2>"
            t = idn["own"] if part == "name" else idn["owa"]
            return t, f"<other_words:{len(t)}>"
        if tag == "chr":
            if pay == "L":
                t = _fill_mask(self.chr_long(rng), rng)
            elif part == "addr" and pay and "9" in pay:
                t = idn["house"]
            elif pay == "A" and part == "name":
                t = (idn["first"] or "A")[0]
            else:
                t = _fill_mask(pay or "A", rng)
            return t, f"<chr:{_mask(t)}>"
        if tag == "numerical":
            n = self.lens.get(f"{role}_numerical", self.lens.get("O_numerical"))(rng)
            t = "".join(str(rng.integers(0, 10)) for _ in range(n)); return t, f"<numerical:{n}>"
        if tag == "other_word":
            n = max(1, self.lens.get(f"{role}_other_word", self.lens.get("O_other_word"))(rng))
            t = "".join(LET[rng.integers(0, 26)] for _ in range(n)); return t, f"<other_word:{n}>"
        if tag == "finance_word":
            w = self.fw(rng); return w.upper(), f"<finance_word:{w}>"
        if tag == "stop_word":
            w = self.sw(rng); return w.upper(), f"<stop_word:{w}>"
        if tag == "iban":
            return "", ""
        return "", ""

    def _render_seq(self, sk, idn, part, rng, role):
        """Render a generalized skeleton string (tags + literal text) -> (detail, tokens)."""
        d, t = [], []
        ps = self._skc.get(sk)
        if ps is None:
            ms = list(TAG.finditer(sk))
            pos = 0
            ps = []
            for m in ms:
                ps.append((sk[pos:m.start()], m.group(1), m.group(2)))
                pos = m.end()
            ps = (ps, sk[pos:], [p[1] for p in ps])
            self._skc[sk] = ps
        items, tail, names = ps
        used_first = used_last = False
        for i, (lit, tag, pay) in enumerate(items):
            if lit:
                d.append(lit); t.append(lit)
            prev = names[i - 1] if i > 0 else None
            nxt = names[i + 1] if i + 1 < len(names) else None
            if tag == "first_name":
                prev = "first_name_used" if used_first else prev; used_first = True
            if tag == "last_name":
                prev = "last_name_used" if used_last else prev; used_last = True
            a, b = self._piece(tag, pay, idn, part, prev, nxt, rng, role)
            d.append(a); t.append(b)
        if tail:
            d.append(tail); t.append(tail)
        return "".join(d), "".join(t)

    @staticmethod
    def _wrap(s):
        """Continuous 35-char wrap of s (newlines count). Returns (wrapped, markers)."""
        out, marks = [], []
        k = 1
        start = 0
        while start + 35 < len(s):
            cut = start + 35
            a, b = s[start:cut], s[cut]
            mid = (not a.endswith(" ")) and b != " " and not a.endswith("\n") and b != "\n"
            if mid:
                marks.append(35 * k)
            out.append(a.rstrip(" ") if not a.endswith("\n") else a)
            start = cut + (1 if b == " " else 0)
            k += 1
        out.append(s[start:])
        txt = ""
        for i, piece in enumerate(out):
            if i == 0:
                txt = piece
            else:
                txt = txt + ("" if txt.endswith("\n") else "\n") + piece
        return txt, marks

    def render(self, role, is_b, X, bic, body, ib, idn, rng, style=None, parts=None):
        st = style or self.style[role](rng)
        dsl = rng.random() < self.p_dslash[role]
        acct_d = "/" + ("/" if dsl and not body.startswith("/") else "") + body
        acct_t = "/" + ("<separator:/>" if dsl and not body.startswith("/") else "") + (
            f"<iban:{len(body)}>" if ib else f"<chr:{_mask(body)}>")
        if st == "bic_bare":
            ow = rng.random() < self.p_ow8.get(role + "_bare", 0.0)
            return bic, ("<other_words:8>" if ow else f"<chr:{_mask(bic)}>")
        if st == "acct_bic":
            ow = rng.random() < self.p_ow8.get(role + "_acct", 0.0)
            return acct_d + "\n" + bic, acct_t + "\n" + ("<other_words:8>" if ow else f"<chr:{_mask(bic)}>")
        ty = "B" if is_b else "C"
        if st in ("s123", "s123_noacct"):
            sk = (self.s123.get(f"{role}_{ty}_{X}") or self.s123.get(f"{role}_{ty}") or self.s123.get(f"{role}_B"))(rng)
            dl, tl = [], []
            wrapped1 = False
            for li, line in enumerate(sk.split("\n")):
                part = "name" if line.startswith("1/") or (li == 0 and not line[:2] in ("2/", "3/")) else "addr"
                d, t = self._render_seq(line, idn, part, rng, role)
                if t.startswith("<other_words") and not d.startswith("1/") and li == 0 and "1/" not in line:
                    d = "1/" + d
                    t = f"<other_words:{len(d)}>"
                if len(d) > 35:
                    if line.startswith("2/") and wrapped1:
                        d = d[:35]; t = "<truncation:33>" + t
                    elif line.startswith("1/") and " " in d[3:35]:   # word-wrap, continuation re-prefixed
                        cut = d.rfind(" ", 0, 35)
                        d = d[:cut] + "\n1/" + d[cut + 1:]; t = "<line_break:33>" + t
                        wrapped1 = True
                    else:
                        d = d[:35] + "\n" + d[35:]; t = "<line_break:33>" + t
                        wrapped1 = wrapped1 or line.startswith("1/")
                dl.append(d); tl.append(t)
            D = "\n".join(dl); Tk = "\n".join(tl)
            if st == "s123":
                return acct_d + "\n" + D, acct_t + "\n" + Tk
            return D, Tk
        nsk = (self.name_sk.get(f"{role}_{ty}_{X}") or self.name_sk.get(f"{role}_{ty}"))(rng)
        if rng.random() < self.p_addr_empty:
            ask = ""
        else:
            asel = self.addr_sk.get(X, self.addr_glob)
            ask = asel(rng)
        nd, nt = self._render_seq(nsk, idn, "name", rng, role)
        ad, at = self._render_seq(ask, idn, "addr", rng, role)
        if nd and ad:
            bd, bt = nd + " " + ad, nt + " " + at
        else:
            bd, bt = nd + ad, nt + at
        nz_d = nz_t = nz = ""
        if rng.random() < self.noise_on[role]:
            nz = self.noise[role](rng)
            nz_d, nz_t = self._render_seq(nz, idn, "noise", rng, role)
        if parts is not None:
            parts.update(acct_d=acct_d, acct_t=acct_t, bd=bd, bt=bt, tpl=nz)
        return self.assemble_free(st, acct_d, acct_t, bd, bt, nz_d, nz_t)

    P_TEMPLATE = 0.75

    def _noise_from_template(self, tpl, idn, rng, role):
        """Account noise template: same token types, order shuffled, values (and chr masks) re-drawn;
        otherwise (1 - P_TEMPLATE) a fresh noise line."""
        if rng.random() >= self.P_TEMPLATE:   # fresh noise line at the base rate (keeps the global noise share)
            if rng.random() < self.noise_on[role]:
                return self._render_seq(self.noise[role](rng), idn, "noise", rng, role)
            return "", ""
        if not tpl:
            return "", ""
        toks = [m.group(0) for m in TAG.finditer(tpl)]
        rng.shuffle(toks)
        out = []
        for tk in toks:
            m = TAG.fullmatch(tk)
            if m and m.group(1) == "chr" and m.group(2) and m.group(2) != "L":
                tk = "<chr:" + "".join(("A" if rng.random() < 0.75 else "9") if c in "A9" else c
                                       for c in m.group(2)) + ">"
            out.append(tk)
        return self._render_seq(" ".join(out), idn, "noise", rng, role)

    def assemble_free(self, st, acct_d, acct_t, bd, bt, nz_d, nz_t):
        s = bd + ("\n" + nz_d if nz_d else "")
        wrapped, marks = self._wrap(s)
        tok = "".join(f"<line_break:{m}>" for m in marks) + bt + ("\n" + nz_t if nz_t else "")
        if st == "acct_free":
            return acct_d + "\n" + wrapped, acct_t + "\n" + tok
        return wrapped, tok

    # ------------------------------------------------------------ herding of heavy ordering accounts
    @staticmethod
    def _feats(d, tk):
        """Per-row text metrics (as in the brief: length, lines, words, digits, letters, spaces, punctuation,
        tags) plus per-tag counts and lengths -> list of hashable keys."""
        ks = []
        for nm, s in (("D", d), ("T", tk)):
            ks.append((nm, "len", len(s)))
            ks.append((nm, "lines", s.count(chr(10)) + 1))
            ks.append((nm, "words", len(s.split())))
            dg = sum(c.isdigit() for c in s); lt = sum(("A" <= c <= "Z") or ("a" <= c <= "z") for c in s)
            sp = s.count(" "); ws = sum(c.isspace() for c in s)
            ks.append((nm, "dig", dg)); ks.append((nm, "let", lt)); ks.append((nm, "sp", sp))
            ks.append((nm, "pun", len(s) - dg - lt - ws)); ks.append((nm, "tag", s.count("<")))
        cnt = {}
        for m in TAG.finditer(tk):
            tg, p = m.group(1), m.group(2)
            cnt[tg] = cnt.get(tg, 0) + 1
            if p is not None:
                ks.append(("L", tg, p.rsplit(":", 1)[-1] if tg in ("city", "post_code") else (p if p.isdigit() else len(p))))
        for tg in _TAGS:
            ks.append(("C", tg, cnt.get(tg, 0)))
        return ks

    def prepare_ordering(self, base_mult, heavy=15, cands=16):
        """Ordering accounts keep a fixed style and identity (structured 1/2/3 text is fully fixed); free
        styles are re-rendered per payment. Heavy accounts (>= `heavy` output rows) pick, among `cands`
        own-model candidates (style + identity + one rendering), the one minimising the running deviation
        from their OWN expected text metrics (self-consistent herding, no reference data)."""
        T, W = self.T, self.W
        keyarr = T["obic"].astype(np.int64) * (1 << 32) + T["o_uid"].astype(np.int64)
        uk, first, inv = np.unique(keyarr, return_index=True, return_inverse=True)
        wts = np.bincount(inv, weights=base_mult, minlength=len(uk))
        order = np.argsort(-wts, kind="stable")
        n_heavy = int((wts >= heavy).sum())

        def cand(i, salt):
            r = int(first[i]); bank = int(T["obic"][r]); uid = int(T["o_uid"][r])
            rng = _R(_seed(self.seed, 1, bank, uid, salt))
            X = W.countries[W.bank_cc[bank]]
            is_b = T["ot"][r] == 1
            idn = self.identity(X, is_b, rng, "O")
            st = self.style["O"](rng)
            parts = {}
            dt = self.render("O", is_b, X, W.bic[bank], self.o_body[r], self.o_ib[r], idn, rng, st, parts)
            return idn, st, dt, parts

        self._o_unit = {}
        def store(i, c):
            idn, st, dt, parts = c
            fixed = dt if (st.startswith("s123") or st in ("acct_bic", "bic_bare")) else None
            self._o_unit[int(uk[i])] = (idn, st, fixed, parts)

        for i in order[n_heavy:].tolist():
            store(i, cand(i, 0))
        D = {}
        for i in order[:n_heavy].tolist():
            w = float(wts[i])
            cs = [cand(i, c) for c in range(cands)]
            fs = [self._feats(*c[2]) + [("st", c[1]), ("tpl", c[3].get("tpl", "-"))] for c in cs]
            E = {}
            for ks in fs:
                for k in ks:
                    E[k] = E.get(k, 0.0) + 1.0 / cands
            best, bc = 0, None
            for ci, ks in enumerate(fs):
                x = {}
                for k in ks:
                    x[k] = x.get(k, 0.0) + 1.0
                cost = 0.0
                for k, e in E.items():
                    v = D.get(k, 0.0) + w * (x.get(k, 0.0) - e)
                    cost += v * v
                if bc is None or cost < bc:
                    best, bc = ci, cost
            x = {}
            for k in fs[best]:
                x[k] = x.get(k, 0.0) + 1.0
            for k, e in E.items():
                D[k] = D.get(k, 0.0) + w * (x.get(k, 0.0) - e)
            store(i, cs[best])
        self._o_key = keyarr

    def _new_b_identity(self, bank, uid, is_b, salt):
        W = self.W
        rng0 = _R(_seed(self.seed, 2, bank, uid, salt))
        cc = W.countries[W.bank_cc[bank]]
        pk = self.mirror.get(f"{cc}|{'B' if is_b else 'C'}") or self.mirror.get(f"{cc}|C") or self.mirror.get(f"{cc}|B")
        X = pk(rng0) if pk and "no_mirror" not in ABL else cc
        return self.identity(X, is_b, rng0, "B")

    @staticmethod
    def _id_feats(idn, is_b):
        ks = [("X", idn["X"])]
        for f in (("biz", "kw") if is_b else ("first", "last")):
            ks.append((f, len(idn[f])))
        for f in ("street", "city", "post", "own", "owa", "last2"):
            ks.append((f, len(idn[f])))
        ks.append(("house", _mask(idn["house"])))
        return ks

    def prepare_beneficiary(self, base_mult, heavy=15, cands=16):
        """Self-consistent herding of the fixed identities of heavy beneficiary accounts."""
        T = self.T
        keyarr = T["bbic"].astype(np.int64) * (1 << 32) + T["b_uid"].astype(np.int64)
        uk, first, inv = np.unique(keyarr, return_index=True, return_inverse=True)
        wts = np.bincount(inv, weights=base_mult, minlength=len(uk))
        idx = np.nonzero(wts >= heavy)[0]
        idx = idx[np.argsort(-wts[idx], kind="stable")]
        D = {}
        for i in idx.tolist():
            r = int(first[i]); bank = int(T["bbic"][r]); uid = int(T["b_uid"][r]); is_b = T["bt"][r] == 1
            w = float(wts[i])
            cs = [self._new_b_identity(bank, uid, is_b, 100 + c) for c in range(cands)]
            fs = [self._id_feats(c, is_b) for c in cs]
            E = {}
            for ks in fs:
                for k in ks:
                    E[k] = E.get(k, 0.0) + 1.0 / cands
            best, bc = 0, None
            for ci, ks in enumerate(fs):
                xs = set(ks)
                cost = 0.0
                for k, e in E.items():
                    v = D.get(k, 0.0) + w * ((1.0 if k in xs else 0.0) - e)
                    cost += v * v
                if bc is None or cost < bc:
                    best, bc = ci, cost
            xs = set(fs[best])
            for k, e in E.items():
                D[k] = D.get(k, 0.0) + w * ((1.0 if k in xs else 0.0) - e)
            self._ident[(bank, uid)] = cs[best]

    # ------------------------------------------------------------ batch API
    def ordering_text(self, rows):
        T, W = self.T, self.W
        od, ot = np.empty(len(rows), object), np.empty(len(rows), object)
        for i, r in enumerate(rows.tolist()):
            idn, st, fixed, parts = self._o_unit[int(self._o_key[r])]
            if "o_text_per_row" in ABL:   # naive: no account fixity at all (new identity + style per row)
                rng = _R(_seed(self.seed, 5, r)); bank = int(T["obic"][r])
                idn = self.identity(idn["X"], T["ot"][r] == 1, rng, "O"); st = self.style["O"](rng); fixed = None
            if fixed is not None:
                od[i], ot[i] = fixed
                continue
            bank = int(T["obic"][r])
            rng = _R(_seed(self.seed, 4, r))
            if parts and "o_text_per_row" not in ABL:   # fixed body, per-payment noise from the account template
                nz_d, nz_t = self._noise_from_template(parts["tpl"], idn, rng, "O")
                od[i], ot[i] = self.assemble_free(st, parts["acct_d"], parts["acct_t"], parts["bd"], parts["bt"], nz_d, nz_t)
            else:
                od[i], ot[i] = self.render("O", T["ot"][r] == 1, idn["X"], W.bic[bank], self.o_body[r], self.o_ib[r],
                                           idn, rng, st)
        return od, ot

    def beneficiary_text(self, rows):
        T, W = self.T, self.W
        bd, bt = np.empty(len(rows), object), np.empty(len(rows), object)
        for i, r in enumerate(rows.tolist()):
            uid = int(T["b_uid"][r]); bank = int(T["bbic"][r])
            key = (bank, uid)
            is_b = T["bt"][r] == 1
            idn = self._ident.get(key)
            if idn is None:
                idn = self._new_b_identity(bank, uid, is_b, 0)
                self._ident[key] = idn
            rng = _R(_seed(self.seed, 3, r))
            bd[i], bt[i] = self.render("B", is_b, idn["X"], W.bic[bank], self.b_body[r], self.b_ib[r], idn, rng)
        return bd, bt
