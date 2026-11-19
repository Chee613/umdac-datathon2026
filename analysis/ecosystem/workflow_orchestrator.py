import json
import os

WORKSPACE = r"C:\Users\Chee\Documents\umdac-datathon2026"
GOOGLE_DOC = r"C:\Users\Chee\.gemini\antigravity\brain\76c43db0-f4eb-433e-b076-460f32105d06\scratch\google_doc.txt"
ECO_DIR = os.path.join(WORKSPACE, "analysis", "ecosystem")
OUT_DIR = os.path.join(ECO_DIR, "out")
os.makedirs(OUT_DIR, exist_ok=True)

COMMON_CONTEXT = f"""
PROJECT: UMDAC Datathon 2026 — Swift Synthetic Cross-Border Payment Reverse-Engineering Challenge.
WORKSPACE: {WORKSPACE}
FULL DATASET:
- `data/payments.parquet` (10,000,000 rows, 20 raw columns; helper view `p` in `analysis/_db.py`)
- `data/payments_ordered.parquet` (10,000,000 rows with original CSV row order)
ALL SOURCE DOCUMENTS TO GROUND AGAINST:
- Repo reports: `COMPETITION_SUMMARY.md`, `analysis/FINDINGS.md`, `analysis/DEEP_DIVE.md`, `analysis/HIDDEN_LAYER.md`, `analysis/TEAM_DOC_CROSSCHECK.md`, `analysis/VALIDATED_RANKING.md`, `analysis/V4_FINDINGS.md`
- Full team Google Doc saved locally at: `{GOOGLE_DOC}` (189,900 chars, all tabs: Zzz, onnv1, shawn, MASTER/Tab 23, Tab 24, Tab 25, QNA, Workshop, Rubric)
- Official competition PDFs in `competition_docs/` (especially `Datathon 2026 Judging Criteria Preliminary Round .pdf` and `Universiti Malaya UMDAC Datathon 2026 - Swift Case Study Preliminary Round.pdf`)

STRICT SCIENTIFIC & COMPETITION RULES:
1. Every single numerical claim MUST be computed from ALL 10,000,000 rows using Python/DuckDB scripts (NEVER guess or approximate from memory).
2. No external primary datasets; external benchmarks (GDP, UN population, IANA timezones, ISO 9362) are calibration-only with APA citation and must be explicitly flagged.
3. Prefer exact, reproducible generative rules (condition, effect, magnitude, scope, exceptions, confidence level, and realistic vs artificial vs unexplained label).
4. Use Windows PowerShell-safe commands (`python script.py > out.txt` or write output directly from Python with UTF-8 encoding). Write scripts cleanly to files rather than long inline commands.
5. PYTHON ENVIRONMENT: `duckdb 2.0.0`, `numpy 2.5.1`, `scipy 1.18.0`, `matplotlib 3.11.0`, `sklearn 1.9.1` are installed. **`pandas` is NOT installed** — do NOT import pandas; use DuckDB `.fetchall()` / `.fetchnumpy()` and pure NumPy/SciPy!
"""

analyst = agent(
    f"""You are the **ANALYST AGENT** in a 3-agent scientific reverse-engineering ecosystem (Analyst -> Validator -> Cross-Checker).
{COMMON_CONTEXT}

YOUR OWNERSHIP & RULES:
- You ONLY write files under `analysis/ecosystem/analyst_*.py`, `analysis/ecosystem/out/analyst_*.txt`, and `analysis/ecosystem/unified_rules.json`.
- Never overwrite Validator or Cross-Checker files.
- Always run your Python scripts on the FULL 10,000,000-row dataset (`data/payments.parquet` and `data/payments_ordered.parquet`) via DuckDB + NumPy/SciPy, verify exit code 0, and read the saved output before reporting.
- Be maximally quantitative: exact parameter values, standard errors, p-values, R^2, KS distances, log-likelihoods, and explicit causal tests.
""",
    role="Analyst Agent",
    type_name="self",
)

