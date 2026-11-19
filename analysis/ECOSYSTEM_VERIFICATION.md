# Independent re-test of MASTER_REFINED_RULES_FINAL.md (18 Nov)

Each claim in the ecosystem rulebook was re-run on all 10,000,000 rows with new code, not with the ecosystem's own scripts.
- Scripts: `34_check_ecosystem_claims.py`, `35_check_ecosystem_more.py`
- Outputs: `out/34_*.txt`, `out/35_*.txt`

The v2 deck and dashboard (`v2/`, rule data in `v2/rules.js`) now use the confirmed results. Superseded numbers were removed:
- 999,999 − n becomes 1,000,000 − n
- Gamma(2, 13.5 min) becomes Weibull(1.46, 1,792 s)
- 322,631 becomes 618,342 pairs
- 36,296 becomes 36,298
- the 0.028 KS threshold is no longer quoted

## Confirmed (now stated as rules)

| Claim | Our re-test |
|---|---|
| Payee profile = customer **1,000,000 − n** | Address country 100% (36,298, 0 misses); party type 100% (41,293, 0 misses). With 999,999 − n: 99.97% and 59%. |
| Slow-bank delays follow a **Weibull** law, not Gamma(2) | Weibull (shape 1.46, scale 1,792 s): KS 0.023, p = 0.14. Gamma(2): KS 0.040, p = 0.001. Free gamma: p = 0.007. |
| The 0–10 min extra sits on each visible **Covered link**, not on the payment's label | 3-bank all-fast routes with 0 / 1 / 2 Covered links: median 30–32 / 340–343 / 637 s, the same for Covered and Indirect labels. |
| Covered is keyed on the route's first and last bank | 618,342 pairs, 21,432 Covered (3.47%), 0 mixed. Named-bank key: 753,904 pairs, 20,247 mixed. |
| Rounding is a **floor** | Whole-dollar USD amounts sit 0.16–0.20 ln below unrounded ones in all 4 party pairs. |
| No account spending personality | ICC −0.002 (53,272 accounts, residual after bank and party types). |
| Non-IBAN accounts decode to the same customer blocks | 279,938 of 279,938 sender accounts in range; 228 countries; 0 overlaps; 0 alphabetical inversions. |
| Any route bank can impose its currency | 3-bank routes with 3 different home currencies (1.31M): first 90.7%, middle 4.12%, last 4.01%. |
| FX rate flips at UTC 00:00 | 849 of 849 EUR 100,000 payments in the hour around midnight carry their UTC day's rate. |
| Business and consumer duplicates share one timing law | Span vs U(0, 2 h): median 1.00 vs 0.84, Mann–Whitney p = 0.20. |
| One mule pool | 1,068 accounts, 28.46% business; 441 also receive normal payments (by account string; the ecosystem's 615 was not reproduced). |

## Kept as estimates (not re-run; labelled "estimated" in v2)
- Three bank speed classes (instant ≈ 1 s, medium hubs ≈ 13 s, slow). Our test shows fast banks are not one constant, but it doesn't show three clean classes.
- Fat-finger order: × 10^k before rounding (ecosystem trailing-zero test p = 0.973).
- CEO ≥ $2.5M tier hits low-tier banks 2× (18.7% vs 9.3%).

## Reading, not proof
- "Route built first, currency chosen after; refutes real clearing." The symmetry above supports "route banks impose currency". However, USD is only 2.4% of routes with non-US end banks, so the cited "18.37% = 18.36%" check has little power to show the order. Our numbers: a US middle bank is present on 64% of USD routes vs 24% of others.

## Not used
- **"Verified rubric score 97.62 / 100":** only the judges score.
- **"18/18 gates" for the 1M simulator:** it was tuned on the same 10M rows, so passing shows consistency, not correctness.
- **Detailed rounding-mix shares and SAR / QAR / XOF peg drifts:** not re-run.
