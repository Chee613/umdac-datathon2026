# Local Scorer Report: `phase5_v22`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.88 / 100** (composite distance `0.01124`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00935` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01470` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00080` (max `0.0179`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.03017` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00031` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,042 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22414` | 413,452 | 413,189 |
| `BIC8_PATH` | `0.72678` | `0.00770` | 617,247 | 635,422 |
| `ORDERING_BIC8` | `0.05296` | `0.00871` | 6,958 | 6,957 |
| `BENEFICIARY_BIC8` | `0.05086` | `0.00779` | 6,716 | 6,803 |
| `CURRENCY_CODE` | `0.00959` | `0.00959` | 155 | 152 |
| `CURRENCY_CONVERSION_COUNT` | `0.00286` | `0.00286` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00268` | `0.00268` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00059` | `0.00059` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00056` | `0.00056` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00024` | `0.00024` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00005` | `0.00005` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,520 | 348,975 | 379,213 | 49/50 | `0.0423` | `0.0453` | `0.0350` | `0.0318` | `0.0394` |
| `hop` (top-50 edges: 44/50) | 7,505 | 7,565 | 563,707 | 575,551 | 49/50 | `0.0304` | `0.0262` | `0.0301` | `0.0324` | `0.0090` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6333` | `0.0179` |
| 2 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0874` | `0.0157` |
| 3 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2281` | `0.0145` |
| 4 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1093` | `0.0131` |
| 5 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0715` | `0.0831` | `0.0116` |
| 6 | `ANOMALY_TYPE` | `ORDERING_ACCOUNT` | `0.0259` | `0.0368` | `0.0109` |
| 7 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.3333` | `0.0105` |
| 8 | `ORDERING_ACCOUNT` | `BENEFICIARY_BIC8` | `0.0591` | `0.0517` | `0.0074` |
| 9 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0200` | `0.0067` |
| 10 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6238` | `0.0062` |
| 11 | `ANOMALY_TYPE` | `BENEFICIARY_BIC8` | `0.0734` | `0.0792` | `0.0058` |
| 12 | `ANOMALY_TYPE` | `EPOCH_SECONDS` | `0.0076` | `0.0134` | `0.0058` |
| 13 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0478` | `0.0536` | `0.0058` |
| 14 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0767` | `0.0823` | `0.0055` |
| 15 | `ORDERING_TYPE` | `ORDERING_TOKENS` | `0.0271` | `0.0218` | `0.0052` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0874` | `0.0157` |
| 2 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1093` | `0.0131` |
| 3 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6238` | `0.0062` |
| 4 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5621` | `0.0042` |
| 5 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5388` | `0.0040` |
| 6 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1874` | `0.0040` |
| 7 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.8908` | `0.0038` |
| 8 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1867` | `0.0036` |
| 9 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1199` | `0.0031` |
| 10 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1191` | `0.0031` |
| 11 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0605` | `0.0031` |
| 12 | `CURRENCY_CODE` | `O_CC` | `0.8067` | `0.8096` | `0.0028` |
| 13 | `END_SWAP` | `B_CC` | `0.0034` | `0.0007` | `0.0027` |
| 14 | `H1_CC` | `CURRENCY_CODE` | `0.6563` | `0.6585` | `0.0022` |
| 15 | `TRANSACTION_TYPE_CODE` | `TOTAL_DURATION` | `0.0506` | `0.0523` | `0.0017` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,042 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=413,452 gen=413,189 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.72678` | distinct ref=617,247 gen=635,422 |
| 4 | `ORDERING_BIC8` | `ref_categorical` | `0.05296` | distinct ref=6,958 gen=6,957 |
| 5 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.05186` | base_metric |
| 6 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05086` | distinct ref=6,716 gen=6,803 |
| 7 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.05054` | tag_length |
| 8 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04783` | base_metric |
| 9 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.04618` | base_metric |
| 10 | `graph_endpoint.in_unw` | `graph` | `0.04533` | log_40bins |
| 11 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.04431` | base_metric |
| 12 | `graph_endpoint.out_unw` | `graph` | `0.04227` | log_40bins |
| 13 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.04092` | base_metric |
| 14 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04073` | tag_length |
| 15 | `graph_endpoint.edge_w` | `graph` | `0.03944` | log_40bins |
| 16 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.03773` | base_metric |
| 17 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.03644` | base_metric |
| 18 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.03608` | base_metric |
| 19 | `graph_endpoint.out_w` | `graph` | `0.03499` | log_40bins |
| 20 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03456` | base_metric |
| 21 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.03409` | tag_length |
| 22 | `graph_hop.in_w` | `graph` | `0.03243` | log_40bins |
| 23 | `graph_endpoint.in_w` | `graph` | `0.03182` | log_40bins |
| 24 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.03156` | base_metric |
| 25 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.03109` | base_metric |
| 26 | `graph_hop.out_unw` | `graph` | `0.03044` | log_40bins |
| 27 | `graph_hop.out_w` | `graph` | `0.03011` | log_40bins |
| 28 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02861` | tag_length |
| 29 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.02766` | base_metric |
| 30 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.02654` | tag_length |
| 31 | `graph_hop.in_unw` | `graph` | `0.02617` | log_40bins |
| 32 | `ORDERING_TOKENS.tag_count[chr]` | `tokens_tag_count` | `0.02499` | per_row_count |
| 33 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.02442` | base_metric |
| 34 | `ORDERING_TOKENS.space_count` | `text_metric` | `0.02407` | base_metric |
| 35 | `ORDERING_TOKENS.tag_count` | `text_metric` | `0.02392` | base_metric |
| 36 | `ORDERING_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.02309` | tag_length |
| 37 | `ORDERING_TOKENS.tag_count[separator]` | `tokens_tag_count` | `0.02267` | per_row_count |
| 38 | `ORDERING_TOKENS.tag_count[line_break]` | `tokens_tag_count` | `0.02223` | per_row_count |
| 39 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.02211` | base_metric |
| 40 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.02115` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
