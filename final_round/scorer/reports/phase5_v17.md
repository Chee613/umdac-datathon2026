# Local Scorer Report: `phase5_v17`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.85 / 100** (composite distance `0.01145`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00968` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01834` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00087` (max `0.0180`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02467` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00032` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,047 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 413,037 |
| `BIC8_PATH` | `0.73620` | `0.00832` | 617,247 | 612,402 |
| `BENEFICIARY_BIC8` | `0.05444` | `0.00944` | 6,716 | 6,758 |
| `ORDERING_BIC8` | `0.05293` | `0.00869` | 6,958 | 6,958 |
| `CURRENCY_CODE` | `0.00951` | `0.00951` | 155 | 153 |
| `CURRENCY_CONVERSION_COUNT` | `0.00286` | `0.00286` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00269` | `0.00269` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00059` | `0.00059` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00056` | `0.00056` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00034` | `0.00034` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00001` | `0.00001` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,490 | 348,975 | 343,668 | 49/50 | `0.0295` | `0.0346` | `0.0321` | `0.0256` | `0.0087` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,540 | 563,707 | 562,120 | 49/50 | `0.0280` | `0.0338` | `0.0288` | `0.0307` | `0.0042` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6334` | `0.0180` |
| 2 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2281` | `0.0145` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0902` | `0.0129` |
| 4 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0767` | `0.0872` | `0.0104` |
| 5 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3428` | `0.0093` |
| 6 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3521` | `0.0088` |
| 7 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3534` | `0.0087` |
| 8 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0131` | `0.0217` | `0.0086` |
| 9 | `ANOMALY_TYPE` | `EPOCH_SECONDS` | `0.0076` | `0.0158` | `0.0082` |
| 10 | `ORDERING_TYPE` | `ORDERING_TOKENS` | `0.0271` | `0.0189` | `0.0082` |
| 11 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0801` | `0.0879` | `0.0077` |
| 12 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0715` | `0.0791` | `0.0076` |
| 13 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3555` | `0.3623` | `0.0068` |
| 14 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5758` | `0.5692` | `0.0067` |
| 15 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6238` | `0.0062` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0902` | `0.0129` |
| 2 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1930` | `0.0099` |
| 3 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1928` | `0.0094` |
| 4 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6238` | `0.0062` |
| 5 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1272` | `0.0050` |
| 6 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1009` | `0.0048` |
| 7 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5624` | `0.0045` |
| 8 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1271` | `0.0040` |
| 9 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5387` | `0.0039` |
| 10 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.8906` | `0.0036` |
| 11 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0602` | `0.0034` |
| 12 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0190` | `0.0219` | `0.0030` |
| 13 | `CURRENCY_CODE` | `O_CC` | `0.8067` | `0.8096` | `0.0029` |
| 14 | `END_SWAP` | `B_CC` | `0.0034` | `0.0007` | `0.0027` |
| 15 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0114` | `0.0088` | `0.0026` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,047 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=413,037 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73620` | distinct ref=617,247 gen=612,402 |
| 4 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.09011` | tag_length |
| 5 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.06029` | base_metric |
| 6 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.05677` | base_metric |
| 7 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05444` | distinct ref=6,716 gen=6,758 |
| 8 | `ORDERING_BIC8` | `ref_categorical` | `0.05293` | distinct ref=6,958 gen=6,958 |
| 9 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05181` | base_metric |
| 10 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04779` | base_metric |
| 11 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04765` | tag_length |
| 12 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.04545` | base_metric |
| 13 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.04456` | base_metric |
| 14 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.04356` | base_metric |
| 15 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.04319` | base_metric |
| 16 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.04175` | base_metric |
| 17 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.04026` | tag_length |
| 18 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.03889` | base_metric |
| 19 | `BENEFICIARY_TOKENS.tag_count[chr]` | `tokens_tag_count` | `0.03701` | per_row_count |
| 20 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.03678` | tag_length |
| 21 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.03616` | base_metric |
| 22 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.03473` | base_metric |
| 23 | `graph_endpoint.in_unw` | `graph` | `0.03460` | log_40bins |
| 24 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.03418` | tag_length |
| 25 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.03403` | base_metric |
| 26 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.03403` | tag_length |
| 27 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.03384` | base_metric |
| 28 | `graph_hop.in_unw` | `graph` | `0.03378` | log_40bins |
| 29 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.03355` | base_metric |
| 30 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.03242` | tag_length |
| 31 | `ORDERING_TOKENS.tag_count` | `text_metric` | `0.03239` | base_metric |
| 32 | `graph_endpoint.out_w` | `graph` | `0.03215` | log_40bins |
| 33 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.03165` | base_metric |
| 34 | `graph_hop.in_w` | `graph` | `0.03069` | log_40bins |
| 35 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.03057` | base_metric |
| 36 | `graph_endpoint.out_unw` | `graph` | `0.02954` | log_40bins |
| 37 | `graph_hop.out_w` | `graph` | `0.02877` | log_40bins |
| 38 | `graph_hop.out_unw` | `graph` | `0.02801` | log_40bins |
| 39 | `BENEFICIARY_TOKENS.digit_count` | `text_metric` | `0.02796` | base_metric |
| 40 | `ORDERING_TOKENS.tag_count[chr]` | `tokens_tag_count` | `0.02764` | per_row_count |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
