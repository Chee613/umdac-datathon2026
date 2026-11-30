# Build prompt: my own Swift dataset generator (UMDAC Datathon 2026 Grand Finale)

> Paste everything below the line into a coding agent (Claude Code, etc.) started in
> `D:\Projects\umdac-datathon2026-grand-finale`. Every path below is relative to that folder.
> The agent can open every file this prompt mentions, and the key facts are also written out here.

---

## 1. Your role and how to work

You are a senior Python data engineer and statistician. You are helping one finalist of
**Team DDoS** in the **UMDAC Datathon 2026 Grand Finale (Swift case study)** build **their own,
independently written** synthetic payment dataset generator, and **measure how accurate it is**.

The team already has a generator in `final_round/submission/`. It scores 99.08 / 100 on the
team's local scorer. **That is the benchmark to compare against, not code to reuse.**

Work in the phases in section 10. At the end of each phase, stop and report:
- what you built, with file paths;
- what you measured, as real numbers from code you ran (never estimates);
- what is still wrong, and what you plan to do next.

**Never claim a number you have not produced by running code in this session.** Older docs in
this repo contain self-assessed figures ("100% fidelity", "98.79 / 100 rubric score",
"22/22 gates"). Treat them as hypotheses, not facts.

## 2. The official brief (Grand Finale, 28 Nov 2026). Every rule here is a hard requirement

Sources: `Datathon 2026 - Swift Case Study_Finall_Round.pdf` and `FINALISTS' BRIEFING STATEMENT.pdf`.
Read both before you start.

| # | Requirement from the brief | How you must satisfy it |
|---|---|---|
| B1 | Python generator that "reproduces the original synthetic dataset as closely as possible" | Model the joint structure (causal stations, section 6), not just each column on its own |
| B2 | "without repeating any exact records" from the original | 0 full-row matches and 0 strong-key matches against all 10M original rows (section 9, check V5) |
| B3 | ZIP with complete Python source **plus reference data**, **max 5 MB uncompressed** | Hard limit is 5,000,000 bytes (use the decimal MB, the stricter reading). Aim for ≤ 4.5 MB to leave a margin |
| B4 | Root folder contains `main.py` with a callable `__main__()` | The grader runs the equivalent of `import main; main.__main__()` from the unzipped root |
| B5 | Output is `output.csv` in the **same root folder** | Use `os.path.join(os.path.dirname(os.path.abspath(__file__)), "output.csv")`, never the current working directory |
| B6 | Column names identical to Swift's dataset **minus the disclaimer** | Exactly the 20 columns in section 4, in that order, with no `DISCLAIMER` |
| B7 | **1,000,000 rows** in **≤ 60 min** on a regular laptop | Exactly 1,000,000 data rows. Aim for ≤ 15 min and ≤ 4 GB peak RAM |
| B8 | Reproducible | Fixed seed. Byte-identical `output.csv` across runs **and across `PYTHONHASHSEED` values** |
| B9 | Runs on `quay.io/jupyter/scipy-notebook` + AnyAscii, Faker, Geopandas, Polars, Pycountry | At run time use only the stdlib, numpy, scipy, pandas, polars, faker, anyascii, pycountry and geopandas. No duckdb, no pyarrow unless you have proved the image has it, no network, no reads outside the ZIP |
| B10 | Scored with **Theil's U** and **Jensen–Shannon distance** on (a) relationships between features, (b) distribution similarity, (c) individual feature quality, including free text converted to "basic numeric metrics", and (d) graph relationships | Match the joint laws (Theil's U), the marginals (JSD), text metrics such as length, line, word, digit, letter, space and tag counts, and the bank network |
| B11 | "Indifferent to RNG seed initialisation for features depending on sampling, but **reference data distributions that were explicitly used in the original data set are expected to be faithfully reproduced**" | The exact BIC8 universe, country and currency lists, the FX table, Faker locales per country and token vocabularies must match the original. Plausible substitutes are not enough. Sampling noise is fine |
| B12 | Max 3 leaderboard submissions. #1 and #2 are public, #3 is private and counts. Scores arrive 60–120 min after upload | **You never upload anything.** The user uploads. Your job is to make each upload count (section 11) |
| B13 | 15-min pitch: approach and method, insights and rules, technical build, evaluation and results. Judged on Insight 30%, Generator Performance 25%, Evidence & Data Integrity 20%, Communication 15%, Economic Reasoning 10% | Keep the evidence trail described in section 9.4 so every rule and design choice can be defended |

