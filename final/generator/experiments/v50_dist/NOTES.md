# v50_dist: marginal, conditional, degree, and anomaly distribution calibration (on top of v49)

Package: `final/generator/dist/submission_v50.zip` (`< 4.5 MB` uncompressed code+ref; under the `5,000,000 B` limit; rebuilt with updated `NOTES.md` only — zero `.py` or `ref/` changes after full 1M-row validation). Built from `final/generator/experiments/v50_dist/`.

## Root causes fixed (0 new reference bytes)

1. **`CURRENCY_CODE` marginal IPF** (`gen/time_currency_amount.py`, `generate_currency`):
   - `v49` per-country scalar calibration left `USD` `+0.407%` too high (`~17.44%` vs `17.03%` real) and `GBP` `-0.203%` too low (`~8.54%` vs `8.74%` real), giving `CURRENCY_CODE` `TVD = 0.00661` (`~2x` real noise `0.00321`).
   - Added a 6-step vectorized IPF per-currency non-home scaling `c_fac[n_ccy]` targeting non-home currency shares from already-loaded `world.w_cc_ccy`, inside each step keeping per-country non-home rate `world.cc_nonhome_rate` calibrated via `s_cc`.
2. **`USD_AMOUNT` shift, dispersion, and anomaly conditionals** (`gen/time_currency_amount.py`):
   - `generate_amounts`: shifted normal `ln(USD)` intercept `-0.040 -> -0.030` and residual scale `residual_sigma_ln + 0.024 -> +0.020`.
   - `apply_anomalies`: adjusted `CEO_SCAM` GMM offset `-0.58 -> -0.20`, `DUPLICATE_PAYMENT` amount multiplier `* 0.75`, and `FAT_FINGER` sender-country inverse-count power `0.08 -> 0.015`.
3. **`CEO_SCAM` / `ACCOUNT_REPLACEMENT_SCAM` route recomputation** (`gen/time_currency_amount.py`, `_reassign_mule_route`):
   - Previously `apply_anomalies` reassigned `b_bank`/`hl`/`paths[-1]` onto `mule_pool` without updating `conv_cnt`, `total_duration`, or `tx_type_id`. `_reassign_mule_route` now updates all three consistently via `bank_delay_s`, `bank_home_ccy_id`, and `lookup_tx_covered`.
4. **`BENEFICIARY_BIC8` `end_swap` bank distribution** (`gen/parties_route.py`, line 536):
   - Switched `end_sw` replacement draws from `world.ord_probs` to `world.ben_probs` (eliminates ~2% US bank deficit on `end_swap` beneficiaries).
5. **`CURRENCY_CONVERSION_COUNT` on `Indirect` routes** (`gen/parties_route.py`):
   - Added a deterministic `0.008` permutation swap within `mid_pool` matching `h1` (`46%`) or `hl` (`54%`) home currency on `Indirect` first-intermediate slots, preserving the exact `mid_counts` multiset while reducing excess hops.
6. **Sender weighted degree, both-role pairing, and Station 2C ordering-side account lengths** (`gen/parties_route.py`):
   - Added mass-conserving upper-tail power transform (`tail_cut=0.45`, `tail_alpha=0.65`) on B ordering banks in `_assign_bank_cell_accounts` (`BEN` kept at `tail_alpha=1.0` so Station 6C beneficiary herding and `street` tag lengths stay intact).
   - Tuned `BOTH_RANK_NOISE` `0.40 -> 0.36`.
   - Made `rebalance_short_accounts` role-aware: satisfies `acct_p_short_rows_o` on ordering/both-role accounts first, then uses `B_only` accounts to satisfy `acct_p_short_rows_b` (fixes `v49`'s `ORDERING_ACCOUNT` `char_len`/`digit_count` gap).
7. **Guillemet tag guard** (`gen/text_engine.py`, `_fit_editable`):
   - Marked `'<'` and `'>'` characters non-editable so `_fit_char_mix` never overwrites one bracket of `<<...>>` and creates an unpaired `tag_count == 1`.

## Validation results (`PYTHONHASHSEED=12345`, fresh-unzip isolated run, `v50.csv`)

- **Runtime & memory**: `811.25s` wall (`808.25s` internal gen timer), `596.7 MB` peak sampled RSS, `0` strong composite-key duplicates vs 10M originals.
- **CSV / Schema**: Strict check PASS (`1,000,000` rows, 20 columns, `USD_AMOUNT in [0.01, 23,679,953,000.00]`).
- **`output.csv` SHA-256**: `f46a6bb6502b46b85679a9adbd5b42173c0eadaf1115369e76c2fe1d1b7d0df8`.

| Metric | Real (`B vs A` noise) | `v37` (A / B) | `v49` (A / B) | `v50` (A / B) |
|---|---:|---:|---:|---:|
| `score.py` composite | 99.310 | 99.256 / 99.307 | 99.287 / 99.341 | **99.299 / 99.351** |
| Distributions (16 cols JSD) | 0.00943 | 0.00973 / 0.00942 | 0.00952 / 0.00923 | **0.00927 / 0.00899** |
| Text JSD | 0.00258 | 0.00339 / 0.00337 | 0.00238 / 0.00233 | **0.00238 / 0.00234** |
| Theil's U 20x20 MAE | 0.00031 | 0.00063 / 0.00065 | 0.00062 / 0.00064 | **0.00057 / 0.00054** |
| Bank Graph JSD | 0.02225 | 0.02321 / 0.02046 | 0.02332 / 0.02027 | **0.02304 / 0.02030** |
| `score_plus.py` ext (A) | — | 99.215 | 99.274 | **99.320** |
| `USD_AMOUNT` KS | 0.00079 | — | — | **0.00097 / 0.00124** |
| `USD_AMOUNT` log10 W1 | 0.00109 | — | — | **0.00157 / 0.00173** |
| `CURRENCY_CODE` TVD / JSD | 0.00321 / 0.00710 | — | — / 0.00897 (A) | **0.00305 / 0.00702** (A), **0.00335 / 0.00700** (B) |
| `CURRENCY_CONVERSION_COUNT` TVD / JSD | 0.00159 / 0.00182 | — | — / 0.00349 (A) | **0.00187 / 0.00295** (A), **0.00106 / 0.00235** (B) |
| `BENEFICIARY_BIC8` TVD / JSD | 0.02739 / 0.05385 | — | — / 0.05358 (A) | **0.02751 / 0.05263** (A), **0.02791 / 0.05317** (B) |
| `sdeg_w` / `rdeg_w` JSD | 0.0099 / 0.0050 | — | — | **0.0143 / 0.0145** |
| `wcc_size` JSD | 0.0036 | — | 0.0060 | **0.0018** |
