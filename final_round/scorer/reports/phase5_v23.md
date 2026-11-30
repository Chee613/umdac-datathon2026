# Local Scorer Report: `phase5_v23`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.96 / 100** (composite distance `0.01041`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00947` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01486` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00077` (max `0.0161`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02417` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00029` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,027 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22414` | 413,452 | 413,034 |
| `BIC8_PATH` | `0.73557` | `0.00861` | 617,247 | 616,663 |
| `BENEFICIARY_BIC8` | `0.05351` | `0.00910` | 6,716 | 6,731 |
| `ORDERING_BIC8` | `0.05176` | `0.00845` | 6,958 | 6,945 |
| `CURRENCY_CODE` | `0.00936` | `0.00936` | 155 | 152 |
| `CURRENCY_CONVERSION_COUNT` | `0.00343` | `0.00343` | 14 | 16 |
| `PARTICIPANT_COUNT` | `0.00270` | `0.00270` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00033` | `0.00033` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00029` | `0.00029` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00020` | `0.00020` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00006` | `0.00006` | 3 | 3 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,440 | 348,975 | 349,889 | 49/50 | `0.0266` | `0.0294` | `0.0358` | `0.0252` | `0.0053` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,486 | 563,707 | 564,049 | 49/50 | `0.0294` | `0.0345` | `0.0285` | `0.0305` | `0.0048` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6315` | `0.0161` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.3288` | `0.0149` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0903` | `0.0128` |
| 4 | `ANOMALY_TYPE` | `EPOCH_SECONDS` | `0.0076` | `0.0198` | `0.0122` |
| 5 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2235` | `0.0100` |
| 6 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0877` | `0.0084` |
| 7 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0194` | `0.0073` |
| 8 | `ANOMALY_TYPE` | `BENEFICIARY_BIC8` | `0.0734` | `0.0803` | `0.0069` |
| 9 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0478` | `0.0547` | `0.0069` |
| 10 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0767` | `0.0834` | `0.0066` |
| 11 | `ANOMALY_TYPE` | `BENEFICIARY_ACCOUNT` | `0.0171` | `0.0237` | `0.0066` |
| 12 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3498` | `0.0066` |
| 13 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6233` | `0.0058` |
| 14 | `BIC8_PATH` | `BENEFICIARY_BIC8` | `0.3862` | `0.3808` | `0.0055` |
| 15 | `ORDERING_BIC8` | `ORDERING_TOKENS` | `0.0944` | `0.0893` | `0.0051` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0903` | `0.0128` |
| 2 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0877` | `0.0084` |
| 3 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1915` | `0.0081` |
| 4 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1907` | `0.0077` |
| 5 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6233` | `0.0058` |
| 6 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5624` | `0.0045` |
| 7 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0592` | `0.0044` |
| 8 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5388` | `0.0039` |
| 9 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0447` | `0.0037` |
| 10 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.8901` | `0.0031` |
| 11 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0114` | `0.0084` | `0.0030` |
| 12 | `END_SWAP` | `B_CC` | `0.0034` | `0.0005` | `0.0030` |
| 13 | `O_IS_IBAN` | `O_TEXT_STYLE` | `0.0049` | `0.0073` | `0.0024` |
| 14 | `O_TEXT_STYLE` | `O_IS_IBAN` | `0.0050` | `0.0074` | `0.0023` |
| 15 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1207` | `0.0023` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,027 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=413,452 gen=413,034 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73557` | distinct ref=617,247 gen=616,663 |
| 4 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05351` | distinct ref=6,716 gen=6,731 |
| 5 | `ORDERING_BIC8` | `ref_categorical` | `0.05176` | distinct ref=6,958 gen=6,945 |
| 6 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.05129` | base_metric |
| 7 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.05017` | tag_length |
| 8 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04676` | base_metric |
| 9 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.04619` | base_metric |
| 10 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.04560` | tag_length |
| 11 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04065` | tag_length |
| 12 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.04041` | base_metric |
| 13 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03799` | base_metric |
| 14 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.03731` | base_metric |
| 15 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.03727` | base_metric |
| 16 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.03697` | base_metric |
| 17 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.03675` | base_metric |
| 18 | `graph_endpoint.out_w` | `graph` | `0.03584` | log_40bins |
| 19 | `graph_hop.in_unw` | `graph` | `0.03447` | log_40bins |
| 20 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.03318` | base_metric |
| 21 | `graph_hop.in_w` | `graph` | `0.03054` | log_40bins |
| 22 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02973` | base_metric |
| 23 | `graph_hop.out_unw` | `graph` | `0.02944` | log_40bins |
| 24 | `graph_endpoint.in_unw` | `graph` | `0.02937` | log_40bins |
| 25 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.02894` | base_metric |
| 26 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02885` | tag_length |
| 27 | `graph_hop.out_w` | `graph` | `0.02847` | log_40bins |
| 28 | `graph_endpoint.out_unw` | `graph` | `0.02660` | log_40bins |
| 29 | `ORDERING_TOKENS.tag_count[chr]` | `tokens_tag_count` | `0.02601` | per_row_count |
| 30 | `graph_endpoint.in_w` | `graph` | `0.02520` | log_40bins |
| 31 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.02515` | base_metric |
| 32 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.02476` | base_metric |
| 33 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.02471` | tag_length |
| 34 | `ORDERING_TOKENS.tag_count` | `text_metric` | `0.02406` | base_metric |
| 35 | `ORDERING_TOKENS.space_count` | `text_metric` | `0.02392` | base_metric |
| 36 | `ORDERING_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.02355` | tag_length |
| 37 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.02288` | tag_length |
| 38 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.02249` | tag_length |
| 39 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.02158` | tag_length |
| 40 | `ORDERING_TOKENS.tag_count[line_break]` | `tokens_tag_count` | `0.02153` | per_row_count |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
