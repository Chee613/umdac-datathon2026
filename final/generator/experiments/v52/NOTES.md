# v52: endpoint clustering, account-cell degree calibration, k=2..8 same-sender bijection, anomaly/business herding fixes

Package: `final/generator/dist/submission_v52.zip` (`4,497,232 B` uncompressed / `3,438.1 KB` compressed; strictly under `5,000,000 B` cap; `NOTES.md` excluded from archive). Built from `final/generator/experiments/v52/` on top of `v51_all/`.

## Changes implemented

1. **Endpoint graph clustering & account-graph calibration (`gen/parties_route.py`)**
   - Added `_cluster_tail_swaps(deg_cap=60, n_iters=3)` inside `generate_routes` before `_bridge_wccs_swap`: performs degree-weighted triadic-closure swaps on non-backbone tail edges `(h1, hl)` within identical `(occ, bcc)` pairs, preserving bank degrees, weights, and corridor counts (`ep_clust` avg `0.4958 -> 0.5196` vs `A=0.5256, B=0.5188`; `lc_JSD` `0.0643/0.0559 -> 0.04239/0.03836`).
   - Recalibrated per-role cell parameters (`O_B: 0.999/1.32/0.45/0.65`, `O_C: 0.992/1.00/0.0/1.0`; `B_B: 0.996/1.42/keep2=0.0/0.85/1.12`, `B_C: 0.994/1.64/keep2=0.05/0.85/1.10`) in `_assign_bank_cell_accounts`.
   - Added within-`(b_bank, b_is_B)`-cell 1-sender repeat bijection for `k=2..8` receivers (`{8:0.032, 7:0.038, 6:0.044, 5:0.054, 4:0.078, 3:0.098, 2:0.158}`) before residual `REPEAT_P = 0.074` in `add_repeat_payees` (`recv_k1_n2_n3_n5`: `0.05/0.02/0.01 -> 0.16/0.09/0.04` vs real `0.17/0.10/0.05-0.06`; `in_distinct` `0.0221 -> 0.0121`).

2. **Rounding shift & variance-reduced stratified anomaly generation (`gen/time_currency_amount.py`)**
   - Adjusted `ROUND_SHIFT["plain_integer"]` `-0.0098 -> -0.0076`.
   - Isolated anomaly selection (`anom_sel_rng`, `SEED + 8109`) and anomaly amounts (`anom_amt_rng`, `SEED + 9104`) from upstream `rng` draws, set `n_ff_b = 0.78` (`Real A+B = 0.780`), `mule_pool = 200` (`57 B + 143 C`), `p_rom_hc = 0.958`, and Hamilton-stratified `ROMANCE_SCAM` block country quotas (`world.cc_rom_o_probs`).
   - Stratified `ROMANCE_SCAM` `a0` (`3.84, 2.95`), `j_off`, `CEO_SCAM` GMM quantiles (`_nd.inv_cdf`), and `FAT_FINGER_MISTAKE` power shifts `ff_ks` (`[-2,-1,1,2,3,4,5]` with `[0.150, 0.045, 0.175, 0.270, 0.215, 0.115, 0.030]`), fixing `ANOMALY_TYPE | O_CC` (`0.1177` vs `A=0.1133`), `H1_CC`, `CURRENCY_CODE`, and `USD_AMOUNT` (`0.0988` vs `A=0.0911`, `0.0987` vs `B=0.0940`).

3. **Character mix, heavy last-name herding & rare business length guard (`gen/text_engine.py`, `ref/world_char_tilt.json`)**
   - Updated `ref/world_char_tilt.json` (`914 B`), expanded `_FIT_LETTERS`, and emitted `","` 35% / `"."` 65% in `_fit_char_mix` (`DETAILS_char_mix` `0.00904/0.00779 -> 0.0080/0.0076`).
   - Added 16-candidate Self-Consistent Expected-Marginal Kernel Herding on heavy (`vol >= 15`) beneficiary `last_name` (`arr[:, 1]`).
   - Added rare-business length capacity guard (`L >= 49` allowed only when global budget `T_all[off_biz + min(mx_biz, L)] >= 1.2 * vol`) inside `herd_beneficiary_profiles` (`BENEFICIARY_TOKENS.tag_len[business]` `0.00995 -> 0.00988` A / `0.00947 -> 0.00918` B).

## Verification summary (`PYTHONHASHSEED=12345`, isolated ZIP run)

- **Windows isolated run (`check_submission.py`)**: **`511.71s`** wall (`509.35s` internal), **`781.7 MB`** peak RSS, CSV **`472.3 MB`** (`1,000,000` rows, `20` cols, `USD_AMOUNT in [0.01, 10,551,632,165.91]`), **SHA-256** `3fa8e0c83a792092613b742a79c2c653ad1b6d3eb962989779e4f3b4379c4e09`.
- **10M duplicate & schema audit**: **0** strong composite-key duplicates vs `data/payments.parquet`; schema/formatting PASS.
- **Offline Linux Docker (`run_in_docker.ps1 --network none`, `umdac-swift-eval:latest`, local VM `Mem=3.495 GiB`)**: PASS exit `0`, **`1484.9 MB`** peak RSS, **`472.3 MB`** `output.csv`, matching deterministic counts (`149,103` O-accts, `413,103` B-accts, `1,549` reciprocal swaps, `15,137` heavy / `14,107` changed); VM runtime `4844.29s` internal (`4874.35s` wrapper) on throttled overnight 3.49 GiB Docker VM (`10activate-conda-env.sh` hook alone ~102s in probe).

| Metric | Real (`B vs A`) | `v50_dist` (A / B) | `v51_all` (A / B) | **`v52` (A / B)** |
|---|---:|---:|---:|---:|
| `score.py` composite (`dist`) | `99.31` (`0.00690`) | `99.299` / `99.35` (`0.00649`) | `99.31` (`0.00693`) / `99.35` (`0.00652`) | **`99.32` (`0.00683`) / `99.35` (`0.00647`)** |
| Distributions (16 cols JSD) | `0.00943` | `0.00927 / 0.00899` | `0.00925 / 0.00904` | **`0.00922 / 0.00895`** |
| Text JSD | `0.00258` | `0.00238 / 0.00234` | `0.00239 / 0.00232` | **`0.00234 / 0.00231`** |
| Theil's U 20x20 MAE (MAX) | `0.00031` | `0.00057 / 0.00054 (0.0129)` | `0.00046 (0.0073) / 0.00045 (0.0096)` | **`0.00047 (0.0077) / 0.00047 (0.0093)`** |
| Graph JSD (Bank) | `0.02225` | `0.02304 / 0.02030` | `0.02277 / 0.02061` | **`0.02225 / 0.02044`** |
| `score_plus.py` ext (A) | — | `99.32` (excess `0.0060`) | `99.34` (excess `0.0052`) | **`99.36` (excess `0.0046`)** |
| `ep_clust` avg (`lc_JSD`) | `0.5256 / 0.5188` (`0.0175`) | — | `0.4958` (`0.0643 / 0.0559`) | **`0.5196` (`0.0424 / 0.0384`)** |
| `USD_AMOUNT` KS / `log10 W1` | `0.00079 / 0.00109` | `0.00097 / 0.00157` (A) | — | **`0.00383 / 0.00184` (A)**, **`0.00424 / 0.00178` (B)** |
