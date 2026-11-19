"""Chart fixes (04, 09, 16, 17) and new evidence charts (22-33) for the deck and dashboard.

No dataset needed: numbers come from out/chart_data.json or are transcribed from analysis/out/*.txt
(the source table is named next to every array). Same house style as 12_charts.py.
Run from analysis/:  python 31_charts_v5.py
"""
import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter
from _chartstyle import enlarge

D = json.load(open("out/chart_data.json"))
os.makedirs("charts", exist_ok=True)
BLUE, ORANGE, GRAY, INK, INK2, SURF, LINE = "#2a78d6", "#eb6834", "#b9b8b2", "#0b0b0b", "#52514e", "#fcfcfb", "#dddcd5"
AQUA, WASH = "#1baf7a", "#eeede8"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11, "axes.edgecolor": LINE, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF})


def esc(s):
    """Escape dollar signs so matplotlib never switches to math text."""
    return s.replace("$", r"\$")


def fig(title, sub, w=8.4, h=4.7, n=1, left=0.1):
    f, ax = plt.subplots(1, n, figsize=(w, h))
    f.text(0.06, 0.955, esc(title), fontsize=14.5, fontweight="bold", color=INK, va="top")
    f.text(0.06, 0.885, esc(sub), fontsize=10.5, color=INK2, va="top")
    f.subplots_adjust(top=0.78, left=left, right=0.96, bottom=0.14)
    for a in (ax if n > 1 else [ax]):
        a.grid(axis="y", color=LINE, linewidth=0.7); a.set_axisbelow(True); a.tick_params(length=0)
    return f, ax


def save(f, name):
    enlarge(f)
    f.savefig(f"charts/{name}.png", dpi=170)
    plt.close(f)
    print("saved", name)


WEEKS = ["1 May", "8 May", "15 May", "22 May", "29 May", "5 Jun", "12 Jun", "19 Jun", "26 Jun", "3 Jul", "10 Jul", "17 Jul", "24 Jul"]

# ---------------------------------------------------------------- fixes

# 04 hidden FX rate: drop 31 Jul (partial day reads -7.7%, an artefact that breaks the +/-1.5% rule)
r = [v[1] for v in D["fx"]][:-1]
f, ax = fig("We recovered the hidden daily exchange rate from round-euro payments",
            "USD per 1 EUR, read off the daily spike at exactly 100,000 EUR. One rate per day; 31 Jul (partial) excluded.")
ax.plot(range(len(r)), r, color=BLUE, linewidth=2)
ax.set_xticks([1, 32, 62]); ax.set_xticklabels(["1 May", "1 Jun", "1 Jul"]); ax.set_ylabel("USD per EUR")
lo, hi = min(range(len(r)), key=r.__getitem__), max(range(len(r)), key=r.__getitem__)
ax.text(lo, r[lo] - 0.009, f"low {r[lo]:.3f}", fontsize=10, color=INK, ha="center")
ax.text(hi, r[hi] + 0.004, f"high {r[hi]:.3f}", fontsize=10, color=INK, ha="center")
ax.set_ylim(1.085, 1.235)
save(f, "04_hidden_fx_rate")

# 09 round digits: escaped dollar signs in the subtitle (data as in 12_charts.py)
f, ax = fig("When people round an amount, they pick 1 and 5",
            "USD payments of exactly $1,000 to $9,000: count by leading digit. A fair spread would be flat.")
ld = [32551, 5511, 4373, 3425, 21666, 2801, 2228, 1834, 1625]
ax.bar(range(1, 10), [v / 1000 for v in ld], color=[BLUE if i in (0, 4) else GRAY for i in range(9)], width=0.62)
for i, v in enumerate(ld):
    ax.text(i + 1, v / 1000 + 0.5, f"{v/1000:.1f}k", ha="center", fontsize=10, color=INK)
ax.set_xticks(range(1, 10)); ax.set_xticklabels([esc(f"${k},000") for k in range(1, 10)], fontsize=9.5); ax.set_ylabel("Payments (thousands)")
save(f, "09_round_number_digits")

