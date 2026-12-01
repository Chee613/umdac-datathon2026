# Universiti Malaya UMDAC Datathon 2026 — Comprehensive Competition Guide & Summary

> **Host**: Universiti Malaya Data Analytics Club (UMDAC)  
> **Industry Partner**: Swift  
> **Repository**: [umdac-datathon2026](file:///C:/Users/Chee/Documents/umdac-datathon2026)  
> **Google Drive Source**: [UMDAC Datathon 2026 Drive Folder](https://drive.google.com/drive/folders/1kxnnWJHddG8RfB5EAorbNjaBHxkiDSUA)

---

## 1. Executive Summary & Core Challenge

Unlike standard data science hackathons focused on predicting a target variable or model accuracy, **Datathon 2026 is a reverse-engineering challenge**.

### The Analogy & Objective
* **The Analogy**: Swift created a proprietary **"recipe" (generative business rules & causal logic)** based on real-world cross-border payment traffic. A synthetic generator baked the **"cake" (the fictitious payment dataset)**.
* **The Objective**: You are given only the cake; your team's objective is to **reverse-engineer and reconstruct the exact recipe (rules, logic, and causal dependencies)** used to generate the dataset.
* **Causal Logic over Correlation**: The judges specifically penalize surface-level correlations (e.g., *"A is correlated with B"*). You must identify *when* a rule triggers, *what* changes, *by how much*, and *why* this reflects real-world economic dynamics.

---

## 2. Key Timeline & Deadlines

| Phase | Date & Time | Details |
| :--- | :--- | :--- |
| **Preliminary Round Begins** | 13 Nov 2026 (Fri) @ 11:40 AM | Dataset & problem statement released |
| **Workshop 1** | 17 Nov 2026 (Tue) | Online Data Science & Analytics session |
| **Submission Deadline** | **19 Nov 2026 (Thu) @ 12:00 PM (Noon)** | **Strict cutoff (144-hour / 6-day sprint)** |
| **Finalist Announcement** | 28 Nov 2026 (Sat) | Top 10 teams announced |
| **Finalist Briefing & Workshop 2** | 28 & 30 Nov 2026 | Preparation for finalists |
| **Physical Final Round** | **4 Dec 2026 (Fri)** | In-person 15-min pitch at FSKTM, Universiti Malaya |

---

## 3. Preliminary Round Deliverables

All deliverables must be submitted in **PDF format** before **19 Nov 2026, 12:00 PM**.

### Deliverable 1: Dashboard (PDF Format, 5–15 Pages)
* **Structure**: Exactly **one dashboard view per feature-type group** (5 to 15 pages in total).
  * Example feature groups: *Currencies Used, Payment Values, Routing & Path Behaviour, Anomaly Types, Participant & Duration Dynamics, Party Details & Tokens*.
* **Requirements per Dashboard**:
  * Clearly stated **reconstructed business rules** for that feature group.
  * At least **one supporting chart** showing how the rule is reflected in the empirical data against a baseline/comparison group.
  * Static screenshots/PDF exports are completely acceptable (Looker Studio, Power BI, or Python Matplotlib/Seaborn).

### Deliverable 2: Slide Deck (PDF Format, 10–20 Slides Total)
* **Slide Constraints**: 10–20 slides total (including introduction, methodology, and conclusion).
* **Content Structure**:
  1. **Headline Finding & Introduction**: Clear one-sentence quantified claims.
  2. **Methodology & Analytical Workflow**: Step-by-step logic explaining how rules were discovered (plain analytical steps, not low-level code).
  3. **Feature Group Findings**: At most **1 slide per feature-type group** summarizing rules and insights.
  4. **Economic & Behavioural Reasoning**: Why these rules make sense in real-world finance/economics.
  5. **Negative Results & Limitations**: Documented hypotheses that were tested and rejected.

---

## 4. Evaluation Rubric & Scoring Weights

| Category | Weight | Key Judge Expectations |
| :--- | :---: | :--- |
| **Insight Quality** | **45%** | • **Rule Reconstruction Quality (12%)**: Specific trigger conditions, magnitude, scope.<br>• **Explanatory Depth (14%)**: Causal proof, confounders, rejected hypotheses.<br>• **Rule Correctness (9%)**: Proximity to Swift's actual generative rules.<br>• **Specificity (5%)**: Quantified, memorable takeaways.<br>• **Hypothesis Formulation (5%)**: Structured, testable inquiry. |
| **Evidence, Method & Integrity** | **23%** | • **Method Appropriateness (8%)**: Justified, clean analytical approach (avoid over-engineering).<br>• **Claim-Evidence Linkage (7%)**: Every claim backed by a chart/metric.<br>• **Data Preparation Log (5%)**: Concise documentation of anomalies, missing data, and cleaning choices.<br>• **Responsible Data Use (3%)**: Tool disclosure and bias consideration. |
| **Communication** | **20%** | • **Dashboard Quality (8%)**: Clear comparison baselines, informative titles.<br>• **Narrative Flow (6%)**: Cohesive storyline moving from premise to insight to economic impact.<br>• **Visual Clarity (6%)**: One takeaway per chart, clear labels, zero clutter. |
| **Economic Reasoning** | **12%** | • **Economic Rationale (5%)**: Grounded explanation of market mechanisms.<br>• **Evidence Consistency (4%)**: Clear boundary between direct observation vs. inference.<br>• **Coverage & Prioritisation (3%)**: Focusing on high-impact rules across key features. |

> [!TIP]
> **Scoring Pro-Tip from Judges**: A well-argued **negative result** (e.g. proving a hypothesis was tested and invalidated) scores higher than a lucky guess without analytical rigor.

---

## 5. Dataset Architecture & Feature Reference

The dataset (`swift_umdac_datathon_2026_fictitious_payment_data.csv`) is a tabular representation of a **directed temporal pseudograph** of cross-border interbank payments.

| Feature Name | Type / Format | Description & Analytical Notes |
| :--- | :--- | :--- |
| `EPOCH_SECONDS` | Timestamp (Epoch) | Initiation timestamp; convert to UTC/local time to detect diurnal/business-hour patterns. |
| `CURRENCY_CODE` | Categorical (ISO 4217) | Payment currency (USD, EUR, GBP, MYR, CNY, etc.). |
| `USD_AMOUNT` | Numeric (Continuous) | Normalized USD value; inspect for distribution skew and fat-finger scaling errors. |
| `ORDERING_BIC8` | Categorical (BIC/SWIFT) | Sending financial institution. Country can be derived from characters 5–6. |
| `BENEFICIARY_BIC8`| Categorical (BIC/SWIFT) | Receiving financial institution. |
| `BIC8_PATH` | String (Semicolon delimited) | Sequence of correspondent/intermediary banks. Ellipsis (`...`) marks unobserved hops. |
| `CONTINUITY_QFLAG` | Binary (`Y` / `N`) | Whether the entire routing path is observable (`Y`) or discontinuous (`N`). |
| `TOTAL_DURATION` | Numeric (Seconds) | Elapsed processing duration from initiation to observation end. |
| `CURRENCY_CONVERSION_COUNT` | Integer | Number of FX conversion legs along the payment chain. |
| `PARTICIPANT_COUNT` | Integer | Total banking entities in the routing chain. |
| `TRANSACTION_TYPE_CODE` | Categorical | `Direct` (direct bilateral path), `Indirect` (intermediaries), or `Covered` (cover payment leg). |
| `ORDERING_ACCOUNT` | String | Anonymized sender account (`_FAKE_#####`). |
| `BENEFICIARY_ACCOUNT` | String | Anonymized receiver account (`_FAKE_#####`). |
| `ORDERING_DETAILS` / `_TOKENS` | Text / Semantic Tokens | Party name, address, country, IBAN tags, tokenized pattern features. |
| `BENEFICIARY_DETAILS` / `_TOKENS` | Text / Semantic Tokens | Receiving party text and pattern tokens. |
| `ORDERING_TYPE` / `BENEFICIARY_TYPE` | Categorical (`B` / `C`) | `B` = Business / Corporate; `C` = Consumer / Retail Individual. |
| `ANOMALY_TYPE` | Categorical (Target Label) | Labeled fraud/error mechanisms (see taxonomy below). |

### Anomaly Taxonomy:
1. **`ROMANCE_SCAM`**: `C -> C` transactions. High-frequency repeated payments between individuals.
2. **`CEO_SCAM`**: `B -> ...` transactions. Compromised corporate email triggering urgent high-value wire transfers.
3. **`ACCOUNT_REPLACEMENT_SCAM`**: Intercepted legitimate invoices where beneficiary account numbers are swapped with money mule accounts.
4. **`FAT_FINGER_MISTAKE`**: Decimal point / comma misalignment (e.g. $100.00 typed as $10,000.00).
5. **`DUPLICATE_PAYMENT`**: Accidental duplicate dispatch of identical payments within short time windows.

---

## 6. Official Rules & Q&A Insider Advice

* **Data Integrity**: **ONLY the provided Swift dataset** may be used as the primary data source. External primary datasets are strictly forbidden. External macroeconomic benchmarks (e.g., World Bank GDP, IMF trade stats) are allowed solely for calibration/economic explanations with APA citations.
* **Graph Modeling**: Payments are **not independent rows**. They are paths and chains. Examine account linkage, chain duration, and multi-leg cover payments.
* **AI Assistance**: Generative AI and LLMs are explicitly permitted for coding, feature engineering, and ideation without declaration. However, the team must defend and understand all reasoning.
* **Design Simplicity**: Do not waste time on fancy visual flourishes. Ensure clear labels, uncluttered layouts, explicit baselines, and one takeaway per chart.
