# Local Scorer Report: `phase5_v9`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.38 / 100** (composite distance `0.01622`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01001` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.03332` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00085` (max `0.0191`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.03084` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00040` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,123 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22414` | 413,452 | 413,668 |
| `BIC8_PATH` | `0.73612` | `0.00884` | 617,247 | 612,546 |
| `BENEFICIARY_BIC8` | `0.05578` | `0.01031` | 6,716 | 6,922 |
| `ORDERING_BIC8` | `0.05321` | `0.00886` | 6,958 | 6,961 |
| `CURRENCY_CODE` | `0.01231` | `0.01231` | 155 | 154 |
| `PARTICIPANT_COUNT` | `0.00265` | `0.00265` | 15 | 15 |
| `CURRENCY_CONVERSION_COUNT` | `0.00256` | `0.00256` | 14 | 14 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `CONTINUITY_QFLAG` | `0.00053` | `0.00053` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00044` | `0.00044` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00016` | `0.00016` | 2 | 2 |
| `ORDERING_TYPE` | `0.00005` | `0.00005` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,547 | 348,975 | 343,830 | 49/50 | `0.0353` | `0.0415` | `0.0416` | `0.0359` | `0.0096` |
| `hop` (top-50 edges: 44/50) | 7,505 | 7,598 | 563,707 | 562,711 | 48/50 | `0.0333` | `0.0409` | `0.0323` | `0.0358` | `0.0038` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0770` | `0.0191` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6345` | `0.0191` |
| 3 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3621` | `0.0189` |
| 4 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3555` | `0.3744` | `0.0189` |
| 5 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2261` | `0.0125` |
| 6 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0909` | `0.0122` |
| 7 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3552` | `0.0106` |
| 8 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3440` | `0.0106` |
| 9 | `ANOMALY_TYPE` | `EPOCH_SECONDS` | `0.0076` | `0.0175` | `0.0099` |
| 10 | `ORDERING_TYPE` | `ORDERING_TOKENS` | `0.0271` | `0.0190` | `0.0080` |
| 11 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5758` | `0.5691` | `0.0067` |
| 12 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0190` | `0.0256` | `0.0066` |
| 13 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.3371` | `0.0066` |
| 14 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6230` | `0.0054` |
| 15 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0131` | `0.0184` | `0.0054` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0770` | `0.0191` |
| 2 | `O_IS_IBAN` | `CURRENCY_CODE` | `0.5967` | `0.5838` | `0.0129` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0909` | `0.0122` |
| 4 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1906` | `0.0076` |
| 5 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1909` | `0.0075` |
| 6 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0190` | `0.0256` | `0.0066` |
| 7 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6230` | `0.0054` |
| 8 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1373` | `0.0048` |
| 9 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1190` | `0.0046` |
| 10 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0591` | `0.0045` |
| 11 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5618` | `0.0039` |
| 12 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5384` | `0.0035` |
| 13 | `CURRENCY_CODE` | `O_IS_IBAN` | `0.1480` | `0.1450` | `0.0030` |
| 14 | `END_SWAP` | `B_CC` | `0.0034` | `0.0006` | `0.0029` |
| 15 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0437` | `0.0027` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,123 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=413,452 gen=413,668 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73612` | distinct ref=617,247 gen=612,546 |
| 4 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.09697` | tag_length |
| 5 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.08535` | base_metric |
| 6 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.08135` | base_metric |
| 7 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.07844` | base_metric |
| 8 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.07837` | base_metric |
| 9 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.07813` | tag_length |
| 10 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.07494` | tag_length |
| 11 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.07345` | base_metric |
| 12 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.07278` | tag_length |
| 13 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.06805` | tag_length |
| 14 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.06428` | base_metric |
| 15 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.06380` | base_metric |
| 16 | `ORDERING_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `0.06355` | tag_length |
| 17 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.06239` | tag_length |
| 18 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.06087` | tag_length |
| 19 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.05986` | base_metric |
| 20 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.05957` | base_metric |
| 21 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.05951` | tag_length |
| 22 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.05934` | base_metric |
| 23 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05614` | tag_length |
| 24 | `BENEFICIARY_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.05593` | tag_length |
| 25 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05578` | distinct ref=6,716 gen=6,922 |
| 26 | `ORDERING_BIC8` | `ref_categorical` | `0.05321` | distinct ref=6,958 gen=6,961 |
| 27 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.05300` | base_metric |
| 28 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.05260` | base_metric |
| 29 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.05258` | base_metric |
| 30 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.05229` | tag_length |
| 31 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.05158` | base_metric |
| 32 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05129` | tag_length |
| 33 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.04986` | tag_length |
| 34 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.04922` | base_metric |
| 35 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.04887` | tag_length |
| 36 | `ORDERING_TOKENS.space_count` | `text_metric` | `0.04832` | base_metric |
| 37 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.04732` | base_metric |
| 38 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.04586` | base_metric |
| 39 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.04574` | base_metric |
| 40 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.04419` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