validator = agent(
    f"""You are the **VALIDATOR AGENT** in a 3-agent scientific reverse-engineering ecosystem (Analyst -> Validator -> Cross-Checker).
{COMMON_CONTEXT}

YOUR OWNERSHIP & RULES:
- You ONLY write files under `analysis/ecosystem/validator_*.py`, `analysis/ecosystem/ecosystem_1m_engine.py`, `analysis/ecosystem/out/validator_*.txt`, and `analysis/ecosystem/out/convergence_1m_report.json`.
- Never trust the Analyst's numbers blindly! Independently write and run verification queries on ALL 10,000,000 rows, plus Apr-Jun train -> Jul hold-out temporal validation, matched confounder controls, and statistical goodness-of-fit tests.
- In Round 2+, you ALSO build and execute the **1,000,000-iteration Computational Multi-Agent Convergence & Synthetic-Cake Simulator** (`analysis/ecosystem/ecosystem_1m_engine.py`) that simulates 1,000,000 payment / iterative refinement cycles from the proposed 8-station rules and quantitatively compares the synthetic cake against the real 10,000,000-row dataset across every station!
- Be adversarial and rigorous: flag ANY number off by >1% or >2 SE, ANY unverified assumption, ANY confounder, or ANY mismatch between simulated cake and real data.
""",
    role="Validator Agent",
    type_name="self",
)

crosschecker = agent(
    f"""You are the **CROSS-CHECKER & RUBRIC AUDITOR AGENT** in a 3-agent scientific reverse-engineering ecosystem (Analyst -> Validator -> Cross-Checker).
{COMMON_CONTEXT}

YOUR OWNERSHIP & RULES:
- You ONLY write files under `analysis/ecosystem/crosschecker_*.py`, `analysis/ecosystem/out/crosschecker_*.txt`, and `analysis/ecosystem/rubric_audit.json`.
- You audit EVERY rule and finding against:
  1. All repo reports (`FINDINGS.md`, `DEEP_DIVE.md`, `HIDDEN_LAYER.md`, `TEAM_DOC_CROSSCHECK.md`, `VALIDATED_RANKING.md`, `V4_FINDINGS.md`) and the full Google Doc (`{GOOGLE_DOC}`).
  2. Internal logical consistency across all 8 stations of Swift's generator factory (Station 0 World -> Station 1 Sender -> Station 2 Receiver -> Station 3 Amount -> Station 4 Route -> Station 5 Route-Derived Currency/FX/Clock/Duration -> Station 6 Text/Makeup -> Station 7 Anomalies).
  3. All 15 sub-criteria of the Official Judging Rubric (1.1-1.5 Insight Quality 45%, 2.1-2.3 Economic Reasoning 12%, 3.1-3.4 Evidence/Method/Integrity 23%, 4.1-4.3 Communication 20%).
- You decide whether the ecosystem has CONVERGED (`converged: true`) or needs another refinement round (`converged: false`) with concrete, actionable items for Analyst and Validator.
""",
    role="Cross-Checker Agent",
    type_name="self",
)

ANALYST_SCHEMA = {
    "type": "object",
    "properties": {
        "round": {"type": "integer"},
        "scripts_run": {"type": "array", "items": {"type": "string"}},
        "new_or_refined_rules": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "rule_id": {"type": "string"},
                    "station": {"type": "string"},
                    "title": {"type": "string"},
                    "formula_or_rule": {"type": "string"},
                    "evidence_summary": {"type": "string"},
                    "scope_and_exceptions": {"type": "string"},
                    "confidence": {"type": "string"},
                    "reality_label": {"type": "string"},
                },
                "required": ["rule_id", "station", "title", "formula_or_rule", "evidence_summary", "confidence", "reality_label"],
            },
        },
        "rejected_hypotheses": {"type": "array", "items": {"type": "string"}},
        "remaining_uncertainties": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["round", "scripts_run", "new_or_refined_rules", "rejected_hypotheses", "remaining_uncertainties"],
}

