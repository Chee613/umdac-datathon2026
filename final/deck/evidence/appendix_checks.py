"""Re-computes every number used on the five Q&A appendix slides from the full 10M real dataset.

Run from the repo root:   python final/deck/evidence/appendix_checks.py [amount|fx|mirror|fraud ...]
Writes final/deck/evidence/appendix_checks.json (merged per section) and prints a readable log.

Sections
  amount : medians by party pair, within-bank business multipliers, per-country bank-tier clustering
  fx     : EUR 20 Jun 2023 ladder, scale test, daily FX changes (KS tests), non-circular midnight test
  mirror : customer-number blocks, IBAN check digits = n mod 97, mirror formula comparison
  fraud  : romance scam sequences, swaps and rounding vs normal payments, duplicate groups
"""
import json
import math
import os
import sys
from pathlib import Path

import duckdb
import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[3]
PQ = (ROOT / "data" / "payments.parquet").as_posix()
OUT = Path(__file__).with_name("appendix_checks.json")

con = duckdb.connect()
con.execute("SET threads TO 8; SET memory_limit='10GB';")
con.execute(f"""CREATE VIEW p AS SELECT *, coalesce(ANOMALY_TYPE,'NONE') anom,
  substr(ORDERING_BIC8,5,2) o_cc, split_part(BIC8_PATH,';',1) h1 FROM '{PQ}'""")
res = json.loads(OUT.read_text()) if OUT.exists() else {}


def rows(sql):
    return con.execute(sql).fetchall()


def say(k, v):
    print(f"{k}: {v}")
    return v


