# Local Scorer Report: `abl_hops`

- **Target:** `C:/Users/Chee/AppData/Local/Temp/claude/54d471a26ce2280b/4d7005b7-aebd-4811-b4a9-be0b4937e12b/scratchpad/ablate/sub/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.47 / 100** (composite distance `0.01531`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.02822` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01086` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00153` (max `0.0493`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02449` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00098` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,035 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22414` | 413,452 | 413,089 |
| `BIC8_PATH` | `0.75554` | `0.01423` | 617,247 | 667,296 |
| `PARTICIPANT_COUNT` | `0.11538` | `0.11538` | 15 | 8 |
| `CURRENCY_CONVERSION_COUNT` | `0.09431` | `0.09431` | 14 | 8 |
| `TRANSACTION_TYPE_CODE` | `0.06391` | `0.06391` | 3 | 3 |
| `BENEFICIARY_BIC8` | `0.05355` | `0.00912` | 6,716 | 6,731 |
| `ORDERING_BIC8` | `0.05176` | `0.00845` | 6,958 | 6,945 |
| `CURRENCY_CODE` | `0.00945` | `0.00945` | 155 | 153 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00062` | `0.00062` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00030` | `0.00030` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00001` | `0.00001` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,440 | 348,975 | 349,920 | 49/50 | `0.0276` | `0.0297` | `0.0359` | `0.0264` | `0.0053` |
| `hop` (top-50 edges: 40/50) | 7,505 | 7,499 | 563,707 | 582,749 | 49/50 | `0.0322` | `0.0310` | `0.0261` | `0.0318` | `0.0078` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `PARTICIPANT_COUNT` | `TRANSACTION_TYPE_CODE` | `0.6330` | `0.6824` | `0.0493` |
| 2 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5100` | `0.0479` |
| 3 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.5935` | `0.0241` |
| 4 | `TRANSACTION_TYPE_CODE` | `PARTICIPANT_COUNT` | `0.8353` | `0.8153` | `0.0200` |
| 5 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5154` | `0.0194` |
| 6 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0879` | `0.0152` |
| 7 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6305` | `0.0151` |
| 8 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2280` | `0.0145` |
| 9 | `BIC8_PATH` | `PARTICIPANT_COUNT` | `0.0496` | `0.0621` | `0.0124` |
| 10 | `BIC8_PATH` | `TRANSACTION_TYPE_CODE` | `0.0496` | `0.0621` | `0.0124` |
| 11 | `CONTINUITY_QFLAG` | `CURRENCY_CONVERSION_COUNT` | `0.0330` | `0.0221` | `0.0109` |
| 12 | `CONTINUITY_QFLAG` | `PARTICIPANT_COUNT` | `0.0400` | `0.0292` | `0.0107` |
| 13 | `BIC8_PATH` | `CURRENCY_CONVERSION_COUNT` | `0.0835` | `0.0921` | `0.0086` |
| 14 | `BIC8_PATH` | `BENEFICIARY_BIC8` | `0.3862` | `0.3776` | `0.0086` |
| 15 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3512` | `0.0080` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `PARTICIPANT_COUNT` | `TRANSACTION_TYPE_CODE` | `0.6330` | `0.6824` | `0.0493` |
| 2 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5100` | `0.0479` |
| 3 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.5935` | `0.0241` |
| 4 | `TRANSACTION_TYPE_CODE` | `PARTICIPANT_COUNT` | `0.8353` | `0.8153` | `0.0200` |
| 5 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5154` | `0.0194` |
| 6 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0879` | `0.0152` |
| 7 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1116` | `0.0115` |
| 8 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1945` | `0.0114` |
| 9 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1108` | `0.0114` |
| 10 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1947` | `0.0113` |
| 11 | `CONTINUITY_QFLAG` | `CURRENCY_CONVERSION_COUNT` | `0.0330` | `0.0221` | `0.0109` |
| 12 | `HAS_ELLIPSIS` | `CURRENCY_CONVERSION_COUNT` | `0.0330` | `0.0221` | `0.0109` |
| 13 | `CONTINUITY_QFLAG` | `PARTICIPANT_COUNT` | `0.0400` | `0.0292` | `0.0107` |
| 14 | `HAS_ELLIPSIS` | `PARTICIPANT_COUNT` | `0.0400` | `0.0292` | `0.0107` |
| 15 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0190` | `0.0124` | `0.0066` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,035 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=413,452 gen=413,089 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.75554` | distinct ref=617,247 gen=667,296 |
| 4 | `PARTICIPANT_COUNT` | `ref_categorical` | `0.11538` | distinct ref=15 gen=8 |
| 5 | `BIC8_PATH.hop_count` | `path_struct` | `0.10290` | discrete |
| 6 | `CURRENCY_CONVERSION_COUNT` | `ref_categorical` | `0.09431` | distinct ref=14 gen=8 |
| 7 | `TRANSACTION_TYPE_CODE` | `ref_categorical` | `0.06391` | distinct ref=3 gen=3 |
| 8 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05355` | distinct ref=6,716 gen=6,731 |
| 9 | `ORDERING_BIC8` | `ref_categorical` | `0.05176` | distinct ref=6,958 gen=6,945 |
| 10 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05119` | base_metric |
| 11 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.04108` | base_metric |
| 12 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03615` | tag_length |
| 13 | `graph_endpoint.out_w` | `graph` | `0.03593` | log_40bins |
| 14 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.03450` | base_metric |
| 15 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.03397` | base_metric |
| 16 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03332` | tag_length |
| 17 | `graph_hop.out_unw` | `graph` | `0.03222` | log_40bins |
| 18 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.03190` | base_metric |
| 19 | `graph_hop.in_w` | `graph` | `0.03179` | log_40bins |
| 20 | `graph_hop.in_unw` | `graph` | `0.03103` | log_40bins |
| 21 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.02997` | base_metric |
| 22 | `graph_endpoint.in_unw` | `graph` | `0.02974` | log_40bins |
| 23 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.02960` | tag_length |
| 24 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02875` | tag_length |
| 25 | `graph_endpoint.out_unw` | `graph` | `0.02758` | log_40bins |
| 26 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02662` | base_metric |
| 27 | `graph_endpoint.in_w` | `graph` | `0.02639` | log_40bins |
| 28 | `graph_hop.out_w` | `graph` | `0.02611` | log_40bins |
| 29 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02483` | base_metric |
| 30 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.02350` | tag_length |
| 31 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02286` | tag_length |
| 32 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 33 | `graph_hop.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 34 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01939` | tag_length |
| 35 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.01882` | base_metric |
| 36 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01812` | tag_length |
| 37 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.01758` | base_metric |
| 38 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01734` | tag_length |
| 39 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.01708` | base_metric |
| 40 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01699` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