VALIDATOR_SCHEMA = {
    "type": "object",
    "properties": {
        "round": {"type": "integer"},
        "scripts_run": {"type": "array", "items": {"type": "string"}},
        "verdicts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "rule_id": {"type": "string"},
                    "status": {"type": "string", "enum": ["CONFIRMED", "REFINED", "PARTIAL", "REJECTED"]},
                    "independent_evidence": {"type": "string"},
                    "discrepancy_or_fix": {"type": "string"},
                },
                "required": ["rule_id", "status", "independent_evidence"],
            },
        },
        "simulation_1m_metrics": {"type": "string"},
        "all_verified": {"type": "boolean"},
        "action_items_for_analyst": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["round", "scripts_run", "verdicts", "all_verified", "action_items_for_analyst"],
}

CROSSCHECKER_SCHEMA = {
    "type": "object",
    "properties": {
        "round": {"type": "integer"},
        "converged": {"type": "boolean"},
        "conflicts_found": {"type": "array", "items": {"type": "string"}},
        "rubric_gaps": {"type": "array", "items": {"type": "string"}},
        "compliance_risks": {"type": "array", "items": {"type": "string"}},
        "next_round_directives_analyst": {"type": "array", "items": {"type": "string"}},
        "next_round_directives_validator": {"type": "array", "items": {"type": "string"}},
        "rubric_score_summary": {"type": "string"},
    },
    "required": ["round", "converged", "conflicts_found", "rubric_gaps", "compliance_risks", "next_round_directives_analyst", "next_round_directives_validator", "rubric_score_summary"],
}

# =====================================================================
# ROUND 1: FRONTIER DISCOVERY & DEEP REVERSE-ENGINEERING ON ALL 10M ROWS
# =====================================================================
phase("Round 1: Frontier Analysis (Analyst -> Validator -> Cross-Checker)")

