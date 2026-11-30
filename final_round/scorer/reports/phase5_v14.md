# Local Scorer Report: `phase5_v14`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.88 / 100** (composite distance `0.01121`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00974` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01710` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00075` (max `0.0230`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02529` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00043` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 148,915 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22414` | 413,452 | 412,911 |
| `BIC8_PATH` | `0.73605` | `0.00833` | 617,247 | 612,697 |
| `BENEFICIARY_BIC8` | `0.05469` | `0.00958` | 6,716 | 6,703 |
| `ORDERING_BIC8` | `0.05328` | `0.00892` | 6,958 | 6,950 |
| `CURRENCY_CODE` | `0.00973` | `0.00973` | 155 | 153 |
| `PARTICIPANT_COUNT` | `0.00268` | `0.00268` | 15 | 15 |
| `CURRENCY_CONVERSION_COUNT` | `0.00251` | `0.00251` | 14 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `CONTINUITY_QFLAG` | `0.00056` | `0.00056` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00035` | `0.00035` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00034` | `0.00034` | 3 | 3 |
| `ORDERING_TYPE` | `0.00031` | `0.00031` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,461 | 348,975 | 343,890 | 49/50 | `0.0286` | `0.0260` | `0.0354` | `0.0295` | `0.0089` |
| `hop` (top-50 edges: 42/50) | 7,505 | 7,513 | 563,707 | 561,244 | 48/50 | `0.0270` | `0.0324` | `0.0203` | `0.0306` | `0.0048` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.3008` | `0.0230` |
| 2 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1163` | `0.0201` |
| 3 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6323` | `0.0169` |
| 4 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.3273` | `0.0165` |
| 5 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2262` | `0.0127` |
| 6 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0478` | `0.0556` | `0.0078` |
| 7 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3510` | `0.0063` |
| 8 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6236` | `0.0060` |
| 9 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3392` | `0.0057` |
| 10 | `ANOMALY_TYPE` | `EPOCH_SECONDS` | `0.0076` | `0.0131` | `0.0055` |
| 11 | `ORDERING_TYPE` | `ORDERING_TOKENS` | `0.0271` | `0.0219` | `0.0052` |
| 12 | `BIC8_PATH` | `BENEFICIARY_ACCOUNT` | `0.0741` | `0.0792` | `0.0051` |
| 13 | `ORDERING_DETAILS` | `ORDERING_ACCOUNT` | `0.1109` | `0.1060` | `0.0049` |
| 14 | `ORDERING_DETAILS` | `ORDERING_BIC8` | `0.0862` | `0.0812` | `0.0049` |
| 15 | `CURRENCY_CODE` | `ORDERING_ACCOUNT` | `0.0938` | `0.0986` | `0.0048` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1506` | `0.0275` |
| 2 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1467` | `0.0245` |
| 3 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1163` | `0.0201` |
| 4 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1946` | `0.0112` |
| 5 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1937` | `0.0107` |
| 6 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6236` | `0.0060` |
| 7 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0596` | `0.0040` |
| 8 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5619` | `0.0040` |
| 9 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.8905` | `0.0035` |
| 10 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5383` | `0.0035` |
| 11 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.1065` | `0.0034` |
| 12 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1172` | `0.0029` |
| 13 | `END_SWAP` | `B_CC` | `0.0034` | `0.0005` | `0.0029` |
| 14 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1353` | `0.0028` |
| 15 | `CURRENCY_CODE` | `O_CC` | `0.8067` | `0.8095` | `0.0028` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=148,915 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=413,452 gen=412,911 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73605` | distinct ref=617,247 gen=612,697 |
| 4 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.06758` | base_metric |
| 5 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.06349` | tag_length |
| 6 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05469` | distinct ref=6,716 gen=6,703 |
| 7 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.05391` | base_metric |
| 8 | `ORDERING_BIC8` | `ref_categorical` | `0.05328` | distinct ref=6,958 gen=6,950 |
| 9 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05204` | base_metric |
| 10 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.05098` | base_metric |
| 11 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04598` | tag_length |
| 12 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.04410` | tag_length |
| 13 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.04386` | tag_length |
| 14 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.04297` | base_metric |
| 15 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.04273` | base_metric |
| 16 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04214` | base_metric |
| 17 | `graph_hop.top50_node_miss` | `graph` | `0.04000` | overlap=48/50 |
| 18 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.03960` | tag_length |
| 19 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.03920` | tag_length |
| 20 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.03757` | tag_length |
| 21 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.03648` | base_metric |
| 22 | `graph_endpoint.out_w` | `graph` | `0.03538` | log_40bins |
| 23 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.03512` | base_metric |
| 24 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.03409` | base_metric |
| 25 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.03243` | base_metric |
| 26 | `graph_hop.in_unw` | `graph` | `0.03239` | log_40bins |
| 27 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.03187` | tag_length |
| 28 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.03079` | base_metric |
| 29 | `graph_hop.in_w` | `graph` | `0.03063` | log_40bins |
| 30 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.02955` | base_metric |
| 31 | `graph_endpoint.in_w` | `graph` | `0.02950` | log_40bins |
| 32 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.02907` | base_metric |
| 33 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.02902` | base_metric |
| 34 | `graph_endpoint.out_unw` | `graph` | `0.02857` | log_40bins |
| 35 | `ORDERING_TOKENS.space_count` | `text_metric` | `0.02789` | base_metric |
| 36 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.02787` | tag_length |
| 37 | `graph_hop.out_unw` | `graph` | `0.02699` | log_40bins |
| 38 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.02683` | tag_length |
| 39 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.02620` | tag_length |
| 40 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.02616` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
