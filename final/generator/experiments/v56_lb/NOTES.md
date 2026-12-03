# v56 (v56_lb): leaderboard-driven format and text fixes on top of v53

Package: `final/generator/dist/submission_v56lb.zip` (4,511,273 B uncompressed, under the 5,000,000 B cap).
Built from `final/generator/experiments/v56_lb/`, which starts from `v53/` (the version scored 95.96 on the
leaderboard). `v54` / `v55` changes are **not** included.

## Why

Leaderboard submission #2 (v53) scored 95.96 (Graph 88.3, Distributions 97.5, Text 99.2) against 95.89 for v37e,
although our local scorer had improved a lot in between. The leaderboard weights are Graph 20%, Distributions 64%,
Text 16%. Every other top-6 team except PEARSEN scores 99.6–99.9 on Text, so the official text check sees
something our scorer does not. We audited v53 against real data with ~45 candidate "basic numeric metrics" per
text column and compared each against the real-vs-real noise (sample B vs sample A).

## Changes

1. **CSV format matches the original (main.py).** Empty `ANOMALY_TYPE` is written as an unquoted empty field
   (v53 wrote `""`), and rows end with CRLF like the original. Read with Polars, the original gives null and v53 gave
   an empty string, so any Polars-based grader saw a different category on 99.93% of rows. pandas treats both the same.
2. **Trailing empty line (text_engine `_wrap_mt103_continuous`).** With an empty `<numerical:0>` noise line, real
   DETAILS end in `\n` only when the last line is exactly 35 characters, and then TOKENS carry an extra
   `<line_break:N>`. v53 kept the trailing `\n` on 37% (ordering) / 67% (beneficiary) of those rows regardless of
   length, and dropped it in the 35-character case. Rows ending in an empty line: real 327 / 286, v53 3,464 / 6,722.
3. **Commas (text_engine `_fit_char_mix`).** Real ORDERING_DETAILS have at most one comma (14 rows in 1M have two);
   v53 made 4,644 rows with 2–3. Now at most one comma per field (22% chance), otherwise `.` or `` ` ``
   (backtick is the largest punctuation shortfall).
4. **Digits/letters stay in their own runs (`_fit_char_mix`).** The character-mix fitter planted digits inside
   words (`CHHII0STOEEEE0R`, `BE5ERLY7IE`). It now grows an existing number (or word) when it can.

## Results (wide text audit, mean JS distance vs real A and B; noise = real B vs A)

| | noise | v53 | v56b |
|---|---:|---:|---:|
| All ~45 text metrics × 4 text columns | 0.00342 | 0.01131 | **0.01023** |
| Basic metrics (length, lines, words, digits, letters, spaces, punct) | 0.00432 | 0.00558 | 0.00552 |
| ORDERING_DETAILS digit runs | 0.00198 | 0.0406 | **0.0132** |
| ORDERING_DETAILS letter runs | 0.00344 | 0.0316 | **0.0199** |
| ORDERING_DETAILS commas | 0.00066 | 0.0480 | **0.0104** |
| BENEFICIARY_DETAILS last-line length | 0.00365 | 0.0524 | **0.0124** |

Local `score.py` (A / B): v53 99.3251 / 99.3522, v56b 99.3242 / 99.3514 (tie; the fixes target things our scorer
does not measure). `BENEFICIARY_TOKENS.tag_len[street]` drifted 0.0061 → 0.0099 because beneficiary herding picks
different profiles once the wrap changed.

## Checks

- Isolated ZIP run (`PYTHONHASHSEED=12345`): 705.9 s, 882.6 MB peak RSS, SHA-256
  `fd1141a766762a6bb194b496460ee449500c2c8d53a0e53b12b4107317a945c5` (identical to the earlier build: deterministic).
- 1,000,000 rows, 20 columns, no DISCLAIMER; 0 composite-key duplicates against the 10M original.
- Accounts, routes, amounts, times are identical to v53 (same station counts); only text and CSV format differ.

## Not done / open

- Full stops: real rows cluster 2–4 dots (abbreviations); ours lean to exactly one.
- `<line_break:35><chr:A>` (initial + surname after a hard break) is 24k rows vs real 36k in BENEFICIARY_TOKENS.
- Bank-graph edges: ordering→beneficiary pairs and path hops are ~0.02–0.04 JS above real-sample noise against the
  full 10M; closing it needs a larger route table than the ~489 KB left under the size cap.
