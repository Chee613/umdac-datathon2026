# Local Scorer Report: `abl_route_graph`

- **Target:** `C:/Users/Chee/AppData/Local/Temp/claude/54d471a26ce2280b/4d7005b7-aebd-4811-b4a9-be0b4937e12b/scratchpad/ablate/sub/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.16 / 100** (composite distance `0.01840`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01535` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01095` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00362` (max `0.1363`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.06649` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00178` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,109 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 413,129 |
| `BIC8_PATH` | `0.88940` | `0.12806` | 617,247 | 794,588 |
| `TRANSACTION_TYPE_CODE` | `0.05783` | `0.05783` | 3 | 3 |
| `BENEFICIARY_BIC8` | `0.05373` | `0.00918` | 6,716 | 6,723 |
| `ORDERING_BIC8` | `0.05219` | `0.00891` | 6,958 | 6,955 |
| `CURRENCY_CONVERSION_COUNT` | `0.01828` | `0.01828` | 14 | 14 |
| `CURRENCY_CODE` | `0.00948` | `0.00948` | 155 | 153 |
| `PARTICIPANT_COUNT` | `0.00262` | `0.00262` | 15 | 16 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `CONTINUITY_QFLAG` | `0.00052` | `0.00052` | 2 | 2 |
| `ORDERING_TYPE` | `0.00044` | `0.00044` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00017` | `0.00017` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,438 | 348,975 | 588,837 | 50/50 | `0.1781` | `0.1286` | `0.0383` | `0.0243` | `0.1332` |
| `hop` (top-50 edges: 30/50) | 7,505 | 7,482 | 563,707 | 687,743 | 49/50 | `0.0897` | `0.0727` | `0.0295` | `0.0349` | `0.0484` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BIC8_PATH` | `ORDERING_BIC8` | `0.2827` | `0.4190` | `0.1363` |
| 2 | `BIC8_PATH` | `CURRENCY_CODE` | `0.2929` | `0.1853` | `0.1076` |
| 3 | `BIC8_PATH` | `ORDERING_ACCOUNT` | `0.0778` | `0.1567` | `0.0789` |
| 4 | `TRANSACTION_TYPE_CODE` | `PARTICIPANT_COUNT` | `0.8353` | `0.8977` | `0.0623` |
| 5 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.6028` | `0.0449` |
| 6 | `ORDERING_BIC8` | `BENEFICIARY_BIC8` | `0.0487` | `0.0071` | `0.0416` |
| 7 | `ORDERING_ACCOUNT` | `BENEFICIARY_BIC8` | `0.0591` | `0.0204` | `0.0387` |
| 8 | `BENEFICIARY_BIC8` | `ORDERING_BIC8` | `0.0448` | `0.0066` | `0.0382` |
| 9 | `CURRENCY_CODE` | `BENEFICIARY_BIC8` | `0.0390` | `0.0060` | `0.0330` |
| 10 | `CURRENCY_CODE` | `BIC8_PATH` | `0.0353` | `0.0074` | `0.0279` |
| 11 | `BENEFICIARY_BIC8` | `CURRENCY_CODE` | `0.0326` | `0.0050` | `0.0275` |
| 12 | `BENEFICIARY_ACCOUNT` | `ORDERING_BIC8` | `0.0538` | `0.0265` | `0.0273` |
| 13 | `BENEFICIARY_BIC8` | `BIC8_PATH` | `0.0389` | `0.0133` | `0.0256` |
| 14 | `BENEFICIARY_ACCOUNT` | `CURRENCY_CODE` | `0.0359` | `0.0141` | `0.0219` |
| 15 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0829` | `0.0202` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `TRANSACTION_TYPE_CODE` | `PARTICIPANT_COUNT` | `0.8353` | `0.8977` | `0.0623` |
| 2 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.6028` | `0.0449` |
| 3 | `HLAST_CC` | `H1_CC` | `0.0393` | `0.0046` | `0.0347` |
| 4 | `H1_CC` | `HLAST_CC` | `0.0375` | `0.0044` | `0.0331` |
| 5 | `B_CC` | `H1_CC` | `0.0364` | `0.0046` | `0.0319` |
| 6 | `HLAST_CC` | `O_CC` | `0.0363` | `0.0046` | `0.0318` |
| 7 | `H1_CC` | `B_CC` | `0.0347` | `0.0044` | `0.0303` |
| 8 | `O_CC` | `HLAST_CC` | `0.0346` | `0.0043` | `0.0303` |
| 9 | `B_CC` | `O_CC` | `0.0337` | `0.0045` | `0.0292` |
| 10 | `CURRENCY_CODE` | `HLAST_CC` | `0.0347` | `0.0060` | `0.0287` |
| 11 | `O_CC` | `B_CC` | `0.0321` | `0.0043` | `0.0278` |
| 12 | `CURRENCY_CODE` | `B_CC` | `0.0322` | `0.0059` | `0.0263` |
| 13 | `HLAST_CC` | `CURRENCY_CODE` | `0.0270` | `0.0047` | `0.0223` |
| 14 | `B_CC` | `CURRENCY_CODE` | `0.0250` | `0.0045` | `0.0204` |
| 15 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0829` | `0.0202` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,109 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=413,129 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.88940` | distinct ref=617,247 gen=794,588 |
| 4 | `graph_endpoint.out_unw` | `graph` | `0.17815` | log_40bins |
| 5 | `graph_endpoint.edge_w` | `graph` | `0.13316` | log_40bins |
| 6 | `graph_endpoint.in_unw` | `graph` | `0.12861` | log_40bins |
| 7 | `graph_hop.out_unw` | `graph` | `0.08974` | log_40bins |
| 8 | `graph_hop.in_unw` | `graph` | `0.07266` | log_40bins |
| 9 | `TRANSACTION_TYPE_CODE` | `ref_categorical` | `0.05783` | distinct ref=3 gen=3 |
| 10 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05373` | distinct ref=6,716 gen=6,723 |
| 11 | `ORDERING_BIC8` | `ref_categorical` | `0.05219` | distinct ref=6,958 gen=6,955 |
| 12 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05168` | base_metric |
| 13 | `graph_hop.edge_w` | `graph` | `0.04843` | log_40bins |
| 14 | `graph_endpoint.out_w` | `graph` | `0.03834` | log_40bins |
| 15 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03698` | base_metric |
| 16 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.03532` | base_metric |
| 17 | `graph_hop.in_w` | `graph` | `0.03493` | log_40bins |
| 18 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03387` | tag_length |
| 19 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.03375` | base_metric |
| 20 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.03204` | tag_length |
| 21 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.03176` | tag_length |
| 22 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.03104` | base_metric |
| 23 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.03033` | base_metric |
| 24 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03028` | tag_length |
| 25 | `graph_hop.out_w` | `graph` | `0.02950` | log_40bins |
| 26 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02681` | base_metric |
| 27 | `TOTAL_DURATION` | `numeric` | `0.02548` | log10_100bins |
| 28 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02517` | base_metric |
| 29 | `graph_endpoint.in_w` | `graph` | `0.02430` | log_40bins |
| 30 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02120` | tag_length |
| 31 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.02024` | tag_length |
| 32 | `graph_hop.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 33 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01990` | tag_length |
| 34 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.01950` | base_metric |
| 35 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.01865` | base_metric |
| 36 | `ORDERING_TOKENS.tag_count[line_break]` | `tokens_tag_count` | `0.01837` | per_row_count |
| 37 | `CURRENCY_CONVERSION_COUNT` | `ref_categorical` | `0.01828` | distinct ref=14 gen=14 |
| 38 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01768` | tag_length |
| 39 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01751` | base_metric |
| 40 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.01748` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