r1_analyst_prompt = """
ROUND 1 MISSION:
Read the existing synthesis reports (`analysis/VALIDATED_RANKING.md`, `analysis/V4_FINDINGS.md`, `analysis/TEAM_DOC_CROSSCHECK.md`) to know what is already solved, and DO NOT waste time redoing already-settled basics.
Instead, write and run `analysis/ecosystem/analyst_r1_frontier.py` (saving full output to `analysis/ecosystem/out/analyst_r1_frontier.txt`) over ALL 10,000,000 rows to crack the 10 HIGHEST-VALUE OPEN / PARTIAL FRONTIER QUESTIONS:

1. **CAUSAL DIRECTION OF CURRENCY JURISDICTION (USD/EUR via US/EU middle banks)**:
   Earlier we saw: among non-direct payments with neither endpoint in US, 65% of USD payments pass a US middle bank vs 25% for other currencies.
   TEST CAUSAL DIRECTION:
   - Hypothesis A (Real-world clearing): Currency is chosen FIRST -> if USD, route is routed through a US intermediary.
   - Hypothesis B (Route-imposes-currency): Route middle banks are picked FIRST (by bank size alone, independent of currency) -> THEN if a US bank lands on the route, it imposes USD with probability q!
   Test BOTH directly: check P(US middle bank | non-US endpoints, sender is non-US) vs overall size-share of US banks, AND check P(USD | non-US endpoints, US bank on route) vs P(USD | non-US endpoints, NO US bank on route), AND check how often the payment currency equals ANY bank's home currency on the route!

2. **EXACT CURRENCY SELECTION FORMULA (Station 5)**:
   On all 10M rows, decompose `CURRENCY_CODE` when route has length 2, 3, 4, 5:
   What is the exact probability it equals: (a) hop 1 home currency, (b) hop 2..k-1 (intermediary) home currency, (c) last hop home currency, (d) external vehicle currency (not on route)? Check if the exact generative rule is e.g. `p_first` + `p_other_hop` + `p_vehicle`!

3. **COVERED EXTRA DELAY ATTACHMENT & EXACT DURATION MODEL (Station 5)**:
   - On multi-hop Covered routes (e.g. A->X->B) and Indirect routes where an internal hop (A->X or X->B) is a Covered-type pair: does the 0-10 min Covered extra delay attach to the **endpoint pair (A, B)** or to **each Covered adjacent hop** along the path?
   - Solve exact per-bank delays cleanly using fast-partner pairs / iterative OLS on all 10M rows:
     (a) What is the EXACT distribution of **slow-bank delays**? Test Gamma(shape free), Weibull, LogNormal, Truncated Normal, Rayleigh, Beta, Triangular (exact MLE + KS test)!
     (b) What is the EXACT distribution of **fast-bank delays** (is every fast bank fixed ~2s, or drawn from Uniform/Gamma)?
     (c) What is the EXACT distribution of the **per-payment noise** (subtract pair minimum from all rows of high-volume fixed routes: fit Gamma(k, theta), Exponential, Normal, LogNormal — test if k=2, theta=5s)?

4. **EXACT ROUNDING ALGORITHM (V2 Grid-Snap Test)**:
   On all 1.7M USD normal payments, test the exact rounding/snap recipe!
   Look at the mantissas (`1`, `5`, `2.5`, `7.5`, `2`, `3`, `4`...): check what exact probabilities govern:
   - unrounded (keeps cents, ~61.5%?) vs rounded (~38.5%)
   - whole units vs multiples of 10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000...
   Test whether the generator uses a clean step-grid (e.g. round to nearest `1, 2.5, 5, 10 × 10^k` or a fixed list of divisors) and check if non-USD currencies (EUR, GBP, CHF after dividing by daily FX rate, plus 0-decimal JPY/KRW) obey the EXACT same rounding rule!

5. **EXACT AMOUNT RESIDUAL DISTRIBUTION & CONFOUNDERS (Station 3)**:
   Fit `ln(USD_AMOUNT) = country_effect + 1.0 * high_tier + 2.0 * is_B_o + 2.0 * is_B_b + eps` across ALL 9.99M normal rows:
   - Check exact distribution of `eps` (mean, std, skewness, kurtosis, normality KS, min/max truncation, tails).
   - Check whether **receiver country** or **receiver bank tier** has ANY effect (even 0.01 ln units) after controlling for sender country + sender bank tier + party types!
   - Check exact bank-tier split fraction (50/50?) and exact gap (1.000 ln units = e).

6. **NON-IBAN ACCOUNTS & FULL CUSTOMER UNIVERSE DECODING (Station 0 & 2)**:
   Inspect non-IBAN accounts (US, CN, SG, HK, JP, AU, CA, etc.):
   - What is their exact string format (`_FAKE_...`)? Do they also encode bank ID, customer ID (0..999,999), or country block?
   - Check the "first customers = one per bank" rule (Tab 25 got 62.6-77.9% vs Junonn 99.1% — explain why!).
   - Check the exact mirror rule `999,999 - cust_id` on non-IBAN accounts too if customer ID is extractable!

7. **SHARED MULE POOL COMPOSITION & ANOMALY MECHANICS (Station 7)**:
   - Check the exact B/C ratio of the 1,068 shared mule accounts! Does the mule pool's own B/C mix (~27% B, ~73% C) DIRECTLY explain why ROMANCE_SCAM is 73% C->C / 27% C->B, CEO_SCAM is 72% B->C / 28% B->B, and ACCOUNT_REPLACEMENT is 57% B->C?!
   - **DUPLICATE_PAYMENT**: Compare Business vs Consumer duplicate time gaps (remember handbook says B = race condition, C = spouse paying bill!). Are B gaps different from C gaps? What is the exact gap distribution (Uniform[0, 2h]? Exponential?) and copy-count distribution {2,3,4,5}?
   - **FAT_FINGER_MISTAKE**: Use (a) deconvolution of `log10(amount / expected_amount)` across all 1,940 rows AND (b) the USD `.00` whole-dollar jump (77.5% vs 38.6% -> algebraically solves for P(k >= 2)!) AND (c) 0-decimal currencies (JPY, KRW) to pin down exact probabilities of `k in {-3,-2,-1,+1,+2,+3,+4}` and whether fat-finger happens BEFORE or AFTER rounding/FX!
   - **CEO_SCAM**: Model the exact 2-component mixture (general CEO + ~$5.7M cluster) and check if the $5.7M cluster is drawn in USD or local currency, and whether its senders/receivers have any distinguishing property.
   - **CUSTOMER_RECALL**: Run a systematic 20-feature + interaction battery (chi-square / KS / Mann-Whitney with Bonferroni correction) across all 317 rows vs 9.99M normal to formally bound any signal (or prove null with statistical power).

8. **COVERED PAIR SELECTION EXACT RULE (V4 Upgrade)**:
   Analyze ALL 322,631 directed bank pairs with >=1 non-direct payment. Fit logistic/tree/threshold diagnostics using sender bank ID, receiver bank ID, bank sizes, fast/slow, bank tier, same country, same currency zone, pair volume, and reciprocity to determine how much of Covered assignment is explainable (AUC / pseudo-R^2) vs random per-pair Bernoulli draw!

9. **DAILY FX SERIES ACROSS ALL MAJOR CURRENCIES & EXACT MIDNIGHT ROLLOVER**:
   Recover daily FX rates for top 15 currencies (including pegged HKD, AED, SAR, and JPY, CNY, SGD, MYR, AUD, CAD, SEK, NOK, INR), verify exact UTC midnight rollover vs local time rollover, and verify exact step distribution (Uniform[-1.5%, +1.5%]?).

10. **EXACT TIMING & CALENDAR PARAMETERS**:
    Verify exact weekday/Saturday/Sunday 24-hour profiles, consumer-vs-business evening shift, and exact 13-week 50k-unit counts across all 10M rows (checking exact start/end timestamps of the dataset!).

Write clean, well-structured Python code using DuckDB + NumPy/SciPy, run it, inspect all outputs, and return your structured Round 1 findings!
"""

