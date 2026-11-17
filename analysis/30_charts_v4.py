"""v4 proof charts. Numbers from out/23, 25, 26, 28, 29 (re-queried where a distribution is needed)."""
import os, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from _db import con

os.makedirs("charts", exist_ok=True)
BLUE, ORANGE, GRAY, INK, INK2, SURF, LINE = "#2a78d6", "#eb6834", "#b9b8b2", "#0b0b0b", "#52514e", "#fcfcfb", "#dddcd5"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11, "axes.edgecolor": LINE, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF})
def fig(title, sub, w=8.4, h=4.7):
    f, ax = plt.subplots(figsize=(w, h))
    f.text(0.06, 0.955, title, fontsize=14.5, fontweight="bold", color=INK, va="top")
    f.text(0.06, 0.885, sub, fontsize=10.5, color=INK2, va="top")
    f.subplots_adjust(top=0.76, left=0.1, right=0.96, bottom=0.15)
    ax.grid(axis="y", color=LINE, linewidth=0.7); ax.set_axisbelow(True); ax.tick_params(length=0)
    return f, ax
def save(f, name): f.savefig(f"charts/{name}.png", dpi=170); plt.close(f); print("saved", name)

# 16 route model: observed direct payments vs the two fixed-constant models
f, ax = fig("Round constants decide it: 1/e beats 40% for route length", "Direct payments (2 visible banks, no \"...\") out of 10,000,000. Error bars: ±2 standard errors around the observed count.")
obs, J, C = 6008014, 6000000, 6005145
se = math.sqrt(1e7 * 0.6008 * 0.3992)
labels = ["Observed", "1/e + 5% marks\n(Chee Keat, Zixin)", "40% + 1-in-8 masks\n(Junonn, MASTER)"]
vals = [obs, C, J]
ax.bar(range(3), [v / 1e6 for v in vals], color=[INK, BLUE, ORANGE], width=0.55)
ax.errorbar(0, obs / 1e6, yerr=2 * se / 1e6, color=GRAY, capsize=8, linewidth=2)
for i, v in enumerate(vals): ax.text(i, v / 1e6 + 0.0012, f"{v:,}", ha="center", fontsize=10.5, color=INK)
ax.set_ylim(5.985, 6.015); ax.set_xticks(range(3)); ax.set_xticklabels(labels, fontsize=10); ax.set_ylabel("Direct payments (millions)")
ax.text(2, 5.9915, f"{(obs-J)/se:.1f} SE below", ha="center", fontsize=10, color=INK2); ax.text(1, 5.9915, f"{(obs-C)/se:.1f} SE below", ha="center", fontsize=10, color=INK2)
save(f, "16_route_model_test")

# 17 rounding: leading digit of 1-significant-digit amounts vs plain rounding
f, ax = fig("When an amount is rounded to one digit, it is made a 1 or a 5", "USD payments rounded to one significant digit: leading digit, vs what plain rounding of the unrounded amounts would give.")
d = list(range(1, 10)); obs1 = [45.9, 7.1, 5.4, 4.3, 26.2, 3.5, 2.9, 2.5, 2.1]; plain = [18.0, 22.7, 15.0, 11.1, 8.9, 7.4, 6.4, 5.6, 4.9]
x = [i - 0.2 for i in d]; ax.bar(x, obs1, width=0.38, color=BLUE, label="Rounded amounts in the data")
ax.bar([i + 0.2 for i in d], plain, width=0.38, color=GRAY, label="Plain rounding of unrounded amounts")
for i, v in zip(d, obs1):
    if v > 20: ax.text(i - 0.2, v + 0.8, f"{v:.0f}%", ha="center", fontsize=10, color=INK)
ax.set_xticks(d); ax.set_xticklabels([f"{k}…" for k in d]); ax.set_ylabel("Share of one-digit amounts (%)"); ax.legend(frameon=False, fontsize=10)
save(f, "17_rounding_digits")

# 18 romance never rounded
f, ax = fig("Romance payments skip the rounding step entirely", "Share of USD payments that are whole dollars, by label. Every other label is rounded like normal payments.")
lab = ["Normal", "Duplicate", "Account\nreplacement", "Customer\nrecall", "CEO scam", "Romance scam"]
v = [38.6, 39.0, 40.0, 43.1, 35.1, 2.2]; n = [1702039, 123, 130, 51, 151, 181]
ax.bar(range(6), v, color=[GRAY] * 5 + [ORANGE], width=0.6)
for i, (a, k) in enumerate(zip(v, n)): ax.text(i, a + 1, f"{a}%", ha="center", fontsize=10.5, color=INK)
ax.set_xticks(range(6)); ax.set_xticklabels(lab, fontsize=9.5); ax.set_ylabel("Whole-dollar share (%)"); ax.set_ylim(0, 50)
save(f, "18_romance_unrounded")

