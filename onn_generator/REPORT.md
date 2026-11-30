# onn_generator — final accuracy report (Team DDoS, UMDAC Datathon 2026 Grand Finale)

Independent generator built in `onn_generator/` (no code or `ref/` files from `final_round/submission/` or
`final_round/build_ref/`). Every number below was produced in this session by running code; reports are in
`onn_generator/reports/`. **All scores are the team's LOCAL PROXY (`final_round/scorer/score.py`), not the
official grader**, whose formula is unpublished.

Final candidate: **v18**, `onn_generator/dist/submission.zip` (3,602,885 B uncompressed),
output SHA-256 `e39f658755700a6d438aefa4a49d95aab043d2cd65dcaa600a1a0b2ca715568e`.
(v13 was the first hand-off; v14–v18 improved the account graph and character mix measured by score_plus, §8.)

## 0. Harness (Phase 0) — read this before comparing numbers

- `analysis/00_convert.py` writes parquet with `preserve_insertion_order=false`, so row order (and therefore
  which rows `build_samples.py` picks for samples A/B) depends on thread timing. Measured ceilings:
  default conversion 99.36 (distance 0.00638); CSV-order conversion 99.31 (0.00689); team's report 99.31 (0.00690)
  from a third, unknown order. The scorer itself is deterministic.
- **Canonical harness used here:** `data/payments.parquet` = CSV-order conversion
  (`onn_generator/analysis/00_convert_ordered.py`, reproducible by anyone), samples rebuilt with the unchanged
  `build_samples.py`. The brief's gate command then gives **99.31 (0.00689)**: dist 0.00916, text 0.00249,
  Theil's U 0.00031, graph 0.02285 (team: 0.00943 / 0.00258 / 0.00031 / 0.02225 — sample-membership noise).
- Because the team's 99.08 was measured on a different sample A, the champion ZIP
  (`final_round/dist/submission.zip`) was run unchanged in a temp folder and **re-scored on this sample A: 99.05**.
  All comparisons below use that like-for-like number.

## 1. Final comparison (sample A, local proxy)

| Run | Score | Distance | Dist JSD | Text JSD | Theil's U MAE (max) | Graph |
|---|---:|---:|---:|---:|---:|---:|
| Naive baseline (team, their sample A) | 81.92 | 0.18078 | 0.07980 | 0.52590 | 0.03342 (0.8353) | 0.10226 |
| My naive v00 (independent marginals, toy text) | 75.91 | 0.24089 | 0.09849 | 0.74752 | 0.03372 (0.8354) | 0.09563 |
| My structured v01 (stations 0–5, 7; placeholder text) | 84.18 | 0.15824 | 0.01109 | 0.58970 | 0.01113 (0.4620) | 0.02763 |
| **Mine final v18** | **98.55** | **0.01448** | **0.00958** | **0.02827** | **0.00097 (0.0196)** | **0.02835** |
| Team champion, re-scored on this sample A | 99.05 | 0.00952 | 0.00957 | 0.01176 | 0.00078 (0.0155) | 0.02322 |
| Team champion as reported (their sample A) | 99.08 | 0.00924 | 0.00947 | 0.01139 | 0.00074 (0.0152) | 0.02220 |
| Real ceiling, sample B vs A (this sample A) | 99.31 | 0.00689 | 0.00916 | 0.00249 | 0.00031 (0.0098) | 0.02285 |

Hold-out (sample B as reference): **mine 98.62** (A − B = −0.07, i.e. no sign of tuning to sample A),
team champion 99.10. Seed robustness (v16 code, seeds 20261204 / 1 / 2): **98.55 / 98.61 / 98.61**, mean 98.59,
range 0.06 (the remaining spread is the graph top-50-node boundary: 48 vs 49 of 50 nodes flips by seed).
Grader-environment emulation (clean venv, numpy 2.5.5, polars 2.2.0, Faker 40.63.0): **98.55**.

### Per-column JSD (distribution pillar)