r1_analyst = await analyst(r1_analyst_prompt, ANALYST_SCHEMA)
log("Round 1 Analyst complete:", len(r1_analyst["new_or_refined_rules"]), "rules proposed")

r1_validator_prompt = f"""
ROUND 1 VALIDATION MISSION:
The Analyst Agent completed Round 1 frontier analysis. Here is the Analyst's structured report:
{json.dumps(r1_analyst, indent=2)}

Read `analysis/ecosystem/out/analyst_r1_frontier.txt` AND independently verify EVERY SINGLE ONE of the Analyst's new/refined rules by writing and executing your OWN independent verification script `analysis/ecosystem/validator_r1.py` (saving output to `analysis/ecosystem/out/validator_r1.txt`) on ALL 10,000,000 rows!

MANDATORY INDEPENDENT CHECKS:
1. Re-run independent SQL/DuckDB queries (do NOT copy Analyst's code blindly — write independent checks, edge-case checks, and Apr-Jun train -> Jul hold-out temporal validation wherever applicable).
2. Stress-test every causal claim (especially Currency Jurisdiction direction, Covered delay attachment, Mule pool B/C explanation, Fat-Finger `.00` algebraic proof, Rounding grid, Non-IBAN decoding, Duplicate B vs C gaps, Slow-bank distribution).
3. Flag EVERY discrepancy, overclaim, edge case, or unverified parameter, and assign a strict verdict (`CONFIRMED`, `REFINED`, `PARTIAL`, or `REJECTED`) to each rule.
4. List specific `action_items_for_analyst` if anything needs deeper testing or correction in Round 2.
"""

r1_validator = await validator(r1_validator_prompt, VALIDATOR_SCHEMA)
log("Round 1 Validator complete: all_verified =", r1_validator["all_verified"])

