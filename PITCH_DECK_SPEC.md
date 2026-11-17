# Pitch deck build spec: UMDAC Datathon 2026 (Swift case)

| | |
|---|---|
| **Deliverable** | `presentation/index.html` (+ `deck.css`, `deck.js`), exported to `submission/DDoS2.0_SlideDeck.pdf` |
| **Format** | 19 slides, 1920 × 1080 px each, HTML + CSS + vanilla JavaScript, no framework, no CDN |
| **Deadline** | **19 Nov 2026, 12:00 (MYT)**, PDF format. Target: PDF frozen by 09:00, submitted by 11:00 |
| **Built around** | The official judging rubric (`Idea Brainstrom DDoS 2.0 (3).docx` = `competition_docs/Datathon 2026 Judging Criteria Preliminary Round .pdf`), aiming at the **Exceptional (17–20)** band of every criterion |
| **Content source** | The team's validated ranking (`Idea Brainstrom DDoS 2.0 (2).docx` = `analysis/VALIDATED_RANKING.md`) + `analysis/V4_FINDINGS.md` |
| **Design method** | The apple-design skill (fluid, interruptible, physically honest UI) for structure and motion; the dataviz method for charts and figures |
| **Companion** | `DASHBOARD_SPEC.md` (the dashboard holds the full rule register; this deck presents the principal insights) |

---

## 0. Read this first

1. **The PDF is the product.** Judges read a static PDF, so every slide must work with zero motion. Motion and interaction (section 7) are for the live final on 4 Dec and must never be needed to understand a slide.
2. **The rubric is the brief.** Every slide exists because it earns marks against a named criterion (section 2). If a slide cannot name its criterion, cut it.
3. **Methodology is 65% of the slide score** (Submission Format: methodology 65%, economic explanation 20%, presentation quality 15%). Method appears on 4 dedicated slides and as a "How we found it" line on every feature slide.
4. **At most one slide per dataset feature group** (case study rule). This deck uses one slide each for 7 groups, plus cross-feature slides (pipeline, causal test, economics, negative results). Party details & tokens appears only on the dashboard (page D8) and in one line on slide 13.
5. **Only validated numbers.** The precedence order is in section 1. Section 10 lists numbers that must **not** appear.
6. **Charts come from `analysis/charts/`.** Four of them have defects that must be fixed first (section 9). New evidence charts are generated as PNGs in the same house style by a new script, `analysis/31_charts_v5.py`, which needs no dataset.

---

## As built (18 Nov 2026)

The deck is built in `presentation/` and exported to `submission/DDoS2.0_SlideDeck.pdf` (19 pages, 1920 × 1080). Differences from the plan below:

- **Slides 11 and 12 show one chart each** (24 and 22). The secondary charts (17 and 05) live on dashboard pages D5 and D6, and their key numbers are KPI tiles on the slide. That keeps one point per visual.
- **Slide 14's band** shows the mule pool, the interpretation and the confidence chips.
- **Built:** the spring-driven track with keyboard, click, drag and flick (projection plus rubber-band), the translucent HUD, chart zoom (FLIP), the notes sheet (N), deep links (`#7`) and print preview (`?print=1`).
- **Not built (P2):** the overview grid.
- **`.claude/launch.json`** now serves the repo root on port 8765, as in §8.7.

---

## 1. Inputs and sources of truth

**Precedence.** When two sources disagree, the higher one wins:

1. `analysis/VALIDATED_RANKING.md` (identical to the team docx (2): 81 claims re-run on all 10,000,000 rows, ranked top 15, "do not use" list)
2. `analysis/V4_FINDINGS.md` (fourth pass: route-model test, rounding, romance pipeline, Covered selection, injection level, delay law, file order, CEO cluster)
3. `analysis/out/20_validate_members.txt`, `21_validate_extra.txt`, `22_validate_master.txt`, `23`–`29` (raw validation numbers)
4. `analysis/TEAM_DOC_CROSSCHECK.md`, `HIDDEN_LAYER.md`, `DEEP_DIVE.md`, `FINDINGS.md`. These are older passes, and several of their numbers were corrected later (section 10).

**Official documents** (`competition_docs/`): the case study, the submission format, the judging rubric, the rules and the handbook.

**Assets**

| Asset | Path | Notes |
|---|---|---|
| Evidence charts (21 PNG, 1428 × 799, surface `#fcfcfb`, Segoe UI) | `analysis/charts/01…21_*.png` | Status of each chart in section 9.1 |
| New evidence charts | `analysis/charts/22…33_*.png` | Produced by `analysis/31_charts_v5.py` (section 9.2) |
| Chart numbers | `analysis/out/chart_data.json`, `analysis/out/*.txt` | Provenance for every figure |
| Swift logo (766 × 261 RGB, white background) | `shared/assets/swift-logo.png` | Copied from the attachment. Usage rules in section 6.8 |

**Shared foundation** (built once, used by deck and dashboard)

| File | Specified in | Purpose |
|---|---|---|
| `shared/tokens.css` | this spec, section 6.2 | Colour, type, spacing, radius, material and motion tokens |
| `shared/motion.js` | this spec, section 7.3 | Spring, momentum projection, rubber-band, FLIP helper |
| `shared/components.css` | this spec, section 6.5 | Rule card, KPI tile, chips, chart frame, tables, flow diagram, segmented bar |
| `analysis/31_charts_v5.py` | this spec, section 9.2 | Fixes plus new PNG charts (no dataset needed) |

---

## 2. The rubric is the brief

### 2.1 Weights to effort

Across deck and dashboard: Insight quality 45%, Evidence/method/integrity 23%, Communication 20%, Economic reasoning 12%. For the slide PDF specifically: **methodology 65%, economics 20%, presentation 15%.**

### 2.2 Criterion → deck requirement → proof on the slide

Target band: **Exceptional (17–20)** for every row. "Carrier" says which deliverable must carry the criterion; the other may support it.

| # | Criterion (weight) | What Exceptional requires (rubric, condensed) | Deck requirement | Slides | Acceptance check |
|---|---|---|---|---|---|
| 1.1 | Task understanding & hypotheses (5%) | Hypotheses sharply stated, prioritised, drive the analysis; show how early results changed or replaced them | A hypothesis ledger: *expected → test → what changed*, with an explicit priority order | 3 (+ "Alternative tested" line on 8–15) | ≥ 6 hypotheses, each with a test and an outcome; ≥ 4 show a change |
| 1.2 | Rule reconstruction quality (12%) | Rules precise, complete, non-obvious, **including where they do not apply**; reproducible by another team | Every feature slide has a rule card: *When · What changes · By how much · Applies to · Does not apply · Recipe line* | 7–15 | No rule card is missing a field; every rule has numbers and a "does not apply" line |
| 1.3 | Explanatory depth (14%, the largest single item) | Tests ≥ 1 alternative explanation or confounder and rules it in or out; reports rejected hypotheses and unexplained patterns; separates demonstrated from uncertain | A dedicated cause-vs-correlation slide; an "Alternative tested" line on each feature slide; a negative-results slide | 15, 17 (+ 8–14) | Each feature slide names one alternative and the evidence that rejects it |
| 1.4 | Specificity (5%) | Headline precise, quantified, set against a baseline; easy to remember and verify | Every slide title is one sentence with a segment, a number and a comparison | all | Lint: every title on slides 2–18 contains a number; titles on feature slides 7–15 also contain a comparison or baseline ("vs", "×", "%", "of", "within") |
| 1.5 | Correctness (9%) | Confidence matches accuracy; uncertain rules marked | A confidence chip on every rule; a confidence ladder at the end | 7–15, 18 | Rules the team doc marks partly right never appear without the "size estimated" chip |
| 2.1 | Economic explanation (5%) | Specific, industry-grounded; **considers an alternative explanation for ≥ 1 rule and says why it prefers its own** | An "Interpretation" block per feature slide using payments-industry mechanisms; a slide weighing 3 alternatives | 7–14, 16 | ≥ 3 alternatives argued with in-data evidence |
| 2.2 | Consistency with evidence (4%) | Separates observation from interpretation; checks the explanation **predicts something else** in the data; flags where the dataset departs from reality | Visual convention: observed = plain text, interpretation = labelled block; a "prediction check"; "departs from reality" flags | 10, 15, 16 | ≥ 1 prediction check shown; ≥ 4 explicit "departs from reality" notes |
| 2.3 | Coverage & prioritisation (3%) | Broad coverage, prioritised; says what could not be explained | Rule index ranked by team score; an "unexplained" list | 2, 17, 18 | All 8 feature groups mentioned; ≥ 5 unexplained behaviours named |
| 3.1 | Data preparation (5%) | Issues log with decision, reasoning and **effect on results** | Data-prep slide with columns *Issue · Decision · What it changes* | 6 | 9 rows, each with an effect |
| 3.2 | Claim-evidence linkage (7%) | Every headline claim traceable and verifiable **from the submission alone**; estimates labelled | An evidence line under every chart (chart file + calculation + n); "est." chips | all content slides | No number without an n, a baseline or a source line |
| 3.3 | Method appropriateness (8%) | As simple as the question allows; deliberate; documented so others can repeat | Workflow slide + "why simple" box + tests slide + "How we found it" lines | 4, 5 (+ 7–15) | Every rule names its method in ≤ 1 line |
| 3.4 | Responsible data use (3%) | Only Swift data; acts on concerns (bias, representativeness, privacy); discloses tools and code | Responsible-use panel; tools and AI disclosure | 6, 19 | Outside facts labelled "calibration only" and cited (APA) |
| 4.1 | Narrative (6%) | Leads with the headline; each slide builds on the last; a non-technical reader can repeat it | Answer first (slide 2), 3-act arc, act breadcrumb, plain-English closing | 2, 18 + structure | A reader can restate the headline from slides 2 and 18 alone |
| 4.2 | Dashboard (8%) | (Dashboard deliverable) | Each feature slide points to its dashboard page ("Full evidence → D3") | 7–17 | Cross-references correct |
| 4.3 | Visual clarity (6%) | One point per visual, takeaway titles, clean labels, no clutter; **no truncated axes** | Chart rules in section 6.6; fix chart 16's truncated axis | all | No bar chart with a non-zero baseline; ≤ 2 charts per slide |

### 2.3 Hard constraints

| Rule | Source | How the deck complies |
|---|---|---|
| 10–20 slides including intro and methodology | Submission format, case study | 19 slides. Adding one is the maximum; anything more must merge |
| At most one slide per feature group | Case study | One slide each: routing (8), duration (9), currency & FX (10), payment values (11), time (12), parties & accounts (13), anomaly types (14). The others are cross-feature |
| Restate the rule, include or reference the chart, and explain the economic behaviour for each insight | Submission format | Rule card + chart + "Interpretation" block on slides 7–15 |
| Describe the methodology and analytical process | Submission format | Slides 3–6 + "How we found it" lines |
| PDF format | Submission format | Section 8.6 |
| Only the Swift dataset as primary data; outside statistics only for calibration, APA-cited | Rules, handbook | Responsible-use panel (slide 6) and references (slide 19); population and time-zone facts labelled "calibration only" |
| Explanations may draw on general knowledge but **not on outside data** | Rubric 2.1 | Interpretations cite mechanisms (correspondent banking, cover payments), never outside numbers |
| "Do not waste time on fancy visual flourishes" | Judges' Q&A | Motion is live-only and optional (P1/P2); PDF is static |

---

## 3. Storyline

### 3.1 The headline (memorise this)

> **Swift's synthetic payments come off an assembly line: the customer sets the amount, the route's first bank sets currency, clock and speed, and every bank adds a fixed delay. Once you see the line, "patterns" such as slow scams explain themselves.**

### 3.2 Three acts, 19 slides

| Act | Slides | Job in the story | Transition line (bottom-left of the last slide of the act) |
|---|---|---|---|
| **I · Answer & approach** | 1–6 | State the answer first, then show how we earned it | "So what does the recipe actually say? →" |
| **II · The recipe** | 7–15 | Cross-feature order of steps, then one slide per feature group, then the causal showcase | "Which of these are real banking logic, and which are generator settings? →" |
| **III · What it means** | 16–19 | Economics, negative results, confidence, conclusion | (none) |

