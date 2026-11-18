"""Evidence charts for the deep-dive findings. Numbers come from analysis/out/*.txt and out/chart_data.json."""
import json, math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from _chartstyle import enlarge

D = json.load(open("out/chart_data.json"))
os.makedirs("charts", exist_ok=True)
BLUE, ORANGE, GRAY, INK, INK2, SURF, LINE = "#2a78d6", "#eb6834", "#b9b8b2", "#0b0b0b", "#52514e", "#fcfcfb", "#dddcd5"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11, "axes.edgecolor": LINE, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF})

def fig(title, sub, w=8.4, h=4.7):
    f, ax = plt.subplots(figsize=(w, h))
    f.text(0.06, 0.955, title, fontsize=14.5, fontweight="bold", color=INK, va="top")
    f.text(0.06, 0.885, sub, fontsize=10.5, color=INK2, va="top")
    f.subplots_adjust(top=0.78, left=0.1, right=0.96, bottom=0.14)
    ax.grid(axis="y", color=LINE, linewidth=0.7); ax.set_axisbelow(True); ax.tick_params(length=0)
    return f, ax
def save(f, name): enlarge(f); f.savefig(f"charts/{name}.png", dpi=170); plt.close(f); print("saved", name)

# 1. Delay model scatter
f, ax = fig("Predicted vs actual duration: the sum of fixed bank delays", "Out-of-sample: delays learned from 2-bank payments, tested on other routes. 91% land within 10%.")
x = [r[0] for r in D["scatter"]]; y = [r[1] for r in D["scatter"]]
ax.scatter(x, y, s=5, color=BLUE, alpha=0.35, linewidths=0)
ax.plot([100, 12000], [100, 12000], color=INK, linewidth=1, linestyle="--"); ax.text(6500, 9500, "perfect prediction", fontsize=9.5, color=INK2, rotation=38)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("Predicted: sum of the banks' delays (seconds)"); ax.set_ylabel("Actual duration (seconds)"); ax.grid(axis="x", color=LINE, linewidth=0.7)
save(f, "01_delay_prediction")

# 2. Steps by number of slow banks
f, ax = fig("Each slow bank on the route adds about 25 minutes", "Median duration by number of slow banks on the route. Route length barely matters.")
lab = {2: "2-bank routes", 3: "3-bank routes", 4: "4-bank routes"}; col = {2: "#9dc3ee", 3: BLUE, 4: "#17477f"}
for pc in (2, 3, 4):
    pts = [(n, m) for p_, n, m in D["slow_by_n"] if p_ == pc]
    xs = [n + (pc - 3) * 0.26 for n, _ in pts]
    ax.bar(xs, [m / 60 for _, m in pts], width=0.24, color=col[pc], label=lab[pc])
    for xx, (_, m) in zip(xs, pts): ax.text(xx, m / 60 + 1.2, f"{m/60:.0f}" if m > 90 else f"{m:.0f}s", ha="center", fontsize=9, color=INK)
    ax.text(xs[0], pts[0][1] / 60 + 5.5, lab[pc], rotation=90, ha="center", va="bottom", fontsize=9, color=INK2)  # direct label
ax.set_xticks([0, 1, 2, 3]); ax.set_xticklabels(["no slow bank", "1 slow bank", "2 slow banks", "3 slow banks"]); ax.set_ylabel("Median duration (minutes)")
save(f, "02_delay_steps")

# 3. Weekly volume
f, ax = fig("Each week gets a fixed, round share of the 10 million payments", "Payments per week (Mon-Sun). The same levels repeat: 5%, 6%, 7.5%, 8.5%, 9.5%, 12%.")
wk = D["weekly"]; n = [r[1] for r in wk]
ax.bar(range(len(wk)), [v / 1e6 for v in n], color=BLUE, width=0.62)
for i, v in enumerate(n): ax.text(i, v / 1e6 + 0.02, f"{v/1e5:.1f}%", ha="center", fontsize=9.5, color=INK)
ax.set_xticks(range(len(wk))); ax.set_xticklabels([r[0] for r in wk], fontsize=9); ax.set_ylabel("Payments (millions)"); ax.set_xlabel("Week starting (2023)")
save(f, "03_weekly_levels")

