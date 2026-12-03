# Q&A appendix: change log (3 Dec 2026)

## Slides added (divider after slide 28, the rest after slide 30; existing slides unchanged, 231 lines added, 0 removed)

Third pass: one slide per topic again, in plain words with large text (titles 60px, body 21–25px). Each slide keeps
the key chart and numbers; the extra detail (method steps, cut-off table, scale test, test details) is in its
speaker notes.

| Slide | Topic | Title |
|---:|---|---|
| 29 | Divider | “Appendix” on a full blue page (right after the Thank-you slide) |
| 30 | (existing) | What’s inside the 5 MB: unchanged, now numbered 30 |
| 31 | Contents | Appendix: answers to likely questions (topic list and label key) |
| 32 | Ablation test | Which rules matter most, and how we tested it |
| 33 | Amount multipliers | Why ×7.4 for a business and ×2.7 for some banks |
| 34 | Exchange rates | Finding exchange rates that were never given |
| 35 | Mirror rule | The mirror rule: receivers show customer 1,000,000 − n |
| 36 | Anomaly levels | Anomalies are made at three levels |

Labels in plain words: **Seen in data** (counted in the 10M payments), **Our explanation** (what we think Swift’s
program does), **In our program** (what our generator does), **Limits**. Section labels read "Appendix · …" with no
A01/A06 codes; each page names its sources in a footer. Navigation is automatic (arrow keys, `#29`–`#36`,
`?print=1`). Styles live in `appendix.css`. The landing page `index.html` still says "29 Slides" (not edited).

## Sources verified

- `final/generator/ablation/` (ranking, reports, `make_ablation_copy.py`, `run_all.sh`) for slide 32.
- `final/generator/submission/gen/*.py`, `ref/world_calendar_anom.json`, `ref/world_banks.npz`, `ref/world_fx.npz` and
  `build_ref/build_world_ref.py`, for every "our generator" statement.
- `preliminary/analysis/34_*.py`, `35_*.py`, their `out/*.txt` and `ECOSYSTEM_VERIFICATION.md` (mirror, blocks, midnight).
- New: `final/deck/evidence/appendix_checks.py` re-computes every other number from the full 10M parquet
  (results in `appendix_checks.json` and `.log`).
- `scripts/10_amount.py`, `scripts/97_fresh_eyes_2.py` and `results/amount/*.csv` from the brief do not exist in any
  branch of this repo or in `D:/Projects/UMDAC Datathon 2026`. The re-computation above replaces them.

## Numbers corrected or refined

| Claim in brief | Verified | Note |
|---|---|---|
| B→B median $22,890 | $22,888 | all 10M rows; others match ($463 / $3,119 / $3,229) |
| ×7.4 per business (controlled) | ×7.36 / ×7.38; B→B ×54.5 | within-bank ln gaps 2.00 / 2.00 / 4.00 |
| Tier gap 0.9963, 37 countries, SD 0.0233, 48.8% high | 0.997, 36 countries, SD 0.023, 49.1% | banks ≥300 payments, countries ≥15 banks; brief's exact cut-offs unknown. Small banks widen it (1.038 ± 0.108) |
| Daily FX SD 0.870% | 0.868% | 1,082 changes, 12 currencies |
| KS uniform p = 0.76 | p = 0.20 | still not rejected |
| KS normal p = 0.0006 | p = 0.00001 | rejected either way |
| Midnight 849 / 849 | 846 / 846, non-circular | old test took each day's rate from all payments, including the tested ones; now 02:00–22:00 only. 30 Apr (partial day) left out |
| "2.72M accounts" in block test | 391,132 sending accounts, 228 countries | 2,728,889 is all distinct accounts in either role |
| Several accounts per customer | receivers only | 1,355,669 receiving IBAN accounts share 277,734 numbers; sending accounts: one each |
| Romance: 68% victims with no other payments | 68.8% (344/500) send nothing else | 65.2% appear nowhere else in any role |
| ×1.5 growth | median step ×1.50 | only 83% of steps go up (noise) |
| Rounding 38.6% vs 2.2% | confirmed | USD-currency rows only; romance n = 181 |
| Duplicates "2–5 copies" | 2–5 rows per group, all labelled | no unlabelled original exists |
| Sender-bank swaps ~5% vs 0 | 4.99% vs 0 / 2,476 | ✓ |
| Mirror 36,298 / 41,293; 99.97% / 59% | confirmed | plus baseline "same n": 53.0% |
| Check digits = n mod 97 | 111,194 / 111,194 sending; 1,355,669 / 1,355,669 receiving | not the real ISO 7064 IBAN checksum |

## Unresolved: prepare for judge questions

1. **Ablation version.** The pitch records v31, but the run files carry no version tag. The baseline's graph score
   equals the v30/v31 reports, so it is v30 or v31. Re-run on the current generator if asked for current numbers.
2. **Which banks are high tier.** Not explained by bank size (r = 0.00) or business share (r = 0.04). We store a flag
   per bank.
3. **The original FX extractor** that built `ref/world_fx.npz` is no longer in the repo (`build_world_ref.py` reuses
   the cache). Slide 34’s speaker notes describe the method re-derived in `appendix_checks.py`. Minor: the stored 20 Jun EUR rate is
   1.1481295 vs the recovered 1.148132; it matches €1,000 to the cent but is 2 cents off at €10,000.
4. **30 Apr 2023 FX.** The first day has no daytime €100,000 payment, so its own rate is unknown. Its 22:00–24:00
   payments carry the 1 May value, and the generator also stores 30 Apr = 1 May.
5. **Customer recall trigger.** No pattern found; not proven random.
6. **Mirror in our generator** is a count table (bank country × address country), not Swift's literal customer list.
   It reproduces the effect, not the mechanism.
7. **Thinning.** In our 1M output, romance chains appear as 1–4 rows and duplicates as 1–3, because 1M is treated as a
   1-in-10 sample. Expect "why not 2–8?".
