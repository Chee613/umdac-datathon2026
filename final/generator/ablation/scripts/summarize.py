"""Rank rules by how much the local proxy score drops when each rule is switched off."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
REP = os.path.join(HERE, "reports")
OUT = r"C:\Users\Chee\Documents\umdac-datathon2026\final\generator\ablation"
os.makedirs(OUT, exist_ok=True)

LABELS = {
    "route_graph": ("Which bank pays which bank", "Receiver bank shuffled across rows"),
    "who_pays": ("A few big customers send most payments", "Each bank's rows spread evenly over its accounts"),
    "currency": ("The route decides the currency", "Currencies shuffled across rows"),
    "amount": ("Amount depends on country, bank tier, business/consumer", "Amounts shuffled across rows"),
    "time": ("Office-hours calendar", "Uniform week, weekday and hour"),
    "hops": ("1/e rule for number of stops", "Same average stops, Poisson shape"),
    "swaps_mask": ("5% swapped endpoints and hidden '...' links", "No swaps, no hidden links"),
    "covered": ("Covered decided by the bank pair", "Same Covered rate, random pairs"),
    "duration": ("Duration = bank speeds + link delays", "Durations shuffled across rows"),
    "mirror": ("Receiver address from the mirror customer table", "Address in the bank's own country"),
    "rounding": ("Human-style rounding", "All amounts left at 2 decimals"),
    "fx": ("Daily exchange-rate walk", "Each currency's average rate every day"),
    "fraud": ("6 fraud types", "No fraud rows"),
    "text": ("Text tied to its account, bank and country", "Text pairs shuffled across rows"),
}
PILLARS = [("dist_jsd_mean", "dist"), ("text_jsd_mean", "text"), ("theils_u_20x20_mae", "theil"), ("graph_dist_mean", "graph")]


def load(name):
    p = os.path.join(REP, f"{name}.json")
    return json.load(open(p)) if os.path.exists(p) else None


base = load("abl_baseline")
seed = load("abl_seed")
assert base, "baseline report missing"
b = base["composite_score_100"]
noise = abs(b - seed["composite_score_100"]) if seed else None

rows = []
for key, (label, how) in LABELS.items():
    r = load(f"abl_{key}")
    if not r:
        rows.append((key, label, how, None, None))
        continue
    pill = {short: r["pillars"][k] - base["pillars"][k] for k, short in PILLARS}
    rows.append((key, label, how, b - r["composite_score_100"], pill))

done = sorted([x for x in rows if x[3] is not None], key=lambda x: -x[3])
missing = [x for x in rows if x[3] is None]

# ---- Markdown table ----
md = ["# Rule ablation ranking (local proxy scorer)", "",
      f"- Baseline (all rules on): **{b:.2f} / 100**",
      f"- Seed noise (same code, different random seed): **{noise:.2f}** points" if noise is not None else "- Seed noise: not measured",
      "- Drop = baseline score minus score with that one rule switched off. Bigger drop = more important rule.",
      "- Scores come from our own local scorer, not the official leaderboard.", "",
      "| Rank | Rule | How it was switched off | Score drop | Δ dist JSD | Δ text JSD | Δ Theil's U MAE | Δ graph |",
      "|---:|---|---|---:|---:|---:|---:|---:|"]
for i, (key, label, how, drop, p) in enumerate(done, 1):
    md.append(f"| {i} | {label} | {how} | **{drop:.2f}** | {p['dist']:+.4f} | {p['text']:+.4f} | {p['theil']:+.5f} | {p['graph']:+.4f} |")
for key, label, how, _, _ in missing:
    md.append(f"| – | {label} | {how} | *not run / failed* | | | | |")
open(os.path.join(OUT, "ablation_ranking.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
json.dump({"baseline": b, "seed_noise": noise,
           "rows": [{"rule": k, "label": l, "how": h, "drop": d, "pillar_delta": p} for k, l, h, d, p in done]},
          open(os.path.join(OUT, "ablation_ranking.json"), "w"), indent=2)

# ---- Chart: ranked horizontal bars, one series ----
SURF, INK, INK2, BLUE, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#2a78d6", "#e4e3df"
labels = [x[1] for x in done][::-1]
vals = [x[3] for x in done][::-1]
fig, ax = plt.subplots(figsize=(11, 0.48 * len(done) + 1.6), dpi=200)
fig.patch.set_facecolor(SURF); ax.set_facecolor(SURF)
if noise is not None:
    ax.axvspan(0, noise, color=GRID, zorder=0, lw=0)
    ax.text(noise, len(done) - 0.35, f"  seed noise ±{noise:.2f}", color=INK2, fontsize=8, va="bottom")
bars = ax.barh(range(len(vals)), vals, height=0.62, color=BLUE, zorder=2)
for i, v in enumerate(vals):
    ax.text(max(v, 0) + max(vals) * 0.01, i, f"{v:.2f}", va="center", fontsize=9, color=INK)
ax.set_yticks(range(len(labels)), labels, fontsize=10, color=INK)
ax.set_xlabel("Score drop when the rule is switched off (points out of 100)", color=INK2, fontsize=9)
ax.set_title(f"Which rules matter most? (baseline {b:.2f}/100, local proxy scorer)", loc="left", color=INK, fontsize=12, pad=12)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(GRID)
ax.tick_params(axis="x", colors=INK2, labelsize=8); ax.tick_params(axis="y", length=0)
ax.grid(axis="x", color=GRID, lw=0.6, zorder=1); ax.set_axisbelow(True)
ax.set_xlim(min(0, min(vals)) * 1.1, max(vals) * 1.12)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "ablation_ranking.png"), facecolor=SURF)
print("\n".join(md))
