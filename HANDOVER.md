# UMDAC Datathon 2026 — Team DDoS Zero-to-One Complete Handover Guide

**Team DDoS:** Tan Chee Keat, Yong Jun Onn, Wong Zixin  
**Case Study:** Swift — Synthetic Cross-Border Payment Dataset (UMDAC Datathon 2026: Preliminary Round → Grand Finale)  
**Current Code Deliverable (`v33`/`v34` on CSV-ordered `scorer_export` setup):** `final_round/dist/submission.zip` (**`99.09 / 100`** `score.py` & **`99.05 / 100`** Extended `score_plus.py` vs CSV-ordered `orig_sample_a`; **`99.14 / 100`** vs held-out CSV-ordered `orig_sample_b`, against `99.31 / 99.45` real-data noise floor)  
*(Backup of `Submission #1` / `phase6_final_v3`, `99.08 / 100`, is saved separately at `scratch/submission_sub1_phase6_final_v3.zip`; locked `v33` zip at `final_round/dist/submission_v33.zip`.)*

> **If you are opening this folder with zero prior context, read Sections 1–6 in order.** Everything needed to understand the project from Day 1, generate the 1M-row CSV on a fresh laptop, re-run verification/Docker checks, rebuild raw data from scratch, and present in the Grand Finale is documented below.

---

## 1. The Big Picture (From Preliminary Round to Grand Finale)

1. **What Swift gave us:** A 10,000,000-row synthetic cross-border payment dataset (`swift_umdac_datathon_2026_fictitious_payment_data.csv`, ~4.72 GB, 21 columns including `DISCLAIMER`).
2. **Preliminary Round (13–19 Nov 2026 — Finished, Top 10 Finalist):**
   - **Goal:** Reverse-engineer the hidden generative rules, math, and financial logic inside those 10M rows and present them in PDF deliverables + static web portal.
   - **Outputs (already completed & included):**
     - Official PDFs in `submission/final/`: `DDoS_SlideDeck.pdf` (20 slides), `DDoS_Dashboard.pdf` (15 pages), `DDoS_Technical_Appendix.pdf` (15 pages).
     - Interactive HTML versions at root `index.html`, `deck/`, and `dashboard/`.
     - Full 150 DuckDB analytical scripts and charts in `analysis/` + rule specification `analysis/MASTER_REFINED_RULES_FINAL.md`.
3. **Grand Finale (28 Nov – 4 Dec 2026 — Code Submission `v33`/`v34` Ready + Docker & Pitch Plan):**
   - **Goal:** Build a **standalone Python synthetic data generator** packaged in a single ZIP (`<= 5 MB` uncompressed) that generates **1,000,000 rows × 20 columns (`output.csv`, dropping `DISCLAIMER`)** matching Swift's distributions, column relationships (Theil's U), text/token patterns, interbank/account graphs, and character mix — **without copying any original record** and **running in `<= 60 min` offline in Docker**.
   - **Submission Plan & Current Status:**
     - **Submission #1 (`phase6_final_v3`, `99.08 / 100` on prior sample, backed up in `scratch/submission_sub1_phase6_final_v3.zip`):** Original locked baseline to benchmark how our local scorer tracks the official leaderboard.
     - **`v33` / `v34` Candidate (Currently packaged at `final_round/dist/submission.zip` — `99.09 / 100` `score.py`, `99.05 / 100` Extended `score_plus.py` vs CSV-ordered `Sample A`, `99.14 / 100` vs held-out `Sample B`):** Combines our `v29b`/`v30` upgrades (top-`6,000` customer-table ordering text skeletons `world_o_skeletons.npz`, pre-built atomic Faker pools `world_faker_pools.npz`, USD calibration, thinned anomaly clusters) + `v31` account-graph/char-mix upgrades (country-alphabetical `[0..999,999]` sender CID blocks, same-bank `49.5%` bidirectional role sharing, Arabic `ة → @`, comma-preserving business base tokens) + **`v32` 5-number ordering character-mix targets (`o_skeleton_charsig.py`)** + **`v33` Station 2B repeat payees (`add_repeat_payees`, cutting `pair_multiplicity` excess `0.0374 → 0.0023`)** + **`v33` Station 2C busiest-first unpadded short accounts (`rebalance_short_accounts`)** + **`v34` off-by-1..4 length pre-fit & `\n\n` wrap cleanup in `text_engine.py`**. *(Note: `ref/world_ben_layouts.npz` from WIP `ben_layouts.py` is currently bundled cleanly under the 5 MB cap at `4.363 MiB`, though not yet wired into `render_beneficiary_chunk`.)*
     - **Docker Verification PASSED:** Tested cleanly inside offline `quay.io/jupyter/scipy-notebook` (`Python 3.13`, `polars 2.2.0`, `anyascii 0.3.3`, `--network none`) via `final_round/tools/run_in_docker.ps1` (`559.60s` runtime / `571.68s` wall-clock, `777.3 MB` peak RSS, `470.7 MB` `output.csv`). Ready to upload `final_round/dist/submission.zip`!
     - **Finale Pitch (4 Dec 2026):** Updated to incorporate Swift's **Workshop 2** guidance (no "use our generator code" pitch; focus on human causal choices & business implications of the rules) in `final_round/PITCH_STORYLINE.md`.