# --------------------------------------------------------------------------- amount
def amount():
    r = {}
    print("\n=== AMOUNT ===")
    med = rows("""SELECT ORDERING_TYPE||'->'||BENEFICIARY_TYPE pr, count(*), median(USD_AMOUNT),
                  median(USD_AMOUNT) FILTER (anom='NONE') FROM p GROUP BY 1 ORDER BY 1""")
    r["median_by_pair"] = {k: {"n": n, "median_all": m, "median_normal": mn} for k, n, m, mn in med}
    say("median USD by pair (all rows / normal rows)", r["median_by_pair"])

    # Controlled comparison: inside the SAME ordering bank (same country, same tier), normal rows,
    # gap in mean ln(USD) between each party pair and C->C, averaged over banks (weight = smaller cell)
    con.execute("""CREATE TEMP TABLE cell AS SELECT ORDERING_BIC8 b, ORDERING_TYPE ot, BENEFICIARY_TYPE bt,
                   count(*) n, avg(ln(USD_AMOUNT)) m FROM p WHERE anom='NONE' AND USD_AMOUNT>0 GROUP BY 1,2,3""")
    ctrl = {}
    for ot, bt in (("B", "C"), ("C", "B"), ("B", "B")):
        g, w, nb = rows(f"""SELECT sum((x.m-c.m)*least(x.n,c.n))/sum(least(x.n,c.n)), sum(least(x.n,c.n)), count(*)
              FROM cell x JOIN cell c ON c.b=x.b AND c.ot='C' AND c.bt='C'
              WHERE x.ot='{ot}' AND x.bt='{bt}' AND x.n>=30 AND c.n>=30""")[0]
        ctrl[f"{ot}->{bt}"] = {"ln_gap_vs_CC": g, "multiplier": math.exp(g), "banks": nb}
    r["within_bank_gap"] = ctrl
    say("within-bank ln gap vs C->C", ctrl)

    # Bank tiers, same method as final/generator/build_ref/build_world_ref.py (Amount tier & alpha_low):
    # bank residual = mean(ln USD - 2*[sender B] - 2*[receiver B]) on normal rows, banks with >= 15 payments;
    # per country with >= 8 such banks: 2-means; accept when the gap is 0.55..1.45 ln.
    # Main cut: banks with >= 300 normal payments (bank mean known to ~±0.12 ln), countries with >= 15 such banks.
    # Smaller banks add sampling noise that widens the gap; the grid below shows the gap settles at ~1.00.
    bk_all = rows("""SELECT ORDERING_BIC8, o_cc, count(*) n,
                 avg(ln(USD_AMOUNT) - 2*(ORDERING_TYPE='B')::INT - 2*(BENEFICIARY_TYPE='B')::INT) res,
                 avg((ORDERING_TYPE='B')::INT) biz
                 FROM p WHERE anom='NONE' AND USD_AMOUNT>0 GROUP BY 1,2 HAVING count(*)>=15""")
    grid = []
    for minpay, minb in ((15, 8), (300, 8), (300, 15), (1000, 8), (1500, 15)):
        g_, nb_, nh_ = [], 0, 0
        byg = {}
        for b, cc, n, rs, biz in bk_all:
            if n >= minpay:
                byg.setdefault(cc, []).append(rs)
        for cc, v in byg.items():
            v = np.array(v)
            if len(v) < minb:
                continue
            c0, c1 = np.percentile(v, 25), np.percentile(v, 75)
            for _ in range(30):
                l_ = (np.abs(v - c1) < np.abs(v - c0)).astype(int)
                if l_.sum() in (0, len(v)):
                    break
                c0, c1 = v[l_ == 0].mean(), v[l_ == 1].mean()
            g_.append(c1 - c0); nb_ += len(v); nh_ += int(l_.sum())
        grid.append({"min_payments": minpay, "min_banks": minb, "countries": len(g_), "mean_gap": float(np.mean(g_)),
                     "sd_gap": float(np.std(g_, ddof=1)), "high_share": nh_ / nb_, "banks": nb_})
    r["tier_grid"] = grid
    say("tier robustness grid", grid)
    by = {}
    for b, cc, n, rs, biz in bk_all:
        if n >= 300:
            by.setdefault(cc, []).append((b, n, rs, biz))
    gaps, accepted, hist_dev, tier_rows, rejected = {}, 0, [], [], []
    for cc, items in by.items():
        v = np.array([x[2] for x in items])
        if len(v) < 15:
            continue
        c0, c1 = np.percentile(v, 25), np.percentile(v, 75)
        for _ in range(30):
            lbl = (np.abs(v - c1) < np.abs(v - c0)).astype(int)
            if lbl.sum() in (0, len(v)):
                break
            c0, c1 = v[lbl == 0].mean(), v[lbl == 1].mean()
        gap = c1 - c0
        if 0.55 < gap < 1.45:
            gaps[cc] = {"banks": len(v), "gap": float(gap), "high": int(lbl.sum())}
            hist_dev += list(v - c0)
            for (b, n, rs, biz), l in zip(items, lbl):
                tier_rows.append((cc, int(l), math.log(n), biz))
        else:
            rejected.append((cc, len(v), float(gap)))
    g = np.array([x["gap"] for x in gaps.values()])
    nb = sum(x["banks"] for x in gaps.values())
    nh = sum(x["high"] for x in gaps.values())
    r["tiers"] = {"countries": len(gaps), "mean_gap_ln": float(g.mean()), "sd_gap_ln": float(g.std(ddof=1)),
                  "min_gap": float(g.min()), "max_gap": float(g.max()), "banks": nb, "high_banks": nh,
                  "high_share": nh / nb, "countries_rejected": rejected}
    say("tiers", {k: v for k, v in r["tiers"].items() if k != "countries_rejected"})
    say("countries with >=8 banks not split", rejected)
    hd = np.array(hist_dev)
    edges = np.arange(-0.5, 1.55, 0.1)
    r["tier_hist"] = {"edges": [round(float(x), 2) for x in edges], "counts": np.histogram(hd, edges)[0].tolist()}
    say("histogram of bank residual minus its country's low-tier centre", r["tier_hist"])
    # Does bank size or business share explain the tier? within-country comparison
    t = np.array([(x[1], x[2], x[3]) for x in tier_rows])
    cc_arr = np.array([x[0] for x in tier_rows])
    dz = {"lnsize": [], "biz": []}
    for cc in set(cc_arr):
        m = cc_arr == cc
        for j, k in ((1, "lnsize"), (2, "biz")):
            col = t[m, j]
            dz[k] += list(col - col.mean())
    lab = np.concatenate([t[cc_arr == cc, 0] for cc in set(cc_arr)])
    r["tier_vs"] = {k: float(np.corrcoef(lab, np.array(v))[0, 1]) for k, v in dz.items()}
    say("corr(tier, within-country ln size / business share)", r["tier_vs"])
    res["amount"] = r


