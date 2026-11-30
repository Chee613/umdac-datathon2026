"""Pack build_ref/work/* and analysis/out/* into the compact runtime tables in submission/ref/.
Prints the size of every file (size budget, decimal bytes)."""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MY = os.path.dirname(HERE)
WORK = os.path.join(HERE, "work")
AOUT = os.path.join(MY, "analysis", "out")
REF = os.path.join(MY, "submission", "ref")
os.makedirs(REF, exist_ok=True)
rng = np.random.default_rng(20261204)

R = np.load(os.path.join(WORK, "routes.npz"), allow_pickle=True)
P = np.load(os.path.join(WORK, "parties.npz"), allow_pickle=True)
D = np.load(os.path.join(WORK, "delays.npz"), allow_pickle=True)
clock = json.load(open(os.path.join(AOUT, "clock.json")))
amount = json.load(open(os.path.join(AOUT, "amount.json")))
cur = json.load(open(os.path.join(AOUT, "currency_fit.json")))
fx = np.load(os.path.join(AOUT, "fx.npz"), allow_pickle=True)
anom = json.load(open(os.path.join(AOUT, "anomalies.json")))
extra = json.load(open(os.path.join(WORK, "anomaly_params.json")))

banks = R["banks"].tolist(); NB = len(banks)
ccs = R["ccs"].tolist(); NC = len(ccs)
home = cur["home"]
curs = fx["names"].tolist()                 # FX currency order (USD last)
cidx = {c: i for i, c in enumerate(curs)}
for c in set(home.values()):
    assert c in cidx, c

# ---------------- banks ----------------
tier = np.array([1 if amount["tier"].get(b, -1) > 0.5 else (0 if b in amount["tier"] else int(rng.random() < 0.5))
                 for b in banks], np.int8)
alpha_med = float(np.median(list(amount["alpha"].values())))
alpha = np.array([amount["alpha"].get(c, alpha_med) for c in ccs], np.float32)
shapes = sorted((set(P["bank_shape"].tolist()) | set(P["bank_shape2"].tolist())) - {""})
sh_i = {s: i + 1 for i, s in enumerate(shapes)}          # 0 = IBAN / none
bank_shape = np.array([sh_i.get(s, 0) for s in P["bank_shape"].tolist()], np.uint16)
iban_cc = (P["iban_cc"] > 0.5)
# non-IBAN banks with no observed shape: borrow the most common shape of their country, else global
for i, b in enumerate(banks):
    if not iban_cc[ccs.index(b[4:6])] and bank_shape[i] == 0:
        same = [bank_shape[j] for j, bb in enumerate(banks) if bb[4:6] == b[4:6] and bank_shape[j] > 0]
        bank_shape[i] = max(set(same), key=same.count) if same else 1 + int(np.argmax([len(s) for s in shapes]) * 0)
np.savez_compressed(
    os.path.join(REF, "banks.npz"),
    bic=np.frombuffer("".join(banks).encode(), np.uint8).reshape(NB, 8),
    cc=R["bank_cc"].astype(np.int16), tier=tier, delay=np.round(D["delay"], 1).astype(np.float32),
    mid_n=R["mid_n"].astype(np.int32), sw_o=R["sw_o"].astype(np.int32), sw_b=R["sw_b"].astype(np.int32),
    res_h1=R["res_h1"].astype(np.int32), res_hl=R["res_hl"].astype(np.int32),
    cov_out=R["cov_out"].astype(np.float32), cov_in=R["cov_in"].astype(np.float32), shape=bank_shape,
    shape2=np.array([sh_i.get(s, 0) for s in P["bank_shape2"].tolist()], np.uint16),
    p2=np.round(P["bank_p2"] * 1000).astype(np.uint16), ltpl=P["bank_ltpl"])

# ---------------- corridors (CSR over h1) ----------------
ep_indptr = R["ep_indptr"]
ep_hl = R["ep_hl"]
deg = np.diff(ep_indptr)
h1_of = np.repeat(np.arange(NB), deg)
# delta-encode hl within each row for compression
d_hl = ep_hl.astype(np.int32).copy()
first = ep_indptr[:-1][deg > 0]
d_hl[1:] = np.diff(ep_hl.astype(np.int32))
d_hl[first] = ep_hl[first]
assert (d_hl >= 0).all()
lk = D["link_a"].astype(np.int64) * NB + D["link_b"].astype(np.int64)
o = np.argsort(lk)
np.savez_compressed(
    os.path.join(REF, "corridors.npz"),
    deg=deg.astype(np.uint16), d_hl=d_hl.astype(np.uint16), n=R["ep_n"].astype(np.uint16),
    cov=np.packbits(R["ep_cov"]), link_key=lk[o], link_delay=np.round(D["link"][o]).astype(np.uint16))

