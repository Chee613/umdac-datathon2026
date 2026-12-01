# Deep dive: hidden mechanics, evidence, and how to win on the rubric

> **Pass 3 is in [HIDDEN_LAYER.md](HIDDEN_LAYER.md).** It decodes the account numbers, explains the 5% "wrong bank" rows, shows that "..." hides nothing, and scores our rules as detectors. It also corrects the home-currency share (93.4%) and the repeat-receiver share.

Second pass over all 10,000,000 payments. The first pass ([FINDINGS.md](FINDINGS.md)) described what the data looks like. This pass asks how the generator works, and tests each answer hard enough that another team could rebuild the data from it.

Every number below is in `analysis/out/07…11*.txt`. Charts are in `analysis/charts/`.

---

## Part 1. Ten new findings, strongest first

### D1. A payment's duration is the sum of fixed delays, one per bank

**Rule.** Every bank has its own fixed processing time. About half the banks are "fast" (about 13 seconds each). The other half are "slow", each with its own delay between 6 and 53 minutes (typically 24 minutes). The payment's duration is these delays added up along the route.

**Evidence.**

| Check | Result |
|---|---|
| Which banks are slow | 49.3% of 4,988 banks, but they carry only 18.4% of volume. Among the largest 10% of banks only 11% are slow; in every other size group 50–56% are |
| Is it the bank or the country? | The bank pair explains **98.5%** of the variation in (log) duration. The receiving country explains 5.1% |
| Is the delay really fixed? | In slow bank pairs, **92.1%** of 982,164 payments fall within 2% of that pair's own median |
| Same in both roles? | 2,825 of 2,885 banks are slow (or fast) both as sender and as receiver |
| Does it add up? | Median duration with 0 / 1 / 2 / 3 slow banks: 26 s / 24 min / 52 min / 79 min, for 2-, 3- and 4-bank routes alike |
| **Out-of-sample test** | We learned each slow bank's delay only from 2-bank payments with a fast partner, then predicted other routes. Median error **0.1% to 2.1%**; 91% of 706,334 routes within 10% |

![Delay prediction](charts/01_delay_prediction.png)
![Delay steps](charts/02_delay_steps.png)

**Why it matters.** This replaces our earlier "fast or slow, decided by the banks" (medium confidence) with a rule precise enough to predict individual payments.

**Real-world sense.** Large banks process payments by machine (straight-through processing). Smaller banks queue payments for manual and compliance checks. The fixed, noise-free delay per bank is a simplification.

**Confidence: High.**

---

### D2. Scams look slow only because scam money lands at small banks

This closes the confounder story from the first pass, including the part we could not explain (romance scams).

**The causal chain:** scam → receiving account sits at a small bank → small banks are usually slow banks → long duration.

| Link in the chain | Scam payments | Normal payments | Mistakes |
|---|---|---|---|
| Received at a bank outside the top 10% by volume | **42.8%** | 7.9% | 9.2% |
| Route includes at least one slow bank (romance / CEO / swapped invoice) | **71% / 59% / 55%** | 36% | 35% (fat finger) |
| Median duration when the route has a slow bank | 2,064 s (romance) | 1,657 s | 1,804 s |
| Median duration when it has none | 20 s (romance) | 30 s | 31 s |

Once we hold "has a slow bank" fixed, scam and normal payments take the same time. The scam label adds nothing.

![Scam chain](charts/07_scam_small_slow_banks.png)

**Correction to the first pass:** we said romance scams "stay slower, so something real remains". The remaining gap was bank size, not the scam.

**Confidence: High** for the chain. The scam rows in the route sample are few (94 to 359 per type), so the exact percentages carry a few points of noise.

---

### D3. The generator hides one exchange rate per day, and we recovered it

**Rule.** Amounts are created in the payment currency, rounded the way people round, then converted to USD with a single rate per currency per day.

