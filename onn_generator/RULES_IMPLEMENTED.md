# Rules implemented — evidence, code location, ablation impact

Every "measured" value below was produced in this session by the scripts in `onn_generator/analysis/`
(or `build_ref/`) on `data/payments.parquet` (10,000,000 rows, CSV order). Status: **confirmed** (data agrees
with the doc value), **adjusted** (rule holds, parameter differs), **rejected** (data disagrees), **open**.
Ablation impact (last column) is filled in Phase 6 from `reports/ablation_*.json`.

## Phase 1 verification table

| # | Rule (BUILD_PROMPT §4.4 / §6) | Doc value | Measured (script) | Status | Code |
|---|---|---|---|---|---|
| F1 | Rows / columns after conversion | 10M × 20 | 10,000,000 × 20 (`00_convert_ordered.py`) | confirmed | — |
| F2 | EPOCH range | 1,682,853,746 → 1,690,797,361 | same (duckdb, `_db.py`) | confirmed | `stations.clock` |
| F3 | Currencies / top shares | ~155; EUR 31.99, USD 17.03, GBP 8.74, CHF 8.04 | 155; 31.99 / 17.03 / 8.74 / 8.04 % | confirmed | `stations.currency_conv_duration` |
| F4 | PARTICIPANT_COUNT ~ 2 + Geometric(1/e) | 63.2 / 23.2 / 8.6 / 3.1 % | 63.23 / 23.24 / 8.55 / 3.14 %; ratios 0.368 | confirmed | `stations.routes` (10M k-histogram thinned) |
| F5 | TRANSACTION_TYPE: Direct ⇔ PC=2 | 63.23 / 32.61 / 4.16 % | Direct ≡ PC=2 (exact); 63.23 / 32.61 / 4.16 % | confirmed | `pipeline` |
| F6 | CONTINUITY_QFLAG = N ⇔ `...` in path | 7.67 % exact | 767,204 N rows = 767,204 paths with `...` | confirmed | `pipeline` |
| F7 | Hidden link: 5 % per link, extension 5 % | 5 % / 5 % | P(hidden) 0.04992; P(extend \| hidden) 0.0502; '...' count = len(path) − PC exactly | confirmed | `stations.routes` (`hidden_hist`) |
| F8 | Start / end swap independent | 4.985 / 4.995 % | 4.985 / 4.995 %, both 0.247 % (indep. 0.249 %) | confirmed | `stations.routes` |
| F9 | Swapped-in ORDERING_BIC8 distribution | (not documented) | ≈ hops[1] marginal (JSD 0.056 vs noise floor 0.054); stored as empirical swap pool | new | `ref/banks.npz:sw_o` |
| F10 | Swapped-in BENEFICIARY_BIC8 distribution | (not documented) | NOT the hops[-1] marginal (JSD 0.19 vs floor 0.053): own empirical pool | new | `ref/banks.npz:sw_b` |
| F11 | Scams never end-swap; romance never start-swaps | yes | ROMANCE 0/0, CEO 0 end, ACCT_REPL 0 end | confirmed | `anomalies.select` |
| F12 | Covered keyed on (hops[1], hops[-1]), deterministic | 21,432 pairs, 0 mixed | 21,432 Covered of 618,342 non-direct pairs (3.466 %), 0 mixed | confirmed | `ref/corridors.npz:cov` |
| F13 | PC independent of the corridor | — | Direct share 62.9 % on Covered pairs vs 61.0 % others (pair-level) | confirmed | `stations.routes` |
| F14 | Middle hops independent of endpoints | — | same-country rate mid vs h1 5.70 % vs 5.68 % expected; 0.6 % paths repeat a bank (draw with replacement) | confirmed | `ref/banks.npz:mid_n` |
| F15 | (h1,hl) corridor counts, w≥2 edges | 573k edges, 96.1 % | 571,071 edges (normal rows) carry 96.07 %; 392,172 singleton rows = residual | confirmed | `ref/corridors.npz` |
| C1 | Local clock, UTC via hops[1] January offset | AU +11, IN +5.5, IR +3.5 | 100.0000 % rows inside 1 May–30 Jul local; 7 tz-data drifts fixed from data (UA +2, BR −3, CA −5, RU +3, XK +1, JO +2, SY +2) | confirmed | `stations.clock`, `world.json:tz_offset_h` |
| C2 | hops[1] (not ORDERING_BIC8) drives the clock | — | cross-tz swapped rows (396,643): Saturday 3.46 % / 07h jump 3.48× via hops[1] vs 5.88 % / 0.95× via ORDERING_BIC8 | confirmed | `stations.clock` |
| C3 | ISO week weights q/200 | [15,10,10,17,17,15,17,24,19,10,12,15,19] | 0.0749 0.050 0.050 0.085 0.085 0.075 0.0852 0.1201 0.095 0.0498 0.0599 0.0751 0.095 | confirmed | `world.json:week_share` |
| C4 | Weekday weights | 19,17,17,18,19,3.5,6.5 % | 19.01, 17.00, 17.00, 18.00, 19.00, 3.49, 6.49 % | confirmed | `world.json:weekday_share` |
| C5 | Hour step curves, ~3.7× jump at 07:00 | 3.7× | weekday B 3.66×, C 3.90×; Sat/Sun 1.6–1.8×; 6 empirical 24-bin curves | confirmed | `world.json:hour_curves` |
| M1 | Currency chosen after route, Luce weights × route boost | ~100× on-route, ~11× EUR/USD off-route, 93.4 % home | Conditional-Luce MLE (MM algorithm): **A = 108.0, E = 11.52**; P(h1 home) by #distinct homes 0.9876/0.9400/0.9070/0.8806 obs vs 0.9879/0.9400/0.9068/0.8806 fit; 93.415 % home | confirmed (no 0.58 exponent / Newton solve needed) | `stations.currency_conv_duration`, `ref/currency.npz` |
| M2 | Currency follows hops[1] not ORDERING_BIC8 | — | swapped rows with different homes: 93.1 % hops[1] home vs 1.6 % ORDERING_BIC8 home | confirmed | same |
| M3 | CONVERSION_COUNT = adjacent visible hops with different home currency | 99.99998 % | **100.0000 %** (10,000,000/10,000,000) once ER→ERN is set | confirmed | `stations.currency_conv_duration` |
| D1 | Duration = Σ visible bank delays + Gamma(2,5) | — | on pairs known non-Covered: residual mean 10.00 s, SD 7.07 s, quantiles = round(Gamma(2,5)) to 0.1 s | confirmed | `b03_delays.py`, `stations.currency_conv_duration` |
| D2 | + delay of every visible ADJACENT Covered link (fixed U[0,600]) | — | 3/4-hop residual mean 59.8 s / SD 153.5 s without → **0.7 s / 20.2 s** with adjacent Covered links; link delays in [0,600] | confirmed | `ref/corridors.npz:link_*` |
| D3 | Covered row k≥3 adds no endpoint-pair delay | — | implied by D2 fit (endpoint pair not added) | confirmed | same |
| A1 | ln USD = α(cc_O) + 1.0·tier + 2·[O=B] + 2·[B=B] + N(0,2²) | 1.0 / 2.0 / 2.0 / 2.0 | within-country OLS β = (1.002, 1.998, 2.001), residual SD 2.026 (2.0 + rounding) | confirmed | `stations.amounts` |
| A2 | Tier follows ORDERING_BIC8, no receiver effect | — | swapped rows: OBIC tier gap 0.97 ln, hops[1] tier gap 0.006; receiver-country mean residual within ±0.009 | confirmed | same |
| A3 | Rounding mixture | 62.2 / 21.6 / 1.1 / 2.6 / 4.6 / 2.1 / 5.8 % | USD rows: 38.64 % whole-dollar; Poisson fit of grid counts: tiers ≈ int 0.265, s3 .009, s2 .024, s1 .047, q4 .020, q2 .071 (misfit concentrated in int/3-sig balance) | adjusted (doc shares kept) | `stations.apply_rounding` |
| A4 | Coarse snap: floor vs nearest vs team {1,5} cut 2.75/7.5 | conflict | Poisson deviance floor 223,672 / nearest 223,787 / team 225,728 → floor ≈ nearest, team cut-points rejected | adjusted: linear-nearest used, conflict unresolved at 0.05 % deviance | `stations.apply_rounding` |
| X1 | Daily FX random walk U[−1.5 %, +1.5 %], UTC midnight, broken pegs | SD 0.866 %; HKD 13.0, AED 14.1, SAR 12.1, QAR 14.8, XOF 23.6 % | 155 currencies recovered (mantissa of log rate; decade from 2023 levels): step SD **0.871 %**; drift HKD 13.0, AED 14.1, SAR 12.1, QAR 14.8, XOF 23.7 %; UTC boundary beats ±1 h (EUR hit 0.3158 vs 0.3096/0.3118) | confirmed | `analysis/a08_fx.py`, `ref/fx.npz` |
| P1 | Ordering customer domestic to ORDERING_BIC8 | 100 % | IBAN accounts: CC and bank4 = ORDERING_BIC8 100 %; ordering address country = bank country 100 % | confirmed | `gen/accounts.py`, `gen/text.py` |
| P2 | Beneficiary account belongs to BENEFICIARY_BIC8 | — | IBAN accounts: CC + bank4 = BENEFICIARY_BIC8 100 % | confirmed | same |
| P3 | Party type fixed per account | — | 0 type-mixed ordering or beneficiary accounts in 10M | confirmed | `stations.parties` |
| P4 | BENEFICIARY_TYPE from mirror customer (independent of payer) | 1M−cid mirror | P(B=B \| O=B) = P(B=B \| O=C) = 0.288; shared accounts' O/B type agreement 0.496 | confirmed | `stations.parties` (per-unit bt) |
| P5 | Beneficiary address country ≠ bank country | ~1 % equal | 0.98 % equal | confirmed | `gen/text.py` (mirror table) |
| P6 | ~2/3 domestic / 1/3 foreign beneficiaries | 2/3 | 64.3 % of beneficiary rows land on accounts that also send (log-activity corr 0.88); 35.7 % on accounts never seen sending (83.8 % singletons) | confirmed | per-bank unit multisets |
| P7 | Heavy-tailed account activity | Gini 0.867, top 1 % 46 % | 391,132 ordering accounts, top account 75,803 rows, top 1 % = 45.9 % rows | confirmed | `ref/parties.npz` (exact multiset thinning) |
| P8 | IBAN format & non-IBAN bank masks | 76 IBAN countries | IBAN = CC+2+bank4+14 digits (22 chars) in 76 countries, no mixed country; one dominant non-IBAN shape per bank (97.9 % of accounts) | confirmed | `gen/accounts.py` |
| T1 | Ordering text fixed per account | 100 % (docs) | **adjusted**: style + body (account line, name, address) fixed per account (body identical in 100.00 % of rows, accounts >= 20 rows, sample A); structured 1/2/3 text 100 % fixed; but the NOISE line varies per payment: its token kinds match the account's modal template in 82.3 % of rows; 67 % of rows sit on accounts with > 1 distinct DETAILS | adjusted | `TextEngine.prepare_ordering`, `_noise_from_template` (P_TEMPLATE 0.75 + fresh noise at base rate) |
| T2 | Beneficiary text: fixed identity, re-rendered per payment | re-drawn | same account shows same name/street/house/city/country but different order, components, noise | adjusted (identity fixed, rendering per payment) | `gen/text.py` |
| T3 | Style shares O / B | BIC-only 4.96 % (1.88+3.08) / 5.00 % (2.00+3.00); s123 16.0 / 15.0 % | O: 1.86 + 3.07 %, s123 15.9 %; B: 2.00 + 2.99 %, s123 14.9 % | confirmed | `text_grammar.json:style` |
| T4 | Continuous 35-char wrap of body + \n + noise | — | confirmed on examples; break on a space → no marker, mid-word → `<line_break:35k>`; s123 `2/` → `<line_break:33>` | confirmed | `TextEngine._wrap` |
| T5 | BIC masked as `<other_words:8>` on acct+BIC rows | 10–15 % | O 10.8 %, B 14.2 % of acct_bic rows | confirmed | `text_grammar.json:bic_mask` |
| T6 | `//` account lines → `/<separator:/>` | — | O 8.3 %, B 9.1 % of account lines | new | `TextEngine.render` |
| T7 | Faker locale per country (mixtures) | ~60 fixes | vocabulary-coverage search over 105 Faker locales: e.g. MA names ar_AA + addresses fr_FR, AF addresses fa_IR, CH de_CH+fr_CH, HN/GT/CO es_CO, MY/SG/ID id_ID, AO/MZ pt_PT, KH/BI/BF/BJ/HT/CM/MG fr_FR | confirmed / data-derived | `text_grammar.json:locale` |
| N1 | Anomaly counts in 10M | 2,476 / 1,940 / 945 / 679 / 649 / 317 | same | confirmed | `anomalies.plan` (hypergeometric 1-in-10) |
| N2 | Mule pool | 1,068 accounts, 28.5 % B | 1,068, 28.46 % B, 441 also in normal traffic | confirmed | `anomaly_params.json` |
| N3 | ROMANCE: C senders, blocks U{2..8}, ×1.5 steps, unrounded, route/duration copied | — | OT=C 100 %, 500 blocks sizes 2–8 ≈ uniform, median step ratio 1.500 (log SD 0.41), 2.2 % whole-dollar, path/duration/accounts/text identical in block, gaps ~ Exp(306 s) | confirmed | `anomalies.expand` |
| N4 | DUPLICATE: k∈{2..5} clones, timestamps U[a, a+7200] | — | 185 blocks (2:37, 3:43, 4:49, 5:56), everything identical except EPOCH | confirmed | `anomalies.expand` |
| N5 | CEO: B senders, 3-part amount mix | 21 % ≈ $331, 63 % ≈ $21k, 16 % ≈ $5.5M | OT=B 100 %; EM on ln USD: 10.9 % @ $47 (sd 2.7), 74.2 % @ $17k (sd 2.2), 14.9 % @ $5.9M (sd 0.77) | adjusted | `anomalies.amount_overrides` |
| N6 | FAT_FINGER ×10^k before rounding | k ∈ {−2,1,2,3,4} | USD-ccy whole-dollar 77.5 % (vs 38.6 % normal) consistent with ×10^k then rounding | confirmed (doc k) | `stations.amounts(ff_k)` |
| T8 | Address part absent in ~6 % of free bodies | — | 6.18 % of free-style bodies carry no address tag (so no country) | new | `TextEngine.p_addr_empty` |
| T9 | Name skeleton / keyword / business length depend on the address country | — | sample A vs independent 1M population draw: keyword-length JSD 0.012; a country-blind generator 0.119 (CN companies end "GONG SI" -> keyword "SI" = 26 % of B keywords) | new | per-(role,type,country) name skeletons, per-country business-length PMF |
| T10 | Romance victims are customer-level, population-weighted | (docs: 68 % no normal tx) | sender country IN 18.9 %, CN 17.6 %, US 5.3 %, BR 3.4 %, ID 3.0 % (normal traffic: US 15.8 %); 68.8 % of victim accounts never appear in normal traffic | new | `anomalies.select` |
| T11 | Faker list order depends on PYTHONHASHSEED (e.g. it_IT cities from a set) | team finding | all provider string lists sorted before seeding (distribution-neutral) | confirmed by V6 | `text._sanitize_faker` |
| G1 | 10M-singleton corridors never coincide with w>=2 corridors | — | independent residual pairing hit stored corridors ~49 %: 306k distinct (h1,hl) vs 310k in sample A; re-pairing gives 310.8k and endpoint edge_w JSD 0.005 (ceiling 0.0049) | new | `stations.routes` |
| G2 | Swapped-in banks random (not corridor-linked) | — | (O,B) of swapped rows are existing corridors 48.8–50.8 % vs 48.8 % for random marginal draws | confirmed | `stations.routes` |

