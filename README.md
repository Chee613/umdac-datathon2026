# UMDAC Datathon 2026 — Swift Case Study: Synthetic Cross-Border Payment Reverse Engineering

**Team DDoS**  
- Tan Chee Keat ([@Chee613](https://github.com/Chee613))  
- Yong Jun Onn  
- Wong Zixin  

**Competition**: Universiti Malaya UMDAC Datathon 2026 (Preliminary Round)  
**Challenge**: Reverse-engineering the underlying generative rules, routing logic, and economic behaviour behind 10,000,000 synthetic Swift cross-border payment records.

---

## 🚀 Live Deployments & Endpoints (GitHub Pages)

When hosted on GitHub Pages, the deliverables are directly accessible at dedicated endpoints:

| Endpoint | Description | Link |
| :--- | :--- | :--- |
| **`/`** (Root) | Landing Portal with deliverable cards & direct PDF downloads | [Landing Page](index.html) |
| **`/deck/`** | 20-Slide Detective-Story Presentation Deck (Bento layout, 16:9) | [Launch Slide Deck](deck/index.html) |
| **`/dashboard/`** | 15-Page Executive Rules Register Dashboard with sidebar navigation | [Open Dashboard](dashboard/index.html) |
| **`/dashboard/appendix.html`** | Full Technical Appendix & 20-Column Claim Traceability Matrix | [View Appendix](dashboard/appendix.html) |

---

## 📦 Official Deliverables (`submission/final/`)

All submissions adhere strictly to competition limits and naming guidelines:

1. **Slide Deck (PDF)**: [`submission/final/DDoS_SlideDeck.pdf`](submission/final/DDoS_SlideDeck.pdf)
   - **Page Count**: Strictly 20 slides (16:9 aspect ratio, 1440 × 810 pt)
   - **Content**: 10 hypotheses tested, 6-step payment generation engine, $1/e$ routing law, and 1M simulation re-make.
2. **Executive Dashboard (PDF)**: [`submission/final/DDoS_Dashboard.pdf`](submission/final/DDoS_Dashboard.pdf)
   - **Page Count**: Strictly 15 pages (16:9 aspect ratio, 1440 × 810 pt)
   - **Content**: Bento-style rules register grouped by feature category, 22 validation gates, empirical charts.
3. **Technical Appendix (PDF)**: [`submission/final/DDoS_Technical_Appendix.pdf`](submission/final/DDoS_Technical_Appendix.pdf)
   - **Page Count**: 15 pages (4:3 aspect ratio, 1440 × 1080 pt)
   - **Content**: In-depth mathematical formulations, code reproduction recipes, and data dictionaries.

---

## 📂 Repository Structure

```text
umdac-datathon2026/
├── index.html                   # Root landing portal for GitHub Pages
├── deck/                        # Slide deck web endpoint (/deck/)
│   ├── index.html               # 20 interactive presentation slides
│   ├── style.css                # Presentation styling & slide transitions
│   └── assets/                  # Team photos, detective illustrations, icons
├── dashboard/                   # Rules dashboard web endpoint (/dashboard/)
│   ├── index.html               # 15 interactive dashboard pages
│   ├── appendix.html            # Technical appendix page
│   ├── rules.js                 # Structured rules data registry
│   ├── style.css                # Base dashboard styles & print media rules
│   ├── theme.css                # Sidebar, typography, & card theme
│   └── theme.js                 # Dynamic page navigation & layout engine
├── submission/                  # Submission deliverables
│   └── final/                   # Official preliminary submission PDFs
│       ├── DDoS_SlideDeck.pdf
│       ├── DDoS_Dashboard.pdf
│       └── DDoS_Technical_Appendix.pdf
├── analysis/                    # Python analytical pipeline & chart scripts
│   ├── charts/                  # High-resolution empirical verification charts
│   ├── 00_convert.py .. 37_*.py # Complete analytical & verification scripts
│   └── MASTER_REFINED_RULES_FINAL.md # Comprehensive reverse-engineered rules spec
├── shared/                      # Shared assets, logos, and fonts
├── competition_docs/            # Official competition rules, handbook, & rubrics
└── COMPETITION_SUMMARY.md       # Full contest summary & problem domain guide
```

---

## 🛠️ Analysis & Reproduction

The analysis scripts use DuckDB and standard Python data science libraries:

```powershell
# Install dependencies
pip install duckdb pandas numpy matplotlib seaborn pypdf

# Export dashboard & deck to PDF via headless Chrome
chrome --headless=new --disable-gpu --no-pdf-header-footer --run-all-compositor-stages-before-draw --virtual-time-budget=8000 --print-to-pdf=submission/final/DDoS_SlideDeck.pdf "file:///$PWD/deck/index.html"
chrome --headless=new --disable-gpu --no-pdf-header-footer --run-all-compositor-stages-before-draw --virtual-time-budget=8000 --print-to-pdf=submission/final/DDoS_Dashboard.pdf "file:///$PWD/dashboard/index.html"
```
