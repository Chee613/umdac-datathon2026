# Local Scorer Report: `abl_time`

- **Target:** `C:/Users/Chee/AppData/Local/Temp/claude/54d471a26ce2280b/4d7005b7-aebd-4811-b4a9-be0b4937e12b/scratchpad/ablate/sub/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.73 / 100** (composite distance `0.01266`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.02149` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01081` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00068` (max `0.0151`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02206` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00031` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,065 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 413,009 |
| `BIC8_PATH` | `0.73547` | `0.00878` | 617,247 | 616,712 |
| `BENEFICIARY_BIC8` | `0.05352` | `0.00911` | 6,716 | 6,731 |
| `ORDERING_BIC8` | `0.05175` | `0.00844` | 6,958 | 6,945 |
| `CURRENCY_CODE` | `0.00943` | `0.00943` | 155 | 153 |
| `CURRENCY_CONVERSION_COUNT` | `0.00325` | `0.00325` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00271` | `0.00271` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00032` | `0.00032` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00015` | `0.00015` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00008` | `0.00008` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00004` | `0.00004` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,440 | 348,975 | 349,944 | 49/50 | `0.0282` | `0.0308` | `0.0366` | `0.0250` | `0.0054` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,480 | 563,707 | 565,120 | 50/50 | `0.0298` | `0.0310` | `0.0275` | `0.0260` | `0.0044` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6305` | `0.0151` |
| 2 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0880` | `0.0151` |
| 3 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2236` | `0.0100` |
| 4 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0871` | `0.0090` |
| 5 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0193` | `0.0074` |
| 6 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3505` | `0.0073` |
| 7 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3403` | `0.0068` |
| 8 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5758` | `0.5693` | `0.0065` |
| 9 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3555` | `0.3618` | `0.0063` |
| 10 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.3301` | `0.0063` |
| 11 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3507` | `0.0061` |
| 12 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6235` | `0.0059` |
| 13 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0801` | `0.0850` | `0.0049` |
| 14 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0767` | `0.0816` | `0.0049` |
| 15 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5625` | `0.0046` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0880` | `0.0151` |
| 2 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0871` | `0.0090` |
| 3 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1911` | `0.0077` |
| 4 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1904` | `0.0073` |
| 5 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6235` | `0.0059` |
| 6 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5625` | `0.0046` |
| 7 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0592` | `0.0044` |
| 8 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5388` | `0.0040` |
| 9 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1194` | `0.0036` |
| 10 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.8906` | `0.0036` |
| 11 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0441` | `0.0031` |
| 12 | `CURRENCY_CODE` | `O_CC` | `0.8067` | `0.8098` | `0.0030` |
| 13 | `END_SWAP` | `B_CC` | `0.0034` | `0.0005` | `0.0029` |
| 14 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1354` | `0.0029` |
| 15 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1197` | `0.0026` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,065 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=413,009 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73547` | distinct ref=617,247 gen=616,712 |
| 4 | `EPOCH_SECONDS` | `numeric` | `0.19757` | quantile_100bins |
| 5 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05615` | base_metric |
| 6 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05352` | distinct ref=6,716 gen=6,731 |
| 7 | `ORDERING_BIC8` | `ref_categorical` | `0.05175` | distinct ref=6,958 gen=6,945 |
| 8 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.03975` | base_metric |
| 9 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.03752` | base_metric |
| 10 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03713` | base_metric |
| 11 | `graph_endpoint.out_w` | `graph` | `0.03665` | log_40bins |
| 12 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03488` | tag_length |
| 13 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.03302` | base_metric |
| 14 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03202` | tag_length |
| 15 | `graph_hop.in_unw` | `graph` | `0.03095` | log_40bins |
| 16 | `graph_endpoint.in_unw` | `graph` | `0.03082` | log_40bins |
| 17 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.03010` | base_metric |
| 18 | `graph_hop.out_unw` | `graph` | `0.02983` | log_40bins |
| 19 | `graph_endpoint.out_unw` | `graph` | `0.02820` | log_40bins |
| 20 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.02809` | tag_length |
| 21 | `graph_hop.out_w` | `graph` | `0.02747` | log_40bins |
| 22 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02676` | base_metric |
| 23 | `graph_hop.in_w` | `graph` | `0.02605` | log_40bins |
| 24 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02545` | base_metric |
| 25 | `graph_endpoint.in_w` | `graph` | `0.02498` | log_40bins |
| 26 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02293` | tag_length |
| 27 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02230` | tag_length |
| 28 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.02031` | tag_length |
| 29 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 30 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.01928` | base_metric |
| 31 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01920` | tag_length |
| 32 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.01776` | base_metric |
| 33 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01760` | tag_length |
| 34 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01746` | tag_length |
| 35 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01683` | tag_length |
| 36 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.01640` | base_metric |
| 37 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.01624` | base_metric |
| 38 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.01590` | base_metric |
| 39 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01590` | base_metric |
| 40 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01583` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
