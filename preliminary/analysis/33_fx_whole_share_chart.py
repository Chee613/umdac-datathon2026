"""Chart 34: proof of the hidden daily FX rate, against a chance baseline (slide 10, D4).

Input: out/33_round_amounts_in_own_currency.csv = Zixin's scripts/10_amount.py output
(results/amount/06_round_amounts_in_own_currency.csv): normal payments of 10-20,000 units in
their own currency; 'whole' = within the rounding tolerance after dividing the USD amount by that
currency's recovered rate for that UTC day; 'chance' = share expected by luck with the same tolerance.
No dataset needed. Run from analysis/:  python 33_fx_whole_share_chart.py
"""
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from _chartstyle import enlarge

BLUE, GRAY, INK, INK2, SURF, LINE = "#2a78d6", "#b9b8b2", "#0b0b0b", "#52514e", "#fcfcfb", "#dddcd5"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11, "axes.edgecolor": LINE, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF})

rows = list(csv.DictReader(open("out/33_round_amounts_in_own_currency.csv", encoding="utf-8-sig")))
usd = next(r for r in rows if r["cur"] == "USD")
others = sorted((r for r in rows if r["cur"] != "USD"), key=lambda r: -float(r["payments_tested"]))
cur = [r["cur"] for r in others]
whole = [float(r["pct_whole_in_own_currency"]) for r in others]
chance = [float(r["pct_expected_by_chance"]) for r in others]
usd_whole = float(usd["pct_whole_in_own_currency"])

f, ax = plt.subplots(figsize=(8.4, 4.9))
f.text(0.06, 0.955, "Divide by the recovered daily rate and ~40% of amounts are whole, as in USD",
       fontsize=14.5, fontweight="bold", color=INK, va="top")
f.text(0.06, 0.885, "Normal payments of 10–20,000 units: share whole in their own currency at that day's rate, vs the share\n"
       "expected by chance with the same tolerance. A wrong rate would leave only the chance share.", fontsize=10.5, color=INK2, va="top")
f.subplots_adjust(top=0.76, left=0.09, right=0.97, bottom=0.12)
x = range(len(cur)); w = 0.38
ax.bar([i - w / 2 for i in x], whole, width=w, color=BLUE, label="whole at the recovered daily rate")
ax.bar([i + w / 2 for i in x], chance, width=w, color=GRAY, label="expected by chance")
ax.axhline(usd_whole, color=INK, linestyle="--", linewidth=1.2, label=f"USD payments: {usd_whole:.2f}% whole dollars")
for i, v in enumerate(whole):
    ax.text(i - w / 2, v + 0.8, f"{v:.1f}", ha="center", fontsize=9, color=INK)
for i, v in enumerate(chance):
    ax.text(i + w / 2, v + 0.8, f"{v:.1f}", ha="center", fontsize=9, color=INK2)
ax.set_xticks(list(x)); ax.set_xticklabels(cur)
ax.set_ylim(0, 64); ax.set_ylabel("Share of payments (%)")
ax.grid(axis="y", color=LINE, linewidth=0.7); ax.set_axisbelow(True); ax.tick_params(length=0)
lead = dict(arrowstyle="-", color=INK2, linewidth=0.8, relpos=(0, 0.5))
ax.annotate("whole at the recovered daily rate", xy=(-w / 2, whole[0] + 4), xytext=(-w / 2 - 0.15, 59), fontsize=9.5, color=INK, ha="left", va="center", arrowprops=lead)
ax.annotate("expected by chance", xy=(w / 2, chance[0] + 3.5), xytext=(w / 2, 52.5), fontsize=9.5, color=INK2, ha="left", va="center", arrowprops=lead)
xr = len(cur) - 1 + w / 2 + 0.22
ax.annotate(f"USD payments: {usd_whole:.2f}% whole dollars", xy=(xr, usd_whole), xytext=(xr + 0.1, 59), fontsize=9.5, color=INK, ha="right", va="center", arrowprops={**lead, "relpos": (1, 0.5)})
ax.set_xlim(-0.6, xr + 0.15)
enlarge(f)
f.savefig("charts/34_fx_whole_share.png", dpi=170)
print("saved 34_fx_whole_share")
