# Rule ablation ranking (local proxy scorer)

- Baseline (all rules on): **99.10 / 100**
- Seed noise (same code, different random seed): **0.01** points
- Drop = baseline score minus score with that one rule switched off. Bigger drop = more important rule.
- Scores come from our own local scorer, not the official leaderboard.

| Rank | Rule | How it was switched off | Score drop | Δ dist JSD | Δ text JSD | Δ Theil's U MAE | Δ graph |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | Which bank pays which bank | Receiver bank shuffled across rows | **0.94** | +0.0059 | +0.0003 | +0.00292 | +0.0445 |
| 2 | 5% swapped endpoints and hidden '...' links | No swaps, no hidden links | **0.87** | +0.0212 | +0.0001 | +0.00112 | +0.0130 |
| 3 | 1/e rule for number of stops | Same average stops, Poisson shape | **0.63** | +0.0187 | +0.0002 | +0.00083 | +0.0025 |
| 4 | Receiver address from the mirror customer table | Address in the bank's own country | **0.42** | -0.0000 | +0.0166 | +0.00012 | +0.0000 |
| 5 | A few big customers send most payments | Each bank's rows spread evenly over its accounts | **0.37** | +0.0079 | -0.0005 | +0.00465 | +0.0000 |
| 6 | Office-hours calendar | Uniform week, weekday and hour | **0.36** | +0.0120 | +0.0001 | -0.00002 | +0.0001 |
| 7 | The route decides the currency | Currencies shuffled across rows | **0.15** | +0.0000 | +0.0004 | +0.00439 | +0.0002 |
| 8 | Text tied to its account, bank and country | Text pairs shuffled across rows | **0.13** | +0.0000 | +0.0000 | +0.00447 | +0.0000 |
| 9 | 6 fraud types | No fraud rows | **0.08** | +0.0011 | +0.0000 | +0.00135 | +0.0001 |
| 10 | Duration = bank speeds + link delays | Durations shuffled across rows | **0.06** | +0.0000 | -0.0000 | +0.00185 | +0.0001 |
| 11 | Human-style rounding | All amounts left at 2 decimals | **0.05** | +0.0017 | +0.0000 | +0.00000 | +0.0000 |
| 12 | Amount depends on country, bank tier, business/consumer | Amounts shuffled across rows | **0.03** | -0.0000 | +0.0002 | +0.00100 | +0.0001 |
| 13 | Covered decided by the bank pair | Same Covered rate, random pairs | **0.01** | +0.0001 | +0.0002 | +0.00017 | -0.0001 |
| 14 | Daily exchange-rate walk | Each currency's average rate every day | **0.00** | +0.0001 | +0.0000 | +0.00000 | +0.0000 |
