# Local Scorer Report: `ceiling_check_ordered`

- **Target:** `final_round/scorer/cache/ordered/orig_sample_b.parquet` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.31 / 100** (composite distance `0.00689`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00916` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.00249` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00031` (max `0.0098`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02285` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00020` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BIC8_PATH` | `0.73980` | `0.00901` | 615,256 | 616,097 |
| `BENEFICIARY_ACCOUNT` | `0.59667` | `0.00867` | 414,097 | 414,431 |
| `ORDERING_ACCOUNT` | `0.31191` | `0.00789` | 149,971 | 150,591 |
| `ORDERING_BIC8` | `0.05463` | `0.00822` | 6,924 | 6,932 |
| `BENEFICIARY_BIC8` | `0.05385` | `0.00890` | 6,755 | 6,724 |
| `CURRENCY_CODE` | `0.00710` | `0.00710` | 153 | 153 |
| `PARTICIPANT_COUNT` | `0.00230` | `0.00230` | 15 | 14 |
| `CURRENCY_CONVERSION_COUNT` | `0.00182` | `0.00182` | 14 | 13 |
| `CONTINUITY_QFLAG` | `0.00137` | `0.00137` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00129` | `0.00129` | 3 | 3 |
| `ANOMALY_TYPE` | `0.00059` | `0.00059` | 7 | 7 |
| `ORDERING_TYPE` | `0.00058` | `0.00058` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00016` | `0.00016` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,456 | 7,439 | 348,077 | 348,390 | 49/50 | `0.0252` | `0.0202` | `0.0306` | `0.0209` | `0.0049` |
| `hop` (top-50 edges: 44/50) | 7,506 | 7,522 | 563,400 | 562,706 | 49/50 | `0.0331` | `0.0298` | `0.0354` | `0.0304` | `0.0039` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BIC8_PATH` | `ORDERING_BIC8` | `0.2919` | `0.3017` | `0.0098` |
| 2 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0213` | `0.0059` |
| 3 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5685` | `0.5637` | `0.0048` |
| 4 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0798` | `0.0844` | `0.0047` |
| 5 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0110` | `0.0151` | `0.0041` |
| 6 | `ANOMALY_TYPE` | `BENEFICIARY_DETAILS` | `0.0153` | `0.0115` | `0.0038` |
| 7 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.0949` | `0.0038` |
| 8 | `BIC8_PATH` | `ORDERING_ACCOUNT` | `0.0753` | `0.0788` | `0.0035` |
| 9 | `BIC8_PATH` | `CURRENCY_CODE` | `0.2955` | `0.2921` | `0.0034` |
| 10 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0762` | `0.0794` | `0.0032` |
| 11 | `ANOMALY_TYPE` | `BENEFICIARY_ACCOUNT` | `0.0191` | `0.0162` | `0.0030` |
| 12 | `BIC8_PATH` | `BENEFICIARY_ACCOUNT` | `0.0769` | `0.0792` | `0.0023` |
| 13 | `ANOMALY_TYPE` | `ORDERING_TOKENS` | `0.0187` | `0.0208` | `0.0021` |
| 14 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0568` | `0.0588` | `0.0020` |
| 15 | `ANOMALY_TYPE` | `ORDERING_ACCOUNT` | `0.0259` | `0.0244` | `0.0016` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.2024` | `0.0089` |
| 2 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.2009` | `0.0081` |
| 3 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0213` | `0.0059` |
| 4 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0137` | `0.0052` |
| 5 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.0949` | `0.0038` |
| 6 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0568` | `0.0588` | `0.0020` |
| 7 | `B_IS_IBAN` | `HLAST_CC` | `0.8306` | `0.8322` | `0.0017` |
| 8 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.1118` | `0.0015` |
| 9 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.1105` | `0.0015` |
| 10 | `O_IS_IBAN` | `H1_CC` | `0.8333` | `0.8320` | `0.0014` |
| 11 | `CONTINUITY_QFLAG` | `PARTICIPANT_COUNT` | `0.0400` | `0.0413` | `0.0012` |
| 12 | `HAS_ELLIPSIS` | `PARTICIPANT_COUNT` | `0.0400` | `0.0413` | `0.0012` |
| 13 | `PARTICIPANT_COUNT` | `TRANSACTION_TYPE_CODE` | `0.6332` | `0.6321` | `0.0011` |
| 14 | `HAS_ELLIPSIS` | `CURRENCY_CONVERSION_COUNT` | `0.0331` | `0.0341` | `0.0010` |
| 15 | `CONTINUITY_QFLAG` | `CURRENCY_CONVERSION_COUNT` | `0.0331` | `0.0341` | `0.0010` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73980` | distinct ref=615,256 gen=616,097 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.59667` | distinct ref=414,097 gen=414,431 |
| 3 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.31191` | distinct ref=149,971 gen=150,591 |
| 4 | `ORDERING_BIC8` | `ref_categorical` | `0.05463` | distinct ref=6,924 gen=6,932 |
| 5 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05385` | distinct ref=6,755 gen=6,724 |
| 6 | `graph_hop.out_w` | `graph` | `0.03539` | log_40bins |
| 7 | `graph_hop.out_unw` | `graph` | `0.03311` | log_40bins |
| 8 | `graph_endpoint.out_w` | `graph` | `0.03057` | log_40bins |
| 9 | `graph_hop.in_w` | `graph` | `0.03037` | log_40bins |
| 10 | `graph_hop.in_unw` | `graph` | `0.02979` | log_40bins |
| 11 | `graph_endpoint.out_unw` | `graph` | `0.02517` | log_40bins |
| 12 | `graph_endpoint.in_w` | `graph` | `0.02086` | log_40bins |
| 13 | `graph_endpoint.in_unw` | `graph` | `0.02016` | log_40bins |
| 14 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 15 | `graph_hop.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 16 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01050` | tag_length |
| 17 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.00942` | tag_length |
| 18 | `BENEFICIARY_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.00821` | tag_length |
| 19 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.00813` | tag_length |
| 20 | `BENEFICIARY_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `0.00756` | tag_length |
| 21 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.00749` | tag_length |
| 22 | `ORDERING_TOKENS.tag_len[other_word]` | `tokens_tag_len` | `0.00719` | tag_length |
| 23 | `CURRENCY_CODE` | `ref_categorical` | `0.00710` | distinct ref=153 gen=153 |
| 24 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.00701` | tag_length |
| 25 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.00584` | tag_length |
| 26 | `BENEFICIARY_TOKENS.tag_len[other_word]` | `tokens_tag_len` | `0.00578` | tag_length |
| 27 | `USD_AMOUNT` | `numeric` | `0.00574` | log10_100bins |
| 28 | `TOTAL_DURATION` | `numeric` | `0.00561` | log10_100bins |
| 29 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.00555` | tag_length |
| 30 | `ORDERING_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `0.00544` | tag_length |
| 31 | `ORDERING_ACCOUNT.tx_per_acct` | `account_struct` | `0.00539` | distinct ref=149,971 gen=150,591 |
| 32 | `EPOCH_SECONDS` | `numeric` | `0.00539` | quantile_100bins |
| 33 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.00523` | tag_length |
| 34 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.00506` | base_metric |
| 35 | `BENEFICIARY_ACCOUNT.tx_per_acct` | `account_struct` | `0.00492` | distinct ref=414,097 gen=414,431 |
| 36 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.00489` | base_metric |
| 37 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.00489` | tag_length |
| 38 | `graph_endpoint.edge_w` | `graph` | `0.00485` | log_40bins |
| 39 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.00480` | tag_length |
| 40 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.00452` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
