# Local Scorer Report: `real_ceiling`

- **Target:** `final_round/scorer/cache/orig_sample_b.parquet` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.31 / 100** (composite distance `0.00690`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00943` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.00258` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00031` (max `0.0078`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02225` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00016` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BIC8_PATH` | `0.74044` | `0.00898` | 617,247 | 615,603 |
| `BENEFICIARY_ACCOUNT` | `0.59658` | `0.00872` | 413,452 | 414,852 |
| `ORDERING_ACCOUNT` | `0.31195` | `0.00880` | 150,631 | 150,546 |
| `BENEFICIARY_BIC8` | `0.05512` | `0.00820` | 6,716 | 6,778 |
| `ORDERING_BIC8` | `0.05452` | `0.00902` | 6,958 | 6,989 |
| `CURRENCY_CODE` | `0.00844` | `0.00844` | 155 | 152 |
| `PARTICIPANT_COUNT` | `0.00294` | `0.00294` | 15 | 15 |
| `CURRENCY_CONVERSION_COUNT` | `0.00264` | `0.00264` | 14 | 14 |
| `TRANSACTION_TYPE_CODE` | `0.00138` | `0.00138` | 3 | 3 |
| `ANOMALY_TYPE` | `0.00102` | `0.00102` | 7 | 7 |
| `CONTINUITY_QFLAG` | `0.00067` | `0.00067` | 2 | 2 |
| `ORDERING_TYPE` | `0.00065` | `0.00065` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00036` | `0.00036` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,483 | 348,975 | 348,633 | 49/50 | `0.0301` | `0.0266` | `0.0345` | `0.0292` | `0.0049` |
| `hop` (top-50 edges: 42/50) | 7,505 | 7,565 | 563,707 | 563,981 | 50/50 | `0.0328` | `0.0250` | `0.0333` | `0.0261` | `0.0045` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BIC8_PATH` | `ORDERING_ACCOUNT` | `0.0778` | `0.0856` | `0.0078` |
| 2 | `BIC8_PATH` | `BENEFICIARY_BIC8` | `0.3862` | `0.3789` | `0.0073` |
| 3 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1014` | `0.0052` |
| 4 | `BIC8_PATH` | `ORDERING_BIC8` | `0.2827` | `0.2879` | `0.0051` |
| 5 | `ANOMALY_TYPE` | `BENEFICIARY_DETAILS` | `0.0111` | `0.0150` | `0.0039` |
| 6 | `ANOMALY_TYPE` | `BENEFICIARY_ACCOUNT` | `0.0171` | `0.0142` | `0.0029` |
| 7 | `ANOMALY_TYPE` | `EPOCH_SECONDS` | `0.0076` | `0.0105` | `0.0029` |
| 8 | `BIC8_PATH` | `CURRENCY_CONVERSION_COUNT` | `0.0835` | `0.0862` | `0.0027` |
| 9 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0609` | `0.0027` |
| 10 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0767` | `0.0794` | `0.0027` |
| 11 | `ANOMALY_TYPE` | `BENEFICIARY_BIC8` | `0.0734` | `0.0709` | `0.0025` |
| 12 | `BENEFICIARY_TYPE` | `BENEFICIARY_ACCOUNT` | `0.0936` | `0.0912` | `0.0024` |
| 13 | `ORDERING_ACCOUNT` | `BIC8_PATH` | `0.0245` | `0.0270` | `0.0024` |
| 14 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0801` | `0.0825` | `0.0023` |
| 15 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0715` | `0.0693` | `0.0022` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1159` | `0.0072` |
| 2 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1152` | `0.0071` |
| 3 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1014` | `0.0052` |
| 4 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0609` | `0.0027` |
| 5 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0114` | `0.0088` | `0.0025` |
| 6 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1859` | `0.0025` |
| 7 | `ANOMALY_TYPE` | `CURRENCY_CONVERSION_COUNT` | `0.0059` | `0.0076` | `0.0018` |
| 8 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1847` | `0.0017` |
| 9 | `O_CC` | `CURRENCY_CODE` | `0.5968` | `0.5984` | `0.0015` |
| 10 | `H1_CC` | `CURRENCY_CODE` | `0.6563` | `0.6577` | `0.0014` |
| 11 | `O_IS_IBAN` | `H1_CC` | `0.8309` | `0.8321` | `0.0012` |
| 12 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.1020` | `0.0011` |
| 13 | `BENEFICIARY_TYPE` | `USD_AMOUNT` | `0.1087` | `0.1076` | `0.0010` |
| 14 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5589` | `0.0010` |
| 15 | `CURRENCY_CODE` | `O_CC` | `0.8067` | `0.8077` | `0.0009` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.74044` | distinct ref=617,247 gen=615,603 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.59658` | distinct ref=413,452 gen=414,852 |
| 3 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.31195` | distinct ref=150,631 gen=150,546 |
| 4 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05512` | distinct ref=6,716 gen=6,778 |
| 5 | `ORDERING_BIC8` | `ref_categorical` | `0.05452` | distinct ref=6,958 gen=6,989 |
| 6 | `graph_endpoint.out_w` | `graph` | `0.03450` | log_40bins |
| 7 | `graph_hop.out_w` | `graph` | `0.03335` | log_40bins |
| 8 | `graph_hop.out_unw` | `graph` | `0.03285` | log_40bins |
| 9 | `graph_endpoint.out_unw` | `graph` | `0.03006` | log_40bins |
| 10 | `graph_endpoint.in_w` | `graph` | `0.02923` | log_40bins |
| 11 | `graph_endpoint.in_unw` | `graph` | `0.02660` | log_40bins |
| 12 | `graph_hop.in_w` | `graph` | `0.02608` | log_40bins |
| 13 | `graph_hop.in_unw` | `graph` | `0.02498` | log_40bins |
| 14 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 15 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01192` | tag_length |
| 16 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01059` | tag_length |
| 17 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.00943` | tag_length |
| 18 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.00853` | tag_length |
| 19 | `CURRENCY_CODE` | `ref_categorical` | `0.00844` | distinct ref=155 gen=152 |
| 20 | `ORDERING_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `0.00829` | tag_length |
| 21 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.00739` | tag_length |
| 22 | `BENEFICIARY_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `0.00710` | tag_length |
| 23 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.00662` | tag_length |
| 24 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.00649` | tag_length |
| 25 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.00602` | tag_length |
| 26 | `EPOCH_SECONDS` | `numeric` | `0.00600` | quantile_100bins |
| 27 | `USD_AMOUNT` | `numeric` | `0.00598` | log10_100bins |
| 28 | `ORDERING_ACCOUNT.tx_per_acct` | `account_struct` | `0.00556` | distinct ref=150,631 gen=150,546 |
| 29 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.00555` | tag_length |
| 30 | `BENEFICIARY_TOKENS.tag_len[other_word]` | `tokens_tag_len` | `0.00549` | tag_length |
| 31 | `BENEFICIARY_ACCOUNT.tx_per_acct` | `account_struct` | `0.00544` | distinct ref=413,452 gen=414,852 |
| 32 | `TOTAL_DURATION` | `numeric` | `0.00539` | log10_100bins |
| 33 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.00523` | tag_length |
| 34 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.00502` | tag_length |
| 35 | `BENEFICIARY_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.00498` | tag_length |
| 36 | `graph_endpoint.edge_w` | `graph` | `0.00490` | log_40bins |
| 37 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.00479` | tag_length |
| 38 | `graph_hop.edge_w` | `graph` | `0.00451` | log_40bins |
| 39 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.00449` | base_metric |
| 40 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.00440` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
