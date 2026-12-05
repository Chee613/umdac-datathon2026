<div align="center">

<p align="center">
  <img src="shared/assets/swift-logo.png" height="48" alt="Swift Logo" />
  &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
  <img src="shared/assets/umdac-logo.png" height="48" alt="UMDAC Logo" />
</p>

# Swift Synthetic Cross-Border Payment Engine
### Reverse-Engineering 10,000,000 Synthetic Transactions · UMDAC Datathon 2026

[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Live%20Deploy-success?style=for-the-badge&logo=github)](https://chee613.github.io/umdac-datathon2026/)
[![Competition](https://img.shields.io/badge/UMDAC%20Datathon-2026%20Grand%20Finale-0b5cff?style=for-the-badge)](https://chee613.github.io/umdac-datathon2026/)
[![Team](https://img.shields.io/badge/Team-DDoS-1450a8?style=for-the-badge)](https://github.com/Chee613/umdac-datathon2026)
[![Score](https://img.shields.io/badge/Leaderboard-95.96%20%C2%B7%205th%20of%2010-00b894?style=for-the-badge)](final/PITCH_STORYLINE.md)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)](final/generator/)

<p align="center">
  <a href="https://chee613.github.io/umdac-datathon2026/"><strong>Landing Portal »</strong></a> •
  <a href="https://chee613.github.io/umdac-datathon2026/final/deck/"><strong>Final Pitch »</strong></a> •
  <a href="https://chee613.github.io/umdac-datathon2026/preliminary/deck/"><strong>Preliminary Deck »</strong></a> •
  <a href="https://chee613.github.io/umdac-datathon2026/final/dashboard/"><strong>Rules Dashboard »</strong></a>
</p>

</div>

---

## 🎯 Overview

This repository holds **Team DDoS**'s work for the **UMDAC Datathon 2026 (Swift case study)**, in two rounds:

| Round | Folder | What it is |
| :--- | :--- | :--- |
| **Preliminary** | [`preliminary/`](preliminary/) | Reverse-engineering the rules behind 10,000,000 synthetic Swift payments: analysis, 20-slide deck, rules dashboard and PDFs |
| **Grand Finale** | [`final/`](final/) | A Python generator that rebuilds the data from those rules, plus the final pitch deck |

---

## 🏁 Grand Finale (final round)

We turned the reconstructed rules into a generator that writes **1,000,000 brand-new payments** without copying any
real record. The final submission (**v57**) scored **95.95** on the official leaderboard; our best there was **95.96**
(v53), **5th of 10 teams**. On our local scorer (Jensen–Shannon distance and Theil's U, the measures named in the brief)
v57 scores **99.31 / 100** on the practice sample and **99.34** on a fresh sample it never saw. Two real samples score
99.31 against each other, so that is level with real data.

| Deliverable | Location | Notes |
| :--- | :--- | :--- |
| **Final pitch deck** | [`final/deck/`](final/deck/index.html) · [live](https://chee613.github.io/umdac-datathon2026/final/deck/) | 29 slides plus an appendix, in plain language with analogies; arrow keys, F for fullscreen, `?print=1` for PDF |
| **Final deck PDF** | [`final/submission/DDoS_Final_SlideDeck.pdf`](final/submission/DDoS_Final_SlideDeck.pdf) | PDF export of the final pitch (14.5 MB) |
| **Pitch storyline** | [`final/PITCH_STORYLINE.md`](final/PITCH_STORYLINE.md) | Verified facts, rubric map, slide-by-slide script, likely judge questions |
| **Final submission (v57)** | [`final/generator/dist/submission_v57.zip`](final/generator/dist/submission_v57.zip) | 4.70 MB unpacked (limit 5 MB); `main.py` with `__main__()` writes `output.csv`. Source in [`submission/`](final/generator/submission/) and [`experiments/v57/`](final/generator/experiments/v57/) |
| **Changelog** | [`final/generator/CHANGELOG.md`](final/generator/CHANGELOG.md) | Every version v37 → v57 with local and leaderboard scores |
| **Generator source** | [`final/generator/submission/`](final/generator/submission/) | Final `v57` source (`gen/` + `ref/`): 7 rule domains across banks & routes, accounts, calendar, currency, amounts, fraud, and MT103 text |
| **Local scorer** | [`final/generator/scorer/`](final/generator/scorer/) | `score.py`, `score_plus.py`, sample builder and all score reports |
| **Rule ranking** | [`final/generator/ablation/`](final/generator/ablation/ablation_ranking.md) | Each rule switched off one at a time to measure what it is worth |
| **Competition documents** | [`final/competition_docs/`](final/competition_docs/) | Final-round case study and finalists' briefing |

**Hard limits, all checked:** 4.70 of 5 MB, about 30 minutes in the official Docker image on a busy laptop (limit 60),
0 of our rows identical to any of the 10M real rows, the same output on every run.

---

## 🚀 Live Endpoints (GitHub Pages)

| Endpoint | Link | Description |
| :--- | :--- | :--- |
| **🌐 Central Portal** | [`/`](https://chee613.github.io/umdac-datathon2026/) | Landing page with links to every deliverable |
| **🏁 Final Pitch** | [`/final/deck/`](https://chee613.github.io/umdac-datathon2026/final/deck/) | 29-slide Grand Finale presentation plus appendix |
| **🖥️ Preliminary Deck** | [`/preliminary/deck/`](https://chee613.github.io/umdac-datathon2026/preliminary/deck/) | 20-slide detective-narrative presentation |
| **📊 Rules Dashboard** | [`/final/dashboard/`](https://chee613.github.io/umdac-datathon2026/final/dashboard/) | The 37 rules by generator step, with evidence charts; works on phones |
| **📊 Round-one Dashboard** | [`/preliminary/dashboard/`](https://chee613.github.io/umdac-datathon2026/preliminary/dashboard/) | 15-page executive dashboard with charts |
| **📑 Technical Appendix** | [`/preliminary/dashboard/appendix.html`](https://chee613.github.io/umdac-datathon2026/preliminary/dashboard/appendix.html) | 20-column claim traceability matrix |

---

## 📦 Preliminary Round Deliverables

The preliminary submission PDFs are in [`preliminary/submission/final/`](preliminary/submission/final/):

| Deliverable | File | Limits / Spec | Key Content |
| :--- | :--- | :--- | :--- |
| **Slide Deck** | [`DDoS_SlideDeck.pdf`](preliminary/submission/final/DDoS_SlideDeck.pdf) | **Strictly 20 slides** (16:9, 14.7 MB) | 10 hypotheses tested, 6-step payment pipeline, $1/e$ routing law, 1M simulation |
| **Rules Dashboard** | [`DDoS_Dashboard.pdf`](preliminary/submission/final/DDoS_Dashboard.pdf) | **Strictly 15 pages** (16:9, 2.9 MB) | Categorized rules register, 22 validation gates, distribution charts |
| **Technical Appendix** | [`DDoS_Technical_Appendix.pdf`](preliminary/submission/final/DDoS_Technical_Appendix.pdf) | **15 pages** (4:3, 2.8 MB) | Mathematical formulations, reproduction pseudocode, data dictionary |

```mermaid
flowchart LR
    A["1. Entity & Account Setup<br/>(IBAN & Wealth Tier)"] --> B["2. Corridor Selection<br/>(Gravity Model)"]
    B --> C["3. Transaction Value<br/>(Log-Normal + Whole Share FX)"]
    C --> D["4. Path & Correspondent Routing<br/>(1/e Optimal Law)"]
    D --> E["5. Execution Delays<br/>(Time-Zone + Weekend Clocks)"]
    E --> F["6. Anomaly Injection<br/>(Romance, CEO, Typo Scams)"]
```

---

## 💡 Principal Reconstructed Insights

| Feature Group | Reconstructed Business Rule | Real-World Economic Mechanism |
| :--- | :--- | :--- |
| **Currencies & FX** | 93.4% of payments use the first bank's home currency; otherwise EUR and USD are about 11× more likely. Daily FX moves up to ±1.5% a day. | Liquidity is needed in the home currency, with reserve currencies as the fallback. |
| **Payment Values** | Log-normal amounts by country and bank tier, about 7× larger per company side, then human rounding (62% exact, 22% whole, 16% round steps). | Retail versus corporate payments; people round invoices. |
| **Routing Behaviour** | Payments follow fixed bank pairs; after each bank there is a **1/e ≈ 37%** chance of one more stop, so 63.2% go direct. | Correspondent (nostro/vostro) relationships decide where money flows. |
| **Calendar & Delays** | A 13-week calendar in the first bank's time zone, few weekend payments, and time taken = bank delays + link delays + a small wait. | Banks' working hours and processing queues. |
| **Anomalies & Scams** | Six fraud types (0.07% of rows), each with its own pattern; scam money goes to a shared pool of mule accounts. | Social engineering and data-entry errors. |

---

## 📂 Repository Architecture

```text
umdac-datathon2026/
├── index.html                   # 🌐 GitHub Pages root portal
├── links/                       # 🔗 Team link page (/links/)
├── shared/                      # 🎨 Shared logos, tokens and motion script (used by both rounds)
├── data/                        # 💾 Source 10M dataset (gitignored; place Swift CSV/parquet here)
├── preliminary/                 # 📁 Preliminary round
│   ├── deck/                    # 20-slide presentation (/preliminary/deck/)
│   ├── dashboard/               # 15-page rules dashboard + technical appendix
│   ├── submission/final/        # Official preliminary PDFs (SlideDeck, Dashboard, Technical Appendix)
│   ├── analysis/                # DuckDB analysis scripts (00..37), charts and ecosystem engine
│   ├── competition_docs/        # Preliminary rules, handbook and rubrics
│   └── COMPETITION_SUMMARY.md   # Competition brief and domain guide
└── final/                       # 📁 Grand Finale
    ├── PITCH_STORYLINE.md       # Pitch script, facts and Q&A
    ├── deck/                    # 29-slide final pitch + appendix (/final/deck/)
    ├── dashboard/               # The 37 rules by generator step, with evidence charts (/final/dashboard/)
    ├── submission/              # Final deck PDF (DDoS_Final_SlideDeck.pdf)
    ├── competition_docs/        # Final-round case study and finalists' briefing
    └── generator/               # Dataset generator
        ├── submission/          # Final v57 source: main.py, gen/ (7 modules), ref/ (17 ref tables)
        ├── dist/                # Versioned submission ZIPs; submission.zip & submission_v57.zip are final
        ├── build_ref/           # Builds ref/ from the 10M rows (aggregate counts only)
        ├── scorer/              # Local scorer (score.py, score_plus.py, acct_graph_check.py) & reports
        ├── ablation/            # Rule ranking by switching rules off
        ├── experiments/         # Source and notes for each version, v35 to v57
        ├── tools/               # Submission checker and offline Docker evaluator
        ├── CHANGELOG.md         # Version history (v37 → v57) with local & leaderboard scores
        └── GEMINI_PROMPT.md     # Generator specification and build constraints
```

---

## 🛠️ Reproduction & Local Build

### 1. Prerequisites
```bash
git clone https://github.com/Chee613/umdac-datathon2026.git
cd umdac-datathon2026
pip install duckdb polars numpy scipy pandas anyascii faker pycountry psutil matplotlib pypdf
```
The 10M-row source data goes in `data/` (not committed): `data/payments.parquet` (plus `swift_umdac_datathon_2026_fictitious_payment_data.csv` / `payments_ordered.parquet` for preliminary scripts).

### 2. Final round: run, verify (Windows / Docker) and score the generator (`v57`)
```powershell
# Generate 1,000,000 rows into final/generator/submission/output.csv
cd final/generator/submission; python -c "import main; main.__main__()"; cd ../../..

# Full local checks: zip size (<5 MB), fresh-unzip run, format, zero copied rows, determinism
python final/generator/tools/check_submission.py --check-determinism

# Offline grader simulation inside Jupyter SciPy Docker (--network none)
powershell -ExecutionPolicy Bypass -File final/generator/tools/run_in_docker.ps1

# Score against disjoint real samples (build cache once with build_samples.py)
python final/generator/scorer/build_samples.py
python final/generator/scorer/score.py --target final/generator/submission/output.csv --name final_v57
python final/generator/scorer/score_plus.py --target final/generator/submission/output.csv --name final_v57
```

### 3. Preliminary round: verification pipeline and PDFs
```powershell
python preliminary/analysis/ecosystem/ecosystem_1m_engine.py
python preliminary/analysis/37_dashboard_charts_polish.py

chrome --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 `
  --print-to-pdf="preliminary/submission/final/DDoS_SlideDeck.pdf" "file:///$PWD/preliminary/deck/index.html"
```

---

## 👥 Team DDoS

| Member | Role & Focus | GitHub |
| :--- | :--- | :--- |
| **Tan Chee Keat** | Lead Analyst & Pipeline Architect | [@Chee613](https://github.com/Chee613) |
| **Yong Jun Onn** | Generative Modeling & Routing Logic | Team DDoS |
| **Wong Zixin** | Anomaly Detection & UI/UX Design | Team DDoS |

---

<div align="center">
<sub>UMDAC Datathon 2026 · Organised by Universiti Malaya Data Analytics Club (UMDAC) in collaboration with Swift</sub>
</div>