## 3. Ground rules for "my own version"

- **Work only under `my_generator/`.** Do not edit anything under `final_round/`, `analysis/`, `deck/`, `dashboard/` or `submission/`.
- **Do not copy or import code from `final_round/submission/` or `final_round/build_ref/`**, and do not
  reuse their `ref/` files. Write the generator and the reference-table builders yourself.
- You **may** read the rule docs and use them as hypotheses to verify:
  - `analysis/MASTER_REFINED_RULES_FINAL.md` (the rulebook)
  - `analysis/ecosystem/unified_rules.json`
  - `analysis/FINDINGS.md`, `analysis/HIDDEN_LAYER.md`, `analysis/V4_FINDINGS.md`, `analysis/DEEP_DIVE.md`
  - `final_round/PITCH_STORYLINE.md`, which lists the discoveries the team made over 28 iterations
  - `final_round/GEMINI_PROMPT.md`, an earlier spec
- You **may** use these as fixed measuring tools, run as they are:
  - `final_round/scorer/build_samples.py`
  - `final_round/scorer/score.py`
  - the team's reports in `final_round/scorer/reports/`, for comparison
- `final_round/tools/check_submission.py` has hard-coded paths. Copy it to
  `my_generator/tools/check_submission.py` and add CLI arguments for the submission folder, the ZIP
  path and the original parquet. Do not edit the original.
- Never put the original data, samples or `output.csv` into the ZIP. Never commit them.

## 4. The data

### 4.1 Where it is

- The original file is in the **repo root**: `swift_umdac_datathon_2026_fictitious_payment_data.csv`.
  It is 4.95 GB with **21 columns**.
  - `DISCLAIMER` is the first column. It is only filled on row 1, and its value is a multi-line quoted string.
  - `*_DETAILS` and `*_TOKENS` are multi-line quoted fields (RFC 4180, `\n` inside quotes).
  - There are 10,000,000 data rows, and the original itself contains 1 exact duplicate row.
- Nothing has been converted yet. `data/` does not exist, and neither does `final_round/scorer/cache/`.

### 4.2 This machine

- Windows 11, Python 3.13.5, 12 cores, about 15 GB RAM.
- Installed: numpy 2.3.5, polars 1.44.2, scipy 1.16.3, pandas 2.3.3, faker 38.2.0, pycountry, pyarrow, psutil.
- **Missing:** `anyascii`, `geopandas`, `duckdb` and Docker.
- Install `anyascii`, `geopandas` and `duckdb`. duckdb is only for analysis and reference
  building, never inside the generator. Docker is covered in section 9.3.

### 4.3 Output schema: 20 columns, in this order

```
EPOCH_SECONDS, CURRENCY_CODE, USD_AMOUNT, ORDERING_BIC8, BENEFICIARY_BIC8, BIC8_PATH,
TOTAL_DURATION, CONTINUITY_QFLAG, CURRENCY_CONVERSION_COUNT, PARTICIPANT_COUNT,
TRANSACTION_TYPE_CODE, ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, ORDERING_DETAILS,
ORDERING_TOKENS, BENEFICIARY_DETAILS, BENEFICIARY_TOKENS, ORDERING_TYPE,
BENEFICIARY_TYPE, ANOMALY_TYPE
```

Formatting rules:
- Integers are written as integers (no `.0`).
- `USD_AMOUNT` has at most 2 decimals.
- `ANOMALY_TYPE` is the empty string for normal rows, never `NONE` or `nan`.
- Multi-line text is quoted like the original.
- The file uses UTF-8 with no BOM.

### 4.4 Facts from the 10M rows (verify them yourself in Phase 1)

