# Local Scorer Report: `phase6_sub2_v29b_b`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.07 / 100** (composite distance `0.00928`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00963` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01077` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00071` (max `0.0149`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02322` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00031` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26480` | 150,546 | 149,056 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22282` | 414,852 | 413,001 |
| `BIC8_PATH` | `0.73472` | `0.00842` | 615,603 | 616,711 |
| `BENEFICIARY_BIC8` | `0.05270` | `0.00901` | 6,778 | 6,731 |
| `ORDERING_BIC8` | `0.05235` | `0.00782` | 6,989 | 6,945 |
| `CURRENCY_CODE` | `0.00965` | `0.00965` | 152 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00331` | `0.00331` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00240` | `0.00240` | 15 | 15 |
| `TRANSACTION_TYPE_CODE` | `0.00145` | `0.00145` | 3 | 3 |
| `CONTINUITY_QFLAG` | `0.00083` | `0.00083` | 2 | 2 |
| `ANOMALY_TYPE` | `0.00073` | `0.00073` | 7 | 7 |
| `ORDERING_TYPE` | `0.00032` | `0.00032` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00032` | `0.00032` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,483 | 7,440 | 348,633 | 349,932 | 49/50 | `0.0378` | `0.0295` | `0.0273` | `0.0317` | `0.0046` |
| `hop` (top-50 edges: 42/50) | 7,565 | 7,480 | 563,981 | 565,110 | 50/50 | `0.0357` | `0.0287` | `0.0353` | `0.0243` | `0.0038` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6160` | `0.6309` | `0.0149` |
| 2 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1020` | `0.0885` | `0.0135` |
| 3 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0694` | `0.0791` | `0.0098` |
| 4 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2145` | `0.2237` | `0.0092` |
| 5 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0190` | `0.0077` |
| 6 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3430` | `0.3506` | `0.0076` |
| 7 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3226` | `0.3303` | `0.0076` |
| 8 | `BIC8_PATH` | `ORDERING_ACCOUNT` | `0.0856` | `0.0780` | `0.0076` |
| 9 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3551` | `0.3617` | `0.0066` |
| 10 | `ANOMALY_TYPE` | `ORDERING_ACCOUNT` | `0.0241` | `0.0306` | `0.0065` |
| 11 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3334` | `0.3398` | `0.0064` |
| 12 | `BIC8_PATH` | `BENEFICIARY_BIC8` | `0.3740` | `0.3801` | `0.0060` |
| 13 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3443` | `0.3499` | `0.0056` |
| 14 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6185` | `0.6235` | `0.0050` |
| 15 | `BIC8_PATH` | `CURRENCY_CODE` | `0.2931` | `0.2974` | `0.0043` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1020` | `0.0885` | `0.0135` |
| 2 | `ANOMALY_TYPE` | `B_CC` | `0.1859` | `0.1739` | `0.0120` |
| 3 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1847` | `0.1732` | `0.0115` |
| 4 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0088` | `0.0142` | `0.0053` |
| 5 | `O_TEXT_STYLE` | `O_CC` | `0.1320` | `0.1370` | `0.0051` |
| 6 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6185` | `0.6235` | `0.0050` |
| 7 | `O_TEXT_STYLE` | `H1_CC` | `0.1138` | `0.1185` | `0.0047` |
| 8 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0453` | `0.0042` |
| 9 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5351` | `0.5388` | `0.0037` |
| 10 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5589` | `0.5625` | `0.0036` |
| 11 | `END_SWAP` | `B_CC` | `0.0036` | `0.0005` | `0.0031` |
| 12 | `CURRENCY_CODE` | `H1_CC` | `0.8877` | `0.8907` | `0.0030` |
| 13 | `ANOMALY_TYPE` | `CURRENCY_CONVERSION_COUNT` | `0.0076` | `0.0056` | `0.0020` |
| 14 | `TRANSACTION_TYPE_CODE` | `TOTAL_DURATION` | `0.0507` | `0.0526` | `0.0019` |
| 15 | `PARTICIPANT_COUNT` | `TOTAL_DURATION` | `0.0503` | `0.0522` | `0.0019` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,546 gen=149,056 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=414,852 gen=413,001 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73472` | distinct ref=615,603 gen=616,711 |
| 4 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05705` | base_metric |
| 5 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05270` | distinct ref=6,778 gen=6,731 |
| 6 | `ORDERING_BIC8` | `ref_categorical` | `0.05235` | distinct ref=6,989 gen=6,945 |
| 7 | `graph_endpoint.out_unw` | `graph` | `0.03781` | log_40bins |
| 8 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03628` | tag_length |
| 9 | `graph_hop.out_unw` | `graph` | `0.03570` | log_40bins |
| 10 | `graph_hop.out_w` | `graph` | `0.03529` | log_40bins |
| 11 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03384` | base_metric |
| 12 | `graph_endpoint.in_w` | `graph` | `0.03167` | log_40bins |
| 13 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.03094` | base_metric |
| 14 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03067` | tag_length |
| 15 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.02966` | tag_length |
| 16 | `graph_endpoint.in_unw` | `graph` | `0.02951` | log_40bins |
| 17 | `graph_hop.in_unw` | `graph` | `0.02871` | log_40bins |
| 18 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.02796` | base_metric |
| 19 | `graph_endpoint.out_w` | `graph` | `0.02726` | log_40bins |
| 20 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02679` | base_metric |
| 21 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.02611` | base_metric |
| 22 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.02594` | base_metric |
| 23 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02584` | tag_length |
| 24 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02528` | base_metric |
| 25 | `graph_hop.in_w` | `graph` | `0.02425` | log_40bins |
| 26 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.02210` | tag_length |
| 27 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02170` | tag_length |
| 28 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.02068` | tag_length |
| 29 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 30 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01959` | tag_length |
| 31 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01916` | tag_length |
| 32 | `ORDERING_TOKENS.tag_count[line_break]` | `tokens_tag_count` | `0.01829` | per_row_count |
| 33 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.01783` | base_metric |
| 34 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01780` | base_metric |
| 35 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.01764` | base_metric |
| 36 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.01728` | base_metric |
| 37 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.01687` | base_metric |
| 38 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01687` | tag_length |
| 39 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01630` | tag_length |
| 40 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01607` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
