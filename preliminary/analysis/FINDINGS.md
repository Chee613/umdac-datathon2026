# Swift Datathon 2026 — Reverse-engineered rules (first full pass)

> **Pass 3 is in [HIDDEN_LAYER.md](HIDDEN_LAYER.md).** It decodes the account numbers, explains the 5% "wrong bank" rows, shows that "..." hides nothing, and scores our rules as detectors. It also corrects the home-currency share (93.4%) and the repeat-receiver share.

> **Read [DEEP_DIVE.md](DEEP_DIVE.md) next.** The second pass adds 10 findings and corrects five points below:
> R2 (cover method is fixed per bank pair, not per sender country), R9 (the morning jump is 07:00 on each country's January clock),
> R10 (duration is an exact sum of per-bank delays), the romance-scam duration gap (explained by bank size), and R11 (receiver names are one identity respelled, not random).


Source: `swift_umdac_datathon_2026_fictitious_payment_data.csv` (10,000,000 rows, 20 fields + disclaimer).
Every number below comes from the scripts in `analysis/` (raw outputs in `analysis/out/`).
Confidence: **High** = holds on ≥99% of rows or to 3 significant digits; **Medium** = clear and consistent, mechanism partly inferred; **Low** = pattern seen, mechanism not proven.

---

## 0. What the docs ask for (condensed)

* **Task:** reverse-engineer the generator's rules ("recipe"), not predict anything. Say *when* a rule applies, *what* changes, *by how much* and *for which records*. Explain causes and give economic reasons.
* **Deliverables (PDF, due 19 Nov 2026, 12:00):** 5–15 dashboards (one per feature group, each with the rule stated plus at least one chart against a baseline) and 10–20 slides (at most one slide per feature group, plus intro, method and conclusion).
* **Scoring:** Insight 45% (rule quality 12%, explanatory depth 14%, correctness 9%), Evidence/Method 23% (including a data-prep log, 5%), Communication 20%, Economic reasoning 12%. **A well-argued negative result beats a lucky guess.**
* **Data rules:** only the Swift dataset as primary data; external statistics only for calibration, cited in APA. Don't share the dataset or your solution outside the team.

---

## 1. Data preparation log

| Issue | Finding | Decision |
|---|---|---|
| `DISCLAIMER` column | Only filled on row 1 (multi-line legal text) | Dropped |
| Multi-line text fields | `*_DETAILS` / `*_TOKENS` contain line breaks inside quotes | Parsed with a quote-aware CSV reader (DuckDB). All 10,000,000 rows read |
| Missing values | **None** in any field except `ANOMALY_TYPE` | Null `ANOMALY_TYPE` = normal payment (9,992,994 rows, 99.93%) |
| Undocumented label | **`CUSTOMER_RECALL` (317 rows)** is not in the handbook taxonomy | Kept as a 6th anomaly class |
| Exact duplicate rows | 1 (on time + amount + accounts + path) | Negligible. Kept |
| Time window | 30 Apr – 31 Jul 2023 (May 3.0M, Jun 4.1M, Jul 2.9M rows) | Northern-summer DST applies to offsets |
| BIC format | All BIC8 are 8 characters; characters 5–6 are the country | Country derived from these characters |
| Endpoint mismatch | ~5% of rows: `ORDERING_BIC8` ≠ first hop of `BIC8_PATH` (same for the beneficiary) | Treated as a generator rule (see R4), not cleaned |
| Converted to Parquet | 4.95 GB CSV → 1.26 GB Parquet, kept in `data/` (git-ignored) | Faster queries. Dataset never committed |

---

## 2. Rules by feature group

### A. Routing & path behaviour

**R1 — Number of intermediaries follows floor(Exponential(1)). (High)**
Direct = 63.2% of all payments = 1 − e⁻¹. Every extra intermediary is 0.368× (= e⁻¹) as likely as one fewer: participant counts 3 → 4 → 5 → 6 = 2.32M, 0.86M, 0.31M, 0.12M (ratios 0.368, 0.367, 0.369).
* `Direct` ⇔ 2 participants. `Indirect`/`Covered` ⇔ ≥3 participants (max 22).
* The Direct share is **63.2% in every amount band, party pair, sender country and receiver country** (it varies by less than 0.5 points), so path length is drawn independently of everything else.

**R2 — Among non-direct payments, the cover method depends on the sender country, not the receiver. (Medium)**
Covered share of all payments by sender: IM 18.4%, BE 9.1%, CH 7.3%, CN 6.5% vs HK 1.9%, LU 2.2%, AU 2.2%. By receiver it sits at 3.6–4.9% for every large country.
*Economic reading:* the sending bank's correspondent set-up (serial vs cover method, MT103 + MT202COV) is a bank or jurisdiction choice made at origination.

**R3 — Each link is hidden independently with p = 0.05. (High)**
P(gap) = 1 − 0.95^(links): 2 participants 4.99% (predicted 5.00%), 3 → 9.74% (9.75%), 4 → 14.2% (14.3%), 5 → 18.5% (18.5%), 8 → 30.9% (30.2%).
* `CONTINUITY_QFLAG = N` ⇔ the path contains `...`. Always true (100%).
* `path_len = PARTICIPANT_COUNT + number of "..."`. Always true (100%). The gap never sits at the first or last position.
* A gap extends to an extra `...` with p ≈ 0.05 (Direct: 299,417 one-gap vs 15,076 two-gap rows, ratio 0.050).

**R4 — An endpoint BIC is swapped ~5% of the time, independently at each end. (High that the rule exists; Low on its meaning)**
First hop ≠ `ORDERING_BIC8` in 4.98% of rows and last hop ≠ `BENEFICIARY_BIC8` in 4.99%. Both happen together in 0.247% of rows (independence predicts 0.249%). The swapped bank is in a different country 95% of the time and has an unrelated ID. **Exception: never happens in ROMANCE_SCAM rows (0 of 2,476).** That suggests romance rows are produced by a separate code path.

### B. Currency & FX conversions

**R5 — Conversion count = number of currency-zone borders crossed along the visible path. (High)**
Map each country to its home currency (most-used currency of senders there), then count adjacent hops whose home currencies differ. This matches `CURRENCY_CONVERSION_COUNT` in a sample of continuous paths, **only 5 mismatches in 276,763 routes (99.998%)**. The euro area counts as one zone (domestic DE→FR = 0 conversions).
* **The payment currency itself is irrelevant to the count.** A USD payment from Germany to France still has 0 conversions.
* *Economic reading:* each correspondent leg into a new currency area books a nostro/vostro FX conversion. Arbitrary part: real banks wouldn't convert a USD payment at a EUR-zone hop.

**R6 — Payment currency is the sender's home currency ~89.5% of the time, regardless of party types. (High)**
Overall: sender home 89.5%, receiver home 4.2%, a third currency 6.3% (mostly EUR 213k, USD 127k, GBP 49k, CHF 42k, i.e. vehicle currencies). The split is identical for B→B, B→C, C→B and C→C (within 0.3 points). Purity varies by country (RU 69%, SE 77%, FR 94%).
*Economic reading:* invoicing in the payer's currency, with USD/EUR as vehicle currencies.

**R7 — Amounts are generated in the payment currency, then converted to USD. (High)**
Round amounts exist **only when the currency is USD**: USD payments are 15.6% multiples of $100 and 38.6% whole dollars. Every other currency is about 0.01% and 1%. The most common values are $10,000, $1,000, $5,000 and $100,000, all in USD.

### C. Payment values

**R8 — ln(USD amount) = sender-country level + 2.0 × (number of Business parties) + noise with σ ≈ 2.07. (High)**
* Each business party multiplies the amount by **e² ≈ 7.39**. Measured ln gaps: B→B − B→C = 2.00, C→B − C→C = 2.00, B→C − C→C = 2.00 (averaged over the top 15 sender countries, range 1.86–2.13).
* Medians: C→C $463, B→C $3,119, C→B $3,229, B→B $22,890.
* The noise is the same in every cell (σ of ln amount 2.07–2.08 in all four party pairs).
* **The sender country sets the level; the receiver country does not.** The spread of country medians is 1.085 (ln units) by sender vs 0.314 by receiver. Highest: MC $34.7k, LI $12.5k, LU $10.9k, KY $9.6k, IE $8.6k, US $7.4k. Lowest: BD $173, UA $202, MU $284, IN $310.
* Sender country + party pair explain 35% of the variance in ln(amount). The individual sender account adds only 7 more points (R² 0.42), so accounts have little spending "personality" of their own.
* *Economic reading:* corporates move working-capital-sized sums. Wealth hubs and offshore centres (MC, LI, LU, KY) originate large transfers. Lower-income senders send remittance-sized amounts. The fixed e² factor is clearly a modelling choice, not a real-world law.

### D. Timing

**R9 — One fixed local-time daily profile, shifted by the sender's time zone. (High)**
After aligning on each sender country's inferred UTC offset, the profile is: about 1% per hour from 02:00 to 06:00, a jump to **7.5% at 08:00**, a lunch dip to 4.3% at 13:00, and a **peak of 7.4–7.6% from 17:00 to 19:00**. The same shape appears for GB, DE, US, CN, JP, AU, BR and AE.
* Business and consumer senders have the **same profile** (within 0.5 points per hour). This is a negative result for "consumers pay in the evening".
* Weekday (local): Monday 18.8%, Tuesday to Thursday about 17–18%, Friday 18.9%, Sunday 6.5%, **Saturday 3.8%**.
* Anomalies follow the same timing (business-hours share 0.53–0.57 vs 0.56 normal). This is a negative result for "scams happen at night or at weekends".

### E. Duration (processing time)

**R10 — Duration is bimodal (fast ≈ 10–60 s vs slow ≈ 5–70 min) and grows with each extra participant. (Medium)**
* Median by participant count: 2 → 39 s, 3 → 126 s, 4 → 418 s, 5 → 590 s, 6 → 796 s, up to about 2,600 s.
* The chance of being slow is set by **the banks involved**. Across ordering banks the slow share ranges from 15% (25th percentile) to 81% (75th percentile), so banks are either "fast" or "slow". It also depends on the beneficiary country: IN 61%, IE 57%, ZA 53% vs IM 30%, BE 30%.
* Duration does **not** depend on UTC hour, weekday or conversion count (all flat). This is a negative result for cut-off times and FX delays.

### F. Parties, accounts & text tokens

**R11 — Party type fixes the name tokens. Sender country fixes the account format. (High)**
* B senders always have `<business>` and/or `<company_keyword>` and never `<first_name>`/`<last_name>`. C senders are the opposite (86% `<last_name>`, 57% `<first_name>`).
* Account format is **all-or-nothing by sender country**: IBAN-style in 100% of rows for CH, GB, FR, DE, IT, BE, AE, SA, UA, TR and others, and 0% for US, SG, CN, HK, JP, AU, CA, KR, RU and others. This matches real IBAN adoption.
* Each account has exactly one BIC (56,400 of 56,400 accounts with ≥20 payments) and one party type.
* B accounts send 44.8 payments each and C accounts 9.9. Senders mostly pay new beneficiaries (90% of payments go to a distinct beneficiary).
* The address country in `BENEFICIARY_DETAILS` matches the beneficiary BIC country in **only 0.6%** of rows. It is filled at random (39% of rows have none). Treat it as arbitrary, not as a geography signal.

### G. Anomalies (6 classes, 7,006 rows = 0.07%)

| Class | n | Who | Reconstructed mechanism | Confidence |
|---|---|---|---|---|
| **ROMANCE_SCAM** | 2,476 | C→C 73%, **C→B 27%** | 500 victim→scammer pairs, 2–8 payments each. **Amounts escalate about 1.6× per step** (median $33 → $54 → $88 → $144 → $206 → $350 → $544 → $1,926). The first payment is about 14× smaller than a normal C→C payment. Gaps between payments are minutes (median 3.6 min). Each victim has exactly 1 scammer; a scammer has 1.3 victims. Romance rows never have the endpoint-BIC swap (R4) | High |
| **FAT_FINGER_MISTAKE** | 1,940 | any | Amount far from the sender's normal: 77% are higher. log₁₀(amount / sender median) spreads from −4 to +7, with a median amount of $260k vs $3.7k normally. Results are more often round (13.5% whole numbers vs 7.4%), which fits a shifted decimal separator. **No "correct" twin payment found**, so the exact power-of-10 rule is unproven | Medium (effect), Low (exact factor) |
| **CEO_SCAM** | 945 | **only B senders** (B→C 72%) | Beneficiary is **new to the sender in 99.8%** of cases. 98.7% cross-border. Mule accounts are reused (up to 10 senders). Amount relative to the sender's median is **bimodal** (about 1× or about 1,000×), not uniformly "high value" | High (B-only, new beneficiary), Medium (amount) |
| **DUPLICATE_PAYMENT** | 679 | any | Groups of **2, 3, 4 or 5 identical payments** (37 / 43 / 49 / 56 groups; this adds up to exactly 679 rows). **Every copy is labelled, including the original.** Same accounts, amount, path and duration; only the timestamp differs, by 1 s to 1.96 h. Normal exact twins are months apart (median 21 days) | High |
| **ACCOUNT_REPLACEMENT_SCAM** | 649 | B→C 57%, any | Beneficiary account is **never seen before** for that sender (0%). Amount is normal (1.1× the sender's median), i.e. a real invoice paid to a swapped account. The swapped account is less often IBAN-style (40% vs 54%) | Medium |
| **CUSTOMER_RECALL** *(undocumented)* | 317 | any | **No distinguishing feature found.** Amount, duration, path, timing, beneficiary country and twins all look like normal payments. Best guess: a random sample of normal payments relabelled as recalled after the fact | Low (negative result) |

**R12 — Scam beneficiaries are concentrated in a small set of receiving countries. (High)**
The three scam classes are 40.7 per 100k payments overall, but **EG 5,495, ID 3,532, SD 2,228, AO 2,116, ET 2,115, IQ 1,501, PH 1,110** per 100k. For ROMANCE, CEO and ACCOUNT_REPLACEMENT, 38–44% of payments go to {EG, ID, IQ, BD, PK, NG, SD, AO, MZ, NP, PH} vs 0.7% of normal payments: **about 60× over-representation**. Romance senders also lean to IN, CN, US.
Error classes (fat finger, duplicate, recall) show **no** country skew (0.6–1.3%). This fits the generator splitting fraud (adversarial, tied to mule geography) from mistakes (random).

---

## 3. Tested and rejected (negative results)

| Hypothesis | Test | Result |
|---|---|---|
| "Scam payments take longer to process" | Scam vs normal duration, **matched on beneficiary country and participant count** | **Rejected for CEO and ACCOUNT_REPLACEMENT:** 741 s vs 674 s matched, 571 s vs 709 s. The raw 15–20× gap (CEO 741 s vs 43 s from the same ordering bank) is **confounded by destination country** (R10 + R12). It still holds partly for ROMANCE (1,148 s vs 415 s) and DUPLICATE (261 s vs 43 s) |
| Path length depends on amount or party type | Direct share by amount band and pair | Rejected: 63.2–63.4% everywhere |
| FX conversions follow payment currency | Conversions vs currency mismatches | Rejected: driven by path country zones only (R5) |
| Consumers pay at different hours from businesses | Local-hour profiles by party type | Rejected: same within 0.5 points |
| Fraud happens at night or at weekends | Local business-hours and weekend share by anomaly | Rejected: 0.53–0.57 vs 0.56 |
| Duration depends on time of day, weekday or FX | Slow share by hour, weekday and conversion count | Rejected: flat (28–30%) |
| Beneficiary address country = beneficiary bank country | Token country vs BIC country | Rejected: 0.6% match |
| CEO scams are always high-value | Amount / sender median | Partly rejected: bimodal, about half near normal |
| Customer recalls follow errors or scams | Twins and nearby anomalies for the same sender | Rejected: no link found |

---

## 4. Corrections to `COMPETITION_SUMMARY.md`

* There are **6 anomaly classes, not 5**: `CUSTOMER_RECALL` is missing from the handbook.
* ROMANCE is not only C→C: **27% are C→B**.
* CEO_SCAM is not always "high-value": the amount is bimodal.
* DUPLICATE_PAYMENT labels the **original as well**, not just the repeat.

## 5. Open questions worth the remaining time

1. **Fat-finger factor:** test whether amount ÷ 10^k (k = ±1…±3) lands on the sender's usual amount distribution, per currency decimal convention (e.g. JPY has 0 decimals).
2. **Slow vs fast banks:** check whether the "slow" flag is a fixed attribute per BIC, and whether duration is a sum of per-hop draws.
3. **Sender-country amount level:** compare with GDP per capita (external, calibration only, APA citation) to support the economic story.
4. **Dual-role accounts:** 253k accounts both send and receive, with the same BIC 99.9% of the time but the same party type only 49.6%. The account ID may be shared across roles by construction.
5. **Covered vs Indirect intermediaries:** find what decides which bank is the intermediary (the US is the top intermediary at 18% of hops, independent of currency).

## 6. Suggested dashboard set (one per feature group)

1. Routing structure (R1, R3, R4)
2. Cover-payment method (R2)
3. Currency choice & FX conversions (R5, R6, R7)
4. Payment values (R8)
5. Timing (R9)
6. Processing duration (R10 + the confounder result)
7. Parties, accounts & tokens (R11)
8. Fraud anomalies: romance, CEO, account replacement (R12 + the table)
9. Operational errors: fat finger, duplicate, recall

## Reproduce

```bash
python -m pip install duckdb pytz
python analysis/00_convert.py <path-to-csv>           # writes data/payments.parquet (~4 min)
cd analysis && for s in 02 03 04 05 06; do python ${s}_*.py > out/${s}.txt; done
```
(`01_profile.py` is the first rough pass and uses its own older view, so run it from the repo root.)
