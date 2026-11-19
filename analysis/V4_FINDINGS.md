# Version 4: new findings, with proof and rubric fit

Fourth pass over all 10,000,000 payments, aimed at the questions the whole team had left open (MASTER "Open items"; earlier passes in [FINDINGS.md](FINDINGS.md), [DEEP_DIVE.md](DEEP_DIVE.md), [HIDDEN_LAYER.md](HIDDEN_LAYER.md); all member claims ranked in [VALIDATED_RANKING.md](VALIDATED_RANKING.md)).

Scripts: `23`, `24–29` in `analysis/`. Outputs in `analysis/out/`. Charts 16–21 in `analysis/charts/`.

**Not in any member doc before this pass:** V2, V3, V5, V6, V7 and V8. V1 independently confirms Zixin's Tab 24 route verdict (her fixed-constant test gives p = 0.55 for 1/e) with a different method. V4 adds detail to an open item.

---

## V1. The route-length dispute is settled by a likelihood test

**Question.** Is a route built as "1/e chance per extra visible bank, 5% '…' mark per link, 5% chance a mark grows" (Chee Keat, Zixin) or "40% per bank slot, 1-in-8 slots masked" (Junonn, MASTER)?

**Test.** I scored both models on the exact shape of every one of the 10M routes: 783 distinct sequences of visible banks and masks.

| Model (round constants as each side wrote them) | Log-likelihood | Chi-square on 276 cells | Direct payments predicted (observed 6,008,014) |
|---|---|---|---|
| 1/e + 5% + 5% extension | **−13,703,912** | **286** | 6,005,145 (1.9 SE) |
| 40% + 1-in-8 masks | −13,703,928 | 315 | 6,000,000 (**5.2 SE**) |
| Both, constants fitted freely | tie (0.5 apart) | 282–284 | — |

![Route model test](charts/16_route_model_test.png)

**Verdict.**
- The two descriptions are one structure. With freely fitted constants they tie.
- With the round numbers each side claims the programmer wrote, 1/e fits better by 15.9 log-likelihood units. The "40%" constant misses the Direct share by 5 standard errors.
- The MASTER's argument ("a hidden link can never produce two adjacent '…'") is wrong. The 5% growth step produces exactly those paths (A;…;…;B).

**Rubric.** 1.3 explanatory depth (two plausible models tested against each other, one rejected); 1.5 correctness (choosing the constants the generator most likely used); 3.3 method (one likelihood test on the full data, nothing fancier).

**Confidence: Strong** (the route shapes alone cannot say whether the generator *thought* in slots or links; they can say which round constants it used).

---

## V2. The exact rounding rule

**Question.** The MASTER lists "the exact rule that chooses 1, 2, 3 significant digits or plain whole units" as open.

**Rule.**
- **38.5% of payments are rounded, whatever their size and whoever the parties are.** USD payments: 37.6–40.8% whole dollars in every size band from $1 to $100M; 38.3–38.8% for all four party pairs.
- **Of the rounded ones:** ~55% only to whole units, ~34% to one significant digit, ~8% to two, ~3% to three. The shares are the same in every size band from $1,000 to $10M.
- **A one-digit amount is mostly made a 1 or a 5.** Leading 1: 45.9%; leading 5: 26.2%. Plain rounding of the same amounts would give 18% and 9%. Digits 2–9 appear at about 40% of their natural rate.
- **Two-digit amounts favour a 5 in second place** (25, 75, …): 22,769 vs ~6,500 for every other second digit.

![Rounding digits](charts/17_rounding_digits.png)

**Real-world sense.** People and treasury systems pay "nice" sums: 1,000, 5,000, 2,500, 7,500. Invoices keep their cents. The fixed 38.5% and the unchanging mix across sizes are generator settings.

**Rubric.** 1.2 rule quality (a rule another team could reproduce); 1.4 specificity; 2.1 economic explanation (round-number preference).

**Confidence: Strong** on shares and the 1/5 preference. **Partial** on the exact mechanism behind the 1/5 snap: it may be a fixed list of "nice" amounts.

---

## V3. Romance payments skip the rounding step entirely

**Finding.** Every label is rounded like normal payments except romance scams.

