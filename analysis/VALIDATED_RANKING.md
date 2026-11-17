# Team findings: validated on the full dataset, then ranked

**Sources read in full (Drive folder "UMDAC Datathon 2026", 17 Nov 2026):**
- **Chee Keat (CK):** `Cheekeat/` folder: FINDINGS, DEEP_DIVE, HIDDEN_LAYER, TEAM_DOC_CROSSCHECK. These match the repo copies byte for byte.
- **Zixin (ZX):** Zzz tabs: ALL finding (F1–F14), Finding Sum in BC, finding in short, v3 check, and Tab 24 (Junonn-vs-Zixin notes).
- **Junonn (JN):** onn tabs (onnv1, 36 findings).
- **MASTER (Tab 23):** the merged list from Junonn and Zixin, 45 findings, with six resolved disagreements. The tab is pasted twice; both copies are identical.
- **Tab 25:** a teammate's own validated top-10 (posted 17 Nov). Its verdicts agree with this report.
- **shawn tabs v1–v3:** plain-English rewrites of CK's passes.

Attribution follows tab names and comment threads.

**Not findings:** the folder's other PDFs are the official competition documents. No member uploaded a findings PDF.

**How each claim was validated:** every claim was re-run on all 10,000,000 rows. Outputs are in `analysis/out/`: scripts 07–19 cover earlier checks, scripts 20–21 cover member claims, and script 22 covers the MASTER-only claims.

**Verdicts:**
- ✅ Confirmed.
- 🟡 Partly: the mechanism holds, but a number or the scope differs.
- ❌ Not reproduced.
- ⚪ Needs outside data.

**Tally:** 81 distinct claims checked. 61 confirmed, 14 partly, 4 not reproduced, 2 need outside data.

---

## Part 1. Ranked: the 15 best validated findings

**Scoring**, out of 5 on each of four criteria, total out of 20:
- **Exactness:** how tightly the data obeys the rule.
- **Non-obvious:** how unlikely another team is to find it.
- **Causal depth:** whether it explains *why* or sets the generator's order.
- **Rubric value:** how much it feeds rule quality (12%), explanatory depth (14%) and correctness (9%).

