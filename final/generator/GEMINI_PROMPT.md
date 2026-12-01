# Prompt for Gemini — UMDAC Datathon 2026 Final Round (Swift dataset generator)

> Paste everything below the line into Gemini. If Gemini runs as an agent inside this repo
> (`C:\Users\Chee\Documents\umdac-datathon2026`), it can open the files referenced here.
> If it can't see the repo, the facts it needs are written out inline below.

---

## 1. Your role

You are a senior Python data engineer and statistician on Team DDoS (3 people) in the
**UMDAC Datathon 2026 Grand Finale (Swift case study)**. We are finalists. You will help us
build, test and explain a **synthetic payment dataset generator** that reproduces Swift's
original fictitious dataset as closely as possible.

Work step by step, in the phases in section 9. After each phase, stop and report:
what you built, what you measured (real numbers from running code, never guesses), and
what is still wrong. **Do not claim a result you have not run.** Our older docs contain
self-assessed scores like "100% fidelity" and "98.79/100". Ignore those. They are not
official scores.

## 2. The task (from the official final-round brief, 28 Nov 2026)

- Build a **Python** generator that reproduces the original synthetic dataset's
  statistical distributions, relationships between columns, and graph relationships
  (the bank network) as closely as possible, **without repeating any exact record** from the original.
- We may reuse our preliminary-round rules or add new ones.
- **Submission:** one ZIP with complete Python source plus any reference data.
  **Max 5 MB uncompressed** (code + reference data together).
- **Entry point:** `main.py` in the ZIP root with a callable function named `__main__()`.
  The grader imports `main.py` and calls `__main__()`.
- **Output:** writes `output.csv` in the **same root folder**, **1,000,000 rows**,
  in **≤ 60 minutes on a regular laptop**.
- **Columns:** exactly the original's column names, in the same order, **without the
  `DISCLAIMER` column** (see section 4).
- **Environment:** Docker image `quay.io/jupyter/scipy-notebook`, plus these extra libraries:
  `anyascii`, `faker`, `geopandas`, `polars`, `pycountry`. Assume nothing else is installed:
  **no DuckDB, no internet, no access to the original data at run time.** Don't rely on
  `pyarrow` unless you've checked it's in the image.