| # | Slide | Template | Primary criterion | Evidence |
|---|---|---|---|---|
| 1 | Title | T1 | 4.1 | Swift logo |
| 2 | The answer: three findings | T2 | 4.1, 1.4 | Segmented tally (HTML) |
| 3 | Task → hypotheses → what changed | T6 | 1.1 | Ledger table |
| 4 | Method I: workflow and why simple | T3 | 3.3 | Flow diagram (HTML) |
| 5 | Method II: tests a rule could fail | T5 | 3.3, 1.3 | `01_delay_prediction.png` |
| 6 | Data preparation & responsible use | T6 | 3.1, 3.4 | Issues table |
| 7 | Order of steps (natural experiment) | T4 | 1.3, 1.5 | `13_who_decides.png` + pipeline |
| 8 | Routing behaviour | T4 | 1.2, 3.3 | `16_route_model_test.png` (fixed) |
| 9 | Processing duration | T4 | 1.2 | `02_delay_steps.png` |
| 10 | Currencies & FX | T4 | 1.2, 2.2 | `04_hidden_fx_rate.png` (fixed) |
| 11 | Payment values | T4 | 1.2 | `24_amount_staircase.png` + `17_rounding_digits.png` (fixed) |
| 12 | Time & calendar | T4 | 1.2 | `22_weekly_units_local.png` + `05_january_clocks.png` |
| 13 | Parties & accounts | T4 | 1.2, 1.4 | Account anatomy (HTML) + KPIs |
| 14 | Anomaly types | T4 | 1.2, 3.2 | Recipes table + `14_detector_scorecard.png` |
| 15 | Cause vs correlation: the scam-speed illusion | T5 | **1.3**, 2.2 | `30_scam_speed_controls.png` + causal chain |
| 16 | Economic reading: realistic vs artificial | T6 | 2.1, 2.2 | Table |
| 17 | Negative results & what we could not explain | T6 | 1.3, 2.3 | Tables |
| 18 | Conclusion: confidence ladder + what it's worth | T7 | 1.5, 4.1 | Confidence ladder (HTML) |
| 19 | References, tools & AI disclosure | T6 | 3.4 | Text |

Speaker time: ~45 s per slide ≈ 14 min, which also fits the 15-minute pitch in the final round.

---

## 4. Rule index: what the deck claims

Rule IDs are shared with `DASHBOARD_SPEC.md`, which holds the full rule cards. "Score" is the team's /20 score from the docx. "Conf." uses the chips in section 6.5: **High** = confirmed on all 10M rows; **Partial** = mechanism confirmed, size estimated; **Open** = not explained.

| ID | Rule (one line) | Team rank / score | Conf. | Slide | Dash |
|---|---|---|---|---|---|
| GEN-1 | 5% of payments start at another bank (independently 5% end at another); the customer sets the amount, and the route's first bank sets currency, clock, speed and conversions | 2 / 19 | High | 7 | D1 |
| GEN-2 | Five labels are stamped per payment; romance is stamped per customer through a separate code path (unrounded, never swapped) | V3, V5 | High | 7, 14 | D1 |
| RTE-1 | Each extra visible bank is added with probability 1/e (Direct = 63.2% in every segment) | 8 / 15 | High | 8 | D2 |
| RTE-2 | Each link is masked "…" with 5%, a mask grows with 5%; "…" changes nothing (display only) | 8 / 15 | High | 8 | D2 |
| RTE-3 | Covered vs Indirect is fixed per bank pair (0 mixed of 322,631), driven by fast hub banks and their busiest partners | 15 / 13 + V4 | High (pair) / Partial (which pairs) | 8 | D2 |
| DUR-1 | Duration = Σ fixed bank delays + U(0, 10 min) on Covered-type links + one ~10 s noise term per payment | 1 / 19 | High | 9 | D3 |
| DUR-2 | Slow banks (49% of banks, 18% of volume) add ~24 min (median), best fit Gamma(2, 13.5 min) | V6 | Partial | 9 | D3 |
| FX-1 | Currency = home currency of the route's first bank (93.4%) | H3 correction | High | 10 | D4 |
| FX-2 | Conversions = currency borders crossed between visible banks (100%) | 12 / 14 | High | 10 | D4 |
| FX-3 | One hidden rate per currency per day, uniform steps within ±1.5%; amounts round in their own currency before conversion | 5 / 17 | High | 10 | D4 |
| VAL-1 | ln(amount) = country level + 1 (high-tier bank) + 2 per business party + noise; currency has no effect | 7 / 16 | High | 11 | D5 |
| VAL-2 | 38.5% of amounts are rounded regardless of size or parties; one-digit amounts snap to 1 or 5 | V2 | High (shares) / Partial (snap mechanism) | 11 | D5 |
| TIME-1 | 13 weekly quotas in whole units of 50,000 payments | 6 / 16 | High | 12 | D6 |
| TIME-2 | Weekday weights 19/17/17/18/19/3.5/6.5%; separate weekend hour curves | 6 / 16 | High | 12 | D6 |
| TIME-3 | Local time = route's first bank's country on its 1 January UTC offset (no DST) | 6 / 16 | High | 12 | D6 |
| PTY-1 | Account numbers = one alphabetical customer list; check digits = number mod 97 | 4 / 18 | High | 13 | D7 |
| PTY-2 | Payee address country = country of block containing 999,999 − number; name language follows address | 4 / 18 | High | 13 | D7 |
| PTY-3 | Payees are people with accounts at several banks; constant 20.2% one-off payees per week | 13 / 14 | High | 13 | D7 |
| TXT-1 | TOKENS is a fill-in template; token country = address country (100%) | 11 / 14 | High | 13 (1 line) | D8 |
| ANO-1 | Romance: 500 sequences of 2–8 payments, ×1.5 line, ~18 min, unrounded, consecutive rows in first 24% of file | 9 / 15 | High | 14 | D9 |
| ANO-2 | CEO: business senders, amount drawn separately (median $26,650); 10% in a tight $3M–$11M cluster | V8 | High / Partial (cluster) | 14 | D9 |
| ANO-5 | Scams look 10–20× slower only because scam money lands at small, slow banks | 3 / 19 | High | 15 | D11 |
| ERR-1 | Duplicates: 2–5 identical copies within 2 h, adjacent rows, all labelled | confirmed | High | 14 | D10 |
| ERR-2 | Fat finger: amount shifted by powers of ten (3 in 4 up); invisible by size | partly | Partial | 14 | D10 |
| ERR-3 | Customer recall (undocumented): random label, flat 3.2–3.5 per 100k | 10 / 15 | High (negative) | 14 | D10 |
| ERR-4 | Rule-based detectors: duplicates 100% / 96.0%, romance 99.7% / 96.1% (recall / precision) | 14 / 14 | High | 14 | D10 |
| NEG | No money chains, standing orders, holidays, Gulf weekends, nesting; "…" hides nothing; cover payment = one row | 10 / 15 | High | 17 | D11 |

---

## 5. Slide-by-slide specification

Conventions in this section:
- **Title** is the exact on-slide title (≤ 2 lines at 52 px; ≈ 110 characters max).
- **Evidence line** is printed bottom-left in 16 px secondary ink: `Evidence: <chart> · <calculation file / table> · n = …`.
- **Dash →** is printed bottom-right: `Full evidence → Dashboard D#`.
- Text in *italics* inside a spec is guidance, not slide copy.
- Rule-card fields are defined in section 6.5.

---

### Slide 1 · Title (T1)

- **Eyebrow:** `UMDAC Datathon 2026 · Swift case study · Preliminary round`
- **Title (display, 96 px):** `We rebuilt the recipe behind 10 million synthetic Swift payments`
- **Subtitle (30 px, secondary ink):** `81 team claims re-tested on all 10,000,000 payments: 61 confirmed, 14 partly right, 4 not reproduced, 2 need outside data.`
- **Team line:** `Team DDoS 2.0 · Chee Keat · Zixin · Junonn · Shawn` *(confirm names, spelling and university before export)*
- **Date:** `19 November 2026`
- **Logo:** Swift logo bottom-left, 40 px tall, preceded by the label `Case partner` (section 6.8).
- **Speaker note:** "Swift gave us the cake, 10 million payments, and asked for the recipe. We rebuilt it and re-tested every claim on the full file. Here is the answer first, then how we earned it."

### Slide 2 · The answer: three findings (T2) · rubric 4.1, 1.4, 2.3

- **Title:** `Every payment is built in a fixed order, and 3 causal rules, each tested on all 10,000,000 payments, explain most "patterns"`
- **Three cards** (equal width; each = numbered eyebrow, 30 px heading, one 22 px sentence, chip):
  1. **Duration is arithmetic.** "Add each bank's fixed delay and you predict a 3–5-bank payment's time to within 0.1–2.1% (median error, out of sample)." · `High`
  2. **The order of steps is visible.** "When a payment is launched from another bank (5%), its currency follows that bank 93.1% of the time vs 1.6% the customer's bank, but the amount still follows the customer ($4,856 vs $326)." · `High`
  3. **Scams are not slow.** "CEO scams take 740 s vs 43 s for normal payments from the same sending bank (17×), only because 43% of scam money lands at small banks (vs 8%). Compare like with like and the gap disappears." · `High`
- **Figure, bottom band:** tall segmented bar (HTML, section 6.5) titled `81 team claims re-tested on all 10,000,000 rows`. Parts use the confidence colours so they match the chips: **61 confirmed** (`--conf-high`, white text) · **14 partly right** (`--conf-partial`, near-black text) · **4 not reproduced** (`--conf-rejected`, white text) · **2 need outside data** (`--baseline`, near-black text). Legend below in block order. Numbers print inside the blocks that fit; the 2-claim block's number goes beside its name in the legend.
- **Plain-English line (22 px, primary ink):** "In plain words: the fake payments come off an assembly line. Find the line, and the data explains itself."
- **Evidence line:** `Evidence: slides 7, 9, 15 · VALIDATED_RANKING.md · all 10,000,000 rows`
- **Speaker note:** "Three findings carry the story. Each is causal, not a correlation, and each is tested on all ten million rows. Everything else in the deck hangs off these three."

### Slide 3 · Task → hypotheses → what changed (T6) · rubric 1.1

- **Title:** `We turned "find the recipe" into testable hypotheses, and 6 early results replaced our first guesses`
- **Left column (4/12), "The task":**
  - "Swift's generator is the recipe; the 10M-row file is the cake. For each rule we must say **when** it triggers, **what** changes, **by how much**, for **which records**, and **why** it would happen in real banking."
  - "**Priority order** (most fields driven first): ① route & duration (drive 6 fields) → ② currency, time, amount → ③ identities & text → ④ anomalies."
- **Right column (8/12), ledger table** (columns: *We expected* · *Test that could prove us wrong* · *What changed*):

| We expected | Test | What changed |
|---|---|---|
| Scam payments take longer to process | Compare scam vs normal on the same receiving country, route length, then the same route | **Rejected**: bank size is the cause (slide 15) |
| The cover method is chosen by the sender's country | Purity of Covered by country, by bank, by bank pair | **Replaced**: fixed per bank pair, 0 mixed of 322,631 |
| The working day starts at 08:00 | Each country's morning jump vs its real UTC offset | **Replaced**: 07:00 on the 1 January clock, no DST (26 of 26 countries) |
| "…" hides real banks | Duration and conversions with vs without "…" | **Rejected**: "…" hides nothing; same medians, conversions 100% explained by visible banks |
| Route constants are 40% per bank and 1-in-8 masks | Likelihood of all 783 route shapes under both models | **Replaced**: 1/e + 5% + 5% (Δ log-likelihood +15.9) |
| Duration noise is added per bank | Does the spread grow with route length? | **Replaced**: one noise term per payment (6.9 s with 2 banks vs 7.5 s with 3) |

- **Evidence line:** `Evidence: out/06, 23, 22 (M1) · TEAM_DOC_CROSSCHECK.md · VALIDATED_RANKING.md`
- **Speaker note:** "We did not mine for patterns. We wrote hypotheses in the order of how many fields they could explain, and tried to break each one. Six of our first guesses did not survive; each failure made a rule sharper."

### Slide 4 · Method I: workflow and why it is simple (T3) · rubric 3.3

- **Title:** `Method in 6 steps: isolate one cause at a time, read the hidden setting off the data, then make the rule predict`
- **Flow diagram** (HTML, 6 numbered steps left→right, connector hairlines; each step = 26 px name + 19 px "what" + 19 px example in secondary ink):

| Step | What we did | Example |
|---|---|---|
| 1 Audit | Load all 10M rows with a quote-aware reader; log every issue | 1 undocumented label; 5% "wrong-bank" rows kept |
| 2 Hypothesise | Per feature group, write the rule as *when / what / how much / scope* | "Each extra bank adds a fixed delay" |
| 3 Isolate | Compare like with like: same bank pair, same route, same account; payment-weighted baselines | Scam vs normal on identical routes |
| 4 Recover settings | Read parameters straight off sharp features | Daily FX rate from the 100,000 EUR spike; clocks from the 07:00 jump |
| 5 Test | Out-of-sample, model vs model, distribution fit, invariance, negative controls | Delays from 2-bank payments predict 5-bank routes |
| 6 Cross-check & rank | 4 analysts' 81 claims re-run on all rows; verdict, confidence, realistic/artificial label | 61 / 14 / 4 / 2 |

