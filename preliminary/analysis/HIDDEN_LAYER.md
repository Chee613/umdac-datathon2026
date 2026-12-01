# The hidden layer: eight things other teams are unlikely to find

Third pass over all 10,000,000 payments. Passes one and two ([FINDINGS.md](FINDINGS.md), [DEEP_DIVE.md](DEEP_DIVE.md)) reconstructed rules from the columns as given. This pass opens up the identifiers themselves, works out the order in which the generator applies its steps, and tests our rules as fraud detectors.

Raw outputs: `analysis/out/13…16*.txt`. Charts: `analysis/charts/10…15*.png`.

Each finding ends with the rubric items it serves.

---

## H1. Account numbers contain a customer number, and the customer numbers are a census

**What we found.** Every IBAN-style account is built the same way: country, 2 digits, the bank's 4-digit number, then a customer number between 0 and 999,999.

`_FAKE_ DE 49 0037 00000000292310` → Germany · 49 · bank 0037 · customer 292,310

For accounts that send money, the customer numbers are handed out **country by country in alphabetical order**, and each country's block is as large as its **real population**.

**Proof.**
- All 1,380,259 IBAN accounts are 22 characters long. The country and bank number match the bank code in 100% of them.
- Sender blocks run in strict alphabetical order with no overlap: AE 16–1,595 · AL 6,997–7,300 · AT 18,164–19,386 · … · DE 286,304–297,023 · … · IT 615,703–623,125 · … · PK 782,349–813,612.
- Block size against real population, at one customer per 8,000 people:

| Country | Block size | Implied population | Real (approx. 2023) |
|---|---|---|---|
| Pakistan | 31,264 | 250 M | 240 M |
| Brazil | 26,137 | 209 M | 216 M |
| Egypt | 14,532 | 116 M | 113 M |
| Germany | 10,720 | 86 M | 84 M |
| Türkiye | 10,590 | 85 M | 86 M |
| Italy | 7,423 | 59 M | 59 M |
| Poland | 4,531 | 36 M | 38 M |
| Greece | 1,301 | 10.4 M | 10.4 M |

- The gaps fit too. Between Switzerland's block (ends 93,157) and Costa Rica's (starts 282,614) lie 189,000 numbers: room for China plus four smaller countries. Between Israel and Iraq lie 179,000: India.

![Population blocks](charts/10_population_blocks.png)

**Caveat.** The real populations are from my memory of UN figures, not looked up. Re-check them against the UN World Population Prospects and cite it in APA form before this goes on a slide.

**Why it matters.** Swift's brief says population sizes "don't necessarily reflect reality". For the customer universe they do. This is a generator setting no chart of averages would reveal.

**Rubric:** rule quality (1.2), specificity (1.4), task understanding (1.1). **Confidence: High** on the structure, **Medium** on the population match until the reference is checked.

---

## H2. One hidden "wealth" setting per country drives three visible things

**What we found.** Population is real, but activity is not spread evenly. Countries with large typical payments also have a larger share of their people making payments, and far more payments per head.

**Proof** (57 IBAN countries, where H1 gives us the population):

| Country | Typical company-to-person payment | Share of population that ever sends | Payments per head |
|---|---|---|---|
| Switzerland | $5,954 | 98% | 539 |
| Germany | $4,481 | 98% | 47.5 |
| Türkiye | $920 | 62% | 5.5 |
| Egypt | $200 | 24% | 0.7 |
| Pakistan | $140 | 6% | 0.1 |

- Rank correlation between typical amount and payments per head: **0.79**. Between typical amount and active share: **0.72**.

![Wealth chain](charts/11_wealth_chain.png)

**The same setting decides where scam money goes.** Split 143 receiving countries into fifths by wealth: scam payments per 100,000 received are **473 → 168 → 74 → 25 → 3.9**, from poorest to richest. That is about three times less per step and 120 times less end to end.

![Scam by wealth](charts/12_scam_by_wealth.png)

**And romance victims are drawn straight from the population.** The 500 victims by country: India 96, China 86, United States 24, Pakistan 16, Nigeria 16, Indonesia 16, Brazil 14, Bangladesh 11. That is the order of the world's most populous countries, and 69% of victims have no other payment in the file.

**Real-world sense.** Richer economies send more cross-border payments per person and in larger amounts. Fraud proceeds move to places where cash-out is easier. Romance fraud targets individuals anywhere, so victims follow population. This gives one causal story: **population × wealth → who pays, how much, how often, and where fraud lands**.