**Evidence.**
- Each day, EUR payments pile up on one exact USD value for "1,000 EUR" (for example 1,148 on 20 June, in all four 6-hour blocks). That value is the day's rate.
- The rate moves every day: 90 different daily rates for EUR, range **1.101 to 1.218**, typical daily change 0.81% (GBP 0.95%, CHF 0.92%).
- Dividing by the day's rate brings the round numbers back: **36.4%** of EUR payments are whole euros, against 38.6% whole dollars for USD payments (multiples of 100: 13.8% vs 15.0%; multiples of 1,000: 8.4% vs 9.9%).

![Hidden FX rate](charts/04_hidden_fx_rate.png)

**The rounding rule itself** (USD payments of $1,000 to $9,999): 55.9% keep their cents, 19.1% are whole dollars, 13.0% are a single leading digit, 6.4% have two or three digits. Among single-digit amounts, **$1,000 and $5,000 make up 71%**.

![Round digits](charts/09_round_number_digits.png)

**Real-world sense.** People pay rent, gifts and deposits in round sums; invoices keep their cents. Daily rate moves of 0.8 to 0.9% are larger than real major-currency moves, so the series is synthetic.

**Confidence: High.**

---

### D4. Every country runs on its January clock, and the day is 24 flat hourly steps

**Rule.** The generator converts each payment to local time with one fixed offset per country: the country's UTC offset on 1 January. There is no daylight saving. The working day starts with a jump at **07:00** on that clock.

**Evidence.**
- 26 countries tested, 26 match their January offset. The telling cases are Australia (+11) and New Zealand (+13): these are their *summer* offsets, which in real life do not apply from May to July.
- India's morning jump is split across two UTC hours (4.8% then 6.8%), which is what a +5:30 offset produces.
- Inside an hour the volume is flat: the four quarter-hours of 07:00 UTC in the UK have 12,531 / 12,347 / 12,564 / 12,488 payments.

![January clocks](charts/05_january_clocks.png)

**Correction to the first pass:** we labelled the morning jump 08:00 and the peak 17:00 to 19:00. On the January clock they are **07:00** and **16:00 to 18:00**. In countries that really use summer time, that is 08:00 on the wall clock.

The real UTC offsets come from general time-zone reference knowledge (the IANA time zone database), used only to interpret the result, not as data. Cite it in APA form in the slides.

**Confidence: High.**

---

### D5. Each week gets a fixed, round share of the 10 million payments

**Rule.** Volume is set per week, not per day or per country. The 13 weeks receive 7.5, 5, 5, 8.5, 8.5, 7.5, 8.5, **12**, 9.5, 5, 6, 7.5 and 9.4 percent of all payments.

**Evidence.**
- The busiest week (19 June) has 2.4 times the volume of the quietest (8 May), and the ratio is the same in all 35 large countries (2.29 to 2.51).
- Busy accounts follow the same levels (median ratio 2.41 across 5,561 accounts).

![Weekly levels](charts/03_weekly_levels.png)

**Three calendar ideas rejected at the same time:**
- **National holidays:** on 4 July 2023 volume was 0.65 of normal in the US, and also 0.65 in the UK and France. It is a quiet week everywhere, not a US holiday.
- **Friday/Saturday weekends in the Gulf:** Saudi Arabia, UAE and Qatar have the same Saturday (3.8%) and Sunday (6.4%) shares as the UK.
- **Month-end or payday peaks:** people and companies have identical day-of-month patterns, which only mirror the weekly levels.

**Real-world sense.** Payment traffic does swell before quarter-end (the peak week is 19 to 25 June) and thins in holiday weeks. The round percentages show the weights were set by hand.

**Confidence: High** on the weekly shares. **Low** on why each week has its value.

---

### D6. The dice are rolled per payment, and the middle bank is picked by size alone

**Rule.** The same two banks go direct only about 63% of the time. When they don't, the middle bank is drawn from all banks in proportion to size, ignoring geography and currency.

**Evidence.**
- Of 46,706 bank pairs with 30 or more payments, 99.5% have a direct share between 0.5 and 0.8. No pair is "always direct" or "never direct".
- The busiest pair sent 12,003 payments directly and the rest through more than 40 different middle banks.
- A sender bank uses a median of **299** different middle banks. The middle bank is in the sender's country 5.6% of the time and in the receiver's 6.4%.
- A bank's popularity as a middle bank tracks its popularity as an end bank (correlation 0.93 across 6,627 banks).