- **"Why simple" box** (right or below, interpretation styling not needed, 22 px): "The generator is a program of simple random draws. Counts, medians and like-for-like comparisons recover those draws exactly, and a judge can verify them by hand. A machine-learning model would fit the data without revealing the rule, so we deliberately used none."
- **Tools line (19 px):** `Python 3 · DuckDB (all 10M rows) · matplotlib · pytz · generative AI for code drafting (disclosed on slide 19) · scripts analysis/00–31, each writes its numbers to analysis/out/`
- **Evidence line:** `Evidence: analysis/00–31 scripts · outputs in analysis/out/`
- **Speaker note:** "Six steps, repeated per feature. The key move is step 3: we never compare a scam with an average payment; we compare it with a normal payment on the same banks. And step 4: when the generator has a hidden setting, we read it off directly."

### Slide 5 · Method II: every rule had to survive a test it could fail (T5) · rubric 3.3, 1.3

- **Title:** `Each rule faced one of 4 tests it could fail: out-of-sample prediction, model vs model, distribution fit, negative control`
- **Left (7/12):** `analysis/charts/01_delay_prediction.png` with a caption: "**Out-of-sample prediction.** Delays learned only from 2-bank payments predict 3–5-bank routes: 91% within 10%, median error 0.1–2.1% (706,334 routes)."
- **Right (5/12): three test cards** (each: test name, 22 px question, big result figure 44 px, 19 px detail, evidence):
  1. **Model vs model:** route constants. Result `+15.9` (Δ log-likelihood). "Two teammates' models share one structure; the round constants decide it. 40% per bank misses the Direct count by 5.2 SE; 1/e lands within 1.9 SE." `out/23_route_model_test.txt`
  2. **Distribution fit:** slow-bank delays. Result `KS 0.040`. "Gamma (shape 2, scale 13.5 min) beats log-normal 0.080, exponential 0.115, uniform 0.461. Best of four, not exact (5% critical value 0.028)." `out/29_delay_law.txt` · chip `Partial`
  3. **Negative control:** money chains. Result `14.24% vs 14.19%`. "A similar outgoing payment within 24 h after a receipt is no more likely than before it: no forwarding." `DEEP_DIVE.md D10`
- **Footer strip:** "**Rules as detectors:** duplicates 100% recall / 96.0% precision; romance 99.7% / 96.1%, scored against Swift's own labels (slide 14)."
- **Speaker note:** "Each rule had to make a prediction that could fail. The duration rule predicts routes it never saw. The route rule beats a rival model by 15.9 log-likelihood units. And when a rule says 'nothing happens', we show a control where something could have."

### Slide 6 · Data preparation & responsible use (T6) · rubric 3.1, 3.4

- **Title:** `Data preparation: 9 issues found, each with a decision and what it changes in the results`
- **Table (8/12), columns *Issue · Decision · What it changes*:**

| Issue | Decision | What it changes |
|---|---|---|
| Line breaks inside quoted text fields | Quote-aware reader (DuckDB); 10,000,000 rows verified | A naive reader splits rows and corrupts every count |
| Excel opens only 1,048,576 rows | Excel never used on the full file | Excel would silently drop ~90% of rows |
| `ANOMALY_TYPE` empty for 99.93% | Empty = normal (9,992,994 rows) | Defines the baseline group for every comparison |
| Undocumented label `CUSTOMER_RECALL` (317 rows) | Kept as a 6th class | Reported as a negative result (no fingerprint) |
| 5% of routes start/end at a bank other than the named one | Kept and modelled as a rule (GEN-1) | Removing them would hide the order of steps |
| Currency and clock follow the route's first bank | Measure from that bank, not `ORDERING_BIC8` | Home-currency share 93.4% (not 89.5%) |
| One payee appears under many account strings | Link payees by customer number | Repeat payments 30.4% by person vs 17.7% by account |
| Anomalies are stamped per payment | Compare with payment-weighted baselines | Avoids a false "anomalies target big companies" |
| Partial edge days (30 Apr, 31 Jul) | Excluded from weekly and daily-rate checks | 31 Jul EUR reading (−7.7%) is an artefact, not a rate step |

- **Responsible-use panel (4/12):**
  - "**Only Swift's dataset** is used as evidence. Outside facts (time zones, populations) only interpret results; they are cited and labelled *calibration only*."
  - "**Representativeness:** Swift randomised country sizes, geography and name origins, so country stories are treated as generator settings, never as real-world facts."
  - "**Bias acted on:** payment-weighted baselines for anomaly comparisons; payees linked by person."
  - "**Privacy:** all identities are synthetic; we still print no full name-plus-address and mask examples."
  - "**Data handling:** 4.95 GB CSV → 1.26 GB Parquet kept locally; never committed or shared."
- **Evidence line:** `Evidence: FINDINGS.md §1 · HIDDEN_LAYER.md H3, H6 · V4_FINDINGS.md V5 · out/21 (T15) · Full log → Dashboard D12`
- **Speaker note:** "Each issue changes a result. The most important: we kept the 5% 'wrong bank' rows, because they turned out to be the key to the generator's order of steps."

### Slide 7 · Order of steps: a built-in natural experiment (T4) · rubric 1.3, 1.5 · GEN-1, GEN-2

- **Title:** `5% of payments are launched from another bank, revealing the order: amount from the customer; currency, clock and speed from the route`
- **Left (5/12): pipeline** (HTML vertical flow, 6 steps; step 2 highlighted in blue as the source of the experiment):
  1. Pick the customer and the payee; **set the amount** from the customer's country, bank tier and party types
  2. **Roll 5%: start at another bank** · roll 5%: end at another bank (independent)
  3. Take **currency and local clock** from the route's first bank
  4. Draw route length and middle banks; **add bank delays**; count currency borders
  5. Mask links with "…" (display only)
  6. Overlay anomalies (per payment; romance per customer, separate path)
