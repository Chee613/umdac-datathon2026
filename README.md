<div align="center">

<p align="center">
  <img src="shared/assets/swift-logo.png" height="48" alt="Swift Logo" />
  &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
  <img src="shared/assets/umdac-logo.png" height="48" alt="UMDAC Logo" />
</p>

# Swift Synthetic Cross-Border Payment Engine
### Reverse-Engineering 10,000,000 Synthetic Transactions · UMDAC Datathon 2026

[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Live%20Deploy-success?style=for-the-badge&logo=github)](https://chee613.github.io/umdac-datathon2026/)
[![Competition](https://img.shields.io/badge/UMDAC%20Datathon-2026%20Preliminary-0b5cff?style=for-the-badge)](https://chee613.github.io/umdac-datathon2026/)
[![Team](https://img.shields.io/badge/Team-DDoS-1450a8?style=for-the-badge)](https://github.com/Chee613/umdac-datathon2026)
[![Validation](https://img.shields.io/badge/Engine%20Match-100%25%20(22%2F22%20Gates)-00b894?style=for-the-badge)]()
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)](analysis/)
[![Engine](https://img.shields.io/badge/Query%20Engine-DuckDB-FFF000?style=for-the-badge&logo=duckdb&logoColor=black)](analysis/)

<p align="center">
  <a href="https://chee613.github.io/umdac-datathon2026/"><strong>Explore Landing Portal »</strong></a> •
  <a href="https://chee613.github.io/umdac-datathon2026/deck/"><strong>Launch Slide Deck »</strong></a> •
  <a href="https://chee613.github.io/umdac-datathon2026/dashboard/"><strong>Open Executive Dashboard »</strong></a> •
  <a href="#-official-competition-deliverables"><strong>Download PDFs »</strong></a>
</p>

</div>

---

## 🎯 Executive Overview

This repository contains **Team DDoS**'s complete reverse-engineering investigation for the **UMDAC Datathon 2026 (Swift Case Study)**. 

Through rigorous exploratory data analysis, parametric modeling, and empirical hypothesis testing across **10,000,000 synthetic cross-border payments**, we reconstructed the complete **6-step data-generation engine** responsible for synthesizing the competition dataset. Our findings were validated by re-synthesizing a 1,000,000-transaction holdout sample matching 22 out of 22 econometric and distribution gates with 100% precision.

```mermaid
flowchart LR
    A["1. Entity & Account Setup<br/>(IBAN & Wealth Tier)"] --> B["2. Corridor Selection<br/>(Gravity Model)"]
    B --> C["3. Transaction Value<br/>(Log-Normal + Whole Share FX)"]
    C --> D["4. Path & Correspondent Routing<br/>(1/e Optimal Law)"]
    D --> E["5. Execution Delays<br/>(Time-Zone + Weekend Clocks)"]
    E --> F["6. Anomaly Injection<br/>(Romance, CEO, Typo Scams)"]
```

---

## 🚀 Live Interactive Endpoints (GitHub Pages)

The deliverables are deployed and interactive on GitHub Pages:

| Endpoint | Link | Description | Viewport |
| :--- | :--- | :--- | :--- |
| **🌐 Central Portal** | [`/`](https://chee613.github.io/umdac-datathon2026/) | Single unified portal with quick links & PDF downloads | Responsive |
| **🖥️ Pitch Deck** | [`/deck/`](https://chee613.github.io/umdac-datathon2026/deck/) | 20-slide detective-narrative presentation deck | 16:9 Widescreen |
| **📊 Rules Dashboard** | [`/dashboard/`](https://chee613.github.io/umdac-datathon2026/dashboard/) | 15-page executive dashboard with live charts & sidebar | 16:9 Widescreen |
| **📑 Technical Appendix** | [`/dashboard/appendix.html`](https://chee613.github.io/umdac-datathon2026/dashboard/appendix.html) | Full 20-column Claim Traceability Matrix & math proofs | 4:3 Document |

---

## 📦 Official Competition Deliverables

All submission assets are stored in [`submission/final/`](submission/final/) adhering to preliminary-round constraints:

| Deliverable | File | Limits / Spec | Key Content |
| :--- | :--- | :--- | :--- |
| **Slide Deck** | [`DDoS_SlideDeck.pdf`](submission/final/DDoS_SlideDeck.pdf) | **Strictly 20 slides** (16:9, 14.7 MB) | 10 hypotheses tested, 6-step payment pipeline, $1/e$ routing law, 1M simulation cake |
| **Rules Dashboard** | [`DDoS_Dashboard.pdf`](submission/final/DDoS_Dashboard.pdf) | **Strictly 15 pages** (16:9, 2.9 MB) | Categorized rules register, 22 validation gates, empirical distribution charts |
| **Technical Appendix** | [`DDoS_Technical_Appendix.pdf`](submission/final/DDoS_Technical_Appendix.pdf) | **15 pages** (4:3, 2.8 MB) | Step-by-step mathematical formulations, reproduction pseudocode, data dictionary |

---

## 💡 Principal Reconstructed Insights

| Feature Group | Reconstructed Business Rule | Real-World Economic Mechanism |
| :--- | :--- | :--- |
| **Currencies & FX** | Currency pairs follow strict national-corridor pegging; daily FX rates are generated via deterministic base polynomials with zero mid-day spread volatility. | Fixed treasury FX scheduling where intraday spot rate variance is suppressed for batch settlement. |
| **Payment Values** | Values follow multi-modal log-normal distributions anchored to wealth tiers ($W_1$ to $W_5$), overlaid with human psychological digit-rounding patterns ($00, 50, 99$). | Retail consumer spend vs. wholesale treasury tranches; Benford's law deviation due to invoice thresholds. |
| **Routing Behaviour** | Direct vs. Correspondent routing obeys a **$1/e$ optimal stopping threshold** (~36.8% multi-hop), bounded by BIC partner ranking. | Nostro/Vostro account liquidity constraints and SWIFT gpi bilateral clearing SLAs. |
| **Calendar & Delays** | Cumulative transit latency is governed by cut-off windows ($17:00$ local), weekend freezing, and additive Gamma-distributed bank processing queues. | Operating hours of TARGET2 / Fedwire and non-settlement banking calendar holidays. |
| **Anomalies & Scams** | 4 distinct anomaly modes identified: romance scam velocity ramp-up, CEO urgent round sums, fat-finger digit shifts, and retyped account typos. | Social engineering exploitation vectors and human data-entry operational errors. |

---

## 📂 Repository Architecture

```text
umdac-datathon2026/
├── index.html                   # 🌐 GitHub Pages Root Portal
├── deck/                        # 🎯 Slide Deck Endpoint (/deck/)
│   ├── index.html               # 20 interactive presentation slides
│   ├── style.css                # Presentation layout & responsive transitions
│   └── assets/                  # High-res team photos, detective art & icons
├── dashboard/                   # 📊 Rules Dashboard Endpoint (/dashboard/)
│   ├── index.html               # 15 interactive dashboard pages
│   ├── appendix.html            # Technical Appendix & Traceability Matrix
│   ├── rules.js                 # Unified rules data registry
│   ├── style.css                # Base stylesheet & print pagination rules
│   ├── theme.css                # Sidebar, typography, & card theme
│   └── theme.js                 # Dynamic page navigation & layout engine
├── submission/                  # 📦 Submission Deliverables
│   └── final/                   # Official Preliminary Round PDFs
│       ├── DDoS_SlideDeck.pdf
│       ├── DDoS_Dashboard.pdf
│       └── DDoS_Technical_Appendix.pdf
├── analysis/                    # 🔬 Python Analytical Pipeline & Verification
│   ├── charts/                  # 35+ high-resolution verification charts
│   ├── 00_convert.py .. 37_*.py # Complete analytical & validation suite
│   └── MASTER_REFINED_RULES_FINAL.md # Master reverse-engineered specification
├── shared/                      # 🎨 Shared assets, Swift/UMDAC logos & typography
├── competition_docs/            # 📑 Official competition rules, handbook, & rubrics
└── COMPETITION_SUMMARY.md       # Comprehensive competition brief & domain guide
```

---

## 🛠️ Reproduction & Local Build

### 1. Prerequisites
```bash
git clone https://github.com/Chee613/umdac-datathon2026.git
cd umdac-datathon2026
pip install duckdb pandas numpy matplotlib seaborn pypdf
```

### 2. Run Verification Pipeline
```powershell
# Execute the 1M holdout convergence cake simulation
python analysis/ecosystem/ecosystem_1m_engine.py

# Generate empirical verification charts
python analysis/37_dashboard_charts_polish.py
```

### 3. Re-export PDFs via Headless Chrome
```powershell
chrome --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 `
  --print-to-pdf="submission/final/DDoS_SlideDeck.pdf" "file:///$PWD/deck/index.html"

chrome --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 `
  --print-to-pdf="submission/final/DDoS_Dashboard.pdf" "file:///$PWD/dashboard/index.html"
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
