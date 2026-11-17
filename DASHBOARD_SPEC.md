# Dashboard build spec: UMDAC Datathon 2026 (Swift case)

| | |
|---|---|
| **Deliverable** | `dashboard/index.html` (+ `dashboard.css`, `dashboard.js`, `rules.js`), exported to `submission/DDoS2.0_Dashboard.pdf` |
| **Format** | 14 pages (D0–D13), 1920 × 1440 px each, HTML + CSS + vanilla JavaScript, no framework, no CDN |
| **Deadline** | **19 Nov 2026, 12:00 (MYT)**, PDF format. Target: PDF frozen by 09:00 |
| **Built around** | The official judging rubric (`Idea Brainstrom DDoS 2.0 (3).docx`), aiming at the **Exceptional (17–20)** band; plus the dashboard weights in the Submission Format |
| **Content source** | `Idea Brainstrom DDoS 2.0 (2).docx` = `analysis/VALIDATED_RANKING.md`, + `analysis/V4_FINDINGS.md`, + raw numbers in `analysis/out/` |
| **Design method** | The apple-design skill (clarity, wayfinding, fluid and interruptible interaction) + the dataviz method (form, colour by role, marks, baselines) |
| **Companion** | `PITCH_DECK_SPEC.md` (the deck presents the principal insights; it defines the shared tokens, components and motion code) |

---

## 0. Read this first

1. **The dashboard is the complete rule register.** The deck shows the principal insights. The dashboard must state **every** reconstructed rule with its condition, change, size, scope and limits, so section 5 is the content of record for both deliverables.
2. **Each page must stand alone.** Rubric 4.2 at Exceptional: "a reader can understand the findings from the dashboard alone, without the slides." Every page therefore carries its own takeaway title, rule cards, evidence against a baseline, interpretation and limits.
3. **Dashboard scoring** (Submission Format): charts & supporting evidence **50%**, visual clarity **35%**, correctness & clarity of insights **15%**. Every page leads with evidence against a baseline.
4. **One dashboard per feature group; 5–15 dashboards** (case study). This build has 14 pages: an overview, 10 feature pages (anomaly types gets two: fraud and errors), and 3 synthesis pages (negative results, data preparation & method, coverage & claim index).
5. **The PDF is the product.** Interactions (section 8) exist for the live final and for judges who open the HTML. They are never needed to read a page.
6. **Charts are PNGs from `analysis/charts/`.** That includes the new charts 22–33 produced by `analysis/31_charts_v5.py` (no dataset needed; specified in section 6.2). HTML is used only for KPI tiles, segmented bars, the account anatomy, the recipe panel and tables.

---

## As built (18 Nov 2026)

The dashboard is built in `dashboard/` and exported to `submission/DDoS2.0_Dashboard.pdf` (14 pages). Differences from the plan below:

- **Page size is 1920 × 1440 (4:3), not 16:9.** At 16:9 there was no room for 2–4 rule cards, two readable charts, KPI tiles and the notes band. Rule-card text runs in (label inline with its text) to save height.
- **Charts dropped where they would have been too small to read** (each is still in `analysis/charts/`, and its numbers stay in the rule card):
  - D1: chart 21. The recipe panel takes the whole side column.
  - D2: chart 20.
  - D3: chart 19.
  - D6: chart 23.
  - D9: charts 25 and 18.
  - D10: chart 08, replaced by KPI tiles.
- **D11 has no notes band.** Method, alternative and prediction check sit in the causal-chain card, and chart 28 replaces chart 12.
- **Not built (P2):** narrow-screen menu, interactive SVG charts.

---

## 1. Inputs and shared foundation

- **Precedence of sources:** see `PITCH_DECK_SPEC.md` §1. In short: VALIDATED_RANKING > V4_FINDINGS > `out/20–29` > older passes.
- **Shared files** (build once, before either deliverable):

| File | Specified in |
|---|---|
| `shared/tokens.css` | `PITCH_DECK_SPEC.md` §6.2 |
| `shared/components.css` (rule card, chips, KPI tile, chart frame, tables, segmented bar, flow, anatomy) | `PITCH_DECK_SPEC.md` §6.5 + additions in section 4 here |
| `shared/motion.js` (spring, projection, rubber-band) | `PITCH_DECK_SPEC.md` §7.3 |
| `analysis/31_charts_v5.py` (chart fixes + new charts) | `PITCH_DECK_SPEC.md` §9.2 + section 6.2 here (full list) |
| `shared/assets/swift-logo.png` | Already in the repo. Usage rules: `PITCH_DECK_SPEC.md` §6.8 |

---

## 2. The rubric is the brief

### 2.1 Where the marks are

The rubric applies "across the presentation and the dashboard". The dashboard is the **primary carrier** for 1.2, 2.3, 3.1, 3.2, 4.2 and 4.3. It supports the others.

| # | Criterion (weight) | Exceptional band (condensed) | Dashboard requirement | Where | Acceptance check |
|---|---|---|---|---|---|
| 1.1 | Hypotheses (5%) | Sharp, prioritised, drive the analysis; show how results changed them | Each page opens with a **hypothesis line**: *We expected → we found* | Header of D1–D11 | 11 hypothesis lines; ≥ 4 show a change |
| 1.2 | Rule quality (12%) | Precise, complete, non-obvious, **incl. where they do not apply**; reproducible | Full rule cards (section 4.3) incl. **Does not apply** and a **Recipe** line; a complete pseudo-code generator on D1 | D1–D10 | 0 rule cards with an empty field |
| 1.3 | Explanatory depth (14%) | Alternative/confounder tested and ruled in or out; rejected and unexplained reported; demonstrated vs uncertain separated | An **Alternative tested** line per page; a negative-results page; the scam-speed causal test | D2–D11, D13 | Every feature page names ≥ 1 alternative and its evidence |
| 1.4 | Specificity (5%) | Quantified headline against a baseline | Page titles = one sentence with a number and a comparison; KPI tiles show *value vs baseline* | All | Every title and KPI has a number + comparison |
| 1.5 | Correctness (9%) | Confidence matches accuracy; uncertain rules marked | Confidence chip on every rule; a ladder of all rules by confidence | All, D13 | Partial items never unchipped |
| 2.1 | Economic explanation (5%) | Specific, industry-grounded; alternative explanation weighed | An **Interpretation** panel per page using payment-industry mechanisms | D1–D10 | Every page has one |
| 2.2 | Consistency (4%) | Observation vs interpretation separated; a prediction check; departures from reality flagged | Styling convention (section 4.7); **"Departs from reality"** flags | All | ≥ 1 prediction check (D11); flags on D4, D6, D7, D9 |
| 2.3 | Coverage (3%) | Broad, prioritised; says what could not be explained | Overview rule index ranked by team score; **coverage matrix of all 20 fields**; unexplained list | D0, D13 | All 20 fields mapped; ≥ 6 unexplained behaviours listed |
| 3.1 | Data preparation (5%) | Full log with reasoning and **effect on results** | Issues log: *Issue · Decision · Why · What it changes* | D12 | 13 rows, each with an effect |
| 3.2 | Claim-evidence linkage (7%) | Every claim **verifiable from the submission alone**; estimates labelled | Evidence line under every chart (file · calculation · n); n on every KPI; a claim index | All, D13 | No number without n or baseline; 15 claims indexed |
| 3.3 | Method (8%) | As simple as possible, deliberate, documented for repetition | A **How we found it** line per rule; a method ladder; a reproduce list | All, D12 | Every rule names its method |
| 3.4 | Responsible use (3%) | Only Swift data; concerns acted on; tools disclosed | A responsible-use panel; calibration-only labels; tool and AI disclosure | D12 (+ D7) | Outside facts labelled and cited |
| 4.2 | Dashboard (8%) | Tightly built around the findings, **tells the story on its own** | Overview with the story in 5 sentences; every page standalone | D0 + all | A reader who sees only D0 + one page understands that page's finding |
| 4.3 | Visual clarity (6%) | Every visual makes its point at a glance; takeaway titles; no clutter; no misleading axes | Chart rules (section 7.3); fixed charts 04, 09, 16, 17 | All | No truncated bar axes; ≤ 3 charts per page |

### 2.2 Hard constraints

| Rule | Compliance |
|---|---|
| Dashboards grouped by feature type, each stating the reconstructed rules + ≥ 1 chart showing the rule in the data | D1–D10: rule cards + ≥ 1 chart against a baseline |
| 5–15 dashboards | 14 pages |
| PDF format | Section 9.6 |
| Only Swift's dataset as primary data; outside facts only to interpret (APA-cited) | Calibration-only chip; nothing outside used as evidence |
| "Don't waste time on visual flourishes"; "simple charts count fully; polish is not required" | PNG charts in one house style; motion live-only |

---

## 3. Information architecture

### 3.1 Pages

| Page | Feature group / role | Dataset fields | Rules | Evidence | Deck slide |
|---|---|---|---|---|---|
| **D0** | Overview & how to read | (all) | Rule index (top 15) | Segmented tally (HTML) | 2 |
| **D1** | Generator pipeline (cross-feature) | ORDERING/BENEFICIARY_BIC8, BIC8_PATH, ANOMALY_TYPE | GEN-1, GEN-2 | 13, 21, recipe panel | 7 |
| **D2** | Routing behaviour | BIC8_PATH, PARTICIPANT_COUNT, TRANSACTION_TYPE_CODE, CONTINUITY_QFLAG | RTE-1…4 | 16 (fixed), 32, 20 | 8 |
| **D3** | Processing duration | TOTAL_DURATION | DUR-1, DUR-2 | 01, 02, 19 | 9, 5 |
| **D4** | Currencies & FX | CURRENCY_CODE, CURRENCY_CONVERSION_COUNT, USD_AMOUNT | FX-1…4 | 04 (fixed), HTML split bar | 10 |
| **D5** | Payment values | USD_AMOUNT, ORDERING/BENEFICIARY_TYPE | VAL-1…3 | 24, 17 (fixed), 09 (fixed, optional) | 11 |
| **D6** | Time & calendar | EPOCH_SECONDS | TIME-1…4 | 22, 05, 23 | 12 |
| **D7** | Parties & accounts | ORDERING/BENEFICIARY_ACCOUNT, *_TYPE | PTY-1…4 | Anatomy (HTML), 29, 11 (optional), 10 (calibration only, optional) | 13 |
| **D8** | Party details & tokens | ORDERING/BENEFICIARY_DETAILS, *_TOKENS | TXT-1…3 | 31, token template (HTML) | 13 (1 line) |
| **D9** | Anomaly types I: fraud | ANOMALY_TYPE (romance, CEO, account replacement) | ANO-1…4 | 06, 26, 18 | 14 |
| **D10** | Anomaly types II: operational errors | ANOMALY_TYPE (duplicate, fat finger, recall) | ERR-1…4 | 14, 27, 08 | 14 |
| **D11** | Cause vs correlation & rejected hypotheses | TOTAL_DURATION × ANOMALY_TYPE, all | ANO-5, NEG | 30, 28, table | 15, 17 |
| **D12** | Data preparation, method & responsible use | (all) | (none) | Tables | 6, 4 |
| **D13** | Coverage, confidence & claim index | (all) | (all) | Matrix + tables | 18 |

### 3.2 Coverage map: all 20 fields (rubric 2.3)

| # | Field | Rules | Pages |
|---|---|---|---|
| 1 | `EPOCH_SECONDS` | TIME-1, TIME-2, TIME-3, TIME-4, GEN-1 | D6, D1 |
| 2 | `CURRENCY_CODE` | FX-1, GEN-1 | D4, D1 |
| 3 | `USD_AMOUNT` | VAL-1, VAL-2, VAL-3, FX-3, ANO-1, ANO-2, ERR-2 | D5, D4, D9, D10 |
| 4 | `ORDERING_BIC8` | GEN-1, RTE-3, RTE-4, DUR-1 | D1, D2, D3 |
| 5 | `BENEFICIARY_BIC8` | GEN-1, ANO-5 | D1, D11 |
| 6 | `BIC8_PATH` | RTE-1, RTE-2, RTE-4, DUR-1, FX-2 | D2, D3, D4 |
| 7 | `TOTAL_DURATION` | DUR-1, DUR-2, ANO-5 | D3, D11 |
| 8 | `CONTINUITY_QFLAG` | RTE-2 | D2 |
| 9 | `CURRENCY_CONVERSION_COUNT` | FX-2 | D4 |
| 10 | `PARTICIPANT_COUNT` | RTE-1, RTE-2 | D2 |
| 11 | `TRANSACTION_TYPE_CODE` | RTE-3 | D2 |
| 12 | `ORDERING_ACCOUNT` | PTY-1, PTY-4 | D7 |
| 13 | `BENEFICIARY_ACCOUNT` | PTY-2, PTY-3, ANO-3, ANO-4 | D7, D9 |
| 14 | `ORDERING_DETAILS` | TXT-2, TXT-3 | D8 |
| 15 | `ORDERING_TOKENS` | TXT-1 | D8 |
| 16 | `BENEFICIARY_DETAILS` | TXT-2, PTY-2 | D8, D7 |
| 17 | `BENEFICIARY_TOKENS` | TXT-1 | D8 |
| 18 | `ORDERING_TYPE` | VAL-1, PTY-4, ANO-2 | D5, D7, D9 |
| 19 | `BENEFICIARY_TYPE` | VAL-1 | D5 |
| 20 | `ANOMALY_TYPE` | GEN-2, ANO-1…5, ERR-1…4 | D9, D10, D1, D11 |
| (21) | `DISCLAIMER` (row 1 only) | Dropped (D12 log) | D12 |