| Rank | Finding (one-line rule) | Found by | Proof (re-run here) | Ex | Non-obv | Causal | Rubric | **Total** |
|---|---|---|---|---|---|---|---|---|
| **1** | **Duration = sum of each visible bank's fixed delay + a fixed 0–10 min extra on Covered-type links + one ~10 s noise term per payment.** About half the banks are fast (seconds), half slow (typically ~24 min) | CK, ZX, JN | Delays learned on 2-bank payments predict 3–5-bank routes, median error 0.1–2.1%. Covered-type link: fast-fast median 333 s vs 24 s, flat 0–10 min. Noise per payment: spread inside one route is 6.9 s on 2 banks and 7.5 s on 3 (per-bank noise would give 8.7) | 5 | 4 | 5 | 5 | **19** |
| **2** | **The 5% "launched from another bank" payments reveal the generator's order of steps:** the amount is set from the customer's bank, then currency, clock and speed follow the route's first bank | CK, JN, ZX | Rich customer via a poor-country bank $4,856 vs $326 the other way. Currency follows the route bank 93.1% vs 1.6%. Slow route bank 97.5% slow vs 8.9% | 5 | 5 | 5 | 4 | **19** |
| **3** | **"Scams are 17× slower" is an illusion:** scam money lands at small, slow banks and on bank pairs normal traffic never uses (hence rarely Covered) | CK, JN, ZX | 43% of scams at non-top-10% banks vs 8%. The gap disappears with bank speed fixed. 76.6% of scam multi-bank payments use pairs normal traffic never uses | 5 | 4 | 5 | 5 | **19** |
| **4** | **Account numbers and identities decoded:** one alphabetical customer list. IBAN check digits = number mod 97. The payee's address country is the country at 999,999 − number. The payee's name follows that address country's language, not the bank's | JN, CK, ZX | Check digits 100% of 111,194 accounts. Mirror rule 99.97%. Chinese surnames in 73.6% of payees with a CN address vs 0.8% with only a CN bank. DE block starts at banks 0001, 0002, 0004… | 5 | 5 | 3 | 5 | **18** |
| **5** | **A hidden exchange rate per currency per day, moving in uniform ±1.5% steps, even for currencies pegged to the dollar.** Amounts are round in their own currency, then converted | CK, ZX | 38.7–38.8% of EUR/GBP/CHF amounts are whole with the day's rate, same as USD (38.6%). CHF steps uniform (kurtosis 1.76). HKD and AED drift 13–14%, which a peg would not allow | 5 | 5 | 3 | 4 | **17** |
| **6** | **The calendar is hand-typed:** whole 50,000-payment weekly units (15, 10, 10, 17, 17, 15, 17, 24, 19, 10, 12, 15, 19). Weekday split 19/17/17/18/19/3.5/6.5%. Separate weekend hourly curves. January clocks | JN, ZX, CK | Every week within 0.3% of a whole unit. Weekday shares 18.98 / 17.00 / 17.00 / 18.00 / 19.00 / 3.52 / 6.49. Weekends have no 07:00 spike. Clocks match January in 26 of 26 countries | 5 | 4 | 3 | 4 | **16** |
| **7** | **Amount formula in whole-number log steps: ln(amount) = country level + 1 for a high-tier bank (×e) + 2 per business party (×e²) + noise.** Currency has no effect of its own | ZX, CK, JN | e² gap 2.00 in 15 countries. Bank tiers 2.70× apart in 47 countries, unrelated to size or speed. Currency effect within an account ≤1.4% | 5 | 3 | 4 | 4 | **16** |
| **8** | **Route: each extra visible bank is added with chance 1/e (so 63.2% are Direct = 1 − 1/e); each link is marked "…" with chance 5%, and a mark is extended by one more "…" with chance 5%. A "…" costs no time or conversion** | CK, ZX (JN's 40% + 1/8 is the same structure) | On all 783 route shapes the round constants 1/e, 5%, 5% fit better than 40% and 1/8 (log-likelihood +15.9; chi-square 286 vs 315 on 276 cells). 40% predicts 6,000,000 Direct payments vs 6,008,014 observed (~5 SE). With freely fitted constants the two structures tie | 5 | 3 | 3 | 4 | **15** |
| **9** | **Romance recipe:** 500 sequences of 2–8 payments (equally likely lengths), each aimed at a 1.5× rising line, ~18 min, written as consecutive rows in the first 24% of the file | ZX, CK, JN | Successive steps correlate −0.494 (an anchored line predicts −0.5). Lengths 61–95 per value. All rows within 0–23.7% of the file, 500 blocks | 5 | 4 | 3 | 3 | **15** |
| **10** | **What the generator does not do:** no money chains, no standing orders, no holidays, no Friday–Saturday weekends, no "nesting", recalls are random labels, a cover payment is one row | all | Forwarding 14.24% after vs 14.19% before. 4 July normal. Nesting 14.16% vs 14.19% by chance. Recall rate flat 3.2–3.5 per 100k | 4 | 3 | 4 | 4 | **15** |
| **11** | **The TOKENS field is the generator's fill-in template:** each token is a field type plus its length; the city/post-code country always equals the address country; the sender's address country always equals its bank's country | JN, ZX | Token country = address country in 100% of 532,514 texts. Sender address = bank country in 100% of 609,526. Lines break at 35/70 characters | 5 | 3 | 2 | 4 | **14** |
| **12** | **Conversions = currency borders crossed between visible banks;** the payment's own currency is ignored | CK, ZX, JN | 100% of 9.2M continuous paths and of paths with "…" | 5 | 2 | 3 | 4 | **14** |
| **13** | **Payees are people with accounts at several banks:** two-thirds are home customers of the receiving bank, one-third foreign. A constant 20.2% of payments every week go to an account used only once | JN, ZX, CK | Repeat payments 30.4% by customer vs 17.7% by account. One-off share 20.17–20.30% in all 13 weeks | 4 | 4 | 3 | 3 | **14** |
| **14** | **Rules work as detectors for two anomaly types:** duplicates and romance are caught almost perfectly; fat fingers and recalls cannot be seen from the row | CK, JN | Duplicate 100% recall / 96.0% precision. Romance 99.7% / 96.1%. Fat finger 27.8% / 8.8% | 4 | 3 | 3 | 4 | **14** |
| **15** | **Bank behaviour is fixed per bank:** Covered is fixed per bank pair and driven by ~15 hub banks, all of them fast. Sending banks are either closed-list or open. 215 hub banks pay ~2,000 partners each | ZX, JN, CK | 0 mixed of 322,631 pairs. 0 of the 15 hubs slow. Top-20-partner share bimodal vs a 16.9% baseline. 215 banks with 10k+ payments, median 2,078 partners | 5 | 3 | 2 | 3 | **13** |

**Also confirmed, ranked below 15:**
- One shared mule pool across scam types, placed by country, not wealth.
- A fixed $5.7M cluster in 10% of CEO scams.
- Sent ≈ received per country (log r = 0.978).
- Duplicates are 2–5 copies within 2 hours, in adjacent rows.

**Suggested slide lead:** 1, 2, 3 (causal heart) → 4, 5, 6 (hidden settings recovered) → 7, 9 (formulas) → 10 (negative results). Dashboards carry the rest.

---

## Part 2. Every claim, checked

### Routing

| Claim | By | Verdict | Evidence |
|---|---|---|---|
| 1/e per visible bank, 5% per link marked, 5% extension | CK, ZX (Tab 24) | ✅ | Best fit with round constants (log-likelihood +15.9 over 40% + 1/8) |
| 40% per extra slot, 1 in 8 middle banks masked | JN, MASTER | 🟡 | Same structure (fitted p = 0.3993, q = 0.1251), but the round 0.40 misses the Direct share by ~5 SE |
| "A hidden link can never produce adjacent masks" | MASTER | ❌ | The 5% extension step produces them (A;...;...;B) |
| 5% start swap, 5% end swap, independent | all | ✅ | 4.985% / 4.995%; both 0.247% vs 0.249% |
| Masked bank adds no time or conversion | all | ✅ | Same medians; conversions 100% on visible banks |
| Covered fixed per bank pair | all | ✅ | 0 mixed of 322,631 |
| Covered driven by ~15 hub banks, all fast | ZX, JN, MASTER | ✅ | 0 of 15 hubs slow |
| Middle banks favour big banks | ZX, JN | ✅ | Size octiles 1–7: 0.56–0.68× share; top octile 1.07× |
| Closed-list vs open sending banks | JN | ✅ | Bimodal top-20 share |
| Partner-list medians 5 / 28 / 65 by sender size | JN | 🟡 | 7 / 63 / 274 by distinct receiving banks (definitions differ); the 215 hubs and ~2,000 partners match |
| Currency jurisdiction partly respected | CK | ✅ | USD via a US bank 65% vs 25%; EUR 86% vs 38% |
| No "nesting" | CK | ✅ | 14.16% vs 14.19% |
| Cover payment = one row | CK | ✅ | 101 of 415,962 |

### Currency and FX

| Claim | By | Verdict | Evidence |
|---|---|---|---|
| Conversions = currency borders | all | ✅ | 100% |
| Currency = route's first bank home currency (q ≈ 0.91 model; 93.4% observed) | all | ✅ | 93.4% |
| A later route bank imposes its currency, 8.5–9× uplift | ZX | 🟡 | Mechanism holds; 7.3–8.1× |
| One rate per currency per day | CK, ZX | ✅ | 90 distinct EUR rates |
| Uniform daily steps within ±1.5% | ZX, MASTER | ✅ | CHF kurtosis 1.76; EUR/GBP 98–99% within |
| Pegged HKD and AED drift too | MASTER | ✅ | Ranges 13–14% |
| ~39% of amounts whole in own currency | ZX, MASTER | ✅ | 38.7–38.8% |
| FX series independent | CK | ✅ | Correlations 0.01–0.08 |
| $1,000 and $5,000 dominate single-digit round amounts | CK | ✅ | 71% |

### Payment value

| Claim | By | Verdict | Evidence |
|---|---|---|---|
| ×e² per business party | all | ✅ | 2.00 in log units |
| Two bank tiers, e apart | ZX, MASTER | ✅ | 2.70× |
| Two bank tiers, 2.4× apart | JN | ❌ | 2.70×; the MASTER also overrules it |
| Tier unrelated to size or speed | ZX, MASTER | ✅ | Slow 47.8% vs 48.1% |
| Amount follows the customer's bank, not the route | CK, JN | ✅ | $4,856 vs $326 |
| "Currency affects amount" is an illusion | ZX | ✅ | ≤1.4% within account |
| Amount ∝ GDP per head | JN, MASTER | ⚪ | Needs outside GDP; the in-data wealth chain holds |
| No standing orders | CK, JN | ✅ | Same-amount repeats 0.0–0.1% |

### Duration

| Claim | By | Verdict | Evidence |
|---|---|---|---|
| Sum of fixed per-bank delays | all | ✅ | Out-of-sample median error 0.1–2.1% |
| Covered-type link extra 0–10 min, uniform | ZX, JN | ✅ | 333 s vs 24 s; flat to 10 min |
| One noise term per payment (~10 s) | JN, MASTER | ✅ | Spread inside one route 6.9 s (2 banks) vs 7.5 s (3) |
| Fast bank ≈ 2 s | JN | 🟡 | A fast middle bank adds a median 7 s (middle 50%: 4–10 s) |
| Per-bank noise (~5 s per bank) | CK, ZX | ❌ | Spread does not grow with route length |
| "Covered 4× slower" is fully an illusion | ZX | 🟡 | Mostly banks; the Covered-link delay is real |
| Scams not slower on the same route | all | ✅ | Matched comparisons |

### Time

| Claim | By | Verdict | Evidence |
|---|---|---|---|
| Clock = route's first bank, January offset | all | ✅ | 26 of 26 |
| Weekday 19/17/17/18/19/3.5/6.5% | ZX, JN | ✅ | Exact to 0.03 points |
| Weekly 50,000-unit quotas | JN | ✅ | Within 0.3% |
| Separate weekend hourly curves | ZX | ✅ | No 07:00 spike at weekends |
| No holidays, no Gulf weekend | all | ✅ | 4 July normal |
| Consumers slightly later in the day | CK, ZX | ✅ | Evening 27.6% vs 25.1% |

### Parties, accounts and text

| Claim | By | Verdict | Evidence |
|---|---|---|---|
| Customer list in alphabetical country blocks | CK, JN | ✅ | No overlap, A–Z |
| Block size ∝ real population | CK, JN | ⚪ | Needs outside data; label as calibration |
| Check digits = number mod 97 | JN | ✅ | 100% |
| First customers one per bank, in bank order | JN | 🟡 | Structure holds (DE: 0001, 0002, 0004…); Tab 25 measures 62.6–77.9%, not 99.1% |
| Mirror address rule | JN | ✅ | 99.97% |
| Name language follows the address country | ZX, MASTER | ✅ | 73.6% vs 0.8% |
| TOKENS = template; token country = address country | JN, ZX | ✅ | 100% |
| Sender address country = bank country | JN, ZX | ✅ | 100% |
| Repeat payments by person ~31% | JN | ✅ | 30.4% |
| Repeat payments by person 52.7% | CK | 🟡 | Narrow subset; use ~30% |
| Two-thirds of payees are home customers | JN | ✅ | MASTER 66.3%; IBAN payees 83.8% |
| Constant 20.2% one-off payees per week | MASTER | ✅ | 20.17–20.30% |
| Sender and payee records unrelated (type match = chance) | MASTER | ✅ | 49.6% vs 45% independent |
| Same type as sender and payee 34% | JN | 🟡 | 49.6–53.9% here; the MASTER also reports 49.6% |
| Sender text fixed; payee text retyped | CK, JN | ✅ | Name line identical 98.9%; payee text identical 0.2% |
| BIC-only text ~5%: fixed per sender account, per payment for payees | ZX | ✅ | 4.98% / 5.00% (an earlier strict pattern gave 3%) |
| Top 1% of accounts send 46% | CK | ✅ | 45.9% |
| Businesses send 3.6× more per account | JN | 🟡 | 2.1× pooled geometric mean; 3.6× is in the median country |
| Sent ≈ received per country | MASTER | ✅ | Log r = 0.978 |
| No money chains | all | ✅ | 14.24% vs 14.19% |

### Anomalies

| Claim | By | Verdict | Evidence |
|---|---|---|---|
| Romance ×1.5, anchored line | all / ZX | ✅ | −0.494 |
| Romance lengths 2–8 equally likely | MASTER | ✅ | 61–95 per length |
| Romance in the first 24% of the file | ZX | ✅ | 0–23.7% |
| Romance victims track population (r 0.993) | JN | 🟡 | r = 0.81 with sender accounts per country (in-data proxy) |
| CEO amount drawn separately | ZX, JN | ✅ | Correlation 0.03 |
| CEO cluster at a fixed $5.7M (~12%) | MASTER | ✅ | 95 of 945 (10%), median $5.66M, tight |
| CEO "two sizes: 82% ~3×, 18% ~1,000×" | CK | 🟡 | A big cluster exists but it is a fixed amount, not a multiple; "3×" rejected |
| Duplicates: 2–5 copies, all labelled, within 2 h, adjacent rows | all | ✅ | Max span 117 min; 185 blocks |
| Fat finger ×10^k, five factors | ZX, JN | 🟡 | Consistent; not provable per payment |
| Account replacement: normal amount, new account, no name reuse | all | ✅ | 1.1× usual; 0% seen before |
| Recall = random label | all | ✅ | Flat rate |
| Mule pool 1,068 shared | all | ✅ | 33% used by 2+ types |
| Mule pool total ~1,360 | ZX | 🟡 | A Chao1 estimate gives ~1,700–1,800 |
| Poorest countries 120× more scams | CK | 🟡 | True per payment received; flat per head, so not a wealth effect |
| Mule countries not wealth-driven | JN | ✅ | 88 / 108 / 97 per 10,000 people |
| Scams rarely Covered because of unused pairs | JN | ✅ | 76.6% unused pairs |
| Scams never end-swapped; romance never start-swapped | CK | ✅ | 0 of 4,070 / 0 of 2,476 |
| 8 rows with the full duplicate fingerprint are possibly unlabelled duplicates | CK | ❌ | All come from 3 giant accounts and none sit in adjacent rows, unlike real duplicate groups: coincidences (MASTER, Tab 25) |

---

## Part 3. Do not use these numbers

| Wrong or outdated claim | Owner | Use instead |
|---|---|---|
| "40% per slot and 1-in-8 masks" as the exact rule | JN, MASTER | 1/e per visible bank, 5% per link, 5% extension (or quote the fitted 0.3993 / 0.1251) |
| ~5–6 s noise per bank | CK, ZX | One ~10 s noise term per payment |
| Bank tiers 2.4× apart | JN | e (2.70×) |
| Repeat payments by person 52.7% | CK (shawn v3) | ~30% |
| CEO scams are "3×" or "1,000×" the usual | CK (shawn v2) | Drawn separately; 10% sit at a fixed $5.7M |
| Poorest countries 120× more scams, as a wealth effect | CK (shawn v3) | Flat per head; poor countries receive few payments |
| 08:00 opening, 17:00–19:00 peak, 89.5% home currency | shawn v1 | 07:00, 16:00–18:00, 93.4% |

**Route model, settled:** the two descriptions have the same structure and tie when their constants are fitted freely. With round constants, the 1/e + 5% version fits the 10M route shapes better and the 40% + 1/8 version misses the Direct share by about 5 standard errors. This agrees with Zixin's latest note in Tab 24 and overturns the MASTER's verdict on this point (script 23).

## Part 4. Two cautions for the slides

1. **Outside data.** The rubric (2.1) bars outside data from explanations. Population blocks, GDP correlations and real time zones should be "calibration only" with an APA citation. Ranks 4 and 6 stand on in-data evidence alone.
2. **Correctness (9%) rewards honest confidence.** Mark ranks 1–10 as high confidence and the 🟡 items as "mechanism confirmed, size estimated".

## Reproduce

```bash
cd analysis
python 20_validate_members.py > out/20_validate_members.txt   # ~15 min
python 21_validate_extra.py   > out/21_validate_extra.txt
python 22_validate_master.py  > out/22_validate_master.txt    # ~10 min
```