---

## 2. Where Everything Lives (Complete File Map)

```text
umdac-datathon2026/
├── HANDOVER.md                                        # THIS GUIDE (start here)
├── README.md                                          # Preliminary Round repo overview & GitHub Pages portal docs
├── COMPETITION_SUMMARY.md                             # Problem domain guide, timeline, rubric, 20-col dictionary
├── Datathon 2026 - Swift Case Study_Finall_Round.pdf  # Official Grand Finale prompt
├── FINALISTS' BRIEFING STATEMENT.pdf                  # Official Grand Finale submission rules & Docker/leaderboard spec
├── index.html                                         # Root web landing portal
├── competition_docs/                                  # Preliminary Round handbook, rubric, format, brief PDFs
├── analysis/                                          # ALL Preliminary EDA/verification scripts (00_convert.py .. 37_*.py)
│   ├── MASTER_REFINED_RULES_FINAL.md                  # Full reverse-engineered causal rulebook
│   ├── charts/                                        # High-resolution empirical charts
│   └── ecosystem/                                     # Early prototype 1M simulator + unified_rules.json
├── deck/ & dashboard/ & shared/ & links/ & keychain/  # Preliminary web deck, executive dashboard, branding, 3D keychain
├── submission/                                        # Official Preliminary Round PDFs (DDoS_*.pdf + final/ copies)
└── final_round/                                       # === GRAND FINALE WORKSPACE ===
    ├── GEMINI_PROMPT.md                               # Exact engineering spec, constraints, schema & workflow
    ├── PITCH_STORYLINE.md                             # Complete 15-min Grand Finale pitch blueprint + Q&A bank
    ├── dist/
    │   └── submission.zip                             # READY TO UPLOAD (4.363 MiB uncomp., 99.09 A / 99.14 B / 99.05 Ext)
    ├── submission/                                    # Exact code + ref tables packaged inside dist/submission.zip
    │   ├── main.py                                    # Entry point + Station 2B repeat payees + Station 2C short accounts
    │   ├── gen/
    │   │   ├── world.py                               # Loads ref/ tables + IBAN/non-IBAN per-customer unpadded formatting
    │   │   ├── parties_route.py                       # Hypergeometric routes, swaps, accts, Station 2B/2C
    │   │   ├── time_currency_amount.py                # Local clock, Plackett-Luce currency, FX, rounding, 6 fraud modes
    │   │   └── text_engine.py                         # Faker pools, top-6k skeletons + v32/v34 char-mix fit, MT103, QMC
    │   └── ref/                                       # 14 compact statistical lookup tables (zero PII)
    ├── build_ref/
    │   ├── build_world_ref.py                         # Rebuilds final_round/submission/ref/* from 10M dataset & sample A
    │   ├── o_skeleton_charsig.py                      # v32: 5-number ordering char-mix targets (total, L, S, D, P)
    │   ├── acct_var_first.py & sender_cid_blocks.py   # Unpadded non-IBAN digit/row shares & sender CID blocks
    │   └── audit_*.py / build_naive_ref.py            # Forensic audits & naive baseline builder
    ├── scorer/
    │   ├── 00_convert_ordered.py                      # Converts 10M CSV in deterministic CSV row order (row0=1685363344)
    │   ├── build_samples.py                           # Builds disjoint 1M reference samples orig_sample_a & orig_sample_b
    │   ├── score.py                                   # Local 4-pillar scorer (Dist JSD, Text JSD, 20x20 Theil's U, Graph)
    │   ├── score_plus.py                              # score.py + 7 account-graph/char-mix checks (80/20 Ext) + 10M dedup
    │   └── reports/                                   # Historical reports (.md & .json) through v33/v35 + ceiling
    └── tools/
        ├── check_submission.py                        # Packages ZIP, checks <5 MB, runs 2x SHA-256 determinism, 10M dedup
        └── run_in_docker.ps1                          # Simulates official offline Jupyter Docker container evaluation
```

