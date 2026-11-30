"""Station 0/2 builder: per-bank customer-account activity tables and account formats.

For every bank b we store, per (bank, account) unit seen in normal rows of the 10M data, only
  (ordering-row count, beneficiary-row count, ordering type, beneficiary type)
-- an anonymous activity multiset, no account identifiers. The generator later draws its 1M rows from
these "slots" without replacement (exact 1-in-10 thinning), and gives each unit a fresh synthetic id.
Beneficiary-only units with count 1..3 and no other info are stored as per-bank histograms.

Account formats: per country IBAN usage; per bank the non-IBAN shape (digits->9, letters->A).
Writes build_ref/work/parties.npz."""
import os
import time
from collections import Counter

import numpy as np
import polars as pl

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PQ = os.path.join(ROOT, "data", "payments.parquet")
WORK = os.path.join(os.path.dirname(__file__), "work")
R = np.load(os.path.join(WORK, "routes.npz"), allow_pickle=True)
banks = R["banks"].tolist()
NB = len(banks)
bmap = pl.DataFrame({"b": banks, "idx": np.arange(NB, dtype=np.int32)})
t0 = time.time()

df = pl.scan_parquet(PQ).filter(pl.col("ANOMALY_TYPE").is_null()).select(
    "ORDERING_BIC8", "BENEFICIARY_BIC8", "ORDERING_ACCOUNT", "BENEFICIARY_ACCOUNT",
    (pl.col("ORDERING_TYPE") == "B").cast(pl.Int8).alias("ot"),
    (pl.col("BENEFICIARY_TYPE") == "B").cast(pl.Int8).alias("bt")).collect()
o = df.group_by(["ORDERING_BIC8", "ORDERING_ACCOUNT"]).agg(pl.len().alias("no"), pl.col("ot").first().alias("ot")).rename(
    {"ORDERING_BIC8": "bank", "ORDERING_ACCOUNT": "acct"})
b = df.group_by(["BENEFICIARY_BIC8", "BENEFICIARY_ACCOUNT"]).agg(pl.len().alias("nb"), pl.col("bt").first().alias("bt")).rename(
    {"BENEFICIARY_BIC8": "bank", "BENEFICIARY_ACCOUNT": "acct"})
u = o.join(b, on=["bank", "acct"], how="full", coalesce=True).fill_null(0)
u = u.with_columns(pl.col("no").cast(pl.Int64), pl.col("nb").cast(pl.Int64))
u = u.join(bmap.rename({"b": "bank"}), on="bank", how="left")
print(f"units {u.height:,}: ordering-only {(u['nb']==0).sum():,}, beneficiary-only {(u['no']==0).sum():,}, both {((u['no']>0)&(u['nb']>0)).sum():,}  ({time.time()-t0:.0f}s)")
# explicit units: any with no>0, or nb>3 ; compact: beneficiary-only with nb in 1..3 -> histogram per bank & bt
compact = u.filter((pl.col("no") == 0) & (pl.col("nb") <= 3))
explicit = u.filter(~((pl.col("no") == 0) & (pl.col("nb") <= 3))).sort(["idx", "no", "nb", "ot", "bt"])
hist = np.zeros((NB, 3, 2), np.int32)  # [bank, nb-1, bt]
ci = compact.select("idx", (pl.col("nb") - 1).alias("k"), "bt").to_numpy()
np.add.at(hist, (ci[:, 0], ci[:, 1], ci[:, 2]), 1)
print(f"explicit units {explicit.height:,}; compact histogram units {compact.height:,}")
ex_idx = explicit["idx"].to_numpy().astype(np.int32)
ex_ptr = np.zeros(NB + 1, np.int64); np.add.at(ex_ptr, ex_idx + 1, 1); ex_ptr = np.cumsum(ex_ptr)
ex_no = explicit["no"].to_numpy().astype(np.int32)
ex_nb = explicit["nb"].to_numpy().astype(np.int32)
ex_ot = explicit["ot"].to_numpy().astype(np.int8)
ex_bt = explicit["bt"].to_numpy().astype(np.int8)

# ---- account formats ----
def shape(s: str) -> str:
    out = []
    for ch in s:
        out.append("9" if ch.isdigit() else ("A" if ch.isalpha() else ch))
    return "".join(out)


acc = pl.concat([u.select("bank", "acct")]).unique()
acc = acc.with_columns(pl.col("acct").str.strip_prefix("_FAKE_").alias("a"))
acc = acc.with_columns(pl.col("a").str.contains(r"^[A-Z]{2}[0-9]{2}").alias("ib"), pl.col("bank").str.slice(4, 2).alias("cc"))
# IBAN = CC(2)+check(2)+bank4+14 digits and CC == bank country
acc = acc.with_columns((pl.col("ib") & (pl.col("a").str.len_chars() == 22) & (pl.col("a").str.slice(0, 2) == pl.col("cc"))
                        & (pl.col("a").str.slice(4, 4) == pl.col("bank").str.slice(0, 4))).alias("iban"))
