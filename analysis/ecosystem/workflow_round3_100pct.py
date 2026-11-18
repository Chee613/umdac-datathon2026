import json
import os

WORKSPACE = r"C:\Users\Chee\Documents\umdac-datathon2026"
GOOGLE_DOC = r"C:\Users\Chee\.gemini\antigravity\brain\76c43db0-f4eb-433e-b076-460f32105d06\scratch\google_doc.txt"
ECO_DIR = os.path.join(WORKSPACE, "analysis", "ecosystem")
OUT_DIR = os.path.join(ECO_DIR, "out")
os.makedirs(OUT_DIR, exist_ok=True)

COMMON_CONTEXT = f"""
PROJECT: UMDAC Datathon 2026 — Swift Synthetic Cross-Border Payment Reverse-Engineering (ROUND 3: 100% CLOSURE PASS).
WORKSPACE: {WORKSPACE}
FULL DATASET:
- `data/payments.parquet` (10,000,000 rows, 20 raw columns; helper view `p` in `analysis/_db.py`)
- `data/payments_ordered.parquet` (10,000,000 rows with original CSV row order)
PRIOR CONVERGED STATE (ALREADY VERIFIED — DO NOT REDO SOLVED RULES):
- `analysis/ecosystem/unified_rules.json` (10 master rules, 20/20 columns, 18 rejected hypotheses)
- `analysis/ecosystem/out/convergence_1m_report.json` (18/18 gates passed at 1M iterations, composite divergence 0.00418)
- `analysis/ecosystem/rubric_audit.json` (78.62/80 analytical verified; 3 tiny non-blocking D-V4 footnotes G1/G2/G3)
- `analysis/MASTER_REFINED_RULES_FINAL.md`

STRICT PERFORMANCE & QUALITY RULES:
1. Keep every script FAST (<90 seconds total runtime on 10M rows using DuckDB vectorized aggregations + NumPy/SciPy). NEVER do range-joins across overlapping tables (filter to sender-only blocks when mapping CID intervals).
2. PYTHON ENVIRONMENT: `duckdb 2.0.0`, `numpy 2.5.1`, `scipy 1.18.0`, `matplotlib 3.11.0`, `sklearn 1.9.1`. **`pandas` is NOT installed** — never import pandas.
3. Every single number MUST come from all 10,000,000 rows (plus Apr-Jun -> Jul holdout where applicable).
4. Write clean UTF-8 output files directly from Python.
"""

analyst = agent(
    f"""You are the **ANALYST AGENT (Round 3 — 100% Surgical Closure)**.
{COMMON_CONTEXT}
OWNERSHIP: Only write `analysis/ecosystem/analyst_r3_closure.py`, `analysis/ecosystem/out/analyst_r3_closure.txt`, and update `analysis/ecosystem/unified_rules.json`.
""",
    role="Analyst Agent (R3 100%)",
    type_name="self",
)

validator = agent(
    f"""You are the **VALIDATOR AGENT (Round 3 — 100% Independent Verification + 1M Re-Bake)**.
{COMMON_CONTEXT}
OWNERSHIP: Only write `analysis/ecosystem/validator_r3.py`, `analysis/ecosystem/out/validator_r3.txt`, update `analysis/ecosystem/ecosystem_1m_engine.py`, `analysis/ecosystem/out/convergence_1m_report.json`, `analysis/ecosystem/out/validator_1m_log.txt`, and regenerate `analysis/charts/22_1m_convergence_cake_validation.png`.
""",
    role="Validator Agent (R3 100%)",
    type_name="self",
)

crosschecker = agent(
    f"""You are the **CROSS-CHECKER & RUBRIC AUDITOR AGENT (Round 3 — 100% Final Gate)**.
{COMMON_CONTEXT}
OWNERSHIP: Only write `analysis/ecosystem/crosschecker_r3.py`, `analysis/ecosystem/out/crosschecker_r3.txt`, and update `analysis/ecosystem/rubric_audit.json`.
""",
    role="Cross-Checker Agent (R3 100%)",
    type_name="self",
)

ANALYST_SCHEMA = {
    "type": "object",
    "properties": {
        "scripts_run": {"type": "array", "items": {"type": "string"}},
        "corner_1_ceo_low_tier": {"type": "string"},
        "corner_2_details_tokens_grammar": {"type": "string"},
        "corner_3_covered_hub_selection": {"type": "string"},
        "corner_4_rounding_gap_and_0dec": {"type": "string"},
        "corner_5_account_heavy_tail": {"type": "string"},
        "d_v4_guardrails_fixed_in_json": {"type": "boolean"},
        "new_rejected_hypotheses": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "scripts_run",
        "corner_1_ceo_low_tier",
        "corner_2_details_tokens_grammar",
        "corner_3_covered_hub_selection",
        "corner_4_rounding_gap_and_0dec",
        "corner_5_account_heavy_tail",
        "d_v4_guardrails_fixed_in_json",
        "new_rejected_hypotheses",
    ],
}