| Column | Facts |
|---|---|
| EPOCH_SECONDS | 1,682,853,746 → 1,690,797,361. All rows fall between 1 May and 30 Jul 2023 in *local* time (13 ISO weeks) |
| CURRENCY_CODE | About 155 distinct codes. EUR 31.99%, USD 17.03%, GBP 8.74%, CHF 8.04%, SGD 3.68%, CNY 3.25%, HKD 1.97%, JPY 1.84%, AUD 1.67% … |
| USD_AMOUNT | Normal rows: median 3,663, mean 79.6k, max 1.4e9. ln(USD) has mean ≈ 8.16 and SD ≈ 2.58. Every currency uses 2 decimals, including JPY, KRW and BHD |
| ORDERING_BIC8 / BENEFICIARY_BIC8 | 8 characters, e.g. `0621US30`. Characters 5–6 are the country code. 8,739 banks in the path universe, 228/229 countries |
| BIC8_PATH | `;`-joined hops, e.g. `0203SGS0;0405US30;0037DEF0`. `...` marks a hidden link |
| CONTINUITY_QFLAG | `N` (7.67%) **exactly** when the path contains `...` |
| CURRENCY_CONVERSION_COUNT | Number of adjacent visible hops whose home currencies differ (99.99998% exact) |
| PARTICIPANT_COUNT | 2: 63.2%, 3: 23.2%, 4: 8.6%, 5: 3.1%, 6: 1.2% … roughly geometric with ratio 1/e |
| TRANSACTION_TYPE_CODE | Direct 63.23%, Indirect 32.61%, Covered 4.16% |
| ORDERING_ACCOUNT / BENEFICIARY_ACCOUNT | Prefixed `_FAKE_`, then either an IBAN or a bank-specific non-IBAN mask |
| *_DETAILS / *_TOKENS | MT103-style text, ≤ 35 characters per line. TOKENS is a slot-by-slot template of DETAILS (section 6, Station 6) |
| ORDERING_TYPE / BENEFICIARY_TYPE | B→C 56.0%, B→B 22.7%, C→C 15.1%, C→B 6.1% |
| ANOMALY_TYPE | Counts in 10M: ROMANCE_SCAM 2,476, FAT_FINGER_MISTAKE 1,940, CEO_SCAM 945, DUPLICATE_PAYMENT 679, ACCOUNT_REPLACEMENT_SCAM 649, CUSTOMER_RECALL 317. That is 0.07%, about 700 rows per 1M |

## 5. What the grader probably does (state every assumption you rely on)

- The output is compared with "the original". That is most likely a 1M sample or the full 10M; we
  don't know which.
  - Normalised marginals and Theil's U are about the same either way.
  - **Counts of distinct entities** (unique accounts, unique graph edges, degree distributions)
    depend on sample size.
  - Our working assumption, which the team's scorer also uses: **match what a random 1M-row draw
    from the 10M looks like.** In practice that means thinning 1-in-10 without replacement
    (multivariate hypergeometric), not sampling with replacement.
- "Free text → basic numeric metrics": assume metrics such as character length, line count, word
  count, digit, letter, space and punctuation counts, and `<tag>` count, plus per-tag counts and
  lengths in TOKENS. Match all of them.
- Theil's U is computed over discretised columns. High-cardinality columns (BICs, accounts, paths,
  text) are probably bucketed, so their *relationships* to low-cardinality columns matter.
- Do not try to guess or exploit the grader. Reproduce the data-generating process and the
  reference vocabularies faithfully.

## 6. The reverse-engineered recipe, as hypotheses to verify

These come from `analysis/MASTER_REFINED_RULES_FINAL.md` (latest "R3" rules) and
`final_round/PITCH_STORYLINE.md`. **Check each one against the data before you build on it.**
If the data disagrees, trust the data and log the difference.

### Generation order, which is required for Theil's U

1. Station 0: static world
2. Station 4: route endpoints `(hops[1], hops[-1])`, then the route
3. Then swaps, which give `ORDERING_BIC8` and `BENEFICIARY_BIC8`
4. Station 2: parties and accounts
5. Station 1: clock
6. Station 5: currency, conversions and duration
7. Station 3: amount
8. Station 6: FX and text
9. Station 7: anomalies, then shuffle

**Do not generate columns independently.**

### Station 0: static world (this becomes your `ref/` tables)

- 228 countries, each with a home currency. Banks are numbered per country: BIC8 = 4-digit bank
  number + country code + 2 characters. Reuse the **exact** BIC8 list (rule B11).
- Each bank has fixed traits:
  - an amount tier, roughly Bernoulli(0.5);
  - a speed tier: Instant (~29%, ~1 s), Medium (~23%, ~13–15 s, high-volume hubs) or Slow
    (~48%, Weibull with shape ≈ 1.43–1.49 and scale ≈ 1,800 s);
  - one domestic non-IBAN account mask.
- A customer table with `cid ∈ [0, 999,998]` is encoded into the accounts. IBAN check digits
  relate to `cid mod 97`. **Your accounts must use fresh synthetic identifiers.** Copying original
  account strings is not allowed (B2).
