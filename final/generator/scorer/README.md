# Local scorer bundle (Team DDoS, UMDAC Datathon 2026 finale)

Scripts:
- `score.py` is the team's local proxy scorer (unchanged copy of `final/generator/scorer/score.py`).
  Score = 100 × (1 − (0.30·dist + 0.25·text + 0.30·Theil's U MAE + 0.15·graph)).
- `score_plus.py` runs score.py and adds account-graph and character-mix checks, plus an optional
  "identical rows vs the 10M" check.
- `build_samples.py` builds the two disjoint 1M reference samples A and B (seed 20261204, unchanged).
- `00_convert_ordered.py` converts the CSV to parquet **in CSV row order**.

This is a local proxy. The official grader's formula is not published.

## Why the conversion script matters

`build_samples.py` picks rows by position. The original `analysis/00_convert.py` uses
`preserve_insertion_order=false`, so every conversion produces a different row order, different samples,
and different scores. For example, the real-vs-real ceiling came out at 99.36 on one conversion and
99.31 on another. Use `00_convert_ordered.py` so everyone scores against the same sample A.

## Setup (once, from the repo root)

Put these files in `final/generator/scorer/`, which is where `build_samples.py` and `score_plus.py`
expect to sit. Then run:

```
pip install duckdb polars numpy scipy
python final/generator/scorer/00_convert_ordered.py swift_umdac_datathon_2026_fictitious_payment_data.csv data/payments.parquet
python final/generator/scorer/build_samples.py
```

Check the result: the first row of `data/payments.parquet` should have EPOCH_SECONDS 1685363344.

## Scoring

```
python final/generator/scorer/score.py --target path/to/output.csv --name my_run
python final/generator/scorer/score_plus.py --target path/to/output.csv --name my_run --full-data data/payments.parquet
```

- The first run extracts the sample-A profile (about 80 s) and caches it in `cache/`.
- `--ref cache/orig_sample_b.parquet` scores against the hold-out sample B. Only one reference profile
  is cached, so switching between A and B re-extracts each time.

## Expected numbers on this setup (to confirm you match)

| Target | score.py | score_plus extended |
|---|---:|---:|
| Sample B vs sample A (real ceiling) | 99.31 (distance 0.00689) | 99.45 |
| Team champion (`final/generator/dist/submission.zip` output) | 99.05 | 97.32 |
| my_generator v13 (`my_generator/dist/submission.zip` output) | 98.55 | 98.48 |

The team's older reports (99.08 champion, 99.31 ceiling with graph 0.02225) were measured on a
different sample A, so compare against the numbers in this table.
