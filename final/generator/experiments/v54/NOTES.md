# v54: Both-role curve + `j_scale` calibration, beneficiary `fn_only`/`street` `<other_words>` grammar, and O-side char tilt

Package: `final/generator/dist/submission_v54.zip` (`4,509,827 B` uncompressed / `3,441.3 KB` compressed, 23 entries; strictly under `5,000,000 B` cap; `NOTES.md` excluded from archive). Built from `final/generator/experiments/v54/` on top of `v53/`.

## Changes implemented

1. **Account graph & multi-bank / degree / both-role balance (`gen/parties_route.py`)**
   - Calibrated `P_SEND_BOTH`, `P_RECV_BOTH`, `BOTH_N_SCALE = 1.175`, and `BOTH_RANK_NOISE = 0.365` (`accounts_in_both_roles`: `49.9%` vs real `50.0%`, `score_plus.py` diff `0.00508 -> 0.00106`, excess `0.00465 -> 0.00063`; `both_vol_corr = 0.8249` vs real `0.8231`; `rows_recv_in_both`: `0.5847 -> 0.5958` toward real `0.6020`).
   - Compensated `BENEFICIARY_ACCOUNT` post-generation multi-bank cluster merge via `j_scale` (`1.0182` B / `1.0115` C), bringing `n_recv` from `412,183` up to **`414,357`** (real A `414,097` / B `414,431`) and cutting `BENEFICIARY_ACCOUNT | BENEFICIARY_BIC8` Theil's U discrepancy vs B in half.
   - Balanced `shares_1send` (`{8: 0.0325, 7: 0.0385, 6: 0.0450, 5: 0.0550, 4: 0.0795, 3: 0.1000, 2: 0.1610}`) and `REPEAT_P = 0.0720` (`receiver_degree` `0.01370 -> 0.01219`, `rdeg_u` `0.0081 -> 0.0075`, `in_distinct` `0.0101 -> 0.0090`, `recv_k1_n2_n3_n5 = 0.16 0.09 0.04`, `largest_wcc_share = 0.9061` vs A `0.9060`).

2. **Beneficiary `<fn_only>`, `<other_words>` grammar, and O-side char tilt (`gen/text_engine.py`, `ref/world_char_tilt.json`)**
   - Shifted `0.0065` from `fn_ln` to `fn_only` on Beneficiary accounts (`not is_ord`), reducing `BENEFICIARY_TOKENS` bigrams JSD (`0.03350 -> 0.03196` vs A, `0.03193` vs B).
   - Conditioned `_build_party_base` `<other_words>` mid/tail multipliers on house-number presence (`(0.70 if is_ord else 0.62) if hnum_d else (1.58 if is_ord else 1.50)`, `pre_ow_tok` `6%`, tail `(0.95 if (is_ord and hnum_d and u12 >= cr_nb) else (1.55 if is_ord else (0.72 if (hnum_d and u12 >= cr_nb) else 1.68)))`), bringing **`BENEFICIARY_TOKENS.tag_len[street]`** to **`0.00471` (A) / `0.00501` (B)** (vs `v53` `0.00612 / 0.00644`, below `0.00489` noise floor on A) and reducing `ORDERING_TOKENS` bigrams JSD (`0.03133 -> 0.03013`).
   - Updated `ref/world_char_tilt.json` (`1,068 B`) with step-2 Ordering alphanumeric tilt while preserving `v53` Beneficiary weights (`ORDERING_DETAILS A-Z0-9 JSD`: `0.00580 -> 0.00394` vs A, `0.00588 -> 0.00392` vs B; `score_plus.py` `ORDERING_DETAILS_char_mix`: `0.00688 -> 0.00586`; `BENEFICIARY_DETAILS_char_mix`: `0.00634 -> 0.00577`).
   - Kept `v53` `same_line_tail` (`("<numerical:", "<chr:")`) and omitted per-row `sticky_mask` after 1M ablation testing confirmed they prevent `ORDERING_ACCOUNT | ORDERING_DETAILS`, `ORDERING_ACCOUNT | ORDERING_TOKENS`, and `BENEFICIARY_ACCOUNT | BENEFICIARY_DETAILS` Theil's U regressions.

## Verification summary (`PYTHONHASHSEED=12345`, isolated ZIP run)

- **Windows isolated run (`check_submission.py`)**: **`624.37s`** wall (`621.77s` internal), **`913.6 MB`** peak RSS, CSV **`472.3 MB`** (`1,000,000` rows, `20` cols, `USD_AMOUNT in [0.01, 26,675,397,626.91]`, `ANOMALY_TYPE` empty `999,299`), **SHA-256** `b843f1b2acebfd5a92531ca9c11a06944b7f802812572cd8031571c95ea340a2`.
- **10M duplicate & schema audit**: **0** strong composite-key duplicates vs `data/payments.parquet` (10,000,000 rows); schema/formatting PASS.
- **Offline Linux Docker (`run_in_docker.ps1 --network none`, `umdac-swift-eval:latest`)**: PASS exit `0`, **`640.80s`** internal (`639.44s` generator, `648.49s` wrapper), **`1477.8 MB`** peak RSS, **`472.3 MB`** `output.csv`, identical deterministic counts (`149,350` O-accts, `417,861` B-accts, `473` reciprocal swaps, `5,996` re-lengthened, `15,167` heavy / `14,185` changed).

| Metric | Real (`B vs A`) | `v52` (A / B) | `v53` (A / B) | **`v54` (A / B)** |
|---|---:|---:|---:|---:|
| `score.py` composite (`dist`) | `99.31` (`0.00690`) | `99.32` (`0.00683`) / `99.35` (`0.00647`) | `99.33` (`0.00675`) / `99.35` (`0.00648`) | `99.32` (`0.00675`) / **`99.35` (`0.00648`)** |
| Distributions (16 cols JSD) | `0.00943` | `0.00922 / 0.00895` | `0.00917 / 0.00890` | `0.00919 / 0.00894` |
| Text JSD | `0.00258` | `0.00234 / 0.00231` | `0.00219 / 0.00215` | `0.00219` / **`0.00211`** |
| Theil's U 20x20 MAE (MAX) | `0.00031` | `0.00047 (0.0077) / 0.00047 (0.0093)` | `0.00054 (0.0069) / 0.00053 (0.0108)` | **`0.00053`** (`0.0090`) / `0.00054` (**`0.0100`**) |
| Theil's U Ext MAE | — | `0.00028 / 0.00029` | `0.00024 / 0.00027` | `0.00026 / 0.00029` |
| Graph JSD (Bank) | `0.02225` | `0.02225 / 0.02044` | `0.02193 / 0.02074` | `0.02193` / **`0.02073`** |
| `score_plus.py` ext (A) | — | `99.36` (excess `0.0046`) | `99.36` (excess `0.0048`) | **`99.38` (excess `0.0039`)** |
| `ep_clust` `lc_JSD` (A / B) | `0.01098` | `0.03285 / 0.03566` | `0.02963 / 0.03199` | **`0.02952 / 0.03195`** |
| `USD_AMOUNT` KS / `log10 W1` | `0.00079 / 0.00109` | `0.00383 / 0.00184` (A), `0.00424 / 0.00178` (B) | `0.00134 / 0.00171` (A), `0.00089 / 0.00163` (B) | `0.00140 / 0.00169` (A), `0.00107 / 0.00172` (B) |