r1_crosschecker_prompt = f"""
ROUND 1 CROSS-CHECK & RUBRIC AUDIT MISSION:
Review:
1. Analyst Round 1 output: {json.dumps(r1_analyst, indent=2)}
2. Validator Round 1 output: {json.dumps(r1_validator, indent=2)}
3. Existing repo reports (`analysis/VALIDATED_RANKING.md`, `analysis/V4_FINDINGS.md`, `analysis/TEAM_DOC_CROSSCHECK.md`, `COMPETITION_SUMMARY.md`)
4. Google Doc (`{GOOGLE_DOC}` — inspect any sections/tabs relevant to conflicts or claims)
5. Official Judging Rubric (`competition_docs/Datathon 2026 Judging Criteria Preliminary Round .pdf`)

Perform a rigorous cross-check (you may write a quick helper script `analysis/ecosystem/crosschecker_r1.py` to scan `google_doc.txt` and existing reports for any contradicting or stale numbers, saving output to `analysis/ecosystem/out/crosschecker_r1.txt`):
- Check for ANY contradiction between Round 1 discoveries and earlier repo/Google Doc claims (e.g., if Currency Jurisdiction causal direction reverses `TEAM_DOC_CROSSCHECK.md`, or if Mule pool B/C explains Romance 27% C->B, or if Covered delay attaches per-hop vs per-endpoint, etc.).
- Check internal consistency across all 8 stations of the generator factory.
- Audit all 15 Judging Rubric sub-criteria (1.1 through 4.3) and identify EVERY remaining gap needed to score Exceptional (17-20/20) on Insight Quality (45%), Economic Reasoning (12%), Evidence/Method/Integrity (23%), and provide exact specs for Communication (20%).
- Note: We MUST run Round 2 to (a) resolve any Validator/Cross-Checker action items, (b) finalize `analysis/ecosystem/unified_rules.json`, and (c) execute the **1,000,000-iteration Computational Multi-Agent Convergence & Synthetic-Cake Validation Engine** (`ecosystem_1m_engine.py`). So set `converged: false` for Round 1 and give crystal-clear Round 2 directives to both Analyst and Validator!
"""

r1_crosschecker = await crosschecker(r1_crosschecker_prompt, CROSSCHECKER_SCHEMA)
log("Round 1 Cross-Checker complete: conflicts =", len(r1_crosschecker["conflicts_found"]), "rubric_gaps =", len(r1_crosschecker["rubric_gaps"]))

# =====================================================================
# ROUND 2: REFINEMENT + 1,000,000-ITERATION CONVERGENCE & SYNTHETIC CAKE
# =====================================================================
phase("Round 2: Rule Refinement & 1,000,000-Iteration Convergence Engine")

r2_analyst_prompt = f"""
ROUND 2 REFINEMENT & UNIFIED SPECIFICATION MISSION:
Address EVERY action item and directive from Validator and Cross-Checker:
- Validator Round 1 verdicts & action items: {json.dumps(r1_validator, indent=2)}
- Cross-Checker Round 1 conflicts, rubric gaps & directives: {json.dumps(r1_crosschecker, indent=2)}

TASKS:
1. Write and run `analysis/ecosystem/analyst_r2_refine.py` (output -> `analysis/ecosystem/out/analyst_r2_refine.txt`) on ALL 10,000,000 rows to resolve every remaining discrepancy, verify any contested parameters, and extract exact empirical reference tables (sufficient statistics from all 10M rows) needed by the Validator's 1,000,000-iteration Synthetic Cake & Convergence Engine.
2. Write the complete, mathematically exact, 8-station unified generator specification to `analysis/ecosystem/unified_rules.json` covering ALL 8 stations (Station 0 World through Station 7 Anomalies), ALL 20 columns, ALL confirmed rules, exact parameter values, scopes, exceptions, confidence tiers, realistic/artificial/unexplained labels, and ALL tested-and-rejected negative results!
"""

r2_analyst = await analyst(r2_analyst_prompt, ANALYST_SCHEMA)
log("Round 2 Analyst complete:", len(r2_analyst["new_or_refined_rules"]), "refined rules locked")