- Account activity is heavy-tailed: a 2-layer LogNormal, with sd ≈ 1.0 for C and ≈ 1.6 for B within
  a country, and about 100× variation between countries. The result is Gini ≈ 0.867, and the top 1%
  of accounts carry ≈ 46% of rows. Single accounts can carry thousands of rows, e.g. 7,750 rows in a 1M sample.
- Covered links:
  - There is a fixed set of 21,432 directed `(hops[1], hops[-1])` Covered pairs, about 3.47% of
    non-direct pairs, concentrated in about 15 fast hubs.
  - Each link has a fixed delay drawn from U[0, 600 s].
  - Covered links carry about 2× the traffic.
  - Which pairs are Covered behaves like a random draw, so you have to **store** the pair list; you cannot derive it.
- One shared mule pool of about 1,068 accounts (28.5% B / 71.5% C) receives all scam money.

### Station 4: route

- Extra visible hops follow Geometric(1/e), giving 63.23% Direct.
- Each link is hidden as `...` with 5% probability and extended with 5%. Hidden links add no delay,
  no conversion and no currency effect.
- Start swap 4.985% (`hops[1] ≠ ORDERING_BIC8`). End swap 4.995% (`hops[-1] ≠ BENEFICIARY_BIC8`).
  The two are independent. Scams never get an end swap.
- **Team discovery:** sample `(h1, hl)` first, using corridor weights learned from the data
  (`w ≥ 2` edges plus a residual tail), then classify Covered, then apply the swaps. Doing the swaps
  in the other order breaks about 10% of Covered corridors.
- **Team discovery:** thin the 10M edge counts to 1M with `numpy.random.Generator.multivariate_hypergeometric`.
  This gives the right number of unique edges, about 349k endpoint edges and 564k hop edges.
- Intermediate hops come from a middle-bank pool. Keep the hub structure: the top-50 hop nodes and edges should overlap.

### Station 2: parties and accounts

- The ordering customer is always domestic to the ordering bank.
- The beneficiary bank is about 2/3 domestic and 1/3 foreign, weighted by rows.
- **The beneficiary's text identity comes from `customers[1,000,000 − cid]`** (an off-by-one mirror
  in Swift's code). As a result, the beneficiary *address country* equals the bank country only
  about 1% of the time.
- The mirror country differs sharply by party type. For example, `CH` consumers mirror to `UA`
  72.5% of the time, but `CH` businesses only 33.6%. Store B and C mirror tables separately.
- Party type B/C rates depend on the bank. Match the four B/C pair shares in 4.4.

### Station 1: clock

- ISO week w ∈ 1..13 with weights q = [15,10,10,17,17,15,17,24,19,10,12,15,19]/200.
- Local weekday weights Mon..Sun = [19,17,17,18,19,3.5,6.5]%.
- Local hour comes from 6 step curves (weekday / Sat / Sun × B / C), with a jump of about 3.7× at
  07:00. The second within the hour is uniform on 0..3599.
- Convert local time to UTC using **the `hops[1]` country's January (standard-time) offset**, with
  no daylight saving. For example: AU = +11, IN/NP = +5.5, IR = +3.5.

### Station 5: currency, conversions, duration

- Currency is chosen **after** the route:
  - start from the sender-country preference `W(h1_cc, X)`;
  - boost any currency belonging to a visible hop's country by about 100×;
  - boost EUR and USD by about 11× when they are off-route.
- 93.4% of rows use the home currency of `hops[1]`.
- **Team discovery:** an exponent of about 0.58 on `W_off`, plus a per-country Newton solve that
  matches each sender country's non-home rate, fixed `CURRENCY_CODE`.
- `CURRENCY_CONVERSION_COUNT` = number of visible adjacent hops whose home currencies differ.
- `TOTAL_DURATION = round(Σ visible bank delays + Σ delays of visible adjacent Covered links + Gamma(2, 5 s))`.
  For a Covered row with k ≥ 3 there is no extra direct-link delay.
- Per-bank fixed delays can be solved from the data, for example with weighted IRLS on 2-hop rows.

### Station 3: amount and rounding

- `ln(USD_raw) = α(ordering country) + 1.0·[ordering bank high tier] + 2.0·[sender is B] + 2.0·[receiver is B] + N(0, 2.0²)`.
  There is no per-account persistence and no receiver-country effect.
- Convert to the local currency, then round:
  - about 62.2% are left unrounded at 2 decimals;
  - about 21.6% are rounded to an integer;
  - the rest are snapped to a coarse grid: 3 significant figures (1.1%), 2 significant figures
    (2.6%), 1 significant figure (4.6%), {1, 2.5, 5, 7.5}·10^m (2.1%), or {1, 5}·10^m (5.8%).
