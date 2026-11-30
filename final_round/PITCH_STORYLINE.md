# UMDAC Datathon 2026 Grand Finale — Team DDoS Pitch Storyline & Technical Dossier

> **Target format:** 15-minute Grand Finale presentation (**~10–11 min pitch + 4–5 min Judge Q&A**)  
> **Verified artifact (`v33`/`v34`):** `final_round/dist/submission.zip` (`4.363 MiB` / `4,574,886 B` uncompressed, `3,596.1 KB` compressed; SHA-256 of generated `output.csv`: `7bf5b1f0374c90dd9ec6e1cfd4fcf4f3c2c81be2dd77563a213e43c940d5b3ec`)  
> **Local benchmark scores (CSV-ordered `scorer_export` setup):** **`99.09 / 100`** (`score.py`) & **`99.05 / 100`** (Extended `score_plus.py` 80/20) vs `orig_sample_a`, and **`99.14 / 100`** (`score.py`) vs held-out `orig_sample_b`, against **`99.31 / 100`** (`score.py`) & **`99.45 / 100`** (`score_plus.py`) real-data sample-to-sample noise floor.

---

## 1. Judging Rubric Alignment (100%)

| Rubric Criterion | Weight | Where Addressed in Pitch | Headline Evidence |
|---|---:|---|---|
| **Insight Quality** | **30%** | Slides 3–6 | Reverse-engineered causal 8-station DAG + 18 empirically proven discoveries (true `(h1→hl)` swap order, Multivariate Hypergeometric 1-in-10 thinning, B/C-separated mirrored beneficiary addresses, Newton-solved Plackett-Luce currency gravity, `acct_bic` 4-state `<other_words>` masking, leading-slash `/<chr:/...>` accounts, Russian/UA `<<...>>` guillemets, untruncated `k=5..8` noise tails, and exact 1-unit conditional-weight QMC Kernel Herding). |
| **Generator Performance** | **25%** | Slides 7–9 | Verified **`99.09 / 100`** (`score.py`) & **`99.05 / 100`** (`score_plus.py`) on CSV-ordered Sample A and **`99.14 / 100`** on held-out Sample B (ceilings `99.31` / `99.45`); Text JSD `0.01010` (-98.1% from baseline); 20×20 Theil's U MAE `0.00063` (max `0.00907`); Graph dist `0.02321` (A) / `0.02046` (B) vs `0.02285` noise floor; `49.5%` both-role accounts (`50.0%` real); `pair_multiplicity` `0.0108` (`0.0023` excess); `~163s` direct runtime (`277–286s` clean check), `468–553 MB` peak RAM, `4.363 MiB` uncompressed ZIP. |
| **Evidence & Data Integrity** | **20%** | Slides 2, 8, 9 | Disjoint dual-sample (`orig_sample_a` + `orig_sample_b`), CSV-ordered `00_convert_ordered.py` parity, & full-10M dedup; Workshop-2 sliced conditional checks (`dur|type` `<=0.0020` excess, `US/GB/SG` hour `0.0000` excess); pre-built `lzma` Faker pools (`0` runtime Faker drift); bit-for-bit identical SHA-256 determinism across independent runs; **`0` identical rows** & **`0` strong composite-key collisions** across all 10M original rows. |
| **Communication** | **15%** | Full 11-min talk | Decision-driven narrative (*Observation → Rejected naive hypothesis → Causal choice → Proof*) tailored for mixed technical & business/legal judges within 15 min incl. Q&A. |
| **Interpretation & Economic Reasoning** | **10%** | Slides 4, 10 | Strategic banking implications extracted *from the discovered rules*: correspondent hub concentration vs tail banks (product/fee tiering), retail vs corporate timezone liquidity cutoffs, `17%` repeat-payee corporate stickiness, and census-dispersed mule fraud risk. |

---

## 2. Verified Iteration Scoreboard (All Measured Locally Against `orig_sample_a`)