# 4. FX series
f, ax = fig("We recovered the hidden daily exchange rate from round-euro payments", "USD per 1 EUR used by the generator, read off the daily spike at exactly 100,000 EUR. One rate per day.")
r = [v[1] for v in D["fx"]]
ax.plot(range(len(r)), r, color=BLUE, linewidth=2)
ax.set_xticks([1, 32, 62]); ax.set_xticklabels(["1 May", "1 Jun", "1 Jul"]); ax.set_ylabel("USD per EUR")
ax.text(len(r) - 1, r[-1] + 0.004, f"{r[-1]:.3f}", fontsize=10, color=INK, ha="right"); ax.text(1, r[1] - 0.012, f"{r[1]:.3f}", fontsize=10, color=INK)
save(f, "04_hidden_fx_rate")

# 5. Clocks
jump = {"US": 12, "GB": 7, "DE": 6, "CN": 23, "JP": 22, "AU": 20, "CA": 12, "AE": 3, "RU": 4, "IN": 1, "AR": 10, "ZA": 5, "CL": 10, "BR": 10, "MX": 13, "LK": 1, "NZ": 18, "PY": 10, "ID": 0, "EG": 5, "PH": 23, "MM": 0, "UY": 10, "IR": 3, "NP": 1, "AF": 2}
jan = {"US": -5, "GB": 0, "DE": 1, "CN": 8, "JP": 9, "AU": 11, "CA": -5, "AE": 4, "RU": 3, "IN": 5.5, "AR": -3, "ZA": 2, "CL": -3, "BR": -3, "MX": -6, "LK": 5.5, "NZ": 13, "PY": -3, "ID": 7, "EG": 2, "PH": 8, "MM": 6.5, "UY": -3, "IR": 3.5, "NP": 5.75, "AF": 4.5}
f, ax = fig("Time-zone offsets match 1 January in every country (no daylight saving)", "Clock offset read from the data (morning jump = 07:00) vs each country's real UTC offset on 1 January.")
for c in jump:
    inf = min((7 - jump[c] + k for k in (-24, 0, 24)), key=lambda v: abs(v - jan[c]))
    ax.scatter(jan[c], inf, s=42, color=BLUE, zorder=3, edgecolors=SURF, linewidths=1.2)
    if c in ("US", "GB", "DE", "CN", "AU", "NZ", "IN", "BR", "MX"): ax.text(jan[c] + 0.35, inf - 0.75, c, fontsize=9.5, color=INK2)
ax.plot([-7, 14], [-7, 14], color=INK, linewidth=1, linestyle="--", zorder=1); ax.grid(axis="x", color=LINE, linewidth=0.7)
ax.set_xlabel("Real UTC offset on 1 January (hours)"); ax.set_ylabel("Offset read from the data (hours)")
ax.text(4.4, -6.3, "AU and NZ sit on their January\n(summer) offset. Half-hour countries\n(IN, NP) sit just above the line\nbecause we read whole hours.", fontsize=9.5, color=INK2, va="bottom")
save(f, "05_january_clocks")

# 6. Romance growth
f, ax = fig("Romance scams: every payment is 1.5 times the one before", "Median growth factor at each step, 500 victim-scammer pairs. The whole sequence lasts 18 minutes (median).")
g = [1.49, 1.50, 1.46, 1.51, 1.55, 1.53, 1.46]
ax.bar(range(2, 9), g, color=ORANGE, width=0.6)
for i, v in zip(range(2, 9), g): ax.text(i, v + 0.03, f"x{v:.2f}", ha="center", fontsize=10, color=INK)
ax.axhline(1, color=INK, linewidth=1, linestyle="--"); ax.text(8.36, 1.04, "no growth", fontsize=9.5, color=INK2, ha="left", va="bottom")
ax.set_ylim(0, 1.9); ax.set_xlim(1.5, 9.45); ax.set_xlabel("Payment number in the sequence"); ax.set_ylabel("Amount / previous amount"); ax.set_xticks(range(2, 9))
save(f, "06_romance_growth")

