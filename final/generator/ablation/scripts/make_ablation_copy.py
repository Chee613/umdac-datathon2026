"""Copy the locked generator into a scratch folder and add ABLATE=<rule> switches.

With ABLATE unset, every patch is a no-op, so the copy behaves like the locked generator.
Principle for each switch: remove the rule but keep the same overall average/marginal
where possible ("same column totals, no rule").
"""
import os
import shutil
import sys

SRC = r"C:\Users\Chee\Documents\umdac-datathon2026\final\generator\submission"
DST = sys.argv[1]

if os.path.exists(DST):
    shutil.rmtree(DST)
shutil.copytree(SRC, DST, ignore=shutil.ignore_patterns("output.csv", "__pycache__"))

HDR = 'import os as _os\nABL = set(x for x in _os.environ.get("ABLATE", "").split(",") if x)\n'


def patch(rel, edits):
    p = os.path.join(DST, rel)
    s = open(p, encoding="utf-8").read()
    for old, new in edits:
        c = s.count(old)
        assert c == 1, f"{rel}: expected 1 match, got {c}: {old[:70]!r}"
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8").write(s)


patch("gen/parties_route.py", [
    ("from .world import World\n", "from .world import World\n" + HDR),
    # Which bank pays which: break the sender->receiver pairing, keep both banks' totals
    ("            hl[rids] = drawn\n\n    return h1, hl\n",
     "            hl[rids] = drawn\n\n    if 'route_graph' in ABL:\n        hl = rng.permutation(hl).astype(np.int32)\n    return h1, hl\n"),
    # Who pays: spread each bank's rows evenly over its accounts (same account count, no big customers)
    ("        local_ids, k = _assign_bank_cell_accounts(rng, cnt, u_tgt, f1_tgt, mx_tgt, sig, ot2_tgt, ot3_tgt)\n",
     "        local_ids, k = _assign_bank_cell_accounts(rng, cnt, u_tgt, f1_tgt, mx_tgt, sig, ot2_tgt, ot3_tgt)\n"
     "        if 'who_pays' in ABL:\n            local_ids = rng.integers(0, k, size=cnt)\n"),
    ("        local_ids, k = _assign_bank_cell_accounts(rng, cnt, u_tgt, f1_tgt, mx_tgt, sig, t2_tgt, t3_tgt)\n",
     "        local_ids, k = _assign_bank_cell_accounts(rng, cnt, u_tgt, f1_tgt, mx_tgt, sig, t2_tgt, t3_tgt)\n"
     "        if 'who_pays' in ABL:\n            local_ids = rng.integers(0, k, size=cnt)\n"),
    # Mirror address: naive assumption = receiver lives in the bank's own country
    ("        addr_ccs = rng.choice(world.n_cc, size=k, p=mir_p)\n",
     "        addr_ccs = rng.choice(world.n_cc, size=k, p=mir_p)\n"
     "        if 'mirror' in ABL:\n            addr_ccs = np.full(k, ci)\n"),
    # Swaps + '...' masking off
    ("    p_mask_ext = float(rc[\"mask_extension_prob\"])\n",
     "    p_mask_ext = float(rc[\"mask_extension_prob\"])\n"
     "    if 'swaps_mask' in ABL:\n        p_start_sw = p_end_sw = p_mask = 0.0\n"),
    # 1/e hop rule off: same average number of extra stops, Poisson shape instead of geometric
    ("    extra_hops = rng.geometric(1.0 - p_ext, size=n) - 1\n",
     "    extra_hops = rng.geometric(1.0 - p_ext, size=n) - 1\n"
     "    if 'hops' in ABL:\n        extra_hops = rng.poisson(p_ext / (1.0 - p_ext), size=n)\n"),
    # Covered decided by bank pair: off = same Covered rate, random pairs
    ("    pair_is_cov = world.lookup_tx_covered(h1, hl)\n",
     "    pair_is_cov = world.lookup_tx_covered(h1, hl)\n"
     "    if 'covered' in ABL:\n        pair_is_cov = rng.permutation(pair_is_cov)\n"),
    # Duration from bank speeds + link delays: off = same durations, shuffled across rows
    ("    total_duration = np.maximum(2, np.floor(dur_sum + noise_s)).astype(np.int64)\n",
     "    total_duration = np.maximum(2, np.floor(dur_sum + noise_s)).astype(np.int64)\n"
     "    if 'duration' in ABL:\n        total_duration = rng.permutation(total_duration)\n"),
])

patch("gen/time_currency_amount.py", [
    ("from .world import World\n", "from .world import World\n" + HDR),
    # Office-hours calendar off: uniform week, weekday and hour (time-zone shift kept)
    ("    intra_sec = rng.integers(0, 3600, size=n, dtype=np.int64)\n",
     "    if 'time' in ABL:\n        week_idx = rng.integers(0, 13, size=n)\n        dow_idx = rng.integers(0, 7, size=n)\n"
     "        local_hr = rng.integers(0, 24, size=n).astype(np.int64)\n"
     "    intra_sec = rng.integers(0, 3600, size=n, dtype=np.int64)\n"),
    # Route decides currency: off = same currency totals, shuffled across rows
    ("                pay_ccy[rids] = picks.astype(np.int32)\n\n    return pay_ccy\n",
     "                pay_ccy[rids] = picks.astype(np.int32)\n\n"
     "    if 'currency' in ABL:\n        pay_ccy = rng.permutation(pay_ccy)\n    return pay_ccy\n"),
    # Amount drivers (country, bank tier, B/C): off = same amounts, shuffled across rows
    ("    fx_tx = world.fx_rates[pay_ccy, utc_day_idx]\n",
     "    if 'amount' in ABL:\n        ln_usd_raw = rng.permutation(ln_usd_raw)\n"
     "    if 'fx' in ABL:\n        world.fx_rates = np.repeat(world.fx_rates.mean(axis=1, keepdims=True), world.fx_rates.shape[1], axis=1)\n"
     "    fx_tx = world.fx_rates[pay_ccy, utc_day_idx]\n"),
    # Fraud off
    ("    n_rec = int(round(anom_cfg[\"CUSTOMER_RECALL\"][\"rows\"] * scale))\n",
     "    n_rec = int(round(anom_cfg[\"CUSTOMER_RECALL\"][\"rows\"] * scale))\n"
     "    if 'fraud' in ABL:\n        n_rom = n_ff = n_ceo = n_dup = n_ar = n_rec = 0\n"),
    # Human-style rounding off: every amount kept at 2 decimals
    ("skip_mask=(anom_code == 1))\n",
     "skip_mask=(np.ones(n, dtype=bool) if 'rounding' in ABL else (anom_code == 1)))\n"),
])

patch("main.py", [
    ("SEED = 20260401\n", "SEED = int(os.environ.get('SEED_OVERRIDE', '20260401'))\n"),
])
print("ablation copy ready:", DST)