**Whether a non-direct payment is "Covered" is fixed per bank pair.** Of 68,387 pairs, 61,601 are never covered, 6,786 are always covered, and **none is mixed**. Cover pairs are more common when the receiver is a slow bank (18.9% vs 8.9%), when both banks are in the same country (18% vs 9.3%), and when the sender is one of the largest hub banks (40 to 63% of their pairs).

**Correction to the first pass:** we said the cover method depends on the sender's country. It depends on the bank pair; the country pattern came from a few hub banks.

**Real-world sense.** Real banks keep a short list of correspondents chosen by currency and region. A random draw by size is a clear modelling shortcut, so we label this rule "artificial". Using the cover method when there is no direct account relationship (small, slow receivers) is realistic.

**Confidence: High** on per-payment dice and size-based choice. **Medium** on what decides a cover pair: we have the drivers, not the exact rule.

---

### D7. A few giant accounts carry the network

**Rule.** Account activity is extremely uneven. The top 1% of sender accounts send **45.9%** of all payments; the top 10% send 82.8%.

**Evidence.**
- The median business account sends 4 payments; the 99th percentile sends 689; the largest sends **75,803**.
- Two Isle of Man accounts send 125,432 payments, 70% of that island's 180,162. One Martinique account explains why 62% of Martinique's payments go to Tunisia (20,007 payments on one bank pair).
- Apart from such giant-account corridors, where money goes is nearly independent of where it comes from: across 1,404 corridors the typical ratio of actual to expected volume is 1.0 (middle 80%: 0.78 to 2.16).

**Why it matters.** The Swift speaker hinted that "this island nation outperforms its neighbours". In this data an island's volume is one or two giant accounts, not a national trait. Country-level charts should be read with that in mind.

**Confidence: High.**

---

### D8. Receiver names are one true identity, retyped differently every time

**Rule.** Each receiving account has one fixed identity and type. Each payment writes a slightly different version of the name and address, as if a different person typed it.

**Evidence.**
- Receiver type never changes for an account (183,817 of 183,817).
- **81%** of receiving accounts with 5 or more receipts appear with 6 or more different texts. Example for one account: "GARRETT MILLER 281 SAMUEL JUNCTION 51070 KATHERINECHESTER US", "G MILLER 281 SAMUEL JUNCTION…", "MILLER 281 SAMUEL JUNCTION … UNITED STATES", and once just the bank's code.
- Senders are steadier: 28% of sender accounts always use exactly one text.
- The structured address format ("1/ 2/ 3/" lines) is fixed per sender account: 36,346 accounts never use it, 5,923 (14%) always do, none mix.
- Lines break at 35 characters, the limit of the real Swift message format.

**Correction to the first pass:** we said receiver addresses are "filled in at random". They are consistent per account; only the spelling varies. The address country is still unrelated to the bank's country (0.6% match).

**Real-world sense.** The sender's bank holds verified customer data. The receiver's details are typed by the payer, so they vary. This is the realistic reason name-matching is hard in payments.

**Confidence: High.**

---

### D9. Sharper recipes for each anomaly

| Anomaly | New finding | Evidence |
|---|---|---|
| **Romance scam** | Each payment is **1.5×** the previous one, at every step | Median growth 1.46 to 1.55 at steps 2 to 8; 83% of steps increase |
| | The whole "relationship" lasts **18 minutes** | Median gap 215 s; sequence span 3 to 40 min |
| | All payments in a sequence copy one route and one duration | 100% of 500 pairs. This is why romance rows never show the 5% bank swap |
| | Most victims exist only for the scam | 69% of victim accounts have no normal payment |
| **CEO scam** | Two sizes: 82% about 3× the company's usual payment, 18% about 1,000× or more | 131 of 712 at +2.5 decades or more |
| **Fat finger** | A power-of-ten slip: about 3 in 4 go up, 1 in 4 go down, almost none stay | Shift vs sender's usual: 75.5% up, 21.5% down, 3% near zero. In USD rows 77.5% end in "00" cents vs 38.6% normally |
| **Scam accounts** | One shared pool of about 1,070 receiving accounts | 352 (33%) are used by two or three scam types; 70 to 87% of what they receive is scam money |
| **Customer recall** | Still no fingerprint, now tested on text tokens too | Token rates, text length, amount and duration all match normal payments |

