"""Decide between the two route models on every route shape (sequence of visible banks X and masks M between the two end banks).
Model J (Junonn/MASTER): middle slots ~ Geometric(p); each slot masked with prob q.
Model C (Chee Keat/Zixin Tab 24): visible middle banks ~ Geometric(a); each link marked with prob r; each mark extended by one more '...' with prob s, repeatedly."""
import math, collections
from _db import con

rows = con.execute("""SELECT pat, count(*) n FROM (SELECT regexp_replace(regexp_replace(array_to_string(string_split(BIC8_PATH,';')[2:-2], ','), '[^,.]{8}', 'X', 'g'), '\\.\\.\\.', 'M', 'g') raw FROM p),
  LATERAL (SELECT replace(raw, ',', '') pat) GROUP BY 1""").fetchall()
obs = {(r[0] or ''): r[1] for r in rows}
N = sum(obs.values())
print(f"route shapes: {len(obs)}, payments: {N:,}")

def logp_J(pat, p, q):
    m = len(pat); h = pat.count('M'); v = m - h
    return math.log(1 - p) + m * math.log(p) + h * math.log(q) + v * math.log(1 - q)

def runs(pat):
    """split a pattern into links: between consecutive visible banks (and ends) count the masks."""
    out, k = [], 0
    for ch in pat:
        if ch == 'M': k += 1
        else: out.append(k); k = 0
    out.append(k)
    return out  # one entry per link, value = number of '...' on that link

def logp_C(pat, a, r, s):
    links = runs(pat); v = len(links) - 1
    lp = math.log(1 - a) + v * math.log(a)
    for k in links:
        lp += math.log(1 - r) if k == 0 else math.log(r) + (k - 1) * math.log(s) + math.log(1 - s)
    return lp

def ll(f, *th): return sum(n * f(pat, *th) for pat, n in obs.items())

def fit(f, start, bounds):
    th = list(start)
    for _ in range(60):                       # coordinate search, shrinking steps
        for i in range(len(th)):
            step = (bounds[i][1] - bounds[i][0]) * 0.02
            for _ in range(40):
                best = ll(f, *th); moved = False
                for d in (step, -step):
                    t2 = th[:]; t2[i] = min(max(th[i] + d, bounds[i][0]), bounds[i][1])
                    v2 = ll(f, *t2)
                    if v2 > best: th, best, moved = t2, v2, True
                if not moved: step /= 2
                if step < 1e-7: break
    return th, ll(f, *th)

def chi2(f, th, min_exp=5):
    c, df = 0.0, 0
    for pat, n in obs.items():
        e = N * math.exp(f(pat, *th))
        if e >= min_exp: c += (n - e) ** 2 / e; df += 1
    return c, df

J_fixed = ll(logp_J, 0.4, 0.125)
C_fixed = ll(logp_C, 1 / math.e, 0.05, 0.05)
Jth, J_fit = fit(logp_J, [0.4, 0.125], [(0.3, 0.5), (0.08, 0.2)])
Cth, C_fit = fit(logp_C, [0.368, 0.05, 0.05], [(0.3, 0.45), (0.02, 0.1), (0.01, 0.2)])
print("\n### Log-likelihood on all route shapes (higher is better)")
print(f"J fixed (p=0.4, q=1/8):            {J_fixed:,.1f}")
print(f"C fixed (a=1/e, r=5%, s=5%):       {C_fixed:,.1f}")
print(f"J fitted p={Jth[0]:.5f} q={Jth[1]:.5f}:  {J_fit:,.1f}   (2 parameters)")
print(f"C fitted a={Cth[0]:.5f} r={Cth[1]:.5f} s={Cth[2]:.5f}: {C_fit:,.1f}   (3 parameters)")
print(f"Fixed-constant difference C - J: {C_fixed - J_fixed:,.1f} log units")
print(f"Fitted difference C - J:         {C_fit - J_fit:,.1f} log units (C has one extra parameter; AIC needs > 1)")
for name, f, th in [("J fixed", logp_J, (0.4, 0.125)), ("C fixed", logp_C, (1 / math.e, 0.05, 0.05)), ("J fitted", logp_J, Jth), ("C fitted", logp_C, Cth)]:
    c, df = chi2(f, th)
    print(f"chi-square {name}: {c:,.1f} on {df} cells")

print("\n### Shapes where the two fixed models disagree most (observed vs expected)")
diffs = []
for pat, n in obs.items():
    eJ = N * math.exp(logp_J(pat, 0.4, 0.125)); eC = N * math.exp(logp_C(pat, 1 / math.e, 0.05, 0.05))
    if max(eJ, eC) >= 50: diffs.append((abs(eJ - eC) / math.sqrt(max(n, 1)), pat or '(direct)', n, round(eJ), round(eC)))
for d in sorted(diffs, reverse=True)[:12]:
    print(f"{d[1]:>8} observed {d[2]:>9,}  J {d[3]:>9,}  C {d[4]:>9,}")
