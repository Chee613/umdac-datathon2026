"""Station 0: load the static world (reference tables shipped in ref/) into numpy arrays."""
import json
import os

import numpy as np


class World:
    def __init__(self, ref_dir: str):
        j = json.load(open(os.path.join(ref_dir, "world.json"), encoding="utf-8"))
        self.j = j
        b = np.load(os.path.join(ref_dir, "banks.npz"))
        self.NB = b["bic"].shape[0]
        self.bic = np.array([bytes(r).decode() for r in b["bic"]])
        self.bank_cc = b["cc"].astype(np.int64)
        self.tier = b["tier"].astype(np.float64)
        self.delay = b["delay"].astype(np.float64)
        self.mid_n = b["mid_n"].astype(np.int64)
        self.sw_o = b["sw_o"].astype(np.int64)
        self.sw_b = b["sw_b"].astype(np.int64)
        self.res_h1 = b["res_h1"].astype(np.int64)
        self.res_hl = b["res_hl"].astype(np.int64)
        self.cov_out = b["cov_out"].astype(np.float64)
        self.cov_in = b["cov_in"].astype(np.float64)
        self.bank_shape = b["shape"].astype(np.int64)
        self.bank_shape2 = b["shape2"].astype(np.int64)
        self.bank_p2 = b["p2"].astype(np.float64) / 1000.0
        self.bank_ltpl = [str(x) for x in b["ltpl"]] if "ltpl" in b.files else [""] * self.NB

        c = np.load(os.path.join(ref_dir, "corridors.npz"))
        deg = c["deg"].astype(np.int64)
        self.ep_indptr = np.concatenate([[0], np.cumsum(deg)])
        d_hl = c["d_hl"].astype(np.int64)
        cs = np.cumsum(d_hl)
        nz = deg > 0
        starts = self.ep_indptr[:-1][nz]
        base = cs[starts] - d_hl[starts]
        self.ep_hl = cs - np.repeat(base, deg[nz])
        self.ep_h1 = np.repeat(np.arange(self.NB), deg)
        self.ep_n = c["n"].astype(np.int64)
        self.ep_cov = np.unpackbits(c["cov"])[: len(self.ep_n)].astype(bool)
        self.ep_key = self.ep_h1 * self.NB + self.ep_hl          # sorted (CSR order)
        self.link_key = c["link_key"].astype(np.int64)
        self.link_delay = c["link_delay"].astype(np.float64)

        p = np.load(os.path.join(ref_dir, "parties.npz"))
        pdeg = p["deg"].astype(np.int64)
        self.u_ptr = np.concatenate([[0], np.cumsum(pdeg)])
        self.u_no = p["no"].astype(np.int64)
        self.u_nb = p["nb"].astype(np.int64)
        nU = len(self.u_no)
        self.u_ot = np.unpackbits(p["ot"])[:nU].astype(np.int8)
        self.u_bt = np.unpackbits(p["bt"])[:nU].astype(np.int8)
        self.hist = p["hist"].astype(np.int64)
        self.cid_hist = p["cid_hist"].astype(np.float64) if "cid_hist" in p.files else None
        self.n_units = nU

        self.countries = j["countries"]
        self.NC = len(self.countries)
        self.tz = np.array(j["tz_offset_h"], np.float64)
        self.home = np.array(j["home_ccy"], np.int64)
        self.iban = np.array(j["iban"], bool)
        self.currencies = j["currencies"]
        self.NK = len(self.currencies)
        self.eur = self.currencies.index("EUR")
        self.usd = self.currencies.index("USD")
        self.shapes = [""] + j["shapes"]
        self.alpha = np.array(j["alpha"], np.float64)

        cu = np.load(os.path.join(ref_dir, "currency.npz"))
        W = np.zeros((self.NC, self.NK), np.float64)
        W[cu["r"].astype(np.int64), cu["c"].astype(np.int64)] = cu["v"]
        # countries never seen as hops[1] (no fitted weights): home currency only
        for i in range(self.NC):
            if W[i].sum() <= 0:
                W[i, self.home[i]] = 1.0
        self.W = W
        f = np.load(os.path.join(ref_dir, "fx.npz"))
        self.fx_lr = f["lr"].astype(np.float64)
        self.fx_day0 = int(f["day0"])
