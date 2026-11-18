# v2: visual deck and dashboard (all v1 content)

The same content as the round-2 deck (`presentation/`) and dashboard (`dashboard/`), laid out with a clearer visual hierarchy. v2 adds an "In plain words" line to every rule page and bigger headline numbers.

- `deck.html`: 20 slides at 1920 × 1080, in the same order as v1. Feature slides use one template:
  - the rule card (when / what changes / by how much / does not apply / recipe)
  - one chart and 3 numbers
  - how we found it / alternative tested / interpretation
- `dashboard.html`: 14 pages at 1920 × 1440. Rule cards are read directly from `../dashboard/rules.js`, so all 35 v1 rules appear word for word. Charts come from `analysis/charts/`.
- `style.css`: shared look. Blue is the rule, gray is the comparison group, orange is an anomaly or a rejected idea.
- Both pages shrink or grow their charts at load so that every sheet fits its page.

**Parity check:** every number in the v1 PDFs also appears in the v2 PDFs (deck 310/310, dashboard 369/369).

## Export to PDF

```bash
./v2/export.sh            # both
./v2/export.sh deck       # deck only
```

This writes `submission/DDoS2.0_SlideDeck_v2.pdf` (20 pages) and `submission/DDoS2.0_Dashboard_v2.pdf` (14 pages) with headless Chrome. Set `BROWSER_EXE` to use another Chromium browser. Do not commit the PDFs (team rule).
