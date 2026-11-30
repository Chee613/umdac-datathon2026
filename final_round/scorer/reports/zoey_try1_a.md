# Local Scorer Report: `zoey_try1_a`

- **Target:** `scratch/zoey_eval/pkg/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.05 / 100** (composite distance `0.00953`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01002` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01133` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00089` (max `0.0182`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02285` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00042` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `0.99443` | `0.22195` | 413,452 | 418,560 |
| `ORDERING_ACCOUNT` | `0.98972` | `0.26191` | 150,631 | 149,033 |
| `BIC8_PATH` | `0.73549` | `0.00876` | 617,247 | 616,666 |
| `BENEFICIARY_BIC8` | `0.05431` | `0.01028` | 6,716 | 6,752 |
| `ORDERING_BIC8` | `0.05176` | `0.00843` | 6,958 | 6,944 |
| `CURRENCY_CODE` | `0.00934` | `0.00934` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00325` | `0.00325` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00271` | `0.00271` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00032` | `0.00032` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00016` | `0.00016` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00009` | `0.00009` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00007` | `0.00007` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,442 | 348,975 | 351,425 | 49/50 | `0.0300` | `0.0328` | `0.0355` | `0.0287` | `0.0057` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,479 | 563,707 | 565,081 | 50/50 | `0.0302` | `0.0320` | `0.0272` | `0.0276` | `0.0045` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.3255` | `0.0182` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6301` | `0.0147` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0918` | `0.0113` |
| 4 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5758` | `0.5859` | `0.0101` |
| 5 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2234` | `0.0099` |
| 6 | `BIC8_PATH` | `BENEFICIARY_ACCOUNT` | `0.0741` | `0.0649` | `0.0092` |
| 7 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0181` | `0.0086` |
| 8 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0767` | `0.0852` | `0.0084` |
| 9 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3412` | `0.0077` |
| 10 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3515` | `0.0068` |
| 11 | `ANOMALY_TYPE` | `EPOCH_SECONDS` | `0.0076` | `0.0144` | `0.0068` |
| 12 | `BENEFICIARY_BIC8` | `BENEFICIARY_ACCOUNT` | `0.1395` | `0.1460` | `0.0065` |
| 13 | `BENEFICIARY_ACCOUNT` | `ORDERING_BIC8` | `0.0538` | `0.0475` | `0.0062` |
| 14 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0190` | `0.0252` | `0.0062` |
| 15 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3492` | `0.0060` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.2140` | `0.0306` |
| 2 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.2129` | `0.0299` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0918` | `0.0113` |
| 4 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0190` | `0.0252` | `0.0062` |
| 5 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6235` | `0.0059` |
| 6 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5625` | `0.0046` |
| 7 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0593` | `0.0043` |
| 8 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5388` | `0.0040` |
| 9 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1191` | `0.0040` |
| 10 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.8907` | `0.0037` |
| 11 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0438` | `0.0029` |
| 12 | `CURRENCY_CODE` | `O_CC` | `0.8067` | `0.8096` | `0.0029` |
| 13 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1195` | `0.0028` |
| 14 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1353` | `0.0028` |
| 15 | `B_CC` | `HLAST_CC` | `0.9018` | `0.8991` | `0.0027` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99443` | distinct ref=413,452 gen=418,560 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.98972` | distinct ref=150,631 gen=149,033 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73549` | distinct ref=617,247 gen=616,666 |
| 4 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05431` | distinct ref=6,716 gen=6,752 |
| 5 | `ORDERING_BIC8` | `ref_categorical` | `0.05176` | distinct ref=6,958 gen=6,944 |
| 6 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.04730` | base_metric |
| 7 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04550` | base_metric |
| 8 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.04355` | base_metric |
| 9 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04337` | tag_length |
| 10 | `graph_endpoint.out_w` | `graph` | `0.03552` | log_40bins |
| 11 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.03518` | base_metric |
| 12 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.03501` | base_metric |
| 13 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.03277` | base_metric |
| 14 | `graph_endpoint.in_unw` | `graph` | `0.03276` | log_40bins |
| 15 | `graph_hop.in_unw` | `graph` | `0.03201` | log_40bins |
| 16 | `BENEFICIARY_ACCOUNT.tx_per_acct` | `account_struct` | `0.03155` | distinct ref=413,452 gen=418,560 |
| 17 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.03105` | base_metric |
| 18 | `graph_hop.out_unw` | `graph` | `0.03016` | log_40bins |
| 19 | `graph_endpoint.out_unw` | `graph` | `0.02995` | log_40bins |
| 20 | `graph_endpoint.in_w` | `graph` | `0.02866` | log_40bins |
| 21 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02857` | tag_length |
| 22 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02787` | base_metric |
| 23 | `graph_hop.in_w` | `graph` | `0.02764` | log_40bins |
| 24 | `graph_hop.out_w` | `graph` | `0.02724` | log_40bins |
| 25 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.02590` | tag_length |
| 26 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02474` | base_metric |
| 27 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02408` | tag_length |
| 28 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.02376` | base_metric |
| 29 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.02310` | tag_length |
| 30 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.02294` | base_metric |
| 31 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02205` | tag_length |
| 32 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 33 | `ORDERING_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.01730` | tag_length |
| 34 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01722` | tag_length |
| 35 | `BENEFICIARY_ACCOUNT.digit_count` | `account_struct` | `0.01701` | discrete |
| 36 | `ORDERING_TOKENS.tag_count` | `text_metric` | `0.01673` | base_metric |
| 37 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.01665` | base_metric |
| 38 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01661` | tag_length |
| 39 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01630` | base_metric |
| 40 | `BENEFICIARY_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.01545` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
