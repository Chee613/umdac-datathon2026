"""v4: which distribution are the per-bank delays drawn from?"""
import math
from _db import q, con
con.execute("""CREATE TEMP TABLE c AS SELECT ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, TOTAL_DURATION d FROM p WHERE PARTICIPANT_COUNT=2 AND NOT has_gap
  AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',2)=BENEFICIARY_BIC8""")
con.execute("CREATE TEMP TABLE bk AS SELECT b, quantile_cont(d,0.05)>100 slow, count(*) n FROM (SELECT ob b, d FROM c UNION ALL SELECT bb, d FROM c) GROUP BY 1 HAVING count(*)>=50")
# slow bank's own delay = 10th percentile of its direct payments with a FAST partner, minus the fast floor (~13 s: two fast banks' ~1.5 s + noise floor)
con.execute("""CREATE TEMP TABLE lat AS SELECT b, quantile_cont(d,0.10) - 13 L, count(*) n FROM (SELECT ob b, d FROM c JOIN bk s ON s.b=ob JOIN bk r ON r.b=bb WHERE s.slow AND NOT r.slow
  UNION ALL SELECT bb, d FROM c JOIN bk s ON s.b=ob JOIN bk r ON r.b=bb WHERE r.slow AND NOT s.slow) GROUP BY 1 HAVING count(*)>=30""")
q("L1 slow-bank delays: count and quantiles (seconds)", "SELECT count(*) banks, round(min(L)) mn, quantile_cont(L,[0.05,0.25,0.5,0.75,0.95]) q, round(max(L)) mx, round(avg(L)) mean, round(stddev(L)) sd FROM lat")
q("L2 histogram in 5-minute bins", "SELECT floor(L/300)*5 minutes_from, count(*) banks FROM lat GROUP BY 1 ORDER BY 1", 30)
q("L3 histogram of ln(delay) in 0.25 bins", "SELECT round(floor(ln(L)*4)/4,2) ln_bin, count(*) banks FROM lat WHERE L>0 GROUP BY 1 ORDER BY 1", 30)
rows = [r[0] for r in con.execute("SELECT L FROM lat WHERE L>0 ORDER BY L").fetchall()]
import statistics
n = len(rows); lx = [math.log(x) for x in rows]
mu = sum(lx) / n; sd = (sum((v - mu) ** 2 for v in lx) / n) ** 0.5
m = sum(rows) / n
def ks(cdf):
    return max(max(abs((i + 1) / n - cdf(x)), abs(i / n - cdf(x))) for i, x in enumerate(rows))
ncdf = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
fits = {
  f"log-normal (median {math.exp(mu):.0f} s, sd {sd:.2f} ln)": lambda x: ncdf((math.log(x) - mu) / sd),
  f"exponential (mean {m:.0f} s)": lambda x: 1 - math.exp(-x / m),
  f"gamma shape 2 (scale {m/2:.0f} s)": lambda x: 1 - math.exp(-x / (m / 2)) * (1 + x / (m / 2)),
  f"uniform ({rows[0]:.0f}-{rows[-1]:.0f} s)": lambda x: (x - rows[0]) / (rows[-1] - rows[0]),
}
print("\n### L4 Kolmogorov-Smirnov distance of slow-bank delays to candidate laws (smaller = better; 5% critical value ~ " + f"{1.36 / math.sqrt(n):.3f})")
for k, f in fits.items():
    print(f"{k}: KS = {ks(f):.3f}")
# fast banks: per-link floor of fast-fast pairs
q("L5 fast-fast direct pairs: 10th-percentile duration per pair (floor) distribution", """SELECT quantile_cont(f,[0.05,0.25,0.5,0.75,0.95]) q, count(*) pairs FROM (SELECT ob, bb, quantile_cont(d,0.1) f FROM c JOIN bk s ON s.b=ob JOIN bk r ON r.b=bb WHERE NOT s.slow AND NOT r.slow GROUP BY 1,2 HAVING count(*)>=30)""")
q("L6 share of banks that are slow, by bank size fifth", "SELECT ntile5, round(avg(slow::int),3) slow_share, count(*) banks FROM (SELECT slow, ntile(5) OVER (ORDER BY n) ntile5 FROM bk) GROUP BY 1 ORDER BY 1")
