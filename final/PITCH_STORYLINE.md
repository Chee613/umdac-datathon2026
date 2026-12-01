# Team DDoS · Grand Finale pitch storyline (v37)

> **Deck:** [`final/deck/`](deck/index.html), 25 slides. On GitHub Pages: `/final/deck/`.
> **Submission:** `final/generator/dist/submission.zip` (v37), 4,392,265 bytes unpacked.
> **Last updated:** 1 December 2026. Supersedes the v34/v35-era version of this file.

The slide-by-slide script below is generated from the deck's own headlines and speaker notes, so the two
always agree. Present from the deck (arrow keys, F for fullscreen, N prints the current slide's notes to the
browser console; `?print=1` shows every slide stacked for a PDF).

---

## 1. Verified facts to quote

Every number in the deck comes from this table. "Checked by" says how we know it.

| Fact | Value | Checked by |
|---|---|---|
| Score, practice sample (A) | **99.26** / 100 | Our scorer on the Linux run's output (`chk_v37_linux_a`) |
| Score, fresh sample (B), never used while building | **99.31** / 100 | Same (`chk_v37_linux_b`) |
| Best possible: real sample B scored against real sample A | **99.31** | `ord_real_ceiling` |
| Extended score (our extra account-graph and character checks) | **99.22** (real: 99.45) | v37 report `ord_v37_plus` |
| Gap to the best possible | **0.05** points, spread over all four parts | Pillars vs ceiling |
| Text gap (names and addresses) | 0.0034 vs real 0.0025 (was 0.0101 in v34) | Our scorer |
| Rows identical to any of the 10M real rows | **0** | `check_submission.py` |
| Same output on every run | Yes, in a given environment (two checker runs identical) | `check_submission.py --check-determinism` |
| Output hash, newer libraries (Linux, numpy 2.5.5, polars 2.2; also the team's Docker run) | `837c7792…` | WSL run + v37 notes |
| Output hash, this Windows laptop (numpy 2.5.1, polars 1.42.1) | `8f385c66…` | Checker; same score either way |
| Runtime | 453 s on Linux, 507 s in the official Docker image, 605–683 s on this laptop (limit 3,600 s) | WSL run, v37 notes, checker |
| Peak memory | about 0.8–1.0 GB | Checker, WSL run |
| Zip size | 4.39 MB of 5 MB | Checker |
| Rules in the generator | **37**, grouped by the 7 steps (rulebook, slide 6) | Our spec, tested on the 10M rows |
| Text tuning data | Summary counts from **2M real rows kept apart** from samples A and B; no names or rows stored | `build_ref/text_targets.py`, `build_ref/char_tilt.py` |

**Measured on our first sample set** (say so if asked): the basic-copy score 81.92, the progress chart up to v28,
the rule ranking on slide 7 (v31), and the v32–v34 gains on slide 20. The current samples are built in CSV row
order (`generator/scorer/00_convert_ordered.py`) so every team member scores against the same rows.

**Placeholders to fill before presenting:** slide 22, official leaderboard scores for submissions 1 and 2.

---

## 2. How the deck covers the brief and the rubric

| Brief section / rubric | Weight | Slides |
|---|---:|---|
| Approach and methodology | — | 3 ruler, 4 guess → test → keep loop |
| Business insights and reconstructed rules | — | 5–15: the 7 steps, rulebook, which rules matter, five findings with analogies |
| Technical implementation | — | 16 three decision stories, 17 six design choices, 18 what's in the 5 MB |
| Evaluation and results | — | 19 progress, 20 kept vs dropped, 21 what's left, 22 proof, 23 honest limits |
| Insight quality | 30% | 6–15, 16 |
| Generator performance | 25% | 3, 19, 21, 22 |
| Evidence and data integrity | 20% | 4, 7, 20, 22, 23 |
| Communication | 15% | Plain words throughout, one idea per slide, analogies on hard rules |
| Interpretation and economic reasoning | 10% | 9, 11, 24 |

**Workshop 2 advice we follow** (as reported from the transcript): show human reasoning with concrete decision
stories (slide 16); do not pitch the generator as a product for Swift (slide 24 talks about banking habits, not
our code); keep it concise.

---

## 3. Timing

The speaker-note timings add up to about **15.7 minutes** for 25 slides. Confirm with the organisers whether the
15 minutes include Q&A. If they do, speak faster on the detail slides (9, 12, 13, 17, 18: about 15 s each) or skip
them and jump back to them when a question comes up. Rehearse with a timer: slides usually run longer out loud.

---

## 4. Slide-by-slide script

### Slide 1. We rebuilt Swift’s payments from rules, not copies
*UMDAC Datathon 2026 · Swift case study · Final round · ~30 s · starts at 0:00*

> Hi, we are Team DDoS. In round one we worked out how Swift’s 10 million fake payments were made. In this round we turned those findings into a program that writes 1 million brand-new payments in under 10 minutes, without copying any real ones. Our score is 99.26 out of 100. The best anyone can get is 99.31, because that is what real data scores when you check it against more real data.

### Slide 2. Five parts, in the brief’s order
*Agenda · What we’ll cover · ~15 s · starts at 0:30*

> We follow the brief: how we worked, what we found, how we built it, how well it works, and why it matters for banks.

### Slide 3. First, we built a ruler
*How we worked · Measuring “good” · ~40 s · starts at 0:45*

> Before building anything, we built a ruler. We took two separate million-row slices of the real data and scored one against the other: 99.31. That is the best possible, because even real data doesn’t match itself perfectly. A basic copy, where every column is made on its own, scores 81.92. Ours scores 99.26, which is 99.7% of the way from basic to best: only 0.05 points short. Technically, the score uses the two measures named in the brief: Jensen–Shannon distance for how columns look, and Theil’s U for how columns predict each other. The 81.92 was measured on our first set of samples.

### Slide 4. Every rule had to pass a test first
*How we worked · From guess to rule · ~40 s · starts at 1:25*

> Our method is a simple loop. Look at the data, make a guess, test the guess against all 10 million payments, and only then write it into the program. Then we make a million payments, score them, and keep the change only if the score goes up. Testing matters: in round one we tested 10 guesses and 7 were wrong. None of those made it into the program.

### Slide 5. Every payment goes through 7 steps, in order
*What we found · How one payment is made · ~35 s · starts at 2:05*

> Here is the program in one picture. Every payment goes through 7 steps in order: choose the banks and route, then the customers, the time, the currency, the amount, any fraud, and finally the names and addresses. Because each step uses what the earlier ones decided, the columns fit together the way they do in the real data. We never copy a real payment; we copy rules and counts.

### Slide 6. The rules behind the dataset, step by step
*What we found · The full rulebook · ~20 s · starts at 2:40*

> These are the 37 rules we used to reconstruct the dataset, one card for each of the 7 steps. Each was tested on all 10 million real payments. The highlighted rules at the top of each card are the most important ones.

### Slide 7. We turned each rule off, one at a time
*What we found · Which rules matter most? · ~45 s · starts at 3:00*

> Which rules matter? We turned each rule off, one at a time, and measured how many points we lost. To check this isn’t luck, we also re-ran the program with different random numbers: that moves the score by only 0.01. The top three are all about the bank network: which bank pays which, swapped or hidden banks, and how many stops a route has. Then who receives the money, big customers and office hours. Fraud scores low only because it is just 0.07% of payments. These numbers were measured on version 31, on our first set of samples.

### Slide 8. Money travels along fixed bank partnerships
*Finding 1 · The bank network · ~45 s · starts at 3:45*

> Finding one: money doesn’t go to the nearest bank. It travels along fixed partnerships between banks. We store how often each real bank pair is used, as counts, and pick from those. That is the single most important rule. For extra stops, one number does all the work: after each bank there is a 1 in e chance, about 37%, of one more stop, where e is 2.718. So 1 minus 1/e, 63.2%, go direct between two banks, and each longer route is 1/e times rarer than the one before. The grey real bars and the blue bars from this rule are the same. And 5% of payments swap their start or end bank, while 5% of links are hidden as three dots.

### Slide 9. Each bank has its own speed
*Finding 1 · Bank speed and time taken · ~35 s · starts at 4:30*

> Every bank has a fixed speed: 29% are instant, about a second; 23% are medium, 13 to 15 seconds, and these are the busy hubs; 48% are slow, often around half an hour. Some bank pairs use special Covered links: about 3.5% of non-direct pairs, mostly around 15 fast hub banks, with about twice the traffic. Total time is the sum of each bank’s delay, plus fixed delays on Covered links, plus a small random wait of about 10 seconds. We estimated each bank’s delay from the real data.

### Slide 10. Customers are few, loyal and long-standing
*Finding 2 · The customers · ~50 s · starts at 5:05*

> Finding two is about customers. First, a few senders do most of the work: the top 2,000 of about 150,000 sending accounts make 36% of payments. Second, people pay the same payees again. In real data, 9.7% of payments go to a payee the sender uses repeatedly; our older version had only 6.9%. We now send about 17% of a sender’s repeat payments to the same bank back to their usual payee, like salaries or rent, and reach 9.5%. Third, in some banks long-standing customers have shorter account numbers, and they are the busiest: in one bank they are 28% of accounts but make 86% of payments.

### Slide 11. The first bank sets the currency and the clock
*Finding 3 · Money and time · ~45 s · starts at 5:55*

> Finding three: the first bank on the route sets both the currency and the clock. 93.4% of payments use that bank’s own currency, and when they don’t, euros and dollars are about 11 times more likely than anything else. Payments follow that bank’s working week: about 18% each weekday, but only 3.5% on Saturday and 6.5% on Sunday. Amounts are bigger when a company is involved, about 7 times per company side, and then people round them: 62% stay exact, 22% become whole numbers, and 16% snap to round numbers like 500.

### Slide 12. A 13-week calendar in local time
*Finding 3 · Calendar and hours · ~35 s · starts at 6:40*

> The data covers 13 weeks, and each week has its own weight, from 5% to 12%. Within a day, activity jumps at 7 in the morning, with six different hour curves: weekdays, Saturday and Sunday, for companies and for people. The local time is the first bank’s, using January time-zone offsets with no summer time, for example Australia plus 11 hours and India plus five and a half. Then it is converted to a single UTC timestamp.

### Slide 13. How an amount is built and rounded
*Finding 3 · Amounts and exchange rates · ~35 s · starts at 7:15*

> An amount starts from a base level for the sending country, then gets bigger for a high-tier bank, about 2.7 times, and for each side that is a company, about 7.4 times each, with a random spread on top. It is converted into the local currency and rounded the way people do: 62% keep exact cents, 22% become whole numbers, and 16% snap to round steps like 500 or 2,500. Exchange rates move by up to 1.5% a day, changing exactly at midnight UTC, and every currency uses two decimals, even the yen.

### Slide 14. The text looks free, but it follows a template
*Finding 4 · Names and addresses · ~45 s · starts at 7:50*

> Finding four: names and addresses. They look free, but they follow a template: an account line, then name and address lines, sometimes numbered 1, 2, 3, and never longer than 35 characters per line, like a real bank payment message. The data’s own disclaimer told us it was made with Faker, a library of fake names by country. The most surprising rule: the receiver is the customer at the mirror position in the same list. Customer 123 pays customer 999,877, every time. We saved Faker’s word lists inside our zip so the text is the same on any computer.

### Slide 15. Six fraud types, each with its own fingerprint
*Finding 5 · Fraud and mistakes · ~40 s · starts at 8:35*

> Finding five: fraud and mistakes. There are six types, and together they are only 7 in every 10,000 payments, but each has a clear fingerprint. Romance scams are a person sending payments that keep getting bigger. Fat-finger mistakes put the decimal point in the wrong place. CEO scams come only from companies, at three typical amounts. Duplicates are the same payment repeated within two hours. Account swap scams are a normal payment to a brand-new payee. The scam money goes to a shared group of mule accounts. We make each one with its own recipe, at the real rate.

### Slide 16. Three decisions, and why we made them
*How we built it · Three decisions · ~60 s · starts at 9:15*

> Three decisions show how we worked. First, bank order. 5% of payments start or end at a different bank than their route. Our first version picked sender and receiver banks and then swapped them, which broke about 10% of the special Covered bank links. Picking the route’s bank pair first and swapping the ends afterwards fixed it, and the number of different bank links now matches real data. Second, short account numbers. Some banks had too few short account numbers, so we shortened each bank’s real share of accounts at random. Receivers got fixed, but senders got five times worse. Looking closer, short numbers belong to the busiest, oldest customers, and as senders a bank gives them to everyone or no one. Giving them to the busiest accounts, with separate sender and receiver targets, put both at real-data level. Third, repeat payees. Simply redirecting payments to known payees would change how much each receiver gets, which already matched. So we swap payees between two rows instead, and every total stays the same.

### Slide 17. Six choices that made it work
*How we built it · Key choices · ~45 s · starts at 10:15*

> Six choices made this work. One: do things in the right order, route first and swaps after; the other order broke about 10% of the special bank links. Two: store counts, not copies: how often each bank pair is used and which words exist, never who. Three: draw the million payments the way a real sample would be drawn, so the number of different bank links matches the real data almost exactly. Four: we saved the word lists inside the zip so the output can’t change with library versions. Five: everything is built at once in big tables, which keeps it under 10 minutes even with the text tuning. Six: when we fix one thing, we swap values between rows so we don’t break what already matched.

### Slide 18. 4.4 MB of rules and counts, no copies
*How we built it · What’s inside the 5 MB · ~25 s · starts at 11:00*

> This is everything in our zip. The biggest parts are fake word lists and counts of how often each bank pair is used. Then text templates, currencies and the bank list, plus about 210 KB of actual program and 27 KB of summary counts for tuning text. In total 4.39 MB, under the 5 MB limit. It describes the data without containing any of it.

### Slide 19. Each version got closer to real data
*How well it works · Step by step · ~35 s · starts at 11:25*

> This is how we got here. The line shows how far below the best possible score we were. The basic copy was 17.4 points away. Version 1, with all 7 steps, was 4.6 away. Getting the bank network and the order right took us close to 1. Many small fixes to names and addresses brought us to 0.22 by version 34. Version 36 tuned the text to real summary counts and closed most of the rest: now only 0.05 points away. The vertical axis is a log scale so the later steps are visible. Points up to v28 were measured on our first set of samples.

### Slide 20. Five changes kept, one thrown away
*How well it works · Final-round changes · ~45 s · starts at 12:00*

> In the final round we tried six changes and kept five. Real letter mixes for big senders’ names, repeat payees and old customers’ account numbers, and removing blank lines. The biggest was version 36: we tune names and addresses to real summary counts, such as how long they are and how many words and digits they have. Each row is drawn three times and we keep the version that brings the whole file closest to those counts. That added 0.17 points. Version 37 then fixed name order, removing surname-first names that real data almost never has, and brought the letter mix of names closer to real; the main score stayed the same, and our extra checks rose from 99.19 to 99.22. The counts come from 2 million real rows that are not in either test sample, and they hold no actual names. One idea, copying real address layouts, made things worse and was dropped. Gains for v32 to v34 were measured on our first set of samples; v35 and v36 on the current one.

### Slide 21. Every part is now close to real data
*How well it works · What’s left · ~35 s · starts at 12:45*

> Where are the last points? Our score has four parts, and all four are now close to real data checked against itself. Names and addresses used to be the big gap, 0.19 points; after the version 36 text tuning they lose only 0.02. Altogether we are 0.05 points below the best possible, spread over all four parts, so there is no single big weakness left.

### Slide 22. It holds up on fresh data, and copies nothing
*How well it works · The proof · ~45 s · starts at 13:20*

> Here is the proof. We built against one real sample, where we score 99.26. A second, separate sample was never used while building, and there we score 99.31, the same as real data checked against real data, so we are not memorising the practice sample. Different random numbers move the score by about 0.01. On the right: none of our payments matches any of the 10 million real ones, every run gives exactly the same file, even when Python’s internal hashing changes, the zip is 4.4 of 5 MB, and it runs in about 9 of the 60 minutes in the official image. The counts used to tune the text come from 2 million real rows kept apart from both test samples. With extra checks of our own, such as how accounts link up, the score is 99.22. [Fill in the official leaderboard scores for submissions 1 and 2.]

### Slide 23. What we haven’t solved yet
*How well it works · Honest limits · ~30 s · starts at 14:05*

> Honest limits. We are 0.05 points from the best possible, spread over all four parts; the biggest piece is that a receiver’s name length is fixed per account, so tuning each payment can’t change it. Our ruler is our own: the official formula isn’t published, so we use the same measures with our own weights. One idea failed and we dropped it. And tuning the text has a cost: drawing each row three times makes the run slower, about 9 of the 60 minutes in the official image.

### Slide 24. The strongest rules are real business habits
*Why banks care · What the rules tell us · ~45 s · starts at 14:35*

> What do these rules tell a bank? First, money flows through fixed partner banks, which is our strongest rule: the busy partner routes carry the most value, and an outage at a hub bank spreads along exactly those routes. Second, 93.4% of payments use the first bank’s own currency, so cash has to be ready in the home currency, with euros and dollars as the backup. Third, a small group of loyal customers sends a large share of payments and reuses the same payees: regular flows can be forecast, and a sudden new payee stands out, which is how account-swap scams look. Fourth, all scam money in the data lands in one shared pool of 1,068 mule accounts. Watching who receives money catches these rings, even when each victim’s payment looks normal on its own.

### Slide 25. Tested rules, not copied data
*Summary · Thank you · ~20 s · starts at 15:20*

> To sum up: we rebuilt Swift’s payments from tested rules, not copied data, and scored 99.26 where the best possible is 99.31. Bank partnerships matter most, then customers and time. Every change was tested, and we dropped the one that didn’t help. It all fits in 4.4 MB and runs well within the time limit. Thank you, we are happy to take questions.


---

## 5. Likely judge questions

1. **Aren't you just memorising the data?**
   No real row, name or address is stored. The zip holds counts (how often each bank pair is used), length
   tables, Faker word lists and small summary counts. Zero of our 1M rows match any of the 10M real rows, and we
   score 99.31 on a sample we never used while building.

2. **Did you tune to the scorer?**
   Every rule (slides 6–15) is a mechanism tested against the 10M rows first. The v36–v37 text tuning does match
   summary counts, but those counts come from 2M real rows kept apart from both test samples, and the fresh-sample
   score did not drop, so the tuning generalises.

3. **What is the 1/e rule?**
   After each bank there is a 1/e ≈ 37% chance of one more stop. So 1 − 1/e = 63.2% of payments are direct, and
   each longer route is 1/e times rarer. It matches the real route lengths exactly (slide 8).

4. **Why is the receiver "1,000,000 − sender"?**
   Every payment in the data obeys it: the receiver is the customer at the mirror position of the same customer
   list (slide 14). We found it by lining up sender and receiver customer numbers.

5. **What did not work?**
   Copying real receiver layouts per country (v35): the layouts matched better but the details got worse, −0.10,
   so we dropped it. In round 1, 7 of 10 hypotheses were wrong.

6. **Will the official score match yours?**
   Not exactly: the official formula is not published. We use the same measures (Jensen–Shannon distance and
   Theil's U), and our score holds on a fresh sample, so we expect the ranking to hold.

7. **Is the output reproducible?**
   Yes: every run in the same environment gives the identical file. Different library versions (for example
   numpy 2.5.1 vs 2.5.5) give a slightly different file with the same score.

8. **How long does it take?**
   About 8 minutes in the official Docker image (507 s), 10–11 minutes on our laptop, within the 60-minute limit.

9. **What would you do next?**
   Let each payment vary the receiver's name length, which is fixed per account today and is the biggest piece of
   the last 0.05 points.

---

## 6. Change log

| Version | Change | Score A / B |
|---|---|---|
| v34 | Final-round base: big senders' letter mix, repeat payees, short account numbers, no blank lines | 99.09 / 99.14 |
| v35 | Real receiver layouts per country, **dropped** | 98.99 / — |
| v36 | Text tuned to real summary counts (each row drawn 3 times, closest kept) | 99.26 / 99.31 |
| v37 | Real name order, real letter mix in names and addresses (final) | 99.26 / 99.31 (extended 99.22) |