**Rubric:** explanatory depth (1.3), economic explanation (2.1), coverage (2.3). **Confidence: High** for the correlations; the single "wealth" factor is our inference.

---

## H3. The 5% "wrong bank" rows are payments started at another bank, and they reveal the generator's order of steps

**What we found.** In 5% of payments the route does not start at the customer's bank. We first called this an unexplained swap. It is systematic: the customer is real, the payment is launched from a different bank (abroad 95% of the time), and from then on everything follows that bank.

**Proof** (498,399 such payments):

| What | Follows the customer | Follows the route's first bank |
|---|---|---|
| Account number and bank inside the IBAN | **100%** | 0.4% |
| Country in the name and address text | **100%** | 0% |
| Amount (rich customer via poor-country bank: **$4,856**; poor customer via rich-country bank: **$326**) | **Yes** | No |
| Payment currency | 1.6% | **93.1%** |
| Time of day (which country's clock) | chance level | **Yes** |
| Duration (route bank slow, customer's bank fast: 97.5% slow; the reverse: 8.9%) | No | **Yes** |
| Currency conversions | No | **100%** |

![Who decides](charts/13_who_decides.png)

- Every account has it at the same rate (all 8,532 busy accounts sit between 0% and 10%), and a customer uses a different substitute bank almost every time. So it is a 5% roll per payment, with the bank picked by size.

**The order of steps this proves:**

1. Pick the customer and the receiver. Set the amount from the customer's country and the two party types.
2. Roll 5%: start the route at another bank. Roll 5%: end it at another bank.
3. Take currency and local time from the route's first bank.
4. Roll the route length and middle banks. Add up bank delays. Count currency borders.
5. Mask links with "…" (see H4).
6. Overlay anomalies.

**Correction this forces.** Measured against the route's first bank, payments are in the home currency **93.4%** of the time, not 89.5%. About 3.8% are in the receiver's currency and 2.8% in a third currency (was 6.3%).

**Real-world sense.** A company can instruct a payment through a bank abroad, for example a foreign subsidiary or treasury centre. The payment then runs in that bank's currency and business hours while the amount reflects the company. We label the mechanism "realistic idea, artificial in that the bank is random".

**Rubric:** rule quality (1.2), explanatory depth (1.3), correctness (1.5). **Confidence: High.**

---

## H4. The "…" in a route hides nothing

**What we found.** Swift's own field description says "…" "appears to indicate an incomplete, hidden, or discontinuous path". We tested whether anything is actually hidden. Nothing is.

**Proof.**
- **Duration:** routes with and without "…" have the same median for 0, 1 and 2 slow banks: 26 / 1,445 / 3,082 seconds with, 26 / 1,444 / 3,100 without.
- **Conversions:** in 46,003 sampled routes with "…", the conversion count equals the currency borders among the visible banks in **100%**. No hidden bank ever adds one.
- **Amounts:** identical (0.1% gap).

**So** `CONTINUITY_QFLAG = N` is a display mask applied at the very end. It carries no information about the payment.

**Real-world sense.** In reality a gap would mean a leg outside Swift's view, with its own time and possibly its own conversion. Here it is cosmetic. Label: artificial.

**Rubric:** explanatory depth (1.3: a rejected hypothesis with evidence), consistency with evidence (2.2). **Confidence: High.**

---

## H5. Scam payments have a route fingerprint of their own

**What we found.** Scam rows are built by a slightly different route recipe.

**Proof.**

| Route feature | Normal | Mistakes | Scams |
|---|---|---|---|
| Uses the cover method (share of non-direct payments) | 11.3% | 12.5% | **0.84%** (13 of 1,541) |
| Route ends at a bank that is not the receiver's | 4.99% | 5.18% | **0%** (0 of 4,070) |
| Route starts at a bank that is not the sender's | 4.99% | 5.07% | CEO 6.1%, swapped invoice 5.2%, **romance 0%** |
| Goes direct | 63.2% | 63.6% | 62.1% |

**Rule.** A scam payment always lands at the fraudster's own bank and almost never uses the cover method. Romance sequences also never start elsewhere, because every payment in a sequence copies one template.

**Real-world sense.** Cover payments rely on an established relationship between two banks. A payment to a new mule account at a small bank has none, so it travels as a plain serial transfer.

**Rubric:** rule quality (1.2), specificity (1.4). **Confidence: High** (the counts are small but the contrast is 13-fold or more).

---

## H6. A receiver who is not a customer has no fixed bank

**What we found.** Of the 2.59 million receiving accounts, 2.34 million never send. They are not really separate accounts. The same person (same customer number, same 2 digits, same name, same type) appears at many different banks in many countries.

**Proof.**
- 1,269,065 receive-only IBAN accounts are only **219,319 people**: 5.8 "accounts" each. 26,521 people appear at 8 or more banks.
- Party type is the same across all of a person's accounts in 100% of 51,975 people tested.
- Example: one person appears as `CH48 0311…213739`, `BE48 0085…213739`, `FI48 0026…213739`, `NL48 0118…213739` and `UA48 0026…213739`, each time with the same name and street in Pakistan.
- Counting by account, 16.9% of these payments go to someone the sender has paid before. Counting by person, it is **52.7%**.

**Why it matters.**
- It explains why the receiver's address country matches the bank's country only 0.6% of the time: for these receivers the bank is drawn at random.
- Anyone who builds the payment graph on account numbers gets 2.3 million one-off nodes. Linking by person gives a far denser network. Swift told teams to treat the data as a graph; this is how to build it correctly.
- The "2 digits" are not a checksum. A real IBAN's check digits change with the bank; these stay with the person.

**Correction.** Pass one said senders "mostly pay new beneficiaries (90%)". That was an artefact of counting accounts.

**Real-world sense.** People do hold accounts at more than one bank, but not at eight banks in five countries. Label: artificial, and important to handle.

**Rubric:** data preparation (3.1), method appropriateness (3.3), rule quality (1.2). **Confidence: High.**

---

## H7. Our rules work as detectors for two anomaly types, and prove two others are invisible

**What we did.** We turned the reconstructed rules into plain if-then detectors and scored them against Swift's labels on all 10 million rows.

| Detector (rule only, no model) | Flagged | Recall | Precision |
|---|---|---|---|
| **Duplicate:** same sender, receiver and amount within 2 h, with identical route and duration | 707 | **100%** | **96.0%** |
| **Romance:** same pair within 1 h, different amount, identical route and duration, pair has at most 8 payments | 2,568 | **99.7%** | **96.1%** |
| **Fat finger:** amount 1,000× away from the sender's usual | 6,150 | 27.8% | 8.8% |
| **Scam destination:** receiver in the poorest fifth of countries | 152,213 | n/a | 0.8% (20× the base rate) |
| **Customer recall:** no rule found in 14 tests | – | – | – |

![Detector scorecard](charts/14_detector_scorecard.png)

**Three lessons.**
- The "copy" fingerprint is what makes duplicates and romance scams detectable. For duplicates, dropping the route-and-duration condition cuts precision to 74%. For romance, dropping the "at most 8 payments" condition cuts it to 64%, because giant-account pairs with fixed bank delays look the same.
- **Fat fingers hide inside normal variation.** Normal payments already vary so much that 196,293 of them are more than 100× off their sender's usual amount. Only 1,000 of those are labelled fat fingers. Size alone cannot find them.
- **Label audit:** 8 unlabelled rows carry the complete duplicate fingerprint. Four sit in giant-account pairs where coincidence is plausible; four do not. We report them as possible unlabelled duplicates, not as proof.

**Other facts from the same tests.**
- Anomalies are sprinkled per payment at a constant rate: weekly counts track weekly volume (index 74 to 120), and senders hit by mistakes are as busy as any sender (median 271 to 334 payments vs 326).
- Customer recall: receiver seen once 18.3% vs 20.2% normal; receiver is a customer 66.9% vs 64.5%; money sent back later 3.5% vs 3.0%; same-amount return 0%. One weak hint: 35 recalls on routes with a hidden link against 24 expected. With 317 rows that is not significant.

**Why it matters.** The handbook asks for "practical business value". This shows which fraud types a bank could catch with simple rules and which need information that is not in the payment message.

**Rubric:** claim-evidence linkage (3.2), method appropriateness (3.3), economic reasoning (2.1). **Confidence: High.**

---

## H8. Smaller hidden settings

| Finding | Proof | Label |
|---|---|---|
| **Bank codes are built from real ones and marked as test codes.** Format: 4-digit bank number + country + the first character of the country's real financial-centre code + "0" | One suffix per country in 229 of 229 countries (DE→F0 Frankfurt, CH→Z0 Zurich, FR→P0 Paris, GB→20 London, US→30 New York). In the real standard a "0" in that position marks a test code. Verify against ISO 9362 before citing | Realistic detail |
| **Consumers pay slightly later in the day.** Evening (18:00–22:59) holds 27.6% of consumer payments and 25.1% of company payments | Hour-by-hour profiles, 9.5M rows. Corrects "same profile" from pass one: the per-hour gap is under 0.7 points but it is systematic | Realistic |
| **Nothing else shifts the daily rhythm** | Receiver type, country wealth, amount size and the receiver's part of the world all leave the three day-parts within 0.6 points. Largest gap for any of 21 big countries: 0.95 points in one hour | Tests Swift's own example rule ("companies receive payments between 3 and 5 pm"): not present |
| **Payment size is independent of everything except country and party types** | After removing those two, the largest gap by hour, weekday, week, route length, conversions, domestic, hidden link, home currency or speed is 0.1% to 1.9% (route type 3.5%) | Artificial |
| **The three exchange rates are independent random walks** | Daily changes: EUR–GBP 0.08, EUR–CHF 0.07, GBP–CHF 0.01. Real pairs against the dollar move together | Artificial |
| **The cover method is decided only at bank-pair level** | Purity 100% by pair, 57% by sender bank + receiver country, 8% by sender bank | Unexplained which pairs |
| **Volume is concentrated in banks as well as accounts** | Top 1% of 8,686 banks carry 32.4% of traffic; top 10% carry 80.4% | Realistic |

---

## What this pass corrects

| Earlier claim | Now |
|---|---|
| 5% of rows have an unexplained bank swap | A payment started at another bank; currency, clock and speed follow that bank (H3) |
| Home currency 89.5%, third currency 6.3% | 93.4% and 2.8% once measured from the route's first bank |
| "…" marks a hidden hop | It hides nothing (H4) |
| Senders mostly pay new receivers | By person, 52.7% of one-off-receiver payments are repeats (H6) |
| Companies and consumers share one daily profile | Consumers shift about 2.5 points into the evening |
| Fat fingers are extreme amounts | They cannot be told apart from normal variation by size |

---

## How to use this for marks

**The three to put on slides** (each is a one-sentence headline with a number and a baseline, and none shows up in a group-by chart):
1. *"The file is a census: one million customers numbered alphabetically by country, in proportion to real population."* (H1)
2. *"One hidden wealth setting per country explains payment size, payments per head, and where scam money lands: 473 scams per 100,000 in the poorest fifth, 3.9 in the richest."* (H2)
3. *"Two simple rules built from our reconstruction catch duplicates and romance scams with 96% precision and over 99% recall; fat fingers and recalls cannot be seen in the row."* (H7)

**Where each finding scores:**

| Rubric item | Weight | Findings that serve it |
|---|---|---|
| 1.2 Rule reconstruction quality | 12% | H1, H3, H5, H6: each states when, what, how much, and where it does not apply |
| 1.3 Explanatory depth | 14% | H2 (one cause, three effects), H3 (order of steps), H4 (hypothesis rejected) |
| 1.4 Specificity | 5% | Every headline has a number and a comparison |
| 1.5 Correctness | 9% | H3 and H4 remove two guesses that were likely wrong |
| 2.1 Economic explanation | 5% | H2 and H7 link to real payment and fraud behaviour |
| 2.2 Consistency with evidence | 4% | Every finding is labelled realistic, artificial or unexplained |
| 3.1 Data preparation | 5% | H6: link receivers by person, not account. H3: use the route's first bank for currency and time |
| 3.2 / 3.3 Evidence and method | 15% | H7 scores our rules against the labels; all tests are counts and matched comparisons |

**Two cautions.**
- H1 and the bank-code detail lean on outside reference facts (population, the bank-code standard). The rules allow reference statistics with APA citations, but only Swift's data may be the primary source. Present them as "the data shows blocks of these sizes; they match published population figures".
- Do not let the identifier findings crowd out the economics. Judges weight insight and reasoning; lead with H2 and H7, and use H1, H3 and H6 as the proof that the reconstruction is deep.

## Reproduce

```bash
cd analysis
for s in 13_identifiers_pipeline 14_world_model 15_detectors_people 16_detector_refine; do python $s.py > out/$s.txt; done
python 17_charts_pass3.py
```
