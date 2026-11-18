# Handover: branch `v2-visual` (18 Nov 2026)

Deadline: **19 Nov 2026, 12:00**. Deliverables are PDFs: slide deck (10–20 slides) and dashboard (5–15 pages).

## 1. Final submission set

| Deliverable | Source (HTML) | PDF (committed) | Pages |
|---|---|---|---|
| Slide deck | `v5/deck.html` | `submission/final/DDoS2.0_SlideDeck.pdf` | 20 (17 main + 3 appendix) |
| Dashboard | `v6/dashboard.html` | `submission/final/DDoS2.0_Dashboard.pdf` | 15 |
| Technical appendix to the dashboard | `v6/appendix.html` | `submission/final/DDoS2.0_Technical_Appendix.pdf` | 15 |

The three final PDFs are committed in `submission/final/` (an exception to team rule J6). Older PDFs stay out of git. Re-export with the commands in section 4.

## 2. What was updated

### Charts (`analysis/`)
- Round-2 chart polish from `CHANGES_zoey-fixes.md` is done:
  - New helper `analysis/_chartstyle.py` (`enlarge()`) makes axis text about 1.3× larger. It is used by `12_charts.py`, `17_charts_pass3.py`, `31_charts_v5.py` and `33_fx_whole_share_chart.py`.
  - Chart 02 is recoloured blue, chart 13 uses gray comparison bars, chart 14 has direct labels, and chart 34 uses leader lines.
- Formal chart titles. No slang; each title states the finding. Affected charts: 01, 05, 13, 14, 30 and 31.
- All PNGs in `analysis/charts/` were regenerated.

### Verification of the Antigravity ecosystem claims
- `analysis/34_check_ecosystem_claims.py` and `35_check_ecosystem_more.py` are independent re-tests on the full 10M rows. Outputs are in `analysis/out/34_*.txt` and `35_*.txt`.
- `analysis/ECOSYSTEM_VERIFICATION.md` records which claims are confirmed, estimated or not used.
- Only confirmed claims went into the deliverables. Examples:
  - payee record at 1,000,000 − n
  - Weibull slow-bank delay
  - Covered/Indirect fixed per bank pair (0 mixed of 618,342)
  - floor rounding
  - ICC ≈ 0
  - UTC flip
- `analysis/MASTER_REFINED_RULES_FINAL.md` and `analysis/ecosystem/` are Antigravity's raw output. They are kept for reference and are **not** a source of truth.

### Deliverable versions (each folder is self-contained HTML + `style.css`)
| Folder | What it is | Status |
|---|---|---|
| `v2/` | First visual redesign, with all v1 content kept (0 numbers lost vs v1) | superseded |
| `v3/` | Three-tier deck, 15-page dashboard (0 numbers lost vs v2) | superseded |
| `v4/` | Simpler deck: 17 main slides + appendix A1–A3, more charts; data-dictionary screenshot on slide 6 | superseded |
| `v5/` | **Final deck**: formal wording for a zero-knowledge judge ("Rule (pseudocode)", "Explanation"); `v5/dashboard.html` = formal full dashboard | deck = final |
| `v6/` | **Final dashboard**: one headline, KPIs, two large charts and one line per rule on each page; `appendix.html` = the full v5 rule cards | final |

- `shared/assets/data_dictionary_bic8_path.png` is the data-dictionary screenshot that the "…" claim contradicts. It is used on deck slide 6.

## 3. Still needs work (highest value first)

1. **Confirm a third PDF is allowed.** Ask the organisers whether the technical appendix may be submitted. If not:
   - submit only the deck and dashboard, or
   - merge the 15 appendix sections into the dashboard (this would exceed 15 pages, so it would need trimming).
2. **Full 100%-zoom proof-read of the three final PDFs.** Only sample pages were rendered and checked.
3. **Small charts:**
   - On dashboard D11 the scam-speed chart is small.
   - On appendix D2/D9 the charts shrink to fit and their text is hard to read.
4. **Ecosystem claims not re-tested** (kept out of the deliverables):
   - three speed tiers
   - fat-finger order
   - CEO low-tier 2× skew
   - SAR/QAR/XOF drift
   - rounding-mix shares
   - 615 vs 441 mule accounts

   The 1M-simulation chart (`analysis/charts/22_1m_convergence_cake_validation.png`) and the "97.62 rubric score" are self-graded, so they are not used.
5. **Open number conflicts from `CHANGES_zoey-fixes.md` §3.** Pick one definition each and use it everywhere:
   - 26 of 26 vs 68 of 69 countries
   - 38.5% vs 39.75% rounding
   - 1,380,259 vs 1,355,669 IBANs
   - 30.4% vs 31.3% repeats
   - CEO cluster definition
   - mule-pool framing
   - recall tests 14 vs 17
   - `final_rules.md` vs CSV mismatch
6. **Team v1 sources are out of date.** `presentation/`, `dashboard/` and `dashboard/rules.js` on v1 do not have the ecosystem corrections (for example 999,999 → 1,000,000 − n, Gamma → Weibull). Either port them or treat v5/v6 as the only source.
7. **Team Google Doc** is not updated with v4–v6 or with the verification results.
8. `.tmp/` (DuckDB spill, about 19 GB) is now in `.gitignore`. It is safe to delete locally.

## 4. How to preview and export

**Preview** (no PDF export needed while editing):
```bash
python -m http.server 8765
```
Then open:
- http://localhost:8765/v5/deck.html
- http://localhost:8765/v6/dashboard.html
- http://localhost:8765/v6/appendix.html

`.claude/launch.json` has the same command under the name `deck-and-dashboard`.

**Export to PDF** (headless Chrome, run from the repo root with the preview server running):
```bash
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --no-pdf-header-footer --virtual-time-budget=15000 --print-to-pdf=submission/final/DDoS2.0_SlideDeck.pdf http://localhost:8765/v5/deck.html
```
```bash
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --no-pdf-header-footer --virtual-time-budget=15000 --print-to-pdf=submission/final/DDoS2.0_Dashboard.pdf http://localhost:8765/v6/dashboard.html
```
```bash
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --no-pdf-header-footer --virtual-time-budget=15000 --print-to-pdf=submission/final/DDoS2.0_Technical_Appendix.pdf http://localhost:8765/v6/appendix.html
```
`v2/`–`v4/` each have an `export.sh` with the same commands. `v5/` and `v6/` do not; use the commands above.

**Editing notes:**
- Pages are rendered by JavaScript from data arrays inside each HTML file. The dashboard rule text is in `rules.js` next to it.
- A fit loop shrinks chart frames until each page fits. Pages that still overflow get the `tight` / `tighter` classes.
- After a chart PNG changes, add `?v=N` to the URL or hard-reload; otherwise the browser shows the cached image.