### Excluded Heavy / Regenerable Files (Not in This ZIP)
To keep this handover ZIP `~53.7 MiB` instead of `~7+ GB`, large raw/output/cache files were omitted (zero code/docs/tables were omitted):
1. `data/` (`~6.27 GB`): Official 10M Swift CSV (`swift_umdac_datathon_2026_fictitious_payment_data.csv`) and `payments.parquet` / `payments_ordered.parquet`. *(Obtain the CSV from the competition Google Drive link listed in `COMPETITION_SUMMARY.md`.)*
2. `final_round/submission/output.csv` (`470.4 MiB`): Generated deterministically by running `final_round/submission/main.py` (`~3.5 min`).
3. `final_round/scorer/cache/` (`~257 MiB`): Cached 1M Parquet samples (`orig_sample_a/b.parquet`) + `ref_profile_cache_v1.pkl`, built from `data/payments.parquet`.
4. `.git/`, `.claude/`, `__pycache__/`, `*.pyc`.

---

## 3. Setup From Zero on a New Computer (Step-by-Step)

### Option A — Just Run the Locked Generator (No Raw 10M Swift Data Needed!)
You only need Python 3.10+ and the 4 generator libraries (matching the official evaluation Docker environment):

```bash
pip install anyascii faker numpy polars
```

Run directly from an extracted copy of `final_round/dist/submission.zip` (exactly how the grader runs it):
```bash
mkdir test_run
# unzip final_round/dist/submission.zip into test_run/
cd test_run
python -c "import main; main.__main__()"
```
Or run directly inside the repo:
```bash
python final_round/submission/main.py
```
- **Output:** Writes `output.csv` (`471.6 MB` / `470.7 MiB`, exact `1,000,000` rows × `20` columns).
- **Runtime & RAM:** `~163s` direct / `276.64s–286.07s` isolated (`467.7–553.2 MB` peak RSS) on local Python 3.14; **`559.60s` runtime (`571.68s` wall-clock) and `777.3 MB` peak RSS inside official offline Linux Docker (`quay.io/jupyter/scipy-notebook`, `--network none`)**.
- **Expected SHA-256 of `output.csv`:** `7bf5b1f0374c90dd9ec6e1cfd4fcf4f3c2c81be2dd77563a213e43c940d5b3ec`.