- **Known conflict, resolve it with data:** the docs disagree on how the coarse snap works.
  - R2 says floor truncation.
  - R3 says the nearest value in linear space.
  - The finale team found that the {1, 5} tier snaps 1 / 5 / 10 with cut-points at 2.75 and 7.5.
  
  Check this with mantissa histograms of whole-number local amounts. Pick the rule that fits, and
  record the evidence.

### Station 6: FX and text

**FX**
- Each currency follows its own daily random walk: `r(d) = r(d−1)·(1 + U[−1.5%, +1.5%])`.
- The rate changes at exactly 00:00:00 UTC.
- Pegs drift too (HKD, AED, SAR, QAR, XOF).
- `USD_AMOUNT = local amount ÷ that day's rate`.
- Recover the daily table from the data and ship it.

**ORDERING_DETAILS / TOKENS**
- **Fixed per ordering account.** About 4.96% are BIC-only: 1.88% the bare BIC, 3.08% `/account` + BIC.
- About 16.0% use the structured `1/ 2/ 3/` style.

**BENEFICIARY_DETAILS / TOKENS**
- **Re-drawn on every payment.** About 5.00% are BIC-only: 2.00% bare, 3.00% `/account`.
- About 15.0% use the structured style.

**DETAILS ↔ TOKENS grammar.** `N` is the character length of the matching text.

| Tags | Meaning |
|---|---|
| `chr:<mask>` | Character mask: `9` = digit, `A` = letter, anything else is literal |
| `iban:N` | IBAN of length N |
| `separator:/` | A literal `/` separator |
| `line_break:35`, `truncation:33` | MT103 line wrapping and truncation |
| `business:N`, `company_keyword:N`, `finance_word:N` | Business-name pieces |
| `first_name:N`, `last_name:N` | Person-name pieces |
| `street:N`, `city:CC:N`, `post_code:CC:N`, `country_code:CC`, `country_name:N` | Address pieces |
| `other_words:N`, `other_word:N`, `stop_word:N`, `numerical:N` | Other text |

**Build DETAILS and TOKENS from the same pieces, so their lengths always agree.**

Real examples:

```
ORDERING_DETAILS    = "/00.-0/0092Y9262\nSCHULTZ PLC 38626 CHRISTENSEN GARDE\nN 30410 US\n8530276"
ORDERING_TOKENS     = "/<chr:99.-9/9999A9999>\n<line_break:35><business:7> <company_keyword:3> <other_words:2> <street:18> <post_code:US:5> <country_code:US>\n<numerical:7>"
BENEFICIARY_DETAILS = "/GB48032000000000901857\n1/PATRICIA VASQUEZ\n2/434 PATRICIA VALDES 4034740\n3/CL/TUCAPEL"
BENEFICIARY_TOKENS  = "/<iban:22>\n1/<first_name:8> <last_name:7>\n2/<chr:999> <street:15> <post_code:CL:7>\n3/<country_code:CL>/<city:CL:7>"
```

**Text discoveries from the team. Verify each, since each moved text JSD noticeably:**
1. Text is produced by Faker using the **country's locale**, then uppercased ASCII via anyascii.
   - Some countries use mixed locales, e.g. `UA` = uk_UA + ru_RU and `MN` = ru_RU + en_US.
   - About 60 countries need locale corrections or fallbacks.
   - Find out which Faker locale(s) produced each country's names, streets and cities.
2. Wrapping:
   - Body + `\n` + noise is wrapped continuously at 35 characters, *counting the `\n`*.
   - The structured style follows MT103's 4-line rules: `2/` wraps with `<line_break:33>`, unless
     `1/` already wrapped, in which case it uses `<truncation:33>`.
   - CJK names keep double spaces after transliteration.
3. On 2-line `acct_bic` rows, the tokenizer sometimes masks the BIC8 as `<other_words:8>` (about
   10–15%) and `/<acct>` as `<other_words:L>` (about 8–10%).
   - Accounts whose body starts with `/` are tokenised as `/<chr:/...>`, not `/<separator:/>`.
4. `<other_words:2>` sometimes masks real streets, house numbers and postcodes.
   - About 24% of consumer "other-only" rows look like `<chr:A> <other_words:L>`.
   - Russian / Ukrainian / Mongolian guillemets `«…»` become `<<…>>`.
