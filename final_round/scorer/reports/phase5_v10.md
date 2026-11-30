# Local Scorer Report: `phase5_v10`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.50 / 100** (composite distance `0.01505`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00990` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.03071` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00097` (max `0.0201`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02741` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00033` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,041 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22414` | 413,452 | 413,010 |
| `BIC8_PATH` | `0.73539` | `0.00833` | 617,247 | 610,521 |
| `BENEFICIARY_BIC8` | `0.05440` | `0.00942` | 6,716 | 6,754 |
| `ORDERING_BIC8` | `0.05298` | `0.00870` | 6,958 | 6,956 |
| `CURRENCY_CODE` | `0.01214` | `0.01214` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00286` | `0.00286` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00268` | `0.00268` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00059` | `0.00059` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00057` | `0.00057` | 3 | 3 |
| `CONTINUITY_QFLAG` | `0.00056` | `0.00056` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00002` | `0.00002` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,489 | 348,975 | 340,238 | 49/50 | `0.0315` | `0.0365` | `0.0330` | `0.0247` | `0.0159` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,538 | 563,707 | 560,109 | 48/50 | `0.0274` | `0.0335` | `0.0281` | `0.0328` | `0.0056` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3647` | `0.0201` |
| 2 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3555` | `0.3750` | `0.0195` |
| 3 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3626` | `0.0194` |
| 4 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3528` | `0.0194` |
| 5 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6333` | `0.0179` |
| 6 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0868` | `0.0163` |
| 7 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2281` | `0.0145` |
| 8 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.3314` | `0.0123` |
| 9 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.3122` | `0.0116` |
| 10 | `ANOMALY_TYPE` | `BENEFICIARY_BIC8` | `0.0734` | `0.0843` | `0.0109` |
| 11 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0715` | `0.0817` | `0.0102` |
| 12 | `ORDERING_TYPE` | `ORDERING_TOKENS` | `0.0271` | `0.0195` | `0.0075` |
| 13 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0888` | `0.0073` |
| 14 | `ANOMALY_TYPE` | `BIC8_PATH` | `0.0065` | `0.0136` | `0.0071` |
| 15 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6238` | `0.0062` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0868` | `0.0163` |
| 2 | `O_IS_IBAN` | `CURRENCY_CODE` | `0.5967` | `0.5833` | `0.0135` |
| 3 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0888` | `0.0073` |
| 4 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1897` | `0.0063` |
| 5 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6238` | `0.0062` |
| 6 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1888` | `0.0058` |
| 7 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0592` | `0.0044` |
| 8 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5623` | `0.0043` |
| 9 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5387` | `0.0039` |
| 10 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0441` | `0.0031` |
| 11 | `CURRENCY_CODE` | `O_IS_IBAN` | `0.1480` | `0.1450` | `0.0031` |
| 12 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0190` | `0.0219` | `0.0030` |
| 13 | `END_SWAP` | `B_CC` | `0.0034` | `0.0007` | `0.0027` |
| 14 | `ANOMALY_TYPE` | `TRANSACTION_TYPE_CODE` | `0.0025` | `0.0048` | `0.0023` |
| 15 | `B_IS_IBAN` | `CURRENCY_CODE` | `0.0072` | `0.0092` | `0.0020` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,041 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=413,452 gen=413,010 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73539` | distinct ref=617,247 gen=610,521 |
| 4 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.09443` | tag_length |
| 5 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.07074` | base_metric |
| 6 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.07061` | base_metric |
| 7 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.07041` | tag_length |
| 8 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.06958` | tag_length |
| 9 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.06941` | tag_length |
| 10 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.06722` | base_metric |
| 11 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.06690` | tag_length |
| 12 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.06674` | tag_length |
| 13 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.06183` | base_metric |
| 14 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.06090` | base_metric |
| 15 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.06054` | base_metric |
| 16 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.05748` | tag_length |
| 17 | `BENEFICIARY_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.05713` | tag_length |
| 18 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.05590` | base_metric |
| 19 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.05509` | base_metric |
| 20 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.05477` | base_metric |
| 21 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05440` | distinct ref=6,716 gen=6,754 |
| 22 | `ORDERING_BIC8` | `ref_categorical` | `0.05298` | distinct ref=6,958 gen=6,956 |
| 23 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.05216` | base_metric |
| 24 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.05196` | base_metric |
| 25 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.05174` | base_metric |
| 26 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05095` | tag_length |
| 27 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.05078` | tag_length |
| 28 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05047` | tag_length |
| 29 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.04987` | base_metric |
| 30 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.04817` | base_metric |
| 31 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.04804` | tag_length |
| 32 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.04799` | base_metric |
| 33 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.04713` | tag_length |
| 34 | `ORDERING_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `0.04601` | tag_length |
| 35 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.04599` | tag_length |
| 36 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.04577` | base_metric |
| 37 | `BENEFICIARY_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `0.04574` | tag_length |
| 38 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.04546` | base_metric |
| 39 | `ORDERING_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.04456` | per_row_count |
| 40 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.04452` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
