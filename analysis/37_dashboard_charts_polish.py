"""Regenerate fixed 24_amount_staircase.png and new 35_sender_concentration.png in exact house style."""
import math, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _chartstyle import enlarge

CHARTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "charts")
os.makedirs(CHARTS, exist_ok=True)

BLUE, ORANGE, GRAY, INK, INK2, SURF, LINE = "#2a78d6", "#eb6834", "#b9b8b2", "#0b0b0b", "#52514e", "#fcfcfb", "#dddcd5"
plt.rcParams.update({
    "font.family": "Segoe UI", "font.size": 11, "axes.edgecolor": LINE,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
})

def esc(s):
    return s.replace("$", r"\$")

def make_fig(title, sub, w=8.4, h=4.7, left=0.11):
    f, ax = plt.subplots(1, 1, figsize=(w, h))
    f.text(0.06, 0.955, esc(title), fontsize=14.5, fontweight="bold", color=INK, va="top")
    f.text(0.06, 0.885, esc(sub), fontsize=10.5, color=INK2, va="top")
    f.subplots_adjust(top=0.78, left=left, right=0.96, bottom=0.15)
    ax.grid(axis="y", color=LINE, linewidth=0.7)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    return f, ax

def save(f, name):
    enlarge(f)
    p = os.path.join(CHARTS, f"{name}.png")
    f.savefig(p, dpi=170)
    plt.close(f)
    print("saved", p)

# 1. Fixed 24_amount_staircase.png (zero label/axis/line collision)
f, ax = make_fig(
    "Each business party multiplies the typical amount by about e² (7.4×)",
    "Median USD amount by number of business parties. Within one country the ln gap is 2.00 per business party.",
)
ax.set_yscale("log")
pts = [(0, 463), (0.93, 3119), (1.07, 3229), (2, 22890)]
ax.plot([0, 1, 2], [463, math.sqrt(3119 * 3229), 22890], color=BLUE, linewidth=2.2, zorder=2)
ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=155, color=BLUE, edgecolors=SURF, linewidths=2, zorder=3)
ax.text(0.08, 330, esc("C→C  $463"), ha="left", va="top", fontsize=10.2, color=INK)
ax.text(0.84, 3600, esc("B→C  $3,119"), ha="right", va="bottom", fontsize=10.2, color=INK)
ax.text(1.16, 2600, esc("C→B  $3,229"), ha="left", va="top", fontsize=10.2, color=INK)
ax.text(1.92, 27500, esc("B→B  $22,890"), ha="right", va="bottom", fontsize=10.2, color=INK)
ax.text(0.42, 2100, "×6.7", ha="center", fontsize=11.5, color=BLUE, fontweight="bold")
ax.text(1.42, 14800, "×7.3", ha="center", fontsize=11.5, color=BLUE, fontweight="bold")
ax.text(2.22, 165, "e² = 7.39", ha="right", fontsize=10, color=INK2)
ax.set_xticks([0, 1, 2])
ax.set_xticklabels(["0 business parties", "1 business party", "2 business parties"])
ax.set_xlim(-0.36, 2.36)
ax.set_ylim(100, 100000)
ax.yaxis.set_major_locator(FixedLocator([100, 1000, 10000, 100000]))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: esc({100: "$100", 1000: "$1k", 10000: "$10k", 100000: "$100k"}.get(v, ""))))
ax.yaxis.set_minor_formatter(NullFormatter())
ax.set_ylabel("Median amount (USD, log scale)")
save(f, "24_amount_staircase")

# 2. New 35_sender_concentration.png (from 36_verify_r3_for_deck.txt [6]: all 391,132 ordering accounts)
# Bars comparing observed cumulative share vs equal-activity baseline (gray)
f, ax = make_fig(
    "Top 1% of sender accounts generate 45.9% of all payments (Gini 0.867)",
    "Cumulative share of all 10,000,000 payments sent by the busiest sender accounts (n = 391,132) vs equal share.",
)
labels = ["Top 0.1%\n(391)", "Top 1%\n(3,911)", "Top 5%\n(19.6k)", "Top 10%\n(39.1k)", "Top 20%\n(78.2k)", "Top 50%\n(195.6k)"]
obs = [18.09, 45.85, 72.69, 82.72, 90.41, 97.28]
eq  = [0.1, 1.0, 5.0, 10.0, 20.0, 50.0]
x = list(range(len(labels)))
w = 0.38
ax.bar([i - w/2 for i in x], obs, width=w, color=BLUE, label="Observed share of payments", zorder=3)
ax.bar([i + w/2 for i in x], eq,  width=w, color=GRAY, label="Equal-activity baseline", zorder=3)
for i, v in enumerate(obs):
    ax.text(i - w/2, v + 1.8, f"{v:.1f}%", ha="center", va="bottom", fontsize=9.5, color=INK, fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=9.2)
ax.set_yticks([0, 25, 50, 75, 100])
ax.set_ylim(0, 112)
ax.set_ylabel("Cumulative share of payments (%)")
ax.legend(frameon=False, fontsize=9.5, loc="upper left")
ax.text(-0.38, 70, "Median sender: 3 tx\nLargest: 75,803 tx", ha="left", va="center", fontsize=9.0, color=INK2,
        bbox=dict(boxstyle="round,pad=0.38", facecolor="#f3f2ee", edgecolor="none"))
save(f, "35_sender_concentration")