5. About 65% of joint consumer names have no spaces around the separator (`SMITH-JONES`).
   - About 10% of rows have an empty `<numerical:0>`.
6. Heavy ordering accounts repeat the same text thousands of times. Their sampling noise dominates
   ordering-text JSD.
   - Variance reduction across heavy accounts (stratified pools, or herding against your own
     model's expectation, **never against the reference data**) helps.

**Performance rule:** never call Faker once per row.
- Pre-build per-locale pools at startup with a fixed seed, then sample from them with numpy.
- Faker's `it_IT` city list is built from a `set` at import time, so it changes with
  `PYTHONHASHSEED`. Sort it (and any similar provider list) to stay deterministic.

### Station 7: anomalies, then shuffle

Keep the same anomaly *rates* at 1M, about 700 rows in total.

| Anomaly | How it works |
|---|---|
| ROMANCE_SCAM | C senders only. Blocks of U{2..8} payments into the mule pool, rising about 1.5× per step. **Amounts are not rounded.** The route and duration are copied within a block |
| CEO_SCAM | B senders only. Amounts are a 3-part mix: 21% ≈ $331, 63% ≈ $21k, 16% ≈ $5.5M. The ≥ $2.5M cluster favours low-tier banks |
| ACCOUNT_REPLACEMENT_SCAM | Normal amount and rounding, paid to a new mule payee |
| DUPLICATE_PAYMENT | Blocks of k ∈ {2..5} exact clones (same amount, path and duration). Timestamps are i.i.d. U[a, a + 7,200 s] |
| FAT_FINGER_MISTAKE | Raw 2-decimal amount × 10^k, with k ∈ {−2, +1, +2, +3, +4}, **then** normal rounding |
| CUSTOMER_RECALL | A random label on about 3.2 rows per 100k |

Shuffle all rows at the end.

## 7. Target layout

```
my_generator/
  BUILD_PROMPT.md            (this file)
  CHANGELOG.md               one row per scored iteration (section 9.4)
  RULES_IMPLEMENTED.md       rule → evidence → code location → ablation impact
  REPORT.md                  final accuracy report (Phase 7)
  analysis/                  your own verification queries (duckdb/polars) and their outputs
  build_ref/                 scripts: data/payments.parquet → submission/ref/*, printing each file's size
  submission/                ← exactly what gets zipped (ZIP root)
    main.py                  def __main__(): ...  +  if __name__ == "__main__": __main__()
    gen/                     small modules, one per station
    ref/                     compact tables (.npz / .json, integer codes, rounded floats)
  tools/
    check_submission.py      adapted copy with CLI paths (section 3)
    make_zip.py              (optional) if not folded into check_submission.py
  dist/submission.zip        the upload candidate
  reports/                   score.py outputs for your runs (pass --out-dir here)
```

Add `my_generator/submission/output.csv` and `my_generator/dist/` to `.gitignore`.

## 8. Engineering constraints

- Vectorise with numpy. Write the CSV in chunks with polars so peak RAM stays low.
- Store sufficient statistics, not records:
  - bank-level rates and delays;
  - corridor and edge counts;
  - Covered pair list;
  - FX table;
  - per-country grammar probability tables;
  - per-locale configuration.
  
  Print a size budget for `ref/` after each build.
- `main.py` and `gen/` may only read files inside the ZIP root.
- Use a single seed constant, and derive sub-generators from it with `SeedSequence.spawn` so that
  changing one station doesn't shift the random stream of the others.
- Target Python syntax that both 3.11 and 3.13 accept. Check the Docker image's Python version
  when you can.

## 9. Accuracy testing protocol (this is half the job)

### 9.1 One-time setup

Run these from the repo root:

```powershell
pip install anyascii geopandas duckdb
```
```powershell
New-Item -ItemType Directory -Force data
```
```powershell
python analysis/00_convert.py swift_umdac_datathon_2026_fictitious_payment_data.csv
```
```powershell
python final_round/scorer/build_samples.py
```

What these do:
- `00_convert.py` writes `data/payments.parquet` (about 1.2 GB) and drops `DISCLAIMER`.
  - Check that it has 10,000,000 rows and 20 columns.
  - If duckdb hits memory errors, lower `memory_limit` in a **copy** of the script under `my_generator/analysis/`.
- `build_samples.py` writes two disjoint 1M samples (seed 20260401):
  - `final_round/scorer/cache/orig_sample_a.parquet` (A) is used for tuning.
  - `final_round/scorer/cache/orig_sample_b.parquet` (B) is the hold-out.

**Harness sanity check (gate):**

```powershell
python final_round/scorer/score.py --target final_round/scorer/cache/orig_sample_b.parquet --name ceiling_check --out-dir my_generator/reports
```

- This must reproduce the team's `real_ceiling`: **99.31** (composite distance 0.00690).
- Its pillars should be: dist 0.00943, text 0.00258, Theil's U MAE 0.00031, graph 0.02225.
- If it doesn't, stop and report. The environment differs and no later number can be trusted.

### 9.2 Reference points (already measured by the team, all against sample A)

| Run | Score | Dist JSD | Text JSD | Theil's U MAE (max) | Graph |
|---|---:|---:|---:|---:|---:|
| Naive independent-marginals baseline (`phase1_naive_baseline`) | 81.92 | 0.07980 | 0.52590 | 0.03342 (0.835) | 0.10226 |
| Team champion (`phase6_final_v3`) | 99.08 | 0.00947 | 0.01139 | 0.00074 (0.0152) | 0.02220 |
| Real ceiling, sample B vs A (`real_ceiling`) | 99.31 | 0.00943 | 0.00258 | 0.00031 (0.0078) | 0.02225 |

The scorer's composite is `100 × (1 − (0.30·dist + 0.25·text + 0.30·TheilU_MAE + 0.15·graph))`.
It is **compressed**: even a naive generator gets about 82. **Judge progress by pillar distances
and by the worst-features table, not by the headline number.**

The scorer is our **local proxy**, not the official grader. Say this every time you report a score.

### 9.3 Checks to run on every candidate ZIP

| ID | Check | Pass criterion |
|---|---|---|
| V1 | Uncompressed ZIP size | ≤ 5,000,000 bytes (aim ≤ 4.5 MB). Report the size of each file |
| V2 | Isolated run | Unzip into a fresh empty temp folder, then run `python -I -c "import main; main.__main__()"` from there. `output.csv` must appear next to `main.py` |
| V3 | Runtime and memory | Wall time ≤ 60 min (target ≤ 15). Report peak RSS |
| V4 | Format | Exactly 20 columns in order, exactly 1,000,000 rows, RFC 4180 parse succeeds, integers have no `.0`, USD has ≤ 2 dp, empty `ANOMALY_TYPE` for normal rows, UTF-8 with no BOM |
| V5 | No copied records | 0 full-row matches and 0 matches on the strong key (EPOCH_SECONDS, USD_AMOUNT, ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT) against all 10M rows. Also report the count of original account strings and DETAILS strings that reappear verbatim, which should be about 0 |
| V6 | Determinism | Two isolated runs with `PYTHONHASHSEED=0` and `PYTHONHASHSEED=12345` produce the same SHA-256 |
| V7 | Grader environment | Preferred: install Docker Desktop and run `powershell -ExecutionPolicy Bypass -File final_round/tools/run_in_docker.ps1 -ZipPath my_generator/dist/submission.zip` (offline, `--network none`). If Docker isn't available, use a clean venv with only numpy, scipy, pandas, polars, faker, anyascii, pycountry and geopandas, and state that V7 was emulated. **Don't hand over a ZIP for submission #3 until V7 has passed in real Docker** |
| V8 | Static import audit | Parse every `.py` in the ZIP with `ast`. Imports must be limited to the stdlib plus the allowed libraries (B9) |

### 9.4 For every iteration

1. Rebuild `ref/` if needed, build the ZIP, and run V1–V5. Run V6 at least every few iterations and always before hand-off.
2. Score against sample A:

   ```powershell
   python final_round/scorer/score.py --target <output.csv> --name mine_vNN --out-dir my_generator/reports
   ```

3. Add one row to `my_generator/CHANGELOG.md` with:
   - the version;
   - the change you made and the rule or hypothesis behind it;
   - the score and the four pillars;
   - the Theil's U max;
   - the 5 worst features and the 3 worst Theil's U pairs, from the report's `features_sorted_worst` and `theils_u_worst15`;
   - runtime, peak RSS and ZIP size;
   - **keep or revert**.
4. Change one thing at a time. If a pillar gets worse, find the cause in the bin-level JSD before you patch anything.
5. Every 5 iterations, and for every hand-off candidate, run these extra checks:
   - **Hold-out check:** also score against sample B (`--ref final_round/scorer/cache/orig_sample_b.parquet`).
     If score(A) − score(B) > 0.05, you are tuning to sample A's noise rather than the process.
     Report it and back off.
     - `score.py` caches only **one** reference profile (`cache/ref_profile_cache_v1.pkl`), so each
       switch between A and B costs a full re-extraction.
     - Run the B scores in a batch, then switch back to A.
   - **Seed robustness:** run with 2 other seeds and report the score as mean and range. The grader
     is meant to be seed-insensitive, so the spread should be under about 0.05. If it isn't, find
     which feature is seed-sensitive.

### 9.5 Ablation study (evidence for the pitch)

Use the final version. For each major rule, turn it off or replace it with the naive alternative,
re-score, and record how much each pillar drops. Do this for:
- the causal order and swap order;
- hypergeometric thinning versus with-replacement sampling;
- the Covered pair list;
- the `hops[1]` timezone versus the `ORDERING_BIC8` timezone;
- route-imposes-currency versus home currency only;
- the rounding mixture;
- the beneficiary mirror rule;
- account-fixed ordering text;
- the locale fixes;
- the anomaly mechanisms.

This turns "we found rule X" into "rule X is worth Y points of fidelity", which is what the
Insight (30%) and Evidence (20%) criteria reward.

## 10. Phases (stop and report after each)

0. **Setup and harness gate.** Run section 9.1. Report the row and column counts and the ceiling score you reproduced.
1. **Verify the rules.**
   - Write short queries in `my_generator/analysis/` that test each Station rule in section 6 against `data/payments.parquet`.
   - Resolve the rounding conflict.
   - Produce a table of rule → doc value → your measured value → confirmed / adjusted / rejected.
2. **Naive end-to-end generator (version 0).**
   - Sample each column independently from tables you build.
   - Run the whole pipeline: ZIP → isolated run → V1–V6 → score.
   - Expect roughly 82 locally. This proves the plumbing works.
   - This is a fallback candidate only, not a recommended upload.
3. **Structured generator.**
   - Build stations 0–5 and 7 in causal order, with simple placeholder text.
   - Report the gains in Theil's U and graph fidelity compared with version 0.
4. **Text engine.**
   - Build the DETAILS/TOKENS grammar from the same pieces, with Faker locale pools, MT103
     wrapping, the structured and BIC-only styles, and account-fixed ordering text versus
     per-payment beneficiary text.
   - Report the text-pillar trajectory.
5. **Tune.**
   - Work down the worst-features table and the worst Theil's U pairs.
   - Keep the changelog. Stop once the gains per iteration are below 0.01 and the remaining gap is explained.
6. **Hardening.**
   - Run V1–V8 in full: real Docker, the determinism SHA across hash seeds, and the 10M collision audit.
   - Run the hold-out and seed-robustness checks and the ablation study.
7. **Final report.** Write `my_generator/REPORT.md` with:
   - a final table comparing mine, the team champion, the real ceiling and the naive baseline, by pillar, plus per-column JSD;
   - a per-pillar explanation of where my generator is better or worse than the team's, and why;
   - the gap to the ceiling broken down by pillar, with what is irreducible (sampling noise, Faker version drift, privacy choices) and what isn't;
   - the ablation table;
   - the hard-constraint table V1–V8 with real values;
   - the grader assumptions;
   - a recommendation of which ZIP to use for which leaderboard slot (section 11).

## 11. Submission strategy (the user uploads; you only recommend)

- **Slot 1 (public):** a safe, fully checked structured generator. Upload it early so the user can
  see how the leaderboard number relates to our local proxy.
- **Slot 2 (public):** the improved version. Remember that other teams will see this score.
- **Slot 3 (private, counts):** only the best candidate that passed V1–V8 in real Docker. When
  choosing between my generator and the team's champion, compare them on the leaderboard evidence
  from slots 1 and 2, not on the local proxy alone.

## 12. How to answer me

- Give complete, runnable files with their paths, not fragments.
- After running anything, show the real numbers: scores, pillar values, runtime, sizes and hashes.
- Flag every assumption about the grader explicitly.
- If a rule in section 6 conflicts with the data, trust the data, tell me, and quantify the difference.
- The data files are large, so run long jobs in the background and keep only the latest `output.csv`.
  Each run writes about 470 MB.
- The Grand Finale is on **4 Dec 2026**. Aim to have a fully checked structured generator
  (end of Phase 3 plus V1–V6) as early as possible, before polishing the text.