# --------------------------------------------------------------------------- fx
ROUND = [1, 1.5, 2, 2.5, 3, 4, 5, 7.5]


def fold(x):
    """Divide a ratio of two round amounts out: return the residual nearest 1 (daily moves are < 1.5%)."""
    best = x
    for k in range(-7, 8):
        for a in ROUND:
            for b in ROUND:
                y = x / (a / b * 10 ** k)
                if abs(math.log(y)) < abs(math.log(best)):
                    best = y
    return best


def fx():
    r = {}
    print("\n=== FX ===")
    # 1. EUR on 20 Jun 2023 (UTC): the most repeated USD amounts
    d0 = 1687219200  # 2023-06-20 00:00 UTC
    lad = rows(f"""SELECT USD_AMOUNT, count(*) n FROM p WHERE CURRENCY_CODE='EUR' AND anom='NONE'
                   AND EPOCH_SECONDS>={d0} AND EPOCH_SECONDS<{d0 + 86400} GROUP BY 1 ORDER BY 2 DESC LIMIT 8""")
    tot = rows(f"SELECT count(*) FROM p WHERE CURRENCY_CODE='EUR' AND EPOCH_SECONDS>={d0} AND EPOCH_SECONDS<{d0 + 86400}")[0][0]
    r["eur_20jun_ladder"] = {"payments": tot, "top": lad}
    say("EUR 2023-06-20 top USD amounts", r["eur_20jun_ladder"])
    base = sorted(a for a, _ in lad[:3])[0]
    rate = base / 10 ** math.floor(math.log10(base))
    r["eur_20jun_rate_mantissa_from_ladder"] = rate
    # 2. Scale: the right scale is the largest one at which ~38% of local amounts are whole numbers
    #    with all ten last digits; a scale 10x too small makes every whole amount end in 0.
    amts = np.array([a for (a,) in rows(f"""SELECT USD_AMOUNT FROM p WHERE CURRENCY_CODE='EUR' AND anom='NONE'
                   AND EPOCH_SECONDS>={d0} AND EPOCH_SECONDS<{d0 + 86400} AND USD_AMOUNT BETWEEN 20 AND 50000""")])
    # the most precise rung (x 100,000) gives the rate to 7 significant digits
    big = max(a for a, _ in lad[:6])
    rate = big / 10 ** math.floor(math.log10(big))
    r["eur_20jun_rate_mantissa_from_ladder"] = rate
    sc = {}
    for k in (-1, 0, 1):
        rt = rate * 10 ** k
        lr = np.round(amts / rt)
        whole = (np.abs(np.round(lr * rt, 2) - amts) < 0.006) & (lr >= 1)
        last = (lr[whole] % 10).astype(int)
        sc[f"{rt:.7g}"] = {"whole_share": float(whole.mean()),
                           "last_digit_shares_of_whole": np.bincount(last, minlength=10).round().tolist(),
                           "last_digit_0_share_of_whole": float((last == 0).mean()) if whole.any() else None}
    r["eur_scale_test"] = sc
    say("EUR scale test (rate -> share whole, share of whole ending in 0)", sc)
    # 3. daily rate series per currency from the daily modal USD amount, folded to remove the round ratio
    top = [c for (c,) in rows("SELECT CURRENCY_CODE FROM p WHERE CURRENCY_CODE<>'USD' GROUP BY 1 ORDER BY count(*) DESC LIMIT 12")]
    ch_all, per = [], {}
    for c in top:
        md = rows(f"""SELECT EPOCH_SECONDS//86400 d, mode(USD_AMOUNT) m, max(cnt) FROM (
                        SELECT EPOCH_SECONDS, USD_AMOUNT, count(*) OVER (PARTITION BY EPOCH_SECONDS//86400, USD_AMOUNT) cnt
                        FROM p WHERE CURRENCY_CODE='{c}' AND anom='NONE') GROUP BY 1 HAVING max(cnt)>=5 ORDER BY 1""")
        ch = []
        for (d1, m1, _), (d2, m2, _) in zip(md, md[1:]):
            if d2 == d1 + 1:
                ch.append(fold(m2 / m1) - 1)
        ch = np.array(ch)
        per[c] = {"changes": len(ch), "sd_pct": float(ch.std(ddof=1) * 100), "max_abs_pct": float(np.abs(ch).max() * 100)}
        ch_all += list(ch)
    ch = np.array(ch_all)
    sdu = 0.015 / math.sqrt(3)
    r["daily_change"] = {
        "currencies": per, "n": len(ch), "sd_pct": float(ch.std(ddof=1) * 100), "theory_sd_uniform_pct": sdu * 100,
        "max_abs_pct": float(np.abs(ch).max() * 100),
        "ks_uniform_p": float(stats.kstest(ch, "uniform", args=(-0.015, 0.03)).pvalue),
        "ks_normal_p": float(stats.kstest(ch, "norm", args=(0, ch.std(ddof=1))).pvalue),
        "hist_edges_pct": [round(x, 2) for x in np.arange(-1.8, 1.81, 0.3)],
    }
    r["daily_change"]["hist_counts"] = np.histogram(ch * 100, np.arange(-1.8, 1.81, 0.3))[0].tolist()
    eur = None
    for c in top:
        pass
    say("daily changes", {k: v for k, v in r["daily_change"].items() if k != "currencies"})
    say("per currency", per)
    # 4. Midnight test, NOT circular: each day's rate comes only from EUR 100,000 payments made 02:00-22:00 UTC;
    #    tested payments are those made 23:00-01:00 UTC, which never enter the rate estimate.
    con.execute("""CREATE TEMP TABLE fxr AS SELECT EPOCH_SECONDS e, EPOCH_SECONDS//86400 dy, EPOCH_SECONDS%86400 s,
                   USD_AMOUNT u FROM p WHERE CURRENCY_CODE='EUR' AND anom='NONE' AND USD_AMOUNT BETWEEN 105000 AND 125000""")
    # a day's rate needs >= 3 identical EUR 100,000 payments between 02:00 and 22:00 UTC; this drops only
    # 30 Apr 2023, the first, partial day (data starts 11:22 UTC), whose band has no repeated value in that window
    base_sql = """WITH m AS (SELECT dy, u FROM (SELECT dy, u, count(*) n, row_number() OVER (PARTITION BY dy ORDER BY count(*) DESC, u) rk
                    FROM fxr WHERE s BETWEEN 7200 AND 79200 GROUP BY dy, u) WHERE rk=1 AND n>=3),
      t AS (SELECT f.e, f.s, f.u, m0.u same_day, m1.u other_day FROM fxr f JOIN m m0 ON m0.dy=f.dy
            JOIN m m1 ON m1.dy = CASE WHEN f.s>=82800 THEN f.dy+1 ELSE f.dy-1 END
            WHERE (f.s>=82800 OR f.s<3600) AND m0.u<>m1.u AND f.u IN (m0.u, m1.u))"""
    mid = rows(base_sql + " SELECT count(*), count(*) FILTER (u=same_day), count(*) FILTER (u=other_day) FROM t")[0]
    odd = rows(base_sql + " SELECT e, s, u, same_day, other_day FROM t WHERE u=other_day")
    r["midnight"] = {"tested_eur100k_near_midnight": mid[0], "utc_day_rate": mid[1], "other_day_rate": mid[2], "other_day_rows": odd,
                     "method": "EUR 100,000 rate per UTC day = modal USD amount (105k-125k band) from 02:00-22:00 UTC payments only; "
                               "tested: 23:00-01:00 UTC payments whose USD amount equals exactly (to the cent) either neighbouring day's value"}
    say("midnight (non-circular)", r["midnight"])
    res["fx"] = r