VALIDATOR_SCHEMA = {
    "type": "object",
    "properties": {
        "scripts_run": {"type": "array", "items": {"type": "string"}},
        "verdicts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "corner": {"type": "string"},
                    "status": {"type": "string", "enum": ["CONFIRMED", "REFINED", "PARTIAL", "REJECTED"]},
                    "independent_evidence": {"type": "string"},
                },
                "required": ["corner", "status", "independent_evidence"],
            },
        },
        "rebake_1m_summary": {"type": "string"},
        "all_verified": {"type": "boolean"},
    },
    "required": ["scripts_run", "verdicts", "rebake_1m_summary", "all_verified"],
}

CROSSCHECKER_SCHEMA = {
    "type": "object",
    "properties": {
        "converged_100pct": {"type": "boolean"},
        "zero_guardrails_remaining": {"type": "boolean"},
        "final_analytical_score_80": {"type": "number"},
        "final_projected_total_100": {"type": "number"},
        "summary": {"type": "string"},
    },
    "required": [
        "converged_100pct",
        "zero_guardrails_remaining",
        "final_analytical_score_80",
        "final_projected_total_100",
        "summary",
    ],
}

phase("Round 3: Surgical 100% Closure of All 5 Remaining Corners + 1M Re-Bake")

r3_analyst_prompt = """
MISSION: Crack the FINAL 5 remaining narrow corners on ALL 10,000,000 rows so ZERO open analytical mysteries remain, AND patch the 3 micro-precision items (G1, G2, G3) directly inside `analysis/ecosystem/unified_rules.json`.

Write and run `analysis/ecosystem/analyst_r3_closure.py` (output -> `analysis/ecosystem/out/analyst_r3_closure.txt`, target runtime <90s):

1. **CORNER 1 — WHY DO MEGA CEO SCAMS (>=$2.5M) HIT LOW-TIER BANKS 2.0x MORE OFTEN?**
   Investigate ALL 945 CEO_SCAM rows joined with bank `tier` (high vs low), bank total volume, bank speed, country `alpha_cc`, and `USD_AMOUNT`:
   - Compare FULL `ln(USD_AMOUNT)` distribution (mean, median, quantiles, 3-GMM posterior weights) of CEO_SCAM for High-Tier vs Low-Tier sending banks!
   - Test Hypothesis 1A: Is the bank tier effect INVERTED (`-1.0 * tier`) or shifted on CEO_SCAM? Or is the >$2.5M cluster coming from specific bank sizes / specific giant banks that happen to be low-tier (check how many unique banks & top 10 banks contribute to the 128 mega CEO rows; compare weighted vs unweighted bank-level rate!)?
   - Test Hypothesis 1B: Check the local-currency amount distribution of the >$2.5M CEO cluster and check whether it correlates with sender bank volume, bank speed, or country wealth!

2. **CORNER 2 — EXACT `ORDERING_DETAILS` / `BENEFICIARY_DETAILS` & `*_TOKENS` GENERATIVE GRAMMAR**
   Quantify the EXACT text-rendering rules across ALL 10,000,000 rows (stratified by `ORDERING_TYPE`/`BENEFICIARY_TYPE` in {B, C}):
   - Exact breakdown of `ORDERING_TOKENS` and `BENEFICIARY_TOKENS` structural classes:
     * BIC-only (`<bic>` or exact 8-char BIC), structured `1/ 2/ 3/` format (exact % on senders vs receivers, and check whether structured `1/ 2/ 3/` is fixed per account on receivers too OR per-payment!), unstructured multi-line.
     * Name patterns for Consumers (`<first_name> <last_name>` vs `<initial> <last_name>` vs `<last_name>` only vs `<title>`) and Businesses (`<business>` vs `<company_keyword>`).
     * Address component presence rates (`street`, `city`, `post_code`, `country_code`, `country_name`, missing country) for senders vs receivers.
     * Line length max check (exact 35-char MT103 wrap compliance % across all 10M rows).
     * Confirm whether ANY token pattern differs across all 6 `ANOMALY_TYPE` classes vs normal!

3. **CORNER 3 — COVERED PAIR SELECTION & VOLUME-BOOST CAUSALITY INSIDE TOP 15 HUBS**
   On ALL 618,342 normal Covered/Indirect `(hops[1], hops[-1])` pairs (and inside Top 15 hubs):
   - **CRITICAL CAUSAL TEST (Traffic Boost vs Selection):** Regress `ln(pair_total_volume)` on `ln(sender_vol) + ln(receiver_vol) + same_cc + is_Covered` (and within-sender / within-receiver fixed effects!). Does being a Covered pair multiply bilateral traffic by a clean factor (e.g., 2x or e)? Compare the distribution of `pair_vol / expected_vol` for Covered vs Indirect pairs!
   - **Deterministic Rule Search:** Inside the Top 15 hubs, test whether ANY bank-ID feature (`bank_num`, `bank_num % k`, `bank_tier`, `receiver_speed`, `receiver_tier`, `abs(u_num - v_num)`, alphabetical country) adds predictive power (AUC gain) beyond `(log_svol, log_rvol, log_pvol, same_cc, same_zone, reciprocity)`. Formally quantify the irreducible Bernoulli entropy floor!

4. **CORNER 4 — EXACT ROUNDING FLOOR GAP (-0.048 ln) & 0-DECIMAL / 3-DECIMAL CURRENCIES**
   - On ALL 1.70M normal USD rows, compute by magnitude band `mag in {-2, -1, 0, 1, 2, 3, 4, 5, 6, 7}`:
     * Exact `whole_dollar %`, `cents_00 %`, `mean_ln_whole - mean_ln_unrounded`, and `mean_ln` of `plain_int`, `3-sig`, `2-sig`, `1-sig`, `{1,2.5,5,7.5}`, `{1,5}`!
     * Pin down EXACTLY why the overall pooled shift is `-0.195 ln` while the mag-4 constant-weight simulation gave `-0.145 ln` (is it because `USD < $1` cannot be rounded to `$0` / gets skipped or floored to `$1`, OR because rounding weight increases slightly at low magnitudes, OR because `plain_int` at `$1-$9` is `floor(x)` with `-0.25 ln` shift?!).
   - Inspect **0-decimal currencies** (`JPY`, `KRW`, `CLP`, `IDR`, `VND`, `HUF`) and **3-decimal currencies** (`KWD`, `BHD`, `OMR`) after dividing by recovered daily FX rates: does the generator treat them identically in unit-space (same ~38% rounding onto 1, 10, 100, 1000, `{1,2.5,5,7.5}`, `{1,5}`)?

5. **CORNER 5 — EXACT ACCOUNT HEAVY-TAIL DISTRIBUTION (FIXING `acct_gini` 0.827 -> 0.867 IN 1M ENGINE)**
   On all `383,761` ordering accounts (and split by B vs C):
   - Fit exact parametric distributions (`LogNormal`, `Pareto/Zipf`, `Weibull`, `Gamma-Poisson / NegBin`) to per-account transaction counts `n_tx` (both pooled and B vs C separately)!
   - Report exact MLE parameters (e.g., `B: LogNormal(mu_B, sigma_B)`, `C: LogNormal(mu_C, sigma_C)` or exact Pareto alpha) that reproduce BOTH `acct_gini = 0.8668` AND `top_1pct_share = 0.4585` AND `median_B = 4` / `p99_B = 689` / `max = 75,803`!

6. **PATCH `analysis/ecosystem/unified_rules.json` TO SCHEMA 3.0.0 (100% CLEAN):**
   - Incorporate ALL 5 Round 3 findings directly into `unified_rules.json` (adding exact text/token grammar to `S6-01`, exact account count heavy-tail parameters to `simulation_parameters_1m.parties`, exact CEO low-tier explanation to `S7-01`, exact Covered traffic-boost/entropy finding to `S4-01`, exact rounding mag-band law to `S3-02`).
   - Directly fix all 3 Validator D-V4 micro-precision guardrails inside `unified_rules.json` so ZERO presentation caveats remain:
     * G1: Label non-USD `>=$1k` whole% (`37.91/38.73/37.97%`) explicitly as `tol=0.030 (10k-mode FX)`.
     * G2: Cite exact normal Covered/Indirect `(hops[1], hops[-1])` pair count `618,342` (`21,432 Covered = 3.466%, 0 mixed`), noting `path_len>2` adds `24,857` Direct `A;...;B` pairs (`643,199`).
     * G3: Cite exact CID bounds `[0, 999,998]`, `2,728,889` distinct accounts (`1,380,259` IBAN + `1,348,630` non-IBAN; `2,793,122` role-account pairs), and `66/76` constant IBAN bank seeding incl. `0000` (`72/76` strict `<`).
"""

