# Local Scorer Report: `chk_v37_linux_b`

- **Target:** `C:\Users\Chee\AppData\Local\Temp\claude\54d471a26ce2280b\4d7005b7-aebd-4811-b4a9-be0b4937e12b\scratchpad\wsltest\linux_output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.31 / 100** (composite distance `0.00693`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00942` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.00337` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00065` (max `0.0116`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02046` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00044` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `0.99704` | `0.22289` | 414,431 | 413,356 |
| `ORDERING_ACCOUNT` | `0.98979` | `0.26156` | 150,591 | 149,066 |
| `BIC8_PATH` | `0.73524` | `0.00908` | 616,097 | 616,736 |
| `BENEFICIARY_BIC8` | `0.05383` | `0.01010` | 6,724 | 6,752 |
| `ORDERING_BIC8` | `0.05221` | `0.00800` | 6,932 | 6,945 |
| `CURRENCY_CODE` | `0.00915` | `0.00915` | 153 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00257` | `0.00257` | 13 | 15 |
| `PARTICIPANT_COUNT` | `0.00196` | `0.00196` | 14 | 15 |
| `ANOMALY_TYPE` | `0.00062` | `0.00062` | 7 | 7 |
| `BENEFICIARY_TYPE` | `0.00042` | `0.00042` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00034` | `0.00034` | 3 | 3 |
| `CONTINUITY_QFLAG` | `0.00009` | `0.00009` | 2 | 2 |
| `ORDERING_TYPE` | `0.00006` | `0.00006` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,439 | 7,443 | 348,390 | 351,460 | 50/50 | `0.0321` | `0.0322` | `0.0250` | `0.0338` | `0.0059` |
| `hop` (top-50 edges: 45/50) | 7,522 | 7,480 | 562,706 | 565,126 | 50/50 | `0.0335` | `0.0287` | `0.0295` | `0.0209` | `0.0040` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6179` | `0.6295` | `0.0116` |
| 2 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0966` | `0.0873` | `0.0093` |
| 3 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2140` | `0.2232` | `0.0092` |
| 4 | `BIC8_PATH` | `ORDERING_BIC8` | `0.3017` | `0.2928` | `0.0090` |
| 5 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0469` | `0.0558` | `0.0088` |
| 6 | `BIC8_PATH` | `BENEFICIARY_ACCOUNT` | `0.0792` | `0.0726` | `0.0066` |
| 7 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6175` | `0.6234` | `0.0059` |
| 8 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0264` | `0.0206` | `0.0059` |
| 9 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3416` | `0.3473` | `0.0057` |
| 10 | `BIC8_PATH` | `CURRENCY_CODE` | `0.2921` | `0.2969` | `0.0048` |
| 11 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3225` | `0.3272` | `0.0047` |
| 12 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0940` | `0.0893` | `0.0046` |
| 13 | `ORDERING_TOKENS` | `ORDERING_ACCOUNT` | `0.1129` | `0.1175` | `0.0045` |
| 14 | `ORDERING_BIC8` | `ORDERING_DETAILS` | `0.0871` | `0.0916` | `0.0045` |
| 15 | `ORDERING_BIC8` | `ORDERING_TOKENS` | `0.0941` | `0.0984` | `0.0044` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `B_CC` | `0.2024` | `0.1793` | `0.0230` |
| 2 | `ANOMALY_TYPE` | `HLAST_CC` | `0.2009` | `0.1799` | `0.0210` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0966` | `0.0873` | `0.0093` |
| 4 | `ANOMALY_TYPE` | `H1_CC` | `0.1105` | `0.1186` | `0.0081` |
| 5 | `ANOMALY_TYPE` | `O_CC` | `0.1118` | `0.1195` | `0.0077` |
| 6 | `O_TEXT_STYLE` | `O_CC` | `0.1324` | `0.1391` | `0.0067` |
| 7 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1203` | `0.0060` |
| 8 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6175` | `0.6234` | `0.0059` |
| 9 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0940` | `0.0893` | `0.0046` |
| 10 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0406` | `0.0451` | `0.0045` |
| 11 | `ANOMALY_TYPE` | `CURRENCY_CONVERSION_COUNT` | `0.0076` | `0.0034` | `0.0042` |
| 12 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5388` | `0.0040` |
| 13 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5584` | `0.5625` | `0.0040` |
| 14 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0212` | `0.0182` | `0.0030` |
| 15 | `B_CC` | `HLAST_CC` | `0.9018` | `0.8991` | `0.0027` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99704` | distinct ref=414,431 gen=413,356 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.98979` | distinct ref=150,591 gen=149,066 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73524` | distinct ref=616,097 gen=616,736 |
| 4 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05383` | distinct ref=6,724 gen=6,752 |
| 5 | `ORDERING_BIC8` | `ref_categorical` | `0.05221` | distinct ref=6,932 gen=6,945 |
| 6 | `graph_endpoint.in_w` | `graph` | `0.03378` | log_40bins |
| 7 | `graph_hop.out_unw` | `graph` | `0.03353` | log_40bins |
| 8 | `graph_endpoint.in_unw` | `graph` | `0.03216` | log_40bins |
| 9 | `graph_endpoint.out_unw` | `graph` | `0.03206` | log_40bins |
| 10 | `graph_hop.out_w` | `graph` | `0.02952` | log_40bins |
| 11 | `graph_hop.in_unw` | `graph` | `0.02870` | log_40bins |
| 12 | `graph_endpoint.out_w` | `graph` | `0.02497` | log_40bins |
| 13 | `graph_hop.in_w` | `graph` | `0.02089` | log_40bins |
| 14 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01662` | tag_length |
| 15 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01640` | tag_length |
| 16 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01509` | tag_length |
| 17 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01484` | tag_length |
| 18 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01442` | tag_length |
| 19 | `BENEFICIARY_ACCOUNT.tx_per_acct` | `account_struct` | `0.01416` | distinct ref=414,431 gen=413,356 |
| 20 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.01389` | tag_length |
| 21 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.01192` | tag_length |
| 22 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01174` | tag_length |
| 23 | `ORDERING_ACCOUNT.tx_per_acct` | `account_struct` | `0.01150` | distinct ref=150,591 gen=149,066 |
| 24 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01115` | tag_length |
| 25 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01011` | tag_length |
| 26 | `USD_AMOUNT` | `numeric` | `0.00996` | log10_100bins |
| 27 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.00982` | tag_length |
| 28 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.00936` | tag_length |
| 29 | `CURRENCY_CODE` | `ref_categorical` | `0.00915` | distinct ref=153 gen=154 |
| 30 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.00789` | tag_length |
| 31 | `BENEFICIARY_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `0.00786` | tag_length |
| 32 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.00684` | tag_length |
| 33 | `BENEFICIARY_TOKENS.tag_count[stop_word]` | `tokens_tag_count` | `0.00604` | per_row_count |
| 34 | `TOTAL_DURATION` | `numeric` | `0.00598` | log10_100bins |
| 35 | `EPOCH_SECONDS` | `numeric` | `0.00595` | quantile_100bins |
| 36 | `graph_endpoint.edge_w` | `graph` | `0.00593` | log_40bins |
| 37 | `BENEFICIARY_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.00529` | tag_length |
| 38 | `BENEFICIARY_DETAILS.tag_count` | `text_metric` | `0.00514` | base_metric |
| 39 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.00472` | tag_length |
| 40 | `ORDERING_TOKENS.tag_count[stop_word]` | `tokens_tag_count` | `0.00460` | per_row_count |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