![Romance growth](charts/06_romance_growth.png)
![Fat finger shift](charts/08_fat_finger_shift.png)

**Real-world sense.** Scammers escalate requests once trust is built, and mule accounts are reused across schemes. An 18-minute romance and victims with no history are generator shortcuts, and we say so.

**Confidence: High** for romance and the mule pool. **Medium** for the CEO split and the fat-finger direction (the exact number of decimal places is blurred by normal variation).

---

### D10. Four things the generator does not model (new negative results)

| Idea we tested | Test | Result |
|---|---|---|
| Money moves in chains: a receiver passes it on | Similar-amount (±5%) outgoing payment within 24 h after a receipt, vs the 24 h before | 14.24% after vs 14.19% before. No forwarding |
| Standing orders and salaries | Gaps between repeat payments to the same receiver; equal amounts | No peaks at 7, 14 or 30 days. Amounts repeat 0.0 to 0.1% of the time |
| Text tokens reveal fraud | Seven token types and text length, by anomaly type, both sides | All within noise of normal |
| Business and consumer senders pick different receivers | Receiver type by sender type | 71.3% vs 71.2% consumer receivers |

The first one matters most: Swift told us to think of the data as a graph. We did, and found that the graph has hubs and a mule pool but **no flow-through**. Each payment is drawn on its own.

---

## Part 2. What changed from the first pass

| First-pass claim | Now |
|---|---|
| Duration: fast or slow, decided by the banks (Medium) | Exact additive rule, tested out of sample (High) |
| Cover method depends on sender country | Fixed per bank pair; hub banks create the country pattern |
| Morning jump 08:00, peak 17:00 to 19:00 | 07:00 and 16:00 to 18:00 on the January clock |
| Romance scams stay slower after controls | Fully explained by bank size |
| Receiver addresses are random | One identity per account, respelled each time |
| 12 rules, 9 rejected ideas | 22 rules, 16 rejected ideas |

The explainer deck in `presentation/` still shows the first-pass versions of these five points.

---

## Part 3. How to stand out

Most teams will chart averages by group: companies pay more, scams go to certain countries, weekends are quiet. Those are table stakes. These six moves are harder to copy.

1. **Lead with rules that predict, not patterns that describe.** "Add the banks' delays and you get the duration, within 10% for 91% of payments" is a claim a judge can check. The rubric's top band for rule quality asks for rules "specific enough that another team could use them to reproduce the behaviour".
2. **Show hidden settings we recovered.** The daily FX rate, the January clocks, the weekly percentages and the per-bank delays are settings inside the generator. Finding them shows we reverse-engineered the program, which is the task.
3. **Make the scam-duration story the centrepiece.** It moves from a tempting correlation (scams are 17× slower) to a tested cause (small banks). Explanatory depth is the largest single item at 14%.
4. **Give rejected ideas their own page.** Sixteen tests with numbers. The rubric says a well-argued negative result scores above a correct finding with no reasoning.
5. **Label every rule realistic, artificial or unexplained.** The Swift speaker said real-world logic matches "yes and no". Saying which is which answers him directly and protects the economic-reasoning marks.
6. **Bake our own cake.** Write a small generator from our 22 rules, produce 100,000 payments, and put its charts next to the real ones. This is the strongest proof available and is not built yet.

Things to avoid: machine-learning models (the rubric rewards the simplest method that works), country stories that rest on real geography (Swift randomised it), and decorative design.

---

## Part 4. Where we stand on the rubric

