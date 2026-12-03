# Generator changelog (v37 → v57)

Team DDoS · UMDAC Datathon 2026 Grand Finale · Swift synthetic payment generator.

Every version below was run end to end (1,000,000 rows) and scored with our local scorer
(`final/generator/scorer/score.py`) against two disjoint real samples: **A** (used while building) and **B**
(held out). A change was kept only if it helped on both. Source for each version is in
`final/generator/experiments/v38_text/` … `v47_text/`, `v49_acctgraph/`, `v50_dist/`, `v51_all/`, `v52/`, `v53/`, `v54/`, `v55/`, `v56_lb/`; ZIPs are in `final/generator/dist/`.

## Summary

| Version | What changed | Local score A / B | Text A / B | Distributions A / B | Kept |
|---|---|---:|---:|---:|:-:|
| v37 | Baseline (leaderboard-shaped run never scored: see v37e) | 99.256 / 99.307 | 0.00339 / 0.00337 | 0.00973 / 0.00942 | — |
| v37e | Grader fixes only; output byte-identical to v37 | same | same | same | ✔ |
| v38 | Uncapped tag-length bins + beneficiary profile herding | 99.263 / 99.314 | 0.00312 / 0.00308 | same | ✔ |
| v39 | Single-use beneficiary accounts vary profile per row | 99.264 / 99.314 | 0.00311 / 0.00310 | same | ✘ alone |
| v40 | Rare-length tail items reachable only by herding | 99.269 / 99.321 | 0.00288 / 0.00284 | same | ✔ |
| v41 | Tails only for lengths ≥ 3 per 1M real rows | 99.273 / 99.324 | 0.00278 / 0.00271 | same | ✔ |
| v42 | Per-row tag-count maxima (stop/finance/other words) | 99.275 / 99.327 | 0.00268 / 0.00259 | same | ✔ |
| v43 | Beneficiary one-row share scaled 0.988 | 99.275 / 99.331 | 0.00275 / 0.00264 | 0.00962 / 0.00934 | ✔ |
| v44 | One-cent payments (50.9 per 1M real) | 99.277 / 99.334 | same | 0.00954 / 0.00925 | ✔ |
| v45 | Rounding-tier shift toward round amounts | 99.278 / 99.335 | same | 0.00950 / 0.00920 | ✔ |
| v46 | Unstructured `<other_words>` length tail extended | 99.279 / 99.335 | 0.00271 / 0.00263 | same | ✔ |
| v47 | Ordering herding down to 6-row accounts | 99.286 / 99.341 | 0.00243 / 0.00238 | 0.00950 / 0.00920 | ✔ |
| v48 | One-off bank-pair rate (graph) | noise only | — | — | ✘ |
| **v49** | **Account graph (both-role customers, small-pays-small) + Arabic/Japanese/Hebrew transliteration** | **99.287 / 99.341** | **0.00238 / 0.00233** | **0.00952 / 0.00923** | **✔** |
| **v50** | **CURRENCY_CODE IPF, USD_AMOUNT shift, mule route recompute, Indirect conv swap, ordering tail + short accts** | **99.299 / 99.35** | **0.00238 / 0.00234** | **0.00927 / 0.00899** | **✔** |
| **v51** | **Cross-bank reciprocal pairs, corridor sparsity, IBAN/details & text upgrades** | **99.31 / 99.35** | **0.00239 / 0.00232** | **0.00925 / 0.00904** | **✔** |
| **v52** | **Endpoint clustering, per-role cell deg & k=2..8 repeat bijection, stratified anom/biz guard, char mix & heavy ln herd** | **99.32 / 99.35** | **0.00234 / 0.00231** | **0.00922 / 0.00895** | **✔** |
| **v53** | **8M text targets, residual char tilt, multi-bank B accts, degree/both-role balance & stratified anom** | **99.33 / 99.35** | **0.00219 / 0.00215** | **0.00917 / 0.00890** | **✔** |
| **v54** | **Both-role curve + `j_scale` (`n_recv=414,357`), B `fn_only`/street `<other_words>`, O char tilt (`score_plus 99.38`)** | **99.32 / 99.35** | **0.00219 / 0.00211** | **0.00919 / 0.00894** | **✔ candidate** |
| **v56** (`v56_lb`) | **v53 + CSV format like the original (empty `ANOMALY_TYPE` unquoted, CRLF), trailing-empty-line rule, ≤1 comma, digits kept in their own runs** | **99.32 / 99.35** | **0.00223 / 0.00219** | **0.00917 / 0.00890** | **✔ final candidate** |
| **v57** | **v56 + busiest 20,000 accounts take the real busiest account numbers (Station 2E)** | **99.31 / 99.34** | **0.00226 / 0.00223** | **0.00944 / 0.00917** | **✔ submitted (final)** |
| *Real B vs A* | *Two real samples compared* | *99.31* | *0.00258* | *0.00943* | |

