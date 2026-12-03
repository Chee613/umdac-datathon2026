# v41 — text: rare-length tails on top of v38

Package: `final/generator/dist/submission_v41.zip` (4,406,947 B uncompressed). Built from this folder.
Includes everything in v38 (`../v38_text/NOTES.md`): the two grader fixes, uncapped tag-length bins and
beneficiary profile herding.

## Why

After v38 most of the remaining tag-length JSD came from lengths that real data has but our pools never
produce (JSD punishes an empty bin hard). Example, BENEFICIARY city: JSD 0.0162, but only 0.0050 without the
missing lengths 2/36/38. The per-country length tables in `world_text_grammar.json` were trimmed (city ≤ 37,
first/last name ≤ 16), and 500-item pools cannot hold lengths rarer than 1/500 per country anyway.

## What changed (text columns only; the other 16 columns are byte-identical to v37)

1. **Length tails** (`_make_len_tails`): per country and side, one extra item for each length a pool lacks,
   for first name (≤ 24), last name (≤ 41), business (≤ 90), street (≤ 65) and city (≤ 54). Long items join two
   pool items with a space; short ones are a prefix of the shortest item. They are appended *after* the 500
   stratified items, so ordinary draws (indices < 500) never reach them.
2. **Only herding reaches the tails** (`_cand_profiles`): candidates in heavy-ordering herding, beneficiary
   profile herding and per-row beneficiary herding draw a tail slot with 4% chance per field, and the herding
   keeps them only when they move the totals toward the real histograms.
3. **Single-use beneficiary accounts** (33.7% of beneficiary rows) may change profile between per-row
   candidates (no other row shows that account). Alone (tested as v39) this gave nothing; with the tails it
   lets per-row herding place the rare lengths.
4. **3-per-million rule** (v41 vs v40): tails are only built for lengths with ≥ 3 expected real rows per 1M
   (from `world_text_targets.json`). v40 without it placed lengths that a 1M real sample almost never has.

## Scores (local proxy, CSV-ordered samples)

| | v37 | v38 | v40 | **v41** | real B vs A |
|---|---:|---:|---:|---:|---:|
| score.py, sample A | 99.256 | 99.263 | 99.269 | **99.273** | 99.31 |
| score.py, hold-out B | 99.307 | 99.314 | 99.321 | **99.324** | — |
| Text pillar A | 0.00339 | 0.00312 | 0.00288 | **0.00278** | 0.00258 |
| Text pillar B | 0.00337 | 0.00308 | 0.00284 | **0.00271** | — |
| BEN city length JSD (A) | 0.0174 | 0.0163 | 0.0091 | **0.0046** | 0.0042 |
| BEN street length JSD (A) | 0.0141 | 0.0137 | 0.0108 | **0.0064** | 0.0050 |

Reports: `final/generator/scorer/reports/v41_{a,b}.md`. Dist / Graph unchanged; Theil's U MAE 0.00063 → 0.00060.

Still open: ORDERING business/city/first_name/street still miss some rare lengths (ordering herding only
covers non-skeleton accounts with ≥ 15 rows, and ordering per-row herding cannot change the profile);
long `<other_words>` spans are slightly short of real (279 vs 397 rows with length 45–79 on A).

## Runtime and memory (local, Windows)

459 s, 1.3 GB peak (v38: 524 s / 747 MB–1.0 GB; peak varies run to run).
