# Local Scorer Report: `v56lb_b`

- **Target:** `../experiments/out/v56_lb.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.35 / 100** (composite distance `0.00649`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00890` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.00219` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00055` (max `0.0108`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02074` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00027` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `0.99383` | `0.22106` | 414,431 | 412,183 |
| `ORDERING_ACCOUNT` | `0.98966` | `0.26044` | 150,591 | 149,342 |
| `BIC8_PATH` | `0.73508` | `0.00908` | 616,097 | 616,699 |
| `BENEFICIARY_BIC8` | `0.05261` | `0.00826` | 6,724 | 6,727 |
| `ORDERING_BIC8` | `0.05216` | `0.00799` | 6,932 | 6,952 |
| `CURRENCY_CODE` | `0.00711` | `0.00711` | 153 | 153 |
| `CURRENCY_CONVERSION_COUNT` | `0.00220` | `0.00220` | 13 | 15 |
| `PARTICIPANT_COUNT` | `0.00196` | `0.00196` | 14 | 15 |
| `ANOMALY_TYPE` | `0.00062` | `0.00062` | 7 | 7 |
| `TRANSACTION_TYPE_CODE` | `0.00037` | `0.00037` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00032` | `0.00032` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00010` | `0.00010` | 2 | 2 |
| `ORDERING_TYPE` | `0.00001` | `0.00001` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,439 | 7,445 | 348,390 | 348,397 | 50/50 | `0.0364` | `0.0304` | `0.0278` | `0.0313` | `0.0048` |
| `hop` (top-50 edges: 44/50) | 7,522 | 7,483 | 562,706 | 565,001 | 50/50 | `0.0341` | `0.0273` | `0.0295` | `0.0235` | `0.0038` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5661` | `0.5769` | `0.0108` |
| 2 | `BIC8_PATH` | `ORDERING_BIC8` | `0.3017` | `0.2921` | `0.0097` |
| 3 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2140` | `0.2202` | `0.0062` |
| 4 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6179` | `0.6238` | `0.0059` |
| 5 | `BIC8_PATH` | `CURRENCY_CODE` | `0.2921` | `0.2979` | `0.0057` |
| 6 | `ANOMALY_TYPE` | `BIC8_PATH` | `0.0064` | `0.0119` | `0.0055` |
| 7 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0264` | `0.0210` | `0.0055` |
| 8 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3446` | `0.3397` | `0.0050` |
| 9 | `ORDERING_TYPE` | `ORDERING_TOKENS` | `0.0275` | `0.0226` | `0.0049` |
| 10 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3416` | `0.3461` | `0.0045` |
| 11 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3225` | `0.3270` | `0.0045` |
| 12 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3337` | `0.3292` | `0.0044` |
| 13 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0794` | `0.0834` | `0.0040` |
| 14 | `ORDERING_TYPE` | `ORDERING_ACCOUNT` | `0.0881` | `0.0920` | `0.0039` |
| 15 | `ORDERING_ACCOUNT` | `CURRENCY_CODE` | `0.2462` | `0.2500` | `0.0038` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `B_CC` | `0.2024` | `0.1894` | `0.0130` |
| 2 | `ANOMALY_TYPE` | `HLAST_CC` | `0.2009` | `0.1894` | `0.0115` |
| 3 | `O_TEXT_STYLE` | `O_CC` | `0.1324` | `0.1391` | `0.0067` |
| 4 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1204` | `0.0061` |
| 5 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0406` | `0.0454` | `0.0048` |
| 6 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0137` | `0.0107` | `0.0030` |
| 7 | `ANOMALY_TYPE` | `H1_CC` | `0.1105` | `0.1127` | `0.0022` |
| 8 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5584` | `0.5563` | `0.0021` |
| 9 | `ANOMALY_TYPE` | `O_CC` | `0.1118` | `0.1137` | `0.0020` |
| 10 | `PARTICIPANT_COUNT` | `TOTAL_DURATION` | `0.0504` | `0.0522` | `0.0017` |
| 11 | `CURRENCY_CODE` | `HLAST_CC` | `0.0342` | `0.0356` | `0.0014` |
| 12 | `O_TEXT_STYLE` | `O_IS_IBAN` | `0.0050` | `0.0037` | `0.0014` |
| 13 | `CURRENCY_CONVERSION_COUNT` | `TRANSACTION_TYPE_CODE` | `0.3658` | `0.3645` | `0.0013` |
| 14 | `O_IS_IBAN` | `O_TEXT_STYLE` | `0.0049` | `0.0036` | `0.0013` |
| 15 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0940` | `0.0927` | `0.0013` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99383` | distinct ref=414,431 gen=412,183 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.98966` | distinct ref=150,591 gen=149,342 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73508` | distinct ref=616,097 gen=616,699 |
| 4 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05261` | distinct ref=6,724 gen=6,727 |
| 5 | `ORDERING_BIC8` | `ref_categorical` | `0.05216` | distinct ref=6,932 gen=6,952 |
| 6 | `graph_endpoint.out_unw` | `graph` | `0.03642` | log_40bins |
| 7 | `graph_hop.out_unw` | `graph` | `0.03408` | log_40bins |
| 8 | `graph_endpoint.in_w` | `graph` | `0.03125` | log_40bins |
| 9 | `graph_endpoint.in_unw` | `graph` | `0.03045` | log_40bins |
| 10 | `graph_hop.out_w` | `graph` | `0.02949` | log_40bins |
| 11 | `graph_endpoint.out_w` | `graph` | `0.02784` | log_40bins |
| 12 | `graph_hop.in_unw` | `graph` | `0.02731` | log_40bins |
| 13 | `graph_hop.in_w` | `graph` | `0.02348` | log_40bins |
| 14 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.01021` | tag_length |
| 15 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01016` | tag_length |
| 16 | `ORDERING_ACCOUNT.tx_per_acct` | `account_struct` | `0.00923` | distinct ref=150,591 gen=149,342 |
| 17 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.00890` | tag_length |
| 18 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.00812` | tag_length |
| 19 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.00779` | tag_length |
| 20 | `BENEFICIARY_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `0.00774` | tag_length |
| 21 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.00753` | tag_length |
| 22 | `BENEFICIARY_ACCOUNT.tx_per_acct` | `account_struct` | `0.00731` | distinct ref=414,431 gen=412,183 |
| 23 | `CURRENCY_CODE` | `ref_categorical` | `0.00711` | distinct ref=153 gen=153 |
| 24 | `USD_AMOUNT` | `numeric` | `0.00710` | log10_100bins |
| 25 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.00697` | tag_length |
| 26 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.00694` | tag_length |
| 27 | `TOTAL_DURATION` | `numeric` | `0.00601` | log10_100bins |
| 28 | `EPOCH_SECONDS` | `numeric` | `0.00552` | quantile_100bins |
| 29 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.00532` | tag_length |
| 30 | `graph_endpoint.edge_w` | `graph` | `0.00481` | log_40bins |
| 31 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.00470` | tag_length |
| 32 | `BENEFICIARY_TOKENS.tag_len[other_word]` | `tokens_tag_len` | `0.00463` | tag_length |
| 33 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.00435` | tag_length |
| 34 | `ORDERING_TOKENS.tag_len[other_word]` | `tokens_tag_len` | `0.00413` | tag_length |
| 35 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.00405` | tag_length |
| 36 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.00386` | base_metric |
| 37 | `BENEFICIARY_ACCOUNT.digit_count` | `account_struct` | `0.00381` | discrete |
| 38 | `graph_hop.edge_w` | `graph` | `0.00375` | log_40bins |
| 39 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.00370` | base_metric |
| 40 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.00350` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