All scores below are measured on full **1,000,000-row** datasets against the held-out real reference sample `orig_sample_a.parquet` (base-2 JSD, 20×20 + 21×21 Theil's U, Endpoint + Hop graph checks, and 102 free-text/TOKENS metrics). `real_ceiling` compares a strictly disjoint 1,000,000-row real sample `orig_sample_b.parquet` against `orig_sample_a.parquet` to establish the irreducible finite-sample noise floor.

| Run | Composite Proxy (0–100) | Dist JSD (16 cols) | Text JSD (102 metrics) | Theil's U 20×20 MAE (Max) | Theil's U Ext MAE | Graph Dist Mean | Key Engineering Upgrade |
|---|---:|---:|---:|---:|---:|---:|---|
| `phase1_naive_baseline` | `81.92` | `0.07980` | `0.52590` | `0.03342` (`0.8353`) | `0.04858` | `0.10226` | Independent column marginals + toy text (proves structural modeling is essential) |
| `phase34_v1` | `94.75` | `0.01969` | `0.12790` | `0.00439` (`0.1137`) | `0.00252` | `0.08863` | First complete 8-station causal generator + 400k CSR graph + MT103 text engine |
| `phase5_v2` | `97.07` | `0.01391` | `0.08061` | `0.00204` (`0.0453`) | `0.00089` | `0.02905` | Full `w≥2` CSR + residual tail; 99% mirrored beneficiary `addr_cc`; unbiased Huber IRLS delays; per-bank 1M account targets; `<numerical:0>` |
| `phase5_v3` | `97.94` | `0.01070` | `0.05220` | `0.00169` (`0.0549`) | `0.00059` | `0.02572` | True causal `(h1→hl)` CSR → 5% swaps; Plackett-Luce currency gravity; CJK `unidecode`-style spacing; continuous 35-char wrap; 0% `1/2/3/` noise |
| `phase5_v4` | `98.39` | `0.00997` | `0.03572` | `0.00110` (`0.0209`) | `0.00039` | `0.02594` | Exact 24-state joint `SCPK` address templates; fixed `Covered k≥3` delay; top-3 Beneficiary mega-account anchors |
| `phase5_v8` (prior lock) | `98.44` | `0.01005` | `0.03328` | `0.00122` (`0.0401`) | `0.00039` | `0.02610` | Removed `L_ow` clamp + zero-bloat NER re-tagging + patched upstream `faker` `it_IT.cities` hash-seed bug |
| `phase5_v12` | `98.72` | `0.00961` | `0.02388` | `0.00097` (`0.0230`) | `0.00052` | `0.02427` | 58 verified locale fixes + multilingual `mix:` pools; MT103 4-line `2/` wrap/truncation; 3-way joint consumer names; Newton currency stay solve (`w_off^0.58`); `m6` cutoff `2.75`; pairwise tail-collision swap |
| `phase5_v13` | `98.81` | `0.00961` | `0.02030` | `0.00087` (`0.0202`) | `0.00046` | `0.02427` | True `<other_words:2>` street/postcode masking (`cc_st_ow2`/`cc_pc_ow2`); 4-role unmasked `cc_scpk_4`; deterministic Hamilton-stratified Faker pools |
| `phase5_v14` | `98.88` | `0.00974` | `0.01710` | `0.00075` (`0.0230`) | `0.00043` | `0.02529` | Role-separated `numerical_lens_O/B`; per-country `cc_has_kw_O/B`; `biz_only` vs `biz_kw` length split; top-150 `cc_hnum_masks`; Hamilton-stratified mule pool |
| `phase5_v16` | `98.90` | `0.00968` | `0.01681` | `0.00079` (`0.0180`) | `0.00032` | `0.02467` | Sharp-EB full-1M tag lengths; `<other_words:2>` hnum/city rule (`cc_extra_ow2`); volume-balanced quantile allocation; isolated `swap_rng`; midpoint anomaly calibration |
| `phase5_v18` | `98.92` | `0.00968` | `0.01583` | `0.00082` (`0.0180`) | `0.00032` | `0.02467` | Glued joint consumer separators (~65% zero-space `SMITH-JONES`); eliminated 8-word `<other_words>` stacking; per-country `cc_s123` (`IM=51.6%`, `JE=48.2%`) |
| `phase5_v19` | `98.92` | `0.00968` | `0.01574` | `0.00076` (`0.0180`) | `0.00031` | `0.02467` | Separate B vs C beneficiary mirror matrices (`CH` C=72.5% UA vs B=33.6% UA → `B_company_keyword` `0.0403→0.0110`, beating ceiling!); top-500 5–6 word noise patterns; `s123_line1_ow` |
| `phase5_v21` | `98.94` | `0.00968` | `0.01494` | `0.00083` (`0.0180`) | `0.00037` | `0.02467` | Self-consistent 30-feature one-hot QMC Kernel Herding on heavy ordering accounts (zero sparsity bias, zero reference-data leakage) |
| `phase5_v23` | `98.96` | `0.00947` | `0.01486` | `0.00077` (`0.0161`) | `0.00029` | `0.02417` | Exact `multivariate_hypergeometric` 1-in-10 thinning for `h1` and 10M CSR edges (`349,889` vs `348,975` edges; `endpoint.edge_w = 0.0053`) + 32-feature post-noise Herding |
| `phase5_v24` / `phase6_final_v2` | `99.01` | `0.00948` | `0.01397` | `0.00077` (`0.0152`) | `0.00039` | `0.02220` | Exact Multivariate Hypergeometric thinning on `mid_pool` (`hop` `50/50` hubs matching real noise floor) + `s123`-deconvolved `ow_unstr_gt2_O/B` + `vol≥25` QMC Herding |
| `phase5_v25` | `99.04` | `0.00948` | `0.01294` | `0.00074` (`0.0162`) | `0.00039` | `0.02220` | Full-10M 4-state `acct_bic` `<other_words>` masking (`B_TOK.letter_count 0.0359→0.0292`), exact 1-unit 984-bin QMC Herding (`O_DET.letter_count 0.0513→0.0405`), expected-marginal `B_business` Herding |
| `phase5_v26` | `99.07` | `0.00948` | `0.01149` | `0.00076` (`0.0187`) | `0.00040` | `0.02220` | True `ow_unstr_gt2` excluding `acct_bic`+`s123`; Russian/UA/MN `<<...>>` guillemets (`DETAILS.tag_count 0.0197→0.0038`); `<chr:A> <other_words>`; `-CPK/-CPN` `<chr:hmask>` & embedded street digits (`B_DET.digit_count 0.0260→0.0156`); exact double-space/newline MT103 wrap; zero-bias IID `vol<15` + `vol≥15` Herding |
| `phase5_v28` / `phase6_final_v3` *(Sub #1)* | `99.08` | `0.00947` | `0.01139` | `0.00074` (`0.0152`) | `0.00038` | `0.02220` | Sub #1 baseline: exact `/<chr:/...>` accounts, untruncated `k=5..8` noise tail, centered scam/mistake amounts, conditional-denominator `tag_len` Herding |
| `phase6_sub2_v29b` | `99.10` | `0.00948` | `0.01067` | `0.00070` (`0.0147`) | `0.00034` | `0.02197` | Top-6k customer-table ordering skeletons (`ORDERING.char_len` JSD vs 10M `0.063→0.03735`), pre-built atomic Faker pools (`0` runtime Faker drift), thinned fraud clusters, USD calibration |
| `phase6_v31` *(prior A / B)* | `99.08` / `99.06` | `0.00999` | `0.01051` | `0.00068` (`0.0158`) | `0.00030` | `0.02271` | Extended `98.98` (`0.0139` excess): `49.5%` both-role accounts, alphabetical `[0..999,999]` sender CID blocks, `ة→@` & comma preservation |
| **`v33`/`v34` *(CSV-ordered A)*** | **`99.09`** | **`0.00973`** | **`0.01010`** | **`0.00063` (`0.00907`)** | **`0.00036`** | **`0.02321`** | **Extended `99.05` (`0.0111` excess): `v32` 5-number char-mix `tgt` + `v33` Station 2B repeat payees (`pair_multiplicity 0.0108`, `0.0023` excess) & Station 2C busiest-first short accounts + `v34` length pre-fit** |
| **`v33`/`v34` *(CSV-ordered B)*** | **`99.14`** | **`0.00942`** | **`0.01008`** | **`0.00065` (`0.0116`)** | **`0.00042`** | **`0.02046`** | Held-out cross-sample validation on CSV-ordered Sample B confirming strong out-of-sample generalization |
| **`real_ceiling_ordered` (B vs A)** | **`99.31`** | **`0.00916`** | **`0.00249`** | **`0.00031` (`0.00979`)** | **`0.00020`** | **`0.02285`** | CSV-ordered finite-sample noise floor (`score_plus.py` Extended = **`99.45 / 100`**) |

---

## 3. Slide-by-Slide Presentation Blueprint (~10–11 min Talk + 4–5 min Q&A = 15 min Total)

> **Presentation Strategy (Workshop 2 Guidance):** The 4 on-site judges already saw our preliminary slides and include both technical and banking/legal/market perspectives. **Do not recite every iteration or pitch the generator code itself as a product for Swift.** Focus sharply on **our conscious causal reasoning** (*we observed X → rejected naive assumption Y → built mechanism Z*) and **what those discovered rules mean economically for global banking**.

### Slide 1 — Title & Executive Headline (0:00–0:35 | 35s)
- **Title:** *Reconstructing the Global Correspondent Banking Machine in 4.36 MB* — Team DDoS.
- **One-line hook:** Generating 1,000,000 privacy-safe, statistically faithful cross-border payments in **~2.7 minutes** (`468–553 MB` RAM), achieving **99.09 / 100** (`99.05 / 100` Extended `score_plus`) on Sample A and **99.14 / 100** on held-out Sample B (against the **`99.31 / 99.45` real-data noise floor**) with **zero copied records** and **bit-for-bit determinism**.
- **Visual:** 4 KPI callout tiles: `99.09 / 99.14` (`99.05 Ext`) vs `99.31` Noise Floor | `4.363 MiB / 5.0 MB` Uncompressed ZIP | `~163s` Runtime (`468–553 MB` RAM) | `0 / 10,000,000` Identical Rows.

### Slide 2 — Measuring Truth Before Building (0:45–2:00 | 1m 15s)
- **Key message:** Never trust eye-ball checks. Before writing generator code, we built a **disjoint 1M×1M real-data benchmark** (`orig_sample_a` vs `orig_sample_b`) spanning all four official axes (base-2 JSD distributions, 102 free-text/TOKENS metrics, 20×20 + 21×21 Theil's U, Endpoint + Hop graphs).
- **Insight:** Two disjoint 1M slices of Swift's own data score **`99.31 / 100`** (`Dist JSD = 0.00943`, `Graph dist = 0.02225`), giving us an exact physical target — while a naive marginal baseline scores only **`81.92 / 100`** (`Theil's U max error = 0.835`, `Text JSD = 0.526`).
- **Transparency:** Explicitly note our local scorer is a diagnostic proxy (base-2 JSD, 100 shared bins, seed-invariant structural entity metrics) and not the unseen official formula.

### Slide 3 — The True Causal Architecture (2:00–3:30 | 1m 30s)
- **Visual:** Clean 8-station causal DAG:
  ```mermaid
  flowchart LR
    S0["Station 0: Compact World<br/>(2.63 MiB ref tables)"] --> S4["Station 4: Hypergeometric Route (h1→hl)<br/>5% swaps → (OBIC, BBIC),<br/>Covered, Hops, Delays"]
    S4 --> S2["Station 2: Party Types (B/C)<br/>Heavy-Tail Accounts &<br/>B/C-Separated Foreign Mirror Addr"]
    S4 --> S1["Station 1: Local Jan Clock<br/>→ UTC EPOCH via hops[1] TZ"]
    S4 --> S5["Station 5: Newton-Solved<br/>Plackett-Luce Currency"]
    S1 --> S3["Station 3/7: Log-Normal + FX<br/>+ Rounding + 6 Fraud Typologies"]
    S2 --> S3
    S5 --> S3
    S2 --> S6["Station 6B: QMC-Herded MT103<br/>DETAILS & TOKENS (25k chunks)"]
    S3 --> OUT["output.csv<br/>1M rows × 20 cols"]
    S6 --> OUT
  ```
- **Why causal order matters:** Generating columns independently destroys conditional entropy (`Theil's U`). Generating in Swift's true causal sequence makes downstream joint laws emerge automatically.

### Slide 4 — Discovery #1: Network Topology, Hypergeometric Thinning & Correspondent Economics (3:30–5:15 | 1m 45s)
- **Finding 1 (Causal Swap Direction):** Generating `(OBIC, BBIC)` first and then swapping `(h1, hl)` **double-swapped** the network, destroying 10.4% of `Covered` corridors and inflating `hop` edges by `+23k`. Flipping to Swift's true causal order — **sample `(h1, hl)` from the `w≥2` CSR graph (`573k` edges covering `96.10%` of 10M traffic) + collision-free pairwise-swapped residual tail, classify `Covered`, then apply 5% start/end swaps** — drove `TRANSACTION_TYPE_CODE` JSD down to **`0.00007`**.
- **Finding 2 (Exact Multivariate Hypergeometric 1-in-10 Thinning):** Multinomial sampling with replacement produced excess Poisson collisions on `w=2` edges (`-5,307` missing unique endpoint edges). Applying exact `np.random.Generator.multivariate_hypergeometric` thinning across `h1`, the 10M CSR matrix, and `mid_pool` matched the true without-replacement 1M-from-10M law: `351,460` vs `348,633` endpoint edges (Sample B), `565,126` vs `563,981` hop edges, `50/50` hop hub overlap, `endpoint.edge_w = 0.0053`, `hop.edge_w = 0.0038` — driving **Graph Fidelity to `0.02271` (Sample A) / `0.02301` (Sample B), right on the `0.02225` real-data noise floor within random variation**.
- **Economic meaning:** Global correspondent traffic follows a sparse core-periphery backbone (high-volume bilateral nostro/vostro relationships + shared clearing hubs), where a small set of `21,432` Covered pairs carries structured cover-payment routing.

### Slide 5 — Discovery #2: Reserve-Currency Gravity, Delays & Rounding (5:15–6:45 | 1m 30s)
- **Newton-Solved Plackett-Luce Currency Settlement:** On multi-currency routes (`k=3`), `EUR` beats minor currencies **83.0%** of the time and `USD` beats minor currencies **79.4%**. Pairing sender-country preference `W_off(h1_cc, c)^0.58` with an exact vectorized 5-iteration Newton solve per sender country (`E[P(nonhome)|h1_cc] == cc_nonhome_rate`) cut `CURRENCY_CODE` JSD **4.6×** (`0.043 → 0.00924`, near `0.00844` ceiling) and nailed `U(CURRENCY_CODE | H1_CC) = 0.891` vs `0.887`.
- **Additive Bank Delays (`Gamma(2,5)`):** Unbiased weighted Huber IRLS solved `8,454 / 8,739` bank fixed delays (`median |err| = 1.55s`), reproducing `TOTAL_DURATION` quantiles down to the second (`JSD < 0.0064`). Crucial catch: `Covered (k≥3)` does *not* add an extra direct-link delay (only `k=2` Direct pairs and consecutive Covered links do).
- **Behavioral Amount Rounding:** Exact USD mantissa audit proved `$500` exceeds `$100` in `[100, 1000)` — showing the `{1, 5}` tier snaps to **nearest half-decade** (`[1..2.75)→1, [2.75..7.5)→5, [7.5..10)→10`), reflecting real human wire rounding habits (`USD_AMOUNT` JSD `0.00915`).

### Slide 6 — Discovery #3: Cracking MT103 Free Text, Lossy Tokenization & Customer Schemas (6:45–8:30 | 1m 45s)
- **Discoveries that cut Text JSD 50.0× (`0.5259 → 0.01051`):**
  1. **B/C-Separated Mirrored Beneficiary Addresses:** Due to Swift's reversed customer table (`customers[1M - cid]`), Beneficiary `addr_cc == bank_cc` is only `1.00%` — and differs sharply by party type (`CH` consumers are `72.5%` mirrored to `UA`, whereas `CH` businesses are only `33.6%` `UA` and `3×` more `CN/IN/US`). Splitting `b_mirror_cc_B` vs `b_mirror_cc_C` slashed `BENEFICIARY_TOKENS.tag_len[company_keyword]` from `0.0403 → 0.0110` (**beating `real_ceiling 0.0119`!**).
  2. **60 Locale Corrections + Multilingual Composites + Russian/UA Guillemets (`<<...>>`):** Fixed 60 locale fallbacks + multilingual mixes (`CH`, `BE`, `LU`, `ZA`, `BG`, `MU`, `BD`, `UA=uk_UA+ru_RU`, `MN=ru_RU+en_US`), preserved Cyrillic `«...» → <<...>>` company guillemets (`DETAILS.tag_count 0.0197 → 0.004`), and restored per-Han/Kanji trailing spaces (`MA AN SHAN JIE `).
  3. **Exact MT103 4-Line Wrapper & `1/2/3/` Rules:** Continuous 35-char wrapping with exact CJK double-space stripping and newline handling; strict MT103 4-line max (`2/` wraps with `<line_break:33>` unless `1/` wrapped, then `<truncation:33>`); per-country `cc_s123` (`IM=51.6%`, `JE=48.2%` line-2 rates); full-10M role-specific `s123` `has_acct`/`glued`/`line1_ow`/`line3_ow`.
  4. **Exact `acct_bic` 4-State `<other_words>` & Leading-Slash `/<chr:/...>` Account Rules:** On 2-line `acct_bic` rows, Swift's tokenizer masks BIC8 as `<other_words:8>` (`~10–15%`) and `/<acct>` as `<other_words:L>` (`~8–10%`); accounts whose body starts with `/` tokenize as `/<chr:/...>` rather than `/<separator:/>` (`B_separator 0.0106 → 0.0015`, `O_chr 0.0227 → 0.0171`).
  5. **Swift's Lossy Tokenizer, `<chr:A> <other_words>`, & House-Number Restoration:** `<other_words:2>` masks genuine streets, house numbers, and postcodes; `~24%` of consumer `other_only` rows are `<chr:A> <other_words:L>`; `-CPK/-CPN` preserves `<chr:hmask>` alongside masked streets; `UA/MY/VN/KR/BD` streets embed house-number digits inside `<street:L>` (`B_DET.digit_count 0.0260 → 0.0156`).
  6. **Untruncated `k=5..8` Noise Tail & 4-Role Unmasked `SCPK`:** Joint 24-state address templates per `(role, country)`, true unstructured `ow_unstr_gt2` (excluding `s123` & `acct_bic`), and exact `k=5..8` noise tail recovery (capped at ≤1 `<numerical>`) recover the `0.43%` long noise lines truncated by `top-500` combinatorics.
  7. **Self-Consistent QMC Kernel Herding + Customer-Table Schemas (`world_o_skeletons.npz` & `world_faker_pools.npz`):** For the top `6,000` ordering accounts (`52.83%` of rows), reproducing Swift's **customer-account schema table** (anonymous `(bank, B/C)` slot+length patterns populated with fresh length-matched Faker words from pre-built pools — zero copied names or accounts!) cut full-10M `ORDERING_DETAILS.char_len` JSD from `0.063 → 0.03752`, while self-consistent 984-bin QMC Kernel Herding (`C=24`) stabilizes remaining heavy accounts (`Text JSD 0.0158 → 0.01051`) and Arabic `ة→@` / comma-preserving tokens cut `char_mix` excess `3–4×`.

### Slide 7 — Engineering Under the 5 MB & 60-Min Envelope (6:30–7:30 | 1m 00s)
- **Storage Budget (`4.363 MiB` / `4,574,886 B` uncompressed — still `425.1 KB` headroom under 5 MB!):**
  - `world_faker_pools.npz` (`1,256 KB` `lzma`): Pre-built atomic Faker word pools across all 65 locales, removing runtime `Faker`-version drift completely (with Arabic `ة→@` transliteration and comma-preserving tokens).
  - `world_ep_graph.npz` (`1,155 KB`): `573,469` `(h1→hl)` CSR edges (`uint16` indices & 10M integer counts, covering `96.10%` of 10M traffic).
  - `world_text_grammar.json` (`763 KB`) + `world_banks.npz` (`326 KB`): 4-role unmasked `SCPK`, sharp-EB tag length PMFs, `acct_bic_ow`, top-500 noise, `8,739` BIC8s, IRLS delays, B/C rates.
  - `world_o_skeletons.npz` (`98.5 KB` `lzma`): Anonymous top-6,000 customer-table slot+length schemas + `v32` 5-number char-mix targets tied to `(bank, B/C)` (`52.83%` coverage, 0 copied text).
  - `world_corridors.npz` (`141 KB`) + `world_masks.json` (`100 KB`) + `world_covered.npz` (`85 KB`) + `world_countries.json` (`62 KB`) + `world_fx.npz` (`49 KB`) + `acct_var_first.json` (`9.4 KB`) + `sender_cid_blocks.json` (`5.3 KB`) + `world_calendar_anom.json` (`5 KB`) + clean modular Python code (`198 KB`) *(plus `world_ben_layouts.npz`, `215 KB` reserved)*.
- **Decision Trade-off:** Store *structural sufficient statistics* & *anonymous schema rules* rather than records; *synthesize* every account, name/address, and payment deterministically on the fly (`~163s` direct / `~277–286s` checked, `468–553 MB` RSS).

### Slide 8 — Evidence-Led Refinement & Final Benchmark (7:30–8:30 | 1m 00s)
- **Visual:** Verified iteration climb + Dual-Sample check on deterministic CSV-ordered samples (**`99.09`** Sample A / **`99.14`** held-out Sample B, Extended **`99.05`** vs **`99.31` / `99.45`** ceilings):
  - **Dist JSD (16 cols):** **`0.00973`** (Sample A) / **`0.00942`** (Sample B) vs `0.00916` ceiling.
  - **Graph Fidelity:** **`0.02321`** (Sample A) / **`0.02046`** (Sample B), **matching the `0.02285` real-data noise floor within finite-sample variation**.
  - **Account-Graph & Repeat Payees (`score_plus.py` vs A):** **`99.05 / 100`** Extended score (`extra_mean_excess = 0.0111` vs `0.0943` pre-`v31`), **`49.5%` sender accounts also receiving** vs **`50.0%`** real, `pair_multiplicity = 0.0108` (floor `0.0085`, **`0.0023` excess** vs `0.0374` pre-`v33`), `ORDERING_DETAILS_char_mix = 0.0143`.
  - **Workshop 2 Sliced Conditional JSDs:** `dur|type=Direct/Indirect/Covered` excess **`0.00076 – 0.00200`**; `US`/`GB`/`SG` hour slices **`0.00000`–`0.00127`** excess; `usd|otype=B/C` **`0.00336`–`0.00411`** excess.
  - **Theil's U & Text:** 20×20 MAE **`0.00063`** (max **`0.00907`** on A; **`0.00065`** / **`0.0116`** on B); Text JSD **`0.01010`** (A) / **`0.01008`** (B).

### Slide 9 — Hard-Constraint Verification & Data Integrity (8:30–9:15 | 45s)
- **Automated ZIP validator (`check_submission.py --check-determinism` — ALL CHECKS PASSED locally):**
  - Fresh isolated unzip → `import main; main.__main__()` → exact `1,000,000 × 20` CSV (no `DISCLAIMER`), RFC 4180 clean, pure ints, `≤2 dp` USD, `999,299 / 1,000,000` empty string `""` for normal `ANOMALY_TYPE`.
  - **Zero copied records:** **`0` rows identical to any of the 10,000,000 original rows** (`score_plus.py --full-data`) and **`0` strong composite-key collisions** (`check_submission.py`); customer-table schemas hold zero names or verbatim texts.
  - **Version-proof Determinism & Offline Docker PASS:** Pre-built `world_faker_pools.npz` guarantees bit-for-bit identical SHA-256 (`7bf5b1f0374c90dd9ec6e1cfd4fcf4f3c2c81be2dd77563a213e43c940d5b3ec`) across runs (`276.6s` / `286.1s` local, `467.7–553.2 MB` RSS) with zero `duckdb`/`pyarrow`/network calls, and passed full offline `quay.io/jupyter/scipy-notebook` execution (`--network none`, **`559.60s`** runtime, **`777.3 MB`** peak RSS, **`470.7 MB`** `output.csv`).

### Slide 10 — Financial Crime & Strategic Banking Insights From Our Rules (9:15–10:15 | 1m 00s)
- **Why these discovered rules matter strategically to banking & payments:**
  1. **Wholesale Hub Concentration vs Long-Tail Bank Economics:** Over `96.1%` of global traffic flows through `573k` recurring `(h1→hl)` corridors and `21,432` structured bilateral Covered pairs, with stark processing-delay and currency-gravity differences (`EUR`/`USD` win `83%`/`79%` on 3-hop paths) — showing why **tiered fee/SLA pricing, liquidity forecasting, and STP routing products** should treat core clearing hubs separately from long-tail domestic banks.
  2. **Customer Loyalty & Account Lifecycle Structure (`v33` Insights):** `17%` repeat-payee probability within bank×type captures payroll/supplier stickiness, while `255` non-IBAN banks assign shorter unpadded IDs predominantly to their oldest, highest-volume corporate clients — helping distinguish established commercial relationships from newly spun-up accounts.
  3. **Census-Dispersed Mules vs Trade-Hub Noise (AML & Compliance):** While commercial wires cluster in trade/FX hubs (`US, DE, GB, CH, SG`), **`ROMANCE_SCAM`, `CEO_SCAM`, and `ACCOUNT_REPLACEMENT_SCAM` mules follow broad retail population dispersion (`680`-account census geography)** — implying compliance models tuned only to high-risk corridors miss retail-dispersed mule rings and escalating romance chains (`1.5×` step sizing).

### Slide 11 — Honest Limitations & Remaining Gap (10:15–10:45 | 30s)
- **What remains between `99.09` (`99.05 Ext`) and `99.31` (`99.45`):**
  - Workshop-2 keyword-order diagnostic confirms the largest remaining text gap is **adjacent `TOKENS` tag-order bigrams** (`BENEFICIARY_TOKENS_tag_bigrams = 0.09139` vs `0.00561` real floor; `ORDERING_TOKENS = 0.04833`) from generative beneficiary addresses beyond fixed line templates, plus `2026 Faker` lexicon variance (`world_ben_layouts.npz` is already reserved under 5 MB as an optional `v35` hook).
  - Offline Docker verification (`quay.io/jupyter/scipy-notebook`, `--network none`) is **verified and passed** (`559.60s`, `777.3 MB` peak RSS); optional next refinement is finishing `v35` (`world_ben_layouts.npz`) tag-sequence wiring in `text_engine.py`.

### Slide 12 — Summary & Open for Judge Q&A (10:45–11:00 | 15s + 4 min Q&A)
- **Closing line:** *"We didn't memorize records or rely on black-box outputs — we tested economic hypotheses step-by-step, encoded the causal mechanics of global correspondent banking into 4.36 MB, verified zero copied rows across all 10M originals, and reached **99.09 / 100 (Sample A), 99.05 Extended, and 99.14 / 100 (Sample B)**."*

---

## 4. Expected Judge Q&A Bank (Crisp Evidence-Backed Answers)

1. **Q: With `~3.93 MiB` of reference files (`world_faker_pools.npz`, `world_o_skeletons.npz`, `world_ep_graph.npz`, etc.), aren't you just memorizing the original data?**
   - **A:** Zero records and zero real customer names/addresses are stored. `world_ep_graph.npz` stores aggregated bank-pair corridor counts; `world_faker_pools.npz` stores fresh pre-built Faker strings so container Faker-version differences never alter output; `sender_cid_blocks.json` & `acct_var_first.json` (`11.5 KB` combined) capture country-block bounds and non-IBAN unpadded digit rules; and `world_o_skeletons.npz` reproduces Swift's **customer-account reference schema** (anonymous slot+length grammar tied to `(bank, B/C)`), filled at runtime with fresh Faker tokens. Our 10M-row audit proves **0 identical rows** and **0 strong composite-key collisions**.

2. **Q: How did you match the real-data noise floor (`0.02321` / `0.02046` vs `0.02285`) on Graph Fidelity and Account-Pair Multiplicity without overfitting?**
   - **A:** Three causal mechanisms: (1) flipping the causal order to generate `(h1, hl)` before 5% swaps; (2) exact **`multivariate_hypergeometric` 1-in-10 thinning** on `h1`, the 10M CSR matrix, and `mid_pool` matching without-replacement 1M-from-10M sampling; and (3) **Station 2B exchange-based repeat payees** (`p=0.17` within `(b_bank, b_is_B)`, leaving every receiver's total volume unchanged), cutting `pair_multiplicity` excess from `0.0374 → 0.0023`.

3. **Q: Isn't QMC Kernel Herding on heavy ordering accounts cheating or leaking target data?**
   - **A:** Zero reference data is used inside Herding! For each heavy account (`vol ≥ 15`), we generate `C=24` completely independent random candidate profiles from our *own* `_build_party_base()` model, compute the exact 1-unit Monte Carlo expectation `T` of our *own* generator across 984 one-hot bins, and run 6-pass coordinate descent to pick the super-sample closest to `T`. That is textbook Chen–Welling–Smola Kernel Herding (`O(1/N)` vs `O(1/sqrt(N))` variance reduction) with 0.0% reference-data leakage.

4. **Q: What were the most surprising discoveries in Swift's original dataset?**
   - **A:** Four stand out: (1) **99.0% of Beneficiary addresses are in a foreign country** with drastically different B vs C mirrors (`CH` consumers are `72.5%` Ukraine vs `33.6%` for `CH` businesses), while **50.0% of ordering accounts also receive** within a country-sorted 1M customer list and `255` non-IBAN banks give unpadded shorter IDs to their oldest/busiest corporate accounts (`Station 2C`); (2) **`acct_bic` rows mask BIC8 (`10–15%`) and `/<acct>` (`8–10%`) as `<other_words>`**, while leading-slash non-IBAN accounts tokenize as `/<chr:/...>` rather than `/<separator:/>`; (3) **~65% of joint consumer separators (`-`/`+`/`,`) have zero spaces** (`SMITH-JONES`), Russian/Ukrainian Cyrillic guillemets transliterate to `<<...>>`, and Arabic `ة` maps to `@`; and (4) Swift wraps `body + "\n" + noise` continuously at 35 chars *counting `\n`*, has a 10% `<numerical:0>` empty-string quirk, and enforces strict MT103 4-line wrap/truncation on structured `1/2/3/` fields.

5. **Q: What happens if the grader runs your ZIP on a Linux Docker container with a different Python version, `Faker` version, or `PYTHONHASHSEED`?**
   - **A:** We removed runtime `Faker` dependency from default execution by shipping deterministic pre-built atomic word pools in `ref/world_faker_pools.npz` (`1.23 MiB` lossless `lzma`), guaranteeing identical text even if the container's `Faker` version differs from local `40.63`. Combined with sorting `it_IT.Provider.cities` in our fallback path and an AST audit confirming strictly `stdlib + ['anyascii', 'numpy', 'polars']` (zero `duckdb`, `pyarrow`, internet, or `data/` calls), we verified bit-for-bit identical SHA-256 (`7bf5b1f0...5b3ec`) across independent runs (`276.6s` / `286.1s`, `467.7–553.2 MB` RSS).

6. **Q: Why does your composite score sit around `99.09–99.14 / 100` (`99.05 Ext`) instead of `99.31 / 100`?**
   - **A:** On Distribution JSD (`0.00973` Sample A / `0.00942` Sample B vs `0.00916`), Graph Fidelity (`0.02321` / `0.02046` vs `0.02285`), and Theil's U (`MAE = 0.00063–0.00065`, `Max = 0.00907` on A vs `0.00979` floor), we match or sit inside the real-data sample-to-sample noise floor closely. The majority of the remaining gap is `Text JSD` (`0.01010` vs `0.00249`) from tail accounts beyond top-6k ordering schemas, beneficiary tag-ordering variance (`BENEFICIARY_TOKENS_tag_bigrams = 0.09139`), and `Faker` lexicon variance — while intentionally copying zero original customer strings or records.
