# v4: simple deck (judges' view) + appendix

The deck has 20 slides in total, the competition limit: 17 main slides and 3 appendix slides.

**Main slides** show only what the rubric asks for: the answer, method, data preparation, one slide per feature group, cause vs correlation, economic reasoning, negative results, conclusion and references. Each is built around a real chart from `analysis/charts/` or a simple table, with at most 3 numbers and one plain-words line.

**Appendix**
- A1: the hypothesis log and every test (holdout, splits, re-simulation, cross-check)
- A2: every rejected idea, the partly-right items and the open items
- A3: the generator in 23 lines

**Full detail** stays in the v3 dashboard (`v3/dashboard.html`, 15 pages); every slide footer points to its page.

**Content check:** every number in the v3 deck appears in the v4 deck or the v3 dashboard. The only exceptions are 3 rounded labels from v3's drawn pictures (≈52 min, ≈78 min, "93 in 100"); the exact values (51–52 and 77–79 min in chart 02, 93.4%) are in the charts and text.

```bash
./v4/export.sh deck   # writes submission/DDoS2.0_SlideDeck_v4.pdf
```