# 7. Scam banks
f, ax = fig("Scam money lands at small banks; small banks are slow banks", "This chain, not the scam itself, explains why scam payments look slow.")
ax.grid(axis="y", visible=False); ax.grid(axis="x", color=LINE, linewidth=0.7)
rows = [("Receiving bank is small or mid-sized\n(outside the top 10% by volume)", 42.8, 9.2, 7.9), ("Bank is a slow bank:\nsmall banks vs top-10% banks", 54.0, None, 11.0), ("Route includes a slow bank:\nromance scam vs normal", 71.0, None, 36.1)]
for i, (l, a, m, b) in enumerate(rows):
    y = len(rows) - 1 - i
    ax.barh(y + 0.2, a, height=0.26, color=ORANGE); ax.text(a + 1, y + 0.2, f"{a:.0f}%", va="center", fontsize=10, color=INK)
    ax.barh(y - 0.1, b, height=0.26, color=GRAY); ax.text(b + 1, y - 0.1, f"{b:.0f}%", va="center", fontsize=10, color=INK)
ax.set_yticks([2.05, 1.05, 0.05]); ax.set_yticklabels([r[0] for r in rows], fontsize=10); ax.set_xlim(0, 85); ax.set_xlabel("Share (%)")
ax.barh(0, 0, color=ORANGE, label="Scam payments / small banks"); ax.barh(0, 0, color=GRAY, label="Normal payments / big banks"); ax.legend(frameon=False, loc="lower right", fontsize=10)
f.subplots_adjust(left=0.36)
save(f, "07_scam_small_slow_banks")

# 8. Fat finger
f, ax = fig("Fat-finger amounts jump by powers of ten: 3 in 4 up, 1 in 4 down", "Amount vs the sender's own usual level. Normal payments stay near zero; fat fingers avoid it.")
ff = {-4: 4, -3.5: 15, -3: 43, -2.5: 55, -2: 93, -1.5: 63, -1: 49, -0.5: 47, 0: 51, 0.5: 74, 1: 139, 1.5: 161, 2: 166, 2.5: 182, 3: 155, 3.5: 150, 4: 114, 4.5: 79, 5: 53, 5.5: 16, 6: 6}
tot = sum(ff.values()); xs = sorted(ff)
ax.bar(xs, [ff[k] / tot * 100 for k in xs], width=0.4, color=ORANGE, label="Fat-finger payments")
sd = 0.874; nx = [i / 20 for i in range(-80, 121)]
ax.plot(nx, [100 * 0.5 * math.exp(-0.5 * (v / sd) ** 2) / (sd * math.sqrt(2 * math.pi)) for v in nx], color=GRAY, linewidth=2.2, label="Normal payments")
ax.set_xlabel("How many decimal places the amount is off (log10 of amount / sender's usual)"); ax.set_ylabel("Share of payments (%)"); ax.legend(frameon=False, fontsize=10, loc="upper left")
ax.set_xticks(range(-4, 7)); ax.set_xticklabels([f"{'+' if k>0 else ''}{k}" for k in range(-4, 7)])
save(f, "08_fat_finger_shift")

# 9. Round digits
f, ax = fig("When people round an amount, they pick 1 and 5", "USD payments of exactly $1,000 to $9,000: count by leading digit. A fair spread would be flat.")
ld = [32551, 5511, 4373, 3425, 21666, 2801, 2228, 1834, 1625]
ax.bar(range(1, 10), [v / 1000 for v in ld], color=[BLUE if i in (0, 4) else GRAY for i in range(9)], width=0.62)
for i, v in enumerate(ld): ax.text(i + 1, v / 1000 + 0.5, f"{v/1000:.1f}k", ha="center", fontsize=10, color=INK)
ax.set_xticks(range(1, 10)); ax.set_xticklabels([f"${k},000" for k in range(1, 10)], fontsize=9.5); ax.set_ylabel("Payments (thousands)")
save(f, "09_round_number_digits")
