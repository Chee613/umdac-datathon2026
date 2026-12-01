# v37 — name order + character mix on top of v36

Now in `final/generator/submission/` and `final/generator/dist/submission.zip` (same bytes as `dist/submission_v37.zip`).

## Scores (local proxy, CSV-ordered samples)

| | v36 | v37 | real B vs A |
|---|---:|---:|---:|
| score.py, sample A | 99.26 | 99.26 | 99.31 |
| score.py, hold-out B | 99.31 | 99.31 | — |
| score_plus extended | 99.19 | **99.22** | 99.45 |
| ORDERING_DETAILS char mix | 0.0141 | **0.0109** | 0.0012 |
| BENEFICIARY_DETAILS char mix | 0.0180 | **0.0106** | 0.0012 |
| Text pillar (A) | 0.00331 | 0.00339 (noise) | 0.00249 |
| Rows with `<last_name>` then `<first_name>` (B / O) | 5.5% / 1.1% | **0 / 0** | 0.05% / 0.01% |

Reports: `final/generator/scorer/reports/ord_v37_{a,b,plus}.md`. Rows identical to the 10M: 0.

## What changed (`gen/text_engine.py`, new `ref/world_char_tilt.json`)

1. **Name order.** Removed the 15% reversed "LN FN" variant and the lone `<first_name>` variant. Real TOKENS
   almost never put `<first_name>` after `<last_name>`, and `<first_name>` is always followed by
   `<last_name>` or `<other_words>`; v37 now matches (92.8% / 7.2% vs real 92.1% / 7.9%).
2. **Character mix.** Per-country name, street, city, business and post-code pools are now picked by weighted
   sampling inside each length bucket, weight `exp(k * sum of per-character tilts)`, k = 4. Tilts are
   `log(real share / generated share)` per letter and digit, per side, from 2M real rows in neither sample A
   nor B (`final/generator/build_ref/char_tilt.py`, 36 numbers per side). Strings are never edited, so every
   name is still a real Faker name and all lengths and tags are unchanged. k = 2 gave 0.0121 / 0.0120.

What is left in the char mix is mostly punctuation (`~ , ' . "`) and the digit 9 in account lines,
which the name pools cannot move.

## Checks

- Deterministic: the checker's run from the ZIP and a separate run (different hash seed) both give SHA-256 `837c7792…`.
- Format checks and the zero-copies check against the 10M pass.
- **Offline Docker (`tools/run_in_docker.ps1 -ZipPath dist/submission_v37.zip`): PASSED, 507 s, 1,019 MB peak RSS**
  (limit 3,600 s). ZIP 4,392,265 B uncompressed (limit 5,000,000).