r2_validator_prompt = f"""
ROUND 2 VALIDATION + 1,000,000-ITERATION MULTI-AGENT CONVERGENCE & SYNTHETIC CAKE ENGINE:
The Analyst finalized Round 2 refinements and `analysis/ecosystem/unified_rules.json`:
{json.dumps(r2_analyst, indent=2)}

Cross-Checker directives for you:
{json.dumps(r1_crosschecker["next_round_directives_validator"], indent=2)}

MANDATORY TASKS:
1. Independently validate all Round 2 Analyst fixes on ALL 10,000,000 rows (`analysis/ecosystem/validator_r2.py` -> `analysis/ecosystem/out/validator_r2.txt`).
2. Build and execute the **1,000,000-ITERATION COMPUTATIONAL MULTI-AGENT CONVERGENCE & SYNTHETIC CAKE ENGINE** (`analysis/ecosystem/ecosystem_1m_engine.py`, saving results to `analysis/ecosystem/out/convergence_1m_report.json` and `analysis/ecosystem/out/validator_1m_log.txt`)!
   Design `ecosystem_1m_engine.py` cleanly and fast (vectorized NumPy + DuckDB 10M-row empirical ground truth so 1,000,000 iterations finishes in <60-120 seconds!):
   - Extract EXACT ground-truth target distributions and conditional metrics from ALL 10,000,000 rows in `data/payments.parquet`.
   - Implement explicit `AnalystEngine`, `ValidatorEngine`, and `CrossCheckerEngine` classes in Python that run **1,000,000 iterations** (e.g., 1,000,000 simulated synthetic payments across the full 8-station reconstructed recipe + iterative parameter-stability / Monte Carlo convergence checkpoints at iterations `1,000`, `5,000`, `10,000`, `50,000`, `100,000`, `250,000`, `500,000`, `750,000`, `1,000,000`!).
   - At each checkpoint (and at iteration 1,000,000), compare the synthetic cake vs the real 10,000,000-row dataset across ALL core stations:
     * Station 1/2: Party-type joint distribution (`B->B`, `B->C`, `C->B`, `C->C`) & account concentration (Gini / top 1% share)
     * Station 3: `ln(USD_AMOUNT)` distribution (KS distance, mean, std, party-pair medians, rounding whole-dollar share & 1/5 mantissa distribution)
     * Station 4: Route length `PARTICIPANT_COUNT` (exact 1/e geometric TVD & chi-square), `CONTINUITY_QFLAG` / `...` gap rate by path length, 5% start/end swap rates, Direct/Indirect/Covered split
     * Station 5: `CURRENCY_CONVERSION_COUNT` exact match, first-bank home currency share, daily FX step distribution, January-clock 24-hour & 7-day calendar TVD, `TOTAL_DURATION` bimodal distribution (KS distance, quantile errors, 0/1/2/3 slow-bank step medians, R^2)
     * Station 7: All 6 anomaly rates, Romance escalation & unrounded share, Duplicate copy counts & gaps, Fat-finger `.00` jump & log10 shift, CEO mixture & $5.7M cluster, Account Replacement normal amount & new beneficiary, Customer Recall null baseline
   - Also run a **bootstrap / stochastic stability test** showing parameter convergence error scaling as `O(1/sqrt(N))` down to stability at `N = 1,000,000` iterations, AND verify the **July hold-out temporal validation**!
   - Also generate a crisp, publication-quality convergence & synthetic-vs-real chart at `analysis/charts/22_1m_convergence_cake_validation.png` (using matplotlib, clean minimalist style matching existing charts).

Return exact numerical metrics from the 1,000,000-iteration run and state whether `all_verified` is True!
"""

r2_validator = await validator(r2_validator_prompt, VALIDATOR_SCHEMA)
log("Round 2 Validator + 1M Engine complete: all_verified =", r2_validator["all_verified"])