- **Right (7/12):** `analysis/charts/13_who_decides.png`
- **Rule card** (below the chart, 2 columns):
  - **When:** 4.985% of payments start at a bank other than the customer's; independently 4.995% end at another (both: 0.247% vs 0.249% expected).
  - **What changes:** currency (route bank's home 93.1% vs customer's 1.6%), local clock, speed (route bank slow & customer's fast → 97.5% slow vs 8.9% the reverse), conversions (100% follow the route).
  - **Unchanged:** amount ($4,856 rich customer via poor-country bank vs $326 the reverse), account number and name text (100% follow the customer).
  - **Does not apply:** romance payments (0 of 2,476 swapped); scams never end at a swapped bank (0 of 4,070).
- **How we found it:** "Natural experiment: the 5% swap separates the customer's bank from the route's first bank, so each field can be assigned to one of the two."
- **Interpretation:** "A company can instruct a payment through a bank abroad (a subsidiary or treasury centre): it runs in that bank's currency and hours, while the amount reflects the company. *Realistic idea; the random choice of substitute bank is artificial.*"
- **Chips:** `High` · `Realistic mechanism · artificial parameters`
- **Evidence line:** `Evidence: 13_who_decides.png · HIDDEN_LAYER.md H3 · n = 498,399 swapped payments` · **Dash →** D1
- **Speaker note:** "These 5% looked like noise. They are a gift: the generator moved the starting bank and kept the customer, so we can see which fields listen to which. Amount listens to the customer; currency, clock and speed listen to the bank."

### Slide 8 · Routing behaviour (T4) · rubric 1.2, 3.3 · RTE-1, RTE-2, RTE-3

- **Title:** `Route length is one coin flip per extra bank: 63.2% of payments go Direct (= 1 − 1/e) in every segment`
- **Chart (7/12):** `analysis/charts/16_route_model_test.png`, **redrawn as a dot plot** (section 9.2, chart N1). Caption: "Direct payments, distance from observed in standard errors (SE = 1,549): 1/e model −1.9 SE, 40% model −5.2 SE."
- **Rule card (5/12):**
  - **When:** every payment; the Direct share is 63.2–63.4% in every amount band, party pair, sender and receiver country.
  - **What:** each extra visible bank is added with probability 1/e (0.368); each link is shown as "…" with 5%, and a mask grows by one more "…" with 5%.
  - **By how much:** Direct 6,008,014 of 10,000,000 (model 6,005,145); routes with "…" = 1 − 0.95^links (5.0 / 9.7 / 14.2 / 18.5% for 1–4 links).
  - **Does not apply:** "…" never changes duration, conversions or amount (display only). Covered vs Indirect is a property of the bank pair (0 mixed of 322,631), set mostly by fast hub banks with their busiest partners (35.7% vs 10.3% Covered).
  - **Recipe:** `k = 0; while rand() < 1/e: k += 1   # extra visible banks`
- **How we found it:** "Likelihood of all 783 route shapes under both teammates' models; the structures tie, so we tested the round constants."
- **Alternative tested:** "40% per bank + 1-in-8 masks: same structure, but the round 40% misses the Direct count by 5.2 SE."
- **Interpretation:** "Each extra hop is one more correspondent relationship; hubs use the cover method (a separate funding message) where volume justifies a standing arrangement. *Realistic.* A route length that ignores amount, distance and currency is *artificial*."
- **Chips:** `High` (structure, constants) · `Partial` (exactly which pairs are Covered)
- **Evidence line:** `Evidence: 16_route_model_test.png · out/23_route_model_test.txt · out/26 (C2, C8) · n = 10,000,000` · **Dash →** D2

### Slide 9 · Processing duration (T4) · rubric 1.2 · DUR-1, DUR-2

- **Title:** `Duration is a sum: each bank's fixed delay + 0–10 min on Covered links + one ~10 s noise; each slow bank adds ~25 min`
- **Chart (7/12):** `analysis/charts/02_delay_steps.png`
- **KPI tiles under the chart (3):**
  - `91%`: "of out-of-sample routes within 10% of the predicted sum"
  - `333 s vs 24 s`: "Covered-type vs other fast-fast Direct links"
  - `6.9 s vs 7.5 s`: "noise spread with 2 vs 3 banks; per-bank noise would give ~8.5 s"
- **Rule card:**
  - **When:** every payment.
  - **What:** `TOTAL_DURATION` = Σ fixed delay of each visible bank + U(0, 10 min) if the link is Covered-type + one noise term (≈ Gamma(2, 5 s), ~10 s).
  - **By how much:** fast bank +7 s (median, middle half 4–10 s); slow bank (49% of banks, 18% of volume) median 23.6 min, best fit Gamma(2, 13.5 min).
  - **Does not apply:** hour, weekday, conversions and "…" add nothing; the scam label adds nothing (slide 15).
  - **Recipe:** `duration = sum(delay[b] for b in visible) + (U(0,600) if covered_link) + Gamma(2,5)`
- **How we found it:** "Learned each bank's delay from 2-bank payments, then predicted longer routes; KS test of four delay laws."
- **Alternative tested:** "Cut-off times / queues by hour: rejected (slow share flat at 28–30% across hours and weekdays). Country speed: rejected (the bank pair explains 98.5% of log-duration variance vs 5.1% for the receiving country)."
- **Interpretation:** "Large banks process straight through (seconds); smaller banks queue payments for manual and compliance checks (minutes); a cover payment adds a separate funding leg. *Realistic mechanism; a fixed, noise-free delay per bank is a simplification.*"
- **Chips:** `High` (sum rule) · `Partial` (delay law)
- **Evidence line:** `Evidence: 02_delay_steps.png · 01_delay_prediction.png · out/22 (M1, M2) · out/29 · DEEP_DIVE.md D1` · **Dash →** D3

### Slide 10 · Currencies & FX (T4) · rubric 1.2, 2.2 · FX-1, FX-2, FX-3

- **Title:** `Currency follows the route's first bank (93.4%), each currency border adds one conversion (100%), and one hidden rate per day converts to USD`
- **Chart (7/12):** `analysis/charts/04_hidden_fx_rate.png` (**fixed**: series ends 30 Jul; section 9.2). Caption: "USD per EUR used by the generator, read off the daily spike at exactly 100,000 EUR: 90 daily rates, 1.101–1.218."
- **KPI tiles (3):** `93.4%` "home currency of the route's first bank (receiver's 3.8%, third 2.8%)" · `100%` "of 9.2M paths: conversions = currency borders between visible banks" · `38.8% vs 38.6%` "whole euros at the day's rate vs whole dollars"
- **Rule card:**
  - **When:** every payment.
  - **What:** (1) currency = route's first bank's home currency; the receiving bank can impose its own (when it sits in the euro area, direct payments from CH, GB, US, JP, SG and CN are in EUR 7.3–8.1× more often). (2) conversions = number of adjacent visible banks in different currency zones (euro area = one zone); the payment currency is ignored. (3) amounts are rounded in their own currency and converted at one rate per currency per day.
  - **By how much:** daily rate steps uniform within ±1.5% (CHF kurtosis 1.76 ≈ uniform 1.8; 97.8–98.9% of EUR/GBP days); HKD and AED, pegged in reality, drift 13–14%.
  - **Does not apply:** a USD payment from Germany to France has 0 conversions; the three rate series are independent (daily-change correlation 0.01–0.08).
- **How we found it:** "Read the rate off the daily spike of round-euro payments; validated by re-rounding: the whole-number share in each currency matches USD's."
- **Alternative tested:** "Conversions follow the payment currency: rejected (borders explain 100%)."
- **Interpretation:** "Payers invoice in their bank's currency; USD and EUR act as vehicle currencies; each hop into a new currency zone books an FX leg on a nostro account. *Realistic.* **Departs from reality:** daily moves up to ±1.5% and pegged currencies drifting 13–14% are impossible for real pegs."
- **Chips:** `High` · `Realistic mechanism · artificial parameters`
- **Evidence line:** `Evidence: 04_hidden_fx_rate.png · out/21 (T15, T16) · out/22 (M8) · out/20 (T17) · HIDDEN_LAYER.md H3` · **Dash →** D4

### Slide 11 · Payment values (T4) · rubric 1.2 · VAL-1, VAL-2

- **Title:** `Each business party multiplies the amount by e² (7.4×), a high-tier bank by e (2.7×); 38.5% are rounded, one-digit ones to a 1 or 5 (72%)`
- **Charts:** primary `analysis/charts/24_amount_staircase.png` (new, N8); secondary (smaller, right column) `analysis/charts/17_rounding_digits.png` (**fixed subtitle**).
- **Rule card:**
  - **When:** every normal payment.
  - **What:** ln(USD amount) = sender-country level + 1 if the customer's bank is high-tier + 2 × (number of business parties) + noise. Then 38.5% of amounts are rounded in their own currency.
  - **By how much:** ln gap per business party 2.00 (15 countries, range 1.86–2.13); bank tiers 2.70× apart (47 countries); medians C→C $463 → B→C $3,119 / C→B $3,229 → B→B $22,890. Rounded: 55% to whole units, 34% to 1 significant digit, 8% to 2, 3% to 3; a one-digit amount leads with 1 (45.9%) or 5 (26.2%) vs 18% / 9% under plain rounding.
  - **Does not apply:** currency has no effect of its own (≤ 1.4% within an account); bank tier is unrelated to bank size or speed (slow 47.8% vs 48.1%); romance payments are never rounded (2.2% whole vs 38.6%).
  - **Recipe:** `ln_amt = level[country] + 1*high_tier + 2*n_business + noise`
- **How we found it:** "Log gaps between party pairs inside each country; within-account contrasts for currency; rounding shares band by band."
- **Alternative tested:** "'Some currencies carry bigger payments': rejected; within one account, currency moves the amount by ≤ 1.4%."
- **Interpretation:** "Corporates move working-capital sums; private and wholesale banks handle bigger tickets; people pay round sums (1,000; 5,000) while invoices keep their cents. *Realistic direction; the exact e and e² steps and a fixed 38.5% rounding rate are artificial.*"
- **Chips:** `High` (formula, shares) · `Partial` (why 1 and 5: possibly a fixed list of "nice" amounts)
- **Evidence line:** `Evidence: 24_amount_staircase.png · 17_rounding_digits.png · out/20 (T19) · FINDINGS.md R8 · V4_FINDINGS.md V2, V3` · **Dash →** D5

### Slide 12 · Time & calendar (T4) · rubric 1.2 · TIME-1, TIME-2, TIME-3

- **Title:** `The calendar is hand-typed: 13 weekly quotas in whole units of 50,000 payments, fixed weekday weights and January clocks`
- **Charts:** primary `analysis/charts/22_weekly_units_local.png` (new, N5, local Monday weeks); secondary `analysis/charts/05_january_clocks.png`.
- **Rule card:**
  - **When:** every payment's timestamp.
  - **What:** (1) each local Monday-to-Sunday week gets a whole number of 50,000-payment units: 15, 10, 10, 17, 17, 15, 17, 24, 19, 10, 12, 15, 19 (= 200 units = 10,000,000). (2) weekday weights Mon 19 · Tue 17 · Wed 17 · Thu 18 · Fri 19 · Sat 3.5 · Sun 6.5%; weekends have their own hour curves. (3) local time = the route's first bank's country at its 1 January UTC offset.
  - **By how much:** every week within 0.3% of its whole unit count; weekday shares exact to 0.03 points; 26 of 26 countries on the January offset (AU +11, NZ +13 all summer); morning jump 07:00, peak 16:00–18:00; 07:00 holds 8.1% of weekday payments vs 4.4% Saturday, 3.6% Sunday.
  - **Does not apply:** no national holidays (4 July runs at 0.65 of normal in the US, UK and France alike); no Friday–Saturday weekends in the Gulf; no daylight saving.
- **How we found it:** "Counted payments per local week in 50,000-payment units; read each country's offset from its 07:00 jump and compared with its 1 January UTC offset (general time-zone knowledge, IANA, cited)."
- **Alternative tested:** "Holiday dips: rejected (the 4 July dip appears in every country). Daylight saving: rejected (AU and NZ keep summer offsets in May–July)."
- **Interpretation:** "Business-day rhythm and a quarter-end swell (the week of 19 June = 24 units) are *realistic*. Round weekly quotas and clocks frozen at January are *generator settings*."
- **Chips:** `High` · `Artificial settings`
- **Evidence line:** `Evidence: 22_weekly_units_local.png · 05_january_clocks.png · out/20 (T1, T2, T3) · DEEP_DIVE.md D4, D5` · **Dash →** D6

### Slide 13 · Parties & accounts (T4) · rubric 1.2, 1.4 · PTY-1, PTY-2, PTY-3 (+ TXT-1 one line)

- **Title:** `Account numbers decode to one alphabetical customer list: check digits = customer number mod 97 in 100% of 111,194 accounts`
- **Figure (7/12): account anatomy** (HTML, section 6.5 "anatomy"):

```
_FAKE_   DE   49   0037   00000000292310
prefix   country   check digits   bank no.   customer no.
         = BIC chars 5–6   = 292,310 mod 97 = 49 ✓   = BIC bank number   in DE block 286,304–297,023
```

  Under it: **KPI tiles (4):** `100%` "check digits = number mod 97 (111,194 accounts)" · `99.97%` "payee address country = block of 999,999 − number (36,296 payees)" · `73.6% vs 0.8%` "Chinese surnames when the address is CN vs only the bank" · `30.4% vs 17.7%` "repeat payments counted by person vs by account"
- **Rule card (5/12):**
  - **When:** all IBAN-style accounts (1,380,259; all 22 characters; country and bank match the BIC in 100%).
  - **What:** customer numbers are handed out in alphabetical country blocks (AE 16–1,595 … DE 286,304–297,023 … PK 782,349–813,612, no overlap); check digits = number mod 97; a payee's address country is the country whose block contains 999,999 − number, and the payee's name follows that country's language.
  - **By how much:** payees are people with accounts at several banks: 1,269,065 receive-only IBAN accounts are 219,319 people; two-thirds are home customers; a constant 20.2% of payments every week go to a one-off payee (20.17–20.30% in all 13 weeks).
  - **Does not apply:** accounts in non-IBAN countries (US, CN, JP, SG, HK, AU and others use plain account numbers, all-or-nothing by country) carry no check digits or customer block, so these rules are tested on IBAN-style accounts only. Sender and payee records are unrelated (party-type match 49.6% vs 45.2% by chance).
  - **Text fields (one line, TXT-1):** "`TOKENS` is the generator's fill-in template: token country = address country in 100% of 532,514 texts (→ D8)."
- **How we found it:** "Decoded the identifiers and tested each arithmetic rule on every account."
- **Interpretation:** "Real IBANs use mod-97 check digits (ISO 13616), here simplified to the customer number. People do bank in several places, *realistic*; 8 banks in 5 countries and the mirror address rule are *artificial*."
- **Chips:** `High` · `Artificial settings`
- **Evidence line:** `Evidence: out/20 (T11, T12, T21) · out/22 (M4, M5, M6) · HIDDEN_LAYER.md H1, H6 · no outside data used` · **Dash →** D7, D8
- **Do not** put `10_population_blocks.png` on this slide (outside data; dashboard only, labelled "calibration only").

### Slide 14 · Anomaly types (T4) · rubric 1.2, 3.2 · ANO-1…3, ERR-1…4

- **Title:** `Six anomaly labels, six recipes: two are caught from the row alone with ≥ 96% precision, two are invisible`
- **Left (7/12): recipes table** (19 px; columns *Label · n · Stamped on · Recipe · Fingerprint*):

| Label | n | Stamped on | Recipe | Fingerprint |
|---|---|---|---|---|
| Romance scam | 2,476 | customer (500 victims; 68% never pay otherwise) | 2–8 payments (equal odds), each aimed at a ×1.5 rising line, ~18 min, unrounded, consecutive rows in the first 24% of the file | copied route & duration; never swapped |
| CEO scam | 945 | payment, business senders only | amount drawn separately (median $26,650); 10% in a tight $3M–$11M cluster (median $5.66M) | new payee 99.8%, cross-border 98.7% |
| Account replacement | 649 | payment | a normal invoice amount (1.1× usual) paid to an account never seen before | payee account new (0% seen before) |
| Duplicate | 679 | payment | 2–5 identical copies within 2 h (185 groups), written as adjacent rows, all labelled | identical route & duration |
| Fat finger | 1,940 | payment | amount shifted by powers of ten in place (3 in 4 up) | none from the row; hides in normal spread |
| Customer recall (undocumented) | 317 | payment | random label at a flat 3.2–3.5 per 100k | none found in 14 tests |

- **Right (5/12):** `analysis/charts/14_detector_scorecard.png`
- **Footer line:** "Scams share one mule pool: 1,068 receiving accounts seen (33% used by 2+ scam types; ≈ 1,700–1,800 estimated by Chao1), placed by country, not wealth."
- **Interpretation (one line):** "Fraudsters escalate once trust is built (romance), spoof executives for big tickets (CEO) and reuse mule accounts; errors come from back-office races and decimal slips. *Artificial:* an 18-minute 'relationship' and victims with no other activity."
- **Chips:** `High` (romance, duplicates, account replacement, recall) · `Partial` (fat-finger factor, CEO cluster)
- **Evidence line:** `Evidence: 14_detector_scorecard.png · out/21 (T26, T27) · out/22 (M3, M11) · out/28 (I1–I5) · HIDDEN_LAYER.md H7` · **Dash →** D9, D10

### Slide 15 · Cause vs correlation: the scam-speed illusion (T5) · rubric **1.3**, 2.2 · ANO-5

- **Title:** `"Scams are 17× slower" is an illusion: compare scams with normal payments on the same banks and the gap disappears`
- **Left (7/12):** `analysis/charts/30_scam_speed_controls.png` (new, N15: dumbbell rows *raw → same sending bank → same receiving country & route length*).
- **Right (5/12): causal chain** (HTML, 4 boxes stacked, arrows; numbers from `07_scam_small_slow_banks.png`):
  1. Scam money lands at a **small bank**: 43% outside the top 10% of banks vs 8%
  2. **Small banks are slow banks**: 54% slow vs 11% of top-10% banks
  3. The route **includes a slow bank**: romance 71% vs 36% normal
  4. → **Long duration**, with no effect of the scam label itself
- **Alternative tested (box):** "*Alternative:* banks hold suspicious payments for review. *If true*, scams would be slow even on fast routes. *Observed:* on routes with no slow bank, romance takes 20 s vs 30 s for normal payments; matched on receiving country and route length, CEO scams take 741 s vs 674 s (slow share 61.3% vs 61.4%). **Rejected: bank size explains it.**"
- **Prediction check (2.2):** "Our explanation predicts something else we can see: money landing at small banks with no established relationship should rarely use the cover method. Observed: scams are Covered in 0.84% of non-direct payments vs 11.3% for normal ones, and 76.6% of scam multi-bank payments use bank pairs normal traffic never uses." ✓
- **Not fully explained (honest limit, `Open` chip):** "Even on bank pairs that normal traffic also uses, scams are Covered 2.5% vs 23.9%, so scam routes also follow a recipe of their own."
- **Chips:** `High`
- **Evidence line:** `Evidence: 30_scam_speed_controls.png · 07_scam_small_slow_banks.png · out/05, out/06 · out/20 (T24) · DEEP_DIVE.md D2` · **Dash →** D11
- **Speaker note:** "This is our favourite result because it is a negative one. The raw data says scams are 17 times slower. Compare like with like and the scam label adds nothing; the money simply lands at small, slow banks."

### Slide 16 · Economic reading: realistic vs artificial (T6) · rubric 2.1, 2.2

- **Title:** `Real banking logic, synthetic parameters: what 8 rules mean, and where the data departs from reality`
- **Table (columns *Rule · Real-world mechanism (interpretation) · Verdict*):**

| Rule | Real-world mechanism | Verdict |
|---|---|---|
| Duration = sum of bank delays | Straight-through processing at large banks vs manual/compliance queues at small ones | Realistic mechanism · fixed delays artificial |
| Currency & clock follow the route's first bank | Payments instructed via a subsidiary or treasury centre abroad | Realistic idea · random bank artificial |
| Conversions = currency borders | Each correspondent hop into a new currency zone books an FX leg (nostro/vostro) | Realistic |
| Cover method on hub banks' busiest pairs | Cover payments (separate funding message) where a standing arrangement exists | Realistic tendency · exact selection open |
| ×e² per business party, ×e per high-tier bank | Corporates move working-capital sums; private/wholesale banks carry bigger tickets | Realistic direction · exact steps artificial |
| 38.5% rounded, snapped to 1 or 5 | Round-number habit in personal payments; invoices keep cents | Realistic · fixed rate artificial |
| Hidden daily FX rate | An end-of-day reference rate per currency | Realistic idea · ±1.5% steps and drifting pegs artificial |
| Weekly quotas, January clocks | Business-day rhythm, quarter-end swell | Rhythm realistic · round quotas and frozen offsets artificial |

- **Box "Alternatives we weighed" (3 rows):**
  1. Scam slowness: *AML review holds* vs **small slow banks**. We prefer banks: the gap vanishes on matched routes (slide 15).
  2. Cover method: *the sender country's rules* vs **hub banks' relationships**. We prefer hubs: purity is 100% by bank pair vs 8% by sending bank and 57% by bank + receiver country.
  3. Round amounts: *rounded in USD* vs **rounded in their own currency**. We prefer own currency: after dividing by the day's rate, 38.7–38.8% of EUR/GBP/CHF amounts are whole, matching USD's 38.6%.
- **Footer (16 px):** "General industry knowledge only; no outside data is used as evidence (rubric 2.1)."
- **Evidence line:** `Evidence: slides 7–15 · HIDDEN_LAYER.md H8 · out/21 (T16) · Dash → D1–D10 "Interpretation" panels`

### Slide 17 · Negative results & what we could not explain (T6) · rubric 1.3, 2.3

- **Title:** `What the generator does not do: 10 hypotheses rejected with numbers, and 6 behaviours we could not fully explain`
- **Left (7/12): rejected table** (columns *Hypothesis · Test · Result*), 19 px:

| Hypothesis | Test | Result |
|---|---|---|
| Money moves in chains | Similar payment out within 24 h after vs before a receipt | 14.24% vs 14.19%: none |
| Standing orders / salaries | Repeat gaps; equal amounts | No 7/14/30-day peaks; repeats 0.0–0.1% |
| National holidays | Volume on 4 July by country | 0.65 in US, UK, FR alike: none |
| Gulf Friday–Saturday weekend | SA, AE, QA weekday shares vs UK | Identical: none |
| "Nesting" via a big bank in the same zone | First middle bank in sender's zone vs chance | 14.16% vs 14.19%: none |
| "…" hides a bank | Duration, conversions, amount with vs without "…" | Identical: hides nothing |
| Duration depends on hour, weekday or FX | Slow share by hour, weekday, conversions | Flat 28–30%: none |
| Text tokens reveal fraud | 7 token types and text length by label | Within noise: none |
| Fraud happens at night or weekends | Business-hours share by label | 0.53–0.57 vs 0.56: none |
| Scam rate is a wealth effect (120×) | Scams per head by wealth third (in-data) | 88 / 108 / 97 per 10,000: flat |

- **Right (5/12):**
  - **Partly right: mechanism confirmed, size estimated** (`Partial` chips): fast bank adds ~7 s (not 2 s) · route bank imposes its currency 7.3–8.1× (not 8.5–9×) · mule pool ≈ 1,700–1,800 (not 1,360) · fat finger "×10^k, five equal options" consistent but unprovable per payment · CEO $5.7M group is a tight cluster, not one fixed amount.
  - **Could not explain** (`Open` chips): the exact fat-finger factor of each payment (no correct twin is kept: 0 of 7,006) · what triggers a customer recall · exactly which bank pairs are Covered · why each week has its quota · the exact slow-bank delay law · why one-digit amounts snap to 1 and 5.
- **Evidence line:** `Evidence: DEEP_DIVE.md D10 · VALIDATED_RANKING.md Part 2 · V4_FINDINGS.md V7 · out/18 (wealth thirds) · Dash → D11`

### Slide 18 · Conclusion (T7) · rubric 1.5, 4.1, 2.3

- **Title:** `A handful of ordered, simple rules rebuild all 20 fields, and we mark which are certain and which are estimates`
- **Left (6/12): confidence ladder** (HTML; 3 tiers, each a list with chips):
  - `High`: order of steps · duration sum · scam-speed illusion · account identities · hidden FX rate · hand-typed calendar · amount formula · route constants · romance recipe · negative results
  - `Partial`: slow-bank delay law · which pairs are Covered · fat-finger factor · CEO big-ticket cluster · the 1/5 rounding snap
  - `Open`: customer-recall trigger · weekly quota choice
- **Right (6/12): "What it's worth"** (3 short blocks):
  1. **For Swift's data team:** the recipe is a test suite for the generator; it flags settings that break realism (pegged currencies drifting 13–14%, frozen January clocks).
  2. **For fraud operations:** duplicates and romance scams are detectable from the payment message alone (≥ 96% precision); fat fingers and recalls need customer history.
  3. **For anyone using this data:** compare anomalies with payment-weighted baselines and link payees by person, or you will report artefacts.
- **Closing line (30 px, primary ink, full width):** the headline from section 3.1.
- **Speaker note:** "If you remember one thing: the payments come off an assembly line, and we have the blueprint, including the parts we are not sure about."

### Slide 19 · References, tools & AI disclosure (T6) · rubric 3.4

- **Title:** `References, tools and disclosures`
- **Columns:** (1) APA references (Appendix A; verify each before export), (2) Tools: Python 3, DuckDB, matplotlib, pytz, Excel *not* used; scripts `analysis/00–31`, (3) AI disclosure: "Generative AI assisted with code drafting and wording. Every number was produced by our scripts on Swift's data and re-checked by the team." *(List the exact AI tools the team used.)* (4) Data compliance: only Swift's dataset as evidence; outside facts = calibration only; dataset never shared or committed. (5) Contributions: who did what (CK, ZX, JN, Shawn) *(confirm)*.
- **Logo:** Swift logo, small, with `Case partner` label.

---

## 6. Design system (apple-design applied)

### 6.1 Principles → decisions

| apple-design principle | Decision for this deck |
|---|---|
| **Purpose** (decide what not to build) | Print-first. Motion only where it aids navigation or focus. No decorative transitions or entrance animations of content |
| **Simplicity, not minimalism** | One point per slide. The rule card always sits left and the evidence right, so the common path is title → rule → chart. Detail lives one level deeper (the dashboard) |
| **Familiarity** | Keynote-style controls (← → Space Esc). Standard chart forms only. Chips mean the same thing everywhere |
| **Agency + forgiveness** | Navigate by keyboard, click, swipe, jump-to-number or overview grid. Esc always leaves any overlay. Nothing is destructive, so nothing needs a confirmation |
| **Flexibility** | Works offline from `file://` or a local server, on a projector, a laptop and in print. Honours reduced motion, reduced transparency and increased contrast. Letterboxes to any aspect ratio |
| **Responsibility** | Observation and interpretation are styled differently; confidence is always visible; no outside data passed off as evidence |
| **Craft** | 8-pt spacing grid; size-specific tracking; the slide surface equals the chart surface (`#fcfcfb`) so PNGs sit seamlessly; compositor-only animation |
| **Delight** | The intended feeling is *calm confidence*: rigorous, honest, unhurried. Delight comes from fluid, interruptible navigation, never from decoration |
| **Wayfinding** | Act breadcrumb + `08 / 19` counter + progress segments on every slide (HUD live; printed footer in PDF) |

### 6.2 Tokens (`shared/tokens.css`)

The light theme is canonical (PDF + projector). Values are the dataviz reference palette, validated for this project:

- Blue/orange categorical pair passes every gate (light: CVD ΔE 24.7, normal-vision ΔE 33.6, both ≥ 3:1).
- Adding aqua as a third slot passes all-pairs (worst CVD ΔE 9.2). On the light surface aqua is 2.74:1, so it needs direct labels or a table.
- Baseline gray `#b9b8b2` is 1.94:1 on the surface, so baseline marks always carry direct value labels.
- Secondary ink is 7.73:1; muted ink is 3.50:1 (axis ticks and decoration only, never information).

```css
/* shared/tokens.css: light theme is canonical (PDF and projector) */
:root {
  color-scheme: light;

  /* Surfaces */
  --surface:        #fcfcfb;  /* slide + chart surface (matches every PNG chart) */
  --plane:          #f4f4f1;  /* cards that must separate from the surface (no PNG inside) */
  --letterbox:      #1d1d1f;  /* screen only, around the scaled slide */
  --scrim:          rgba(11, 11, 11, 0.38);

  /* Ink (text never wears series colour) */
  --ink-1:          #0b0b0b;  /* 19.2:1 primary */
  --ink-2:          #52514e;  /* 7.7:1  secondary: captions, evidence lines */
  --ink-3:          #898781;  /* 3.5:1  muted: axis ticks, decoration only */
  --hairline:       #e1e0d9;  /* gridlines, dividers */
  --axis:           #c3c2b7;
  --border:         rgba(11, 11, 11, 0.10);

  /* Data roles (fixed meaning across deck and dashboard) */
  --finding:        #2a78d6;  /* series 1: the rule, the finding, the accepted model */
  --contrast:       #eb6834;  /* series 2: anomaly / scam / rejected model */
  --third:          #1baf7a;  /* series 3: only with direct labels */
  --baseline:       #b9b8b2;  /* comparison group / normal payments (needs labels) */

  /* Status: confidence only, always with icon + label */
  --conf-high:      #0ca30c;  /* High confidence */
  --conf-partial:   #fab219;  /* Mechanism confirmed, size estimated */
  --conf-open:      #898781;  /* Open */
  --conf-rejected:  #d03b3b;  /* Rejected (tested) */

  /* Type: system font first (apple-design) */
  --font: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI Variable Text", "Segoe UI", system-ui, sans-serif;
  --font-mono: ui-monospace, "SF Mono", "Cascadia Mono", Consolas, monospace;

  /* Spacing: 8-pt grid */
  --s1: 8px; --s2: 16px; --s3: 24px; --s4: 32px; --s5: 48px; --s6: 64px; --s7: 96px; --s8: 128px;

  /* Radii */
  --r-chip: 999px; --r-card: 20px; --r-tile: 16px; --r-small: 10px;

  /* Materials (live only; print falls back to solid) */
  --material-hud: rgba(252, 252, 251, 0.72);
  --material-hud-edge: rgba(255, 255, 255, 0.55);
  --blur-hud: blur(20px) saturate(180%);

  /* Motion (apple-design: damping ratio + response, not durations) */
  --spring-nav-damping: 1;   --spring-nav-response: 0.38;  /* keyboard / click */
  --spring-flick-damping: 0.86;                            /* only after a flick */
  --spring-zoom-damping: 1;  --spring-zoom-response: 0.32; /* chart zoom (FLIP) */
  --press-scale: 0.97; --press-ms: 100ms;
  --fade-ms: 180ms;          /* reduced-motion cross-fade */
}

@media (prefers-reduced-transparency: reduce) {
  :root { --material-hud: #fcfcfb; --blur-hud: none; }
}
@media (prefers-contrast: more) {
  :root { --ink-2: #2f2e2b; --border: rgba(11, 11, 11, 0.35); --hairline: #b9b8b2; }
}
```

### 6.3 Typography (px on the 1920 × 1080 canvas)

Size-specific tracking: negative as size grows, slightly positive when small. Leading tightens as size grows.

| Role | Size / line-height | Weight | Tracking | Use |
|---|---|---|---|---|
| Display | 96 / 1.02 | 700 | −0.03em | Slide 1 title |
| Title | 52 / 1.10 | 700 | −0.02em | Every slide title (takeaway sentence, max 2 lines, max-width 1560 px) |
| Heading | 30 / 1.20 | 600 | −0.01em | Card headings, act names |
| Body L | 26 / 1.40 | 400 | 0 | Statements (slides 2, 4, 18) |
| Body | 22 / 1.45 | 400 | 0 | Rule cards, interpretation |
| Body S | 19 / 1.40 | 400 | +0.005em | Tables, rule fields, tile captions |
| Caption | 16 / 1.35 | 400 | +0.01em | Evidence lines, chart captions only |
| Eyebrow | 18 / 1.30 | 600 | +0.02em | Act, feature group, chip text |
| Figure | 64–88 / 1.00 | 700 | −0.02em | KPI values (proportional figures, never `tabular-nums`) |
| Table numbers | as table | 400 | 0 | `font-variant-numeric: tabular-nums` (numbers align in columns) |

- Minimum information-bearing size is **19 px** (it renders at ≈ 13.5 px when the PDF is fitted to a 1366 px laptop screen). 16 px is for evidence lines only.
- Emphasis comes from weight, not colour; italics only for "interpretation" phrasing inside a sentence.
- Numbers: thin space or comma grouping (10,000,000); ± and × as real glyphs; minus sign `−` (U+2212), not hyphen.

### 6.4 Layout grid and slide templates

- **Canvas** 1920 × 1080. **Margins**: 96 left and right, 72 top, 64 bottom. **12 columns**, 32 px gutters → column 114.67 px.
- **Zones:** header (eyebrow at y = 72, title from y = 104, ends ≤ 248) · content (y = 272 → 968) · footer (y = 984 → 1016: evidence line left, act breadcrumb + `08 / 19` right).

```
T4 · Feature slide (slides 7–14)
┌──────────────────────────────────────────────────────────────────────────┐
│ II · The recipe — Routing behaviour                           (eyebrow) │
│ Takeaway title, one sentence with a number and a baseline     (52 px)   │
├────────────────────────────┬─────────────────────────────────────────────┤
│ RULE CARD (cols 1–5)       │ PRIMARY EVIDENCE (cols 6–12)                │
│ When / What / By how much  │ PNG 995 × 556 on --surface                  │
│ Does not apply / Recipe    │                                             │
│ How we found it            ├─────────────────────────────────────────────┤
│ Alternative tested         │ KPI tiles ×3  or  secondary chart           │
│ Interpretation  [chips]    │                                             │
├────────────────────────────┴─────────────────────────────────────────────┤
│ Evidence: … · n = …                     II · The recipe ▸ 08 / 19 · D2 → │
└──────────────────────────────────────────────────────────────────────────┘
```

| Template | Used on | Structure |
|---|---|---|
| T1 Title | 1 | Display title left-aligned at 40% height; team line; logo bottom-left |
| T2 Statement | 2 | Title + 3 equal cards + full-width figure band + plain-English line |
| T3 Process | 4 | Title + horizontal 6-step flow + "why simple" box + tools line |
| T4 Feature | 7–14 | Rule card left (5 col), evidence right (7 col), KPIs or second chart under |
| T5 Evidence-led | 5, 15 | Chart left (7 col), argument cards right (5 col) |
| T6 Table | 3, 6, 16, 17, 19 | Title + 1–2 tables (+ side panel) |
| T7 Conclusion | 18 | Two halves + full-width closing line |

### 6.5 Components (`shared/components.css`)

**Rule card.** A flat card on `--surface` with a `--border` hairline ring, radius 20, padding 32. Fields are labelled with 18 px eyebrows in `--ink-2`.

```html
<article class="rule-card" data-rule="DUR-1" data-confidence="high">
  <header>
    <span class="rule-id">DUR-1</span>
    <span class="chip chip--high"><svg class="i-check" aria-hidden="true"></svg>High confidence</span>
    <span class="chip chip--label">Realistic mechanism · artificial parameters</span>
  </header>
  <dl class="rule-fields">
    <dt>When</dt><dd>…</dd>
    <dt>What changes</dt><dd>…</dd>
    <dt>By how much</dt><dd>…</dd>
    <dt>Does not apply</dt><dd>…</dd>
    <dt>Recipe</dt><dd><code>…</code></dd>
  </dl>
  <p class="method"><b>How we found it.</b> …</p>
  <p class="alt"><b>Alternative tested.</b> …</p>
  <aside class="interp"><span class="interp-label">Interpretation</span> …</aside>
</article>
```

**Observation vs interpretation (rubric 2.2, 3.2).** Observed facts are plain text. Interpretation sits in `.interp`: a 2 px `--axis` left rule, 16 px inset, label "Interpretation" in eyebrow style. Estimates carry a small `est.` chip (outline, `--ink-2`). Outside facts carry `Calibration only · cited` (outline chip with an info icon).

**Chips.** 999 px radius, 18 px text in `--ink-1`, and a 10 px status dot or 14 px icon. Text never takes the status colour. Icons are inline SVG (check, half-circle, question mark, cross, info); no emoji, because emoji render inconsistently in PDFs.

| Chip | Dot / icon | Text |
|---|---|---|
| `chip--high` | `--conf-high` + check | High confidence |
| `chip--partial` | `--conf-partial` + half-circle | Mechanism confirmed · size estimated |
| `chip--open` | `--conf-open` + question | Open |
| `chip--rejected` | `--conf-rejected` + cross | Rejected (tested) |
| `chip--label` | none (outline) | Realistic / Artificial / Realistic mechanism · artificial parameters |

**KPI tile** (dataviz stat-tile contract). Label in sentence case without a colon; value 64 px semibold-bold with proportional figures; a comparison line ("vs 8% normal") in `--ink-2`. Exactly one **hero figure** per slide at most (slide 2's tally, slide 5's +15.9).

**Chart frame.** `<figure class="chart">` holding the `<img>` (with `alt` = the chart's takeaway sentence + key numbers), then a `<figcaption>` (16–19 px). There is no border around PNG charts, because their own surface equals the slide surface.

**Tall segmented bar** (slide 2): height 28 px, 4 px corners, a 2 px surface gap between parts, numbers inside parts that fit (white text on blue/critical, near-black on warning and gray), legend below in block order.

**Flow diagram** (slides 4, 7, 15). Numbered circles of 32 px in `--finding`, hairline connectors, step text in `--ink-1`/`--ink-2`. A highlighted step gets a `--plane` background.

**Anatomy** (slide 13). Monospace segments at 40 px with gaps; under each, a 19 px label and a 16 px proof line; a check icon on verified arithmetic.

**Tables.** 19 px, `tabular-nums` on numeric columns, hairline row dividers (no zebra), header in eyebrow style, first column `--ink-1` 600 weight.

### 6.6 Chart rules (rubric 4.3 + dataviz)

- One point per chart; the chart's own title states the takeaway. **Bars always start at zero**; dot plots and lines may use a fitted range with a labelled axis.
- Colour by role, never decoration: blue = the finding, orange = anomaly or rejected model, gray = baseline. Text stays in ink tokens.
- ≤ 2 charts per slide. A second chart is a different point, never a different view of the same one.
- Every chart has an evidence line (chart file · calculation · n). Every PNG has meaningful `alt` text.
- PNGs are placed at ≤ 100% of native width (1428 px) to stay crisp; typical placement is 995 px wide.

### 6.7 Iconography

Six inline SVG icons drawn on a 24 px grid with a 1.75 px stroke and round caps: check, half-circle, question, cross, info, arrow-right. Draw them in `--ink-2` unless inside a chip dot.

### 6.8 Swift logo usage

- Use only on slides 1 and 19, at 40 px tall, labelled `Case partner`. It marks the case partner and does not imply endorsement.
- The file has a white background. On `--surface`, apply `mix-blend-mode: multiply` so the white disappears. Never recolour, outline, stretch or place it on dark or photographic backgrounds.
- Keep a clear space of at least the height of the "S" around the logo.

---

## 7. Motion & interaction (live presentation only)

**Rule zero:** none of this affects the PDF. In print mode all motion is off and every slide is static (section 8.5). Priority **P1**, except where marked P2. The deck must be complete and correct without it.

### 7.1 Navigation model

All slides sit in one horizontal **track**. Track position `x = −index × slideWidth` (in screen pixels, after scaling). One critically damped spring drives `x`. This gives, for free, the behaviours the apple-design skill asks for:

| Behaviour | Implementation | apple-design section |
|---|---|---|
| **Instant response** | Keydown and pointerdown act immediately: no debounce, no transition delay, no queue | §1 Response |
| **Interruptible** | Pressing → three times quickly retargets the same spring from its *current* value and velocity; input is never locked | §3 Interruptibility |
| **Spatial consistency** | Next slide enters from the right, previous from the left; going back reverses the path exactly | §7 |
| **1:1 drag** | Pointer drag moves the track glued to the pointer (respect the grab offset) after 10 px of horizontal hysteresis, with `setPointerCapture` | §2, §10 |
| **Velocity handoff** | At release, the spring starts with the pointer's release velocity (px/s) | §5 |
| **Momentum projection** | Target = nearest slide to `x + project(v)`, clamped to ±1 slide from where the drag began (one flick = one slide) | §6 |
| **Rubber-banding** | Past the first or last slide, the overshoot is resisted with `rubberband(overshoot, width, 0.55)` and springs back | §9 |

| Interaction | Damping ratio | Response |
|---|---|---|
| Keyboard / click / number-jump | 1.0 | 0.38 s |
| Drag release, \|v\| < 600 px/s | 1.0 | 0.38 s |
| Drag release, \|v\| ≥ 600 px/s (flick; momentum earned) | 0.86 | 0.38 s |
| Chart zoom open / close (FLIP) | 1.0 | 0.32 s |
| Overview zoom out / in (P2) | 1.0 | 0.40 s |

### 7.2 Controls

| Input | Action |
|---|---|
| → · PageDown · Space · click on the right half · swipe left | Next slide |
| ← · PageUp · Shift+Space · click on the left half · swipe right | Previous slide |
| Home / End | First / last |
| Digits + Enter | Jump to slide n |
| G or Esc (on a slide) | Overview grid (P2) |
| Enter or click on a chart | Chart zoom; Esc, click or scrim closes |
| N | Speaker notes sheet (P2) |
| F | Fullscreen (`requestFullscreen`) |
| P | Print preview (`?print=1`) |

Presentation clickers send PageUp/PageDown, so those must work.

**HUD** (bottom, centred, 56 px tall, radius 999): translucent material (`background: var(--material-hud); backdrop-filter: var(--blur-hud)`) with a bright 1 px top edge (`--material-hud-edge`). Contents: prev/next buttons, the act breadcrumb, `08 / 19` in `tabular-nums`, and progress segments grouped by act.
- The HUD auto-hides after 2.5 s without pointer movement (opacity 0 over 160 ms) and returns instantly on pointer move. Hiding is a fade, not a slide, because it is non-spatial.
- Buttons: `:active { transform: scale(var(--press-scale)); transition: transform var(--press-ms) ease-out }`. Highlight on pointerdown, commit on pointerup, cancel if the pointer leaves the button by more than 10 px.

**Chart zoom** (P1). Clicking a chart opens it larger. It uses FLIP from the chart's own rect (transform-origin at the source) to a centred rect fitting 90 vw × 86 vh.
- x, y and scale are driven by three independent springs (decomposed, so they never desync).
- The scrim (`--scrim`) fades in together with the motion ("dim to focus", because the zoom is modal).
- Closing returns along the same path to the source rect. A second click mid-flight reverses from the current presentation value.

**Overview grid** (P2). The current slide shrinks into its cell of a 5 × 4 grid (FLIP, origin anchored at the slide), and the other cells fade in. Choosing a cell expands that slide from its cell. Esc returns to the current slide along the same path.

**Speaker notes** (P2). A non-modal bottom sheet (no scrim, since presenting continues). Translucent, it slides up from the bottom and dismisses back down along the same path. It holds the `.notes` text of the current slide.

### 7.3 `shared/motion.js` (classic script, exposes `window.DD.motion`)

```js
/* shared/motion.js: spring, projection, rubber-band (apple-design §3–§9). No dependencies. */
(function () {
  const DD = (window.DD = window.DD || {});
  const prefersReduced = () => matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Spring in Apple's terms: dampingRatio (1 = critically damped) and response (seconds).
  // k = (2π / response)², c = 4π · ζ / response, for unit mass. Retargets from the CURRENT
  // value and velocity, so every animation is interruptible.
  function createSpring({ value = 0, dampingRatio = 1, response = 0.38, onUpdate, onRest } = {}) {
    let x = value, v = 0, target = value, zeta = dampingRatio, resp = response, raf = 0, last = 0;
    function frame(t) {
      const dt = Math.min(0.032, Math.max(0.001, (t - last) / 1000)); last = t;
      const k = (2 * Math.PI / resp) ** 2, c = (4 * Math.PI * zeta) / resp;
      v += (-k * (x - target) - c * v) * dt;   // semi-implicit Euler: stable at display rate
      x += v * dt;
      if (Math.abs(v) < 1 && Math.abs(x - target) < 0.1) { x = target; v = 0; raf = 0; onUpdate?.(x, v); onRest?.(x); return; }
      onUpdate?.(x, v);
      raf = requestAnimationFrame(frame);
    }
    return {
      get value() { return x; },
      get velocity() { return v; },
      to(next, opts = {}) {                       // interruptible retarget
        target = next;
        if (opts.velocity !== undefined) v = opts.velocity;   // velocity handoff (px/s)
        if (opts.dampingRatio) zeta = opts.dampingRatio;
        if (opts.response) resp = opts.response;
        if (prefersReduced()) { x = target; v = 0; onUpdate?.(x, 0); onRest?.(x); return; }
        if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); }
      },
      jump(next) {                                // 1:1 tracking during a drag
        cancelAnimationFrame(raf); raf = 0; x = target = next; v = 0; onUpdate?.(x, 0);
      },
      stop() { cancelAnimationFrame(raf); raf = 0; v = 0; }
    };
  }

  // Apple's momentum projection (Designing Fluid Interfaces): where a flick would come to rest.
  const project = (velocity, decelerationRate = 0.998) =>
    (velocity / 1000) * decelerationRate / (1 - decelerationRate);

  // Progressive resistance past a boundary.
  const rubberband = (overshoot, dimension, constant = 0.55) =>
    (overshoot * dimension * constant) / (dimension + constant * Math.abs(overshoot));

  // Release velocity from the last ~100 ms of pointer samples [{x, t}].
  function releaseVelocity(samples) {
    const now = samples[samples.length - 1];
    const old = samples.find(s => now.t - s.t <= 100) || samples[0];
    const dt = (now.t - old.t) / 1000;
    return dt > 0 ? (now.x - old.x) / dt : 0;
  }

  DD.motion = { createSpring, project, rubberband, releaseVelocity, prefersReduced };
})();
```

**Paging logic in `deck.js`** (sketch):

```js
const W = () => slideWidthOnScreen();              // 1920 * scale
const track = DD.motion.createSpring({ onUpdate: x => trackEl.style.transform = `translate3d(${x}px,0,0)` });
function go(i, opts = {}) {                         // keyboard, HUD, jump
  index = Math.max(0, Math.min(count - 1, i));
  track.to(-index * W(), { dampingRatio: 1, response: 0.38, ...opts });
  announce(index); syncHash(index); updateHUD(index);
}
// drag: pointerdown → record start; pointermove → after 10 px horizontal hysteresis, capture and
// track.jump(startX + dx) with rubberband() past the ends; pointerup → v = releaseVelocity(samples):
//   const projected = -(track.value + DD.motion.project(v)) / W();
//   const target = clamp(Math.round(projected), startIndex - 1, startIndex + 1);
//   go(target, { velocity: v, dampingRatio: Math.abs(v) >= 600 ? 0.86 : 1 });
```

### 7.4 Reduced motion, transparency, contrast

- `prefers-reduced-motion: reduce`: the track does not slide. Slides swap with a 180 ms opacity cross-fade, there is no rubber-banding (a hard clamp), and zoom and overview use fades. Opacity changes that aid comprehension stay.
- `prefers-reduced-transparency: reduce`: the HUD and sheets become solid `--surface` with a hairline border.
- `prefers-contrast: more`: stronger ink-2, borders and hairlines (tokens above).
- Never animate brightness jumps; there is no dark theme in the deck.

### 7.5 Accessibility

- Each slide is `<section class="slide" role="group" aria-roledescription="slide" aria-label="8 of 19: Routing behaviour">`. Non-current slides get `inert`, so focus and the screen reader stay on the current one.
- A visually hidden `aria-live="polite"` region announces the slide title on change.
- Visible focus ring: 3 px `--finding`, outline offset 3 px.
- Every chart image has `alt` stating its takeaway and key numbers. Tables use real `<table>` markup with `<th scope>`.

---

## 8. Engineering

### 8.1 Files

```
presentation/
  index.html        # 19 <section class="slide"> + HUD + live region; no external requests
  deck.css          # layout, templates, print rules (imports ../shared/tokens.css, components.css)
  deck.js           # scaling, navigation, drag, keyboard, hash sync, zoom, print mode
shared/
  tokens.css        # §6.2
  components.css    # §6.5
  motion.js         # §7.3
  assets/swift-logo.png
analysis/charts/    # PNG evidence (do not move; referenced as ../analysis/charts/…)
submission/         # exported PDFs
```

- Use classic `<script src>` (not ES modules) so the deck opens from `file://` and headless Chrome/Edge can print it. Load order: `../shared/motion.js`, then `deck.js`, both with `defer`.
- No web fonts and no CDN, so it works offline at the venue.

### 8.2 HTML skeleton

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Swift Datathon 2026 — DDoS 2.0</title>
  <link rel="stylesheet" href="../shared/tokens.css">
  <link rel="stylesheet" href="../shared/components.css">
  <link rel="stylesheet" href="deck.css">
  <script src="../shared/motion.js" defer></script>
  <script src="deck.js" defer></script>
</head>
<body>
  <main class="stage" aria-label="Slide deck">
    <div class="track">
      <section class="slide t1" id="s1" aria-roledescription="slide" aria-label="1 of 19: Title"> … </section>
      <!-- s2 … s19 -->
    </div>
  </main>
  <nav class="hud" aria-label="Slide navigation"> … </nav>
  <div class="sr-only" aria-live="polite" id="announce"></div>
</body>
</html>
```

Each slide's speaker note lives inside it as `<aside class="notes" hidden>…</aside>` (never printed).

### 8.3 Screen scaling

`deck.js` sets `--scale = min(innerWidth / 1920, innerHeight / 1080)` on resize. `.slide` stays 1920 × 1080 and is scaled by `transform: scale(var(--scale))`, centred in a letterboxed `.stage` (`background: var(--letterbox)`). Fonts and layout never reflow, so the screen equals the PDF.

### 8.4 Print mode on screen

`?print=1` adds `class="print-preview"` to `<html>`: it stacks all slides vertically at scale 1, hides the HUD and shows page edges. Use it for QA before export.

### 8.5 Print CSS

```css
@page { size: 1920px 1080px; margin: 0; }
@media print {
  html, body { background: var(--surface); }
  .hud, .notes, .zoom-layer, .overview, #announce { display: none !important; }
  .stage, .track { position: static !important; transform: none !important; display: block; }
  .slide { position: relative; transform: none !important; width: 1920px; height: 1080px;
           overflow: hidden; break-after: page; }
  .slide:last-child { break-after: auto; }
  * { -webkit-print-color-adjust: exact; print-color-adjust: exact;
      animation: none !important; transition: none !important; }
}
```

The printed footer on each slide (act breadcrumb + `08 / 19` + evidence line) is part of the slide markup, so it appears in the PDF even though the HUD does not.

### 8.6 PDF export (Windows)

Edge is present on every Windows 11 machine; Chrome works the same way.

```powershell
& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=10000 --print-to-pdf="D:\Projects\UMDAC Datathon 2026 Deck\submission\DDoS2.0_SlideDeck.pdf" "file:///D:/Projects/UMDAC%20Datathon%202026%20Deck/presentation/index.html"
```

Alternative: open the deck, press Ctrl+P, choose **Save as PDF**, margins **None**, tick **Background graphics**. The CSS `@page` sets the size.

After export, check: 19 pages, each 1920 × 1080, fonts embedded, charts sharp at 200% zoom, file < 15 MB, no blank trailing page.

### 8.7 Local server

The current `.claude/launch.json` serves only `presentation/`, which cannot reach `../shared` or `../analysis/charts`. Replace it so it serves the repository root:

```json
{
  "version": "0.0.1",
  "configurations": [
    { "name": "deck-and-dashboard", "runtimeExecutable": "python",
      "runtimeArgs": ["-m", "http.server", "8765"], "port": 8765 }
  ]
}
```

Then open `http://localhost:8765/presentation/` and `http://localhost:8765/dashboard/`.

---

## 9. Chart work required before the build

### 9.1 Status of the existing charts (`analysis/charts/`)

| Chart | Status | Used on | Action |
|---|---|---|---|
| 01 delay prediction | OK | Slide 5 | None |
| 02 delay steps | OK | Slide 9 | None |
| 03 weekly levels | **Superseded**: UTC weeks deviate up to 0.87% from whole units, while the validated claim uses local Monday weeks (≤ 0.3%) | (none) | Use new chart 22 |
| 04 hidden FX rate | **Defect**: last point (31 Jul, partial day) drops 7.7%, breaking the ±1.5% rule it illustrates | Slide 10 | Regenerate ending 30 Jul (9.2) |
| 05 January clocks | OK (cite IANA time zones as general knowledge) | Slide 12 | None |
| 06 romance growth | OK | Dashboard D9 | None |
| 07 scam small/slow banks | OK | Slide 15 (numbers in chain) | None |
| 08 fat-finger shift | OK, label `Partial` | Dashboard D10 | None |
| 09 round-number digits | **Defect**: subtitle "$1,000 to $9,000" renders as math text "1,000to9,000" | Dashboard D5 (optional) | Escape `$` (9.2) |
| 10 population blocks | **Outside data** (populations typed from memory) | Dashboard D7 only, labelled "calibration only" | Verify vs UN WPP 2022 and cite, or omit |
| 11 wealth chain | OK; "wealth" = typical payment size (in-data proxy); population = customer-block size (in-data) | Dashboard D7 (optional) | Caption the proxies |
| 12 scam by wealth | **Do not use as a finding** (the team doc rejects the wealth reading) | Dashboard D11, labelled "tempting reading, rejected" | Pair with chart 28 |
| 13 who decides | OK | Slide 7 | None |
| 14 detector scorecard | OK | Slide 14 | None |
| 15 consumer evening | OK | Dashboard D6 (optional) | None |
| 16 route model test | **Defect**: truncated y-axis on bars (5.985M–6.015M), which the rubric lists as misleading | Slide 8 | Redraw as a dot plot (9.2, N1) |
| 17 rounding digits | **Defect**: subtitle cut off at the right edge | Slide 11 | Shorten the subtitle (9.2) |
| 18 romance unrounded | OK | Dashboard D9 | None |
| 19 slow-bank gamma | OK, label `Partial` | Slide 5 (cited), D3 | None |
| 20 covered by partner rank | OK, label `Partial` | Dashboard D2 | None |
| 21 injection level | Minor: the symlog axis draws the romance "0" bar out to 10⁰ | Dashboard D1 | P2: draw a 0 marker instead of a bar |

### 9.2 `analysis/31_charts_v5.py` (no dataset needed)

`30_charts_v4.py` imports the database (chart 19), so it cannot be re-run without the 1.26 GB Parquet file. The fixes and new charts go in a new script that uses only `out/chart_data.json` and numbers transcribed from `analysis/out/*.txt`. Each array carries a comment naming its source table.

Start the script by copying the style block (`BLUE … LINE`, `rcParams`, `fig()`, `save()`) from `12_charts.py` lines 1–20 unchanged, so every chart matches.

Fixes (overwrite the file names, since these are bug fixes and git keeps the history):

| File | Fix |
|---|---|
| `04_hidden_fx_rate.png` | Plot `D["fx"][:-1]` (ends 2023-07-30); label the end value `1.205`; subtitle: "USD per 1 EUR used by the generator, read off the daily spike at exactly 100,000 EUR. One rate per day; 31 Jul (partial day) excluded." |
| `09_round_number_digits.png` | Subtitle: `"USD payments of exactly \\$1,000 to \\$9,000: count by leading digit. A fair spread would be flat."` (escaped dollars) |
| `16_route_model_test.png` | **Dot plot.** x = distance from the observed Direct count in SE (SE = 1,549). Dots: observed 0 (`INK`), 1/e model −1.85 (`BLUE`), 40% model −5.17 (`ORANGE`). Light gray band from −2 to +2 labelled "within 2 SE". Direct labels with counts (6,008,014 · 6,005,145 · 6,000,000). Title "With round constants, 1/e lands within 2 SE of the observed Direct count; 40% misses by 5.2 SE". Source `out/23_route_model_test.txt` |
| `17_rounding_digits.png` | Subtitle ≤ 100 characters: "One-significant-digit USD amounts by leading digit, vs plain rounding of the unrounded amounts." Data is already hard-coded in `30_charts_v4.py` lines 34–42 |

New charts used by the deck (the full list, including dashboard-only charts, is in `DASHBOARD_SPEC.md` §6.2):

| File | Form | Data (source) | Title |
|---|---|---|---|
| `22_weekly_units_local.png` (N5) | Columns in units of 50,000 (y 0–26), hairline gridlines at every whole unit, unit count labelled on each column (the labels *are* the recovered settings) | 14.98, 9.992, 10.01, 17, 17.01, 14.99, 17.03, 24.02, 19, 9.971, 11.99, 15.01, 19 for weeks from 1 May to 24 Jul (`out/20` T1, local Monday weeks; edge weeks of 10 and 122 payments dropped) | "Each week gets a whole number of 50,000-payment units: 13 quotas, all within 0.3%" |
| `24_amount_staircase.png` (N8) | Dots on a log₁₀ axis ($100 → $100k), steps joined by a 2 px line, ratio annotations between steps | C→C 463 · B→C 3,119 · C→B 3,229 · B→B 22,890 (`FINDINGS.md` R8); ratios ×6.7 and ×7.3; within-country ln gap 2.00 (range 1.86–2.13, 15 countries) | "Each business party multiplies the typical amount by about e² (7.4×): $463 → $3,119 → $22,890" |
| `30_scam_speed_controls.png` (N15) | Dumbbell rows on a log₁₀ seconds axis: scam dot (`ORANGE`) vs normal dot (`GRAY`), 3 scam types × 3 comparisons | Raw (all normal = 56 s): CEO 741, AR 571, Romance 1,148 (`out/05`). Same sending bank: CEO 740 vs 43, AR 571 vs 42, Romance 1,148 vs 224 (`out/06`). Same receiving country & route length: CEO 741 vs 674, AR 571 vs 709, Romance 1,148 vs 415 (`out/06`). Annotate the romance row: "closes once routes are matched bank for bank (DEEP_DIVE D2)" | "Compare like with like and the scam 'slowness' disappears: CEO 17× → 1.1×, account replacement 14× → 0.8×" |

Run with `cd analysis && python 31_charts_v5.py` (matplotlib + Segoe UI). Then visually check each PNG for label collisions and overflow (dataviz step 7).

---

## 10. Number hygiene

### 10.1 Never print these (superseded or wrong)

| Do not use | Use instead | Why |
|---|---|---|
| "40% per slot and 1-in-8 masks" as the exact rule | 1/e per visible bank, 5% per link, 5% extension (or the fitted 0.3993 / 0.1251) | Round 40% misses Direct by 5.2 SE |
| ~5–6 s noise per bank | One ~10 s noise term per payment | Spread does not grow with route length |
| Fast bank ≈ 2 s / ≈ 13 s | Fast middle bank adds a median 7 s (4–10 s) | `out/22` M2 |
| Bank tiers 2.4× apart | e (2.70×) | 47 countries |
| Repeat payments by person 52.7% | ~30% (30.4%) | Narrow subset |
| CEO scams "3×" or "1,000×" the usual | Drawn separately (median $26,650); 10% in a tight $3M–$11M cluster | Correlation 0.03 |
| CEO cluster "at a fixed $5.7M" | "A tight cluster centred at $5.66M (95 of 945); not one fixed amount" | V4 V8 supersedes the team doc wording |
| Poorest countries 120× more scams, as a wealth effect | Flat per head (88 / 108 / 97 per 10,000); poor countries receive few payments | Artefact of the denominator |
| 08:00 opening, 17:00–19:00 peak | 07:00 jump, 16:00–18:00 peak (January clock) | Pass 2 correction |
| 89.5% home currency; 6.3% third currency | 93.4% and 2.8% (measured from the route's first bank) | H3 correction |
| "Romance escalates 1.6× per step" | ×1.5 (anchored line, step correlation −0.494) | Validated |
| "Romance is C→C only" | 73% C→C, 27% C→B | Data |
| "Senders mostly pay new beneficiaries (90%)" | Counting artefact; link by person | H6 |
| "Address country is random / matches bank 0.6%" | Mirror rule: 999,999 − number (99.97%) | Validated |
| "The two IBAN digits are not a checksum" | Check digits = customer number mod 97 (100%) | Validated |
| "8 unlabelled rows are possibly missed duplicates" | Coincidences from 3 giant accounts (not adjacent rows) | Validated |
| "Scams rarely use Covered *because* of unused pairs" (as the full reason) | Unused pairs (76.6%) **plus** a scam-specific route recipe: Covered 2.5% vs 23.9% even on shared pairs | `out/20` T24 |
| EUR whole-number share 22.6–25% | 38.7–38.8% with the precise daily rate | `out/20` T16 used an imprecise rate; cite `out/21` T16 |
| "Weeks within 0.3%" next to chart 03 | Use chart 22 (local weeks); chart 03 (UTC) deviates up to 0.87% | Definition mismatch |
| Romance victims track population r = 0.993 | r = 0.81 with sender accounts per country (in-data) | Outside data |
| Amount ∝ GDP per head | Not claimed (needs outside data); the in-data wealth proxy holds | Rubric 2.1 / 3.4 |

### 10.2 Consistency rules

- Always give the **n** and the **baseline** with a share: "43% of scams vs 8% of normal payments".
- Use the same rounding everywhere a number repeats (93.4%, 63.2%, 38.5%, ×7.4, ×2.7).
- Every "%" claim on a slide must appear in its evidence file. When a number is derived (a ratio), its inputs must also be on the slide or in its evidence line.

### 10.3 Forbidden-string check (run before export)

```powershell
Select-String -Path presentation\index.html -Pattern "52\.7","120×","120x","08:00","17:00","89\.5","2\.4×","1-in-8","1/8 ","fixed \$5\.7M","1\.6×","13 s","2 s per"
```

Any hit must be a deliberate mention inside a "rejected / alternative tested" context (slides 3, 8 and 17 only).

---

## 11. Build plan to the deadline

Now: 18 Nov, early morning. Deadline: 19 Nov 12:00. The PDF must exist early; polish comes last.

| Phase | Hours | Output | Priority |
|---|---|---|---|
| 0 · Foundation | 1.5 | `shared/` tokens, components, motion; `launch.json`; folder skeleton | P0 |
| 1 · Charts | 1.5 | `31_charts_v5.py`: fixes 04, 09, 16, 17 + new 22, 24, 30 (+ the dashboard's) | P0 |
| 2 · Static deck | 5 | All 19 slides with final copy, print CSS, first PDF export | P0 |
| 3 · Review vs rubric | 1.5 | Section 12 checklist, forbidden strings, team read-through | P0 |
| 4 · Live behaviour | 2.5 | Scaling, keyboard, HUD, spring track, drag/flick, chart zoom | P1 |
| 5 · Freeze | 0.5 | Final PDF export by **19 Nov 09:00**; submit by 11:00 | P0 |
| Final-round polish (by 4 Dec) | — | Overview grid, notes sheet, rehearsal timing, slow-motion review of motion (apple-design §17) | P2 |

---

## 12. QA and definition of done

### 12.1 Rubric self-score (fill in before export; target 17+ on each)

| Criterion | Proof element present? | Self-score /20 |
|---|---|---|
| 1.1 Hypotheses ledger with changes (slide 3) | ☐ | |
| 1.2 Every rule card has When / What / How much / Does not apply / Recipe | ☐ | |
| 1.3 Confounder test + alternative per feature slide + negative results | ☐ | |
| 1.4 Every title: number + segment + comparison | ☐ | |
| 1.5 Confidence chip on every rule; partial items never shown as certain | ☐ | |
| 2.1 Interpretation per rule + 3 alternatives weighed (slide 16) | ☐ | |
| 2.2 Observed vs interpretation styling; prediction check; "departs from reality" notes | ☐ | |
| 2.3 All 8 feature groups covered; unexplained list | ☐ | |
| 3.1 Issues log with "what it changes" | ☐ | |
| 3.2 Evidence line on every content slide; estimates labelled | ☐ | |
| 3.3 Workflow + why simple + tests + "How we found it" lines | ☐ | |
| 3.4 Responsible-use panel; tools + AI disclosed; citations | ☐ | |
| 4.1 Answer first; act breadcrumbs; plain-English close | ☐ | |
| 4.3 One point per chart; no truncated bar axes; takeaway titles | ☐ | |

### 12.2 Technical checks

- [ ] 19 slides; at most one slide per feature group; slide count in footer matches.
- [ ] `?print=1` preview: no overflow, no text below 19 px except evidence lines, no clipped labels.
- [ ] PDF: 19 pages at 1920 × 1080, charts crisp, links absent or harmless, file < 15 MB.
- [ ] Forbidden-string check clean (section 10.3).
- [ ] Every chart path resolves (no broken images); every `<img>` has `alt`.
- [ ] Opens from `file://` with no console errors; keyboard-only navigation works; reduced motion gives cross-fades.
- [ ] References verified (Appendix A); AI tools named; team names confirmed.

**Definition of done:** a judge who reads only the PDF can state the headline, find each rule's condition, size and scope, see the evidence and its baseline, know how confident we are, and know what we could not explain.

---

## Appendix A · References (APA 7; verify every entry before export)

These are general-knowledge and calibration sources only; none is used as evidence.

- Bank for International Settlements, Committee on Payments and Market Infrastructures. (2016). *Correspondent banking*. https://www.bis.org/cpmi/publ/d147.htm
- Basel Committee on Banking Supervision. (2009). *Due diligence and transparency regarding cover payment messages related to cross-border wire transfers*. Bank for International Settlements. https://www.bis.org/publ/bcbs154.htm
- Internet Assigned Numbers Authority. (2023). *Time zone database* [Data set]. https://www.iana.org/time-zones *(general knowledge for UTC offsets; slide 12)*
- International Organization for Standardization. (2020). *Financial services — International bank account number (IBAN) — Part 1: Structure of the IBAN* (ISO 13616-1:2020).
- International Organization for Standardization. (2022). *Banking — Banking telecommunication messages — Business identifier code (BIC)* (ISO 9362:2022).
- Federal Bureau of Investigation, Internet Crime Complaint Center. (2024). *Internet crime report 2023*. https://www.ic3.gov *(business email compromise context; slide 14)*
- UK Finance. (2024). *Annual fraud report 2024*. *(authorised push payment and romance fraud context)*
- Lynn, M., Flynn, S. M., & Helion, C. (2013). Do consumers prefer round prices? Evidence from pay-what-you-want decisions and self-pumped gasoline purchases. *Journal of Economic Psychology, 36*, 96–102. *(round-number preference; slide 11)*
- United Nations, Department of Economic and Social Affairs, Population Division. (2022). *World population prospects 2022*. https://population.un.org/wpp/ *(calibration only; dashboard D7)*
- Swift. (2026). *UMDAC Datathon 2026 – Swift payments* [Case study]. Universiti Malaya Data Analytics Club.

## Appendix B · Glossary for slide copy

| Term | Plain meaning used on slides |
|---|---|
| BIC8 | A bank's 8-character identifier; characters 5–6 are its country |
| Correspondent bank | A bank that holds accounts for other banks to move money across borders |
| Cover method (Covered) | The payment instruction goes direct while the money moves separately through correspondent banks |
| Nostro / vostro | "Our account with you" / "your account with us": where FX legs are booked |
| Straight-through processing | Payments handled automatically, without manual steps |
| Vehicle currency | A currency (USD, EUR) used between two others |
| Money mule | An account that receives and passes on fraud proceeds |
| APP fraud | Authorised push payment fraud: the victim is tricked into sending money (romance, CEO) |
| BEC | Business email compromise: a spoofed executive asks finance to pay (CEO scam) |