---

## 4. Page template & components

### 4.1 Anatomy (1920 × 1440; margins 64; 12 columns, 32 px gutters)

```
┌────────────────────────────────────────────────────────────────────────────────────┐
│ D3 · Processing duration · Fields: TOTAL_DURATION, BIC8_PATH      [High][Partial]  │ eyebrow 18 px
│ Takeaway title: one sentence, a number, a comparison                     (44 px)  │
│ We expected: … → We found: …                                     (hypothesis line) │ 19 px ink-2
├──────────────────────────────┬─────────────────────────────────────────────────────┤
│ RULES (cols 1–5)             │ PRIMARY CHART (cols 6–12)  PNG ≈ 1060 × 592          │
│  ┌ DUR-1 ─────────────────┐  │  caption · Evidence: file · calc · n                │
│  │ When / Changes / Size  │  ├──────────────────────────┬──────────────────────────┤
│  │ Applies to / Not when  │  │ SECONDARY CHART (6–9)    │ KPI TILES ×3 (10–12)     │
│  │ Recipe · Evidence      │  │ PNG ≈ 500 × 280          │ value vs baseline        │
│  └────────────────────────┘  │                          │                          │
│  ┌ DUR-2 ─────────────────┐  │                          │                          │
├──────────────────────────────┴──────────────────────────┴──────────────────────────┤
│ How we found it │ Alternative tested │ Interpretation (+ departs from reality) │ Limits │ footer band 19 px
│ ◂ D2 Routing                         DDoS 2.0 · Swift case · page 4 of 14   D4 FX ▸ │ 16 px
└────────────────────────────────────────────────────────────────────────────────────┘
```

Zones (y): header 64–232 · body 248–856 · footer band 872–1000 · page footer 1016–1040.

Variants:
- **A**, shown above: rules + primary + secondary + KPIs (D1–D10).
- **B**, evidence-led: two equal charts + rules below (D11).
- **C**, tables: D0, D12, D13.

### 4.2 Header contract

- **Eyebrow:** `D# · Feature group · Fields: …` + a confidence summary (one chip per confidence level present on the page).
- **Title:** ≤ 2 lines at 44 px, weight 700, tracking −0.02em. One sentence with a segment, a number and a comparison (rubric 1.4).
- **Hypothesis line** (rubric 1.1): `We expected: <prior> → We found: <result>` in 19 px `--ink-2`, with "We found" in `--ink-1` weight 600.

### 4.3 Rule card contract

This uses the deck's `.rule-card` component (`PITCH_DECK_SPEC.md` §6.5), with all fields required on the dashboard:

| Field | Content rule | Rubric |
|---|---|---|
| **ID + name** | e.g. `DUR-1 · Duration is a sum of fixed bank delays` | 3.2 (traceable) |
| **Confidence chip** | High · Mechanism confirmed, size estimated · Open · Rejected | 1.5 |
| **Realism chip** | Realistic · Artificial · Realistic mechanism, artificial parameters | 2.2 |
| **When** | The trigger condition and the records it covers (with n) | 1.2 |
| **Changes** | Which field changes, and in which direction | 1.2 |
| **By how much** | Size with numbers and a baseline | 1.2, 1.4 |
| **Does not apply** | Exceptions, limits, segments where it fails | 1.2 (Exceptional) |
| **Recipe** | One line of pseudo-code another team could implement | 1.2 (Exceptional) |
| **Evidence** | Chart file · calculation file/table · n | 3.2 |

Two cards fit per rules column at 19 px. A page with 3–4 rules uses compact cards: the What/How-much fields merge into one "Rule" sentence, while *Does not apply*, *Recipe* and *Evidence* stay.

### 4.4 KPI tile contract (dataviz stat tile)

`label` (sentence case, no colon) · `value` (56–64 px, weight 700, proportional figures) · `comparison` (19 px, e.g. "vs 8% of normal payments") · `n` (16 px, `--ink-2`). At most one **hero figure** per page; on D0 that is "61 of 81".

### 4.5 Chart frame

- `<figure class="chart">` contains the `<img>` (`alt` = takeaway + key numbers) and a `<figcaption>` holding the evidence line: `Evidence: 01_delay_prediction.png · out/11 · n = 706,334 routes`.
- PNGs keep their own takeaway title and subtitle, so do not repeat them in HTML.
- There is no border around a PNG: its surface `#fcfcfb` equals the page surface. On hover (live) it shows a 1 px `--border` ring plus a "click to enlarge" affordance.

### 4.6 Footer band (4 columns, 19 px)

1. **How we found it**: the method in one sentence (3.3).
2. **Alternative tested**: the competing explanation and the evidence that decides it (1.3, 2.1).
3. **Interpretation**: the real-world mechanism, styled as interpretation, plus a **Departs from reality** flag where relevant (2.1, 2.2).
4. **Limits**: what is uncertain or unexplained on this page (1.3, 2.3).

### 4.7 Observed vs interpretation (rubric 2.2, 3.2)

| Kind | Styling |
|---|---|
| Observed in the data | Plain text in `--ink-1` |
| Interpretation | `.interp` block: 2 px `--axis` left rule, "Interpretation" eyebrow, `--ink-1` text |
| Estimate | `≈` before the number + an outline `est.` chip |
| Outside fact | Outline chip `Calibration only · cited` (info icon) |
| Departs from reality | Outline chip `Departs from reality` (info icon) + one sentence |

---

## 5. Page-by-page specification (the rule register)

Numbers below are validated. Their sources are in each evidence line. `out/NN` means `analysis/out/NN_*.txt`, and `Tn`/`Mn` refer to a table inside it.

---

### D0 · Overview & how to read (variant C)

- **Title:** `We rebuilt the generator's recipe: 15 ranked rules across 8 feature groups, re-tested on all 10,000,000 payments`
- **Left (5 cols):**
  - **Hero figure:** `61 of 81` "team claims confirmed on all 10,000,000 rows", with the tall segmented bar beneath: 61 confirmed (`--conf-high`) · 14 partly right (`--conf-partial`) · 4 not reproduced (`--conf-rejected`) · 2 need outside data (`--baseline`).
  - **The story in 5 sentences** (22 px):
    1. The generator builds each payment in a fixed order: the customer sets the amount, then the route's first bank sets currency, clock and speed (D1).
    2. Duration is arithmetic: each bank on the route adds its own fixed delay (D3).
    3. Hidden settings can be read straight off the data: a daily FX rate, January clocks, weekly quotas and account-number codes (D4, D6, D7).
    4. Many "patterns" are side effects of that order: scams look slow only because scam money lands at small, slow banks (D11).
    5. Some behaviour is invisible in a single payment row: the size of a fat-finger slip and the reason for a customer recall (D10, D13).
- **Right (7 cols): rule index** (the top 15 from the team ranking; columns *Rank · Rule · Page · Confidence*):

| Rank | Rule | Page | Conf. |
|---|---|---|---|
| 1 | Duration = sum of fixed bank delays + 0–10 min on Covered links + one ~10 s noise | D3 | High |
| 2 | 5% "launched elsewhere" payments reveal the order of steps | D1 | High |
| 3 | "Scams are 17× slower" is an illusion (small, slow banks) | D11 | High |
| 4 | Account numbers decode: alphabetical list, mod-97 check digits, mirror address | D7 | High |
| 5 | Hidden daily FX rate per currency, uniform ±1.5% steps | D4 | High |
| 6 | Hand-typed calendar: weekly 50,000-unit quotas, weekday weights, January clocks | D6 | High |
| 7 | ln(amount) = country + 1 (tier) + 2 per business party + noise | D5 | High |
| 8 | Route: 1/e per extra bank, 5% masks, 5% extension | D2 | High |
| 9 | Romance recipe: 500 × 2–8 payments, ×1.5 line, ~18 min | D9 | High |
| 10 | What the generator does not do (chains, holidays, nesting…) | D11 | High |
| 11 | TOKENS is a fill-in template | D8 | High |
| 12 | Conversions = currency borders crossed | D4 | High |
| 13 | Payees are people with several accounts; 20.2% one-off weekly | D7 | High |
| 14 | Rule-based detectors: duplicates and romance ≥ 96% precision | D10 | High |
| 15 | Bank behaviour fixed per bank (Covered pairs, hubs, closed/open senders) | D2 | High |

- **Bottom band: how to read this dashboard.** Colour roles (blue = the rule or finding · orange = anomaly or rejected model · gray = baseline / normal payments), the chip legend, the interpretation style, the evidence-line format, and the dataset facts: `10,000,000 payments · 30 Apr – 31 Jul 2023 · 20 fields · 7,006 labelled anomalies (0.07%) in 6 classes, 1 undocumented`. Swift logo with `Case partner` label (top-right, 36 px).

---

### D1 · Generator pipeline (cross-feature, variant A)

- **Title:** `5% of payments are launched from another bank, revealing the order: amount from the customer; currency, clock and speed from the route`
- **Hypothesis line:** We expected: the 5% of routes that start at "the wrong bank" are noise to clean → We found: a built-in natural experiment that shows which fields follow the customer and which follow the route.

**GEN-1 · The order of steps** `High` · `Realistic mechanism, artificial parameters`
- **When:** 4.985% of payments start at a bank other than the customer's; independently, 4.995% end at a bank other than the payee's (both together 0.247% vs 0.249% expected under independence). The substitute is abroad 95% of the time; every busy account sits between 0% and 10%.
- **Changes:** currency (route bank's home currency 93.1% vs customer bank's 1.6%), local clock (the route bank's country), speed (route bank slow & customer's fast → 97.5% slow vs 8.9% in the reverse case), conversions (100% follow the route).
- **Unchanged:** amount (rich customer via a poor-country bank $4,856 vs poor customer via a rich-country bank $326, B→C medians), IBAN account and bank inside it (100%), country in name and address text (100%).
- **Does not apply:** romance scams (0 of 2,476 start or end elsewhere); scams never end at a swapped bank (0 of 4,070).
- **Recipe:** `first = other_bank_by_size() if rand() < 0.05 else customer.bank` (bank chosen by size: ≈, est.)
- **Evidence:** `13_who_decides.png · HIDDEN_LAYER.md H3 (out/13) · n = 498,399`