# 16 route model: dot plot on a standard-error axis (replaces bars on a truncated axis). out/23_route_model_test.txt
obs, J, C = 6008014, 6000000, 6005145
se = math.sqrt(1e7 * 0.6008 * 0.3992)
f, ax = fig("Round constants decide it: 1/e lands within 2 SE; 40% misses by 5.2 SE",
            "Direct payments without '…' (A;B) out of 10,000,000: prediction minus observed, in SE (1 SE = 1,549).\nAll Direct payments, with or without '…': 6,323,280 (63.23%).", left=0.34)
ax.grid(axis="y", visible=False); ax.grid(axis="x", color=LINE, linewidth=0.7)
ax.axvspan(-2, 2, color=WASH, linewidth=0, zorder=0)
ax.text(0, 2.62, "within ±2 SE of observed", ha="center", fontsize=9.5, color=INK2)
rows = [("Observed", obs, 0.0, INK), ("1/e per bank + 5% masks", C, (C - obs) / se, BLUE), ("40% per bank + 1-in-8 masks", J, (J - obs) / se, ORANGE)]
for yy, (lab, cnt, z, col) in zip([2, 1, 0], rows):
    ax.plot([0, z], [yy, yy], color=LINE, linewidth=2, zorder=1)
    ax.scatter([z], [yy], s=150, color=col, edgecolors=SURF, linewidths=2, zorder=3)
    txt = f"{cnt:,} observed" if z == 0 else f"{cnt:,} predicted ({z:+.1f} SE)"
    ax.text(z + 0.2, yy + 0.22, txt.replace("-", "−"), ha="left", fontsize=10.5, color=INK)
ax.set_yticks([2, 1, 0]); ax.set_yticklabels([r[0] for r in rows], fontsize=10.5)
ax.set_ylim(-0.6, 2.9); ax.set_xlim(-6.6, 2.6)
ax.set_xticks(range(-6, 3)); ax.set_xticklabels([f"{t:+d}".replace("-", "−") if t else "0" for t in range(-6, 3)])
ax.set_xlabel("Prediction minus observed, in standard errors")
save(f, "16_route_model_test")

# 17 rounding digits: shortened subtitle (data as in 30_charts_v4.py)
f, ax = fig("When an amount is rounded to one digit, it is made a 1 or a 5",
            "One-significant-digit USD amounts by leading digit, vs plain rounding of the unrounded amounts.")
d = list(range(1, 10)); obs1 = [45.9, 7.1, 5.4, 4.3, 26.2, 3.5, 2.9, 2.5, 2.1]; plain = [18.0, 22.7, 15.0, 11.1, 8.9, 7.4, 6.4, 5.6, 4.9]
ax.bar([i - 0.2 for i in d], obs1, width=0.38, color=BLUE, label="Rounded amounts in the data")
ax.bar([i + 0.2 for i in d], plain, width=0.38, color=GRAY, label="Plain rounding of unrounded amounts")
for i, v in zip(d, obs1):
    if v > 20:
        ax.text(i - 0.2, v + 0.8, f"{v:.0f}%", ha="center", fontsize=10, color=INK)
ax.set_xticks(d); ax.set_xticklabels([f"{k}…" for k in d]); ax.set_ylabel("Share of one-digit amounts (%)"); ax.legend(frameon=False, fontsize=10)
save(f, "17_rounding_digits")

# ---------------------------------------------------------------- new charts

# 22 weekly quotas on local Monday weeks. out/20_validate_members.txt T1 (edge weeks of 10 and 122 payments dropped)
units = [14.98, 9.992, 10.01, 17, 17.01, 14.99, 17.03, 24.02, 19, 9.971, 11.99, 15.01, 19]
f, ax = fig("Each week gets a whole number of 50,000-payment units, all within 0.3%",
            "Payments per local Monday–Sunday week, in units of 50,000. Labels: the recovered quota.")
ax.grid(axis="y", visible=False)
ax.yaxis.set_minor_locator(FixedLocator(range(0, 27)))
ax.grid(axis="y", which="minor", color=LINE, linewidth=0.45)
ax.grid(axis="y", which="major", color=LINE, linewidth=0.9)
ax.bar(range(13), units, color=BLUE, width=0.6, zorder=2)
for i, u in enumerate(units):
    ax.text(i, u + 0.35, f"{round(u)}", ha="center", fontsize=10.5, color=INK, fontweight="bold")