| Label (USD payments) | Whole-dollar share |
|---|---|
| Normal | 38.6% |
| Duplicate | 39.0% |
| Account replacement | 40.0% |
| Customer recall | 43.1% |
| CEO scam | 35.1% |
| **Romance scam** | **2.2%** |

![Romance unrounded](charts/18_romance_unrounded.png)

**Why it matters.** It joins three other romance-only fingerprints (never start-swapped, never end-swapped, one route and duration copied across a sequence). Together they show romance sequences are built by a **separate code path**: the amount is computed as start × 1.5^(k−1) × noise *after* the normal amount pipeline, so it never passes through rounding.

**Rubric.** 1.3 depth (a mechanism inferred from four independent fingerprints); 1.5 correctness (generator order).

**Confidence: Strong** (181 USD romance payments; 2.2% vs 38.6% is far beyond chance).

---

## V4. Covered pairs are a hub's busiest partners, not a trait of the receiving bank

**Question.** The MASTER's top open item is "which bank pairs are Covered".

**Findings.**
- **It is decided by the pair, not the receiver.** Whether a receiving bank is Covered by one hub says nothing about whether other hubs Cover it (correlation **0.009** across 39,707 hub–receiver pairs).
- **It concentrates on the hub's busiest partners.** Among a hub's partners, the busiest fifth is Covered 35.7% of the time, the quietest fifth 10.3%. Covered pairs carry 78 payments on average vs 28.
- **Same country helps:** 29.2% of same-country hub pairs are Covered vs 16.5% cross-zone.
- **It is not reciprocal:** if A→B is Covered, B→A is Covered 24.6% of the time vs 21.4% otherwise.

![Covered by partner rank](charts/20_covered_by_partner_rank.png)

**Real-world sense.** Banks set up cover arrangements (separate funding through a correspondent) with their main counterparties, where volume justifies the standing setup.

**Rubric.** 1.3 depth (receiver trait tested and ruled out); 2.1 economic explanation.

**Confidence: Partial.** It is a strong tendency, not an exact rule. Cause and effect between "Covered" and "busy" can't be separated in this data.

---

## V5. Anomalies are injected at two different levels

**Finding.** Five labels are applied to **payments**; romance is applied to **customers**.

| Sender of the labelled payment | Median normal payments by that sender |
|---|---|
| Random business payment's sender | 454 |
| Fat finger / recall / duplicate / account replacement | 333 / 297 / 267 / 240 |
| CEO scam | 101 |
| Random business account | 4 |
| **Romance scam** | **0** (68% never make any other payment) |

![Injection level](charts/21_injection_level.png)

**Proof that romance victims are customers, not invented accounts.** All 42 inactive victims with an IBAN carry a customer number inside their own country's block.

**Why it matters.**
- A payment-level label lands on busy senders in proportion to their volume. That is why a "typical" fat-finger victim looks like a big company.
- A customer-level label lands on anyone, mostly people who never otherwise send.
- This tells teams to compare anomaly senders with a *payment-weighted* baseline, not an account-weighted one, or they will report a false "anomalies hit big companies".

**Rubric.** 1.3 depth (a confounder that would mislead naive comparisons); 3.3 method (choice of the right baseline).

**Confidence: Strong.**

---

## V6. Slow-bank delays are best described by a Gamma distribution with shape 2

**Question.** The MASTER says "how tier and speed are assigned" is open.

**Finding.** Estimated delays of 2,412 slow banks were compared against four candidate distributions (Kolmogorov–Smirnov distance; smaller is better).

| Law | KS distance |
|---|---|
| **Gamma, shape 2, scale ~13.5 min (mean ~27 min)** | **0.040** |
| Log-normal | 0.080 |
| Exponential | 0.115 |
| Uniform | 0.461 |

![Slow bank gamma](charts/19_slow_bank_gamma.png)

**Why it matters.** The per-payment noise is also a Gamma with shape 2 (scale 5 s, MASTER). The programmer appears to reuse one recipe, "Gamma(2, scale)", at two time scales.

**Also confirmed:** slow banks are 53–57% of the four smaller size fifths and 32% of the largest fifth.

