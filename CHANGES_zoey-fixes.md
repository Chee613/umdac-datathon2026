# What branch `zoey-fixes` changes on top of `onn-v1`

**For teammates and their AI assistants: read this file first.** It explains every change, so you don't have to re-read the whole diff.
To see the exact edits: `git diff onn-v1..zoey-fixes -- presentation dashboard`. For one commit per item: `git log onn-v1..zoey-fixes`.

- **Base:** `onn-v1` (Junonn's deck and dashboard, commit `b9abdb9`). Nothing else in `onn-v1` was removed.
- **Result:**
  - `submission/DDoS2.0_SlideDeck.pdf`: **20 slides** (was 19).
  - `submission/DDoS2.0_Dashboard.pdf`: **14 pages** (unchanged).
  - Both are re-exported with headless Edge, as in `PITCH_DECK_SPEC.md` §8.6.
- **Rule we followed:** every number on a slide comes from a findings file or a script output; nothing is typed from memory. The source is named in each commit message.
- **Where the sources live:**
  - Zixin's findings and scripts are **not** in this repo: `findings/final_rules.md`, `MASTER_FINDINGS.md`, `TEAM_VALIDATION.md`, `junonn_FINDINGS.md`, plus `scripts/` and `results/` on Zixin's machine.
  - New scripts that *are* in this repo: `analysis/32_*`, `analysis/33_*`.

---

## 1. Verified errors fixed (before → after)

| # | Where | Before | After | Source |
|---|---|---|---|---|
| 1 | Slide 15, D11, rule ANO-5, D13 open list | "Even on shared bank pairs scams are Covered 2.5% vs 23.9%, so scams have their own routing recipe (open)" | Covered is fixed per bank pair (0 of 322,631 mixed). On the 368 scam payments whose pair also carries normal traffic, Covered is **2.45% vs 2.45%**, 0 disagreements. The low overall rate (0.84% vs 11.3%) comes from 76.6% of scam multi-bank payments (1,173 of 1,541) running on pairs normal traffic never uses. | final_rules.md §7; junonn §8 |
| 2 | Slide 15 chart (`30_scam_speed_controls.png`), slide 2 card 3, D11, ANO-5 | The strictest group still showed romance at 2.8×, so the title "the gap disappears" was not supported | A 4th group was added: **same exact bank path**. 620 scam payments (CEO 187, AR 137, romance 296); paired median difference **0 s**, **99.8%** within 30 s, all three types at 1.0×. Title kept. | new `analysis/32_scam_same_path.py` → `out/32_scam_same_path.txt` |
| 3 | Slide 8, chart 16, slide 5, D2, RTE-1 | "Direct 6,008,014 of 10M" | Direct = **6,323,280 (63.23%)**; 6,008,014 is "Direct **without** '…'" (the other 315,266 have '…'). The likelihood test compares models on the without-'…' count. | `out/32_scam_same_path.txt` (re-counted) |
| 4 | All slide footers, dashboard captions, 35 rule cards, D13 claim index | "Evidence: out/22 (M1) · DEEP_DIVE.md …": files the judges cannot see | Footers say **"Dashboard D# + data scope (n)"**; captions say "Data: …"; rule cards say "Chart on this page · …"; the D13 column is now "Test that could have failed" | — |
| 5 | Slide 9, slide 17, rule DUR-2, D13 | "Fast bank +7 s" / "~7 s (not 2 s)" | One wording everywhere: **fast bank ≈ 1–3 s at the route ends; a fast middle bank (usually a large bank) adds ≈ 6–7 s** | TEAM_VALIDATION.md (ends 1–3 s, middle 6.0 s); VALIDATED_RANKING.md (middle 7 s) |
| 6 | Slide 13, rule PTY-3 | "1,269,065 receive-only accounts are 219,319 people" (narrow scope; clashed with 452,314 elsewhere) | "All 2.66M payee accounts belong to **452,314** customer numbers (195,355 paid at 2+ accounts, one type and address country at every account)" | junonn §2; TEAM_VALIDATION.md |

## 2. Judge-pass changes (decided by Zixin + Claude, with the reason)

| Where | Change | Why (rubric) | Source |
|---|---|---|---|
| Slide 5 | New **July holdout** strip. Rules were fitted on April–June and tested on July: duration R² 0.9999, 99.55% within 30 s (1,693,923 payments); time of week r = 0.99994 (168 cells, 2,630,798); amount residual mean 0.001 and sd 2.026, against the rule's 0 and 2 (2,757,529). Title now lists the July holdout. The "rules as detectors" strip was dropped (it repeats slide 14). | Methodology is 65% of the slide score: a test in time is the strongest "could fail" test | results/duration/07_july_accuracy.csv, time/04_july_holdout.csv, amount/05_july_holdout.csv |
| Slide 4 | New **re-simulation** strip. Amounts generated from the rule alone: 25th percentile $658 vs $655, median $3,677 vs $3,764, 99th $1.15M vs $1.23M. Romance step correlation: −0.498 simulated vs −0.494 real. The "Test" step now says "July holdout". | Shows the rule *reproduces* the data, not just fits it | results/amount/05_real_vs_simulated_quantiles.csv; final_rules.md §7 |
| Slides 1–2 | Slide 1 subtitle now states the answer. Slide 2: the coloured "81 claims" bar becomes a one-line "How we know" (holdout, re-simulation, then the 81-claim re-run). | The first two slides should carry the result, not team process | — |
| Slide 8, RTE-2 | Quotes the case study ("appears to indicate an incomplete, hidden, or discontinuous path") and answers it with 315,266 A;…;B payments: 0.38% run 30 s+ slower than the pair's direct median (A;B 0.36%, A;X;B 25.8%); 0% need an extra conversion (A;X;B 74.6%). | Tests Swift's own wording; strong evidence that "…" hides no bank | Zixin's scripts/100_ab_hidden_hop.py → results/ab_hidden_hop/01_classes_full_10M.csv |
| Slide 13, D7, D13, PTY-1 | mod 97 now cites **all 1,355,669 IBANs** (was 111,194 accounts). Adds: so the real ISO 13616 checksum passes only 1.03% (= 1/97). | Bigger n, plus a clear "departs from reality" point (2.2) | TEAM_VALIDATION.md, MASTER_FINDINGS.md |
| Slide 15 | Eyebrow now reads "Method showcase (cross-feature: duration × anomalies)" | Slides 14 and 15 should not read as two slides for one feature group | — |
| Slides 3, 9, D3, DUR-1 | Noise evidence "6.9 vs 7.5 s spread (per-bank ≈ 8.5 s)" replaced by the **triangle test**: 2·d(AXB) − d(AB) − d(AX) − d(XB) = **−10.6 s** on 113 all-fast routes. One noise term per payment predicts −10, per bank 0, per link +10. | Model-vs-model test with three distinct predictions; removes 6.9/7.5/8.5/8.7 numbers that disagreed between files | results/member_validation/V2_triangle_test.csv |
| Slide 10, D4, slide 16, FX-3 | New chart **34** (`analysis/33_fx_whole_share_chart.py`). After dividing by the recovered daily rate, 39.4–45.3% of normal payments of 10–20,000 units are whole in their own currency, matching USD's 39.74%; chance gives only 1.5–9.1%. It replaces the rate-line chart, which had no baseline. All FX numbers on these pages now use this one source (EUR 39.75% vs USD 39.74%). | Every chart needs a baseline (4.2/4.3); a chance level is the right one | results/amount/06_round_amounts_in_own_currency.csv (copied to `analysis/out/33_*.csv`, 10 aggregate rows) |
| Slide 20 (references) | Every reference now has a URL or DOI, checked online: BCBS 2009 (bcbs154), ISO 13616-1 (81090), ISO 9362 (84108), IC3 2023 PDF, Lynn et al. 2013 (doi 10.1016/j.joep.2013.01.010), UN WPP. UK Finance's report page needs a login, so its 22 May 2024 press release is cited. The tools line no longer names internal folders. | Competition rules require APA with URL | — |
| Slide 17, D11 | New rejected hypothesis: "Scams have their own routing": 2.45% vs 2.45%. Slide 17 now says 11 rejected; the D11 table says 13. | Well-argued negative result (1.3) | final_rules.md §7 |
| Slide 16 | Alternative 1 now cites the same-path 0 s result | Consistency with fix 2 | — |
| **New slide 18** | **The whole generator in 23 lines of pseudocode**, in run order, each line marked ✓ validated / ≈ estimated / ? open. Conclusion and references move to 19–20, and all counters are now "/ 20". | Rule quality (12%) top band = "precise enough that another team could reproduce the data" | Every number already appears on slides 2–17 / final_rules.md |

Code housekeeping:
- `analysis/_db.py` now reads the `PAYMENTS_PARQUET` env var (falls back to `data/payments.parquet`).
- Running `31_charts_v5.py` re-writes every PNG byte-wise. Only charts 16 and 30 were committed as changed.

## 3. Found but NOT changed (please decide or check)

1. **Slide 12 "26 of 26 countries"**: Zixin's check gives **68 of 69** (the 69th, NZ, is off by exactly 24 h). It was not changed because chart 05 plots only 26 countries; redrawing chart 05 with all 69 would fix both.
2. **Rounding share**: slide 11 says 38.5% (CK, all sizes); slide 10 says 39.75% (Zixin, 10–20,000 units). The scopes differ and are labelled, but one definition would be cleaner.
3. **IBAN count**: slide 13 says "1,380,259 IBAN-style accounts", but the mod-97 test covers 1,355,669. The gap is not explained on the slide.
4. **Repeat payees**: slide 13 says 30.4% vs 17.7% (CK); TEAM_VALIDATION.md says 31.3% vs 17.4%.
5. **CEO big-ticket cluster**: slide 14 says 10% at $3M–$11M; TEAM_VALIDATION.md says 10.5% at $6.0M; final_rules.md says 12–14% at $5.7M.
6. **Mule pool**: slide 17 says "≈ 1,700–1,800 (not 1,360)"; final_rules.md says ~1,359 as a lower bound. Same data, framed differently.
7. **Customer recall tests**: slide 14 says "none in 14 tests"; final_rules.md says 17 tests.
8. **final_rules.md vs its own CSV**: final_rules says the re-simulated median is $3,687 and the 99th percentile $1.20M; the CSV says $3,677 and $1.15M. Slides use the CSV, so final_rules.md needs the fix.
9. **Dashboard layout check was limited**: a script found no overflow on any page, and pages were viewed in a low-resolution browser preview. Every changed slide was checked at full 1920×1080. Please open the dashboard PDF once at 100%.

## 4. How to rebuild the PDFs

From the repo root (Windows):

```powershell
& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=10000 --print-to-pdf="$PWD\submission\DDoS2.0_SlideDeck.pdf" "file:///$($PWD -replace '\\','/')/presentation/index.html"
```

```powershell
& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=10000 --print-to-pdf="$PWD\submission\DDoS2.0_Dashboard.pdf" "file:///$($PWD -replace '\\','/')/dashboard/index.html"
```

Check after export: the deck has 20 pages, the dashboard 14.

## 5. Judgment calls for the team to finalise

Each item below is a choice we made that a teammate may reasonably reverse. Our recommendation comes first.

| # | Decision | Our call | Why | How to undo |
|---|---|---|---|---|
| J1 | Slide 18 "the whole generator in 23 lines" (deck at the 20-slide limit) | **Keep** | Only slide where the full recipe is reproducible (rule quality 12%, correctness 9%). Cost: overlaps slide 7 and dashboard D1, adds no new evidence, dense monospace text, and no free slot is left | `git revert a248e92`, then re-export the PDFs |
| J2 | Slide 5 "detectors" strip replaced by the July holdout | Keep | The detector numbers already sit on slide 14 and D10 | Re-add the strip from onn-v1 |
| J3 | FX rate-line chart (04) replaced by the chance-baseline chart (34) on slide 10 and D4 | Keep | A chart needs a baseline. The recovered EUR rate range (1.101–1.218) stays in the text | Swap `34_fx_whole_share.png` back to `04_hidden_fx_rate.png` |
| J4 | Noise evidence: triangle test instead of the "6.9 vs 7.5 s" spread | Keep | Three models give three different predictions; the old numbers disagreed between files | — |
| J5 | Slide 12 keeps "26 of 26 countries" (not 68 of 69) | Keep for now | Chart 05 shows 26 countries; switching only the text would mismatch the chart | Redraw chart 05 with 69 countries |
| J6 | PDFs in `submission/` | **Do not commit PDFs from now on** (new team rule). The copies committed in `698e99f` are now out of date | The team rule says no PDFs or data in git | `git rm --cached submission/*.pdf` if the team agrees |
| J7 | `analysis/out/33_round_amounts_in_own_currency.csv` (10 aggregate rows) was force-added past the `*.csv` ignore | Fine to keep (no raw rows) | Needed to redraw chart 34 | `git rm --cached` it if "no CSV at all" is preferred |

## 6. Round 2 status (paused 18 Nov, before the visual-polish pass finished)

Done and committed:
- Slide 3 (wrong 6 times, plus stamps), slide 5 (two out-of-sample splits), slide 2 (big numbers), slide 7 (flowchart and step tags)
- Country layer on slides 11 and 13 and on D2, D5, D7
- Slide 13 non-IBAN fix
- Slide 14, slide 17, D9, D10, D11: romance, duplicate and example-rule results
- Dashboard minimum text size raised to 14 px
- D2: RTE-5 card folded into a KPI tile and the Interpretation text, so the charts get their space back

Visual-polish pass (done 18 Nov, on `v1`):
- In-chart text is 1.3× larger on every chart; titles and subtitles keep their size. One helper, `analysis/_chartstyle.py` (`enlarge()`), is called from `save()` in analysis/12, 17, 31 and before `savefig` in 33.
- Layout fixes where the larger text collided: chart 05 note re-wrapped; 06 "no growth" moved clear of the bars; 13 panel titles and labels wrapped; 14 and 16 left labels no longer clipped; 22 and 29 week labels on two lines; 27 row labels on two lines.
- Chart 02 is now light-to-dark blue by route length (no orange); chart 13's comparison bars are gray.
- Legends in charts 02, 14 and 34 are now direct labels (34 uses leader lines).
- All 18 charts used by the deck and dashboard were checked by eye. The deck (20 pages) and dashboard (14 pages) were re-exported and every page was viewed at reduced size. **Not done:** a full-resolution check of the dashboard PDF at 100%.
- PDFs were exported with headless **Chrome**, because Edge is not installed at the §4 path on this machine. The flags are the same.
- The PDFs are re-exported locally, not committed (J6).
