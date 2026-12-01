# v36 — text pillar upgrade on top of v34a

Promoted to `final/generator/submission/` and `final/generator/dist/submission.zip` (v34a is the previous commit).

## Scores (local proxy, CSV-ordered samples)

| | v34a | v36 | real B vs A |
|---|---:|---:|---:|
| score.py, sample A | 99.09 | **99.26** | 99.31 |
| score.py, hold-out B | 99.14 | **99.31** | — |
| score_plus extended | 99.05 | **99.19** | 99.45 |
| Text pillar (A) | 0.01010 | **0.00331** | 0.00249 |
| Theil's U MAE / Dist / Graph (A) | 0.00063 / 0.00973 / 0.02321 | 0.00063 / 0.00973 / 0.02321 | |

Reports: `final/generator/scorer/reports/ord_v36_{a,b,plus}.md`. Rows identical to the 10M: 0.

## What changed (all in `gen/text_engine.py`, new `gen/text_calib.py`, new `ref/world_text_targets.json`)

1. **Length fit without a cap.** The 6,000 top-account ordering layouts carry 54% of ordering rows. Real token
   tags do not map 1:1 onto DETAILS characters, so the refilled DETAILS can be 5–20 characters off the real
   account's stored length. `_fit_char_mix` used to stop when the gap was over 4; it now closes any gap
   (5,726 of 5,865 accounts hit the length, was 4,802). Ordering DETAILS JSD 0.021 → 0.010.
2. **Account-level target herding (ordering).** Heavy non-layout accounts (≥15 rows) pick among 24 model
   candidates so that *all* ordering rows together match real row-level histograms (character classes, words,
   lines, per-tag counts and tag lengths). Before, they were balanced toward the model's own average, which
   kept its bias.
3. **Per-row target herding (both sides).** Each row is rendered 3 times (beneficiary: full per-row model;
   ordering: only the per-payment noise line); the kept render moves the running histogram closest to the
   real one. Weights are per feature group, so rare tags (numerical, stop_word…) count as much as common stats.
4. `ref/world_text_targets.json` (26.6 KB): row-share histograms of those features, built by
   `final/generator/build_ref/text_targets.py` from 2M rows that are in **neither** sample A nor B
   (aggregate counts only, no strings).

## Cost

Runtime 111 s → ~350–405 s locally. **Offline Docker (`tools/run_in_docker.ps1 -ZipPath dist/submission_v36.zip`):
PASSED, 1,202 s runtime, 1,001 MB peak RSS** (v34a: 560 s, 777 MB; limit 3,600 s). ZIP 4,392,821 B uncompressed
(limit 5,000,000). Deterministic across PYTHONHASHSEED.

## Not done

- Beneficiary name/street/city lengths are fixed per account (Faker profile), so per-row herding cannot move
  them; they are most of the remaining text gap.
- Onn's per-account activity: v34a's lognormal spread is already at its best setting (sweep ±30% made it
  worse); closing that gap needs Onn's exact thinning of the 10M activity multisets (~+0.004 points).