### Option B — Test Inside the Exact Official Offline Docker Environment
Requires Docker Desktop running locally:
```powershell
powershell -ExecutionPolicy Bypass -File final_round/tools/run_in_docker.ps1
```
This pulls/builds `quay.io/jupyter/scipy-notebook` + `[anyascii, faker, geopandas, polars, pycountry]`, unpacks `final_round/dist/submission.zip` into a clean temp directory, and runs `main.__main__()` with `--network none`.

### Option C — Rebuild Everything From Raw 10M Swift CSV & Run Local Scorer
Only needed if you want to re-score or modify the generator/reference tables:

1. **Install extra dev/scorer packages:**
   ```bash
   pip install duckdb psutil pycountry
   ```
2. **Convert the official 10M Swift CSV (`~4.72 GB`) into `data/payments.parquet` (deterministic CSV row order, row 0 `EPOCH_SECONDS = 1685363344`):**
   ```bash
   mkdir -p data
   python final_round/scorer/00_convert_ordered.py path/to/swift_umdac_datathon_2026_fictitious_payment_data.csv data/payments.parquet
   ```
3. **Build the two disjoint 1M reference samples (`orig_sample_a.parquet` & `orig_sample_b.parquet`):**
   ```bash
   python final_round/scorer/build_samples.py
   ```
4. *(Only if changing reference tables)* **Rebuild `final_round/submission/ref/*`:**
   ```bash
   python final_round/build_ref/build_world_ref.py
   ```
5. **Re-package ZIP + verify size, isolated execution, 2-run SHA-256 determinism, CSV schema, and 0 collisions vs 10M rows:**
   ```bash
   python final_round/tools/check_submission.py --check-determinism
   ```
6. **Run local benchmarks against `orig_sample_a.parquet` (+ extended account-graph/char-mix checks & 10M dedup):**
   ```bash
   python final_round/scorer/score.py --target final_round/submission/output.csv --name verify_run
   python final_round/scorer/score_plus.py --target final_round/submission/output.csv --name verify_plus --full-data data/payments.parquet
   ```

---

## 4. How the Synthetic Engine Works (8-Station Causal DAG + Key Discoveries)

Instead of generating columns independently (which scores `81.92 / 100` because it breaks cross-column relationships), our generator follows Swift's exact causal creation order in `main.__main__()`:

1. **Station 0 (`gen/world.py`)**: Loads `ref/*` (`8,739` BIC8 banks, `229` countries, `21,432` Covered pairs, `573,469` `w>=2` interbank CSR edges, `155×93` daily FX rates, non-IBAN masks, and grammar tables).
2. **Station 4 (`gen/parties_route.py`)**: Samples true route endpoints `(h1, hl)` using exact **Multivariate Hypergeometric 1-in-10 thinning** (matching sampling 1M rows without replacement from a 10M universe) + pairwise collision-free tail; classifies `Covered` before applying **5% start/end swaps** (using `ord_probs` / `ben_probs`) to reveal `(ORDERING_BIC8, BENEFICIARY_BIC8)`; generates `Geometric(1/e)` visible hops, `5%/5%` `...` path masking, conversions, and Huber-IRLS bank delays + `Gamma(2,5)`.
3. **Station 2, 2B & 2C (`gen/parties_route.py` + `gen/world.py`)**: Generates Business/Consumer (`B`/`C`) types and heavy-tail accounts per `(bank, B/C)` cell with country-alphabetical `[0..999,999]` sender CID blocks (`sender_cid_blocks.json`), disjoint receive-only CIDs, same-bank degree-preserving bidirectional role sharing (`49.5%` vs `50.0%` real on CSV-ordered A), **Station 2B `add_repeat_payees` (volume-preserving `p=0.17` repeat-payee exchanges cutting `pair_multiplicity` excess `0.0374 → 0.0023`)**, and **Station 2C `rebalance_short_accounts` (assigning unpadded 1-digit-shorter IDs busiest customers first to match per-bank sending/receiving payment shares)**.
   - **Key discovery:** **99.0%** of Beneficiary addresses sit in a *foreign* country relative to the beneficiary bank (Swift reversed the customer table: `customers[1M - cid]`), and `B` vs `C` mirrors differ sharply (`CH` consumers are `72.5% UA`, vs `33.6% UA` for `CH` businesses).