| Column | Mine v18 | Team champion | Ceiling (B vs A) |
|---|---:|---:|---:|
| EPOCH_SECONDS | 0.00589 | 0.00512 | 0.00539 |
| USD_AMOUNT | 0.01007 | 0.00866 | 0.00574 |
| TOTAL_DURATION | 0.00563 | 0.00605 | 0.00561 |
| CURRENCY_CODE | 0.00701 | 0.00894 | 0.00710 |
| ORDERING_BIC8 | 0.05144 | 0.05210 | 0.05463 |
| BENEFICIARY_BIC8 | 0.05172 | 0.05264 | 0.05385 |
| CONTINUITY_QFLAG | 0.00081 | 0.00144 | 0.00137 |
| CURRENCY_CONVERSION_COUNT | 0.00216 | 0.00348 | 0.00182 |
| PARTICIPANT_COUNT | 0.00231 | 0.00300 | 0.00230 |
| TRANSACTION_TYPE_CODE | 0.00110 | 0.00142 | 0.00129 |
| ORDERING_TYPE | 0.00006 | 0.00052 | 0.00058 |
| BENEFICIARY_TYPE | 0.00064 | 0.00045 | 0.00016 |
| ANOMALY_TYPE | 0.00141 | 0.00072 | 0.00059 |
| ORDERING_ACCOUNT (structural metrics) | 0.00732 | 0.00296 | 0.00238 |
| BENEFICIARY_ACCOUNT (structural metrics) | 0.00451 | 0.00410 | 0.00242 |
| BIC8_PATH (structural metrics) | 0.00120 | 0.00149 | 0.00125 |

Text pillar split (51 metrics per side): ordering 0.0280 (team 0.0139, ceiling 0.0024); beneficiary 0.0287
(team 0.0097, ceiling 0.0026).

## 2. Where mine is better or worse than the team's, and why

- **Distribution (0.00962 vs 0.00957: tie).** Better on CURRENCY_CODE (0.0070 vs 0.0089, at ceiling) because the
  currency model is an exact conditional-Luce MLE (sender-country weights × route boost A=108, off-route EUR/USD
  boost E=11.5) — no exponent/Newton patch was needed; better on conversion count, participant count, QFLAG,
  duration and both BIC columns (exact hypergeometric thinning of 10M corridor, mid-hop, swap and hop-count tables).
  Worse on USD_AMOUNT (0.0101 vs 0.0087; the rounding-tier shares are only partly identified — see §4) and on
  ORDERING_ACCOUNT structure (0.0078 vs 0.0030: char-length/digit-count of accounts whose bank uses >2 mask variants).
- **Text (0.0283 vs 0.0118: team clearly better).** Both use Faker per country locale and herding. My residual
  error is systematic, not noise (sample A sits 0.012 from an independent population draw on keyword lengths; my
  generator 0.10): company-keyword and business lengths on the beneficiary side (0.102 / 0.068), ordering DETAILS
  letter/char counts (0.082 / 0.071) and first-name lengths (0.067). The team's engine stores far more grammar
  (24-state joint address templates, top-150 house masks, guillemets, `acct_bic` 4-state masking, untruncated noise
  tails); mine stores per-country skeleton distributions and lets Faker fill them.
- **Theil's U (0.00096 vs 0.00078: close).** Reached after discovering that ordering text is *not* fully fixed per
  account: the body is (100.00 % of rows on accounts with ≥20 rows) but the noise line varies per payment and follows
  an account-level template 82 % of the time. Fully fixed text gave U(ORDERING_ACCOUNT|ORDERING_TOKENS) 0.39 (ref 0.34);
  fully re-rendered gave 0.13; fixed body + noise template gives 0.34–0.35.
