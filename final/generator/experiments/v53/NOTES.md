# v53: 8M targets, multi-bank beneficiaries, degree/both-role balance, residual char tilt, anomaly & text polish

Package: `final/generator/dist/submission_v53.zip` (`4,509,600 B` uncompressed / `3,441.2 KB` compressed, 23 entries; strictly under `5,000,000 B` cap; `NOTES.md` excluded from archive). Built from `final/generator/experiments/v53/` on top of `v52/`.

## Changes implemented

1. **Full 8M non-A/B text targets & residual character tilt (`ref/world_text_targets.json`, `ref/world_char_tilt.json`, `gen/text_engine.py`)**
   - Rebuilt `ref/world_text_targets.json` (`32,963 B`) across all `8,000,000` non-A/B rows (`world_text_targets` bin noise reduced vs 2M).
   - Updated `ref/world_char_tilt.json` (`1,066 B`, `k=1.0`, `max_abs_O=0.65755`, `max_abs_B=0.5306`) using residual alphanumeric (`A-Z0-9`) adjustments (`DETAILS_char_mix` `score_plus`: `0.0080 / 0.0076 -> 0.0069 / 0.0063`; full 36-char JSD `0.00580 / 0.00409` vs A and `0.00588 / 0.00408` vs B).
   - Fixed `_make_len_tails` double-`<` concatenation (`BENEFICIARY_DETAILS.tag_count` `0.00106/0.00116 -> 0.00047/0.00070`).
   - Calibrated IBAN `has_acct` (`-0.0021`, `BENEFICIARY_TOKENS.tag_count[iban]` `0.00116/0.00083 -> 0.00081/0.00048`), `B_B` (+`0.0075`) / non-IBAN `B_C` (+`0.0055`) `has_noise_line` (`tag_count[numerical]` `0.00137/0.00117 -> 0.00107/0.00087`), and `_build_party_base` pre-street `<other_words>` placement (`12%` of `u12 < cr_nb` placed between house number and street; `p_mid_base` `1.42 / 1.28`, `p_tail_base` `1.48 / 1.44`).

2. **Account degree calibration, multi-bank beneficiaries, both-role share & endpoint self-loop cleanup (`gen/parties_route.py`)**
   - Added Jensen-compensated cell `u_eff` (`j_scale`: `1.002/1.006` O, `1.016/1.005` B) and per-role `anchor_min` (`6/7` O, `8/7` B), with refined cell parameters (`BEN`: `keep2=0.04/0.03`, `f1_scale=1.001/1.002`, `sigma=1.37/1.63`; `ORD`: `keep2_C=0.04`, `f1_scale=0.9990/0.9920`, `sigma_C=0.99`) and `REPEAT_P = 0.075` (`ORDERING_ACCOUNT.tx_per_acct` `0.01115/0.01175 -> 0.00919/0.00923`; `BENEFICIARY_ACCOUNT.tx_per_acct` `0.00742/0.00802 -> 0.00631/0.00731`).
   - Set `BOTH_N_SCALE = 1.139` (`send_also_recv = 0.5049`, `wcc_size = 0.0042` vs `0.0057`, `n_wcc = 21,674` vs A `21,676`, `both_vol_corr = 0.8241`).
   - Added non-IBAN multi-bank `BENEFICIARY_ACCOUNT` clusters (`O=0`, `B=3,155` multi-bank accounts, `multi_type=0`, vs real A `3,187` / B `3,135`).
   - Added isolated-RNG (`sl_rng`) residual tail self-loop swap in `generate_route_endpoints` (`Self-loops = 257 rows / 111 edges` vs A `226/97`, B `246/97`, v52 `287/135`; `ep_clust` `avg_lc = 0.46890`, `lc_JSD = 0.02963 / 0.03199` vs v52 `0.03285 / 0.03566`) and adjusted non-Direct conversion rate (`0.026 if vis_k >= 4 else 0.011`; `CURRENCY_CONVERSION_COUNT` `0.00286/0.00258 -> 0.00260/0.00220`).

3. **8M-calibrated stratified anomalies & `ROMANCE_SCAM` timing (`gen/time_currency_amount.py`)**
   - Added variance-reduced `_strat_pick` (`vk2`, `dur<=100`, 3-tercile `ln_usd_raw`) matching 8M anomaly rates/medians (`FAT_FINGER_MISTAKE` `n_ff_b=0.799`, `dur_med=58`, `usd_med=241761.5`; `DUPLICATE_PAYMENT` `dur_med=182`, `usd_med=2120.7`; `ACCOUNT_REPLACEMENT_SCAM` `dur_med=1051`, `usd_med=3118.3`; `ROMANCE_SCAM` `dur_med=1253`, `usd_med=111.8`), cutting `USD_AMOUNT` KS to **`0.00134` (A) / `0.00089` (B)** (`log10_W1 = 0.00171 / 0.00163`).

## Verification summary (`PYTHONHASHSEED=12345`, isolated ZIP run)

- **Windows isolated run (`check_submission.py`)**: **`402.43s`** wall (`400.02s` internal), **`938.3 MB`** peak RSS, CSV **`472.3 MB`** (`1,000,000` rows, `20` cols, `USD_AMOUNT in [0.01, 52,985,625,267.03]`, `ANOMALY_TYPE` empty `999,299`), **SHA-256** `15ba5acddb29fbae49d5547dbe62fa2013de8771e6a682e9d60dcdeed0e32ff3`.
- **10M duplicate & schema audit**: **0** strong composite-key duplicates vs `data/payments.parquet` (10,000,000 rows); schema/formatting PASS.
- **Offline Linux Docker (`run_in_docker.ps1 --network none`, `umdac-swift-eval:latest`)**: PASS exit `0`, **`431.49s`** internal (`439.97s` wrapper), **`1468.1 MB`** peak RSS, **`472.3 MB`** `output.csv`, identical deterministic counts (`149,350` O-accts, `415,681` B-accts, `1,259` reciprocal swaps, `5,958` re-lengthened, `15,302` heavy / `14,364` changed).

| Metric | Real (`B vs A`) | `v52` (A / B) | **`v53` (A / B)** |
|---|---:|---:|---:|
| `score.py` composite (`dist`) | `99.31` (`0.00690`) | `99.32` (`0.00683`) / `99.35` (`0.00647`) | **`99.33` (`0.00675`) / `99.35` (`0.00648`)** |
| Distributions (16 cols JSD) | `0.00943` | `0.00922 / 0.00895` | **`0.00917 / 0.00890`** |
| Text JSD | `0.00258` | `0.00234 / 0.00231` | **`0.00219 / 0.00215`** |
| Theil's U 20x20 MAE (MAX) | `0.00031` | `0.00047 (0.0077) / 0.00047 (0.0093)` | `0.00054 (0.0069) / 0.00053 (0.0108)` |
| Theil's U Ext MAE | — | `0.00028 / 0.00029` | **`0.00024 / 0.00027`** |
| Graph JSD (Bank) | `0.02225` | `0.02225 / 0.02044` | **`0.02193 / 0.02074`** |
| `score_plus.py` ext (A) | — | `99.36` (excess `0.0046`) | **`99.36` (excess `0.0048`)** |
| `ep_clust` `lc_JSD` (A / B) | `0.01098` | `0.03285 / 0.03566` | **`0.02963 / 0.03199`** |
| `USD_AMOUNT` KS / `log10 W1` | `0.00079 / 0.00109` | `0.00383 / 0.00184` (A), `0.00424 / 0.00178` (B) | **`0.00134 / 0.00171` (A), `0.00089 / 0.00163` (B)** |
