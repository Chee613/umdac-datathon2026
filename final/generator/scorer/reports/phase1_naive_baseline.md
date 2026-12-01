# Local Scorer Report: `phase1_naive_baseline`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **81.92 / 100** (composite distance `0.18078`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.07980` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.52590` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.03342` (max `0.8353`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.10226` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.04858` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 366,622 |
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 198,603 |
| `BIC8_PATH` | `0.89387` | `0.12891` | 617,247 | 817,086 |
| `ORDERING_BIC8` | `0.05310` | `0.00855` | 6,958 | 6,875 |
| `BENEFICIARY_BIC8` | `0.05291` | `0.00780` | 6,716 | 6,692 |
| `CURRENCY_CODE` | `0.00720` | `0.00720` | 155 | 154 |
| `PARTICIPANT_COUNT` | `0.00279` | `0.00279` | 15 | 14 |
| `ANOMALY_TYPE` | `0.00199` | `0.00199` | 7 | 7 |
| `CURRENCY_CONVERSION_COUNT` | `0.00197` | `0.00197` | 14 | 14 |
| `TRANSACTION_TYPE_CODE` | `0.00069` | `0.00069` | 3 | 3 |
| `CONTINUITY_QFLAG` | `0.00061` | `0.00061` | 2 | 2 |
| `ORDERING_TYPE` | `0.00039` | `0.00039` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00031` | `0.00031` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,399 | 348,975 | 586,795 | 50/50 | `0.1816` | `0.1284` | `0.0441` | `0.0319` | `0.1320` |
| `hop` (top-50 edges: 28/50) | 7,505 | 7,557 | 563,707 | 889,028 | 42/50 | `0.1364` | `0.1376` | `0.0721` | `0.1127` | `0.0903` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `TRANSACTION_TYPE_CODE` | `PARTICIPANT_COUNT` | `0.8353` | `0.0000` | `0.8353` |
| 2 | `PARTICIPANT_COUNT` | `TRANSACTION_TYPE_CODE` | `0.6330` | `0.0000` | `0.6330` |
| 3 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.0001` | `0.6175` |
| 4 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.0000` | `0.5579` |
| 5 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.0001` | `0.5348` |
| 6 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.1271` | `0.4883` |
| 7 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5758` | `0.1483` | `0.4276` |
| 8 | `CURRENCY_CONVERSION_COUNT` | `TRANSACTION_TYPE_CODE` | `0.3662` | `0.0000` | `0.3662` |
| 9 | `CURRENCY_CODE` | `ORDERING_BIC8` | `0.3411` | `0.0052` | `0.3359` |
| 10 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.0127` | `0.3310` |
| 11 | `ORDERING_BIC8` | `CURRENCY_CODE` | `0.3102` | `0.0047` | `0.3055` |
| 12 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.0191` | `0.3047` |
| 13 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3555` | `0.0544` | `0.3011` |
| 14 | `BIC8_PATH` | `BENEFICIARY_BIC8` | `0.3862` | `0.0962` | `0.2900` |
| 15 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.0616` | `0.2830` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `CONTINUITY_QFLAG` | `HAS_ELLIPSIS` | `1.0000` | `0.0000` | `1.0000` |
| 2 | `HAS_ELLIPSIS` | `CONTINUITY_QFLAG` | `1.0000` | `0.0000` | `1.0000` |
| 3 | `B_IS_IBAN` | `B_CC` | `1.0000` | `0.0001` | `0.9999` |
| 4 | `O_IS_IBAN` | `O_CC` | `1.0000` | `0.0002` | `0.9998` |
| 5 | `H1_CC` | `O_CC` | `0.9032` | `0.0046` | `0.8986` |
| 6 | `O_CC` | `H1_CC` | `0.9031` | `0.0046` | `0.8985` |
| 7 | `B_CC` | `HLAST_CC` | `0.9018` | `0.0046` | `0.8972` |
| 8 | `HLAST_CC` | `B_CC` | `0.9014` | `0.0044` | `0.8970` |
| 9 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.0044` | `0.8826` |
| 10 | `TRANSACTION_TYPE_CODE` | `PARTICIPANT_COUNT` | `0.8353` | `0.0000` | `0.8353` |
| 11 | `B_IS_IBAN` | `HLAST_CC` | `0.8314` | `0.0001` | `0.8312` |
| 12 | `O_IS_IBAN` | `H1_CC` | `0.8309` | `0.0002` | `0.8307` |
| 13 | `CURRENCY_CODE` | `O_CC` | `0.8067` | `0.0044` | `0.8024` |
| 14 | `H1_CC` | `CURRENCY_CODE` | `0.6563` | `0.0033` | `0.6531` |
| 15 | `PARTICIPANT_COUNT` | `TRANSACTION_TYPE_CODE` | `0.6330` | `0.0000` | `0.6330` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=366,622 |
| 2 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `1.00000` | tag_length |
| 3 | `ORDERING_TOKENS.tag_len[finance_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 4 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `1.00000` | tag_length |
| 5 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `1.00000` | tag_length |
| 6 | `ORDERING_TOKENS.tag_len[other_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 7 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `1.00000` | tag_length |
| 8 | `ORDERING_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 9 | `ORDERING_TOKENS.tag_len[truncation]` | `tokens_tag_len` | `1.00000` | tag_length |
| 10 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `1.00000` | tag_length |
| 11 | `BENEFICIARY_TOKENS.tag_len[finance_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 12 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `1.00000` | tag_length |
| 13 | `BENEFICIARY_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `1.00000` | tag_length |
| 14 | `BENEFICIARY_TOKENS.tag_len[other_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 15 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `1.00000` | tag_length |
| 16 | `BENEFICIARY_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 17 | `BENEFICIARY_TOKENS.tag_len[truncation]` | `tokens_tag_len` | `1.00000` | tag_length |
| 18 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=198,603 |
| 19 | `BIC8_PATH.start_swap` | `path_struct` | `0.91880` | discrete |
| 20 | `BIC8_PATH.end_swap` | `path_struct` | `0.91832` | discrete |
| 21 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.90896` | base_metric |
| 22 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.90218` | base_metric |
| 23 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.89387` | distinct ref=617,247 gen=817,086 |
| 24 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.88627` | base_metric |
| 25 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.88434` | base_metric |
| 26 | `BENEFICIARY_TOKENS.line_count` | `text_metric` | `0.88160` | base_metric |
| 27 | `ORDERING_TOKENS.line_count` | `text_metric` | `0.87781` | base_metric |
| 28 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.81187` | base_metric |
| 29 | `ORDERING_TOKENS.space_count` | `text_metric` | `0.80579` | base_metric |
| 30 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.75540` | base_metric |
| 31 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.73581` | base_metric |
| 32 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.70996` | base_metric |
| 33 | `ORDERING_TOKENS.tag_count` | `text_metric` | `0.70858` | base_metric |
| 34 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.70478` | tag_length |
| 35 | `BENEFICIARY_DETAILS.line_count` | `text_metric` | `0.69426` | base_metric |
| 36 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.69025` | base_metric |
| 37 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.68775` | tag_length |
| 38 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.68299` | base_metric |
| 39 | `BENEFICIARY_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.66491` | tag_length |
| 40 | `ORDERING_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.64840` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
