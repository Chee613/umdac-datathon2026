# Local Scorer Report: `seed_v13_s1`

- **Target:** `C:/Users/yongj/AppData/Local/Temp/claude/99a1860c2bee15a1/9dbffef8-0002-4f23-8d05-e3984d790b1c/scratchpad/variants\seed_v13_s1\output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.60 / 100** (composite distance `0.01397`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00973` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.02824` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00107` (max `0.0308`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02443` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00136` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26438` | 149,971 | 150,574 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22319` | 414,097 | 417,326 |
| `BIC8_PATH` | `0.73480` | `0.00842` | 615,256 | 616,871 |
| `ORDERING_BIC8` | `0.05220` | `0.00904` | 6,924 | 6,927 |
| `BENEFICIARY_BIC8` | `0.05187` | `0.00791` | 6,755 | 6,701 |
| `CURRENCY_CODE` | `0.00707` | `0.00707` | 153 | 153 |
| `PARTICIPANT_COUNT` | `0.00206` | `0.00206` | 15 | 14 |
| `CURRENCY_CONVERSION_COUNT` | `0.00164` | `0.00164` | 14 | 13 |
| `TRANSACTION_TYPE_CODE` | `0.00150` | `0.00150` | 3 | 3 |
| `ANOMALY_TYPE` | `0.00116` | `0.00116` | 7 | 7 |
| `CONTINUITY_QFLAG` | `0.00113` | `0.00113` | 2 | 2 |
| `ORDERING_TYPE` | `0.00089` | `0.00089` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00014` | `0.00014` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,456 | 7,430 | 348,077 | 348,372 | 49/50 | `0.0318` | `0.0265` | `0.0260` | `0.0234` | `0.0043` |
| `hop` (top-50 edges: 46/50) | 7,506 | 7,516 | 563,400 | 563,641 | 48/50 | `0.0295` | `0.0280` | `0.0299` | `0.0296` | `0.0042` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.1272` | `0.0308` |
| 2 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0110` | `0.0355` | `0.0245` |
| 3 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0359` | `0.0205` |
| 4 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0710` | `0.0891` | `0.0181` |
| 5 | `ANOMALY_TYPE` | `BENEFICIARY_TOKENS` | `0.0157` | `0.0320` | `0.0162` |
| 6 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3547` | `0.3701` | `0.0154` |
| 7 | `ANOMALY_TYPE` | `BENEFICIARY_DETAILS` | `0.0153` | `0.0305` | `0.0152` |
| 8 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3426` | `0.3567` | `0.0141` |
| 9 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3339` | `0.3459` | `0.0120` |
| 10 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0154` | `0.0112` |
| 11 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3451` | `0.3563` | `0.0112` |
| 12 | `ANOMALY_TYPE` | `ORDERING_TOKENS` | `0.0187` | `0.0283` | `0.0096` |
| 13 | `ANOMALY_TYPE` | `ORDERING_ACCOUNT` | `0.0259` | `0.0353` | `0.0093` |
| 14 | `CURRENCY_CODE` | `ORDERING_DETAILS` | `0.0352` | `0.0263` | `0.0089` |
| 15 | `ANOMALY_TYPE` | `EPOCH_SECONDS` | `0.0107` | `0.0189` | `0.0083` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.0214` | `0.1109` |
| 2 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.0191` | `0.0950` |
| 3 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.2362` | `0.0434` |
| 4 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.2363` | `0.0428` |
| 5 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0080` | `0.0331` |
| 6 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.1451` | `0.0331` |
| 7 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.1454` | `0.0321` |
| 8 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.1272` | `0.0308` |
| 9 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0359` | `0.0205` |
| 10 | `O_CC` | `O_TEXT_STYLE` | `0.0235` | `0.0038` | `0.0197` |
| 11 | `H1_CC` | `O_TEXT_STYLE` | `0.0203` | `0.0034` | `0.0169` |
| 12 | `CURRENCY_CODE` | `O_TEXT_STYLE` | `0.0099` | `0.0019` | `0.0080` |
| 13 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.0984` | `0.0073` |
| 14 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0143` | `0.0058` |
| 15 | `O_TEXT_STYLE` | `O_IS_IBAN` | `0.0049` | `0.0003` | `0.0045` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=149,971 gen=150,574 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=414,097 gen=417,326 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73480` | distinct ref=615,256 gen=616,871 |
| 4 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.10656` | tag_length |
| 5 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.07999` | base_metric |
| 6 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.07442` | tag_length |
| 7 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.07313` | tag_length |
| 8 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.07230` | tag_length |
| 9 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.06958` | base_metric |
| 10 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.06517` | tag_length |
| 11 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.05860` | base_metric |
| 12 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.05667` | base_metric |
| 13 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.05567` | tag_length |
| 14 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05490` | tag_length |
| 15 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.05477` | base_metric |
| 16 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.05452` | base_metric |
| 17 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.05360` | base_metric |
| 18 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.05343` | base_metric |
| 19 | `ORDERING_BIC8` | `ref_categorical` | `0.05220` | distinct ref=6,924 gen=6,927 |
| 20 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05187` | distinct ref=6,755 gen=6,701 |
| 21 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05186` | tag_length |
| 22 | `BENEFICIARY_DETAILS.tag_count` | `text_metric` | `0.05125` | base_metric |
| 23 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05069` | tag_length |
| 24 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05064` | tag_length |
| 25 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.04867` | base_metric |
| 26 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.04847` | base_metric |
| 27 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.04808` | tag_length |
| 28 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.04746` | base_metric |
| 29 | `ORDERING_DETAILS.tag_count` | `text_metric` | `0.04603` | base_metric |
| 30 | `BENEFICIARY_TOKENS.tag_count[last_name]` | `tokens_tag_count` | `0.04444` | per_row_count |
| 31 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.04436` | base_metric |
| 32 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.04302` | tag_length |
| 33 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.04223` | base_metric |
| 34 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.04160` | base_metric |
| 35 | `graph_hop.top50_node_miss` | `graph` | `0.04000` | overlap=48/50 |
| 36 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.03971` | base_metric |
| 37 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03954` | base_metric |
| 38 | `BENEFICIARY_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.03898` | per_row_count |
| 39 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.03839` | tag_length |
| 40 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03762` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