ax.set_xticks(range(13)); ax.set_xticklabels([w.replace(" ", "\n") for w in WEEKS], fontsize=9)
ax.set_yticks(range(0, 26, 5)); ax.set_ylim(0, 26.5); ax.set_ylabel("Units of 50,000 payments")
save(f, "22_weekly_units_local")

# 23 weekend hours. out/20_validate_members.txt T3 (share of each day type's payments by local hour)
wk = [1.65, .83, .82, .82, .82, .96, 2.18, 8.06, 6.14, 4.91, 5.58, 4.38, 4.09, 5.32, 4.64, 5.58, 7.87, 7.65, 7.95, 6.73, 5.08, 3.56, 2.88, 1.52]
sa = [3.19, 1.95, 1.26, 1.29, 1.27, 1.25, 2.52, 4.42, 6.86, 7.57, 7.09, 6.48, 5.31, 6.03, 5.24, 4.7, 5.45, 6.08, 6.05, 4.67, 4.02, 2.7, 2.63, 1.98]
su = [2.81, 2.16, 1.49, 1.5, 1.49, 1.5, 2.17, 3.64, 6.6, 7.32, 6.37, 5.75, 5.74, 6.41, 4.95, 4.92, 5.6, 6.26, 6.25, 4.97, 4.23, 2.82, 2.85, 2.2]
f, ax = fig("Weekends run on their own clock: no 07:00 jump on Saturday or Sunday",
            "Share of each day type's payments by local hour (January clock). At 07:00: weekdays 8.1%, Sat 4.4%, Sun 3.6%.")
ax.step(range(24), wk, where="mid", color=BLUE, linewidth=2, label="Weekdays")
ax.step(range(24), sa, where="mid", color=ORANGE, linewidth=2, label="Saturday")
ax.step(range(24), su, where="mid", color=AQUA, linewidth=2, label="Sunday")
ax.annotate("07:00 jump\non weekdays only", xy=(7, 8.06), xytext=(10.3, 8.2), fontsize=10, color=INK, arrowprops=dict(arrowstyle="-", color=INK2, linewidth=1))
ax.set_xticks(range(0, 24, 3)); ax.set_xticklabels([f"{h:02d}:00" for h in range(0, 24, 3)])
ax.set_xlabel("Local hour (January clock)"); ax.set_ylabel("Share of the day type's payments (%)"); ax.set_ylim(0, 9.3)
ax.legend(frameon=False, fontsize=10, loc="upper left")
save(f, "23_weekend_hours")

# 24 amount staircase. FINDINGS.md R8 (medians by party pair); within-country ln gap 2.00 (15 countries)
f, ax = fig("Each business party multiplies the typical amount by about e² (7.4×)",
            "Median USD amount by number of business parties. Within one country the ln gap is 2.00 per business party.")
ax.set_yscale("log")
pts = [(0, 463, "C→C  $463"), (0.93, 3119, "B→C  $3,119"), (1.07, 3229, "C→B  $3,229"), (2, 22890, "B→B  $22,890")]
ax.plot([0, 1, 2], [463, math.sqrt(3119 * 3229), 22890], color=BLUE, linewidth=2, zorder=2)
ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=150, color=BLUE, edgecolors=SURF, linewidths=2, zorder=3)
ax.text(0.08, 340, esc("C→C  $463"), ha="left", va="top", fontsize=10.5, color=INK)
ax.text(0.84, 3450, esc("B→C  $3,119"), ha="right", va="bottom", fontsize=10.5, color=INK)
ax.text(1.16, 2850, esc("C→B  $3,229"), ha="left", va="top", fontsize=10.5, color=INK)
ax.text(1.92, 26500, esc("B→B  $22,890"), ha="right", va="bottom", fontsize=10.5, color=INK)
ax.text(0.45, 1950, "×6.7", ha="center", fontsize=11.5, color=BLUE, fontweight="bold")
ax.text(1.45, 13800, "×7.3", ha="center", fontsize=11.5, color=BLUE, fontweight="bold")
ax.text(2.22, 175, "e² = 7.39", ha="right", fontsize=10, color=INK2)
ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["0 business parties", "1 business party", "2 business parties"])
ax.set_xlim(-0.25, 2.35); ax.set_ylim(100, 100000)
ax.yaxis.set_major_locator(FixedLocator([100, 1000, 10000, 100000]))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: esc({100: "$100", 1000: "$1k", 10000: "$10k", 100000: "$100k"}.get(v, ""))))
ax.yaxis.set_minor_formatter(NullFormatter())
ax.set_ylabel("Median amount (USD, log scale)")
save(f, "24_amount_staircase")

