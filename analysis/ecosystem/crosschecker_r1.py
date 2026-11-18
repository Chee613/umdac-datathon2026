"""
Cross-Checker & Rubric Auditor Round 1 Script
Scans google_doc.txt and all repo markdown reports for conflicts, open items,
Q&A/Workshop rules, and external-data compliance risks, and runs targeted
10M-row DuckDB cross-station consistency audits.
"""
import os
import re
import sys
import time
import duckdb
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from _db import con

GOOGLE_DOC = r"C:\Users\Chee\.gemini\antigravity\brain\76c43db0-f4eb-433e-b076-460f32105d06\scratch\google_doc.txt"
OUT_PATH = os.path.join(os.path.dirname(__file__), "out", "crosschecker_r1.txt")
os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)


def log(f, msg=""):
    f.write(msg + "\n")
    f.flush()


def scan_google_doc(f):
    log(f, "=" * 80)
    log(f, "SECTION 1: GOOGLE DOC TAB MAP, OPEN ITEMS, QNA & WORKSHOP AUDIT")
    log(f, "=" * 80)
    with open(GOOGLE_DOC, "r", encoding="utf-8", errors="replace") as gd:
        text = gd.read()
    log(f, f"Google Doc length: {len(text):,} chars")

    # Find tab boundaries (look for === TAB or similar markers)
    lines = text.splitlines()
    log(f, f"Total lines: {len(lines):,}")
    tab_hits = []
    for i, line in enumerate(lines):
        if re.match(r"^={3,}.*|^#{1,3}\s+TAB|^TAB\s+\d+|^\s*---\s*TAB", line, re.I) or "=== " in line[:10]:
            tab_hits.append((i + 1, line[:120]))
    log(f, f"\nDetected structural/tab headers ({len(tab_hits)}):")
    for ln, txt in tab_hits[:80]:
        log(f, f"  L{ln:5d}: {txt}")

    # Search for key topics & potential conflicts in Google Doc
    keywords = {
        "Open items / unresolved": r"(open item|unresolved|still open|unknown|未解|待验证|open question)",
        "Currency jurisdiction / clearing": r"(jurisdiction|clearing|middle bank|impos|route.*curren|USD.*US bank)",
        "Covered delay attachment": r"(covered.*(delay|minute|0.?10|link|pair|hop)|333\s*s|600\s*s)",
        "Slow bank distribution / tiers": r"(gamma|weibull|log.?normal|fast bank|slow bank|medium tier|2\s*s|13\s*s|27\s*min)",
        "Amount formula / residual / ICC / account RE": r"(tier.*2\.4|2\.70|bank tier|account.*(effect|random|personality|ICC)|sigma.*2\.0|receiver.*amount)",
        "Non-IBAN / mirror / seeding": r"(non.?iban|mirror|999,?999|seeding|first customer|0000|foreign.*bank)",
        "Fat finger / duplicate / CEO / recall / mule": r"(fat.?finger|10\^|decimal|duplicate.*(race|spouse|business|consumer)|ceo.*(5\.7|5\.5|cluster|low.?tier)|recall|mule.*(1,?068|1,?360|441|615))",
        "FX walk / peg / midnight / rollover": r"(random walk|1\.5%|pegged|HKD|AED|SAR|midnight|rollover|UTC)",
        "Calendar / weekly 50k / DST / timezone": r"(50,?000|multinomial|January|UTC\+10|UTC\+11|AEDT|step function|weekday.*19)",
        "External data / GDP / population / APA / Q&A": r"(GDP|population|World Bank|UN |IANA|ISO 9362|APA|external|outside data|Q&A|QNA|judge|rubric)",
    }

    log(f, "\n--- KEYWORD HIT COUNTS & REPRESENTATIVE EXCERPTS IN GOOGLE DOC ---")
    for label, pat in keywords.items():
        rx = re.compile(pat, re.I)
        matches = [(i + 1, ln.strip()) for i, ln in enumerate(lines) if rx.search(ln)]
        log(f, f"\n[{label}] -> {len(matches)} line hits")
        # Print up to 12 diverse lines spread across the file
        step = max(1, len(matches) // 12)
        for ln, txt in matches[::step][:12]:
            log(f, f"  L{ln:5d}: {txt[:160]}")

    # Extract QNA and Workshop sections specifically if present
    for marker in ["QNA", "Q&A", "Keytakeway", "Workshop", "Open items", "MASTER", "Tab 25", "Tab 24"]:
        hits = [i for i, ln in enumerate(lines) if marker.lower() in ln.lower() and len(ln.strip()) < 100]
        log(f, f"\nMarker '{marker}' short-line occurrences: {len(hits)} -> lines {[h+1 for h in hits[:15]]}")

    # Dump QNA section and MASTER Open items if found
    for i, ln in enumerate(lines):
        if re.search(r"QNA|Keytakeway", ln, re.I) and ("===" in ln or len(ln.strip()) < 60):
            log(f, f"\n>>> EXTRACT AROUND L{i+1}: {ln.strip()}")
            for j in range(i, min(len(lines), i + 70)):
                if j > i and lines[j].startswith("==="):
                    break
                log(f, f"  L{j+1:5d}: {lines[j][:180]}")

    for i, ln in enumerate(lines):
        if re.search(r"open\s*items|未解|still open|disagree", ln, re.I) and len(ln.strip()) < 100:
            log(f, f"\n>>> OPEN-ITEMS EXTRACT AROUND L{i+1}: {ln.strip()}")
            for j in range(i, min(len(lines), i + 35)):
                if j > i and lines[j].startswith("==="):
                    break
                log(f, f"  L{j+1:5d}: {lines[j][:180]}")


def run_duckdb_crosschecks(f):
    t0 = time.time()
    log(f, "\n" + "=" * 80)
    log(f, "SECTION 2: 10M-ROW CROSS-STATION CONSISTENCY & EDGE-CASE AUDITS")
    log(f, "=" * 80)

    # Check 1: Exact CURRENCY_CONVERSION_COUNT vs visible-hop currency borders on ALL 10M rows
    log(f, "\n[C1] Station 4->5: CURRENCY_CONVERSION_COUNT vs visible-hop currency borders (ALL 10M rows)")
    rows = con.execute("""
        WITH cc_home AS (
            SELECT substr(ORDERING_BIC8, 5, 2) AS cc,
                   arg_max(CURRENCY_CODE, cnt) AS home_ccy
            FROM (
                SELECT ORDERING_BIC8, CURRENCY_CODE, count(*) AS cnt
                FROM p WHERE anom='NONE' AND ORDERING_BIC8 = split_part(BIC8_PATH, ';', 1)
                GROUP BY 1, 2
            )
            GROUP BY 1
        ),
        paths AS (
            SELECT BIC8_PATH,
                   CURRENCY_CONVERSION_COUNT AS conv,
                   CONTINUITY_QFLAG AS qflag,
                   count(*) AS n_rows
            FROM p
            GROUP BY 1, 2, 3
        ),
        exploded AS (
            SELECT row_number() OVER () AS rid,
                   BIC8_PATH, conv, qflag, n_rows,
                   list_filter(string_split(BIC8_PATH, ';'), lambda x: x <> '...') AS vis
            FROM paths
        ),
        adj AS (
            SELECT rid, conv, qflag, n_rows,
                   vis[i] AS b1, vis[i+1] AS b2
            FROM exploded,
                 LATERAL generate_series(1, len(vis) - 1) AS t(i)
        ),
        scored AS (
            SELECT a.rid, any_value(a.conv) AS conv, any_value(a.qflag) AS qflag, any_value(a.n_rows) AS n_rows,
                   sum(CASE WHEN h1.home_ccy <> h2.home_ccy THEN 1 ELSE 0 END) AS pred_conv,
                   max(CASE WHEN substr(a.b1,1,4)='0000' OR substr(a.b2,1,4)='0000' THEN 1 ELSE 0 END) AS has_0000
            FROM adj a
            LEFT JOIN cc_home h1 ON substr(a.b1, 5, 2) = h1.cc
            LEFT JOIN cc_home h2 ON substr(a.b2, 5, 2) = h2.cc
            GROUP BY a.rid
        )
        SELECT qflag,
               sum(n_rows) AS n,
               sum(CASE WHEN conv = pred_conv THEN n_rows ELSE 0 END) AS exact_match,
               round(100.0 * sum(CASE WHEN conv = pred_conv THEN n_rows ELSE 0 END) / sum(n_rows), 5) AS pct_match,
               sum(CASE WHEN conv <> pred_conv THEN n_rows ELSE 0 END) AS n_mismatch,
               sum(CASE WHEN conv <> pred_conv AND has_0000=1 THEN n_rows ELSE 0 END) AS mism_with_0000
        FROM scored
        GROUP BY 1 ORDER BY 1
    """).fetchall()
    for r in rows:
        log(f, f"  qflag={r[0]}: n={r[1]:,}, match={r[2]:,} ({r[3]}%), mismatch={r[4]:,} (with_0000={r[5]:,})")

    # Inspect mismatches if any
    mism = con.execute("""
        WITH cc_home AS (
            SELECT substr(ORDERING_BIC8, 5, 2) AS cc,
                   arg_max(CURRENCY_CODE, cnt) AS home_ccy
            FROM (
                SELECT ORDERING_BIC8, CURRENCY_CODE, count(*) AS cnt
                FROM p WHERE anom='NONE' AND ORDERING_BIC8 = split_part(BIC8_PATH, ';', 1)
                GROUP BY 1, 2
            )
            GROUP BY 1
        ),
        paths AS (
            SELECT BIC8_PATH, CURRENCY_CONVERSION_COUNT AS conv, count(*) AS n_rows
            FROM p GROUP BY 1, 2
        ),
        exploded AS (
            SELECT row_number() OVER () AS rid, BIC8_PATH, conv, n_rows,
                   list_filter(string_split(BIC8_PATH, ';'), lambda x: x <> '...') AS vis
            FROM paths
        ),
        adj AS (
            SELECT rid, BIC8_PATH, conv, n_rows,
                   vis[i] AS b1, vis[i+1] AS b2
            FROM exploded,
                 LATERAL generate_series(1, len(vis) - 1) AS t(i)
        ),
        scored AS (
            SELECT a.rid, any_value(a.BIC8_PATH) AS path, any_value(a.conv) AS conv, any_value(a.n_rows) AS n_rows,
                   sum(CASE WHEN h1.home_ccy <> h2.home_ccy THEN 1 ELSE 0 END) AS pred_conv
            FROM adj a
            LEFT JOIN cc_home h1 ON substr(a.b1, 5, 2) = h1.cc
            LEFT JOIN cc_home h2 ON substr(a.b2, 5, 2) = h2.cc
            GROUP BY a.rid
        )
        SELECT path, conv, pred_conv, n_rows FROM scored WHERE conv <> pred_conv ORDER BY n_rows DESC LIMIT 15
    """).fetchall()
    log(f, f"  Sample conversion mismatches ({len(mism)} shown):")
    for m in mism:
        log(f, f"    path={m[0]} | conv={m[1]} | pred={m[2]} | n_rows={m[3]}")

    # Check 2: Dual-role accounts & CID party-type consistency across Ordering vs Beneficiary
    log(f, "\n[C2] Station 0/2: Dual-Role Account & CID Party-Type Consistency (ALL 10M rows)")
    rows = con.execute("""
        WITH o_accts AS (
            SELECT ORDERING_ACCOUNT AS acct,
                   min(ORDERING_TYPE) AS o_type,
                   count(DISTINCT ORDERING_TYPE) AS o_ntypes,
                   min(ORDERING_BIC8) AS o_bic,
                   count(DISTINCT ORDERING_BIC8) AS o_nbics
            FROM p GROUP BY 1
        ),
        b_accts AS (
            SELECT BENEFICIARY_ACCOUNT AS acct,
                   min(BENEFICIARY_TYPE) AS b_type,
                   count(DISTINCT BENEFICIARY_TYPE) AS b_ntypes,
                   min(BENEFICIARY_BIC8) AS b_bic,
                   count(DISTINCT BENEFICIARY_BIC8) AS b_nbics
            FROM p GROUP BY 1
        )
        SELECT
            count(*) AS dual_accts,
            sum(CASE WHEN o.o_bic = b.b_bic THEN 1 ELSE 0 END) AS same_bic,
            sum(CASE WHEN o.o_type = b.b_type THEN 1 ELSE 0 END) AS same_type,
            sum(CASE WHEN o.o_type='B' AND b.b_type='B' THEN 1 ELSE 0 END) AS BB,
            sum(CASE WHEN o.o_type='B' AND b.b_type='C' THEN 1 ELSE 0 END) AS BC,
            sum(CASE WHEN o.o_type='C' AND b.b_type='B' THEN 1 ELSE 0 END) AS CB,
            sum(CASE WHEN o.o_type='C' AND b.b_type='C' THEN 1 ELSE 0 END) AS CC
        FROM o_accts o JOIN b_accts b ON o.acct = b.acct
    """).fetchall()
    log(f, f"  Exact same ACCOUNT string in both O and B: {rows[0]}")

    # Check using TRUE cid extraction: IBAN = right(acct, 14), non-IBAN = regexp_replace(acct, '[^0-9]', '', 'g')
    rows_true_cid = con.execute("""
        WITH o_cids AS (
            SELECT CASE WHEN length(ORDERING_ACCOUNT)=28 AND regexp_matches(ORDERING_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{20}$')
                        THEN cast(right(ORDERING_ACCOUNT, 14) AS BIGINT)
                        ELSE cast(regexp_replace(ORDERING_ACCOUNT, '[^0-9]', '', 'g') AS BIGINT) END AS cid,
                   min(ORDERING_TYPE) AS o_type,
                   count(DISTINCT ORDERING_TYPE) AS o_ntypes,
                   count(DISTINCT ORDERING_ACCOUNT) AS o_naccts
            FROM p GROUP BY 1
        ),
        b_cids AS (
            SELECT CASE WHEN length(BENEFICIARY_ACCOUNT)=28 AND regexp_matches(BENEFICIARY_ACCOUNT, '^_FAKE_[A-Z]{2}[0-9]{20}$')
                        THEN cast(right(BENEFICIARY_ACCOUNT, 14) AS BIGINT)
                        ELSE cast(regexp_replace(BENEFICIARY_ACCOUNT, '[^0-9]', '', 'g') AS BIGINT) END AS cid,
                   min(BENEFICIARY_TYPE) AS b_type,
                   count(DISTINCT BENEFICIARY_TYPE) AS b_ntypes,
                   count(DISTINCT BENEFICIARY_ACCOUNT) AS b_naccts
            FROM p GROUP BY 1
        )
        SELECT
            (SELECT count(*) FROM o_cids) AS n_o_cids,
            (SELECT sum(CASE WHEN o_ntypes>1 THEN 1 ELSE 0 END) FROM o_cids) AS o_mixed_cid,
            (SELECT count(*) FROM b_cids) AS n_b_cids,
            (SELECT sum(CASE WHEN b_ntypes>1 THEN 1 ELSE 0 END) FROM b_cids) AS b_mixed_cid,
            count(*) AS dual_cids,
            sum(CASE WHEN o.o_type = b.b_type THEN 1 ELSE 0 END) AS same_type_cid,
            round(100.0 * sum(CASE WHEN o.o_type = b.b_type THEN 1 ELSE 0 END) / count(*), 3) AS pct_same_type,
            sum(CASE WHEN o.o_type='B' AND b.b_type='B' THEN 1 ELSE 0 END) AS BB,
            sum(CASE WHEN o.o_type='B' AND b.b_type='C' THEN 1 ELSE 0 END) AS BC,
            sum(CASE WHEN o.o_type='C' AND b.b_type='B' THEN 1 ELSE 0 END) AS CB,
            sum(CASE WHEN o.o_type='C' AND b.b_type='C' THEN 1 ELSE 0 END) AS CC
        FROM o_cids o JOIN b_cids b ON o.cid = b.cid
    """).fetchall()
    log(f, f"  TRUE numeric CID (0..999,999) across O and B: {rows_true_cid[0]}")

    # Check 3: Quick diagnosis of USD rounded -0.183 ln downward shift BY DECADE (mag)
    log(f, "\n[C3] Station 3: Diagnosing USD Rounded -0.183 ln Shift BY MAGNITUDE & WITHIN-DECADE MEAN")
    rows_mag = con.execute("""
        SELECT
            floor(log10(USD_AMOUNT)) AS mag,
            count(*) AS n,
            round(100.0 * avg(CASE WHEN abs(USD_AMOUNT - round(USD_AMOUNT)) < 1e-9 THEN 1.0 ELSE 0.0 END), 3) AS whole_pct,
            round(avg(CASE WHEN abs(USD_AMOUNT - round(USD_AMOUNT)) >= 1e-9 THEN ln(USD_AMOUNT) - 2*(ORDERING_TYPE='B')::INT - 2*(BENEFICIARY_TYPE='B')::INT END), 4) AS mean_y_cents,
            round(avg(CASE WHEN abs(USD_AMOUNT - round(USD_AMOUNT)) < 1e-9 THEN ln(USD_AMOUNT) - 2*(ORDERING_TYPE='B')::INT - 2*(BENEFICIARY_TYPE='B')::INT END), 4) AS mean_y_whole,
            round(avg(CASE WHEN abs(USD_AMOUNT - round(USD_AMOUNT)) >= 1e-9 THEN ln(USD_AMOUNT) - floor(log10(USD_AMOUNT))*ln(10) END), 4) AS mant_ln_cents,
            round(avg(CASE WHEN abs(USD_AMOUNT - round(USD_AMOUNT)) < 1e-9 THEN ln(USD_AMOUNT) - floor(log10(USD_AMOUNT))*ln(10) END), 4) AS mant_ln_whole
        FROM p
        WHERE anom='NONE' AND CURRENCY_CODE='USD' AND substr(ORDERING_BIC8,5,2)='US' AND USD_AMOUNT >= 1
        GROUP BY 1 ORDER BY 1
    """).fetchall()
    log(f, "  mag | n | whole% | mean_y_cents | mean_y_whole | mant_ln_cents | mant_ln_whole | diff_mant_ln")
    for r in rows_mag:
        dm = (r[6] - r[5]) if (r[5] is not None and r[6] is not None) else 0.0
        log(f, f"  {int(r[0]):3d} | {r[1]:7,d} | {r[2]:6.3f}% | {str(r[3]):>12s} | {str(r[4]):>12s} | {str(r[5]):>13s} | {str(r[6]):>13s} | {dm:+.4f}")

    # Check exact rounding fraction across (ln_raw) quantiles? No, check USD_AMOUNT < 1 and >= 1, and check mantissa distribution!
    rows_sub1 = con.execute("""
        SELECT
            CASE WHEN USD_AMOUNT < 1 THEN '<1'
                 WHEN USD_AMOUNT < 10 THEN '1-10'
                 WHEN USD_AMOUNT < 100 THEN '10-100'
                 WHEN USD_AMOUNT < 1000 THEN '100-1k'
                 WHEN USD_AMOUNT < 10000 THEN '1k-10k'
                 WHEN USD_AMOUNT < 100000 THEN '10k-100k'
                 WHEN USD_AMOUNT < 1000000 THEN '100k-1M'
                 ELSE '>=1M' END AS band,
            count(*) AS n,
            round(100.0 * avg(CASE WHEN abs(USD_AMOUNT - round(USD_AMOUNT)) < 1e-9 THEN 1.0 ELSE 0.0 END), 3) AS whole_pct,
            round(100.0 * avg(CASE WHEN USD_AMOUNT = pow(10, floor(log10(USD_AMOUNT))) THEN 1.0 ELSE 0.0 END), 3) AS pct_1x10m,
            round(100.0 * avg(CASE WHEN USD_AMOUNT = 5*pow(10, floor(log10(USD_AMOUNT))) THEN 1.0 ELSE 0.0 END), 3) AS pct_5x10m
        FROM p
        WHERE anom='NONE' AND CURRENCY_CODE='USD' AND substr(ORDERING_BIC8,5,2)='US' AND USD_AMOUNT > 0
        GROUP BY 1
    """).fetchall()
    log(f, "\n  US-USD rounding rates by amount band:")
    for r in rows_sub1:
        log(f, f"    {r[0]:10s}: n={r[1]:7,d} | whole%={r[2]:6.3f}% | 1x10^m={r[3]:6.3f}% | 5x10^m={r[4]:6.3f}%")

    # Check 4: Special '0000XXXX' BICs — what are they? How many countries have ONLY 0000 BICs?
    log(f, "\n[C4] Station 0: Forensic Check of '0000XXXX' BICs")
    rows_0000 = con.execute("""
        WITH all_bics AS (
            SELECT ORDERING_BIC8 AS bic, count(*) AS o_tx FROM p GROUP BY 1
        ),
        by_cc AS (
            SELECT substr(bic, 5, 2) AS cc,
                   count(*) AS n_bics,
                   sum(CASE WHEN substr(bic,1,4)='0000' THEN 1 ELSE 0 END) AS n_0000,
                   min(substr(bic,1,4)) AS min_num,
                   max(substr(bic,1,4)) AS max_num
            FROM all_bics GROUP BY 1
        )
        SELECT
            count(*) AS total_cc,
            sum(CASE WHEN n_0000 > 0 THEN 1 ELSE 0 END) AS cc_with_0000,
            sum(CASE WHEN n_0000 = n_bics THEN 1 ELSE 0 END) AS cc_only_0000,
            sum(CASE WHEN n_0000 = 0 THEN 1 ELSE 0 END) AS cc_no_0000
        FROM by_cc
    """).fetchall()
    log(f, f"  Country summary for 0000-prefixed BICs: {rows_0000[0]}")
    sample_0000 = con.execute("""
        WITH all_bics AS (
            SELECT ORDERING_BIC8 AS bic, count(*) AS o_tx FROM p GROUP BY 1
        ),
        by_cc AS (
            SELECT substr(bic, 5, 2) AS cc,
                   count(*) AS n_bics,
                   sum(CASE WHEN substr(bic,1,4)='0000' THEN 1 ELSE 0 END) AS n_0000,
                   min(substr(bic,1,4)) AS min_num,
                   max(substr(bic,1,4)) AS max_num,
                   sum(o_tx) AS tot_tx
            FROM all_bics GROUP BY 1
        )
        SELECT * FROM by_cc WHERE n_0000 > 0 ORDER BY tot_tx DESC LIMIT 12
    """).fetchall()
    log(f, "  Top 12 countries with 0000-prefixed BICs (cc, n_bics, n_0000, min_num, max_num, tot_tx):")
    for r in sample_0000:
        log(f, f"    {r}")

    # Check 5: UTC date boundary vs FX rollover (93 UTC dates: 2023-04-30 .. 2023-07-31)
    log(f, "\n[C5] Station 1->6: UTC Boundary Dates (2023-04-30 & 2023-07-31) Row Counts & EUR FX Rates")
    rows_edge = con.execute("""
        SELECT strftime(to_timestamp(EPOCH_SECONDS), '%Y-%m-%d') AS utc_date,
               count(*) AS n_all,
               sum(CASE WHEN CURRENCY_CODE='EUR' THEN 1 ELSE 0 END) AS n_eur,
               min(strftime(to_timestamp(EPOCH_SECONDS), '%H:%M:%S')) AS min_t,
               max(strftime(to_timestamp(EPOCH_SECONDS), '%H:%M:%S')) AS max_t
        FROM p
        WHERE strftime(to_timestamp(EPOCH_SECONDS), '%Y-%m-%d') IN ('2023-04-30', '2023-05-01', '2023-07-30', '2023-07-31')
        GROUP BY 1 ORDER BY 1
    """).fetchall()
    for r in rows_edge:
        log(f, f"  {r[0]}: n_all={r[1]:7,d}, n_eur={r[2]:6,d}, time=[{r[3]}..{r[4]}]")

    log(f, f"\nDuckDB cross-checks finished in {time.time() - t0:.1f}s")


def main():
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        scan_google_doc(f)
        run_duckdb_crosschecks(f)
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