Bands are the rubric's own: Poor, Fair, Good, Very Good, Exceptional. These are my estimates of what the current analysis could support, not a prediction of the judges' marks. Nothing has been built for submission yet, so every communication score is open.

| # | Criterion | Weight | Where the analysis stands | To reach the top band |
|---|---|---|---|---|
| 1.1 | Task understanding and hypotheses | 5% | Very Good: hypotheses were stated, tested, and several were replaced | Show in the slides how early results changed later ones (duration, cover method) |
| 1.2 | Rule reconstruction quality | 12% | Very Good to Exceptional: most rules give condition, size and scope; D1 predicts | State where each rule does *not* apply (for example romance rows) |
| 1.3 | Explanatory depth | 14% | Exceptional for D2; Very Good elsewhere | Keep the before/after comparison chart for D2 |
| 1.4 | Specificity | 5% | Exceptional: every headline is one sentence with a number and a baseline | Put the baseline in the chart title |
| 1.5 | Correctness vs Swift's reference | 9% | **Unknown.** We cannot see the reference. Risk is highest on the cover rule, the fat-finger size and customer recall | Flag those three as uncertain, as the rubric rewards |
| 2.1 | Economic explanation | 5% | Good: reasons given per rule, but thin on citations | Add 3 or 4 APA-cited sources (correspondent banking, authorised push payment fraud, round-number bias) |
| 2.2 | Consistency with evidence | 4% | Very Good: observation and inference are kept apart | Keep the "realistic / artificial / unexplained" labels |
| 2.3 | Coverage and prioritisation | 3% | Very Good: all 20 fields touched; 9 feature groups | Say which rules matter most and why |
| 3.1 | Data preparation | 5% | Very Good: log exists, row count verified three ways | Add the Excel row-limit trap as a line in the log |
| 3.2 | Claim-evidence linkage | 7% | Very Good: every number traces to a script output | Print the script name under each chart |
| 3.3 | Method appropriateness | 8% | Very Good: counts, medians, matched comparisons, one out-of-sample test | One sentence per method on why it fits |
| 3.4 | Responsible data use | 3% | Good: only Swift's data used; dataset kept out of git | Disclose AI use and cite the time-zone reference |
| 4.1 | Narrative (slides) | 6% | **Not built** | 10 to 20 slides, headline first |
| 4.2 | Dashboard | 8% | **Not built** | One PDF page per feature group, rule plus chart with baseline |
| 4.3 | Visual clarity | 6% | **Not built**; 9 evidence charts exist in the right style | One takeaway per chart |

**The gap is delivery, not analysis.** Twenty percent of the marks sit in pages that do not exist yet, and the deadline is 19 November 2026, 12:00.

---

## Part 5. Proposed dashboard pages (one per feature group)

| Page | Rules | Lead chart |
|---|---|---|
| 1. Route length and type | 37% dice per payment; middle bank by size; cover fixed per pair | Dice simulation vs real shares |
| 2. Route visibility | 5% hidden link; 5% bank swap | Real vs predicted by route length |
| 3. Duration | D1 additive delays | Prediction scatter + step chart |
| 4. Currency and FX | Borders crossed; home currency 89.5%; D3 daily rate | Recovered rate series |
| 5. Payment size | ×7.4 per company; sender-country level; rounding | Staircase + round-digit chart |
| 6. Calendar and clock | D4 January clock; D5 weekly shares | Weekly bars + clock scatter |
| 7. Accounts and network | D7 giant accounts; no chains; no standing orders | Concentration curve |
| 8. Party text | D8 retyped identities; fixed formats | Variant counts per account |
| 9. Scams | Romance 1.5×; CEO split; mule pool; D2 chain | Growth chart + chain chart |
| 10. Mistakes | Duplicates 2 to 5; fat-finger shift; recall | Shift distribution |
| 11. Rejected ideas | 16 tests | Table |

---

## Reproduce

```bash
cd analysis
for s in 07_route_speed 08_calendar_corridor_fx 09_followup_models 10_accounts_tokens_anomalies 11_delay_model_and_exports; do python $s.py > out/$s.txt; done
python 12_charts.py
```