- **Graph (0.0284 vs 0.0232: team better).** Edge and node counts match (endpoint edges 348,767 vs 348,077 in A;
  edge-weight JSD 0.0050 = ceiling 0.0049). The gap is the 1 − top-50-overlap terms (48/50 vs 49/50 on both graphs;
  0.0033 of the 0.0055 gap) and unweighted degree JSDs that move ±0.01 between seeds; seeds 1 and 2 give 0.0244 /
  0.0243.

## 3. Gap to the ceiling (distance 0.01448 vs 0.00689 = 0.76 points)

| Pillar | Weighted gap (weight × (mine − ceiling)) | Share | Irreducible part | Reducible part |
|---|---:|---:|---|---|
| Text | 0.25 × 0.02583 = 0.00646 | 85 % | ~0.002 of pillar: A and B share the same real mega-accounts (same names/texts), which an independent, non-copying generator cannot reproduce; Faker 2023 vs 2026 vocabulary drift | ~0.016 of pillar (team shows 0.0118 is reachable): keyword/business/first-name length grammar, DETAILS character composition, transliteration differences (unidecode `@`/`` ` `` vs anyascii) |
| Graph | 0.15 × 0.00550 = 0.00083 | 11 % | top-50 boundary flips and degree-histogram noise (seed range 0.004) | small |
| Theil's U | 0.30 × 0.00065 = 0.00020 | 3 % | finite-sample noise (ceiling itself 0.00031) | anomaly-related pairs (U(ANOMALY|USD) 0.111 vs 0.091) |
| Distribution | 0.30 × 0.00046 = 0.00014 | 2 % | BIC columns are at/below ceiling | USD rounding shares, account mask variants |

Privacy choices that cost score on purpose: fresh synthetic customer ids (cid ≥ 1,000,007) and Faker-generated
names; no per-account text profiles of real heavy accounts are stored (that would replicate real customers).

## 4. Ablation study (rule → points of fidelity)

Each rule switched to its naive alternative on the same code (v12; later versions changed Faker pool sizes, account ids, payee localization and transliteration, so absolute scores differ slightly), one run
each, seed 20261204, scored on sample A. **Seed noise is ±0.04 points** (range 0.056 over three seeds), so only
deltas beyond ~0.05 are meaningful; pillar deltas are more informative than the headline.

| Rule switched off (naive alternative) | Score | ΔScore | ΔDist | ΔText | ΔTheil MAE | ΔGraph |
|---|---:|---:|---:|---:|---:|---:|
| Corridor (h1,hl) structure → independent endpoint marginals | 97.69 | **−0.840** | +0.00513 | −0.00014 | +0.00281 | +0.04038 |
| Beneficiary mirror-country identity → bank country | 98.32 | **−0.212** | 0 | +0.00826 | +0.00017 | 0 |
| Stored Covered pair list → Bernoulli(3.47 %) | 98.40 | **−0.131** | +0.00498 | −0.00008 | +0.00064 | −0.00238 |
| Account-fixed ordering body + noise template → fresh text per payment | 98.45 | **−0.085** | 0 | −0.00056 | +0.00331 | 0 |
| Data-derived Faker locale mixtures → own-country locale or en_US | 98.45 | **−0.082** | 0 | +0.00337 | −0.00008 | 0 |
| Route-imposes-currency (Luce) → home currency of hops[1] only | 98.47 | **−0.068** | +0.00178 | 0 | +0.00050 | 0 |
| Self-consistent herding of heavy accounts → plain Monte Carlo | 98.48 | −0.058 | 0 | +0.00241 | −0.00006 | 0 |
| Rounding mixture → no rounding | 98.49 | −0.047 | +0.00157 | 0 | 0 | 0 |
| Hypergeometric 1-in-10 thinning → multinomial with replacement | 98.51 | −0.029 | +0.00083 | +0.00012 | +0.00002 | +0.00002 |
| hops[1] timezone → ORDERING_BIC8 timezone | 98.53 | 0.000 | −0.000001 | 0 | 0 | 0 |
| Anomaly mechanisms → random labels | 98.57 | +0.041 | +0.00005 | +0.00002 | +0.00018 | −0.00323 |
| Residual corridors kept apart from stored corridors → independent pairing | 98.57 | +0.038 | +0.00013 | −0.00011 | +0.00014 | −0.00292 |

Reading: the corridor structure is the single most valuable rule (graph pillar +0.040 without it); the mirror rule,
the Covered list, account-fixed ordering bodies and locale fixes are each worth 0.08–0.21 points. The timezone
rule is proven in the data (Saturday share 3.46 % via hops[1] vs 5.88 % via ORDERING_BIC8 on 396,643 cross-tz
swapped rows) but this proxy cannot see it (it bins EPOCH in UTC and never relates time to the sender's country).
The anomaly and residual-corridor rows are within seed noise (their pillar changes are graph-boundary noise).

## 5. Hard constraints (V1–V8, final v18 ZIP `onn_generator/dist/submission.zip`)

| ID | Check | Result |
|---|---|---|
| V1 | Uncompressed size | **3,602,885 B** (limit 5,000,000; target 4,500,000). Largest: ref/text_grammar.json 1,624,652; ref/corridors.npz 1,108,634; ref/parties.npz 504,830; ref/banks.npz 157,927; ref/fx.npz 68,695; code 70,718 B in 8 .py files |
| V2 | Isolated run from fresh unzip, `python -I` | PASS; output.csv next to main.py. Note: `python -I -c "import main"` cannot import main (-I implies -P); the check puts the unzip folder on sys.path explicitly, as a grader importing from the root does |
| V3 | Runtime / memory | **632 s** wall (target ≤ 900 s, limit 3,600 s; 562–632 s across the three V6 runs, partly sharing the CPU; 483 s for v17 alone), peak RSS **1.46 GB** |
| V4 | Format | PASS: 20 columns in order, 1,000,000 rows, full RFC 4180 parse, integer columns without `.0`, USD ≤ 2 dp, empty ANOMALY_TYPE for normal rows (999,317), UTF-8, no BOM |
| V5 | No copied records vs all 10M rows | **0** full-row and **0** strong-key (EPOCH, USD, ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT) matches; score_plus: 0 identical rows. Verbatim reuse: 9 ordering / 36 beneficiary account strings (only short ≤ 6-digit non-IBAN masks can coincide; IBAN and long masks are copy-proof by construction, §accounts), 814 / 2,669 DETAILS strings, of which 99.5 % / 97 % are bare BIC8 codes (the BIC-only style) and the rest short Faker names |
| V6 | Determinism | PASS: identical SHA-256 `e39f6587…568e` with PYTHONHASHSEED unset, 0 and 12345 (Faker provider lists sorted before seeding) |
| V7 | Grader environment | **EMULATED, not real Docker** (Docker not installed): clean venv with only numpy 2.5.5, scipy 1.18.1, pandas 3.1.1, polars 2.2.0, Faker 40.63.0, anyascii 0.3.3, pycountry 26.2.16, geopandas 1.2.0 → runs the v18 ZIP offline in 470 s, V4 format PASS, score 98.55 (same as the conda run). Must pass `final_round/tools/run_in_docker.ps1` before any slot-3 upload |
| V8 | Static import audit | PASS: third-party = anyascii, faker, numpy, polars; rest stdlib |

## 6. Grader assumptions (explicit)

1. The official reference is the 10M file or a random 1M draw of it; I match a 1-in-10 draw without replacement.
2. Free-text metrics are basic per-row counts (length, lines, words, digits, letters, spaces, punctuation, tags) and
   per-tag counts/lengths — as in score.py. If the grader uses character n-grams or vocabularies, Faker-version
   drift (2023 vs 2026) costs more than measured here.
3. Theil's U uses discretised columns like score.py (top-200 for high-cardinality columns). If the grader conditions
   time on the sender's country, the hops[1] timezone rule will matter (it is implemented).
4. The grader's Faker version equals whatever the image installs; text is generated at run time, so a newer Faker
   changes the text but V7 shows the score is stable (98.55 in both environments).
5. "Seed-indifferent" scoring: graph top-50 overlaps and degree histograms are the most seed-sensitive parts of the
   proxy (range 0.004 in the graph pillar).

## 7. Recommendation for the three leaderboard slots

- **Slot 1 (public, early):** my v18 ZIP is a safe, fully checked structured generator (V1–V6, V8 pass; V7 emulated).
  Uploading it first calibrates the leaderboard against the local proxy (98.55 local).
- **Slot 2 (public):** the team champion (`final_round/dist/submission.zip`, 99.05 on this sample A, 99.10 on B) is
  ahead of mine by 0.50 local points, almost all in text; it is the better "improved" candidate unless slot 1's
  leaderboard number shows the proxy mis-ranks text.
- **Slot 3 (private, counts):** choose between champion and mine using the leaderboard numbers of slots 1–2, not the
  proxy alone, and only after the chosen ZIP passes real Docker (`run_in_docker.ps1`). The two local scorers disagree
  (score.py: champion +0.50; score_plus extended: mine +1.33, driven by the account graph, §8), so the public
  leaderboard results of slots 1 and 2 are the deciding evidence: if mine's leaderboard score is within ~0.5 of the
  champion's despite the proxy gap, the official grader is likely measuring account-level structure and mine is
  the safer slot-3 choice.

## 8. score_plus (extra checks supplied by the user)

`onn_generator/tools/score_plus.py` = the user's `score_plus.py` with one change (imports `score.py` from
`final_round/scorer/` instead of its own folder). Reference sample A; noise floor = real sample B vs A.
Extended score = 0.8 × the 4 proxy pillars + 0.2 × mean excess of 7 extra checks (their weighting, not official).

| Metric | Mine v13 | **Mine v18 (final)** | Team champion | Real sample B |
|---|---:|---:|---:|---:|
| score.py local proxy | 98.55 | **98.55** | 99.05 | 99.31 |
| **Extended score** | 98.48 | **98.65** | 97.32 | 99.45 |
| Sender accounts that also receive (real 50.0 %) | 49.9 % | 49.9 % | **0.0 %** | 49.9 % |
| sender_degree excess | 0.0003 | 0.0003 | 0.0194 | 0 |
| receiver_degree excess | 0.0037 | 0.0037 | 0.0151 | 0 |
| pair_multiplicity excess | 0.0408 | **0.0062** | 0.0372 | 0 |
| receivers_per_sender excess | 0.0000 | 0.0000 | 0.0050 | 0 |
| ORDERING_DETAILS character-mix excess | 0.0384 | **0.0274** | 0.0518 | 0 |
| BENEFICIARY_DETAILS character-mix excess | 0.0401 | **0.0283** | 0.0451 | 0 |
| accounts_in_both_roles excess | 0.0008 | 0.0008 | **0.4994** | 0 |
| Mean extra excess | 0.0177 | **0.0095** | 0.0961 | 0 |
| Rows identical to any of the 10M original rows | 0 | **0** | 0 | — |

What changed from v13 to v18 (all measured, sample A):
- **Regular payees** (v14): real small payees have one regular payer (repeat rows on payees with 2–3 payments:
  17,590 in sample A vs 1,187 in v13). Payees with 2–10 payments are moved onto the payer of their first payment
  with probability 0.6, by swapping beneficiary assignments within the same beneficiary bank, so every account
  keeps its payment count and every route is unchanged. pair_multiplicity JSD 0.0493 → 0.0146 (floor 0.0085).
- **Customer-id digits** (v14): original IBAN check digits are exactly cid mod 97 (100.0 % of 10M accounts) and
  cids sit in per-country blocks of an alphabetical customer table; pad slots of long non-IBAN masks are always 0.
  Ids are now drawn from per-(bank country, role) cid histograms; copy-proof via check = cid mod 97 + 1 and a
  nonzero first pad digit.
- **Bug fix** (v14): masks containing a space (`<chr:AAAA >`) broke the noise-template tokenizer and leaked
  skeleton text ("other_words") into 0.8 % of DETAILS rows.
- **Transliteration** (v15): unidecode-style Cyrillic (я→IA, ю→IU, й→I, ї→YI, ё→IO, ъ→") and ة→@, as seen in the
  data (KOLOMIIA, NADIYI, SHRY@).
- **Bank letters in account masks** (v16–v18): letters are constant per bank in 100 % of 3,020 banks (often
  currency codes); used on long masks only, because on short masks they made chance coincidences with real
  accounts rise (v17: 29 / 205 strings) — v18 is back to 9 / 36.
- Remaining character-mix gap (~0.028) is mostly Faker vocabulary drift (2023 vs 2026 releases).

Reading: the extra checks reward the customer-level account graph, which score.py does not measure. My
generator draws ordering and beneficiary accounts from the same per-bank customer units (exact 1-in-10
thinning of the 10M activity multisets), so 49.9 % of senders also receive (real 50.0 %) and the per-account
degree laws sit at the noise floor; the champion's sender and receiver accounts never coincide. Both generators
over-repeat (sender, receiver) pairs (pair_multiplicity) and both miss the character mix (transliteration and
vocabulary). Under this broader view mine ranks above the champion (98.65 vs 97.32); under score.py alone it ranks 0.50 below.

## 9. Update 2026-12-01 — comparison with Chee's branch (`origin/chee` 574dd5d, generator v34a)

Chee's `final_round/dist/submission.zip` (19 files, 4,345,166 B listed by `unzip -l`) was run unchanged in a temp
folder (156 s on this machine) and scored with the same tools and the same CSV-order samples as mine.

| Measure | Mine v18 | Chee v34a | Better |
|---|---:|---:|---|
| score.py, sample A | 98.55 | **99.09** | Chee |
| score.py, hold-out B | 98.62 | **99.14** | Chee |
| score_plus extended | 98.65 | **99.05** | Chee |
| Distribution pillar | **0.00958** | 0.00973 | mine (currency 0.0070 vs 0.0091) |
| Text pillar | 0.02827 | **0.01010** | Chee (ordering 0.0110 vs 0.0278, beneficiary 0.0092 vs 0.0287) |
| Theil's U MAE | 0.00097 | **0.00063** | Chee |
| Graph | 0.02835 | **0.02321** | Chee |
| Account structure JSD (O / B) | 0.0073 / 0.0045 | **0.0030 / 0.0037** | Chee |
| sender_degree excess | **0.0003** | 0.0193 | mine |
| receiver_degree excess | **0.0037** | 0.0163 | mine |
| receivers_per_sender excess | **0.0000** | 0.0055 | mine |
| accounts_in_both_roles excess | **0.0008** | 0.0039 | mine |
| pair_multiplicity excess | 0.0062 | **0.0023** | Chee |
| Character mix excess (O / B) | 0.0274 / 0.0283 | **0.0131 / 0.0169** | Chee |
| Rows identical to the 10M | 0 | 0 | — |
| Runtime | 483–632 s | **156 s** | Chee |
| Real Docker | not run (emulated) | passed per Chee's docs (559.6 s) | Chee |

Chee's branch has independently converged on several of my v14–v18 rules (both-role accounts, repeat payees,
alphabetical cid blocks, ة→@), and adds top-6,000 ordering-text skeletons per (bank, type) and character-mix
targets — which is where its text lead comes from. My generator keeps two measurable advantages: per-account
degree laws (exact 1-in-10 thinning of the 10M customer-activity multisets: sender/receiver degree at the noise
floor) and the currency model (CURRENCY_CODE 0.0070 vs 0.0091). **Recommendation update:** Chee's v34a is the
stronger candidate on every local scorer, so it should be the default for the leaderboard; my ZIP remains a
checked, independent fallback, and its degree and currency mechanisms are candidates to port into Chee's code.
