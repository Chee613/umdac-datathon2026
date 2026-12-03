# v38 — text: uncapped tag lengths + beneficiary profile herding (on top of v37e)

Package: `final/generator/dist/submission_v38.zip` (4,401,598 B uncompressed). Built from this folder.

## Base: v37e = v37 + two grader fixes (no change to output)

1. `main.py` adds its own folder to `sys.path`, so `gen/` imports work however the grader loads `main.py`.
2. `main.py` no longer calls `os.remove(output.csv)`. The grader pre-creates `output.csv` in a folder we cannot
   delete from (organiser confirmed: "permissions issue on trying to os.remove your OUTPUT_CSV"). The file is
   now opened with `r+b` and truncated, falling back to `wb` if it does not exist.

v37e scored **95.89** on the leaderboard (Graph 88.1 / Dists 97.5 / Text 99.2).

## What changed in v38 (text columns only; the other 16 columns are byte-identical to v37)

1. **Tag-length caps raised** in `gen/text_calib.py` (business 40→90, company_keyword 14→30, city 30→54,
   street 40→65, last_name 20→41, first_name 20→24, other_words 60→75). The v36 caps lumped 1–3% of real
   business / company_keyword lengths and 0.3–0.5% of city lengths into one top bin, so the herding could not
   see them and over-filled whichever long length it drew. `ref/world_text_targets.json` was rebuilt with
   `build_ref/text_targets.py` (2M rows in neither sample A nor B; aggregate counts only).
2. **Beneficiary profile herding** (`TextEngine.herd_beneficiary_profiles`, main.py "Station 6C"): each
   beneficiary account with ≥ 8 rows (16,140 accounts, 48% of rows) chooses among 16 Faker profiles (its
   current one first) so that all beneficiary rows together match the real row-share text histograms. Light
   accounts are the fixed part. Own RNG stream (seed 20260401 + 3838), so nothing else moves.

## Scores (local proxy, CSV-ordered samples)

| | v37 | v38 | real B vs A |
|---|---:|---:|---:|
| score.py, sample A | 99.256 | **99.263** | 99.31 |
| score.py, hold-out B | 99.307 | **99.314** | — |
| Text pillar A / B | 0.00339 / 0.00337 | **0.00312 / 0.00308** | 0.00258 |
| ORDERING company_keyword length JSD (A) | 0.0152 | **0.0072** | 0.0065 |
| BENEFICIARY business length JSD (A) | 0.0179 | **0.0129** | 0.0106 |
| Dist / Theil's U / Graph | unchanged | unchanged | |

Reports: `final/generator/scorer/reports/v38b_{a,b}.md`.

Tried and dropped: herding with the old caps (v38 first try) — net zero; business/city/street got worse.

## Runtime and memory

Local (Windows): 524 s, 747 MB peak (v37: ~470–520 s, ~1 GB). Station 6C adds ~95 s.
Target rebuild (`text_targets.py`) takes ~11 min and is only needed if `text_calib.py` bins change.