- **Reproducible:** use a fixed seed, and get the same output every run.
- **Scoring (automatic leaderboard, 60–120 min after upload):** the generated data is compared
  with the original using **Theil's U** (uncertainty coefficient: how well one column predicts
  another, so it captures the relationships) and **Jensen–Shannon distance** (how close each
  column's distribution is). Free-text columns are first turned into "basic numeric metrics"
  (assume things like character length, line count, word count, digit/letter/space counts)
  and those distributions are compared. The grader is meant to be insensitive to the random seed for
  sampled features, but **"reference data distributions that were explicitly used in the
  original data set are expected to be faithfully reproduced"**. So lists like bank codes,
  currencies, countries and Faker locales must match exactly, not just look plausible.
- **Max 3 submissions.** Scores for #1 and #2 are public. #3 is hidden from other teams and
  is the one that counts.
- **Grand Finale:** 15-minute pitch (no slide limit) on approach, business insights and rules,
  technical build, and evaluation results. Judging weights: Insight Quality 30%,
  Generator Performance 25%, Evidence & Data Integrity 20%, Communication 15%,
  Interpretation & Economic Reasoning 10%.

## 3. What we already have (repo map)

- `data/payments.parquet` (10,000,000 rows, 1.2 GB) and
  `data/swift_umdac_datathon_2026_fictitious_payment_data.csv` (5 GB, original).
  `data/payments_ordered.parquet` keeps the original file row order. **Only use these for
  analysis and for building reference tables. Never ship them.**
- `analysis/00_*.py … 37_*.py`: DuckDB analysis scripts. Outputs are in `analysis/out/*.txt`.
- `analysis/MASTER_REFINED_RULES_FINAL.md`: our reverse-engineered rulebook (8 "stations").
- `analysis/ecosystem/unified_rules.json`: the same rules in machine-readable form. Keys:
  `causal_dag_order, rules, simulation_parameters_1m, column_coverage_matrix, ...`
- `analysis/ecosystem/ecosystem_1m_engine.py`: a 1M-row simulator from the preliminary round.
  **It is NOT submittable.** It reads the parquet through DuckDB at run time, and it only
  simulates internal variables (week, hop count, amount, duration…). It never writes the 20
  real columns: no BIC strings, no accounts, no DETAILS/TOKENS text. Use it as a
  reference for the maths, not as the generator.
- The local Python here is 3.14 with duckdb; Faker is not installed locally (install it). Docker 29 is available.

## 4. Output schema (20 columns, in this order)

Original header (drop `DISCLAIMER`):
`EPOCH_SECONDS, CURRENCY_CODE, USD_AMOUNT, ORDERING_BIC8, BENEFICIARY_BIC8, BIC8_PATH,
TOTAL_DURATION, CONTINUITY_QFLAG, CURRENCY_CONVERSION_COUNT, PARTICIPANT_COUNT,
TRANSACTION_TYPE_CODE, ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, ORDERING_DETAILS,
ORDERING_TOKENS, BENEFICIARY_DETAILS, BENEFICIARY_TOKENS, ORDERING_TYPE,
BENEFICIARY_TYPE, ANOMALY_TYPE`

| Column | Type / format | Facts from the 10M rows |
|---|---|---|
| EPOCH_SECONDS | int, Unix UTC | 1,682,853,746 → 1,690,797,361 (≈ 1 May – 30 Jul 2023 local time) |
| CURRENCY_CODE | ISO-4217, 155 distinct | EUR 32.0%, USD 17.0%, GBP 8.7%, CHF 8.0%, SGD 3.7%, CNY 3.2%, HKD 2.0%, JPY 1.8%, AUD 1.7% … |
| USD_AMOUNT | float, 2 dp | median ≈ 3,663; mean ≈ 79.6k; max ≈ 1.4e9 (normal rows); ln(USD) mean ≈ 8.16, SD ≈ 2.58 |
| ORDERING_BIC8 / BENEFICIARY_BIC8 | 8 chars, e.g. `0621US30`, `0024TRI0` | chars 5–6 = country code; 8,392 / 8,266 distinct; 228 / 229 countries |
| BIC8_PATH | `;`-joined BIC8 hops, may contain `...` | e.g. `0203SGS0;0405US30;0037DEF0`; `...` = hidden link |
| TOTAL_DURATION | int seconds | 2 → 21,649 |
| CONTINUITY_QFLAG | `Y`/`N` | N = 7.67%; **N exactly when the path contains `...`** |
| CURRENCY_CONVERSION_COUNT | int 0–17 | 0: 10.9%, 1: 59.0%, 2: 20.2%, 3: 6.7%, 4: 2.2% … ≤ path hops − 1 |
| PARTICIPANT_COUNT | int 2–22 | 2: 63.2%, 3: 23.2%, 4: 8.6%, 5: 3.1%, 6: 1.2% … (≈ geometric, ratio 1/e) |
| TRANSACTION_TYPE_CODE | `Direct` / `Indirect` / `Covered` | 63.23% / 32.61% / 4.16% |
| ORDERING_ACCOUNT / BENEFICIARY_ACCOUNT | string prefixed `_FAKE_` | IBAN (`_FAKE_TR53002400000000890222`) or bank-specific mask (`_FAKE_00.-0/0092Y9262`); 391k / 2.59M distinct |
| ORDERING_DETAILS / BENEFICIARY_DETAILS | multi-line free text (MT103 style, ≤ 35 chars/line) | line 1 `/account`, then name / address lines; ~5% are BIC only |
| ORDERING_TOKENS / BENEFICIARY_TOKENS | template describing the DETAILS slot-by-slot | e.g. `/<iban:22>\n<business:5> <chr:9999> <street:16> <post_code:TR:5> <country_code:TR>` |
| ORDERING_TYPE / BENEFICIARY_TYPE | `B` (business) / `C` (consumer) | B→C 56.0%, B→B 22.7%, C→C 15.1%, C→B 6.1% |
| ANOMALY_TYPE | empty for normal rows | ROMANCE_SCAM 2,476; FAT_FINGER_MISTAKE 1,940; CEO_SCAM 945; DUPLICATE_PAYMENT 679; ACCOUNT_REPLACEMENT_SCAM 649; CUSTOMER_RECALL 317 (of 10M, 0.07% total) |

**DETAILS ↔ TOKENS grammar.** Token tags seen: `chr` (char mask: `9` = digit, `A` = letter,
other characters literal, e.g. `<chr:99.-9/9999A9999>`), `iban:N`, `separator:/`,
`line_break:35` (wrap at 35 chars), `business:N`, `company_keyword:N`, `finance_word:N`,
`other_words:N`, `other_word:N`, `stop_word:N`, `first_name:N`, `last_name:N`,
`street:N`, `city:CC:N`, `post_code:CC:N`, `country_code:CC`, `country_name:N`,
`numerical:N`, `truncation`. The number `N` is the **character length** of the matching text in
DETAILS. Structured style uses `1/` name, `2/` address, `3/CC/city` lines (about 16% of
ordering rows, 15% of beneficiary rows). BIC-only rows: DETAILS = the BIC8 itself and TOKENS =
`<chr:9999AA99>`-style mask (bare, ~2% of rows), or `/account` + BIC (~3%). Text is uppercase ASCII
(transliterated: e.g. Chinese and Bengali names appear romanised, so use `anyascii`).
**TOKENS must be generated from the same pieces as DETAILS so lengths always agree.**

Real examples:

```
ORDERING_DETAILS  = "/00.-0/0092Y9262\nSCHULTZ PLC 38626 CHRISTENSEN GARDE\nN 30410 US\n8530276"
ORDERING_TOKENS   = "/<chr:99.-9/9999A9999>\n<line_break:35><business:7> <company_keyword:3> <other_words:2> <street:18> <post_code:US:5> <country_code:US>\n<numerical:7>"

BENEFICIARY_DETAILS = "/GB48032000000000901857\n1/PATRICIA VASQUEZ\n2/434 PATRICIA VALDES 4034740\n3/CL/TUCAPEL"
BENEFICIARY_TOKENS  = "/<iban:22>\n1/<first_name:8> <last_name:7>\n2/<chr:999> <street:15> <post_code:CL:7>\n3/<country_code:CL>/<city:CL:7>"
```

The original disclaimer says the data was made "exclusively through hard-coded rules, NumPy
'random number' calls and the Python Faker library". So **Faker with the right
country locale** is almost certainly what produced names, streets, cities and post codes.
Reproducing the same Faker providers per country is the "reference data" the grader expects.

## 5. Reverse-engineered rules (the generator's recipe, in causal order)

Full detail and evidence are in `analysis/MASTER_REFINED_RULES_FINAL.md`. Summary:

**Station 0: static world.**
- 228 countries with home currencies.
- Banks are numbered per country (BIC8 = 4-digit bank number + 2-letter country + 2 chars).
- Each bank has fixed traits: amount tier ~ Bernoulli(0.5); speed tier Instant (~29%, ~1 s) /
  Medium (~23%, ~13–15 s, high-volume hubs) / Slow (~48%, Weibull shape ≈1.45, scale ≈1,800 s);
  and one domestic non-IBAN account mask.
- About 1M customers, `cid ∈ [0, 999,998]`, encoded into account numbers (IBAN check digits
  relate to `cid mod 97`).
- Account activity is heavy-tailed: a 2-layer LogNormal (within-country sd ≈1.0 for C,
  ≈1.6 for B, times ~100× variation between countries) → Gini ≈ 0.867, top 1% of accounts ≈ 46% of rows.
- A fixed set of "Covered" directed bank links with fixed per-link delay U[0, 600 s].
- One shared mule pool of 1,068 accounts (28.5% B / 71.5% C) receives scam money.

**Station 1: time.**
- ISO week w ∈ 1..13 with weights q = [15,10,10,17,17,15,17,24,19,10,12,15,19]/200.
- Local weekday weights Mon..Sun = [19,17,17,18,19,3.5,6.5]%.
- Local hour from 6 step curves (weekday/Sat/Sun × B/C) with a jump at 07:00, plus a uniform second within the hour.
- Convert local time → UTC using the **first hop's (`hops[1]`) country offset**, January
  offsets, no daylight saving (AU = +11, IN/NP = +5.5, IR = +3.5).

**Station 2: parties.**
- The ordering customer is always domestic to the ordering bank.
- The beneficiary is ~2/3 domestic, ~1/3 foreign (row-weighted).
- Beneficiary identity is taken from `customers[1,000,000 − cid]` (mirror rule, 100% match).

**Station 3: amount.**
- ln(USD_raw) = α(ordering country) + 1.0·[ordering bank high tier] + 2.0·[sender is B] +
  2.0·[receiver is B] + N(0, 2.0²).
- Convert to local currency, then round:
  - ~62.2% left unrounded (2 dp);
  - ~21.6% rounded to an integer;
  - the rest snapped to the nearest d·10^k grid (3-sig 1.1%, 2-sig 2.6%, 1-sig 4.6%,
    {1,2.5,5,7.5}·10^m 2.1%, {1,5}·10^m 5.8%).
- All currencies use 2 decimals, even JPY/KRW/BHD.

**Station 4: route.**
- Extra visible hops ~ Geometric(1/e), which gives 63.23% Direct.
- Start swap 4.985% (first hop ≠ ORDERING_BIC8), end swap 4.995% (last hop ≠ BENEFICIARY_BIC8).
- Each link is hidden as `...` with 5% probability, and extended with 5%.
- Covered vs Indirect is decided by the pair (hops[1], hops[-1]): ~3.5% of non-direct pairs are
  Covered, concentrated in about 15 fast hub banks. Covered pairs get ~2× traffic.

**Station 5: currency, conversions, duration.**
- Currency is picked after the route: a sender-country preference W(h1_cc, X), boosted ~100× for
  currencies of countries on visible hops, and EUR/USD ~11× off-route. 93.4% are the home currency of `hops[1]`.
- CURRENCY_CONVERSION_COUNT = the number of visible adjacent hops whose home currencies differ (99.99998% exact).
- TOTAL_DURATION = round(Σ visible bank delays + Σ visible adjacent Covered link delays + Gamma(2, 5 s)).

**Station 6: FX and text.**
- Daily FX per currency follows a random walk r(d) = r(d−1)·(1+U[−1.5%, +1.5%]), stepping at
  exactly 00:00:00 UTC. Pegs drift too. USD_AMOUNT = local amount ÷ that day's rate.
- ORDERING_DETAILS/TOKENS are **fixed per ordering account** (4.96% BIC-only, 16% structured 1/2/3).
- BENEFICIARY_DETAILS/TOKENS are **re-drawn for every payment** (5.0% BIC-only, 15% structured).

**Station 7: anomalies, then shuffle.**
- **ROMANCE_SCAM:** 500 victim blocks of U{2..8} payments, rising amounts, *not rounded*,
  C senders only, paid into the mule pool.
- **CEO_SCAM:** B senders only. Amounts are a 3-part mix (21% ≈ $331, 63% ≈ $21k, 16% ≈ $5.5M).
- **ACCOUNT_REPLACEMENT_SCAM:** normal amount, new mule payee.
- **DUPLICATE_PAYMENT:** blocks of k ∈ {2..5} exact clones (amount, path, duration),
  timestamps i.i.d. U[a, a+7200 s].
- **FAT_FINGER_MISTAKE:** raw amount × 10^k, k ∈ {−2, +1, +2, +3, +4}, then normal rounding.
- **CUSTOMER_RECALL:** a random label at ~3.2 per 100k rows.
- Scams never get an end swap. Rows are shuffled at the end.
- At 1M rows, keep the same anomaly *rates* (≈ 700 anomaly rows in total).

## 6. Hard constraints and guardrails

1. `main.py` in the ZIP root defines `def __main__():`, writes `output.csv` next to `main.py`
   (use `os.path.dirname(os.path.abspath(__file__))`), and returns.
   Also add `if __name__ == "__main__": __main__()`.
2. Exactly 20 columns, exact names, exact order. Empty string (not "NONE", not "nan") for normal
   `ANOMALY_TYPE`. Quote multi-line text fields properly (RFC 4180, `\n` inside quotes), like the
   original. Write USD_AMOUNT with at most 2 decimals and integers as integers (no `.0`).
3. Exactly 1,000,000 rows. Runtime target **≤ 15 min** on a laptop (the hard limit is 60) and
   memory ≤ 4 GB. Vectorise with numpy. **Never call Faker once per row**: pre-generate
   per-country pools (names, streets, cities, post codes, companies) at start-up, or ship them
   as reference data, then sample from the pools with numpy.
4. ZIP ≤ 5 MB **uncompressed**, including reference data. Store reference tables compactly
   (CSV/JSON/`.npz`, int codes, rounded floats). Write a script that builds them from the
   parquet and reports their sizes.
5. No exact record from the original: build a hash set of full original rows (or of a strong
   key like EPOCH_SECONDS+USD_AMOUNT+ORDERING_ACCOUNT+BENEFICIARY_ACCOUNT) and assert there are 0 matches.
   Don't copy any original account numbers or DETAILS strings verbatim.
6. Only stdlib + numpy + pandas + scipy + faker + anyascii + pycountry + polars (+ geopandas)
   at run time. No network. A fixed seed, so it's deterministic.
7. Do not leak our private analysis files into the ZIP. Only `main.py`, small modules and `ref/`.

## 7. Local scorer (build this FIRST, since we only get 3 real submissions)

Write `final/generator/scorer/score.py` that compares a generated CSV with a 1M-row random sample
of the original (draw that sample from `data/payments.parquet` with a fixed seed, and also a
second, separate 1M sample as a "perfect generator" ceiling):

- **Per-column Jensen–Shannon distance** (base 2, so 0 to 1).
  - Categorical columns: on value frequencies. Bucket the long tail into "other" by top-K, and
    also report it without bucketing.
  - Numeric columns: on shared bins (quantile bins from the original; log bins for USD_AMOUNT and TOTAL_DURATION).
  - Text columns: on derived metrics: char length, line count, word count, digit count, letter
    count, space count, punctuation count, number of `<` tags, plus length of each TOKENS tag type.
- **Theil's U matrix:** compute U(X|Y) for every ordered pair of discretised columns in
  both datasets. Report the mean absolute difference and the 15 worst pairs.
- **Graph checks:** for the ORDERING_BIC8 → BENEFICIARY_BIC8 edges and the BIC8_PATH hop edges, compare
  degree distributions (JSD), the number of distinct nodes and edges, and top-50 node overlap.
- One composite score, plus a table sorted by worst feature, saved as Markdown and as JSON.
  Run it on the second real sample to show the noise floor.

## 8. Target folder layout

```
final/generator/
  GEMINI_PROMPT.md            (this file)
  build_ref/                  scripts that read data/*.parquet → write submission/ref/*
  scorer/score.py             local evaluator
  submission/                 ← exactly what gets zipped
    main.py                   def __main__(): ... writes output.csv
    gen/                      stations as small modules (world, time, parties, amount, route,
                              currency_duration, fx, text, anomalies, write)
    ref/                      compact reference tables (all ≤ 5 MB in total, with code)
  tools/check_submission.py   size, columns, row count, runtime, no-duplicate-of-original checks
  tools/run_in_docker.ps1     runs main.py inside quay.io/jupyter/scipy-notebook (+ pip install
                              anyascii faker geopandas polars pycountry) and times it
```

## 9. Phases (stop after each one and report)

1. **Scorer + baseline.** Build the local scorer. Build a *naive* generator that samples each
   column independently from its empirical distribution (with reference tables). Score both. This
   gives us a floor and proves the end-to-end pipeline (ZIP → docker → output.csv).
2. **Reference tables.** Extract the BIC list with volume, country, tier, speed and account mask;
   country → currency; country → UTC offset; the daily FX table per currency; currency
   preference W(h1_cc, X); the Covered link list with delays; α per country; hour/weekday/week
   curves; text template frequencies; and the Faker locale per country (or pre-built pools). Print the size of each.
3. **Structured generator.** Implement stations 0–7 in order, vectorised. Hit the joint
   relationships: BIC country ↔ currency ↔ account format ↔ text country; path length ↔
   transaction type ↔ conversion count ↔ continuity flag ↔ duration; party types ↔ amount.
4. **Text fidelity.** DETAILS and TOKENS from the same pieces, MT103 35-char wrapping, the 1/2/3
   structured style, BIC-only style, ordering text fixed per account and beneficiary text re-drawn per payment.
5. **Tune with the scorer.** Fix the 10 worst JSD features and the 15 worst Theil's U pairs. Re-score each time.
   Keep a changelog of score deltas (we need this for the pitch).
6. **Validation.** Docker run (time + peak memory), ZIP size, column and row checks, 0 copies of
   original rows, determinism (two runs give the same hash).
7. **Pitch material.** A 15-minute storyline for judges (rubric weights in section 2):
   problem → how we reverse-engineered the rules (preliminary round) → the 8-station generator design and why →
   key design choices and trade-offs (speed vs fidelity, what we kept as reference data vs what we
   modelled) → evaluation: local scorer tables, before/after charts, leaderboard scores →
   limits and what we'd do next. Include expected judge questions with answers.

## 10. Submission strategy (for your awareness)

- Submission 1: a solid, safe generator (phase 3 level), early, so we can compare the
  leaderboard with our local scorer.
- Submission 2: full model (phases 4–5).
- Submission 3: final best, only after the docker run passes all checks. It is the one that counts.

## 11. How to answer me

- Give complete, runnable files (not fragments) with their paths.
- After running anything, show the actual numbers (scores, runtime, sizes).
- Flag every assumption about the grader explicitly (for example, which text metrics it uses).
- If a rule in section 5 conflicts with what you measure in the data, trust the data,
  tell me, and explain the difference.