r2_crosschecker_prompt = f"""
ROUND 2 FINAL CROSS-CHECK & CONVERGENCE GATE:
Inspect:
1. `analysis/ecosystem/unified_rules.json`
2. `analysis/ecosystem/out/convergence_1m_report.json` and `analysis/ecosystem/out/validator_1m_log.txt`
3. Round 2 Analyst result: {json.dumps(r2_analyst, indent=2)}
4. Round 2 Validator result: {json.dumps(r2_validator, indent=2)}

Write `analysis/ecosystem/rubric_audit.json` scoring every single one of the 15 Official Judging Rubric sub-criteria (1.1-1.5, 2.1-2.3, 3.1-3.4, 4.1-4.3) with concrete evidence mapping, verifying:
- Zero unresolved conflicts between repo reports, Google Doc, and full 10M dataset.
- Every rule in `unified_rules.json` has: condition, effect, magnitude, scope, exceptions, exact 10M-row evidence, confidence level, realistic/artificial/unexplained label, and APA calibration flag if any external benchmark is mentioned.
- The 1,000,000-iteration Synthetic Cake & Convergence Engine ran all 1,000,000 iterations and converged cleanly against the real 10M dataset.

Set `converged: true` ONLY if everything is rock-solid and internally consistent; otherwise set `converged: false` with targeted Round 3 directives!
"""

r2_crosschecker = await crosschecker(r2_crosschecker_prompt, CROSSCHECKER_SCHEMA)
log("Round 2 Cross-Checker complete: converged =", r2_crosschecker["converged"])

# =====================================================================
# ROUND 3 (CONDITIONAL): FINAL CONVERGENCE CLOSURE IF NEEDED
# =====================================================================
r3_analyst = None
r3_validator = None
r3_crosschecker = None

if not r2_crosschecker["converged"] or not r2_validator["all_verified"]:
    phase("Round 3: Final Convergence Closure")
    if r2_crosschecker["next_round_directives_analyst"] or r2_validator["action_items_for_analyst"]:
        r3_analyst = await analyst(
            f"""ROUND 3 CONVERGENCE CLOSURE:
Fix EVERY remaining item flagged by Validator and Cross-Checker:
- Validator action items: {json.dumps(r2_validator["action_items_for_analyst"], indent=2)}
- Cross-Checker directives: {json.dumps(r2_crosschecker["next_round_directives_analyst"], indent=2)}
- Conflicts: {json.dumps(r2_crosschecker["conflicts_found"], indent=2)}
Run `analysis/ecosystem/analyst_r3_closure.py` on all 10M rows and update `analysis/ecosystem/unified_rules.json` cleanly.""",
            ANALYST_SCHEMA,
        )
    r3_validator = await validator(
        f"""ROUND 3 FINAL VALIDATION & 1M CONVERGENCE RE-CHECK:
Verify Round 3 updates ({json.dumps(r3_analyst, indent=2)}) and Cross-Checker directives ({json.dumps(r2_crosschecker["next_round_directives_validator"], indent=2)}).
Re-run `analysis/ecosystem/ecosystem_1m_engine.py` if any rule parameter changed, updating `analysis/ecosystem/out/convergence_1m_report.json` and `analysis/charts/22_1m_convergence_cake_validation.png`.""",
        VALIDATOR_SCHEMA,
    )
    r3_crosschecker = await crosschecker(
        f"""ROUND 3 FINAL SIGN-OFF:
Verify all Round 3 fixes ({json.dumps(r3_analyst, indent=2)} / {json.dumps(r3_validator, indent=2)}), update `analysis/ecosystem/rubric_audit.json`, and issue final convergence sign-off.""",
        CROSSCHECKER_SCHEMA,
    )
    log("Round 3 complete: converged =", r3_crosschecker["converged"])

summary = {
    "final_converged": (r3_crosschecker["converged"] if r3_crosschecker else r2_crosschecker["converged"]),
    "r1_rules_count": len(r1_analyst["new_or_refined_rules"]),
    "r2_rules_count": len(r2_analyst["new_or_refined_rules"]),
    "r2_validator_1m": r2_validator["simulation_1m_metrics"],
    "final_rubric_summary": (r3_crosschecker["rubric_score_summary"] if r3_crosschecker else r2_crosschecker["rubric_score_summary"]),
    "final_conflicts": (r3_crosschecker["conflicts_found"] if r3_crosschecker else r2_crosschecker["conflicts_found"]),
    "final_compliance_risks": (r3_crosschecker["compliance_risks"] if r3_crosschecker else r2_crosschecker["compliance_risks"]),
}
print(json.dumps(summary, indent=2))