4. **Station 1 (`gen/time_currency_amount.py`)**: Samples local May–July 2023 business clock and converts to UTC `EPOCH_SECONDS` using the `hops[1]` bank timezone.
5. **Station 5 (`gen/time_currency_amount.py`)**: Draws `CURRENCY_CODE` via Newton-calibrated **Plackett-Luce** route gravity (`W_off(h1_cc, c)^0.58` + reserve currency preference where `EUR` beats minor currencies `83.0%` and `USD` `79.4%`).
6. **Station 3 & 7 (`gen/time_currency_amount.py`)**: Simulates log-normal USD amounts adjusted by bank wealth tier (`-0.040` shift, `sigma + 0.024`) and `B`/`C`, divides by daily FX, applies Swift's universal 2-decimal floor rounding (including `{1, 5}` half-decade snap `[1..2.75)->1, [2.75..7.5)->5, [7.5..10)->10`), and injects all 6 anomaly classes (`ROMANCE_SCAM` across Hamilton-stratified mule census with thinned `1..4` cluster sizes, `CEO_SCAM`, `FAT_FINGER_MISTAKE`, thinned `1..3`-row `DUPLICATE_PAYMENT` clusters, `ACCOUNT_REPLACEMENT_SCAM`, `CUSTOMER_RECALL`).
7. **Station 6B (`gen/text_engine.py`)**: Renders MT103 free-text `DETAILS` & slot-by-slot `TOKENS` in `25,000`-row streaming Polars chunks using:
   - **Pre-built atomic Faker word pools (`world_faker_pools.npz`, 65 locales, `1,256 KB` `lzma`)** eliminating runtime `Faker` library-version drift across Docker/Linux environments, including Arabic `ة → @` Swift transliteration and comma-preserving business base tokens.
   - **Customer-table ordering skeletons (`world_o_skeletons.npz`, top `6,000` `(bank, B/C)` slots + `v32` 5-number char-mix `tgt`, `98.5 KB` `lzma`, 0% copied names/accounts)** matched 1-to-1 by descending account volume inside each `(bank, B/C)` cell and filled with length-matched fresh Faker words + `_fit_char_mix` (`v34` off-by-1..4 length pre-fit + L/S/D/P swap inside editable words), Swift's exact `1/2/3/` masking (`<line_break:33>` / `<truncation:33>`), continuous 35-char `\n\n`-clean wrap, and word-noise rate.
   - Deterministic Hamilton length-stratified Faker pools, MT103 `1/2/3/` 4-line wrap/truncation rules, `acct_bic` 4-state `<other_words>` masking, leading-slash `/<chr:/...>` accounts, glued joint consumer separators (`~65%`), Cyrillic `<<...>>` guillemets, lossy `<other_words:2>` tokenization, and untruncated `k=5..8` noise tails.
   - **Self-consistent QMC Kernel Herding (`C=24` candidates per remaining heavy account `vol >= 15`)** against our *own* generator's expectation across 984 1-unit one-hot bins (0% reference-data leakage).

---

## 5. Hard Constraints & Verification Numbers (`v33`/`v34` on CSV-Ordered Setup)