**GEN-2 · Anomalies are stamped at two levels** `High` · `Artificial`
- **When:** all 7,006 labelled rows.
- **Changes:** five labels are stamped on **payments**, so their senders look like busy senders (median normal payments by the sender: fat finger 333, recall 297, duplicate 267, account replacement 240, CEO 101, vs 454 for a random business payment's sender). Romance is stamped on **customers**: median 0, and 68% of victims never make another payment.
- **Also:** romance rows come from a separate code path. They are never rounded (2.2% whole vs 38.6%), never swapped, and copy one route and duration across the sequence.
- **Does not apply:** the 42 inactive romance victims with an IBAN all carry a customer number inside their own country's block. They are real customers, not invented accounts.
- **Recipe:** `label_payment(rate) for CEO/AR/FF/DUP/RECALL; romance: pick 500 customers → write sequences`
- **Evidence:** `21_injection_level.png · out/28 (I1–I5) · V4_FINDINGS.md V3, V5`

**Recipe panel** (HTML `<pre>`, mono 17 px, `--plane` background, radius 16; lines with ≈ are estimates):

```text
# Reconstructed generator, DDoS 2.0. "≈" = estimated; everything else validated on all 10M rows.
for week in 13 weeks:                                    # TIME-1 units = 15,10,10,17,17,15,17,24,19,10,12,15,19
  repeat units[week] × 50,000:
    sender = pick_customer()                             # PTY-1/4 alphabetical blocks; busy accounts dominate
    payee  = pick_person()                               # PTY-3  2/3 home customers; 20.2% one-off payees
    ln_amt = level[sender.country] + 1·high_tier[sender.bank] + 2·n_business + noise     # VAL-1
    first  = other_bank() if rand() < 0.05 else sender.bank     # GEN-1 (≈ chosen by size)
    last   = other_bank() if rand() < 0.05 else payee.bank      # GEN-1 (independent)
    ccy    = home_ccy[first]          # FX-1 93.4%; else receiver's or a vehicle currency
    amount = round_like_people(ln_amt, ccy)  # VAL-2 38.5% rounded; 1-digit → 1 or 5 (≈ list of nice amounts)
    usd    = amount × rate[ccy][day]  # FX-3 one rate per day; steps ≈ U(−1.5%, +1.5%)
    time   = local clock of first.country on its 1 Jan UTC offset   # TIME-2/3 weekday weights, weekend curves
    k = 0; while rand() < 1/e: k += 1                    # RTE-1 extra visible banks
    middle = k banks drawn by size                       # RTE-4 (≈ extra pull to the biggest banks)
    type   = Direct if k == 0 else (Covered if covered_pair[first,last] else Indirect)   # RTE-3
    conv   = currency borders between consecutive visible banks                        # FX-2
    dur    = Σ delay[b] over visible banks               # DUR-1 fast ≈ 7 s; slow ≈ Gamma(2, 13.5 min), fixed per bank
           + cover_extra[pair] if covered_pair           #       ≈ U(0, 10 min), fixed per pair (≈ which links)
           + Gamma(2, 5 s)                               #       one noise term per payment
    path   = mask each link with "…" w.p. 5%; extend a mask w.p. 5%                   # RTE-2 display only
stamp payment-level anomalies (CEO, account replacement, fat finger, recall)          # GEN-2
write 500 romance sequences as consecutive rows in the first 24% of the file          # ANO-1
write 185 duplicate groups (2–5 copies within 2 h) as adjacent rows                   # ERR-1
shuffle all other rows                                                                 # V7
```

- **Charts:** primary `13_who_decides.png`; secondary `21_injection_level.png`.
- **KPIs:** `498,399` "payments launched from another bank (5%)" · `93.1% vs 1.6%` "currency follows the route bank vs the customer's bank" · `97.5% vs 8.9%` "slow when the route bank is slow vs when only the customer's is" · `0 of 2,476` "romance payments swapped".
- **Footer band:**
  - *How we found it:* "Natural experiment: the swap separates the customer's bank from the route's first bank, so each field can be attributed to one of them."
  - *Alternative tested:* "The 5% are data errors to clean: rejected; they are systematic (every account 0–10%) and every field follows one of the two banks exactly."
  - *Interpretation:* "A company paying through a foreign subsidiary or treasury centre: the payment runs in that bank's currency and hours while the amount reflects the company."
  - *Limits:* "How the substitute bank is chosen (by size) is estimated."

---

### D2 · Routing behaviour (variant A)

- **Title:** `Every payment flips the same coin: 63.2% go Direct (= 1 − 1/e) in every segment, and "…" is a 5% mask that changes nothing`
- **Hypothesis line:** We expected: route length depends on amount, distance or currency, and "…" hides real banks → We found: one fixed coin per extra bank, and "…" is cosmetic.

**RTE-1 · Route length** `High` · `Artificial`
- **When:** every payment.
- **Changes:** `PARTICIPANT_COUNT`, `TRANSACTION_TYPE_CODE`. Each extra visible bank is added with probability 1/e (0.368).
- **By how much:** Direct = 1 − 1/e = 63.2% (6,008,014 observed vs 6,005,145 predicted, 1.9 SE). Participant counts 3 → 4 → 5 → 6 fall by 0.368, 0.367, 0.369 (2.32M, 0.86M, 0.31M, 0.12M).
- **Does not apply:** nothing changes the coin. Direct share is 63.2–63.4% in every amount band, party pair, sender and receiver country, and 99.5% of busy bank pairs (46,706 with 30+ payments) sit between 0.5 and 0.8 Direct.
- **Recipe:** `k = 0; while rand() < 1/e: k += 1`
- **Evidence:** `16_route_model_test.png (fixed) · out/23 · FINDINGS.md R1`

**RTE-2 · The "…" mask** `High` · `Artificial`
- **When:** every link between two visible banks.
- **Changes:** `BIC8_PATH`, `CONTINUITY_QFLAG`. Each link is shown as "…" with 5%; a mask grows by one more "…" with 5% (A;…;…;B).
- **By how much:** routes with "…" = 1 − 0.95^links (observed 4.99 / 9.74 / 14.2 / 18.5 / 30.9% vs model 5.00 / 9.75 / 14.3 / 18.5 / 30.2% for 1, 2, 3, 4, 7 links). `CONTINUITY_QFLAG = N` ⇔ "…" present (100%). Path length = `PARTICIPANT_COUNT` + number of "…" (100%).
- **Does not apply:** never at the first or last position. "…" adds no time (median 26 / 1,445 / 3,082 s with vs 26 / 1,444 / 3,100 s without, for 0 / 1 / 2 slow banks), no conversion (100% explained by visible banks, 46,003 routes) and no amount change.
- **Recipe:** `for link in links: if rand() < 0.05: mask(link); if rand() < 0.05: extend(mask)`
- **Evidence:** `32_gap_by_links.png · FINDINGS.md R3 · HIDDEN_LAYER.md H4`

**RTE-3 · Covered vs Indirect** `High` (fixed per pair) · `Partial` (which pairs) · `Realistic tendency`
- **When:** non-direct payments.
- **Changes:** `TRANSACTION_TYPE_CODE`. Covered is a fixed property of the bank pair: 0 mixed of 322,631 pairs (purity 100% by pair vs 57% by sending bank + receiver country, 8% by sending bank).
- **By how much:** driven by hub senders (the 15 with the highest Covered share are all fast; 0 slow). Within a hub, the busiest fifth of partners is Covered 35.7% vs 10.3% for the quietest; same-country pairs 29.2% vs cross-zone 16.5%; Covered pairs carry 78 payments on average vs 28. Covered-type links add a fixed 0–10 min (D3).
- **Does not apply:** not a receiver trait (correlation of a receiver's Covered status across hubs 0.009, 39,707 pairs); not reciprocal (24.6% vs 21.4%). **Scams** are almost never Covered (0.84% vs 11.3% of non-direct payments; 2.5% vs 23.9% even on shared pairs).
- **Recipe:** `covered_pair[s, r] ≈ hub(s) and rank_of(r in s.partners) high`
- **Evidence:** `20_covered_by_partner_rank.png · out/26 (C2–C8) · out/22 (M9) · out/20 (T24)`

**RTE-4 · Who sits in the middle** `High` · `Artificial`
- **When:** non-direct payments.
- **Changes:** middle banks are drawn by size, ignoring geography and currency: a bank's use as a middle bank tracks its use as an end bank (r = 0.93, 6,627 banks). The top size octile is used 1.07× its receiving share vs 0.56–0.68× for octiles 1–7. The middle bank is in the sender's country 5.6% of the time and the receiver's 6.4%; a sending bank uses a median of 299 different middle banks.
- **Also:** sending banks are either closed-list (most volume to their top 20 partners) or open (bimodal vs a 16.9% baseline); 215 banks with 10,000+ payments have a median of 2,078 partners.
- **Does not apply:** no "nesting" through a big bank in the same currency zone (14.16% vs 14.19% by chance). Currency jurisdiction is only partly respected: USD routes via a US bank 65% vs 25%; EUR via a euro-area bank 86% vs 38% (real life ≈ 100%).
- **Evidence:** `out/20 (T7, T9) · out/22 (M9b) · DEEP_DIVE.md D6 · TEAM_DOC_CROSSCHECK.md §5`

- **Charts:** primary `16_route_model_test.png` (dot plot, fixed); secondary `32_gap_by_links.png`; third (KPI column swap) `20_covered_by_partner_rank.png`.
- **KPIs:** `63.2%` "Direct in every segment (model 1 − 1/e = 63.21%)" · `+15.9` "log-likelihood, 1/e vs 40% on 783 route shapes" · `0 of 322,631` "bank pairs mixed Covered / Indirect".
- **Footer band:**
  - *How we found it:* "Likelihood of all 783 route shapes under two models; invariance of the Direct share across segments; purity of Covered by pair, bank and country."
  - *Alternative tested:* "40% per bank + 1-in-8 masks (same structure, fitted 0.3993 / 0.1251): ties when fitted freely, but the round 40% misses the Direct count by 5.2 SE. 'Cover method set by sender country': rejected; hub banks create the country pattern."
  - *Interpretation:* "Each hop is one more correspondent relationship; cover payments (a separate funding message) are set up where a hub has a standing arrangement with a busy partner. **Departs from reality:** route length ignores amount, distance and currency, and 35% of USD routes avoid US banks."
  - *Limits:* "Exactly which pairs are Covered is a strong tendency, not a recovered rule."

---

### D3 · Processing duration (variant A)

- **Title:** `Duration is a sum: each bank's fixed delay + 0–10 min on Covered links + one ~10 s noise term; 91% of unseen routes predicted within 10%`
- **Hypothesis line:** We expected: duration depends on time of day, FX conversions or fraud → We found: only the banks on the route matter; their fixed delays add up.

**DUR-1 · Additive delays** `High` · `Realistic mechanism, artificial parameters`
- **When:** every payment.
- **Changes:** `TOTAL_DURATION` = Σ (fixed delay of each visible bank) + a fixed U(0, 10 min) extra on a Covered-type link + one noise term per payment (≈ Gamma(2, 5 s), mean ~10 s).
- **By how much:** delays learned only from 2-bank payments predict 3–5-bank routes with a median error of 0.1–2.1%; 91% of 706,334 routes within 10%. The bank pair explains 98.5% of the variance of log duration (vs 5.1% for the receiving country). In slow pairs, 92.1% of payments are within 2% of the pair's median. Covered-type fast-fast Direct links: 333 s vs 24 s. Noise spread is 6.9 s with 2 banks vs 7.5 s with 3 (per-bank noise would give ≈ 8.5 s).
- **Does not apply:** hour, weekday and conversion count add nothing (slow share flat at 28–30%); "…" adds nothing; the anomaly label adds nothing (D11).
- **Recipe:** `dur = sum(delay[b] for b in visible) + (cover_extra[pair] if covered) + gamma(2, 5)`
- **Evidence:** `01_delay_prediction.png · 02_delay_steps.png · DEEP_DIVE.md D1 (out/11) · out/22 (M1, M2) · TEAM_DOC_CROSSCHECK.md §3`

**DUR-2 · Bank speed classes** `High` (two classes) · `Partial` (the law)
- **When:** every bank, fixed in both roles (2,825 of 2,885 banks have the same class as sender and receiver).
- **Changes:** about half the banks are slow: 49.3% of 4,988 banks, carrying 18.4% of volume. Slow shares by size fifth are 57 / 56 / 53 / 53 / 32% (smallest → largest).
- **By how much:** a fast middle bank adds a median 7 s (middle half 4–10 s). Slow-bank delays have a median 23.6 min and mean 27 min. The best of four laws is Gamma(shape 2, scale 13.5 min): KS 0.040 vs log-normal 0.080, exponential 0.115, uniform 0.461.
- **Does not apply:** the Gamma fit is above the exact-fit threshold (KS critical 0.028), and delays are estimated from payment floors, so the law is the most likely one, not a proven one.
- **Recipe:** `delay[b] = 7 s if fast else Gamma(2, 13.5 min)  # drawn once per bank`
- **Evidence:** `19_slow_bank_gamma.png · out/29 (L1–L6) · DEEP_DIVE.md D1`

- **Charts:** primary `01_delay_prediction.png`; secondary `02_delay_steps.png`; third `19_slow_bank_gamma.png` (small, beside the KPIs).
- **KPIs:** `91%` "of unseen 3–5-bank routes within 10% of the predicted sum" · `98.5% vs 5.1%` "of log-duration variance: bank pair vs receiving country" · `333 s vs 24 s` "Covered-type vs other fast-fast links".
- **Footer band:**
  - *How we found it:* "Estimate each bank's delay on the simplest payments, then predict longer routes it never saw (out-of-sample); KS test of 4 laws."
  - *Alternative tested:* "Cut-off times or hourly queues: rejected (flat by hour and weekday). Country speed: rejected (98.5% bank pair vs 5.1% country). Per-bank noise: rejected (spread does not grow with route length)."
  - *Interpretation:* "Large banks process straight through in seconds; smaller banks queue payments for manual and compliance checks; a cover payment adds a separate funding leg. **Departs from reality:** a fixed, noise-free delay per bank."
  - *Limits:* "The delay law (Gamma) and the 0–10 min cover extra are estimated distributions."

---

### D4 · Currencies & FX (variant A)

- **Title:** `Currency follows the route's first bank (93.4%), every currency border adds one conversion (100%), and a hidden daily rate converts to USD`
- **Hypothesis line:** We expected: conversions follow the payment currency, and USD amounts are generated in USD → We found: conversions count borders, and amounts are made in local currency, rounded, then converted at a hidden daily rate.

**FX-1 · Currency choice** `High` · `Realistic`
- **When:** every payment.
- **Changes:** `CURRENCY_CODE` = the home currency of the route's **first bank** in 93.4% of payments; the receiver's currency 3.8%; a third currency 2.8% (mostly EUR, USD, GBP, CHF: vehicle currencies).
- **By how much:** when the receiving bank is in the euro area, direct payments from CH, GB, US, JP, SG and CN are in EUR 7.3–8.1× more often. The split is identical for B→B, B→C, C→B and C→C (within 0.3 points).
- **Does not apply:** measured from `ORDERING_BIC8` instead of the route's first bank, home currency falls to 89.5%. That is the 5% launched elsewhere (D1), not a different rule.
- **Recipe:** `ccy = home_ccy[first_bank]  # else receiver's / vehicle currency`
- **Evidence:** `HIDDEN_LAYER.md H3 · out/20 (T17) · FINDINGS.md R6`

**FX-2 · Conversion count** `High` · `Realistic mechanism, artificial detail`
- **When:** every payment.
- **Changes:** `CURRENCY_CONVERSION_COUNT` = number of adjacent visible banks whose home currencies differ (the euro area counts as one zone).
- **By how much:** 100% of 9.2M continuous paths and of paths with "…".
- **Does not apply:** the payment currency is ignored. A USD payment from Germany to France has 0 conversions.
- **Recipe:** `conv = sum(zone[a] != zone[b] for a, b in pairs(visible_banks))`
- **Evidence:** `FINDINGS.md R5 · TEAM_DOC_CROSSCHECK.md §1 · VALIDATED_RANKING.md #12`

**FX-3 · Hidden daily rate and local rounding** `High` · `Realistic idea, artificial parameters`
- **When:** every non-USD payment.
- **Changes:** `USD_AMOUNT` = local amount × the day's rate. There is one rate per currency per day (EUR: 90 distinct daily rates, 1.101–1.218).
- **By how much:** after dividing by the day's rate, 38.8% (EUR), 38.7% (GBP) and 38.8% (CHF) of amounts under $50k are whole numbers, matching USD's 38.6%. Daily steps are uniform within ±1.5%: CHF kurtosis 1.76 (uniform = 1.8, normal = 3); 97.8% / 98.9% of EUR / GBP days within ±1.5%. The three series are independent (daily-change correlation 0.01–0.08).
- **Does not apply:** the partial last day (31 Jul) reads −7.7% for EUR, an artefact of few payments, so it is excluded. HKD and AED, pegged in reality, drift 13.0% and 14.1%.
- **Recipe:** `rate[c][d] = rate[c][d-1] × (1 + U(−0.015, 0.015))`
- **Evidence:** `04_hidden_fx_rate.png (fixed) · out/21 (T15, T16) · out/22 (M8) · DEEP_DIVE.md D3`

**FX-4 · Jurisdiction partly respected** `High` · `Departs from reality`
- **When:** non-direct payments where neither end bank is in the currency's home zone.
- **By how much:** USD payments pass a US bank 65% of the time vs 25% for other currencies; EUR passes a euro-area bank 86% vs 38%.
- **Does not apply:** in real correspondent banking this would be ≈ 100%, so 35% of these USD routes would be impossible in reality.
- **Evidence:** `TEAM_DOC_CROSSCHECK.md §5 (out/18)`

- **Charts:** primary `04_hidden_fx_rate.png` (fixed); secondary: **HTML tall segmented bar** "Currency of the payment, measured from the route's first bank": 93.4% home (`--finding`) · 3.8% receiver's (`--contrast`) · 2.8% third (`--baseline`).
- **KPIs:** `100%` "of 9.2M paths: conversions = currency borders" · `38.8% vs 38.6%` "whole euros at the day's rate vs whole dollars" · `13–14%` "drift of pegged HKD and AED".
- **Footer band:**
  - *How we found it:* "Read each day's rate off the spike of exactly 100,000 EUR; validated by back-substitution (whole-number share restored)."
  - *Alternative tested:* "Conversions follow the payment currency: rejected (borders explain 100%). Amounts rounded in USD: rejected (local whole-number share 38.7–38.8% ≈ USD 38.6%)."
  - *Interpretation:* "Payers invoice in their bank's currency; USD and EUR are vehicle currencies; each hop into a new zone books an FX leg on a nostro account. **Departs from reality:** ±1.5% daily moves, drifting pegs, USD routes that skip US banks."
  - *Limits:* "Rates are recovered only for currencies with enough round payments."

---

### D5 · Payment values (variant A)

- **Title:** `Each business party multiplies the amount by e² (7.4×), a high-tier bank by e (2.7×); then 38.5% of amounts are rounded`
- **Hypothesis line:** We expected: currency and route type change the amount → We found: only the customer's country, bank tier and the two party types matter, in whole-number log steps.

**VAL-1 · Amount formula** `High` · `Realistic direction, artificial steps`
- **When:** every normal payment.
- **Changes:** ln(USD amount) = sender-country level + 1 × [customer's bank is high-tier] + 2 × (number of business parties) + noise.
- **By how much:** ln gap per business party 2.00 (15 countries, range 1.86–2.13), i.e. ×e² = 7.39. Typical medians: C→C $463 → B→C $3,119 / C→B $3,229 → B→B $22,890. Bank tiers sit in two clean humps ±0.5 around the country mean, 2.70× (= e) apart in 47 countries. The sender country sets the level (spread of country medians 1.085 ln by sender vs 0.314 by receiver). Country + party pair explain 35% of variance; the individual account adds only 7 points.
- **Does not apply:** currency (≤ 1.4% within an account), route type and timing (largest gap after country and parties 0.1–3.5%). Tier is unrelated to bank size or speed (slow 47.8% vs 48.1%; median payments 1,401 vs 1,534). Anomalies use their own amount rules (D9, D10).
- **Recipe:** `ln_amt = level[c] + 1*high_tier + 2*n_business + noise`
- **Evidence:** `24_amount_staircase.png · FINDINGS.md R8 · out/20 (T19) · TEAM_DOC_CROSSCHECK.md C4`

**VAL-2 · Rounding** `High` (shares) · `Partial` (the 1/5 snap mechanism) · `Realistic`
- **When:** every payment, after the amount is drawn and before conversion.
- **Changes:** 38.5% of payments are rounded in their own currency, whatever the size (USD bands $1 to $100M: 37.6–40.8% whole) and whoever the parties are (38.3–38.8% for all four pairs).
- **By how much:** of rounded amounts, ≈ 55% go to whole units, 34% to one significant digit, 8% to two, 3% to three (the same in every size band from $1,000 to $10M). A one-digit amount leads with 1 in 45.9% and with 5 in 26.2% (vs 18% and 9% under plain rounding). Two-digit amounts favour a 5 in second place (22,769 vs ≈ 6,500 for other digits). Among one-digit amounts of $1,000–$9,000, $1,000 and $5,000 make up 71%.
- **Does not apply:** romance payments are never rounded (2.2% whole vs 38.6%) because they are built after the normal pipeline (D9).
- **Recipe:** `if rand() < 0.385: amount = snap(amount, mode ~ {units .55, 1sd .34, 2sd .08, 3sd .03})  # 1sd prefers 1 and 5`
- **Evidence:** `17_rounding_digits.png (fixed) · 09_round_number_digits.png (fixed) · V4_FINDINGS.md V2 · out/25`

**VAL-3 · No standing orders** `High` (negative) · `Artificial`
- **When:** repeat payments between the same pair.
- **By how much:** same-amount repeats 0.0–0.1%; no peaks in repeat gaps at 7, 14 or 30 days.
- **Evidence:** `DEEP_DIVE.md D10`

- **Charts:** primary `24_amount_staircase.png`; secondary `17_rounding_digits.png` (fixed). Optional: `09_round_number_digits.png` (fixed) instead of KPI tiles.
- **KPIs:** `×7.4` "per business party (ln gap 2.00 in 15 countries)" · `×2.7` "high-tier vs low-tier bank (47 countries)" · `72%` "of one-digit amounts lead with 1 or 5 (vs 27% under plain rounding)".
- **Footer band:**
  - *How we found it:* "Log gaps between party pairs inside each country; within-account contrasts; rounding shares band by band; comparison against plain rounding of unrounded amounts."
  - *Alternative tested:* "'Some currencies carry bigger payments': rejected (≤ 1.4% within an account; a country-mix illusion). 'Amount follows the route bank': rejected (it follows the customer, D1)."
  - *Interpretation:* "Corporates move working-capital sums; private and wholesale banks carry bigger tickets; people pay round sums like 1,000 or 5,000 while invoices keep cents. **Departs from reality:** exact e and e² steps, a fixed 38.5% rounding rate."
  - *Limits:* "Why one-digit amounts snap to 1 and 5 (a list of nice amounts?) is open. GDP is not used (outside data)."

---

### D6 · Time & calendar (variant A)

- **Title:** `The calendar is hand-typed: 13 weekly quotas in whole units of 50,000 payments, fixed weekday weights and every country on its January clock`
- **Hypothesis line:** We expected: real-world calendars (holidays, daylight saving, local weekends) → We found: round settings typed by hand, applied in each country's January time.

**TIME-1 · Weekly quotas** `High` · `Artificial`
- **When:** every local Monday-to-Sunday week (on the route's first bank's clock).
- **Changes:** volume per week = a whole number of 50,000-payment units: 15, 10, 10, 17, 17, 15, 17, 24, 19, 10, 12, 15, 19 (200 units = 10,000,000).
- **By how much:** every week within 0.3% of its whole unit count (14.98 … 24.02 units). The busiest/quietest ratio is the same in all 35 large countries (2.29–2.51) and for busy accounts (median 2.41).
- **Does not apply:** UTC weeks (as in old chart 03) blur the units (up to 0.87% off); the edge days 30 Apr and 31 Jul are partial.
- **Recipe:** `n_week = units[w] * 50_000`
- **Evidence:** `22_weekly_units_local.png · out/20 (T1) · DEEP_DIVE.md D5`

**TIME-2 · Weekday weights and day-type clocks** `High` · `Realistic rhythm, artificial values`
- **Changes:** weekday shares Mon 18.98 · Tue 17.00 · Wed 17.00 · Thu 18.00 · Fri 19.00 · Sat 3.52 · Sun 6.49 (%), stable across weeks (spread ≤ 0.25 points). Weekday, Saturday and Sunday each have their own hour curve: 07:00 holds 8.06% of weekday payments vs 4.42% on Saturday and 3.64% on Sunday. Weekday peak 16:00–18:00.
- **Also:** consumers pay slightly later (evening 18:00–22:59 holds 27.6% of consumer vs 25.1% of company payments).
- **Recipe:** `day ~ weights[19,17,17,18,19,3.5,6.5]; hour ~ curve[day_type]`
- **Evidence:** `23_weekend_hours.png · 15_consumer_evening.png · out/20 (T2, T2b, T3)`

**TIME-3 · January clocks** `High` · `Artificial`
- **When:** every timestamp.
- **Changes:** local time = the route's first bank's country at its **1 January** UTC offset, with no daylight saving.
- **By how much:** 26 of 26 countries tested match. Australia (+11) and New Zealand (+13) keep summer offsets in May–July; India's +5:30 splits its morning jump across two UTC hours (4.8% then 6.8%); quarter-hours within an hour are flat (UK 07:00 UTC: 12,531 / 12,347 / 12,564 / 12,488).
- **Does not apply:** no national holidays (4 July runs at 0.65 of normal in the US, UK and France alike); no Friday–Saturday weekend in SA, AE, QA (same shares as the UK); no month-end or payday peaks; Swift's own illustrative rule ("companies receive payments between 3 and 5 pm") is not present (all day-parts within 0.6 points).
- **Recipe:** `local = utc + jan1_offset[first_bank.country]`
- **Evidence:** `05_january_clocks.png · DEEP_DIVE.md D4 · HIDDEN_LAYER.md H8`

- **Charts:** primary `22_weekly_units_local.png`; secondary `05_january_clocks.png`; third `23_weekend_hours.png`.
- **KPIs:** `200 × 50,000` "= exactly 10,000,000 payments" · `26 of 26` "countries on their 1 January offset" · `8.1% vs 4.4% / 3.6%` "07:00 share: weekdays vs Saturday / Sunday".
- **Footer band:**
  - *How we found it:* "Counted payments per local week in 50,000 units; read each country's offset from its 07:00 jump and compared it with its 1 January UTC offset."
  - *Alternative tested:* "Holidays: rejected (the 4 July dip appears in every country). Daylight saving: rejected (AU/NZ). Gulf weekends: rejected."
  - *Interpretation:* "Business-day rhythm and a quarter-end swell (19–25 June = 24 units) are realistic. **Departs from reality:** round quotas, clocks frozen at January, identical weekends worldwide."
  - *Limits:* "Why each week has its quota is unknown. UTC offsets are general knowledge (IANA time zone database), cited, not data."

---

### D7 · Parties & accounts (variant A)

- **Title:** `Account numbers decode to one alphabetical customer list: check digits = customer number mod 97 (100% of 111,194 accounts)`
- **Hypothesis line:** We expected: account IDs are random tokens and payee addresses are random → We found: a structured customer census, with arithmetic rules linking accounts, countries and names.

**PTY-1 · Account anatomy and the customer list** `High` · `Artificial`
- **When:** all IBAN-style accounts (1,380,259, all 22 characters; country and bank number match the BIC in 100%).
- **Changes:** structure `_FAKE_ CC kk BBBB NNNNNNNNNNNNNN`: country, 2 check digits, 4-digit bank number, customer number 0–999,999. Customer numbers are handed out in **alphabetical country blocks** with no overlap (AE 16–1,595 · AL 6,997–7,300 · AT 18,164–19,386 · … · DE 286,304–297,023 · … · PK 782,349–813,612); within a country, the first customers go one per bank in bank order (DE: banks 0001, 0002, 0004…).
- **By how much:** check digits = customer number mod 97 in 100% of 111,194 accounts (example: 292,310 mod 97 = 49 → `_FAKE_DE49 0037 …292310`).
- **Does not apply:** non-IBAN countries (US, CN, JP, SG, HK, AU and others) use plain account numbers, all-or-nothing by country. "One customer per bank first" holds as a structure, measured at 62.6–77.9% (not 99.1%).
- **Recipe:** `check = n % 97; iban = cc + f"{check:02d}" + bank + f"{n:014d}"`
- **Evidence:** `anatomy (HTML) · out/20 (T21) · HIDDEN_LAYER.md H1 · VALIDATED_RANKING.md #4`

**PTY-2 · Mirror address and name language** `High` · `Artificial`
- **When:** payees with an IBAN-style account.
- **Changes:** the payee's address country is the country whose block contains **999,999 − customer number**, and the payee's name follows that country's language.
- **By how much:** mirror rule 99.97% of 36,296 testable payees; common Chinese surnames in 73.6% of payees with a CN address (bank not CN) vs 0.8% with only a CN bank (2.4% when neither).
- **Does not apply:** the payee's bank country (address matches the bank country in only 0.6%).
- **Recipe:** `payee.address_country = block_country(999_999 - n)`
- **Evidence:** `out/22 (M5) · TEAM_DOC_CROSSCHECK.md §3`

**PTY-3 · Payees are people with several accounts** `High` · `Realistic in part`
- **Changes:** 1,269,065 receive-only IBAN accounts are 219,319 people (≈ 5.8 accounts each; 26,521 at 8+ banks), with the same customer number, digits, name and type. Two-thirds of payees are home customers of the receiving bank (IBAN payees at a bank in their own block's country: 83.8%).
- **By how much:** repeat payments counted by person 30.4% vs by account 17.7% (5,405,035 payments); a constant **20.2%** of payments every week go to a payee used only once (20.17–20.30% in all 13 weeks).
- **Does not apply:** sender and payee records are unrelated (party-type match 49.6% vs 45.2% by chance); type never changes within a person (100% of 51,975).
- **Recipe:** `payee = person; account = person.account_at(random bank)  # 2/3 home bank`
- **Evidence:** `29_one_off_payees_weekly.png · out/20 (T11–T13) · out/22 (M4) · HIDDEN_LAYER.md H6`

**PTY-4 · Activity concentration** `High` · `Realistic`
- **Changes:** the top 1% of sender accounts send 45.9% of payments; the top 10% send 82.8%. The median business account sends 4 payments, the largest 75,803. Business accounts send 2.1× more per account (geometric mean 6.07 vs 2.86). Sent ≈ received per country (log r = 0.978, 228 countries).
- **Does not apply:** no money chains (D11). An island's volume can be one giant account (two Isle of Man accounts send 70% of the island's payments), so country-level charts need that caveat.
- **Evidence:** `DEEP_DIVE.md D7 · out/20 (T28) · out/22 (M10)`

- **Figures:** primary **account anatomy** (HTML, as on deck slide 13, with the mod-97 check and the mirror arrow `999,999 − n → block → address country`); secondary `29_one_off_payees_weekly.png`.
  - Optional, P2: `11_wealth_chain.png` with the caption "wealth = typical payment size; population = customer-block size (both in-data)".
  - Optional, P2: `10_population_blocks.png`, **only** with a `Calibration only · cited` chip, after the populations are checked against UN WPP 2022.
- **KPIs:** `99.97%` "payee address = block of 999,999 − number (36,296 payees)" · `73.6% vs 0.8%` "Chinese surnames: CN address vs only a CN bank" · `30.4% vs 17.7%` "repeat payments by person vs by account".
- **Footer band:**
  - *How we found it:* "Decoded the identifiers by position; tested each arithmetic rule on every account; found block edges per country."
  - *Alternative tested:* "Payee address is random (0.6% match with the bank): replaced by the mirror rule (99.97%)."
  - *Interpretation:* "Real IBANs use mod-97 check digits (ISO 13616), here simplified to the customer number; people do hold several accounts. **Departs from reality:** 8 banks in 5 countries for one person, and the mirror address rule. All identities are synthetic; examples are masked."
  - *Limits:* "Block sizes resemble real populations; that comparison uses outside data and is calibration only."

---

### D8 · Party details & tokens (variant A)

- **Title:** `TOKENS is the generator's fill-in template: token country = address country in 100% of 532,514 texts, sender address = bank country in 100%`
- **Hypothesis line:** We expected: free text written by people → We found: a template filled per field, with senders' text fixed and payees' text retyped each time.

**TXT-1 · The template** `High` · `Artificial`
- **Changes:** each token is a field type plus its length; the city/post-code token country equals the address country (100% of 532,514 texts); the sender's address country equals the ordering bank's country (100% of 609,526). Party type fixes the name tokens: businesses carry `<business>`/`<company_keyword>` and never `<first_name>`/`<last_name>`; consumers the opposite (86% last name, 57% first name).
- **By how much:** lines break at 35 and 70 characters (the Swift MT line limit).
- **Recipe:** `text = fill(template[party_type], country=address_country); tokens = [(type, len) for field in text]`
- **Evidence:** `out/22 (M6, M6b) · FINDINGS.md R11 · DEEP_DIVE.md D8`

**TXT-2 · Senders typed once, payees retyped** `High` · `Realistic`
- **Changes:** a sender's name line is identical across all its payments for 98.9% of accounts (5+ payments); a payee's text is identical across repeats in only 0.22% (name line 0.75%, 196,926 repeat pairs). 81% of payees with 5+ receipts appear in 6+ spellings ("G MILLER …", "MILLER … UNITED STATES"…). The structured `1/ 2/ 3/` address format is fixed per sender account (14% always, none mixed).
- **Recipe:** `payee_text = respell(identity)  # per payment`
- **Evidence:** `31_text_retyped.png · out/20 (T35, T35b) · DEEP_DIVE.md D8`

**TXT-3 · Bank-code-only text** `High` · `Artificial`
- **Changes:** ≈ 5% of texts carry only a BIC8: fixed per **sender account** (4.98%; 4,489 always vs 145,545 never, 4 mixed) but drawn **per payment** for payees (5.00%; 66,420 mixed).
- **Evidence:** `out/22 (M7) · out/20 (T8b, T8c)`

- **Figures:** primary `31_text_retyped.png`; secondary **token template diagram** (HTML: a masked sample text above its token row, e.g. `<first_name:7> <last_name:6> / <street_number:3> <street_name:15> / <city:16> <post_code:5> <country_code:2>`, with matching underlines).
- **KPIs:** `100%` "token country = address country (532,514 texts)" · `98.9% vs 0.75%` "identical name line: senders vs payees" · `35 / 70` "characters per line".
- **Footer band:**
  - *How we found it:* "Token-by-token comparison with the raw text; per-account consistency counts."
  - *Alternative tested:* "Text tokens reveal fraud: rejected (7 token types and text length within noise for every label)."
  - *Interpretation:* "The sender's bank holds verified customer data, while payee details are typed by the payer each time. That is the real reason name-matching is hard in payments."
  - *Limits:* "The exact template grammar is inferred from tokens, not recovered character by character."
- **Privacy:** never print a full synthetic name + street + city combination; mask as `G•••• MILLER · 281 S•••• JUNCTION`.

---

### D9 · Anomaly types I: fraud (variant A)

- **Title:** `Scams follow recipes: romance = 500 victims × 2–8 payments rising ×1.5 in ~18 min; CEO = business senders with separately drawn amounts`
- **Hypothesis line:** We expected: scams are simply "large" or "unusual" payments → We found: each scam type is written by its own recipe, at its own level (customer or payment).

**ANO-1 · Romance recipe** `High` · `Realistic idea, artificial parameters`
- **When:** 2,476 rows = 500 victim → scammer sequences (73% C→C, 27% C→B).
- **Changes:** lengths 2–8 payments, equally likely (61–95 per length vs 71 expected). Each payment aims at a fixed rising line of ×1.5 per step (successive log-steps correlate −0.494; an anchored line predicts −0.5, compounding predicts 0). Median gap 215 s; the whole sequence spans a median ≈ 18 min (3–40 min). The first payment is ≈ 14× smaller than a normal C→C payment.
- **By how much:** romance rows are never rounded (2.2% whole vs 38.6%), never start- or end-swapped, and copy one route and one duration across the sequence (100% of 500). They are written as 500 consecutive blocks in the first 23.7% of the file.
- **Does not apply:** victims are picked per customer, not per payment: 68% never make another payment (344 of 500), and all 42 inactive victims with an IBAN are real customers in their own block.
- **Recipe:** `for v in 500 victims: L = randint(2, 8); a0 = small; for k in range(L): emit(a0 * 1.5**k * noise, same route, same duration)`
- **Evidence:** `06_romance_growth.png · 25_romance_lengths.png · 18_romance_unrounded.png · out/20 (T4, T4b) · out/22 (M11) · out/28 (I4, I5)`

**ANO-2 · CEO scam** `High` · `Partial` (big-ticket cluster) · `Realistic`
- **When:** 945 rows, business senders only (B→C 72%).
- **Changes:** the payee is new to the sender in 99.8%; 98.7% cross-border. The amount is drawn separately from the company's usual level (correlation 0.03 vs 0.42 for normal payments; spread 3.67 vs 2.46 in log units); median $26,650.
- **By how much:** a second size group: 95 of 945 (10%) between $3M and $11M, a tight bump centred at $5.66M (spread 0.34 log units) vs 0.36% of normal business payments in the same window. It leans to senders in the five largest economies (57% vs 39%).
- **Does not apply:** the cluster is **not one fixed amount** in any currency (only a handful are round, such as 5,000,000 EUR); the old "3× / 1,000× the usual" reading is rejected.
- **Recipe:** `if B sender: amount = draw_ceo(); with p=0.10: amount ~ lognormal(ln 5.66M, 0.34)`
- **Evidence:** `26_ceo_amounts.png · out/22 (M3, M3b, M3c) · V4_FINDINGS.md V8 · TEAM_DOC_CROSSCHECK.md C2`

**ANO-3 · Account replacement** `High` · `Realistic`
- **When:** 649 rows (B→C 57%).
- **Changes:** a normal invoice amount (1.1× the sender's median) paid to a payee account **never seen before** for that sender (0%); the swapped account is less often IBAN-style (40% vs 54%).
- **Recipe:** `amount = usual_invoice(sender); payee_account = mule_account()`
- **Evidence:** `FINDINGS.md §2G · VALIDATED_RANKING.md (Anomalies)`

**ANO-4 · One shared mule pool** `High` (shared) · `Partial` (size)
- **Changes:** 1,068 receiving accounts are seen across scam types; 352 (33%) are used by 2–3 scam types and receive 70–87% scam money. Chao1 estimates the full pool at ≈ 1,700–1,800.
- **By how much:** mules are placed by country, not wealth: scams per 10,000 people are flat across wealth thirds (88 / 108 / 97). Over-represented receiving countries per 1,000 sender accounts include NP 16.5×, EG 12.7×, ID 5.7×, PK 5.1×.
- **Evidence:** `out/21 (T26, T26b) · out/20 (T25) · out/18 (wealth thirds)`

- **Charts:** primary `06_romance_growth.png`; secondary `26_ceo_amounts.png`; third `18_romance_unrounded.png`.
- **KPIs:** `500 / 2,476` "romance sequences / rows" · `68%` "of romance victims never pay otherwise (vs 1–3% for other labels)" · `10% vs 0.36%` "CEO vs normal business payments in $3M–$11M".
- **Footer band:**
  - *How we found it:* "Sequence reconstruction by pair; step ratios; anchored-vs-compounding test (step correlation); sender-activity comparison against a payment-weighted baseline."
  - *Alternative tested:* "Romance amounts compound (each step × noisy factor): rejected (correlation −0.494 ≈ −0.5 anchored, not 0). CEO amounts scale with the company: rejected (correlation 0.03)."
  - *Interpretation:* "Romance fraud escalates once trust is built; business email compromise has a 'big-ticket' tier; mule accounts are reused across schemes. **Departs from reality:** an 18-minute 'relationship' and victims with no other activity."
  - *Limits:* "Why 10% of CEO scams fall in the $3M–$11M cluster is unexplained; the mule pool size is an estimate."

---

### D10 · Anomaly types II: operational errors (variant A)

- **Title:** `Two rules catch duplicates and romance scams with ≥ 96% precision and ≥ 99.7% recall; fat fingers and recalls are invisible in the row`
- **Hypothesis line:** We expected: every anomaly type leaves a signature in the row → We found: copies are detectable, while fat fingers hide in normal variation and recalls are random labels.

**ERR-1 · Duplicates** `High` · `Realistic`
- **When:** 679 rows = 185 groups of 2, 3, 4 or 5 copies (37 / 43 / 49 / 56 groups).
- **Changes:** identical accounts, amount, route and duration; only the timestamp differs, by 1 s to 1.96 h (median group span 50 / 53 / 71 / 79 min for 2 / 3 / 4 / 5 copies; maximum 117 min). **Every copy is labelled, including the original.** Each group is written as adjacent rows.
- **Does not apply:** normal exact twins are far apart (median 21 days). The 8 unlabelled rows with the full fingerprint are coincidences from 3 giant accounts, not adjacent rows.
- **Recipe:** `copies = randint(2, 5); emit(payment) at t + U(0, 2 h) for each copy, adjacent rows`
- **Evidence:** `27_duplicate_windows.png · out/21 (T27) · FINDINGS.md §2G`

**ERR-2 · Fat finger** `Partial` · `Realistic`
- **When:** 1,940 rows, any party type.
- **Changes:** the amount moves by powers of ten relative to the sender's usual level: ≈ 3 in 4 up, 1 in 4 down, almost none unchanged (consistent with ×10^k, k ∈ {−2, 1, 2, 3, 4}, about 20% each). The payment is changed **in place**: no correct-amount twin within 5 rows (0 of 7,006 anomaly rows).
- **Does not apply:** size alone cannot find them, because 196,293 normal payments are more than 100× off their sender's usual amount.
- **Recipe:** `amount *= 10 ** choice([-2, 1, 2, 3, 4])  # est.`
- **Evidence:** `08_fat_finger_shift.png · V4_FINDINGS.md V7 · out/27b`

**ERR-3 · Customer recall (undocumented label)** `High` (negative) · `Artificial`
- **When:** 317 rows; the label is not in the case-study taxonomy.
- **Changes:** none found in 14 tests. The rate is flat at 3.2–3.5 per 100k across sender type, route type and busy vs quiet weeks. Payee seen once 18.3% vs 20.2%; money sent back later 3.5% vs 3.0%; same-amount return 0%.
- **Recipe:** `label 'CUSTOMER_RECALL' on a random 0.003% of payments`
- **Evidence:** `out/21 (T29) · HIDDEN_LAYER.md H7`

**ERR-4 · Rules as detectors** `High`
- **Changes:** if-then rules built only from the recipes, scored against Swift's labels on all 10M rows.

| Detector | Flagged | Recall | Precision |
|---|---|---|---|
| Duplicate: same sender, payee and amount within 2 h, identical route and duration | 707 | 100% | 96.0% |
| Romance: same pair within 1 h, different amount, identical route and duration, pair ≤ 8 payments | 2,568 | 99.7% | 96.1% |
| Fat finger: amount 1,000× from the sender's usual | 6,150 | 27.8% | 8.8% |
| Customer recall | (none found) | — | — |

- **Ablations:** dropping the route-and-duration condition cuts duplicate precision to 74%; dropping "≤ 8 payments" cuts romance precision to 64%.
- **Evidence:** `14_detector_scorecard.png · out/15, out/16 · HIDDEN_LAYER.md H7`

- **Charts:** primary `14_detector_scorecard.png`; secondary `27_duplicate_windows.png`; third `08_fat_finger_shift.png`.
- **KPIs:** `100% / 96.0%` "duplicates: recall / precision" · `27.8% / 8.8%` "fat finger: the best size rule fails" · `3.2–3.5` "recalls per 100k, flat in every segment".
- **Footer band:**
  - *How we found it:* "Fingerprints from group structure (copies, timing, file adjacency); detectors scored against labels; ablations to show which condition matters."
  - *Alternative tested:* "Fat fingers keep a correct twin nearby: rejected (0 of 7,006). Recalls follow errors or scams: rejected (no link)."
  - *Interpretation:* "Duplicates come from back-office race conditions or two people paying one invoice; fat fingers are decimal or comma slips. A bank can catch duplicates and romance from the message alone; fat fingers need customer history and limits; recalls need information outside the payment."
  - *Limits:* "The exact fat-finger factor per payment and the trigger for recalls are unknowable from the data."

---

### D11 · Cause vs correlation & rejected hypotheses (variant B)

- **Title:** `"Scams are 17× slower" is an illusion: on the same banks the gap disappears; plus 12 more hypotheses we tested and rejected`
- **Hypothesis line:** We expected: fraud payments are processed more slowly (held for review) → We found: scam money lands at small, slow banks, and the scam label itself adds nothing.

**ANO-5 · The scam-speed illusion** `High`
- **Raw:** median duration CEO 741 s, account replacement 571 s, romance 1,148 s vs 56 s for all normal payments (10–20×). From the same sending bank: CEO 740 s vs 43 s (17×), account replacement 571 vs 42 s.
- **Like with like:** with the same receiving country and route length, CEO 741 vs 674 s and account replacement 571 vs 709 s, with equal slow shares (61.3% vs 61.4%; 59.5% vs 60.8%). Romance (1,148 vs 415 s) closes once routes are matched bank for bank. On routes with no slow bank, romance takes 20 s vs 30 s normal.
- **The causal chain:** scam money lands outside the top 10% of banks (43% vs 8%) → small banks are slow (54% vs 11%) → the route includes a slow bank (romance 71% vs 36%) → long duration.
- **Prediction check:** if no relationship exists between the banks, the cover method should be rare. Observed: scams are Covered in 0.84% of non-direct payments vs 11.3%; 76.6% of scam multi-bank payments use pairs normal traffic never uses. ✓
- **Not fully explained (`Open`):** even on shared pairs, scams are Covered 2.5% vs 23.9%, so scam routes also follow a recipe of their own.
- **Evidence:** `30_scam_speed_controls.png · 07_scam_small_slow_banks.png · out/05 · out/06 · out/20 (T24) · DEEP_DIVE.md D2`

**NEG · Tested and rejected** `High` (negative results)

| Hypothesis | Test | Result |
|---|---|---|
| Money moves in chains (a receiver forwards it) | Similar (±5%) outgoing payment within 24 h after vs before a receipt | 14.24% vs 14.19%: no forwarding |
| Standing orders / salaries | Repeat gaps at 7/14/30 days; equal amounts | No peaks; 0.0–0.1% repeats |
| National holidays | 4 July volume by country | 0.65 in US, UK, FR alike |
| Gulf Friday–Saturday weekend | SA, AE, QA weekday shares | Same as UK (Sat 3.8%, Sun 6.4%) |
| Nesting through a big same-zone bank | First middle bank in the sender's zone | 14.16% vs 14.19% chance |
| "…" hides a bank | Duration / conversions / amount with vs without | Identical: hides nothing |
| Duration depends on hour, weekday, FX | Slow share by each | Flat 28–30% |
| Text tokens reveal fraud | 7 token types, text length, by label | Within noise |
| Fraud happens at night / weekends | Business-hours share by label | 0.53–0.57 vs 0.56 |
| Scam rate is a wealth effect | Scams per 10,000 people by wealth third (in-data) | 88 / 108 / 97: flat |
| A cover payment is two rows | Same-amount twin within a day for Covered rows | 101 of 415,962: one row |
| File order hides more structure | Neighbouring rows sharing a sender; position vs time and amount | 0.048% vs 0.023%, all from romance/duplicate blocks; correlations −0.002, −0.0004 |

- **Charts:** left `30_scam_speed_controls.png`; right `28_scam_rate_per_head.png` (two small multiples: per 100,000 payments received 309 → 62 → 12, *"the tempting reading"*, vs per 10,000 people 88 → 108 → 97, *"the truth: flat"*). Old chart `12_scam_by_wealth.png` is **not** used.
- **Footer band:**
  - *How we found it:* "Matched comparisons (same sending bank → same receiving country and route length → same banks); negative controls with before/after windows and chance baselines."
  - *Alternative tested:* "AML review holds slow scams down: rejected (scams on fast routes are as fast as normal)."
  - *Interpretation:* "Mule accounts sit at small banks without correspondent relationships, so the money travels as plain serial transfers through slower, manually checked banks."
  - *Limits:* "The scam-specific Covered avoidance on shared pairs is unexplained."

---

### D12 · Data preparation, method & responsible use (variant C)

- **Title:** `13 data issues, each with a decision and what it changes; 9 simple methods, each chosen because it recovers a random draw exactly`

**Issues log** (rubric 3.1; columns *Issue · Found · Decision · Why · What it changes*):

| # | Issue | Found | Decision | Why | What it changes |
|---|---|---|---|---|---|
| 1 | `DISCLAIMER` column | Filled only in row 1 | Dropped | Legal text, not data | Nothing |
| 2 | Line breaks inside quoted `*_DETAILS` / `*_TOKENS` | Multi-line fields | Quote-aware reader (DuckDB); 10,000,000 rows verified | Naive readers split rows | Every count depends on it |
| 3 | File too big for Excel | 1,048,576-row limit | Excel never used on the full file | Silent truncation | Would drop ≈ 90% of rows |
| 4 | Missing values | None, except `ANOMALY_TYPE` | Empty = normal (9,992,994 rows, 99.93%) | Labels mark exceptions | Defines every baseline |
| 5 | Undocumented label `CUSTOMER_RECALL` | 317 rows | Kept as a 6th class | Reported, not hidden | A documented negative result |
| 6 | Exact duplicate rows (normal) | 1 | Kept | Negligible | None |
| 7 | Partial edge days | 30 Apr, 31 Jul (122 payments in 31 Jul's week) | Excluded from weekly and daily-rate checks | Too few payments | Prevents a false −7.7% EUR step |
| 8 | Bank country | Characters 5–6 of BIC8 | Derived for all banks | Standard BIC layout | Enables all country analysis |
| 9 | 5% route endpoints ≠ named banks | 4.985% / 4.995% | Kept and modelled (GEN-1) | Systematic, not noise | Reveals the order of steps; currency and clock measured from the route's first bank (93.4%, not 89.5%) |
| 10 | One payee, many account strings | 219,319 people behind 1.27M accounts | Link payees by customer number | Accounts ≠ people | Repeat payments 30.4% vs 17.7%; graph density |
| 11 | Anomalies stamped per payment | Busy senders over-represented | Payment-weighted baselines | Like-for-like comparison | Avoids a false "anomalies hit big companies" |
| 12 | 4.95 GB CSV | Slow to query | 1.26 GB Parquet in `data/` (git-ignored) | Speed; data never shared | None (lossless) |
| 13 | Early checks on samples | e.g. 276,763 paths for conversions | All validated claims re-run on the full 10M | Sampling noise | Published numbers are full-data |

**Method ladder** (rubric 3.3; columns *Question type · Method · Why it fits*):

| Question type | Method | Why it is the simplest that works |
|---|---|---|
| Fixed probabilities (route coin, masks, swaps, rounding) | Exact counts on all 10M rows | At 10M rows, SE ≈ 0.015 points; counts recover the setting |
| Additive mechanism (duration) | Estimate on simple cases, predict complex ones | Out-of-sample success is a direct test of additivity |
| Two rival structures (route constants) | Likelihood on the full shape distribution | One number decides, with no extra machinery |
| Shape of a distribution (delays) | Kolmogorov–Smirnov distance vs candidates | Standard and transparent |
| Confounders (scam speed, wealth) | Matched and stratified comparisons | Separates cause from correlation without a model |
| Hidden settings (FX rate, clocks, quotas) | Read off sharp features, validate by back-substitution | Exact recovery, checkable by hand |
| Identifiers and text | Decode by position; test the rule on every record | Deterministic rules call for 100% checks |
| Anomaly recipes | If-then detectors scored vs labels | Validates the recipe; shows practical value |
| "Nothing happens" claims | Negative controls (before/after, chance baselines) | Shows absence with evidence |

**Responsible data use** (rubric 3.4):
- Only Swift's dataset is evidence. Outside facts (time-zone offsets, populations, standards) interpret results and are cited, with a `Calibration only` chip.
- **Representativeness:** Swift randomised country sizes, economies, geography and name origins, so country-level patterns are reported as generator settings.
- **Bias acted on:** payment-weighted baselines; payees linked by person; edge days excluded.
- **Privacy:** synthetic identities, still masked in examples.
- **Tools disclosed:** Python 3, DuckDB, matplotlib, pytz; generative AI for code drafting and wording *(name the exact tools used)*; no pre-existing analysis code from outside the team.

**Reproduce:** `python analysis/00_convert.py <csv>` → `data/payments.parquet`; then scripts 01–30 write `analysis/out/*.txt`; `31_charts_v5.py` draws the charts (no data needed). Validation: scripts 20–22 (all member claims), 23 (route models), 29 (delay law).

---

### D13 · Coverage, confidence & claim index (variant C)

- **Title:** `All 20 fields are covered by at least one rule; 15 headline claims are traceable; 9 rules are estimated and 5 behaviours remain open`
- **Left (5 cols): coverage matrix.** The 20 fields × feature pages from section 3.2, drawn as a dot grid (filled dot = a rule covers it; ring = mentioned). Rows sorted by dataset order.
- **Middle (4 cols): confidence ladder** (every rule ID with its chip):
  - `High`: GEN-1, GEN-2, RTE-1, RTE-2, RTE-3 (pair), RTE-4, DUR-1, FX-1, FX-2, FX-3, FX-4, VAL-1, VAL-2 (shares), VAL-3, TIME-1, TIME-2, TIME-3, PTY-1, PTY-2, PTY-3, PTY-4, TXT-1, TXT-2, TXT-3, ANO-1, ANO-2, ANO-3, ANO-5, ERR-1, ERR-3, ERR-4, NEG
  - `Partial` (mechanism confirmed, size estimated): DUR-2 (delay law) · RTE-3 (which pairs) · VAL-2 (1/5 snap) · ANO-2 (CEO cluster) · ANO-4 (pool size ≈ 1,700–1,800) · ERR-2 (fat-finger factor) · fast-bank delay 7 s (not 2 s) · route-bank currency uplift 7.3–8.1× (not 8.5–9×) · businesses send 2.1× per account pooled (3.6× in the median country)
  - `Open`: what triggers a customer recall · why each week has its quota · how the 5% substitute bank is chosen · why scams avoid Covered even on shared pairs · the fat-finger digit pattern (40.6% whole vs 23–25% in both simulated orders, `out/28` O1–O2; flagged, not yet interpreted)
- **Right (3 cols): claim index** (rubric 3.2):

| Claim (rank) | Page | Chart | Calculation | n |
|---|---|---|---|---|
| 1 Duration sum | D3 | 01, 02 | out/11, out/22 M1–M2 | 706,334 routes |
| 2 Order of steps | D1 | 13 | out/13 (H3) | 498,399 |
| 3 Scam-speed illusion | D11 | 30, 07 | out/05, 06, 20 T24 | 4,070 scam rows |
| 4 Account identities | D7 | anatomy | out/20 T21, 22 M5 | 111,194 / 36,296 |
| 5 Hidden FX rate | D4 | 04 | out/21 T15–T16, 22 M8 | 90 days × 3 ccy |
| 6 Calendar | D6 | 22, 05 | out/20 T1–T3 | 10,000,000 |
| 7 Amount formula | D5 | 24 | out/20 T19, out/03 | 10,000,000 |
| 8 Route constants | D2 | 16 | out/23 | 783 shapes |
| 9 Romance recipe | D9 | 06, 25 | out/20 T4, 22 M11 | 500 / 2,476 |
| 10 Negative results | D11 | 28 | out/19, DEEP_DIVE D10 | 10,000,000 |
| 11 Token template | D8 | 31 | out/22 M6 | 532,514 / 609,526 |
| 12 Conversions = borders | D4 | (none) | FINDINGS R5 | 9.2M paths |
| 13 Payees = people | D7 | 29 | out/20 T12, 22 M4 | 5,405,035 |
| 14 Detectors | D10 | 14 | out/15, out/16 | 10,000,000 |
| 15 Bank behaviour | D2 | 20 | out/22 M9–M9b, 26 | 322,631 pairs |

---

## 6. Chart catalogue

### 6.1 Existing PNGs

Status, defects and fixes are in `PITCH_DECK_SPEC.md` §9.1. Dashboard placement:

| Chart | Page | Role |
|---|---|---|
| 01 delay prediction | D3 | Primary |
| 02 delay steps | D3 | Secondary |
| 03 weekly levels (UTC) | (none) | Superseded by 22 |
| 04 hidden FX rate (fixed) | D4 | Primary |
| 05 January clocks | D6 | Secondary |
| 06 romance growth | D9 | Primary |
| 07 scam small/slow banks | D11 | Chain numbers (optional small) |
| 08 fat-finger shift | D10 | Third |
| 09 round digits (fixed) | D5 | Optional |
| 10 population blocks | D7 | Optional, calibration only |
| 11 wealth chain | D7 | Optional, in-data proxies captioned |
| 12 scam by wealth | (none) | Replaced by 28 |
| 13 who decides | D1 | Primary |
| 14 detector scorecard | D10 | Primary |
| 15 consumer evening | D6 | Optional (or KPI) |
| 16 route model (dot plot, fixed) | D2 | Primary |
| 17 rounding digits (fixed) | D5 | Secondary |
| 18 romance unrounded | D9 | Third |
| 19 slow-bank gamma | D3 | Third |
| 20 covered by partner rank | D2 | Third |
| 21 injection level | D1 | Secondary |

### 6.2 New PNGs from `analysis/31_charts_v5.py`

Same house style as `12_charts.py` (`fig()`/`save()` helpers, 8.4 × 4.7 in at 170 dpi, Segoe UI, `#fcfcfb` surface). Colour by role: `BLUE` = finding, `ORANGE` = anomaly / rejected, `GRAY` = baseline.

Mark specs (dataviz):
- Bars ≤ 24 px thick at the 1428 px export (≈ `width=0.45` for ≤ 8 bars), starting at zero.
- Lines 2 px; markers ≥ 8 px with a 2 px surface ring.
- Gridlines are solid hairlines (`LINE`); never dashed, except the deliberate "model" reference lines named in a legend.
- Selective direct labels.

| File | Page | Form | Data (source) | Title / subtitle |
|---|---|---|---|---|
| `16_route_model_test.png` (fix) | D2 | Dot plot on an SE axis (−6 … +1), gray ±2 SE band | Observed 0; 1/e −1.85; 40% −5.17; SE 1,549; counts 6,008,014 / 6,005,145 / 6,000,000 (`out/23`) | "With round constants, 1/e lands within 2 SE of the observed Direct count; 40% misses by 5.2 SE" / "Direct payments out of 10,000,000; SE = 1,549 payments" |
| `04_hidden_fx_rate.png` (fix) | D4 | Line, ends 30 Jul | `chart_data.json` `fx[:-1]` | Unchanged title; subtitle adds "31 Jul (partial day) excluded" |
| `09_round_number_digits.png` (fix) | D5 | Columns | Unchanged (`12_charts.py` hard-coded) | Subtitle with escaped `\$` |
| `17_rounding_digits.png` (fix) | D5 | Grouped columns | Unchanged (`30_charts_v4.py` hard-coded) | Subtitle shortened (≤ 100 chars) |
| `22_weekly_units_local.png` | D6 | Columns in 50,000-units, hairline at every unit, labels on caps | 14.98, 9.992, 10.01, 17, 17.01, 14.99, 17.03, 24.02, 19, 9.971, 11.99, 15.01, 19 (`out/20` T1) | "Each week gets a whole number of 50,000-payment units: 13 quotas, all within 0.3%" / "Payments per local Monday–Sunday week, in units of 50,000" |
| `23_weekend_hours.png` | D6 | 3 step-lines (weekday `BLUE`, Saturday `ORANGE`, Sunday aqua `#1baf7a`), legend + end labels | 24 × 3 values (`out/20` T3) | "Weekends run on their own clock: no 07:00 jump on Saturday or Sunday" / "Share of the day's payments by local hour (January clock)" |
| `24_amount_staircase.png` | D5 | Dots on a log₁₀ axis joined by 2 px steps; ratio labels ×6.7, ×7.3 | C→C 463, B→C 3,119, C→B 3,229, B→B 22,890 (`FINDINGS.md` R8) | "Each business party multiplies the typical amount by about e² (7.4×): $463 → $3,119 → $22,890" / "Median USD amount by party pair; within-country ln gap 2.00 (15 countries)" |
| `25_romance_lengths.png` | D9 | Columns (2–8) + gray baseline line at 71.4 | 61, 95, 64, 71, 74, 66, 69 (`out/22` M11) | "Romance sequences are 2–8 payments long with equal odds" / "Number of victim→scammer pairs by sequence length; line = 500 / 7 expected" |
| `26_ceo_amounts.png` | D9 | Columns by quarter-decade from $100k; $3M–$11M window shaded | 34, 38, 27, 23, 16, 16, 31, 58, 26, 15, 6, 0, 1 for bands 5.00 … 8.00 (`out/22` M3) | "10% of CEO scams fall in a tight $3M–$11M cluster (median $5.66M)" / "CEO scam amounts ≥ $100k by log₁₀ band; normal business payments in the window: 0.36%" |
| `27_duplicate_windows.png` | D10 | Dot (median span) + tick (max span) per group size; vertical line at 120 min | 2: 50/116 · 3: 53/101 · 4: 71/117 · 5: 79/117 min; groups 37/43/49/56 (`out/21` T27) | "Every duplicate group fits inside 2 hours: 2–5 copies, longest span 117 min" / "Median and maximum time span of each group, by number of copies" |
| `28_scam_rate_per_head.png` | D11 | Two small multiples (no dual axis): left "per 100,000 payments received" `GRAY`; right "per 10,000 people" `BLUE` | Thirds 1–3: 308.8 / 62.1 / 12.4 and 88.2 / 108.0 / 96.9 (`out/18`) | "Per person, scam exposure is flat across wealth (88 / 108 / 97 per 10,000); poor countries just receive fewer payments" / "61 IBAN countries by wealth third (wealth = typical B→C amount, in-data)" |
| `29_one_off_payees_weekly.png` | D7 | Line with dots, y-axis 0–25% (full range shows flatness honestly) | 20.24, 20.21, 20.21, 20.17, 20.21, 20.24, 20.22, 20.28, 20.30, 20.25, 20.23, 20.17, 20.24 (`out/22` M4; edge weeks dropped) | "A constant 20.2% of payments each week go to a payee used only once" / "Share of the week's payments whose payee account appears once in the whole file" |
| `30_scam_speed_controls.png` | D11 (+ deck 15) | Dumbbell rows on a log₁₀ seconds axis; scam `ORANGE`, normal `GRAY`; rows grouped by comparison | See `PITCH_DECK_SPEC.md` §9.2 (`out/05`, `out/06`) | "Compare like with like and the scam 'slowness' disappears: CEO 17× → 1.1×, account replacement 14× → 0.8×" |
| `31_text_retyped.png` | D8 | Two horizontal bars, labelled | Senders 98.9% vs payees 0.75% identical name line (`out/20` T35, T35b) | "Senders type their details once; payees are retyped every time" / "Share of accounts whose name line is identical across repeat payments" |
| `32_gap_by_links.png` | D2 | Observed dots (`BLUE`) on a model line 1 − 0.95^links (`INK`, 2 px) | links 1, 2, 3, 4, 7 → observed 4.99, 9.74, 14.2, 18.5, 30.9 vs model 5.00, 9.75, 14.26, 18.55, 30.17 (`FINDINGS.md` R3) | "Each link is masked independently with 5%: the share of routes with '…' follows 1 − 0.95^links" / "Routes containing '…', by number of links" |
| `33_middle_bank_size.png` (optional) | D2 | Columns by size octile + parity line at 1.0 | 0.68, 0.61, 0.62, 0.59, 0.56, 0.58, 0.56, 1.07 (`out/20` T7) | "Middle banks are drawn by size, with an extra pull to the biggest" |

After running: open every PNG and check for label collisions, clipped subtitles, and that bars start at zero (dataviz step 7, rubric 4.3).

### 6.3 HTML figures

| Figure | Page | Spec |
|---|---|---|
| Tall segmented bar (claims tally) | D0 | `PITCH_DECK_SPEC.md` §6.5; parts in confidence colours |
| Tall segmented bar (currency split) | D4 | 93.4 / 3.8 / 2.8 in `--finding` / `--contrast` / `--baseline`; labels inside the first part, the other two in the legend |
| Account anatomy | D7 | Same as deck slide 13 |
| Token template | D8 | Masked sample text above a row of token pills joined by hairline underlines |
| Recipe panel | D1 | `<pre>` in `--font-mono` 17 px, `--plane` background, rule-ID comments in `--ink-2` |
| Coverage matrix | D13 | 20 rows × 10 page columns; 10 px dots in `--finding`; rings for "mentioned" |

---

## 7. Visual design

### 7.1 Tokens

`shared/tokens.css` is unchanged (`PITCH_DECK_SPEC.md` §6.2). Dashboard additions:

```css
:root {
  --sheet-shadow: 0 1px 2px rgba(11,11,11,.06), 0 12px 32px rgba(11,11,11,.08); /* screen only */
  --sidebar-material: rgba(244, 244, 241, 0.80);   /* heavier: structural layer */
  --topbar-material:  rgba(252, 252, 251, 0.70);   /* lighter: interactive layer */
  --sidebar-w: 264px;
  --topbar-h: 56px;
}
```

### 7.2 Typography

Same scale as the deck, denser:
- Page title 44/1.10 (−0.02em).
- Card heading 24/1.25.
- Body 19/1.42.
- Table 17/1.35 with `tabular-nums`.
- Evidence lines 15/1.35, in `--ink-2` only.

Minimum information-bearing size is **17 px** (≈ 12 px when fitted to a 1366 px laptop).

### 7.3 Chart and figure rules (rubric 4.3 + dataviz)

- One point per chart, a takeaway title, ≤ 3 charts per page.
- **Bars start at zero.** Dot and line charts may use a fitted range with labelled axes.
- Never a dual axis; two measures → two small multiples (chart 28).
- Colour follows the role on every page: blue = finding, orange = anomaly or rejected model, gray = baseline / normal. A filter never repaints.
- Text never wears a series colour; status colours appear only as chip dots and icons, always with a label.
- Every chart has an evidence line; every KPI has a comparison and an n.

### 7.4 apple-design principles applied to the dashboard

| Principle | Decision |
|---|---|
| Purpose | The PDF is the product: the screen view is the PDF pages (WYSIWYG), plus a navigation layer |
| Wayfinding | Translucent sidebar listing D0–D13 with confidence dots (where am I / where can I go); the top bar shows the current page title; every page footer links to the previous and next page |
| Simplicity | Same anatomy on every page: rules left, evidence right, footer band below |
| Familiarity | Native scrolling (never hijacked); standard chart forms; links look like links |
| Agency | The filter **dims** non-matching rule cards and never hides them, so layout and context stay; Esc closes any overlay |
| Materials | Sidebar = heavier material (structure); top bar = lighter (interactive). No translucent surface stacked on another. A scroll-edge fade under the top bar replaces a hard divider |
| Craft | Page surface = chart surface; sheets on a `--plane` background with a soft shadow read as paper; an 8-pt grid |
| Responsibility | Confidence and interpretation are always visible; outside facts are labelled |

---

## 8. Interaction & motion (live view only; never needed to read a page)

| Element | Behaviour | apple-design |
|---|---|---|
| **Sidebar nav** | Click → `scrollIntoView({behavior: "smooth", block: "start"})`, native and interruptible by the user's own scroll. Active item from `IntersectionObserver` (scroll-spy). The highlight pill moves between items with a critically damped spring (ratio 1.0, response 0.3 s) via FLIP (P2) | Wayfinding; interruptible |
| **Top bar** | Sticky, translucent (`--topbar-material` + `backdrop-filter: blur(20px) saturate(180%)`). Left: current page title. Right: confidence filter chips (`All · High · Partial · Open`), "Open the deck", "Print / PDF". It is the one filter row and it scopes the whole document (dataviz) | Materials; one filter row |
| **Confidence filter** | Responds on pointerdown. Non-matching rule cards → `opacity: .35`; matching cards get a 2 px `--finding` ring. Transition 160 ms opacity only; layout never moves | Response; Agency |
| **Rule ↔ evidence link** | Hovering or focusing a rule card highlights the charts it cites (`data-evidence` ids) with a 1 px ring, continuously while hovering | Continuous feedback; mapping |
| **Chart lightbox** | Click or Enter on a chart → FLIP from the chart's own rect to 90 vw × 86 vh, with x, y and scale on three independent springs (`shared/motion.js`, ratio 1.0, response 0.32). The scrim dims behind (modal: "dim to focus"). Close via Esc, click or scrim, returning to the source rect; a click mid-flight reverses from the current value | Spatial consistency; interruptibility |
| **Keyboard** | `J`/`↓` next page · `K`/`↑` previous · `Home`/`End` · `Esc` closes lightbox · `/` focuses the filter | Agency |
| **Deep links** | `#D3` scrolls to the page on load; each page has a "copy link" button (screen only) | Familiarity |
| **Press feedback** | All buttons and chips: `:active { transform: scale(.97) }` 100 ms ease-out | Response |
| **Reduced motion** | Smooth scroll → instant; lightbox → 180 ms fade; no pill motion | §14 |
| **Reduced transparency** | Sidebar and top bar solid `--surface` / `--plane` with a hairline | §12, §14 |
| **Increased contrast** | Stronger ink-2, borders, hairlines (tokens) | §14 |

---

## 9. Engineering

### 9.1 Files

```
dashboard/
  index.html       # shell: sidebar, top bar, 14 <section class="page" id="D0…D13"> with static layout
  dashboard.css    # page grid, variants A/B/C, sidebar/top bar, print rules
  dashboard.js     # scaling, scroll-spy, filter, lightbox, keyboard, deep links, rule rendering
  rules.js         # window.DD.rules = [...] : the rule register as data (section 5)
shared/            # tokens.css, components.css, motion.js, assets/ (see PITCH_DECK_SPEC.md)
analysis/charts/   # PNG evidence, referenced as ../analysis/charts/…
```

Use classic scripts with `defer` in this order: `../shared/motion.js`, `rules.js`, `dashboard.js`. That way the dashboard works from `file://` and in headless print.

### 9.2 `rules.js` schema (single source for cards, the D13 ladder and the filter)

```js
window.DD = window.DD || {};
DD.rules = [
  {
    id: "DUR-1", page: "D3", rank: 1, score: 19,
    name: "Duration is a sum of fixed bank delays",
    confidence: "high",                 // high | partial | open | rejected
    realism: "mixed",                   // realistic | artificial | mixed
    when: "Every payment.",
    changes: "TOTAL_DURATION = Σ fixed delay of each visible bank + U(0, 10 min) on a Covered-type link + one noise term (≈ Gamma(2, 5 s)).",
    size: "Median error 0.1–2.1% on 3–5-bank routes; 91% of 706,334 unseen routes within 10%.",
    notWhen: "Hour, weekday, conversions and '…' add nothing; the anomaly label adds nothing (D11).",
    recipe: "dur = sum(delay[b] for b in visible) + (cover_extra[pair] if covered) + gamma(2, 5)",
    evidence: [{ chart: "01_delay_prediction.png", calc: "out/11, out/22 M1–M2", n: "706,334 routes" }],
    fields: ["TOTAL_DURATION", "BIC8_PATH"]
  }
  // … every rule in section 5
];
```

- Render cards with `textContent` / `createElement`, never by concatenating `innerHTML` (dataviz security rule). Recipe lines go in `<code>`.
- The D13 confidence ladder and coverage dots are generated from `confidence` and `fields`, so they cannot drift from the cards.

### 9.3 Screen layout and scaling

- `body` = sidebar (fixed, `--sidebar-w`) + main column. The main column holds the sticky top bar, then the stack of page sheets.
- Each sheet is a 1920 × 1440 `.page` inside a wrapper sized `calc(1920px * var(--s))` × `calc(1080px * var(--s))`. The inner page uses `transform: scale(var(--s)); transform-origin: 0 0`.
- `--s = min(1, (mainWidth − 2 × 32) / 1920)`, updated on resize. Sheets sit on `--plane` with `--sheet-shadow` and a 32 px gap.
- Below 900 px viewport width, the sidebar collapses to a top menu button (the sheets still scale). The PDF remains the canonical view.

### 9.4 Print CSS

```css
@page { size: 1920px 1440px; margin: 0; }
@media print {
  .sidebar, .topbar, .lightbox, .screen-only { display: none !important; }
  body { display: block; background: var(--surface); }
  .page-wrap { width: auto !important; height: auto !important; margin: 0 !important; box-shadow: none !important; }
  .page { transform: none !important; width: 1920px; height: 1440px; overflow: hidden; break-after: page; }
  .page:last-of-type { break-after: auto; }
  .rule-card { opacity: 1 !important; box-shadow: none !important; }   /* filter state never prints */
  * { -webkit-print-color-adjust: exact; print-color-adjust: exact; animation: none !important; transition: none !important; }
}
```

Each page's footer prints `DDoS 2.0 · Swift case · page n of 14` and the previous/next page names, so the PDF keeps its wayfinding.

### 9.5 Print preview

`?print=1` shows the print layout on screen (no sidebar, unscaled pages, page edges marked) for QA.

### 9.6 PDF export

```powershell
& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=10000 --print-to-pdf="D:\Projects\UMDAC Datathon 2026 Deck\submission\DDoS2.0_Dashboard.pdf" "file:///D:/Projects/UMDAC%20Datathon%202026%20Deck/dashboard/index.html"
```

`--virtual-time-budget` gives `rules.js` time to render before printing. After export, check: 14 pages at 1920 × 1440, every chart present, no empty rule cards (a render failure shows as blank cards), file < 20 MB.

### 9.7 Local server

The same `launch.json` as the deck serves the repo root on port 8765 (`PITCH_DECK_SPEC.md` §8.7). Open `http://localhost:8765/dashboard/`.

---

## 10. Number hygiene

The full "never print" list is in `PITCH_DECK_SPEC.md` §10. Dashboard-specific reminders:

- Cite `out/21` T16 (38.7–38.8%), **not** `out/20` T16 (an imprecise rate gave 22.6–25%).
- Weekly quotas: quote "within 0.3%" only with chart 22 (local weeks), never with chart 03 (UTC).
- The CEO cluster is "a tight cluster centred at $5.66M", **not** "a fixed $5.7M".
- Wealth: "flat per head" (chart 28); never "120× in poor countries" as a finding.
- Covered avoidance by scams: unused pairs (76.6%) **plus** a scam-specific recipe (2.5% vs 23.9% on shared pairs).
- Romance victims "never pay otherwise": 68% (344 of 500), not 69% (an older pass).
- Run the forbidden-string check on `dashboard/index.html` and `dashboard/rules.js` (patterns in `PITCH_DECK_SPEC.md` §10.3). Hits are allowed only in these deliberate contexts: D11's rejected table, D2's "alternative tested" text (40% + 1-in-8), D4 FX-1 "does not apply" (89.5% when measured from `ORDERING_BIC8`), D7's "alternative tested" text (0.6% match) and D13's partial list.

---

## 11. Build plan & QA

### 11.1 Order of work (shared with the deck timeline in `PITCH_DECK_SPEC.md` §11)

| Phase | Hours | Output | Priority |
|---|---|---|---|
| 0 · Foundation + charts | (shared) | `shared/*`, `31_charts_v5.py` with all charts in section 6.2 | P0 |
| 1 · Static pages | 6 | D0–D13 layouts; `rules.js` filled from section 5; print CSS; first PDF | P0 |
| 2 · Rubric review | 1.5 | Section 11.2; forbidden strings; cross-links to deck slides | P0 |
| 3 · Live layer | 2 | Sidebar, scroll-spy, top bar, filter, lightbox, keyboard | P1 |
| 4 · Freeze | 0.5 | Final PDF by 19 Nov 09:00 | P0 |
| Final round | — | Pill FLIP, narrow-screen menu, interactive SVG versions of key charts with hover tooltips and table view (dataviz §5) | P2 |

### 11.2 Rubric self-score (target 17+ each)

| Criterion | Proof on the dashboard | ☐ | /20 |
|---|---|---|---|
| 1.1 | Hypothesis line on D1–D11 | ☐ | |
| 1.2 | Every rule card complete incl. *Does not apply* + *Recipe*; D1 pseudo-code | ☐ | |
| 1.3 | Alternative tested on every feature page; D11 causal test; D13 open list | ☐ | |
| 1.4 | Titles and KPIs: number + comparison | ☐ | |
| 1.5 | Confidence chips everywhere; ladder on D13 | ☐ | |
| 2.1 | Interpretation panel on D1–D10 | ☐ | |
| 2.2 | Observed vs interpretation styling; prediction check (D11); "departs from reality" flags (D2, D4, D5, D6, D7, D9) | ☐ | |
| 2.3 | D0 ranked index; D13 coverage of all 20 fields; open list | ☐ | |
| 3.1 | D12 issues log with "what it changes" | ☐ | |
| 3.2 | Evidence line under every chart; claim index (D13) | ☐ | |
| 3.3 | "How we found it" on every page; method ladder (D12) | ☐ | |
| 3.4 | Responsible-use panel; calibration-only chips; tools and AI named | ☐ | |
| 4.2 | Each page readable alone; D0 story in 5 sentences | ☐ | |
| 4.3 | One point per chart; no truncated bars; consistent colour roles | ☐ | |

### 11.3 Technical checks

- [ ] 14 pages; every feature page has ≥ 1 chart against a baseline.
- [ ] No rule card with an empty field; every rule ID appears on exactly one feature page and in the D13 ladder.
- [ ] Every image path resolves; every `<img>` has `alt`; every chart has an evidence line.
- [ ] Print preview: no overflow, no text below 17 px except evidence lines.
- [ ] PDF exported, 1920 × 1440 pages, charts crisp at 200% zoom.
- [ ] Opens from `file://` with no console errors; keyboard-only navigation works; reduced-motion and reduced-transparency modes checked.

**Definition of done:** a judge holding only the dashboard PDF can, on any single page, read the rule (when, what, how much, where not), see it in the data against a baseline, know how it was found and how sure we are, and know what remains unexplained.