Text and distribution columns are distances (lower is better). Theil's U MAE stayed at 0.00060–0.00065 and the
graph distance at 0.0232–0.0233 / 0.0203–0.0205 (A / B; real B vs A 0.0223) throughout, apart from run-to-run
noise (real B vs A Theil's U MAE is 0.00031, so that pillar still has a gap we could not close).

Leaderboard (weights Graph 20% · Distributions 64% · Text 16%): v37e scored **95.89** (Graph 88.1 · Distributions 97.5 ·
Text 99.2); v53 scored **95.96** (Graph 88.3 · Distributions 97.5 · Text 99.2), 5th of 10; the final submission, v57,
scored **95.95** (same three parts). v57 Docker: 1,784.5 s internal on a busy laptop, 1,452 MB peak RSS. Local gains no longer
show on the leaderboard, so v56 targets text defects our scorer does not measure (wide audit: mean text distance
0.0113 → 0.0102); see `experiments/v56_lb/NOTES.md`.

## Details

### v54 — Both-role curve + `j_scale`, B `fn_only`/street `<other_words>` grammar & O-side char tilt (candidate)
Builds on `v53` (full details in `final/generator/experiments/v54/NOTES.md`):
- **Account graph & both-role balance (`gen/parties_route.py`)**: Calibrated `P_SEND_BOTH`, `P_RECV_BOTH`, `BOTH_N_SCALE = 1.175`, `BOTH_RANK_NOISE = 0.365`, `j_scale` (`1.0182` B / `1.0115` C), `REPEAT_P = 0.0720`, and `shares_1send` (`{8:0.0325..2:0.1610}`). `n_recv` moves `412,183 -> 414,357` (real A `414,097` / B `414,431`), `accounts_in_both_roles` hits `49.9%` vs `50.0%` (`0.00508 -> 0.00106`), `both_vol_corr = 0.8249` (real `0.8231`), `rdeg_w` drops `0.01370 -> 0.01219`, `rdeg_u` drops `0.0081 -> 0.0075`, and `in_distinct` drops `0.0101 -> 0.0090`. `score_plus.py` extended score rises to **`99.38 / 100`** (`extra mean excess` **`0.0048 -> 0.0039`**).
- **Text grammar & char tilt (`gen/text_engine.py`, `ref/world_char_tilt.json`)**: Shifted `0.0065` from `fn_ln` to `fn_only` on Beneficiary accounts (`B_bg` `0.03350 -> 0.03196`), conditioned `<other_words>` mid/tail placement on house-number presence (`BENEFICIARY_TOKENS.tag_len[street]` `0.00612/0.00644 -> 0.00471/0.00501`, below `0.00489` noise floor on A; `O_bg` `0.03133 -> 0.03013`), and applied step-2 Ordering char tilt (`ORDERING_DETAILS A-Z0-9 JSD` `0.00580 -> 0.00394`; `score_plus` `O/B_DETAILS_char_mix` `0.00688/0.00634 -> 0.00586/0.00577`; `score.py B` Text JSD `0.00215 -> 0.00211`).
- **Verification**: Package `final/generator/dist/submission_v54.zip` (`4,509,827 B` uncompressed, 23 entries, `NOTES.md` excluded, `0` strong duplicates vs 10M); offline Linux Docker PASS exit `0` (`640.80s` internal, `1477.8 MB` peak RSS, `472.3 MB` `output.csv`).

### v53 — 8M text targets, residual char tilt, multi-bank B accts, degree/both-role balance & stratified anomalies
Builds on `v52` (full details in `final/generator/experiments/v53/NOTES.md`):
- **8M text & alphanumeric mix**: Rebuilt `world_text_targets.json` across 8M non-A/B rows, updated `world_char_tilt.json` using residual `A-Z0-9` adjustments (`DETAILS_char_mix` `0.0080/0.0076 -> 0.0069/0.0063`), fixed `_make_len_tails` double-`<` concatenation (`BENEFICIARY_DETAILS.tag_count` `0.00106/0.00116 -> 0.00047/0.00070`), calibrated IBAN `has_acct` & `B_B`/non-IBAN `B_C` noise lines, and refined pre-street `<other_words>` placement (`t2_mid12`). Text JSD drops to **`0.00219 / 0.00215`** (A / B).
- **Accounts, multi-bank & bank graph**: Added Jensen-compensated cell `u_eff`, tuned per-role cell degree knobs (`ORDERING_ACCOUNT.tx_per_acct` `0.01115/0.01175 -> 0.00919/0.00923`, `BENEFICIARY_ACCOUNT.tx_per_acct` `0.00742/0.00802 -> 0.00631/0.00731`), `BOTH_N_SCALE = 1.139` (`wcc_size` `0.0057 -> 0.0042`), non-IBAN multi-bank `BENEFICIARY_ACCOUNT` clusters (`3,155` accts, `multi_type=0`), isolated-RNG tail self-loop swaps (`257` rows / `111` edges vs v52 `287/135`; `ep_clust lc_JSD` `0.02963 / 0.03199`), and `vis_k >= 4` conversion adjustment (`CURRENCY_CONVERSION_COUNT` `0.00286/0.00258 -> 0.00260/0.00220`).
- **Stratified anomalies**: Variance-reduced `_strat_pick` on `(vk2, dur<=100, ln_usd_raw)` cuts `USD_AMOUNT` KS to **`0.00134 (A) / 0.00089 (B)`** (`log10_W1 = 0.00171 / 0.00163`).
- **Checks on `v53` (`submission_v53.zip`, `4,509,600 B` uncompressed, 0 strong duplicates vs 10M)**:
  - Windows isolated run (`PYTHONHASHSEED=12345`): `402.43s`, `938.3 MB` peak RSS, `472.3 MB` CSV, SHA-256 `15ba5acddb29fbae49d5547dbe62fa2013de8771e6a682e9d60dcdeed0e32ff3`.
  - Linux Docker `--network none` (`umdac-swift-eval:latest`): PASS exit `0`, `431.49s` internal (`439.97s` wall), `1468.1 MB` peak RSS, `472.3 MB` CSV, matching deterministic counts.
  - `score.py` A / B: `99.33 / 99.35`; `score_plus.py` A: `99.36 / 100` (`extra mean excess = 0.0048`).

### v52 — endpoint clustering, degree calibration, stratified anomalies, heavy last-name herding & biz tail guard
Builds on `v50` and `v51` (full details in `final/generator/experiments/v50_dist/NOTES.md`, `v51_all/NOTES.md`, and `v52/NOTES.md`):
- **Endpoint clustering & account graph**: Added `_cluster_tail_swaps` within `(occ, bcc)` (`ep_clust` avg `0.4958 -> 0.5196`, `lc_JSD` `0.0643 -> 0.0424`), per-role `O_B/O_C` and `B_B/B_C` degree calibration, and within-`(b_bank, b_is_B)` 1-sender repeat bijection for `k=2..8` (`recv_k1_n2_n3_n5`: `0.05/0.02/0.01 -> 0.16/0.09/0.04`, real `0.17/0.10/0.05-0.06`; `in_distinct` `0.0221 -> 0.0121`). Bank graph distance improves to `0.02225 / 0.02044` (A / B, matching real noise `0.02225`).
- **Amounts & anomalies**: Adjusted `ROUND_SHIFT["plain_integer"]` to `-0.0076`; isolated `anom_sel_rng` / `anom_amt_rng`, set `n_ff_b = 0.78`, `mule_pool = 200`, `p_rom_hc = 0.958`, Hamilton-stratified `ROMANCE_SCAM` blocks, and stratified Normal-quantile anomaly amounts (`ff_ks`, `a0`, `CEO` GMM). Theil's U 20x20 MAE is `0.00047 / 0.00047` (max `0.0077 / 0.0093`).
- **Text & character mix**: Updated `world_char_tilt.json`, expanded `_FIT_LETTERS`, emitted `","`/`"."` (`35%/65%`) in `_fit_char_mix` (`DETAILS_char_mix` `0.0090/0.0078 -> 0.0080/0.0076`), added heavy beneficiary `last_name` herding (`vol >= 15`), and guarded rare business lengths (`L >= 49` only when global budget `T_all >= 1.2 * vol`, dropping `tag_len[business]` `0.01553 -> 0.00988` A / `0.00918` B).
- **Checks on `v52` (`submission_v52.zip`, `4,497,232 B` uncompressed, 0 strong duplicates vs 10M)**:
  - Windows isolated run (`PYTHONHASHSEED=12345`): `511.71s`, `781.7 MB` peak RSS, `472.3 MB` CSV, SHA-256 `3fa8e0c83a792092613b742a79c2c653ad1b6d3eb962989779e4f3b4379c4e09`.
  - Linux Docker `--network none` (`umdac-swift-eval:latest`, `3.495 GiB` local WSL2 VM): PASS exit `0`, `1484.9 MB` peak RSS, `472.3 MB` CSV (`4844.29s` internal on throttled overnight VM).
  - `score.py` A / B: `99.32 / 99.35`; `score_plus.py` A: `99.36 / 100` (`extra mean excess = 0.0046`, down from `0.0052` in v51 and `0.0060` in v50).

### v49 — account graph + transliteration (candidate)
Graph is the leaderboard's weakest pillar (88.1), yet score.py's bank-graph checks already match real data, so v49
targets the graph of **accounts** (who pays whom), which none of our scorers measured closely. New checker:
`final/generator/scorer/acct_graph_check.py`. Calibration targets come from a 1M-row sample in neither A nor B.
- **Both-role customers**: which senders also receive now follows the real chance by volume (26% of one-payment
  senders, ~100% of 8+), and they are paired with receivers by volume rank, so busy senders are busy receivers.
  Correlation of log sent / log received for the same account 0.19 → 0.82 (real 0.82); received payments going
  to accounts that also send 34% → 58% (real 60%).
- **Station 2A, small pays small**: one-payment senders pay one-payment receivers slightly more often (real 37.6% vs
  31.2% for the busiest senders; v47 flat 34%). A volume-preserving reshuffle inside each receiver bank and type.
  Connected pieces of the account graph 15,948 → 21,908 (real 21,676 / 21,879); component-size JSD
  0.038 → 0.006 (real noise 0.004). Pair multiplicity 0.0119 → 0.0102 (A), 0.0106 → 0.0087 (B; noise 0.0085).
- **Transliteration**: Swift's text keeps characters anyascii drops. Arabic `ى` is `~` (`MWS~`), Japanese `々` is `"`
  (`ZUO "MU`), and Hebrew alef/ayin/bet are `A`, `` ` ``, `B` (v47 wrote `'`, `'`, `V`: 1,823 apostrophes per
  300k Israeli rows vs 28 real). Pools are rewritten when they load (`ref/world_translit_fix.json`, 20 KB, for
  Hebrew). DETAILS character mix 0.0112 / 0.0108 → 0.0093 / 0.0088 (A), and the text pillar improves on A and B.
- Score.py's own pillars are unchanged or better on both samples; 0 rows identical to the 10M; same runtime and
  memory as v47. Tried and dropped (repeat payees to light receivers, narrower business sender volumes, a
  punctuation tilt): see `final/generator/experiments/v49_acctgraph/NOTES.md`.

### v37e — grader fixes (output unchanged)
- `main.py` adds its own folder to `sys.path`, so `gen/` imports however the grader loads `main.py`.
- `main.py` no longer deletes `output.csv` before writing. The grader pre-creates the file in a folder we cannot
  delete from; the organiser confirmed the two failed uploads were "a permissions issue on trying to os.remove
  your OUTPUT_CSV". The file is now opened in place (`r+b`) and truncated, falling back to `wb` if missing.
- Reproduced and verified in Linux Docker with the grader's permissions (root-owned folder, writable
  pre-made `output.csv`, run as the notebook user): v37b crashed with the same error, v37e passed.

### v38 — text: uncapped bins + beneficiary profile herding
- `gen/text_calib.py`: tag-length caps raised (business 40→90, company_keyword 14→30, city 30→54,
  street 40→65, last_name 20→41, first_name 20→24, other_words 60→75). The old caps lumped 1–3% of real lengths
  into one top bin, so herding over-filled whichever long length it drew. `ref/world_text_targets.json` rebuilt
  with `build_ref/text_targets.py` from 2M rows in neither sample A nor B (aggregate counts only).
- New Station 6C (`TextEngine.herd_beneficiary_profiles`): beneficiary accounts with ≥ 8 rows (16,140 accounts,
  48% of rows) choose among 16 Faker profiles so all beneficiary rows together match the real histograms.

### v40 / v41 — text: rare-length tails
- Most remaining tag-length error came from lengths real data has but our pools never produced (empty bins
  cost a lot of JSD). The grammar length tables were trimmed (city ≤ 37, names ≤ 16) and 500-item pools cannot
  hold lengths rarer than 1/500 per country.
- One synthetic item per missing length per country and side (first/last name, business, street, city), built
  by joining two pool items or taking a prefix, appended *after* the 500 normal items. Ordinary draws never reach
  them; only herding candidates do (4% per field), and herding keeps them only when they help.
- Single-use beneficiary accounts (33.7% of beneficiary rows) may switch profile between per-row candidates.
- v41: tails only for lengths with ≥ 3 expected real rows per 1M, so herding cannot place lengths a 1M sample
  almost never has. Beneficiary city length JSD 0.0174 → 0.0046 (real 0.0042).

### v42 — text: per-row tag-count maxima
Real rows never carry more than 4 stop words, 3 finance words, 3 single other words or 4 `<other_words>` spans;
we sometimes produced 5–6. Per-row herding now only keeps such a candidate when every candidate breaks the rule.
Stop-word count JSD 0.0061 → 0.0011 (beneficiary).

### v43 — accounts: beneficiary payments per account
Too many one-payment beneficiary accounts (81.51% vs 81.06%) and too few two-payment ones (7.57% vs 8.16%).
The per-bank one-row target is scaled by 0.988 (`parties_route.BEN_F1_SCALE`), tuned on the account stage alone.
Beneficiary payments-per-account JSD 0.0135 → 0.0084 (real 0.0054). Keeping more accounts at exactly 2 rows and
changing the spread made it worse; the same change on the ordering side gave no reliable gain.

### v44 / v45 — amounts
- v44: real data has 50.9 one-cent payments per 1M rows (509 in the 10M); a log-normal gives 1–2. That share of
  normal rows is set to 0.01 in local currency (own random stream). A heavier-tailed amount residual was also
  tried and made things worse.
- v45: USD-currency rows show more 1×10ᵏ / one-digit / 5×10ᵏ amounts and fewer plain integers and two-digit
  amounts than the calibrated rounding mixture; the tier weights are shifted accordingly (`ROUND_SHIFT`).
- `USD_AMOUNT` JSD 0.0093 → 0.0074 (A), 0.0100 → 0.0078 (B); real B vs A 0.0060.

### v46 — text: `<other_words>` length tail
The unstructured `<other_words>` length tables stopped at 52 / 48 (real ~75). They are extended with the held-out
real tail, scaled to the table where the two overlap. Beneficiary `<other_words>` length JSD −0.005 to −0.007.

### v47 — text: wider ordering herding (final)
Ordering account herding now covers non-skeleton accounts with ≥ 6 rows (was ≥ 15) with 16 candidates (was 24),
so many more ordering rows can use the rare-length tails. Text distance 0.00271 → 0.00243 (A), 0.00263 → 0.00238
(B), now below the real-sample level, so further text tuning would be fitting our own scorer.

### Tried and dropped
- v39 alone (single-use profile freedom without tails): no gain.
- v40 without the 3-per-1M rule: placed lengths real samples almost never contain.
- Amount mixture with heavier tails; `keep2` and spread changes for account volumes; ordering one-row scale.
- v48 graph: scaling the one-off bank-pair rate only moved the graph score with random noise; the graph is
  already at the real-sample level (0.0232 on A, 0.0203 on B; real B vs A 0.0223).

## Checks on the final build (v47)

- 16 non-text columns: unchanged from v46 (v43–v45 changed accounts and amounts; v46–v47 text only).
- Rows identical to a row of the original 10M: **0**.
- Local run: 532 s, 1.4 GB peak. ZIP 4,411,730 B uncompressed (limit 5,000,000).
- Linux Docker grader-style test (official image, no network, root-owned folder, pre-made writable
  `output.csv`, run as the notebook user, `main.py` loaded by path): **passed**, 609 s, 1.48 GB peak.
- Output identical on Windows and Linux: SHA-256 `77b8cd1b6c2e0d517a62c6419c2cadf4c74909bd112cfeec0ec96e74f6502cfb`.

## Known remaining gap

Theil's U MAE is 0.00063 / 0.00065 (A / B) against 0.00031 for two real samples. It is spread over many pairs;
the largest are ORDERING_ACCOUNT given ORDERING_BIC8 (0.627 vs real 0.617) and the reverse (0.222 vs 0.214),
i.e. our busiest ordering accounts sit slightly more inside single banks than real ones. Closing it would mean
re-tuning the top-account anchors per bank, which risks the account, graph and distribution matches above, so it
was left as is.

## Risks

- Peak memory rose from ~1.0 GB (v37e) to ~1.4 GB because of the extra herding. The grader's memory limit is
  unknown; a memory failure would show as "failed", and failed uploads do not count against the 3 attempts.
- All gains are on our local scorer. Swift's official metric is unknown; the leaderboard is the real test.
