# v34a + name fix + Onn's per-customer activity

**Branch:** `v34a-zoey-namefix-onn` (commit `3737ea2`) — built on Chee's v34a (`574dd5d`). Chee's `chee` branch is untouched.
Code: `final_round/submission/` on this branch.

## What changed (3 files, everything else is v34a)

| File | Change | Why (measured on the real data) |
|---|---|---|
| `gen/text_engine.py` | Names always "first name, last name"; a first name is always followed by `<last_name>` or `<other_words>` | Real TOKENS: last name before first name in 0.01% of tag pairs (v34a: 1.1%); a first name is never followed by an address tag or nothing |
| `gen/parties_route.py` | Each (bank, type) group's payments go to that group's real customers in exact 1-in-10 proportion of their 10M send/receive counts; groups with no customers in the table use v34a's original method; v34a's random 50% sender→receiver reuse is skipped (the table already contains it) | Copies the real "how active is each account" curve and the both-roles overlap (Onn's method) |
| `ref/onn_parties.npz` | Onn's table (from onn_generator v18), 0.5 MB | Bank order matches v34a's bank list exactly (8,739 / 8,739) |

## Results (same ordered sample A as Chee's scorer)

| | v34a | **this branch** |
|---|---|---|
| `score.py` (/100, higher better) | 99.089 | **99.10** |
| `score_plus` extra checks, mean excess (lower better) | 0.0274 | **0.0127** |
| Our scorer: single columns / column pairs / graph (lower better) | 0.0045 / 0.0030 / 0.0053 | **0.0042 / 0.0028 / 0.0008** |
| C2ST AUC (0.5 = can't tell real from fake) | 0.5462 | **0.5416** |
| Sender accounts that also receive (real 50.0%) | — | **50.0%** |
| Receiver name tag order, excess (lower better) | 0.104 | **0.035** |

No measured metric got worse.

## Checks
- ✅ 1,000,000 rows, correct columns; 0 rows identical to any of the 10M
- ✅ Deterministic: two runs, same SHA-256 `018633ea…2557`
- ✅ 112 s on this laptop; submission folder 4.63 MB (< 5 MB)
- ✅ **Docker (official image `quay.io/jupyter/scipy-notebook` + AnyAscii, Faker, Geopandas, Polars, Pycountry; Python 3.13, polars 2.2.0, Faker 40.63.0), no network, 16 GB cap:** 67 s, peak 784 MB RAM, 1,000,000 rows × 20 columns, output **byte-identical** to the Windows run (`018633ea…2557`)
- ❌ `dist/submission.zip` not rebuilt on the branch — build it from `final_round/submission/`

Existing in v34a, unchanged: two account numbers print the same (`76-9314`).