# 19 slow-bank delay law
con.execute("""CREATE TEMP TABLE c AS SELECT ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, TOTAL_DURATION d FROM p WHERE PARTICIPANT_COUNT=2 AND NOT has_gap
  AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',2)=BENEFICIARY_BIC8""")
con.execute("CREATE TEMP TABLE bk AS SELECT b, quantile_cont(d,0.05)>100 slow FROM (SELECT ob b, d FROM c UNION ALL SELECT bb, d FROM c) GROUP BY 1 HAVING count(*)>=50")
L = [r[0] / 60 for r in con.execute("""SELECT quantile_cont(d,0.10) - 13 FROM (SELECT ob b, d FROM c JOIN bk s ON s.b=ob JOIN bk r ON r.b=bb WHERE s.slow AND NOT r.slow
  UNION ALL SELECT bb, d FROM c JOIN bk s ON s.b=ob JOIN bk r ON r.b=bb WHERE r.slow AND NOT s.slow) GROUP BY b HAVING count(*)>=30""").fetchall() if r[0] > 0]
m = sum(L) / len(L); th = m / 2; lx = [math.log(x) for x in L]; mu = sum(lx) / len(lx); sd = (sum((a - mu) ** 2 for a in lx) / len(lx)) ** 0.5
f, ax = fig("Slow-bank delays are best described by a Gamma distribution with shape 2", f"{len(L):,} slow banks. Bars: estimated delay per bank. Lines: best Gamma(2) fit vs best log-normal fit.")
ax.hist(L, bins=range(0, 120, 5), color=BLUE, alpha=0.85, label="Slow banks (data)")
xs = [0.5 + i * 0.5 for i in range(240)]
g = [len(L) * 5 * (x / th ** 2) * math.exp(-x / th) for x in xs]
ln = [len(L) * 5 * math.exp(-0.5 * ((math.log(x) - mu) / sd) ** 2) / (x * sd * math.sqrt(2 * math.pi)) for x in xs]
ax.plot(xs, g, color=INK, linewidth=2, label=f"Gamma(2, {th:.0f} min)  KS 0.040")
ax.plot(xs, ln, color=ORANGE, linewidth=2, linestyle="--", label="Log-normal  KS 0.080")
ax.set_xlabel("Delay added by the bank (minutes)"); ax.set_ylabel("Number of banks"); ax.legend(frameon=False, fontsize=10); ax.set_xlim(0, 110)
save(f, "19_slow_bank_gamma")

# 20 Covered by partner rank
f, ax = fig("A hub bank uses the cover method mostly with its busiest partners", "Covered share of a hub bank's partner pairs, by how busy the pair is (fifths, 1 = busiest). 25 hub banks, 40,888 pairs.")
v = [35.7, 17.7, 13.1, 11.9, 10.3]
ax.bar(range(1, 6), v, color=[BLUE] + [GRAY] * 4, width=0.6)
for i, a in enumerate(v): ax.text(i + 1, a + 0.8, f"{a}%", ha="center", fontsize=10.5, color=INK)
ax.set_xticks(range(1, 6)); ax.set_xticklabels(["busiest fifth", "2nd", "3rd", "4th", "quietest fifth"]); ax.set_ylabel("Pairs that are Covered (%)"); ax.set_ylim(0, 42)
save(f, "20_covered_by_partner_rank")

# 21 injection level
f, ax = fig("Most anomalies are picked per payment; romance victims are picked per customer", "Median number of normal payments made by the sender of each labelled payment, against two baselines.")
ax.grid(axis="y", visible=False); ax.grid(axis="x", color=LINE, linewidth=0.7)
rows = [("Random business payment's sender", 454, GRAY), ("Fat finger", 333, BLUE), ("Customer recall", 297, BLUE), ("Duplicate", 267, BLUE), ("Account replacement", 240, BLUE),
        ("CEO scam", 101, BLUE), ("Random business account", 4, GRAY), ("Romance scam (68% never pay otherwise)", 0, ORANGE)]
for i, (l, v, c) in enumerate(rows[::-1]):
    ax.barh(i, max(v, 1), color=c, height=0.6); ax.text(max(v, 1) * 1.08 + 1, i, str(v), va="center", fontsize=10, color=INK)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=9.5); ax.set_xscale("symlog", linthresh=1); ax.set_xlim(0, 1500)
ax.set_xlabel("Median normal payments by that sender (log scale)")
f.subplots_adjust(left=0.38)
save(f, "21_injection_level")