| Check / Constraint | Limit / Requirement | Measured Result (`submission.zip` current) | Status |
|---|---|---|---|
| **Uncompressed ZIP size** | `<= 5,000,000 B` (5 MB) | **`4,574,886 B` (`4.363 MiB`)** (`3,596.1 KB` compressed; includes unused `215.3 KB` `world_ben_layouts.npz`) | PASS (`425.1 KB` free) |
| **Runtime (local + Docker)** | `<= 3600s` (target `<= 900s`) | **`163.32s`** local (`276.64s`/`286.07s` checked); **`559.60s` (`571.68s` wall-clock) inside offline Docker (`--network none`)** | **PASS** |
| **Peak RAM (local + Docker)** | `<= 4096 MB` | **`553.2 / 467.7 MB`** local; **`777.3 MB`** inside offline Docker (`Python 3.13`, `polars 2.2.0`) | **PASS** |
| **Determinism (2 runs)** | Identical SHA-256 | **`7bf5b1f0374c90dd9ec6e1cfd4fcf4f3c2c81be2dd77563a213e43c940d5b3ec`** | PASS |
| **Allowed Imports (AST)** | `stdlib + [anyascii, faker, geopandas, polars, pycountry]` | Strictly `stdlib + [anyascii, numpy, polars]` at runtime (`world_faker_pools.npz` pre-built; `faker` retained only as lazy fallback if `.npz` missing); zero `duckdb`/`pyarrow`/internet | PASS |
| **Schema & Format** | 1,000,000 × 20 (no `DISCLAIMER`), RFC 4180, pure int, `<=2 dp` USD, empty `""` normal `ANOMALY_TYPE` | Exact `1,000,000 × 20`, `999,299` empty `ANOMALY_TYPE` | PASS |
| **Privacy (vs 10M original)** | Zero exact original records reproduced | **`0` identical rows in `score_plus.py --full-data`; `0` strong composite-key collisions in `check_submission.py`** *(single-field account format strings overlap on `42,993` O / `20,115` B strings from `[0..999,999]` CID space, zero multi-field or record matches)* | PASS |

### Benchmark Progression & Dual-Sample Check (CSV-Ordered `orig_sample_a` & `orig_sample_b`)

*(Note: Rows up through `v31` were measured on the prior unordered sample A conversion; `v33`/`v35_ordered` and `real_ceiling_ordered` are measured on the deterministic CSV-ordered `00_convert_ordered.py` `payments.parquet` where row 0 `EPOCH_SECONDS = 1685363344`.)*

| Run (Reference Sample) | Proxy Score (`score.py`) | Extended (`score_plus.py` 80/20) | Dist JSD (16 cols, 30%) | Text JSD (102 metrics, 25%) | Theil's U 20×20 MAE / Max (30%) | Graph Dist (15%) |
|---|---:|---:|---:|---:|---:|---:|
| `phase1_naive_baseline` *(prior A)* | `81.92` | — | `0.07980` | `0.52590` | `0.03342` (`0.8353`) | `0.10226` |
| `phase6_final_v3` — **Sub #1** *(prior A)* | `99.08` | — | `0.00947` | `0.01139` | `0.00074` (`0.0152`) | `0.02220` |
| Earlier Champion *(CSV-ordered A, `scorer_export`)* | `99.05` | `97.32` | — | — | — | — |
| `my_generator v13` *(CSV-ordered A, `scorer_export`)* | `98.55` | `98.48` | — | — | — | — |
| `phase6_v31` *(prior A / B)* | `99.08` / `99.06` | `98.98` (`0.0139`) | `0.00999` / `0.01022` | `0.01051` / `0.01056` | `0.00068` / `0.00074` | `0.02271` / `0.02301` |
| **`phase6_v33` / `v34` *(CSV-ordered A)*** | **`99.09`** | **`99.05` (`0.0111`)** | **`0.00973`** | **`0.01010`** | **`0.00063` (`0.00907`)** | **`0.02321`** |
| **`phase6_v33` / `v34` *(CSV-ordered held-out B)*** | **`99.14`** | — | **`0.00942`** | **`0.01008`** | **`0.00065` (`0.0116`)** | **`0.02046`** |
| **`real_ceiling_ordered` *(Sample B vs A)*** | **`99.31`** | **`99.45`** | **`0.00916`** | **`0.00249`** | **`0.00031` (`0.00979`)** | **`0.02285`** |

