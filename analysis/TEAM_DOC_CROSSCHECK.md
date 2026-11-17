# Team doc cross-check: shared, conflicting and unique findings

Source: Google Doc "Idea Brainstrom DDoS 2.0", all 19 tabs read in full (about 150,000 characters of text). Compared against our three passes ([FINDINGS.md](FINDINGS.md), [DEEP_DIVE.md](DEEP_DIVE.md), [HIDDEN_LAYER.md](HIDDEN_LAYER.md)). Every conflict was re-tested on the full 10M rows: `analysis/out/18_crosscheck_team.txt` and `19_file_order_nesting.txt`.

## What is in the doc

| Tab | What it is |
|---|---|
| Link, due date | Dataset and handbook links; deadline 19 Nov 12:00 |
| **Zzz** | Plan, industry glossary, the "5 questions per anomaly" method, 7 keys to winning |
| **Zzz › finding in short** | "Payment factory" story: one payment through 8 stations. Merges a teammate's work with ours |
| **Zzz › ALL finding** | A teammate's own analysis, F1–F14, with charts and **July hold-out validation** (rules learned on May–June, tested on July). In Chinese |
| **Zzz › Finding Sum in BC** | Top-8 summary of ALL finding, in Chinese |
| onn | Brief, top-5 winning factors, technique list |
| **onn › onnv1** | **36 findings, ranked.** A merge that cites our work as "Notes A" (pass 3) and "Notes B" (pass 2), and corrects several of our numbers |
| shawn › v1 / v2 / v3 | Plain-English rewrites of our passes 1, 2 and 3. They carry our pass-1 numbers that pass 2 later corrected (08:00 opening, 17:00–19:00 peak, 89.5% home currency) |
| QNA Keytakeway | Judges' Q&A takeaways |
| Evaluation Criteria, Judging Rubric | The official rubric |
| Workshop | Transcript of the Swift correspondent-banking talk |