r3_analyst = await analyst(r3_analyst_prompt, ANALYST_SCHEMA)
log("Round 3 Analyst complete: d_v4_fixed =", r3_analyst["d_v4_guardrails_fixed_in_json"])

r3_validator_prompt = f"""
MISSION: Independently verify ALL 5 Round 3 Analyst findings on all 10,000,000 rows + July holdout, AND upgrade & re-run the **1,000,000-Iteration Computational Multi-Agent Convergence & Synthetic Cake Engine** (`analysis/ecosystem/ecosystem_1m_engine.py`) so every single station metric (including `acct_gini`, `usd_floor_shift_ln`, and `DETAILS`/`TOKENS` grammar!) achieves 100% ultra-tight fidelity!

Round 3 Analyst results:
{json.dumps(r3_analyst, indent=2)}

Read `analysis/ecosystem/out/analyst_r3_closure.txt` and `analysis/ecosystem/unified_rules.json`.

MANDATORY TASKS:
1. Write and run `analysis/ecosystem/validator_r3.py` (output -> `analysis/ecosystem/out/validator_r3.txt`, runtime <60s) independently verifying Corners 1–5 (with Apr-Jun -> Jul temporal checks on Corner 1 CEO, Corner 2 text grammar, Corner 3 Covered volume boost, Corner 4 rounding shift, Corner 5 account Gini/heavy-tail).
2. Upgrade `analysis/ecosystem/ecosystem_1m_engine.py` with the newly discovered Round 3 parameters:
   - Exact heavy-tail account concentration model (matching BOTH `acct_gini ≈ 0.867` AND `top1_share ≈ 45.9%` within `< 0.015`!).
   - Exact magnitude-aware floor-truncation rounding (closing the `-0.145` vs `-0.190 ln` USD floor shift gap!).
   - Add Station 6 text/token structural fidelity gates (`ordering_bic_only`, `beneficiary_bic_only`, `structured_123_share`, `mt103_35char_compliance`) and `acct_gini` / `usd_floor_shift` gates (upgrading from 18/18 gates to **22/22 gates**!).
3. Run `analysis/ecosystem/ecosystem_1m_engine.py` for **1,000,000 iterations** (writing updated `analysis/ecosystem/out/convergence_1m_report.json`, `analysis/ecosystem/out/validator_1m_log.txt`, and regenerating `analysis/charts/22_1m_convergence_cake_validation.png`). Verify ALL 22/22 gates PASS and composite divergence improves even further below `0.00418`!
"""