# 25 romance sequence lengths. out/22_validate_master.txt M11
lens = [61, 95, 64, 71, 74, 66, 69]
f, ax = fig("Romance sequences are 2–8 payments long, with equal odds",
            "Number of the 500 victim→scammer sequences by length. Line: 500 / 7 = 71 expected under equal odds.")
ax.bar(range(2, 9), lens, color=ORANGE, width=0.6)
for k, v in zip(range(2, 9), lens):
    ax.text(k, v + 1.5, f"{v}", ha="center", fontsize=10.5, color=INK)
ax.axhline(500 / 7, color=INK, linewidth=1, linestyle="--")
ax.text(1.45, 500 / 7 + 2, "equal odds: 71", ha="left", fontsize=9.5, color=INK2)
ax.set_xticks(range(2, 9)); ax.set_xlabel("Payments in the sequence"); ax.set_ylabel("Sequences"); ax.set_ylim(0, 110)
save(f, "25_romance_lengths")

# 26 CEO amounts by quarter-decade. out/22_validate_master.txt M3, M3b, M3c
bands = [5.0, 5.25, 5.5, 5.75, 6.0, 6.25, 6.5, 6.75, 7.0, 7.25, 7.5, 7.75, 8.0]
cnt = [34, 38, 27, 23, 16, 16, 31, 58, 26, 15, 6, 0, 1]
lo_w, hi_w = math.log10(3e6), math.log10(11e6)
f, ax = fig("10% of CEO scams fall in a tight $3M–$11M cluster (median $5.66M)",
            "CEO scam amounts of $100k or more, by quarter-decade. Normal business payments in the window: 0.36%.")
ax.axvspan(lo_w, hi_w, color=ORANGE, alpha=0.10, linewidth=0)
ax.bar([b + 0.125 for b in bands], cnt, width=0.2, color=[ORANGE if lo_w <= b + 0.125 <= hi_w else GRAY for b in bands])
ax.text((lo_w + hi_w) / 2, 63, esc("95 of 945 CEO scams\nmedian $5.66M"), ha="center", fontsize=10, color=INK)
ax.set_xticks([5, 5.5, 6, 6.5, 7, 7.5, 8])
ax.set_xticklabels([esc(s) for s in ["$100k", "$316k", "$1M", "$3.2M", "$10M", "$32M", "$100M"]])
ax.set_xlabel("Amount (USD, log scale)"); ax.set_ylabel("CEO scam payments"); ax.set_ylim(0, 75)
save(f, "26_ceo_amounts")

# 27 duplicate windows. out/21_validate_extra.txt T27
f, ax = fig("Every duplicate group fits inside 2 hours: 2–5 copies, longest span 117 min",
            "Time span of each duplicate group by number of copies: median (dot) and maximum (tick). 185 groups, 679 rows.", left=0.2)
ax.grid(axis="y", visible=False); ax.grid(axis="x", color=LINE, linewidth=0.7)
rowsd = [(2, 37, 50, 116), (3, 43, 53, 101), (4, 49, 71, 117), (5, 56, 79, 117)]
for y, (k, g, med, mx) in enumerate(rowsd):
    ax.plot([med, mx], [y, y], color=GRAY, linewidth=2, zorder=1)
    ax.scatter([mx], [y], marker="|", s=260, color=INK2, linewidths=2, zorder=2)
    ax.scatter([med], [y], s=140, color=BLUE, edgecolors=SURF, linewidths=2, zorder=3)
    ax.text(med - 3, y + 0.2, f"median {med} min", ha="right", fontsize=9.5, color=INK)
    ax.text(mx - 2, y + 0.24, f"max {mx}", ha="right", fontsize=9.5, color=INK2)
ax.axvline(120, color=INK, linewidth=1, linestyle="--")
ax.text(119, 3.55, "2-hour window", ha="right", fontsize=9.5, color=INK2)
ax.set_yticks(range(4)); ax.set_yticklabels([f"{k} copies\n({g} groups)" for k, g, _, _ in rowsd])
ax.set_xlim(0, 140); ax.set_ylim(-0.6, 3.8); ax.set_xlabel("Minutes from first to last copy")
save(f, "27_duplicate_windows")

