# Local Scorer Report: `abl_covered_random`

- **Target:** `C:/Users/yongj/AppData/Local/Temp/claude/99a1860c2bee15a1/9dbffef8-0002-4f23-8d05-e3984d790b1c/scratchpad/variants\abl_covered_random\output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.40 / 100** (composite distance `0.01597`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01460` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.02875` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00168` (max `0.0867`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02597` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00149` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26438` | 149,971 | 150,472 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22319` | 414,097 | 416,563 |
| `BIC8_PATH` | `0.73475` | `0.00800` | 615,256 | 616,363 |
| `TRANSACTION_TYPE_CODE` | `0.07887` | `0.07887` | 3 | 3 |
| `ORDERING_BIC8` | `0.05181` | `0.00832` | 6,924 | 6,933 |
| `BENEFICIARY_BIC8` | `0.05174` | `0.00858` | 6,755 | 6,684 |
| `CURRENCY_CODE` | `0.00702` | `0.00702` | 153 | 154 |
| `PARTICIPANT_COUNT` | `0.00230` | `0.00230` | 15 | 14 |
| `CURRENCY_CONVERSION_COUNT` | `0.00216` | `0.00216` | 14 | 14 |
| `ANOMALY_TYPE` | `0.00141` | `0.00141` | 7 | 7 |
| `CONTINUITY_QFLAG` | `0.00109` | `0.00109` | 2 | 2 |
| `ORDERING_TYPE` | `0.00077` | `0.00077` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00057` | `0.00057` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,456 | 7,406 | 348,077 | 348,467 | 49/50 | `0.0362` | `0.0276` | `0.0269` | `0.0273` | `0.0042` |
| `hop` (top-50 edges: 47/50) | 7,506 | 7,491 | 563,400 | 563,812 | 48/50 | `0.0280` | `0.0280` | `0.0393` | `0.0307` | `0.0035` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `TRANSACTION_TYPE_CODE` | `PARTICIPANT_COUNT` | `0.8355` | `0.9221` | `0.0867` |
| 2 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5585` | `0.6166` | `0.0580` |
| 3 | `TRANSACTION_TYPE_CODE` | `ORDERING_BIC8` | `0.0325` | `0.0003` | `0.0322` |
| 4 | `ANOMALY_TYPE` | `BENEFICIARY_TOKENS` | `0.0157` | `0.0410` | `0.0252` |
| 5 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1133` | `0.0222` |
| 6 | `ANOMALY_TYPE` | `ORDERING_TOKENS` | `0.0187` | `0.0377` | `0.0190` |
| 7 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0110` | `0.0294` | `0.0184` |
| 8 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0325` | `0.0171` |
| 9 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3547` | `0.3718` | `0.0171` |
| 10 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3426` | `0.3570` | `0.0145` |
| 11 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0798` | `0.0918` | `0.0120` |
| 12 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3339` | `0.3456` | `0.0117` |
| 13 | `TRANSACTION_TYPE_CODE` | `ORDERING_ACCOUNT` | `0.0115` | `0.0003` | `0.0112` |
| 14 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3451` | `0.3560` | `0.0109` |
| 15 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0158` | `0.0109` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.0417` | `0.0906` |
| 2 | `TRANSACTION_TYPE_CODE` | `PARTICIPANT_COUNT` | `0.8355` | `0.9221` | `0.0867` |
| 3 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.0370` | `0.0771` |
| 4 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5585` | `0.6166` | `0.0580` |
| 5 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0090` | `0.0321` |
| 6 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.2198` | `0.0270` |
| 7 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.2189` | `0.0255` |
| 8 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1133` | `0.0222` |
| 9 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0325` | `0.0171` |
| 10 | `O_CC` | `O_TEXT_STYLE` | `0.0235` | `0.0075` | `0.0160` |
| 11 | `H1_CC` | `O_TEXT_STYLE` | `0.0203` | `0.0066` | `0.0136` |
| 12 | `TRANSACTION_TYPE_CODE` | `H1_CC` | `0.0139` | `0.0003` | `0.0136` |
| 13 | `TRANSACTION_TYPE_CODE` | `O_CC` | `0.0127` | `0.0003` | `0.0124` |
| 14 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0186` | `0.0101` |
| 15 | `CURRENCY_CODE` | `O_TEXT_STYLE` | `0.0099` | `0.0022` | `0.0077` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=149,971 gen=150,472 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=414,097 gen=416,563 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73475` | distinct ref=615,256 gen=616,363 |
| 4 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.10291` | tag_length |
| 5 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.07948` | tag_length |
| 6 | `TRANSACTION_TYPE_CODE` | `ref_categorical` | `0.07887` | distinct ref=3 gen=3 |
| 7 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.07849` | base_metric |
| 8 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.07100` | base_metric |
| 9 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.07098` | tag_length |
| 10 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.06659` | tag_length |
| 11 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.06194` | base_metric |
| 12 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05824` | tag_length |
| 13 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.05721` | base_metric |
| 14 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.05689` | base_metric |
| 15 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.05685` | tag_length |
| 16 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.05613` | base_metric |
| 17 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.05612` | base_metric |
| 18 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05585` | tag_length |
| 19 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.05366` | tag_length |
| 20 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05253` | tag_length |
| 21 | `ORDERING_BIC8` | `ref_categorical` | `0.05181` | distinct ref=6,924 gen=6,933 |
| 22 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05174` | distinct ref=6,755 gen=6,684 |
| 23 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05150` | tag_length |
| 24 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.05138` | base_metric |
| 25 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.05101` | base_metric |
| 26 | `BENEFICIARY_DETAILS.tag_count` | `text_metric` | `0.05011` | base_metric |
| 27 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.04871` | tag_length |
| 28 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.04862` | tag_length |
| 29 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.04735` | tag_length |
| 30 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04693` | base_metric |
| 31 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.04669` | base_metric |
| 32 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.04476` | base_metric |
| 33 | `BENEFICIARY_TOKENS.tag_count[last_name]` | `tokens_tag_count` | `0.04432` | per_row_count |
| 34 | `ORDERING_DETAILS.tag_count` | `text_metric` | `0.04386` | base_metric |
| 35 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.04211` | base_metric |
| 36 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.04185` | base_metric |
| 37 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04171` | tag_length |
| 38 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.04102` | base_metric |
| 39 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.04011` | base_metric |
| 40 | `graph_hop.top50_node_miss` | `graph` | `0.04000` | overlap=48/50 |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
