# Local Scorer Report: `mine_v00_naive`

- **Target:** `my_generator/naive/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **75.91 / 100** (composite distance `0.24089`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.09849` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.74752` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.03372` (max `0.8354`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.09563` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.04039` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26438` | 149,971 | 289,387 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22319` | 414,097 | 603,614 |
| `BIC8_PATH` | `0.88590` | `0.12723` | 615,256 | 779,461 |
| `ORDERING_BIC8` | `0.05254` | `0.00839` | 6,924 | 6,925 |
| `BENEFICIARY_BIC8` | `0.05241` | `0.00884` | 6,755 | 6,723 |
| `CURRENCY_CODE` | `0.00752` | `0.00752` | 153 | 153 |
| `CURRENCY_CONVERSION_COUNT` | `0.00268` | `0.00268` | 14 | 14 |
| `PARTICIPANT_COUNT` | `0.00223` | `0.00223` | 15 | 13 |
| `ANOMALY_TYPE` | `0.00158` | `0.00158` | 7 | 7 |
| `CONTINUITY_QFLAG` | `0.00131` | `0.00131` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00070` | `0.00070` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00013` | `0.00013` | 2 | 2 |
| `ORDERING_TYPE` | `0.00009` | `0.00009` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,456 | 7,442 | 348,077 | 586,493 | 48/50 | `0.1810` | `0.1282` | `0.0248` | `0.0250` | `0.1324` |
| `hop` (top-50 edges: 30/50) | 7,506 | 7,603 | 563,400 | 846,404 | 43/50 | `0.1295` | `0.1196` | `0.0714` | `0.0742` | `0.0815` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `TRANSACTION_TYPE_CODE` | `PARTICIPANT_COUNT` | `0.8355` | `0.0000` | `0.8354` |
| 2 | `PARTICIPANT_COUNT` | `TRANSACTION_TYPE_CODE` | `0.6332` | `0.0000` | `0.6332` |
| 3 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6181` | `0.0001` | `0.6180` |
| 4 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5585` | `0.0000` | `0.5585` |
| 5 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5351` | `0.0000` | `0.5351` |
| 6 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6166` | `0.1338` | `0.4828` |
| 7 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5685` | `0.1509` | `0.4175` |
| 8 | `CURRENCY_CONVERSION_COUNT` | `TRANSACTION_TYPE_CODE` | `0.3665` | `0.0000` | `0.3665` |
| 9 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3547` | `0.0000` | `0.3547` |
| 10 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3451` | `0.0000` | `0.3451` |
| 11 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3427` | `0.0000` | `0.3427` |
| 12 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3426` | `0.0000` | `0.3426` |
| 13 | `CURRENCY_CODE` | `ORDERING_BIC8` | `0.3428` | `0.0052` | `0.3376` |
| 14 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3339` | `0.0000` | `0.3339` |
| 15 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3229` | `0.0000` | `0.3229` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `CONTINUITY_QFLAG` | `HAS_ELLIPSIS` | `1.0000` | `0.0000` | `1.0000` |
| 2 | `B_IS_IBAN` | `B_CC` | `1.0000` | `0.0000` | `1.0000` |
| 3 | `HAS_ELLIPSIS` | `CONTINUITY_QFLAG` | `1.0000` | `0.0000` | `1.0000` |
| 4 | `O_IS_IBAN` | `O_CC` | `1.0000` | `0.0000` | `1.0000` |
| 5 | `CURRENCY_CODE` | `H1_CC` | `0.8871` | `0.0044` | `0.8827` |
| 6 | `TRANSACTION_TYPE_CODE` | `PARTICIPANT_COUNT` | `0.8355` | `0.0000` | `0.8354` |
| 7 | `O_IS_IBAN` | `H1_CC` | `0.8333` | `0.0000` | `0.8333` |
| 8 | `B_IS_IBAN` | `HLAST_CC` | `0.8306` | `0.0000` | `0.8306` |
| 9 | `CURRENCY_CODE` | `O_CC` | `0.8079` | `0.0044` | `0.8035` |
| 10 | `H1_CC` | `CURRENCY_CODE` | `0.6569` | `0.0033` | `0.6537` |
| 11 | `PARTICIPANT_COUNT` | `TRANSACTION_TYPE_CODE` | `0.6332` | `0.0000` | `0.6332` |
| 12 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6181` | `0.0001` | `0.6180` |
| 13 | `O_IS_IBAN` | `CURRENCY_CODE` | `0.5976` | `0.0000` | `0.5976` |
| 14 | `O_CC` | `CURRENCY_CODE` | `0.5983` | `0.0033` | `0.5950` |
| 15 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5585` | `0.0000` | `0.5585` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=149,971 gen=289,387 |
| 2 | `ORDERING_TOKENS.tag_len[chr]` | `tokens_tag_len` | `1.00000` | tag_length |
| 3 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `1.00000` | tag_length |
| 4 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `1.00000` | tag_length |
| 5 | `ORDERING_TOKENS.tag_len[finance_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 6 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `1.00000` | tag_length |
| 7 | `ORDERING_TOKENS.tag_len[iban]` | `tokens_tag_len` | `1.00000` | tag_length |
| 8 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `1.00000` | tag_length |
| 9 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `1.00000` | tag_length |
| 10 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `1.00000` | tag_length |
| 11 | `ORDERING_TOKENS.tag_len[other_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 12 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `1.00000` | tag_length |
| 13 | `ORDERING_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `1.00000` | tag_length |
| 14 | `ORDERING_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 15 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `1.00000` | tag_length |
| 16 | `ORDERING_TOKENS.tag_len[truncation]` | `tokens_tag_len` | `1.00000` | tag_length |
| 17 | `BENEFICIARY_TOKENS.tag_len[chr]` | `tokens_tag_len` | `1.00000` | tag_length |
| 18 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `1.00000` | tag_length |
| 19 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `1.00000` | tag_length |
| 20 | `BENEFICIARY_TOKENS.tag_len[finance_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 21 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `1.00000` | tag_length |
| 22 | `BENEFICIARY_TOKENS.tag_len[iban]` | `tokens_tag_len` | `1.00000` | tag_length |
| 23 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `1.00000` | tag_length |
| 24 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `1.00000` | tag_length |
| 25 | `BENEFICIARY_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `1.00000` | tag_length |
| 26 | `BENEFICIARY_TOKENS.tag_len[other_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 27 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `1.00000` | tag_length |
| 28 | `BENEFICIARY_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `1.00000` | tag_length |
| 29 | `BENEFICIARY_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 30 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `1.00000` | tag_length |
| 31 | `BENEFICIARY_TOKENS.tag_len[truncation]` | `tokens_tag_len` | `1.00000` | tag_length |
| 32 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=414,097 gen=603,614 |
| 33 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.99867` | base_metric |
| 34 | `BENEFICIARY_TOKENS.digit_count` | `text_metric` | `0.97264` | base_metric |
| 35 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.97121` | base_metric |
| 36 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.96925` | base_metric |
| 37 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.96646` | base_metric |
| 38 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.96627` | base_metric |
| 39 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.96408` | base_metric |
| 40 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.96388` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