## Ablation impact (Phase 6, v12 code, one seed; seed noise ±0.04 points — see REPORT.md §4)

| Rule | ΔScore when switched to the naive alternative | Main pillar hit |
|---|---:|---|
| F12/F15 corridor (h1,hl) structure | −0.840 | graph +0.040, dist +0.005, Theil +0.003 |
| P5 beneficiary mirror country | −0.212 | text +0.008 |
| F12 stored Covered pair list | −0.131 | dist +0.005 |
| T1 account-fixed ordering body + noise template | −0.085 | Theil +0.0033 |
| T7 data-derived locale mixtures | −0.082 | text +0.0034 |
| M1 route-imposes-currency (Luce) | −0.068 | dist +0.0018, Theil +0.0005 |
| herding of heavy accounts | −0.058 | text +0.0024 |
| A3/A4 rounding mixture | −0.047 | dist +0.0016 (USD_AMOUNT) |
| F15 hypergeometric thinning | −0.029 | dist +0.0008 |
| C1/C2 hops[1] timezone | 0.000 | invisible to score.py (verified in data, §C2) |
| N1–N6 anomaly mechanisms | +0.041 (noise) | anomalies are 0.07 % of rows |
| G1 residual corridors apart | +0.038 (noise) | graph-boundary noise |
