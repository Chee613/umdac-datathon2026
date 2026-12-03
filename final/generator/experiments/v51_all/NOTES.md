# v51_all: Bank-graph swaps/WCC, cross-bank account reciprocity, anomaly conditionals & s123/memory fixes (on top of v50)

Package: `final/generator/dist/submission_v51.zip` (`< 4.5 MB` uncompressed code+ref; under the `5,000,000 B` limit). Built from `final/generator/experiments/v51_all/`.

## What changed (on top of `v50_dist`)

1. **Exact 10M `end_swap` & `start_swap` bank PMFs** (`ref/world_banks.npz` `+20,190 B` -> `354,015 B`; `gen/world.py`, `gen/parties_route.py`):
   - Added 10M marginal bank counts `es_cnt` (`end_swap`, `499,265` rows, `5,681` active banks) and `ss_cnt` (`start_swap`, `498,399` rows, `6,330` active banks) as pure bank-level marginals.
   - `generate_routes` draws `end_sw` from `world.es_probs` (previously `world.ben_probs`, `JSD(ORIG_A_es, 10M_es)=0.1349` vs `0.2302` for `ben_probs`) and `start_sw` from `world.ss_probs`.
2. **Guaranteed single connected bank graph (`n_wcc == 1`)** (`gen/parties_route.py`, `_bridge_wccs_swap`):
   - Degree-preserving tail/swap bridging ensures zero isolated 2-bank islands on both `(h1, hl)` and `(o_bank, b_bank)` (`ep_wcc: 3 -> 1`), matching `orig_sample_a` and `orig_sample_b`.
3. **Station 2D: Cross-bank reciprocal account pairs (`reciprocal_pairs: 0.0045 -> 0.0082`)** (`gen/parties_route.py`, `add_reciprocal_pairs`; `main.py`):
   - Runs after Station 2B (`add_repeat_payees`) and before Station 2C (`rebalance_short_accounts`) on normal rows.
   - Swaps receivers across matching `(b_bank, b_is_B, recv_is_both, log2_vol_bkt)` cells without breaking existing reciprocal edges, preserving `sdeg`, `rdeg`, `both_vol_corr`, `P_send_both`, `P_recv_both`, `rows_sender_in_both`, `rows_recv_in_both`, and bank corridors.
4. **Anomaly conditionals & `Indirect`/`Covered` conversion calibration** (`gen/time_currency_amount.py`, `gen/parties_route.py`):
   - `sample_census_mules`: reduced uniform country smoothing `+0.0005 -> +1e-6` across 229 countries (`ANOMALY_TYPE | B_CC` & `HLAST_CC` restored toward real `0.193–0.202`).
   - `ROMANCE_SCAM`: fixed `pay_ccy[blk]` to draw victim ordering home currency at the 10M `0.948` rate (previously copied pre-mule `pay_ccy[anchor]` at `0.839`) and recomputed `routes["conv_cnt"][blk]` via `home_ccy`.
   - `CEO_SCAM`: tuned GMM offset `-0.20 -> -0.08` and aligned `p_o_home` on non-home `CEO_SCAM` (`0.25`) and `DUPLICATE_PAYMENT` (`0.35`, rescaling `local_raw` by `old_fx/new_fx` before rounding).
   - `generate_routes`: raised non-Direct `mid_pool` home-currency permutation swap rate `0.008 -> 0.014`.
5. **Structured `s123` `fn_only` fix & herding memory cleanup** (`gen/text_engine.py`):
   - Fixed `_build_party_base` (`is_123`): `fn_only` branch now emits `<first_name> <last_name>` when `is_123` is `True` (real `s123` has `0/23,467` O and `1/21,510` B rows with `<first_name> <other_words>`).
   - Kept `_make_len_tails` real-short lookup across same-side pools with `src[:L]` fallback so genuine short lengths (`<city:*:2>`) remain populated when no Faker pool has `len=2`.
   - Cleared herding candidate buffers (`cand_txt`, `cand_idx`, `cand_val`, `cand`, `flat_prof`) + `gc.collect()` right after `_target_herd_ordering` and `herd_beneficiary_profiles`.

## Validation results (`PYTHONHASHSEED=12345`, isolated fresh-unzip run, `v51.csv`)

- **Runtime & memory**: `710.95s` wall (`707.97s` internal timer — ~100s faster than `v50`), `712.8 MB` peak sampled RSS, `0` strong composite-key duplicates vs 10M originals.
- **CSV / Schema**: Strict check PASS (`1,000,000` rows, 20 columns, `USD_AMOUNT in [0.01, 37,928,211,760.00]`).
- **`output.csv` SHA-256**: `d591be5abac5e248d2baa8b5379b3ac91e06f2f777b6fc197bdd9dc1487d025c`.

| Metric | Real (`B vs A` noise) | `v37` (A / B) | `v49` (A / B) | `v50` (A / B) | `v51` (A / B) |
|---|---:|---:|---:|---:|---:|
| `score.py` composite | 99.310 | 99.256 / 99.307 | 99.287 / 99.341 | 99.299 / 99.351 | **99.307 / 99.348** |
| Distributions (16 cols JSD) | 0.00943 | 0.00973 / 0.00942 | 0.00952 / 0.00923 | 0.00927 / 0.00899 | **0.00925 / 0.00904** |
| Text JSD | 0.00258 | 0.00339 / 0.00337 | 0.00238 / 0.00233 | 0.00238 / 0.00234 | **0.00239 / 0.00232** |
| Theil's U 20x20 MAE (MAX) | 0.00031 (0.0078) | 0.00063 / 0.00065 | 0.00062 / 0.00064 | 0.00057 / 0.00054 | **0.00046 / 0.00045 (0.0073 / 0.0096)** |
| Theil's U Ext MAE | 0.00016 | 0.00038 / 0.00044 | 0.00031 / 0.00038 | 0.00032 / 0.00038 | **0.00024 / 0.00028** |
| Bank Graph JSD | 0.02225 | 0.02321 / 0.02046 | 0.02332 / 0.02027 | 0.02304 / 0.02030 | **0.02277 / 0.02061** |
| `score_plus.py` ext (A) | — | 99.215 | 99.274 | 99.320 | **99.341** |
| `BENEFICIARY_BIC8` TVD / JSD | 0.02739 / 0.05385 | — | — / 0.05358 (A) | 0.02751 / 0.05263 (A) | **0.02632 / 0.05211** (A), **0.02650 / 0.05264** (B) |
| `ep_clust` (`wcc` / `lc_JSD`) | 1 / 0.02100 | — | — | 3 / 0.07638 (A) | **1 / 0.06226** (A), **0.05823** (B) |
| `acct_graph`: `reciprocal_pairs` | 0.0081 / 0.0084 | — | 0.0048 | 0.0045 | **0.0082** |
| `acct_graph`: `sdeg_w` / `rdeg_w` | 0.0099 / 0.0050 | — | 0.0293 / 0.0154 | 0.0143 / 0.0145 | **0.0124 / 0.0139** |
| `acct_graph`: `both_vol_corr` | 0.8231 | — | 0.8168 | 0.8177 | **0.8221** |