# 28 scam rate per receipt vs per head, by wealth third. out/18_crosscheck_team.txt (61 IBAN countries)
f, (a1, a2) = fig("Per person, scam exposure is flat across wealth (88 / 108 / 97 per 10,000)",
                  "61 IBAN countries by wealth third (wealth = typical B→C amount; people = customer-block size; both in-data).", n=2)
labs = ["Poorest\nthird", "Middle\nthird", "Richest\nthird"]
for a, vals, col, ttl, fmt in [(a1, [308.8, 62.1, 12.4], GRAY, "Per 100,000 payments received\n(the tempting reading)", "{:.0f}"),
                               (a2, [88.2, 108.0, 96.9], BLUE, "Per 10,000 people\n(flat: not a wealth effect)", "{:.0f}")]:
    a.bar(range(3), vals, color=col, width=0.55)
    for i, v in enumerate(vals):
        a.text(i, v + max(vals) * 0.025, fmt.format(v), ha="center", fontsize=10.5, color=INK)
    a.set_xticks(range(3)); a.set_xticklabels(labs, fontsize=9.5); a.set_ylim(0, max(vals) * 1.18)
    a.set_title(ttl, fontsize=10.5, color=INK, loc="left", pad=6)
a1.set_ylabel("Scam payments received")
f.subplots_adjust(wspace=0.32, top=0.70)
save(f, "28_scam_rate_per_head")

# 29 one-off payees per week. out/22_validate_master.txt M4 (13 full weeks)
oneoff = [20.24, 20.21, 20.21, 20.17, 20.21, 20.24, 20.22, 20.28, 20.30, 20.25, 20.23, 20.17, 20.24]
f, ax = fig("A constant 20.2% of payments each week go to a payee used only once",
            "Share of each week's payments whose payee account appears only once in the whole file (13 full weeks).")
ax.plot(range(13), oneoff, color=BLUE, linewidth=2, zorder=2)
ax.scatter(range(13), oneoff, s=60, color=BLUE, edgecolors=SURF, linewidths=2, zorder=3)
ax.text(6, 22.2, "20.17–20.30% in every week", ha="center", fontsize=10.5, color=INK)
ax.set_xticks(range(13)); ax.set_xticklabels([w.replace(" ", "\n") for w in WEEKS], fontsize=9); ax.set_ylim(0, 25); ax.set_ylabel("Payments to a one-off payee (%)")
save(f, "29_one_off_payees_weekly")

# 30 scam speed under four comparisons. out/05_followups.txt (raw medians), out/06_confounders.txt (same bank, matched),
#    out/32_scam_same_path.txt (same exact bank path: 620 scam payments, paired median difference 0 s, 99.8% within 30 s)
f, ax = fig("Matched comparisons remove the apparent delay of scam payments",
            "Median duration (log scale): scam (orange) vs normal (gray), under four comparisons of increasing strictness.", h=5.9, left=0.27)
ax.set_xscale("log"); ax.grid(axis="y", visible=False); ax.grid(axis="x", color=LINE, linewidth=0.7)
groups = [("vs all normal payments", [("CEO", 741, 56), ("Account replacement", 571, 56), ("Romance", 1148, 56)]),
          ("vs normal from the same sending bank", [("CEO", 740, 43), ("Account replacement", 571, 42), ("Romance", 1148, 224)]),
          ("vs same receiving country & route length", [("CEO", 741, 674), ("Account replacement", 571, 709), ("Romance", 1148, 415)]),
          ("vs normal on the same exact bank path (620 scams)", [("CEO", 44, 42), ("Account replacement", 38, 36.5), ("Romance", 197, 190)])]
y, ticks, ticklabels = 0, [], []
for gname, rows3 in groups:
    ax.text(12, y - 0.55, gname, fontsize=10, color=INK, fontweight="bold")
    for name, s_, n_ in rows3:
        ax.plot([n_, s_], [y, y], color=LINE, linewidth=2.5, zorder=1)
        ax.scatter([n_], [y], s=110, color=GRAY, edgecolors=SURF, linewidths=2, zorder=2)
        ax.scatter([s_], [y], s=110, color=ORANGE, edgecolors=SURF, linewidths=2, zorder=3)
        ratio = s_ / n_
        ax.text(2350, y, f"{ratio:.1f}×" if ratio < 10 else f"{ratio:.0f}×", va="center", ha="left", fontsize=10.5, color=INK, fontweight="bold")
        ticks.append(y); ticklabels.append(name); y += 0.75
    y += 0.7
