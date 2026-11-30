# Local Scorer Report: `team_champion_rescored`

- **Target:** `C:/Users/yongj/AppData/Local/Temp/claude/99a1860c2bee15a1/9dbffef8-0002-4f23-8d05-e3984d790b1c/scratchpad/champion/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.05 / 100** (composite distance `0.00952`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00957` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01176` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00078` (max `0.0155`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02322` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00041` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26438` | 149,971 | 149,046 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22319` | 414,097 | 412,991 |
| `BIC8_PATH` | `0.73489` | `0.00815` | 615,256 | 616,696 |
| `BENEFICIARY_BIC8` | `0.05264` | `0.00931` | 6,755 | 6,731 |
| `ORDERING_BIC8` | `0.05210` | `0.00761` | 6,924 | 6,945 |
| `CURRENCY_CODE` | `0.00894` | `0.00894` | 153 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00348` | `0.00348` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00300` | `0.00300` | 15 | 15 |
| `CONTINUITY_QFLAG` | `0.00144` | `0.00144` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00142` | `0.00142` | 3 | 3 |
| `ANOMALY_TYPE` | `0.00072` | `0.00072` | 7 | 7 |
| `ORDERING_TYPE` | `0.00052` | `0.00052` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00045` | `0.00045` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,456 | 7,440 | 348,077 | 349,918 | 49/50 | `0.0302` | `0.0339` | `0.0301` | `0.0227` | `0.0049` |
| `hop` (top-50 edges: 46/50) | 7,506 | 7,480 | 563,400 | 565,093 | 49/50 | `0.0311` | `0.0232` | `0.0315` | `0.0277` | `0.0033` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3427` | `0.3273` | `0.0155` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6166` | `0.6272` | `0.0105` |
| 3 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3426` | `0.3521` | `0.0096` |
| 4 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0710` | `0.0803` | `0.0093` |
| 5 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1000` | `0.0088` |
| 6 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2144` | `0.2225` | `0.0080` |
| 7 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0762` | `0.0841` | `0.0079` |
| 8 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3547` | `0.3624` | `0.0077` |
| 9 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0223` | `0.0069` |
| 10 | `ANOMALY_TYPE` | `ORDERING_TOKENS` | `0.0187` | `0.0253` | `0.0066` |
| 11 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0209` | `0.0058` |
| 12 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0110` | `0.0166` | `0.0056` |
| 13 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3339` | `0.3395` | `0.0056` |
| 14 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6181` | `0.6235` | `0.0054` |
| 15 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0480` | `0.0531` | `0.0051` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.1336` | `0.0216` |
| 2 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.1337` | `0.0204` |
| 3 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1000` | `0.0088` |
| 4 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0223` | `0.0069` |
| 5 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.1391` | `0.0067` |
| 6 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.1203` | `0.0062` |
| 7 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0469` | `0.0058` |
| 8 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6181` | `0.6235` | `0.0054` |
| 9 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0138` | `0.0054` |
| 10 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.1013` | `0.0049` |
| 11 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5585` | `0.5625` | `0.0039` |
| 12 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5351` | `0.5388` | `0.0037` |
| 13 | `CURRENCY_CODE` | `H1_CC` | `0.8871` | `0.8907` | `0.0036` |
| 14 | `END_SWAP` | `B_CC` | `0.0036` | `0.0005` | `0.0031` |
| 15 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0568` | `0.0596` | `0.0029` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=149,971 gen=149,046 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=414,097 gen=412,991 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73489` | distinct ref=615,256 gen=616,696 |
| 4 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05264` | distinct ref=6,755 gen=6,731 |
| 5 | `ORDERING_BIC8` | `ref_categorical` | `0.05210` | distinct ref=6,924 gen=6,945 |
| 6 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.04732` | base_metric |
| 7 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04495` | base_metric |
| 8 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04421` | tag_length |
| 9 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.03983` | base_metric |
| 10 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03876` | base_metric |
| 11 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.03586` | base_metric |
| 12 | `graph_endpoint.in_unw` | `graph` | `0.03393` | log_40bins |
| 13 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.03334` | base_metric |
| 14 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.03296` | base_metric |
| 15 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.03176` | base_metric |
| 16 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.03170` | tag_length |
| 17 | `graph_hop.out_w` | `graph` | `0.03153` | log_40bins |
| 18 | `graph_hop.out_unw` | `graph` | `0.03107` | log_40bins |
| 19 | `graph_endpoint.out_unw` | `graph` | `0.03017` | log_40bins |
| 20 | `graph_endpoint.out_w` | `graph` | `0.03009` | log_40bins |
| 21 | `BENEFICIARY_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `0.02779` | tag_length |
| 22 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02770` | base_metric |
| 23 | `graph_hop.in_w` | `graph` | `0.02767` | log_40bins |
| 24 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02735` | tag_length |
| 25 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02558` | base_metric |
| 26 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.02410` | base_metric |
| 27 | `graph_hop.in_unw` | `graph` | `0.02320` | log_40bins |
| 28 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02295` | tag_length |
| 29 | `graph_endpoint.in_w` | `graph` | `0.02273` | log_40bins |
| 30 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.02100` | tag_length |
| 31 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.02025` | base_metric |
| 32 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 33 | `graph_hop.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 34 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01953` | tag_length |
| 35 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01875` | tag_length |
| 36 | `ORDERING_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.01859` | tag_length |
| 37 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.01766` | tag_length |
| 38 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01692` | base_metric |
| 39 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01650` | tag_length |
| 40 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01643` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