# ---------------- parties ----------------
np.savez_compressed(
    os.path.join(REF, "parties.npz"),
    deg=np.diff(P["ex_ptr"]).astype(np.uint16), no=P["ex_no"].astype(np.uint32), nb=P["ex_nb"].astype(np.uint32),
    ot=np.packbits(P["ex_ot"].astype(bool)), bt=np.packbits(P["ex_bt"].astype(bool)), hist=P["hist"].astype(np.int32),
    cid_hist=P["cid_hist"].astype(np.int32))

# ---------------- currency weights (sparse per country) ----------------
Wm = np.array(cur["W"])
fit_ccs = cur["ccs"]; fit_curs = cur["curs"]
rows, cols, vals = [], [], []
for i, c in enumerate(fit_ccs):
    nz = np.nonzero(Wm[i] > 0)[0]
    for j in nz:
        rows.append(ccs.index(c)); cols.append(cidx[fit_curs[j]]); vals.append(Wm[i, j])
np.savez_compressed(os.path.join(REF, "currency.npz"), r=np.array(rows, np.int16), c=np.array(cols, np.int16),
                    v=np.array(vals, np.float32))
# ---------------- FX ----------------
np.savez_compressed(os.path.join(REF, "fx.npz"), lr=np.log(fx["rates"]).astype(np.float64), day0=int(fx["day0"]))

# ---------------- world.json (scalars and small tables) ----------------
off = clock["offset_h"]
world = {
    "countries": ccs,
    "tz_offset_h": [off.get(c, 0.0) for c in ccs],
    "home_ccy": [cidx[home.get(c, "USD")] for c in ccs],
    "iban": [bool(x) for x in iban_cc],
    "currencies": curs,
    "shapes": shapes,
    "week_share": clock["week_share"],
    "weekday_share": clock["weekday_share"],
    "hour_curves": {k: v for k, v in clock["hour_curves"].items()},
    "p_start_swap": float(R["p_ss"]), "p_end_swap": float(R["p_es"]),
    "hidden_hist": R["hid"].tolist(), "k_hist": R["k_hist"].tolist(),
    "cov_rate_glob": float(R["cov_rate_glob"]), "resid_cov_scale": float(R["resid_cov_scale"]),
    "ccy_A": cur["A"], "ccy_E": cur["E"],
    "alpha": alpha.tolist(), "beta_tier": 1.0, "beta_bo": 2.0, "beta_bb": 2.0, "amount_sd": 2.0,
    # coarse-tier shares from the Poisson grid fit (analysis/a06_rounding.py, rule=nearest); integer share
    # set so total rounded = observed 38.6 % whole-dollar share of USD rows; unrounded 61.4 %
    "rounding": {"none": 0.614, "int": 0.215, "s3": 0.0091, "s2": 0.0237, "s1": 0.0467, "q4": 0.0196, "q2": 0.0718},
    "anomaly_counts_10m": {k: v["rows"] for k, v in anom.items() if k != "mule_pool"},
    "n_rows_10m": 10_000_000,
    "romance_block_hist": anom["ROMANCE_SCAM"]["block_size_hist"],
    "dup_block_hist": anom["DUPLICATE_PAYMENT"]["block_size_hist"],
    "anomaly": extra,
}
json.dump(world, open(os.path.join(REF, "world.json"), "w"), separators=(",", ":"))
tg = json.load(open(os.path.join(WORK, "text_grammar.json")))
json.dump(tg, open(os.path.join(REF, "text_grammar.json"), "w"), separators=(",", ":"))
tot = 0
for fn in sorted(os.listdir(REF)):
    sz = os.path.getsize(os.path.join(REF, fn)); tot += sz
    print(f"  ref/{fn:22s} {sz:>10,} B")
print(f"  ref TOTAL              {tot:>10,} B")
