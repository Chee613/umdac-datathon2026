# v3: three-tier deck and dashboard

v3 keeps all of v2's content (the parity check found 0 numbers missing: deck 327/327, dashboard 408/408). It is laid out so a reader with no background can follow it.

Every rule page and slide has three tiers:
1. **The rule:** one plain sentence, a simple picture (dot grid, receipt, staircase, week blocks, account anatomy), and an "In plain words" line. The original wording follows as "Full rule".
2. **The numbers to remember:** three big numbers. On the dashboard, this tier also holds the charts against a baseline.
3. **The details:** every rule card (when / what changes / by how much / does not apply / recipe), then how we found it, the alternative we tested, the interpretation and the limits.

- `deck.html`: 20 slides. Slides 7–15 use the three tiers. Each rule card on the dashboard opens with its one-sentence rule and a big number.
- `dashboard.html`: 15 pages.
  - D7 is split into D7 (account numbers) and D7b (payees and senders).
  - D0 adds a glossary for beginners.
  - Rule data is in `rules.js`, where PTY-3 and PTY-4 now sit on D7b.

## Export

```bash
./v3/export.sh
```

This writes `submission/DDoS2.0_SlideDeck_v3.pdf` and `submission/DDoS2.0_Dashboard_v3.pdf`. Do not commit the PDFs.