**Rubric.** 1.2 rule quality (a distribution with parameters); 1.5 correctness.

**Confidence: Partial.** It is the best of four laws, but still above the 0.028 threshold for an exact fit. The delays are estimated from payment floors, which adds noise, so this is the most likely law, not a proven one.

---

## V7. The file order hides nothing beyond two injected blocks (negative result)

**What we tested.** With a row-numbered copy of the raw file:
- Neighbouring rows share a sender 0.048% of the time vs 0.023% by chance. The tiny excess is entirely romance and duplicate blocks.
- File position vs time: correlation −0.002. File position vs amount: −0.0004.
- **No anomaly row has its unaltered original within 5 rows** (0 of 7,006). A fat finger changes the payment in place; no correct-amount twin is kept anywhere.

**Why it matters.** It closes a door every team might try: the exact fat-finger multiplier cannot be read payment by payment, so "×10^k with five equal options" stays a model fit. It also confirms the file is shuffled after the romance and duplicate blocks are written.

**Rubric.** 1.3 depth (a well-argued negative result scores above a lucky guess); 2.3 coverage (says what cannot be learned).

**Confidence: Strong** (negative).

---

## V8. The $5.7M CEO cluster is a second size distribution, not a fixed amount

**Question.** The MASTER asks "what the ≈ $5.7M CEO cluster is".

**Findings.**
- 95 of 945 CEO payments (10%) sit between $3M and $11M. That is a log-normal bump centred at **$5.68M** with a spread of only 0.35 in log units, vs 3.67 for CEO amounts overall.
- **It is not one fixed number in any currency.** Converted back with each day's rate, only a handful are round in their own currency (5,000,000 EUR twice, 5,000,000 / 4,000,000 / 3,000,000 CHF, $5,000,000). The rest are spread out like ordinary amounts that pass through rounding.
- It leans to senders in the five largest economies (57% vs 39% for other CEO scams).

**Real-world sense.** Business email compromise has a "big ticket" tier: a few attacks target multi-million transfers, while most ask for amounts that look plausible for the victim.

**Rubric.** 1.4 specificity; 2.1 economic explanation.

**Confidence: Partial** (95 rows).

---

## How v4 lifts the rubric

| Rubric item | Weight | What v4 adds |
|---|---|---|
| 1.2 Rule reconstruction | 12% | Exact rounding rule (V2); delay law with parameters (V6) |
| 1.3 Explanatory depth | 14% | Model-vs-model test (V1); separate romance pipeline from four fingerprints (V3); receiver trait ruled out (V4); baseline trap (V5); negative result (V7) |
| 1.5 Correctness | 9% | Settles the route constants (V1); generator order (V3) |
| 2.1 Economic reasoning | 5% | Round-number habits (V2); cover arrangements with main partners (V4); CEO big-ticket tier (V8) |
| 3.3 Method | 8% | One likelihood test, one KS test, one row-order check: simple and justified |
| 2.3 Coverage | 3% | Narrows 3 of the MASTER's 9 open items (rounding, Covered selection, CEO cluster), overturns one of its settled verdicts (route constants), and explains why the fat-finger factor stays open |

**Three headlines for the slides:**
1. "Two teammates' route models fit equally well in shape; testing the round constants on all 10M routes picks 1/e (the 40% version misses by 5 standard errors)."
2. "38.5% of payments are rounded, and when an amount is cut to one digit the generator makes it a 1 or a 5 in 72% of cases; romance payments are the only ones never rounded, because they are built by a separate code path."
3. "Most anomalies are stamped on payments, romance on people: 68% of romance victims never send another payment."

## Reproduce

```bash
cd analysis
python 23_route_model_test.py > out/23_route_model_test.txt
python 24_build_file_order.py <path-to-csv>        # ~8 min, writes data/payments_ordered.parquet
python 25_ceo_rounding.py > out/25_ceo_rounding.txt
python 26_covered_selection.py > out/26_covered_selection.txt
python 27b_file_neighbours.py > out/27b_file_neighbours.txt
python 28_order_of_injection.py > out/28_order_of_injection.txt
python 29_delay_law.py > out/29_delay_law.txt
python 30_charts_v4.py
```
