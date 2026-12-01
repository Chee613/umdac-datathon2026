# Local Scorer Report: `abl_amount`

- **Target:** `C:/Users/Chee/AppData/Local/Temp/claude/54d471a26ce2280b/4d7005b7-aebd-4811-b4a9-be0b4937e12b/scratchpad/ablate/sub/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.06 / 100** (composite distance `0.00937`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00947` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01084` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00170` (max `0.1087`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02202` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00129` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,061 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 413,019 |
| `BIC8_PATH` | `0.73548` | `0.00878` | 617,247 | 616,719 |
| `BENEFICIARY_BIC8` | `0.05352` | `0.00910` | 6,716 | 6,731 |
| `ORDERING_BIC8` | `0.05175` | `0.00845` | 6,958 | 6,945 |
| `CURRENCY_CODE` | `0.00922` | `0.00922` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00324` | `0.00324` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00271` | `0.00271` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00033` | `0.00033` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00015` | `0.00015` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00007` | `0.00007` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00002` | `0.00002` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,440 | 348,975 | 349,933 | 49/50 | `0.0285` | `0.0293` | `0.0359` | `0.0251` | `0.0053` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,480 | 563,707 | 565,117 | 50/50 | `0.0298` | `0.0320` | `0.0273` | `0.0265` | `0.0045` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BENEFICIARY_TYPE` | `USD_AMOUNT` | `0.1087` | `0.0000` | `0.1087` |
| 2 | `ORDERING_TYPE` | `USD_AMOUNT` | `0.0939` | `0.0000` | `0.0938` |
| 3 | `USD_AMOUNT` | `BENEFICIARY_TYPE` | `0.0309` | `0.0000` | `0.0309` |
| 4 | `USD_AMOUNT` | `ORDERING_TYPE` | `0.0230` | `0.0000` | `0.0230` |
| 5 | `USD_AMOUNT` | `CURRENCY_CODE` | `0.0222` | `0.0008` | `0.0214` |
| 6 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0835` | `0.0196` |
| 7 | `USD_AMOUNT` | `ORDERING_BIC8` | `0.0181` | `0.0008` | `0.0173` |
| 8 | `ORDERING_ACCOUNT` | `USD_AMOUNT` | `0.0186` | `0.0013` | `0.0173` |
| 9 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6319` | `0.0165` |
| 10 | `CURRENCY_CODE` | `USD_AMOUNT` | `0.0169` | `0.0006` | `0.0162` |
| 11 | `ORDERING_BIC8` | `USD_AMOUNT` | `0.0125` | `0.0006` | `0.0120` |
| 12 | `BIC8_PATH` | `USD_AMOUNT` | `0.0156` | `0.0041` | `0.0115` |
| 13 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2241` | `0.0105` |
| 14 | `USD_AMOUNT` | `ORDERING_ACCOUNT` | `0.0093` | `0.0007` | `0.0087` |
| 15 | `BENEFICIARY_ACCOUNT` | `USD_AMOUNT` | `0.0099` | `0.0018` | `0.0081` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BENEFICIARY_TYPE` | `USD_AMOUNT` | `0.1087` | `0.0000` | `0.1087` |
| 2 | `ORDERING_TYPE` | `USD_AMOUNT` | `0.0939` | `0.0000` | `0.0938` |
| 3 | `USD_AMOUNT` | `O_CC` | `0.0334` | `0.0010` | `0.0324` |
| 4 | `USD_AMOUNT` | `BENEFICIARY_TYPE` | `0.0309` | `0.0000` | `0.0309` |
| 5 | `USD_AMOUNT` | `H1_CC` | `0.0301` | `0.0010` | `0.0291` |
| 6 | `USD_AMOUNT` | `ORDERING_TYPE` | `0.0230` | `0.0000` | `0.0230` |
| 7 | `USD_AMOUNT` | `CURRENCY_CODE` | `0.0222` | `0.0008` | `0.0214` |
| 8 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0835` | `0.0196` |
| 9 | `O_CC` | `USD_AMOUNT` | `0.0188` | `0.0005` | `0.0182` |
| 10 | `H1_CC` | `USD_AMOUNT` | `0.0169` | `0.0006` | `0.0164` |
| 11 | `CURRENCY_CODE` | `USD_AMOUNT` | `0.0169` | `0.0006` | `0.0162` |
| 12 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1142` | `0.0088` |
| 13 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1145` | `0.0078` |
| 14 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6235` | `0.0059` |
| 15 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1379` | `0.0054` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,061 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=413,019 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73548` | distinct ref=617,247 gen=616,719 |
| 4 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05407` | base_metric |
| 5 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05352` | distinct ref=6,716 gen=6,731 |
| 6 | `ORDERING_BIC8` | `ref_categorical` | `0.05175` | distinct ref=6,958 gen=6,945 |
| 7 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03885` | base_metric |
| 8 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.03606` | base_metric |
| 9 | `graph_endpoint.out_w` | `graph` | `0.03588` | log_40bins |
| 10 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.03376` | base_metric |
| 11 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.03351` | base_metric |
| 12 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03281` | tag_length |
| 13 | `graph_hop.in_unw` | `graph` | `0.03202` | log_40bins |
| 14 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03191` | tag_length |
| 15 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.03122` | tag_length |
| 16 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.03099` | base_metric |
| 17 | `graph_hop.out_unw` | `graph` | `0.02984` | log_40bins |
| 18 | `graph_endpoint.in_unw` | `graph` | `0.02932` | log_40bins |
| 19 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02854` | tag_length |
| 20 | `graph_endpoint.out_unw` | `graph` | `0.02848` | log_40bins |
| 21 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02816` | base_metric |
| 22 | `graph_hop.out_w` | `graph` | `0.02734` | log_40bins |
| 23 | `graph_hop.in_w` | `graph` | `0.02646` | log_40bins |
| 24 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02533` | base_metric |
| 25 | `graph_endpoint.in_w` | `graph` | `0.02514` | log_40bins |
| 26 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02148` | tag_length |
| 27 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 28 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.01973` | base_metric |
| 29 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01962` | tag_length |
| 30 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.01872` | base_metric |
| 31 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01860` | tag_length |
| 32 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.01836` | base_metric |
| 33 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01730` | base_metric |
| 34 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.01726` | base_metric |
| 35 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01719` | tag_length |
| 36 | `ORDERING_TOKENS.tag_count[line_break]` | `tokens_tag_count` | `0.01666` | per_row_count |
| 37 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.01617` | base_metric |
| 38 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01584` | tag_length |
| 39 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.01579` | base_metric |
| 40 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.01571` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