r3_validator = await validator(r3_validator_prompt, VALIDATOR_SCHEMA)
log("Round 3 Validator + 1M Re-Bake complete: all_verified =", r3_validator["all_verified"])

r3_crosschecker_prompt = f"""
MISSION: Execute the FINAL 100% Cross-Check & Rubric Audit (`analysis/ecosystem/crosschecker_r3.py` -> `analysis/ecosystem/out/crosschecker_r3.txt` and update `analysis/ecosystem/rubric_audit.json`).

Inputs:
- Round 3 Analyst: {json.dumps(r3_analyst, indent=2)}
- Round 3 Validator: {json.dumps(r3_validator, indent=2)}
- Inspect `analysis/ecosystem/unified_rules.json`, `analysis/ecosystem/out/convergence_1m_report.json`, and `analysis/charts/22_1m_convergence_cake_validation.png`.

VERIFY PROGRAMMATICALLY:
1. Schema validity of `unified_rules.json` (schema 3.0.0), 20/20 raw columns covered, 0 stale numbers, ALL 3 D-V4 guardrails (G1, G2, G3) cleanly patched inside `unified_rules.json` (zero remaining text discrepancies!).
2. ALL 22/22 gates passed at 1,000,000 iterations in `convergence_1m_report.json`, including improved `acct_gini`, `usd_floor_shift_ln`, and Station 6 text/token fidelity, plus monotonic convergence & updated Chart 22.
3. Re-score ALL 15 Official Judging Rubric sub-criteria honestly and rigorously in `analysis/ecosystem/rubric_audit.json`!
"""

r3_crosschecker = await crosschecker(r3_crosschecker_prompt, CROSSCHECKER_SCHEMA)
log("Round 3 Cross-Checker complete: converged_100pct =", r3_crosschecker["converged_100pct"])

print(json.dumps({
    "converged_100pct": r3_crosschecker["converged_100pct"],
    "zero_guardrails_remaining": r3_crosschecker["zero_guardrails_remaining"],
    "final_analytical_score_80": r3_crosschecker["final_analytical_score_80"],
    "final_projected_total_100": r3_crosschecker["final_projected_total_100"],
    "rebake_1m_summary": r3_validator["rebake_1m_summary"],
    "summary": r3_crosschecker["summary"],
}, indent=2))
