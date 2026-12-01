# Local Scorer Report: `phase6_v31_b`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.06 / 100** (composite distance `0.00938`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01022` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01056` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00074` (max `0.0147`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02301` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00032` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `0.99708` | `0.22256` | 414,852 | 413,374 |
| `ORDERING_ACCOUNT` | `0.98975` | `0.26200` | 150,546 | 149,065 |
| `BIC8_PATH` | `0.73473` | `0.00841` | 615,603 | 616,736 |
| `BENEFICIARY_BIC8` | `0.05336` | `0.01020` | 6,778 | 6,752 |
| `ORDERING_BIC8` | `0.05236` | `0.00782` | 6,989 | 6,945 |
| `CURRENCY_CODE` | `0.00988` | `0.00988` | 152 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00331` | `0.00331` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00237` | `0.00237` | 15 | 15 |
| `TRANSACTION_TYPE_CODE` | `0.00145` | `0.00145` | 3 | 3 |
| `CONTINUITY_QFLAG` | `0.00082` | `0.00082` | 2 | 2 |
| `ANOMALY_TYPE` | `0.00073` | `0.00073` | 7 | 7 |
| `BENEFICIARY_TYPE` | `0.00045` | `0.00045` | 2 | 2 |
| `ORDERING_TYPE` | `0.00033` | `0.00033` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,483 | 7,443 | 348,633 | 351,460 | 49/50 | `0.0352` | `0.0307` | `0.0273` | `0.0294` | `0.0053` |
| `hop` (top-50 edges: 42/50) | 7,565 | 7,480 | 563,981 | 565,126 | 50/50 | `0.0352` | `0.0302` | `0.0349` | `0.0241` | `0.0038` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1020` | `0.0873` | `0.0147` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6160` | `0.6295` | `0.0135` |
| 3 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.1014` | `0.0900` | `0.0114` |
| 4 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0472` | `0.0560` | `0.0088` |
| 5 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2145` | `0.2232` | `0.0087` |
| 6 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3226` | `0.3305` | `0.0079` |
| 7 | `BIC8_PATH` | `BENEFICIARY_BIC8` | `0.3740` | `0.3816` | `0.0076` |
| 8 | `BIC8_PATH` | `ORDERING_ACCOUNT` | `0.0856` | `0.0780` | `0.0076` |
| 9 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0195` | `0.0072` |
| 10 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3334` | `0.3396` | `0.0062` |
| 11 | `ANOMALY_TYPE` | `BENEFICIARY_ACCOUNT` | `0.0142` | `0.0203` | `0.0061` |
| 12 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5668` | `0.5610` | `0.0058` |
| 13 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3443` | `0.3494` | `0.0051` |
| 14 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6185` | `0.6234` | `0.0050` |
| 15 | `ANOMALY_TYPE` | `CURRENCY_CONVERSION_COUNT` | `0.0076` | `0.0034` | `0.0043` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1020` | `0.0873` | `0.0147` |
| 2 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.1014` | `0.0900` | `0.0114` |
| 3 | `ANOMALY_TYPE` | `B_CC` | `0.1859` | `0.1793` | `0.0066` |
| 4 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6185` | `0.6234` | `0.0050` |
| 5 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1847` | `0.1799` | `0.0048` |
| 6 | `ANOMALY_TYPE` | `CURRENCY_CONVERSION_COUNT` | `0.0076` | `0.0034` | `0.0043` |
| 7 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5351` | `0.5388` | `0.0037` |
| 8 | `ANOMALY_TYPE` | `O_CC` | `0.1159` | `0.1195` | `0.0036` |
| 9 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5589` | `0.5625` | `0.0036` |
| 10 | `O_TEXT_STYLE` | `O_CC` | `0.1320` | `0.1355` | `0.0035` |
| 11 | `ANOMALY_TYPE` | `H1_CC` | `0.1152` | `0.1186` | `0.0035` |
| 12 | `O_TEXT_STYLE` | `H1_CC` | `0.1138` | `0.1171` | `0.0033` |
| 13 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0088` | `0.0121` | `0.0032` |
| 14 | `B_CC` | `HLAST_CC` | `0.9020` | `0.8991` | `0.0029` |
| 15 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0439` | `0.0028` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99708` | distinct ref=414,852 gen=413,374 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.98975` | distinct ref=150,546 gen=149,065 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73473` | distinct ref=615,603 gen=616,736 |
| 4 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05336` | distinct ref=6,778 gen=6,752 |
| 5 | `ORDERING_BIC8` | `ref_categorical` | `0.05236` | distinct ref=6,989 gen=6,945 |
| 6 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05173` | base_metric |
| 7 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03709` | tag_length |
| 8 | `graph_hop.out_unw` | `graph` | `0.03522` | log_40bins |
| 9 | `graph_endpoint.out_unw` | `graph` | `0.03518` | log_40bins |
| 10 | `graph_hop.out_w` | `graph` | `0.03489` | log_40bins |
| 11 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.03412` | base_metric |
| 12 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.03218` | base_metric |
| 13 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03188` | tag_length |
| 14 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.03151` | tag_length |
| 15 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.03091` | base_metric |
| 16 | `graph_endpoint.in_unw` | `graph` | `0.03068` | log_40bins |
| 17 | `graph_hop.in_unw` | `graph` | `0.03024` | log_40bins |
| 18 | `graph_endpoint.in_w` | `graph` | `0.02938` | log_40bins |
| 19 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.02751` | base_metric |
| 20 | `graph_endpoint.out_w` | `graph` | `0.02729` | log_40bins |
| 21 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02664` | base_metric |
| 22 | `BENEFICIARY_ACCOUNT.digit_count` | `account_struct` | `0.02661` | discrete |
| 23 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02647` | base_metric |
| 24 | `graph_hop.in_w` | `graph` | `0.02407` | log_40bins |
| 25 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.02196` | tag_length |
| 26 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02183` | tag_length |
| 27 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.02081` | base_metric |
| 28 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.02063` | tag_length |
| 29 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.02047` | tag_length |
| 30 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.02017` | tag_length |
| 31 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 32 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.01840` | base_metric |
| 33 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01803` | tag_length |
| 34 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01766` | tag_length |
| 35 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.01750` | base_metric |
| 36 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01733` | base_metric |
| 37 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.01635` | base_metric |
| 38 | `ORDERING_TOKENS.tag_count[line_break]` | `tokens_tag_count` | `0.01571` | per_row_count |
| 39 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01558` | tag_length |
| 40 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.01555` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