So the doc holds **two independent analyses** (ours, and the teammate's F1–F14) plus two merges (finding in short, onnv1). Shawn's tabs add no new findings.

---

## 1. Found by both, and the numbers agree

| Rule | Our number | Teammate's number |
|---|---|---|
| 63.2% of payments go direct | 63.2% | 63.2% |
| Conversions = currency borders crossed on the visible path | 99.998% of a sample | 100% of 9.23M |
| Each business party multiplies the amount by e² | ×7.4 | ×7.389, measured 7.35–7.41 |
| Duration = sum of fixed per-bank delays | 91% within 10%, out of sample | R² 0.9999 on July |
| Currency, clock and speed follow the route's first bank; the amount follows the customer | H3 | F5, F13, onnv1 #8 |
| January clocks, no daylight saving | 26 of 26 countries | 68 of 69 / 75 of 78 |
| Weekly volume is hand-set | 5–12% per week | Whole units of 50,000 payments (15, 10, 10, 17, 17, 15, 17, 24, 19, 10, 12, 15, 19) |
| One daily FX rate per currency, recovered from round amounts | EUR 1.101–1.218 | 11 currencies |
| Covered vs Indirect is fixed per bank pair | 0 mixed of 68,387 | 0 mixed of 322,631 |
| "…" adds no time and no conversion | H4 | F3, onnv1 #16 |
| Scams look slow only because their banks are slow | D2 | onnv1 #14 (median difference 0 s on the same route) |
| Romance: 500 pairs, 2–8 payments, ×1.5 per step | 1.46–1.55 | ×1.5 |
| Duplicates: 185 groups of 2–5, all copies labelled | yes | yes |
| One shared mule pool | 1,068 accounts | 1,068 seen (pool estimated at ~1,360) |
| Account numbers hide an alphabetical, population-sized customer list | H1 | onnv1 #2 |
| Receivers are people with accounts at several banks | H6 | onnv1 #12 |
| No money chains; no standing orders; customer recall has no signature | yes | yes |
| Rule-based detectors: duplicates 100% / 96%, romance ~99% / 96% | H7 | onnv1 #22 |

---

## 2. Conflicts, and what the data says

| # | Topic | Ours | Teammate / merge | Test on all 10M rows | Verdict |
|---|---|---|---|---|---|
| C1 | Route length | 1/e (36.8%) per extra bank; 5% of links hidden | 40% per extra bank; 1 in 8 middle banks hidden | Path length counting "…" falls by **0.399–0.400** at every step; **12.51%** of middle positions are "…" | **Same model.** Thinning a 40% chain with 1-in-8 hiding gives 0.4 × 7/8 ÷ 0.95 = 0.368 per visible bank, and a gap rate of 0.4 × 1/8 = 5% per link. Both fit equally well. Use **40% and 1/8**: the generator was more likely written with those round inputs, and our 1/e is a coincidence |
| C2 | CEO-scam amount | "Two sizes: 82% about 3×, 18% about 1,000× the usual" | Drawn separately, unrelated to the company | Correlation with the sender's usual amount: **0.03** (normal 0.42; swapped invoice 0.46). Spread 3.67 vs 2.46 in log units | **Teammate is right.** Our "two sizes" came from comparing an independent draw with each sender's level. Median CEO amount is **$26,650** |
| C3 | Scams and country wealth | Poorest fifth gets **120×** more scams per payment received | Artefact: poor countries receive few payments. Per customer, no link to wealth | 61 countries by wealth third: scams per 10,000 people **88 / 108 / 97** (flat, rank corr. 0.04); payments received per head **2.9 / 17.4 / 78.5** | **Teammate is right.** Our rate is real but misleading. Mule countries are picked without regard to wealth |
| C4 | Amount driver | Sender country × party types | Sending bank's level, and banks come in **two tiers** | Bank level vs country mean is two clean humps at **−0.5 and +0.5**, nothing between, gap **e (2.70×)** across 47 countries | **Teammate is right**, and e not 2.4 (onnv1 #26 says 2.4×). Correct to "country × bank tier × party types" |
| C5 | Repeat payments by person | 52.7% | 31–38% | Ours covered only receive-only IBAN receivers; theirs all receivers | **Both right for their scope.** Use theirs for the headline; ours only with the scope stated |
| C6 | Fast-bank delay | ~13 s per fast bank | ~2 s per fast bank + ~10 s noise per payment (onnv1); ~6 s + ~5 s per bank (ALL finding) | All-fast routes: each extra bank adds about **6 s at the fastest 5%** and **10–13 s at the median** | **onnv1 does not fit.** A per-payment noise term would add only 2 s per bank. Per-bank cost is 6–13 s; how it splits between fixed delay and noise is open |
| C7 | Time-of-day labels | 07:00 jump, 16:00–18:00 peak (pass 2) | Shawn v1 still says 08:00 and 17:00–19:00 | – | Shawn v1 copied our pass-1 numbers. Use pass 2 |
| C8 | Population scale | 1 customer per 8,000 people | 131 per million (1 per 7,630) | – | Theirs is more precise |

---

## 3. In the doc but not in our passes (verified where marked)

| Finding | Source | Verified here |
|---|---|---|
| **Covered-type bank pairs add a fixed 0–10 minute delay on their link** | F7, onnv1 #4 | **Yes.** Direct payments between two fast banks: median **333 s** if the pair is Covered-type vs **24 s** otherwise. Extra time is flat across 0–10 minutes (529–652 pairs per minute) and stops at 10. This is what our delay model was missing |
| **IBAN check digits = customer number mod 97** | onnv1 #27 | **Yes, 100%** of 111,194 accounts |
| **Receiver address country = country at 999,999 − customer number** | onnv1 #3 | **Yes, 99.97%** of 36,296 testable receivers. Explains our "address country matches bank 0.6%" |
| **Romance groups sit in the first 24% of the file**, then stop | F11 ① | **Yes.** All 2,476 rows lie between 0.0% and 23.7%, in 500 contiguous blocks. The other anomalies are spread evenly |
| Romance amounts aim at a fixed rising line (anchored, correlation −0.49 between successive steps) | F11 ② | Not re-tested |
| Fat finger = ×10^k, k ∈ {−2, 1, 2, 3, 4}, about 20% each | F11 ⑦ | Consistent with our 75.5% up / 21.5% down; not proven, as they say |
| Weekday weights 19 / 17 / 17 / 18 / 19 / 3.5 / 6.5% | F13 | Consistent with ours (18.8 / 17 / 17 / 18 / 18.9 / 3.8 / 6.5) |
| About 15 hub banks drive Covered pairs, ~2× volume on Covered pairs | F2 | Consistent with our "40–63% of hub banks' pairs" |
| Middle banks favour big banks more than in proportion (small 0.5×, hubs 1.6×) | F9 | Not re-tested |
| Sender text holds only a bank code for a fixed 5.06% of accounts; receiver 5% per payment | F10 | Not re-tested |
| Sending banks are closed-list (95%+ to own partners) or open | onnv1 #25 | Not re-tested |
| Separate hourly curves for weekday, Saturday and Sunday | F13 | Not re-tested |
| The 5% non-first-bank currencies come from three channels; a stronger currency imposes itself more often | F5, onnv1 #23 | Consistent with our H3 (61% use the last route bank's currency vs 20% by chance) |
| Six anomalies match real recall reason codes (DUPL, FRAD, AM09, CUST) | Zzz | Economic framing only |
| July hold-out validation of every rule | ALL finding | Method; we did not do this |

---

## 4. Ours only (not in the doc)

| Finding | Where |
|---|---|
| **Out-of-sample delay test by route type**: delays learned from 2-bank payments predict 3–5-bank routes with a median error of 0.1–2.1% | DEEP_DIVE D1 |
| **Rounding rule**: among single-digit round USD amounts, $1,000 and $5,000 make up 71% | DEEP_DIVE D3 |
| **Scams avoid the Cover method** (0.84% vs 11.3%) and never end at a swapped bank (0 of 4,070) | HIDDEN_LAYER H5. onnv1 #14 explains the Cover part: scams use bank pairs ordinary traffic never uses |
| **Romance victims have no other activity** (69% no normal payment) | DEEP_DIVE D9 |
| **The three FX series are independent random walks** (daily-change correlations 0.01–0.08) | HIDDEN_LAYER H8 |
| **Business vs consumer local hours**: evening 25.1% vs 27.6% | HIDDEN_LAYER H8 (ALL finding notes the same direction) |
| **Bank codes copy real financial-centre letters** (DE→F0, CH→Z0, FR→P0) | HIDDEN_LAYER H8. Unverified against the standard |
| **Label audit**: 8 unlabelled rows with the full duplicate fingerprint | HIDDEN_LAYER H7. Pairs with F11's "47 look-alikes" |

---

## 5. New from this check (in neither the doc nor our passes)

1. **The two route models are mathematically identical.** 40% per true bank with 1-in-8 hiding produces exactly the 1/e visible chain and the 5%-per-link gaps. That settles the open "who is right" note in "finding in short": both teams are, and the round inputs (40%, 1/8) are the better guess for Swift's code.
2. **Duplicate groups are adjacent in the file.** The 679 duplicate rows form exactly **185 contiguous blocks**, one per group. Like romance, each duplicate group was written in one go; every other anomaly type is scattered one row at a time.
3. **The workshop's "currency never leaves its jurisdiction" holds only partly.** Among non-direct payments with neither end in the US, a route passes a US bank **65%** of the time for USD payments vs **25%** for other currencies. For EUR the figures are **86% vs 38%**. In real life it would be 100%, so 35% of these USD payments are impossible. Rubric 2.2 rewards saying where the data departs from reality; this is a clear case, raised by Swift's own speaker.
4. **No "nesting".** The workshop described small banks routing first through a bigger bank in their own currency zone. The first middle bank is in the sender's zone **14.16%** of the time against **14.19%** by chance. Negative result.
5. **A cover payment is one row.** Only 101 of 415,962 Covered rows have a same-amount twin within a day. This answers the open mentor question "is a cover payment one row or two?".

---

## 6. Corrections to carry into the slides

| Old claim | Replace with |
|---|---|
| 1/e per extra bank; 5% of links hidden (ours) | 40% per extra bank; each middle bank hidden with 1-in-8 chance (equivalent, rounder) |
| CEO scams come in two sizes (ours, Shawn v2) | CEO amounts are drawn separately (median $26,650), unrelated to the company's usual payments |
| Poorest countries get 120× more scams (ours, Shawn v3) | Scams per head are flat across wealth; poor countries simply receive few normal payments |
| Amount set by sender country (ours) | Country × bank tier (two tiers, e apart) × e² per business party |
| 52.7% repeat payments by person (ours) | 31–38% across all receivers |
| Duration = sum of bank delays (ours) | Sum of bank delays **plus 0–10 minutes on Covered-type links** |
| 08:00 opening, 17:00–19:00 peak, 89.5% home currency (Shawn v1) | 07:00, 16:00–18:00, ~93–95% home currency of the route's first bank |
| Bank tiers 2.4× apart (onnv1 #26) | e (2.70×) |

---

## 7. A rubric risk the doc and our reports share

The official rubric (2.1) says explanations "may draw on general knowledge, but not on data from outside the provided dataset", and 3.4 rewards using only Swift's data. The handbook allows outside statistics for calibration with APA citations.

These claims rest on outside data typed from memory:
- our H1 population match;
- onnv1 #6 (GDP per head, r = 0.98) and #28 (population, r = 0.994).

**Recommendation:** present them as "block sizes rank like populations", with a cited source and a "calibration only" label, not as headline evidence.

The January-clock finding needs only general knowledge (time zones) and is safe.
