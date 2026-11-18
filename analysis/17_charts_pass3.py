"""Proof charts for pass 3. Numbers come from out/13..16*.txt; chart 11 re-queries the data."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from _chartstyle import enlarge
from _db import con

os.makedirs("charts", exist_ok=True)
BLUE, ORANGE, GRAY, GREEN, INK, INK2, SURF, LINE = "#2a78d6", "#eb6834", "#b9b8b2", "#1baf7a", "#0b0b0b", "#52514e", "#fcfcfb", "#dddcd5"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11, "axes.edgecolor": LINE, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF})
def fig(title, sub, w=8.4, h=4.7, n=1):
    f, ax = plt.subplots(1, n, figsize=(w, h))
    f.text(0.06, 0.955, title, fontsize=14.5, fontweight="bold", color=INK, va="top")
    f.text(0.06, 0.885, sub, fontsize=10.5, color=INK2, va="top")
    f.subplots_adjust(top=0.76, left=0.1, right=0.96, bottom=0.15, wspace=0.35)
    for a in ([ax] if n == 1 else ax):
        a.grid(axis="y", color=LINE, linewidth=0.7); a.set_axisbelow(True); a.tick_params(length=0)
    return f, ax
def save(f, name): enlarge(f); f.savefig(f"charts/{name}.png", dpi=170); plt.close(f); print("saved", name)

# 10. Customer blocks vs real population
block = {"PK": 31264, "BR": 26137, "EG": 14532, "DE": 10720, "TR": 10590, "GB": 9253, "FR": 8950, "IT": 7423, "ES": 6285, "IQ": 5809, "UA": 4823, "SA": 4641, "PL": 4531, "KZ": 2581, "NL": 2422, "RO": 2366,
         "GT": 2304, "BE": 1618, "AE": 1580, "TN": 1537, "CH": 1459, "DO": 1440, "JO": 1429, "PT": 1383, "CZ": 1374, "SE": 1372, "GR": 1301, "AZ": 1273, "IL": 1266, "AT": 1223}
# approximate 2023 populations in millions (UN World Population Prospects; re-check before submission)
real = {"PK": 240, "BR": 216, "EG": 113, "DE": 84, "TR": 86, "GB": 68, "FR": 68, "IT": 59, "ES": 48, "IQ": 45, "UA": 37, "SA": 37, "PL": 38, "KZ": 20, "NL": 18, "RO": 19,
        "GT": 18, "BE": 11.7, "AE": 9.5, "TN": 12.5, "CH": 8.8, "DO": 11.3, "JO": 11.3, "PT": 10.3, "CZ": 10.5, "SE": 10.6, "GR": 10.4, "AZ": 10.4, "IL": 9.2, "AT": 9.1}
f, ax = fig("The 1,000,000 customers are shared out by real-world population", "Size of each country's block of customer numbers vs its real population. Line = 1 customer per 8,000 people.")
for c in block:
    ax.scatter(real[c], block[c], s=40, color=BLUE, zorder=3, edgecolors=SURF, linewidths=1.1)
    if c in ("PK", "BR", "EG", "DE", "IT", "PL", "NL", "AT"): ax.text(real[c] * 1.07, block[c] * 0.86, c, fontsize=9.5, color=INK2)
ax.plot([7, 300], [7e6 / 8000, 300e6 / 8000], color=INK, linewidth=1, linestyle="--", zorder=1)
ax.set_xscale("log"); ax.set_yscale("log"); ax.grid(axis="x", color=LINE, linewidth=0.7)
ax.set_xlabel("Real population, millions (approx. 2023)"); ax.set_ylabel("Customer numbers in the country's block")
save(f, "10_population_blocks")

# 11. Wealth chain
rows = con.execute("""WITH b AS (SELECT cc, max(sr)-min(sr)+1 pop, count(*) accts FROM (SELECT DISTINCT o_cc cc, TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT) sr FROM p WHERE regexp_matches(ORDERING_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$')) GROUP BY 1 HAVING count(*)>=200),
  s AS (SELECT o_cc cc, count(*) sent, median(USD_AMOUNT) FILTER (ORDERING_TYPE='B' AND BENEFICIARY_TYPE='C') amt FROM p WHERE anom='NONE' GROUP BY 1)
  SELECT cc, sent*1.0/pop, amt, accts*1.0/pop FROM b JOIN s USING(cc)""").fetchall()
f, ax = fig("Richer countries pay bigger amounts and pay far more often per head", "57 countries. Typical company-to-person payment vs payments per head of population. Rank correlation 0.79.")
for cc, pph, amt, act in rows:
    ax.scatter(amt, pph, s=38, color=BLUE, zorder=3, edgecolors=SURF, linewidths=1.1)
    if cc in ("PK", "EG", "BR", "CH", "DE", "GB", "TR", "UA", "BE", "IQ", "LU"): ax.text(amt * 1.08, pph * 0.78, cc, fontsize=9.5, color=INK2)
ax.set_xscale("log"); ax.set_yscale("log"); ax.grid(axis="x", color=LINE, linewidth=0.7)
ax.set_xlabel("Typical company-to-person payment (USD)"); ax.set_ylabel("Payments sent per head of population")
save(f, "11_wealth_chain")

# 12. Scam rate by wealth fifth
f, ax = fig("Scam money flows to the poorest countries: about 3 times less per step up", "Scam payments per 100,000 payments received, by wealth fifth of the receiving country (143 countries).")
v = [473, 168, 74.2, 25.3, 3.9]; lab = ["Poorest fifth\n(typical $129)", "2nd\n($464)", "3rd\n($995)", "4th\n($2,310)", "Richest fifth\n($5,702)"]
ax.bar(range(5), v, color=ORANGE, width=0.6)
for i, x in enumerate(v): ax.text(i, x + 8, f"{x:g}", ha="center", fontsize=10.5, color=INK)
ax.axhline(40.7, color=INK, linewidth=1, linestyle="--"); ax.text(4.45, 50, "all payments: 40.7", fontsize=9.5, color=INK2, ha="right")
ax.set_xticks(range(5)); ax.set_xticklabels(lab, fontsize=9.5); ax.set_ylabel("Scam payments per 100,000")
save(f, "12_scam_by_wealth")

# 13. Who decides what in the 5% rows
f, axs = fig("Payments initiated at another bank: the route determines all but the amount", "The 5% of payments whose route starts at a bank that is not the customer's bank.", n=3, h=4.9)
def pair(ax, title, labels, vals, fmt, ylab):
    ax.bar([0, 1], vals, color=[BLUE, GRAY], width=0.55)
    for i, x in enumerate(vals): ax.text(i, x * 1.02 + (max(vals) * 0.01), fmt(x), ha="center", fontsize=10.5, color=INK)
    ax.set_xticks([0, 1]); ax.set_xticklabels(labels, fontsize=9.5); ax.set_title(title, fontsize=11, color=INK, loc="left", pad=8); ax.set_ylabel(ylab, fontsize=9.5); ax.set_ylim(0, max(vals) * 1.18)
f.subplots_adjust(top=0.69, bottom=0.24, wspace=0.5)
pair(axs[0], "Amount follows\nthe customer", ["rich\ncustomer,\npoor route", "poor\ncustomer,\nrich route"], [4856, 326], lambda x: f"${x:,.0f}", "Median amount (B to C)")
pair(axs[1], "Currency follows\nthe route", ["route\nbank's home\ncurrency", "customer\nbank's home\ncurrency"], [93.1, 1.6], lambda x: f"{x:.1f}%", "Share of payments")
pair(axs[2], "Speed follows\nthe route", ["route bank\nslow,\ncustomer's\nfast", "route bank\nfast,\ncustomer's\nslow"], [97.5, 8.9], lambda x: f"{x:.1f}%", "Share of slow payments")
save(f, "13_who_decides")

# 14. Detector scorecard
f, ax = fig("Rule-based detection: two anomaly types detected, two not detectable", "Simple detectors built only from the reconstructed rules, scored against Swift's labels.")
ax.grid(axis="y", visible=False); ax.grid(axis="x", color=LINE, linewidth=0.7)
det = [("Duplicate payment\n(same pair, amount, route,\nduration, within 2 h)", 100, 96.0), ("Romance scam\n(same pair within 1 h, copied\nroute, rising amounts)", 99.7, 96.1), ("Fat finger\n(amount 1,000x off sender's usual)", 27.8, 8.8), ("Customer recall\n(no rule found)", 0, 0)]
for i, (l, rec, prec) in enumerate(det):
    y = len(det) - 1 - i
    r_lab, p_lab = (" recall", " precision") if i == 0 else ("", "")  # direct labels on the top row
    ax.barh(y + 0.19, rec, height=0.3, color=BLUE); ax.text(rec + 1.2, y + 0.19, f"{rec:g}%{r_lab}", va="center", fontsize=10, color=INK)
    ax.barh(y - 0.15, prec, height=0.3, color=GRAY); ax.text(prec + 1.2, y - 0.15, f"{prec:g}%{p_lab}", va="center", fontsize=10, color=INK2 if p_lab else INK)
ax.set_yticks([3.02, 2.02, 1.02, 0.02]); ax.set_yticklabels([d[0] for d in det], fontsize=9.5); ax.set_xlim(0, 135); ax.set_xticks(range(0, 101, 20)); ax.set_xlabel("Percent")
f.subplots_adjust(left=0.40)
save(f, "14_detector_scorecard")

# 15. Business vs consumer hours
B = [1.76, 0.94, 0.88, 0.88, 0.88, 1, 2.21, 7.61, 6.3, 5.24, 5.74, 4.58, 4.26, 5.45, 4.74, 5.56, 7.78, 7.5, 7.65, 6.4, 4.87, 3.41, 2.8, 1.55]
C = [1.82, 0.99, 0.89, 0.91, 0.9, 1, 2.1, 7.75, 5.78, 4.83, 5.48, 4.41, 4.18, 5.27, 4.47, 5.3, 7.11, 7.53, 8.24, 7.05, 5.42, 3.78, 3.11, 1.68]
f, ax = fig("People pay a little later in the day than companies", "Share of each group's payments by local hour. Evening (18:00-22:59): consumers 27.6%, companies 25.1%.")
ax.step(range(24), B, where="mid", color=BLUE, linewidth=2, label="Company senders"); ax.step(range(24), C, where="mid", color=ORANGE, linewidth=2, label="Consumer senders")
ax.axvspan(17.5, 22.5, color=ORANGE, alpha=0.08, linewidth=0)
ax.set_xticks(range(0, 24, 3)); ax.set_xticklabels([f"{h:02d}:00" for h in range(0, 24, 3)]); ax.set_xlabel("Local hour (January clock)"); ax.set_ylabel("Share of payments (%)"); ax.legend(frameon=False, fontsize=10, loc="upper left")
save(f, "15_consumer_evening")