# --------------------------------------------------------------------------- mirror
def mirror():
    r = {}
    print("\n=== MIRROR ===")
    IB = "regexp_matches({c},'^_FAKE_[A-Z]{{2}}[0-9]{{2}}[0-9]{{4}}[0-9]+$')"
    for side in ("ORDERING", "BENEFICIARY"):
        a = f"{side}_ACCOUNT"
        k = rows(f"""SELECT count(*), count(*) FILTER (TRY_CAST(substr(a,7+2,2) AS INT) = TRY_CAST(substr(a,15) AS BIGINT) % 97)
                     FROM (SELECT DISTINCT {a} a FROM p WHERE {IB.format(c=a)})""")[0]
        r[f"iban_check_{side.lower()}"] = {"accounts": k[0], "check_digits_eq_n_mod_97": k[1]}
    say("IBAN check digits = n mod 97", {k: v for k, v in r.items()})
    for side in ("ORDERING", "BENEFICIARY"):
        a = f"{side}_ACCOUNT"
        k = rows(f"""WITH s AS (SELECT DISTINCT {a} a, TRY_CAST(substr({a},15) AS BIGINT) n FROM p WHERE {IB.format(c=a)})
                     SELECT count(*), count(DISTINCT n), (SELECT count(*) FROM (SELECT n FROM s GROUP BY n HAVING count(*)>1)),
                     (SELECT max(k) FROM (SELECT count(*) k FROM s GROUP BY n)) FROM s""")[0]
        r[f"numbers_vs_accounts_{side.lower()}"] = {"iban_accounts": k[0], "distinct_numbers": k[1], "numbers_on_2plus_accounts": k[2], "max_accounts_per_number": k[3]}
    say("customer numbers vs accounts", {k: v for k, v in r.items() if k.startswith("numbers")})
    n = rows("""SELECT count(DISTINCT ORDERING_ACCOUNT), count(DISTINCT BENEFICIARY_ACCOUNT),
                (SELECT count(*) FROM (SELECT ORDERING_ACCOUNT FROM p UNION SELECT BENEFICIARY_ACCOUNT FROM p)) FROM p""")[0]
    r["distinct_accounts"] = {"senders": n[0], "receivers": n[1], "either_role": n[2]}
    say("distinct accounts", r["distinct_accounts"])
    # country blocks (IBAN senders, readable number): alphabetical, no overlap
    blk = rows(f"""SELECT o_cc, min(n), max(n), count(*) FROM (SELECT DISTINCT o_cc, TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT) n
                   FROM p WHERE {IB.format(c='ORDERING_ACCOUNT')}) GROUP BY 1 HAVING count(*)>=100 ORDER BY 2""")
    r["iban_sender_blocks"] = [{"cc": c, "lo": lo, "hi": hi, "accounts": k} for c, lo, hi, k in blk]
    inv = sum(1 for a, b in zip(blk, blk[1:]) if b[0] < a[0])
    ov = sum(1 for a, b in zip(blk, blk[1:]) if b[1] <= a[2])
    r["iban_block_checks"] = {"countries": len(blk), "inversions": inv, "overlaps": ov}
    say("IBAN sender blocks", r["iban_block_checks"])
    ch = [b for b in blk if b[0] in ("CH", "UA")]
    say("CH / UA blocks", ch)
    res["mirror"] = r