- **Account-Graph & Character-Mix Checks (`score_plus.py` vs CSV-ordered `Sample A`):** `accounts_in_both_roles = 49.5%` vs real `50.0%` (`excess 0.0039`), `pair_multiplicity = 0.0108` (floor `0.0085`, excess **`0.0023`**), `receivers_per_sender = 0.0091` (`0.0055`), `sender_degree = 0.0292` (`0.0193`), `receiver_degree = 0.0213` (`0.0163`), `ORDERING_DETAILS_char_mix = 0.0143` (`0.0131`), `BENEFICIARY_DETAILS_char_mix = 0.0180` (`0.0169`). Mean extra excess = **`0.0111`**.
- **Workshop 2 Diagnostic Audit (vs CSV-ordered Sample B floor):**
  - **Sliced Conditional JSDs:** `dur|type=Direct` (`0.00680` vs floor `0.00604`, excess `0.00076`), `dur|type=Indirect` (`0.00919` vs `0.00719`, excess `0.00200`), `dur|type=Covered` (`0.02464` vs `0.02273`, excess `0.00190`), `usd|otype=B/C` (`0.00336`/`0.00411` excess), `usd|anomaly=ANY` (`0.25749` vs `0.25408`, excess `0.00342`), and `hr|cc=US/GB/SG,otype=*` (`0.00000`–`0.00127` excess).
  - **Ranked Account Activity Curves:** `o_rank_curve = 0.01501` (floor `0.00320`), `b_rank_curve = 0.01078` (floor `0.00279`).
  - **TOKENS Keyword/Tag Ordering Bigrams:** `ORDERING_TOKENS_tag_bigrams = 0.04833` (floor `0.00550`), `BENEFICIARY_TOKENS_tag_bigrams = 0.09139` (floor `0.00561`) — motivating the optional WIP `ben_layouts.py` (`world_ben_layouts.npz`).

> **Important Note for Judge Q&A (Accuracy & Limitations):**
> 1. **Graph Fidelity & Finite-Sample Noise Floor:** Do **not** claim we "beat the real-data ceiling on Graph Fidelity" (`0.02321` vs Sample A and `0.02046` vs Sample B vs `0.02285` real B-vs-A). That variation is normal sample-to-sample noise; our generator **matches the real-data noise floor cleanly** on Graph Fidelity.
> 2. **Ordering Text Skeletons vs Original Records:** Shipping anonymized slot+length schemas + 5-number char-mix targets (`world_o_skeletons.npz`, top `6,000` covering `52.83%`, `98.5 KB`) keeps 100% synthetic Faker content. In the pitch, frame `world_o_skeletons.npz` accurately as **reproducing Swift's customer-account schema table** (reference schema metadata filled with fresh Faker tokens, never copied records).
> 3. **Docker Verification Passed (`quay.io/jupyter/scipy-notebook`, `--network none`):** Verified end-to-end execution of `final_round/dist/submission.zip` inside the official offline Jupyter Linux image (`559.60s` runtime, `777.3 MB` peak RSS, `470.7 MB` `output.csv`).

---

## 6. Operational Do's & Don'ts for Team Members

- **Submit `final_round/dist/submission.zip` ONLY** — do **not** submit this whole handover ZIP (it is 54 MB compressed / 61 MB uncompressed, whereas the official code limit is **5 MB uncompressed**).
- **Never manually zip `final_round/submission/` while `output.csv` or `__pycache__/` is inside** — always build the submission ZIP via `python final_round/tools/check_submission.py`.
- **Keep `final_round/submission/` free of `duckdb`, `pyarrow`, network calls, or reads from `data/`.**
- **Pitch prep:** Open `final_round/PITCH_STORYLINE.md` — it already has the 12-slide 15-minute script, Mermaid causal diagram, rubric mapping (`30% + 25% + 20% + 15% + 10%`), and top 6 Judge Q&A answers ready.
