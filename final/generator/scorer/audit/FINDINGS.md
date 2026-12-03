# Feature value distribution audit (v56, 3 Dec 2026)

Question: why does the leaderboard's "feature value distributions" part (64% of the score) stay at **97.5**
for both v37e and v53, when our local scorer puts every column at the level of real-data noise?

## Scripts

| Script | What it checks |
|---|---|
| `format_audit.py ORIGINAL.csv GENERATED.csv [n]` | Raw CSV text per column: quoting, empty fields, value shapes, line endings |
| `parse_compare.py ORIGINAL.csv GENERATED.csv [n]` | How Polars and pandas read both files: dtypes, nulls, empty strings, value sets |
| `dist_battery.py OUT.json REAL.parquet GEN.csv ...` | Jensen–Shannon distance (base 2) per column against the full 10M rows, under many binnings (uniform, quantile, log, exact top-K). Reports `real` (sample B vs 10M) and `gen`, sorted by excess = gen − real. Text columns use real sample A as reference (10M of text does not fit in memory). |

Results for v56: `battery_v56.txt` / `battery_v56.json`. The v56 output was built from
`final/generator/dist/submission_v56lb.zip` with `PYTHONHASHSEED=12345` (765 s).

## Findings

1. **The file format is clean in v56.** Line endings (CRLF), quoting, unquoted empty `ANOMALY_TYPE` and number
   shapes match the original exactly on the first 100k rows. Polars and pandas read both files with the same dtypes
   and nulls on the first 1M rows.

2. **Account columns are the only large gap, and very likely most of the lost 2.5 points.**

   | Column, top-K values kept, rest grouped as "other" | real B vs 10M | v56 vs 10M | excess |
   |---|---:|---:|---:|
   | `ORDERING_ACCOUNT` top-200 | 0.0057 | 0.2605 | +0.255 |
   | `BENEFICIARY_ACCOUNT` top-200 | 0.0057 | 0.2211 | +0.215 |
   | `ORDERING_ACCOUNT` top-1000 | 0.0123 | 0.3857 | +0.373 |
   | `BENEFICIARY_ACCOUNT` top-1000 | 0.0125 | 0.3186 | +0.306 |
   | every other column, any binning | | | < 0.003 (`USD_AMOUNT` exact values: +0.074) |

   - Real data has a fixed customer table with a few very busy accounts: the top 2,000 senders make 36% of all
     rows (top 10,000: 62%), and every account belongs to exactly one bank. Any real sample contains the same busy
     accounts, so real-vs-real distance is tiny.
   - `gen/world.py` `format_account` deliberately makes generated accounts never equal a real one (fake IBAN check
     digits `cid % 97`, shifted mask letters, scrambled digits), so none of our busy accounts match.
   - If the grader averages ~20 columns and cuts high-cardinality columns to their top values, these two gaps alone
     cost about (0.255 + 0.215) / 20 ≈ 2.3 points, which together with small noise elsewhere lands on 97.5. The gap
     was identical in v37e and v53, matching the unchanged leaderboard number. This is an inference: the official
     formula is not published.

3. **Exact `USD_AMOUNT` values** are the next gap (+0.074 on exact top-1000 values: real amounts pile up on
   particular round numbers). It only matters if the grader uses exact values for this numeric column.

4. `ORDERING_TOKENS` / `BENEFICIARY_TOKENS` upper-case letter counts are +0.026 / +0.022 above noise (text part).

Note: `ANOMALY_TYPE` shows real = 0.9997 in the battery output. That is an artefact of the cached sample B parquet
storing empty labels as `""` while the 10M parquet stores null; it is not a real gap.

## Possible fix (not built, needs a team decision)

Give our busiest generated accounts, bank by bank and by volume rank, the real top account numbers (about 100 KB of
reference data; 488 KB is free under the 5 MB cap). No full payment record would be copied, but account numbers
would match real ones, which reverses the team's "zero account overlap" design and changes the deck's
"copies nothing" claim.