ax.text(2350, -0.55, "ratio", fontsize=9.5, color=INK2)
ax.text(330, ticks[-2], "paired difference 0 s;\n99.8% within 30 s", fontsize=9.5, color=INK2, va="center", ha="left")
ax.set_yticks(ticks); ax.set_yticklabels(ticklabels, fontsize=10); ax.invert_yaxis()
ax.set_xlim(10, 4500); ax.set_xticks([10, 30, 100, 300, 1000, 3000]); ax.set_xticklabels(["10 s", "30 s", "100 s", "300 s", "1,000 s", "3,000 s"])
ax.xaxis.set_minor_formatter(NullFormatter())
f.subplots_adjust(top=0.79, bottom=0.09)
save(f, "30_scam_speed_controls")

# 31 sender vs payee text. out/20_validate_members.txt T35, T35b
f, ax = fig("Sender details are fixed; payee details are re-entered for each payment",
            "Identical name line across repeats: sender accounts (5+ payments) vs payee accounts (paid 3–6 times).", left=0.3)
ax.grid(axis="y", visible=False); ax.grid(axis="x", color=LINE, linewidth=0.7)
vals = [98.9, 0.75]
ax.barh([1, 0], vals, color=[BLUE, GRAY], height=0.3)
for yy, v in zip([1, 0], vals):
    ax.text(v + 1.2, yy, f"{v}%", va="center", fontsize=11, color=INK)
ax.set_yticks([1, 0]); ax.set_yticklabels(["Sender accounts\n(5+ payments each)", "Payee accounts\n(196,926 repeat pairs)"], fontsize=10.5)
ax.set_xlim(0, 108); ax.set_ylim(-0.7, 1.7); ax.set_xlabel("Name line identical across repeats (%)")
save(f, "31_text_retyped")

# 32 share of routes with '...' by number of links. FINDINGS.md R3
f, ax = fig("Each link is masked independently with 5%: '…' follows 1 − 0.95^links",
            "Share of routes containing '…', by number of links between visible banks: observed (dots) vs model (line).")
xs = [i / 10 for i in range(10, 81)]
ax.plot(xs, [100 * (1 - 0.95 ** x) for x in xs], color=INK2, linewidth=1.5, zorder=1, label="Model: 1 − 0.95^links")
lk, ob = [1, 2, 3, 4, 7], [4.99, 9.74, 14.2, 18.5, 30.9]
ax.scatter(lk, ob, s=120, color=BLUE, edgecolors=SURF, linewidths=2, zorder=3, label="Observed")
for x, v in zip(lk, ob):
    ax.text(x, v + 1.6, f"{v}%", ha="center", fontsize=10, color=INK)
ax.set_xticks(range(1, 9)); ax.set_xlabel("Links between visible banks (participants − 1)"); ax.set_ylabel("Routes containing '…' (%)")
ax.set_ylim(0, 38); ax.legend(frameon=False, fontsize=10, loc="upper left")
save(f, "32_gap_by_links")

# 33 middle-bank use by bank size. out/20_validate_members.txt T7
octs = [0.68, 0.61, 0.62, 0.59, 0.56, 0.58, 0.56, 1.07]
f, ax = fig("Middle banks are drawn by size, with an extra pull to the biggest banks",
            "Middle-bank share ÷ receiving share, by bank-size octile (1 = smallest). 1.0 = in proportion to size.")
ax.bar(range(1, 9), octs, color=[GRAY] * 7 + [BLUE], width=0.6)
for k, v in zip(range(1, 9), octs):
    ax.text(k, v + 0.025, f"{v:.2f}", ha="center", fontsize=10.5, color=INK)
ax.axhline(1.0, color=INK, linewidth=1, linestyle="--")
ax.text(0.55, 1.03, "in proportion to size", fontsize=9.5, color=INK2)
ax.set_xticks(range(1, 9)); ax.set_xlabel("Bank-size octile"); ax.set_ylabel("Middle-bank use relative to size"); ax.set_ylim(0, 1.25)
save(f, "33_middle_bank_size")
