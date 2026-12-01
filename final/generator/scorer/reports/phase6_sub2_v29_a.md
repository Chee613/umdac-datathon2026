# Local Scorer Report: `phase6_sub2_v29_a`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.06 / 100** (composite distance `0.00941`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00948` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01224` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00071` (max `0.0147`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02197` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00051` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,056 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 413,001 |
| `BIC8_PATH` | `0.73548` | `0.00878` | 617,247 | 616,711 |
| `BENEFICIARY_BIC8` | `0.05355` | `0.00910` | 6,716 | 6,731 |
| `ORDERING_BIC8` | `0.05176` | `0.00844` | 6,958 | 6,945 |
| `CURRENCY_CODE` | `0.00924` | `0.00924` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00324` | `0.00324` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00273` | `0.00273` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00032` | `0.00032` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00016` | `0.00016` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00008` | `0.00008` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00004` | `0.00004` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,440 | 348,975 | 349,932 | 49/50 | `0.0279` | `0.0302` | `0.0360` | `0.0251` | `0.0053` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,480 | 563,707 | 565,110 | 50/50 | `0.0300` | `0.0312` | `0.0275` | `0.0259` | `0.0045` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6301` | `0.0147` |
| 2 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0885` | `0.0146` |
| 3 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2234` | `0.0099` |
| 4 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.3335` | `0.0097` |
| 5 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0715` | `0.0795` | `0.0080` |
| 6 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0189` | `0.0077` |
| 7 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3397` | `0.0062` |
| 8 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0801` | `0.0861` | `0.0060` |
| 9 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6235` | `0.0059` |
| 10 | `ANOMALY_TYPE` | `EPOCH_SECONDS` | `0.0076` | `0.0133` | `0.0056` |
| 11 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0767` | `0.0824` | `0.0056` |
| 12 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1016` | `0.0055` |
| 13 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3501` | `0.0054` |
| 14 | `ORDERING_DETAILS` | `ORDERING_ACCOUNT` | `0.1109` | `0.1161` | `0.0052` |
| 15 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5758` | `0.5707` | `0.0051` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.0975` | `0.0350` |
| 2 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.0856` | `0.0287` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0885` | `0.0146` |
| 4 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1732` | `0.0098` |
| 5 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1739` | `0.0095` |
| 6 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1162` | `0.0068` |
| 7 | `O_CC` | `O_TEXT_STYLE` | `0.0236` | `0.0174` | `0.0062` |
| 8 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1163` | `0.0059` |
| 9 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6235` | `0.0059` |
| 10 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1016` | `0.0055` |
| 11 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0357` | `0.0052` |
| 12 | `H1_CC` | `O_TEXT_STYLE` | `0.0204` | `0.0153` | `0.0051` |
| 13 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5625` | `0.0046` |
| 14 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0591` | `0.0045` |
| 15 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5388` | `0.0040` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,056 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=413,001 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73548` | distinct ref=617,247 gen=616,711 |
| 4 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05840` | base_metric |
| 5 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05355` | distinct ref=6,716 gen=6,731 |
| 6 | `ORDERING_BIC8` | `ref_categorical` | `0.05176` | distinct ref=6,958 gen=6,945 |
| 7 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.05057` | base_metric |
| 8 | `ORDERING_TOKENS.tag_count[numerical]` | `tokens_tag_count` | `0.04624` | per_row_count |
| 9 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.03762` | base_metric |
| 10 | `graph_endpoint.out_w` | `graph` | `0.03604` | log_40bins |
| 11 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03541` | tag_length |
| 12 | `ORDERING_TOKENS.tag_count[finance_word]` | `tokens_tag_count` | `0.03496` | per_row_count |
| 13 | `graph_hop.in_unw` | `graph` | `0.03119` | log_40bins |
| 14 | `graph_endpoint.in_unw` | `graph` | `0.03022` | log_40bins |
| 15 | `graph_hop.out_unw` | `graph` | `0.03001` | log_40bins |
| 16 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02789` | base_metric |
| 17 | `graph_endpoint.out_unw` | `graph` | `0.02787` | log_40bins |
| 18 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.02763` | base_metric |
| 19 | `graph_hop.out_w` | `graph` | `0.02749` | log_40bins |
| 20 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.02645` | base_metric |
| 21 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02614` | tag_length |
| 22 | `graph_hop.in_w` | `graph` | `0.02585` | log_40bins |
| 23 | `ORDERING_TOKENS.tag_count[other_word]` | `tokens_tag_count` | `0.02567` | per_row_count |
| 24 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.02566` | base_metric |
| 25 | `graph_endpoint.in_w` | `graph` | `0.02509` | log_40bins |
| 26 | `ORDERING_TOKENS.tag_count[stop_word]` | `tokens_tag_count` | `0.02471` | per_row_count |
| 27 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02463` | base_metric |
| 28 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.02447` | tag_length |
| 29 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.02445` | base_metric |
| 30 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.02335` | base_metric |
| 31 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.02324` | tag_length |
| 32 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02168` | tag_length |
| 33 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.02139` | tag_length |
| 34 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.02084` | base_metric |
| 35 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.02022` | tag_length |
| 36 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 37 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01883` | tag_length |
| 38 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01814` | tag_length |
| 39 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01751` | base_metric |
| 40 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01728` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
