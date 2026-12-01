# Local Scorer Report: `abl_swaps_mask`

- **Target:** `C:/Users/Chee/AppData/Local/Temp/claude/54d471a26ce2280b/4d7005b7-aebd-4811-b4a9-be0b4937e12b/scratchpad/ablate/sub/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.23 / 100** (composite distance `0.01769`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.03063` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01082` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00182` (max `0.0400`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.03496` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00846` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,002 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 413,045 |
| `BIC8_PATH` | `0.73197` | `0.00880` | 617,247 | 598,188 |
| `CONTINUITY_QFLAG` | `0.19870` | `0.19870` | 2 | 1 |
| `BENEFICIARY_BIC8` | `0.05309` | `0.00928` | 6,716 | 6,716 |
| `ORDERING_BIC8` | `0.05169` | `0.00868` | 6,958 | 6,933 |
| `CURRENCY_CODE` | `0.00968` | `0.00968` | 155 | 152 |
| `CURRENCY_CONVERSION_COUNT` | `0.00340` | `0.00340` | 14 | 13 |
| `PARTICIPANT_COUNT` | `0.00266` | `0.00266` | 15 | 15 |
| `TRANSACTION_TYPE_CODE` | `0.00113` | `0.00113` | 3 | 3 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00069` | `0.00069` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00060` | `0.00060` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,416 | 348,975 | 310,164 | 49/50 | `0.0895` | `0.0628` | `0.0359` | `0.0266` | `0.0426` |
| `hop` (top-50 edges: 42/50) | 7,505 | 7,515 | 563,707 | 583,899 | 50/50 | `0.0295` | `0.0347` | `0.0368` | `0.0351` | `0.0062` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `CONTINUITY_QFLAG` | `PARTICIPANT_COUNT` | `0.0400` | `0.0000` | `0.0400` |
| 2 | `CURRENCY_CODE` | `ORDERING_BIC8` | `0.3411` | `0.3774` | `0.0363` |
| 3 | `CONTINUITY_QFLAG` | `CURRENCY_CONVERSION_COUNT` | `0.0330` | `0.0000` | `0.0330` |
| 4 | `ORDERING_BIC8` | `CURRENCY_CODE` | `0.3102` | `0.3421` | `0.0319` |
| 5 | `CONTINUITY_QFLAG` | `TRANSACTION_TYPE_CODE` | `0.0308` | `0.0000` | `0.0308` |
| 6 | `ORDERING_ACCOUNT` | `CURRENCY_CODE` | `0.2459` | `0.2737` | `0.0279` |
| 7 | `BIC8_PATH` | `BENEFICIARY_BIC8` | `0.3862` | `0.4111` | `0.0249` |
| 8 | `BIC8_PATH` | `ORDERING_BIC8` | `0.2827` | `0.3025` | `0.0198` |
| 9 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6302` | `0.0148` |
| 10 | `CURRENCY_CODE` | `ORDERING_ACCOUNT` | `0.0938` | `0.1078` | `0.0140` |
| 11 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0829` | `0.0132` |
| 12 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0801` | `0.0929` | `0.0127` |
| 13 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0767` | `0.0889` | `0.0122` |
| 14 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2249` | `0.0114` |
| 15 | `CONTINUITY_QFLAG` | `BIC8_PATH` | `0.0106` | `0.0000` | `0.0106` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `CONTINUITY_QFLAG` | `HAS_ELLIPSIS` | `1.0000` | `0.0000` | `1.0000` |
| 2 | `HAS_ELLIPSIS` | `CONTINUITY_QFLAG` | `1.0000` | `0.0000` | `1.0000` |
| 3 | `O_IS_IBAN` | `H1_CC` | `0.8309` | `1.0000` | `0.1691` |
| 4 | `B_IS_IBAN` | `HLAST_CC` | `0.8314` | `1.0000` | `0.1686` |
| 5 | `HLAST_CC` | `B_CC` | `0.9014` | `1.0000` | `0.0986` |
| 6 | `B_CC` | `HLAST_CC` | `0.9018` | `1.0000` | `0.0982` |
| 7 | `O_CC` | `H1_CC` | `0.9031` | `1.0000` | `0.0969` |
| 8 | `H1_CC` | `O_CC` | `0.9032` | `1.0000` | `0.0968` |
| 9 | `O_IS_IBAN` | `CURRENCY_CODE` | `0.5967` | `0.6916` | `0.0948` |
| 10 | `CURRENCY_CODE` | `O_CC` | `0.8067` | `0.8903` | `0.0836` |
| 11 | `O_CC` | `CURRENCY_CODE` | `0.5968` | `0.6573` | `0.0605` |
| 12 | `CONTINUITY_QFLAG` | `PARTICIPANT_COUNT` | `0.0400` | `0.0000` | `0.0400` |
| 13 | `HAS_ELLIPSIS` | `PARTICIPANT_COUNT` | `0.0400` | `0.0000` | `0.0400` |
| 14 | `CONTINUITY_QFLAG` | `CURRENCY_CONVERSION_COUNT` | `0.0330` | `0.0000` | `0.0330` |
| 15 | `HAS_ELLIPSIS` | `CURRENCY_CONVERSION_COUNT` | `0.0330` | `0.0000` | `0.0330` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,002 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=413,045 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73197` | distinct ref=617,247 gen=598,188 |
| 4 | `CONTINUITY_QFLAG` | `ref_categorical` | `0.19870` | distinct ref=2 gen=1 |
| 5 | `BIC8_PATH.has_ellipsis` | `path_struct` | `0.19870` | discrete |
| 6 | `BIC8_PATH.start_swap` | `path_struct` | `0.15994` | discrete |
| 7 | `BIC8_PATH.end_swap` | `path_struct` | `0.15972` | discrete |
| 8 | `graph_endpoint.out_unw` | `graph` | `0.08952` | log_40bins |
| 9 | `graph_endpoint.in_unw` | `graph` | `0.06276` | log_40bins |
| 10 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05506` | base_metric |
| 11 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05309` | distinct ref=6,716 gen=6,716 |
| 12 | `ORDERING_BIC8` | `ref_categorical` | `0.05169` | distinct ref=6,958 gen=6,933 |
| 13 | `graph_endpoint.edge_w` | `graph` | `0.04262` | log_40bins |
| 14 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03984` | base_metric |
| 15 | `graph_hop.out_w` | `graph` | `0.03681` | log_40bins |
| 16 | `graph_endpoint.out_w` | `graph` | `0.03591` | log_40bins |
| 17 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.03539` | base_metric |
| 18 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.03516` | base_metric |
| 19 | `graph_hop.in_w` | `graph` | `0.03508` | log_40bins |
| 20 | `graph_hop.in_unw` | `graph` | `0.03465` | log_40bins |
| 21 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03439` | tag_length |
| 22 | `BIC8_PATH.hop_count` | `path_struct` | `0.03409` | discrete |
| 23 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.03317` | base_metric |
| 24 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03202` | tag_length |
| 25 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.03121` | base_metric |
| 26 | `graph_hop.out_unw` | `graph` | `0.02950` | log_40bins |
| 27 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.02802` | tag_length |
| 28 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02760` | tag_length |
| 29 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02720` | base_metric |
| 30 | `graph_endpoint.in_w` | `graph` | `0.02655` | log_40bins |
| 31 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02405` | base_metric |
| 32 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02195` | tag_length |
| 33 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.02008` | tag_length |
| 34 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 35 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01922` | tag_length |
| 36 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01894` | tag_length |
| 37 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.01862` | base_metric |
| 38 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01842` | tag_length |
| 39 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.01755` | base_metric |
| 40 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.01747` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
