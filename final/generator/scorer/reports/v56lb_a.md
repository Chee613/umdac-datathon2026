# Local Scorer Report: `v56lb_a`

- **Target:** `../experiments/out/v56_lb.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.32 / 100** (composite distance `0.00676`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00917` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.00223` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00055` (max `0.0072`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02193` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00024` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `0.99382` | `0.22121` | 414,097 | 412,183 |
| `ORDERING_ACCOUNT` | `0.98964` | `0.26091` | 149,971 | 149,342 |
| `BIC8_PATH` | `0.73473` | `0.00817` | 615,256 | 616,699 |
| `BENEFICIARY_BIC8` | `0.05210` | `0.00831` | 6,755 | 6,727 |
| `ORDERING_BIC8` | `0.05209` | `0.00763` | 6,924 | 6,952 |
| `CURRENCY_CODE` | `0.00672` | `0.00672` | 153 | 153 |
| `PARTICIPANT_COUNT` | `0.00298` | `0.00298` | 15 | 15 |
| `CURRENCY_CONVERSION_COUNT` | `0.00260` | `0.00260` | 14 | 15 |
| `CONTINUITY_QFLAG` | `0.00147` | `0.00147` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00142` | `0.00142` | 3 | 3 |
| `ANOMALY_TYPE` | `0.00072` | `0.00072` | 7 | 7 |
| `ORDERING_TYPE` | `0.00057` | `0.00057` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00048` | `0.00048` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,456 | 7,445 | 348,077 | 348,397 | 49/50 | `0.0292` | `0.0257` | `0.0291` | `0.0255` | `0.0039` |
| `hop` (top-50 edges: 45/50) | 7,506 | 7,483 | 563,400 | 565,001 | 49/50 | `0.0307` | `0.0197` | `0.0305` | `0.0256` | `0.0032` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0762` | `0.0834` | `0.0072` |
| 2 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0223` | `0.0069` |
| 3 | `BIC8_PATH` | `ORDERING_ACCOUNT` | `0.0753` | `0.0819` | `0.0066` |
| 4 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0210` | `0.0056` |
| 5 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5685` | `0.5739` | `0.0054` |
| 6 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3451` | `0.3397` | `0.0054` |
| 7 | `ORDERING_TYPE` | `ORDERING_TOKENS` | `0.0277` | `0.0227` | `0.0050` |
| 8 | `ORDERING_ACCOUNT` | `CURRENCY_CODE` | `0.2450` | `0.2500` | `0.0050` |
| 9 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3339` | `0.3291` | `0.0048` |
| 10 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2144` | `0.2188` | `0.0044` |
| 11 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3229` | `0.3270` | `0.0041` |
| 12 | `ANOMALY_TYPE` | `BIC8_PATH` | `0.0079` | `0.0119` | `0.0041` |
| 13 | `ORDERING_TYPE` | `ORDERING_ACCOUNT` | `0.0884` | `0.0920` | `0.0036` |
| 14 | `CURRENCY_CODE` | `ORDERING_ACCOUNT` | `0.0936` | `0.0972` | `0.0035` |
| 15 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3427` | `0.3462` | `0.0035` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0223` | `0.0069` |
| 2 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.1391` | `0.0068` |
| 3 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.1204` | `0.0063` |
| 4 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0454` | `0.0043` |
| 5 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.1894` | `0.0040` |
| 6 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.1894` | `0.0034` |
| 7 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0568` | `0.0592` | `0.0024` |
| 8 | `O_IS_IBAN` | `H1_CC` | `0.8333` | `0.8310` | `0.0023` |
| 9 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5585` | `0.5563` | `0.0022` |
| 10 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0107` | `0.0022` |
| 11 | `CURRENCY_CONVERSION_COUNT` | `TRANSACTION_TYPE_CODE` | `0.3665` | `0.3645` | `0.0021` |
| 12 | `PARTICIPANT_COUNT` | `TOTAL_DURATION` | `0.0503` | `0.0521` | `0.0018` |
| 13 | `ANOMALY_TYPE` | `B_IS_IBAN` | `0.0028` | `0.0012` | `0.0016` |
| 14 | `TRANSACTION_TYPE_CODE` | `TOTAL_DURATION` | `0.0510` | `0.0526` | `0.0016` |
| 15 | `PARTICIPANT_COUNT` | `TRANSACTION_TYPE_CODE` | `0.6332` | `0.6318` | `0.0014` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99382` | distinct ref=414,097 gen=412,183 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.98964` | distinct ref=149,971 gen=149,342 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73473` | distinct ref=615,256 gen=616,699 |
| 4 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05210` | distinct ref=6,755 gen=6,727 |
| 5 | `ORDERING_BIC8` | `ref_categorical` | `0.05209` | distinct ref=6,924 gen=6,952 |
| 6 | `graph_hop.out_unw` | `graph` | `0.03069` | log_40bins |
| 7 | `graph_hop.out_w` | `graph` | `0.03048` | log_40bins |
| 8 | `graph_endpoint.out_unw` | `graph` | `0.02919` | log_40bins |
| 9 | `graph_endpoint.out_w` | `graph` | `0.02914` | log_40bins |
| 10 | `graph_endpoint.in_unw` | `graph` | `0.02569` | log_40bins |
| 11 | `graph_hop.in_w` | `graph` | `0.02563` | log_40bins |
| 12 | `graph_endpoint.in_w` | `graph` | `0.02552` | log_40bins |
| 13 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 14 | `graph_hop.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 15 | `graph_hop.in_unw` | `graph` | `0.01972` | log_40bins |
| 16 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.00987` | tag_length |
| 17 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.00974` | tag_length |
| 18 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.00946` | tag_length |
| 19 | `ORDERING_ACCOUNT.tx_per_acct` | `account_struct` | `0.00919` | distinct ref=149,971 gen=149,342 |
| 20 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.00793` | tag_length |
| 21 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.00771` | tag_length |
| 22 | `USD_AMOUNT` | `numeric` | `0.00739` | log10_100bins |
| 23 | `BENEFICIARY_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.00724` | tag_length |
| 24 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.00699` | tag_length |
| 25 | `BENEFICIARY_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `0.00688` | tag_length |
| 26 | `CURRENCY_CODE` | `ref_categorical` | `0.00672` | distinct ref=153 gen=153 |
| 27 | `BENEFICIARY_ACCOUNT.tx_per_acct` | `account_struct` | `0.00631` | distinct ref=414,097 gen=412,183 |
| 28 | `TOTAL_DURATION` | `numeric` | `0.00621` | log10_100bins |
| 29 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.00611` | tag_length |
| 30 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.00566` | tag_length |
| 31 | `EPOCH_SECONDS` | `numeric` | `0.00552` | quantile_100bins |
| 32 | `ORDERING_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `0.00521` | tag_length |
| 33 | `ORDERING_TOKENS.tag_len[other_word]` | `tokens_tag_len` | `0.00471` | tag_length |
| 34 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.00423` | tag_length |
| 35 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.00417` | base_metric |
| 36 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.00410` | tag_length |
| 37 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.00394` | tag_length |
| 38 | `graph_endpoint.edge_w` | `graph` | `0.00391` | log_40bins |
| 39 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.00390` | tag_length |
| 40 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.00388` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