cc_iban = acc.group_by("cc").agg(pl.col("iban").mean().alias("r"), pl.len().alias("n")).sort("cc")
mixed = cc_iban.filter((pl.col("r") > 0) & (pl.col("r") < 1))
print(f"IBAN countries {int((cc_iban['r'] > 0.5).sum())} of {cc_iban.height}; mixed-format countries: {mixed.to_dicts()[:10]}")
non = acc.filter(~pl.col("iban")).with_columns(pl.col("a").map_elements(shape, return_dtype=pl.String).alias("shape"))
bs = non.group_by(["bank", "shape"]).len().sort(["bank", "len"], descending=[False, True])
nshape = bs.group_by("bank").agg(pl.len().alias("k"), pl.col("len").sum().alias("n"), pl.col("len").first().alias("top"))
print(f"non-IBAN banks {nshape.height}; banks with >1 shape {(nshape['k']>1).sum()}; rows covered by top shape {nshape['top'].sum()/nshape['n'].sum():.4f}")
top_shape = bs.group_by("bank", maintain_order=True).first()
shape_of = dict(zip(top_shape["bank"], top_shape["shape"]))
sec = bs.group_by("bank", maintain_order=True).agg(pl.col("shape").slice(1, 1).first().alias("s2"),
                                                   (pl.col("len").slice(1, 1).first() / pl.col("len").sum()).alias("p2"))
sec = sec.filter(pl.col("s2").is_not_null() & (pl.col("p2") >= 0.02))
shape2_of = dict(zip(sec["bank"], sec["s2"])); p2_of = dict(zip(sec["bank"], sec["p2"]))
print(f"banks with a 2nd shape >= 2 %: {len(shape2_of)}")
# letters in the masks: are they fixed per bank or varying? (store letter alphabet freq)
lett = Counter()
for a in non["a"].head(200000).to_list():
    for ch in a:
        if ch.isalpha():
            lett[ch] += 1
cc_list = R["ccs"].tolist()
iban_cc = np.array([float(cc_iban.filter(pl.col("cc") == c)["r"][0]) if c in cc_iban["cc"].to_list() else 0.0 for c in cc_list])
bank_shape = np.array([shape_of.get(bk, "") for bk in banks])
bank_shape2 = np.array([shape2_of.get(bk, "") for bk in banks])
bank_p2 = np.array([p2_of.get(bk, 0.0) for bk in banks], np.float32)
missing = [bk for bk in banks if iban_cc[cc_list.index(bk[4:6])] < 0.5 and not shape_of.get(bk)]
print(f"non-IBAN banks without an observed shape: {len(missing)}")
# bank letter templates: for each bank's dominant non-IBAN shape, the modal letter at each letter slot
# (masks carry bank-fixed letters such as currency codes, e.g. "...USD..."); "?" = slot varies (< 60 % modal)
ltpl = {}
tops = dict(zip(top_shape["bank"], top_shape["shape"]))
nn = non.filter(pl.col("bank").is_in(list(tops.keys()))).select("bank", "a", "shape")
for bk, grp in nn.group_by("bank"):
    bk = bk[0]
    sh = tops[bk]
    rows = [a_ for a_, s_ in zip(grp["a"].to_list(), grp["shape"].to_list()) if s_ == sh]
    pos = [i for i, ch in enumerate(sh) if ch == "A"]
    if not pos or not rows:
        continue
    t = []
    for i in pos:
        c = Counter(r[i] for r in rows)
        l, n = c.most_common(1)[0]
        t.append(l if n / len(rows) >= 0.6 else "?")
    ltpl[bk] = "".join(t)
bank_ltpl = np.array([ltpl.get(bk, "") for bk in banks])
print(f"letter templates for {len(ltpl)} banks; fully fixed letters in {sum('?' not in v for v in ltpl.values())}")
# customer-id (cid) histograms per (bank country, role): the original customer table is alphabetical by
# country, so cid magnitude carries country information and drives the account digit mix. IBAN: cid =
# last 14 digits; non-IBAN masks with > 6 digit slots: last 6 digits (pad digits are always 0).
cc_idx = {c: i for i, c in enumerate(R["ccs"].tolist())}
uu = u.with_columns(pl.col("acct").str.strip_prefix("_FAKE_").alias("s"), pl.col("bank").str.slice(4, 2).alias("cc"),
                    (pl.col("no") > 0).cast(pl.Int8).alias("is_o"))
uu = uu.with_columns(pl.col("s").str.replace_all("[^0-9]", "").alias("dg"))
uu = uu.with_columns(pl.when(pl.col("s").str.contains(r"^[A-Z]{2}[0-9]{2}") & (pl.col("s").str.len_chars() == 22))
                     .then(pl.col("s").str.slice(8).cast(pl.Int64, strict=False))
                     .when(pl.col("dg").str.len_chars() > 6).then(pl.col("dg").str.slice(-6).cast(pl.Int64, strict=False))
                     .otherwise(None).alias("cid")).filter(pl.col("cid").is_not_null() & (pl.col("cid") < 1_000_000))
cid_hist = np.zeros((len(cc_idx), 2, 100), np.int32)
ci = uu.select(pl.col("cc").replace_strict(cc_idx, default=-1), "is_o", (pl.col("cid") // 10_000)).to_numpy()
ci = ci[ci[:, 0] >= 0]
np.add.at(cid_hist, (ci[:, 0], 1 - ci[:, 1], ci[:, 2]), 1)
print(f"cid histograms from {len(ci):,} accounts")
np.savez_compressed(os.path.join(WORK, "parties.npz"), cid_hist=cid_hist, bank_ltpl=bank_ltpl, ex_ptr=ex_ptr, ex_no=ex_no, ex_nb=ex_nb, ex_ot=ex_ot, ex_bt=ex_bt,
                    hist=hist, iban_cc=iban_cc, bank_shape=bank_shape, bank_shape2=bank_shape2, bank_p2=bank_p2,
                    letters=np.array(list(lett.keys())), letter_n=np.array(list(lett.values())))
print(f"wrote parties.npz ({time.time()-t0:.0f}s)")
