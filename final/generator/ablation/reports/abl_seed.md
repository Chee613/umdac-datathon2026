# Local Scorer Report: `abl_seed`

- **Target:** `C:/Users/Chee/AppData/Local/Temp/claude/54d471a26ce2280b/4d7005b7-aebd-4811-b4a9-be0b4937e12b/scratchpad/ablate/sub/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.11 / 100** (composite distance `0.00889`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00966` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01088` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00075` (max `0.0217`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02030` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00046` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,064 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 412,894 |
| `BIC8_PATH` | `0.73537` | `0.00800` | 617,247 | 616,698 |
| `BENEFICIARY_BIC8` | `0.05345` | `0.00897` | 6,716 | 6,718 |
| `ORDERING_BIC8` | `0.05225` | `0.00876` | 6,958 | 6,986 |
| `CURRENCY_CODE` | `0.00906` | `0.00906` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00294` | `0.00294` | 14 | 14 |
| `PARTICIPANT_COUNT` | `0.00227` | `0.00227` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `CONTINUITY_QFLAG` | `0.00084` | `0.00084` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00040` | `0.00040` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00026` | `0.00026` | 2 | 2 |
| `ORDERING_TYPE` | `0.00011` | `0.00011` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,465 | 348,975 | 349,830 | 49/50 | `0.0234` | `0.0284` | `0.0372` | `0.0237` | `0.0041` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,513 | 563,707 | 564,032 | 50/50 | `0.0262` | `0.0259` | `0.0249` | `0.0256` | `0.0041` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0814` | `0.0217` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6294` | `0.0140` |
| 3 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2250` | `0.0115` |
| 4 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0869` | `0.0092` |
| 5 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0191` | `0.0075` |
| 6 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3505` | `0.0072` |
| 7 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6242` | `0.0066` |
| 8 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3400` | `0.0065` |
| 9 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3555` | `0.3618` | `0.0063` |
| 10 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3503` | `0.0056` |
| 11 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.3291` | `0.0053` |
| 12 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5627` | `0.0048` |
| 13 | `ORDERING_DETAILS` | `ORDERING_ACCOUNT` | `0.1109` | `0.1157` | `0.0047` |
| 14 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0590` | `0.0046` |
| 15 | `ANOMALY_TYPE` | `BENEFICIARY_TOKENS` | `0.0161` | `0.0116` | `0.0045` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0814` | `0.0217` |
| 2 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1969` | `0.0135` |
| 3 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1963` | `0.0133` |
| 4 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1102` | `0.0128` |
| 5 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1112` | `0.0110` |
| 6 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0869` | `0.0092` |
| 7 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6242` | `0.0066` |
| 8 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1378` | `0.0054` |
| 9 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5627` | `0.0048` |
| 10 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0456` | `0.0047` |
| 11 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0590` | `0.0046` |
| 12 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0190` | `0.0145` | `0.0045` |
| 13 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1185` | `0.0042` |
| 14 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5389` | `0.0041` |
| 15 | `CURRENCY_CODE` | `O_CC` | `0.8067` | `0.8108` | `0.0040` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,064 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=412,894 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73537` | distinct ref=617,247 gen=616,698 |
| 4 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05418` | base_metric |
| 5 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05345` | distinct ref=6,716 gen=6,718 |
| 6 | `ORDERING_BIC8` | `ref_categorical` | `0.05225` | distinct ref=6,958 gen=6,986 |
| 7 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03982` | base_metric |
| 8 | `graph_endpoint.out_w` | `graph` | `0.03720` | log_40bins |
| 9 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03462` | tag_length |
| 10 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.03275` | base_metric |
| 11 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.03269` | base_metric |
| 12 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.03235` | base_metric |
| 13 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.03184` | base_metric |
| 14 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.02950` | tag_length |
| 15 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.02891` | tag_length |
| 16 | `graph_endpoint.in_unw` | `graph` | `0.02838` | log_40bins |
| 17 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02773` | base_metric |
| 18 | `graph_hop.out_unw` | `graph` | `0.02624` | log_40bins |
| 19 | `graph_hop.in_unw` | `graph` | `0.02586` | log_40bins |
| 20 | `graph_hop.in_w` | `graph` | `0.02558` | log_40bins |
| 21 | `graph_hop.out_w` | `graph` | `0.02492` | log_40bins |
| 22 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02426` | base_metric |
| 23 | `graph_endpoint.in_w` | `graph` | `0.02375` | log_40bins |
| 24 | `graph_endpoint.out_unw` | `graph` | `0.02343` | log_40bins |
| 25 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02336` | tag_length |
| 26 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02136` | tag_length |
| 27 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 28 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01927` | tag_length |
| 29 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.01896` | base_metric |
| 30 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01875` | tag_length |
| 31 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01837` | tag_length |
| 32 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01821` | tag_length |
| 33 | `ORDERING_TOKENS.tag_count[line_break]` | `tokens_tag_count` | `0.01780` | per_row_count |
| 34 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.01760` | base_metric |
| 35 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.01712` | base_metric |
| 36 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01703` | tag_length |
| 37 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.01699` | base_metric |
| 38 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01628` | base_metric |
| 39 | `BENEFICIARY_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.01602` | tag_length |
| 40 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.01573` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