# --------------------------------------------------------------------------- fraud
def fraud():
    r = {}
    print("\n=== FRAUD ===")
    con.execute("""CREATE TEMP TABLE rom AS SELECT ORDERING_ACCOUNT a, EPOCH_SECONDS e, USD_AMOUNT u, CURRENCY_CODE c, ORDERING_BIC8 ob, h1,
                   BENEFICIARY_ACCOUNT ba FROM p WHERE anom='ROMANCE_SCAM'""")
    v = rows("SELECT count(*), count(DISTINCT a), count(DISTINCT (a, ba)) FROM rom")[0]
    r["romance"] = {"rows": v[0], "victims": v[1], "victim_mule_pairs": v[2]}
    ln = rows("SELECT k, count(*) FROM (SELECT a, count(*) k FROM rom GROUP BY 1) GROUP BY 1 ORDER BY 1")
    r["romance"]["sequence_lengths"] = dict(ln)
    seq = rows("SELECT a, list(u ORDER BY e) FROM rom GROUP BY 1")
    ratios = [b / a for _, s in seq for a, b in zip(s, s[1:]) if a > 0]
    lr = np.log(ratios)
    r["romance"]["step_ratio_median"] = float(np.median(ratios))
    r["romance"]["step_ratio_geo_mean"] = float(math.exp(lr.mean()))
    r["romance"]["share_steps_up"] = float((np.array(ratios) > 1).mean())
    alone = rows("""SELECT count(*), count(*) FILTER (other=0) FROM (SELECT r.a, (SELECT count(*) FROM p WHERE p.ORDERING_ACCOUNT=r.a AND p.anom<>'ROMANCE_SCAM') other
                    FROM (SELECT DISTINCT a FROM rom) r)""")[0]
    alone_any = rows("""WITH v AS (SELECT DISTINCT a FROM rom),
        o AS (SELECT ORDERING_ACCOUNT x FROM p WHERE anom<>'ROMANCE_SCAM' UNION ALL SELECT BENEFICIARY_ACCOUNT FROM p)
        SELECT count(*) FILTER (x IS NULL) FROM v LEFT JOIN (SELECT DISTINCT x FROM o) ON x=a""")[0]
    r["romance"]["victims_no_other_sent"] = alone[1]
    r["romance"]["victims_no_other_any_role"] = alone_any[0]
    say("romance", r["romance"])
    # sender-bank swap: the named ordering bank is not the first bank of the route
    sw = rows("""SELECT anom='ROMANCE_SCAM' rom, count(*), avg((ORDERING_BIC8<>h1)::INT),
                 avg((USD_AMOUNT=floor(USD_AMOUNT))::INT) FILTER (CURRENCY_CODE='USD'), count(*) FILTER (CURRENCY_CODE='USD')
                 FROM p WHERE anom IN ('NONE','ROMANCE_SCAM') GROUP BY 1 ORDER BY 1""")
    r["romance_vs_normal"] = {("romance" if k else "normal"): {"rows": n, "sender_swap_share": s, "usd_whole_share": w, "usd_rows": nu}
                              for k, n, s, w, nu in sw}
    rs = rows("SELECT count(*) FILTER (ORDERING_BIC8<>h1) FROM p WHERE anom='ROMANCE_SCAM'")[0][0]
    r["romance_vs_normal"]["romance"]["sender_swaps"] = rs
    say("romance vs normal", r["romance_vs_normal"])
    # duplicates
    dg = rows("""SELECT k, count(*) FROM (SELECT count(*) k FROM p WHERE anom='DUPLICATE_PAYMENT'
                 GROUP BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT) GROUP BY 1 ORDER BY 1""")
    span = rows("""SELECT max(s), median(s) FROM (SELECT max(EPOCH_SECONDS)-min(EPOCH_SECONDS) s FROM p WHERE anom='DUPLICATE_PAYMENT'
                   GROUP BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT HAVING count(*)>1)""")[0]
    same = rows("""SELECT count(*) FILTER (np=1 AND nd=1 AND nc=1) , count(*) FROM (SELECT count(DISTINCT BIC8_PATH) np, count(DISTINCT TOTAL_DURATION) nd,
                   count(DISTINCT CURRENCY_CODE) nc FROM p WHERE anom='DUPLICATE_PAYMENT' GROUP BY ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, USD_AMOUNT)""")[0]
    twin = rows("""WITH d AS (SELECT DISTINCT ORDERING_ACCOUNT oa, BENEFICIARY_ACCOUNT ba, USD_AMOUNT u FROM p WHERE anom='DUPLICATE_PAYMENT')
                   SELECT count(*) FROM d JOIN p ON p.ORDERING_ACCOUNT=d.oa AND p.BENEFICIARY_ACCOUNT=d.ba AND p.USD_AMOUNT=d.u AND p.anom='NONE'""")[0][0]
    r["duplicates"] = {"group_sizes": dict(dg), "rows": sum(k * c for k, c in dg), "groups": sum(c for _, c in dg),
                       "max_span_s": span[0], "median_span_s": span[1], "groups_same_path_duration_currency": same[0],
                       "unlabelled_rows_matching_a_group": twin}
    say("duplicates", r["duplicates"])
    cnt = rows("SELECT anom, count(*) FROM p WHERE anom<>'NONE' GROUP BY 1 ORDER BY 2 DESC")
    r["anomaly_counts"] = dict(cnt)
    say("anomaly counts", r["anomaly_counts"])
    res["fraud"] = r


if __name__ == "__main__":
    want = sys.argv[1:] or ["amount", "fx", "mirror", "fraud"]
    for w in want:
        globals()[w]()
        OUT.write_text(json.dumps(res, indent=1, default=str))
    print("\nwrote", OUT)
