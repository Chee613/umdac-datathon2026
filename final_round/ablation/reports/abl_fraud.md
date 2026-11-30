# Local Scorer Report: `abl_fraud`

- **Target:** `C:/Users/Chee/AppData/Local/Temp/claude/54d471a26ce2280b/4d7005b7-aebd-4811-b4a9-be0b4937e12b/scratchpad/ablate/sub/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.02 / 100** (composite distance `0.00979`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01061` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01071` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00205` (max `0.1031`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02205` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00242` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,100 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 413,147 |
| `BIC8_PATH` | `0.73541` | `0.00876` | 617,247 | 616,619 |
| `BENEFICIARY_BIC8` | `0.05349` | `0.00908` | 6,716 | 6,731 |
| `ORDERING_BIC8` | `0.05175` | `0.00845` | 6,958 | 6,945 |
| `ANOMALY_TYPE` | `0.01890` | `0.01890` | 7 | 1 |
| `CURRENCY_CODE` | `0.00923` | `0.00923` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00324` | `0.00324` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00271` | `0.00271` | 15 | 15 |
| `ORDERING_TYPE` | `0.00032` | `0.00032` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00015` | `0.00015` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00007` | `0.00007` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00004` | `0.00004` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,440 | 348,975 | 349,755 | 49/50 | `0.0278` | `0.0309` | `0.0362` | `0.0246` | `0.0053` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,480 | 563,707 | 565,002 | 50/50 | `0.0301` | `0.0315` | `0.0274` | `0.0263` | `0.0045` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0000` | `0.1031` |
| 2 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0000` | `0.0961` |
| 3 | `ANOMALY_TYPE` | `BENEFICIARY_BIC8` | `0.0734` | `0.0000` | `0.0734` |
| 4 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0715` | `0.0000` | `0.0715` |
| 5 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0000` | `0.0636` |
| 6 | `ANOMALY_TYPE` | `ORDERING_ACCOUNT` | `0.0259` | `0.0000` | `0.0259` |
| 7 | `ANOMALY_TYPE` | `ORDERING_TOKENS` | `0.0203` | `0.0000` | `0.0203` |
| 8 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0190` | `0.0000` | `0.0190` |
| 9 | `ANOMALY_TYPE` | `BENEFICIARY_ACCOUNT` | `0.0171` | `0.0000` | `0.0171` |
| 10 | `ANOMALY_TYPE` | `BENEFICIARY_TOKENS` | `0.0161` | `0.0000` | `0.0161` |
| 11 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6305` | `0.0151` |
| 12 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0131` | `0.0000` | `0.0131` |
| 13 | `ANOMALY_TYPE` | `BENEFICIARY_DETAILS` | `0.0111` | `0.0000` | `0.0111` |
| 14 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2236` | `0.0100` |
| 15 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3517` | `0.0085` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.0000` | `0.1834` |
| 2 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.0000` | `0.1830` |
| 3 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.0000` | `0.1231` |
| 4 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.0000` | `0.1222` |
| 5 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0000` | `0.1031` |
| 6 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0000` | `0.0961` |
| 7 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0000` | `0.0636` |
| 8 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0190` | `0.0000` | `0.0190` |
| 9 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0114` | `0.0000` | `0.0114` |
| 10 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6235` | `0.0059` |
| 11 | `ANOMALY_TYPE` | `CURRENCY_CONVERSION_COUNT` | `0.0059` | `0.0000` | `0.0059` |
| 12 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1374` | `0.0049` |
| 13 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5625` | `0.0045` |
| 14 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0454` | `0.0044` |
| 15 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1187` | `0.0044` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,100 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=413,147 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73541` | distinct ref=617,247 gen=616,619 |
| 4 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05418` | base_metric |
| 5 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05349` | distinct ref=6,716 gen=6,731 |
| 6 | `ORDERING_BIC8` | `ref_categorical` | `0.05175` | distinct ref=6,958 gen=6,945 |
| 7 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03827` | base_metric |
| 8 | `graph_endpoint.out_w` | `graph` | `0.03624` | log_40bins |
| 9 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03623` | tag_length |
| 10 | `graph_hop.in_unw` | `graph` | `0.03149` | log_40bins |
| 11 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03145` | tag_length |
| 12 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.03116` | tag_length |
| 13 | `graph_endpoint.in_unw` | `graph` | `0.03087` | log_40bins |
| 14 | `graph_hop.out_unw` | `graph` | `0.03007` | log_40bins |
| 15 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.02999` | base_metric |
| 16 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.02986` | base_metric |
| 17 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.02912` | base_metric |
| 18 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02806` | base_metric |
| 19 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.02796` | base_metric |
| 20 | `graph_endpoint.out_unw` | `graph` | `0.02779` | log_40bins |
| 21 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02762` | tag_length |
| 22 | `graph_hop.out_w` | `graph` | `0.02743` | log_40bins |
| 23 | `graph_hop.in_w` | `graph` | `0.02628` | log_40bins |
| 24 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02531` | base_metric |
| 25 | `graph_endpoint.in_w` | `graph` | `0.02463` | log_40bins |
| 26 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02198` | tag_length |
| 27 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.02099` | tag_length |
| 28 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.02026` | tag_length |
| 29 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 30 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01960` | tag_length |
| 31 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.01916` | base_metric |
| 32 | `ANOMALY_TYPE` | `ref_categorical` | `0.01890` | distinct ref=7 gen=1 |
| 33 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01771` | base_metric |
| 34 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01728` | tag_length |
| 35 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.01710` | base_metric |
| 36 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.01641` | base_metric |
| 37 | `ORDERING_TOKENS.tag_count[line_break]` | `tokens_tag_count` | `0.01624` | per_row_count |
| 38 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01566` | tag_length |
| 39 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.01565` | base_metric |
| 40 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.01560` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
