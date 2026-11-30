# Local Scorer Report: `phase5_v7`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.33 / 100** (composite distance `0.01671`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01011` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.03761` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00120` (max `0.0400`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02610` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00041` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,056 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22414` | 413,452 | 412,991 |
| `BIC8_PATH` | `0.73545` | `0.00833` | 617,247 | 610,527 |
| `BENEFICIARY_BIC8` | `0.05437` | `0.00943` | 6,716 | 6,755 |
| `ORDERING_BIC8` | `0.05294` | `0.00872` | 6,958 | 6,957 |
| `CURRENCY_CODE` | `0.01188` | `0.01188` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00281` | `0.00281` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00269` | `0.00269` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00058` | `0.00058` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00058` | `0.00058` | 3 | 3 |
| `CONTINUITY_QFLAG` | `0.00057` | `0.00057` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00003` | `0.00003` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,488 | 348,975 | 340,274 | 49/50 | `0.0313` | `0.0363` | `0.0327` | `0.0244` | `0.0158` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,576 | 563,707 | 562,182 | 49/50 | `0.0294` | `0.0338` | `0.0310` | `0.0336` | `0.0050` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.3037` | `0.0400` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.2893` | `0.0345` |
| 3 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3645` | `0.0198` |
| 4 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0772` | `0.0190` |
| 5 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3521` | `0.0186` |
| 6 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3555` | `0.3741` | `0.0186` |
| 7 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3613` | `0.0180` |
| 8 | `ORDERING_BIC8` | `ORDERING_TOKENS` | `0.0944` | `0.0786` | `0.0158` |
| 9 | `ORDERING_TOKENS` | `ORDERING_BIC8` | `0.0900` | `0.0747` | `0.0153` |
| 10 | `ORDERING_TOKENS` | `ORDERING_ACCOUNT` | `0.1137` | `0.1013` | `0.0124` |
| 11 | `ORDERING_DETAILS` | `ORDERING_BIC8` | `0.0862` | `0.0743` | `0.0118` |
| 12 | `ORDERING_BIC8` | `ORDERING_DETAILS` | `0.0873` | `0.0755` | `0.0117` |
| 13 | `ORDERING_DETAILS` | `ORDERING_ACCOUNT` | `0.1109` | `0.0999` | `0.0111` |
| 14 | `ANOMALY_TYPE` | `ORDERING_ACCOUNT` | `0.0259` | `0.0361` | `0.0102` |
| 15 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0715` | `0.0809` | `0.0094` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0772` | `0.0190` |
| 2 | `O_IS_IBAN` | `CURRENCY_CODE` | `0.5967` | `0.5813` | `0.0154` |
| 3 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1301` | `0.0079` |
| 4 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1398` | `0.0073` |
| 5 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1212` | `0.0069` |
| 6 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0473` | `0.0063` |
| 7 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6238` | `0.0063` |
| 8 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1292` | `0.0061` |
| 9 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1890` | `0.0056` |
| 10 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1884` | `0.0054` |
| 11 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0591` | `0.0045` |
| 12 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5622` | `0.0043` |
| 13 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5387` | `0.0038` |
| 14 | `CURRENCY_CODE` | `O_IS_IBAN` | `0.1480` | `0.1445` | `0.0035` |
| 15 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0114` | `0.0141` | `0.0027` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,056 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=413,452 gen=412,991 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73545` | distinct ref=617,247 gen=610,527 |
| 4 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.30896` | tag_length |
| 5 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.29313` | tag_length |
| 6 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.09589` | tag_length |
| 7 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.09503` | tag_length |
| 8 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.09437` | tag_length |
| 9 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.08029` | base_metric |
| 10 | `ORDERING_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.07898` | per_row_count |
| 11 | `BENEFICIARY_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.07431` | per_row_count |
| 12 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.07243` | tag_length |
| 13 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.07229` | tag_length |
| 14 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.07067` | base_metric |
| 15 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.06999` | tag_length |
| 16 | `ORDERING_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `0.06935` | tag_length |
| 17 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.06645` | base_metric |
| 18 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.06569` | base_metric |
| 19 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.06413` | base_metric |
| 20 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.06391` | base_metric |
| 21 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.06153` | base_metric |
| 22 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.06029` | base_metric |
| 23 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.05959` | base_metric |
| 24 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.05893` | base_metric |
| 25 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.05870` | base_metric |
| 26 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05822` | tag_length |
| 27 | `BENEFICIARY_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.05787` | tag_length |
| 28 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.05770` | base_metric |
| 29 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.05700` | base_metric |
| 30 | `ORDERING_TOKENS.tag_count` | `text_metric` | `0.05510` | base_metric |
| 31 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.05504` | tag_length |
| 32 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05437` | distinct ref=6,716 gen=6,755 |
| 33 | `ORDERING_BIC8` | `ref_categorical` | `0.05294` | distinct ref=6,958 gen=6,957 |
| 34 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05260` | tag_length |
| 35 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05226` | tag_length |
| 36 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.05177` | tag_length |
| 37 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.05130` | tag_length |
| 38 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.05024` | base_metric |
| 39 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.04997` | base_metric |
| 40 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.04947` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
