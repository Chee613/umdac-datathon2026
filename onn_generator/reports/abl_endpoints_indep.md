# Local Scorer Report: `abl_endpoints_indep`

- **Target:** `C:/Users/yongj/AppData/Local/Temp/claude/99a1860c2bee15a1/9dbffef8-0002-4f23-8d05-e3984d790b1c/scratchpad/variants\abl_endpoints_indep\output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **97.69 / 100** (composite distance `0.02306`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01475` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.02869` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00385` (max `0.1250`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.06873` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00229` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26438` | 149,971 | 150,486 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22319` | 414,097 | 417,964 |
| `BIC8_PATH` | `0.88877` | `0.12765` | 615,256 | 794,061 |
| `ORDERING_BIC8` | `0.05167` | `0.00877` | 6,924 | 6,910 |
| `BENEFICIARY_BIC8` | `0.05121` | `0.00846` | 6,755 | 6,748 |
| `TRANSACTION_TYPE_CODE` | `0.04847` | `0.04847` | 3 | 3 |
| `CURRENCY_CONVERSION_COUNT` | `0.01741` | `0.01741` | 14 | 14 |
| `CURRENCY_CODE` | `0.00702` | `0.00702` | 153 | 153 |
| `PARTICIPANT_COUNT` | `0.00230` | `0.00230` | 15 | 14 |
| `ANOMALY_TYPE` | `0.00141` | `0.00141` | 7 | 7 |
| `CONTINUITY_QFLAG` | `0.00095` | `0.00095` | 2 | 2 |
| `ORDERING_TYPE` | `0.00059` | `0.00059` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00011` | `0.00011` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,456 | 7,434 | 348,077 | 586,848 | 49/50 | `0.1782` | `0.1275` | `0.0297` | `0.0237` | `0.1325` |
| `hop` (top-50 edges: 35/50) | 7,506 | 7,516 | 563,400 | 687,079 | 48/50 | `0.0936` | `0.0696` | `0.0365` | `0.0247` | `0.0487` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BIC8_PATH` | `ORDERING_BIC8` | `0.2919` | `0.4169` | `0.1250` |
| 2 | `BIC8_PATH` | `CURRENCY_CODE` | `0.2955` | `0.1777` | `0.1178` |
| 3 | `BIC8_PATH` | `ORDERING_ACCOUNT` | `0.0753` | `0.1506` | `0.0753` |
| 4 | `TRANSACTION_TYPE_CODE` | `PARTICIPANT_COUNT` | `0.8355` | `0.8869` | `0.0514` |
| 5 | `ORDERING_BIC8` | `BENEFICIARY_BIC8` | `0.0489` | `0.0071` | `0.0418` |
| 6 | `BENEFICIARY_BIC8` | `ORDERING_BIC8` | `0.0449` | `0.0066` | `0.0384` |
| 7 | `ORDERING_ACCOUNT` | `BENEFICIARY_BIC8` | `0.0572` | `0.0207` | `0.0365` |
| 8 | `CURRENCY_CODE` | `BENEFICIARY_BIC8` | `0.0386` | `0.0059` | `0.0327` |
| 9 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5585` | `0.5904` | `0.0319` |
| 10 | `CURRENCY_CODE` | `BIC8_PATH` | `0.0353` | `0.0070` | `0.0283` |
| 11 | `BENEFICIARY_ACCOUNT` | `ORDERING_BIC8` | `0.0543` | `0.0262` | `0.0281` |
| 12 | `BENEFICIARY_BIC8` | `CURRENCY_CODE` | `0.0322` | `0.0049` | `0.0273` |
| 13 | `BENEFICIARY_BIC8` | `BIC8_PATH` | `0.0378` | `0.0131` | `0.0247` |
| 14 | `BENEFICIARY_ACCOUNT` | `CURRENCY_CODE` | `0.0369` | `0.0139` | `0.0230` |
| 15 | `ANOMALY_TYPE` | `BENEFICIARY_TOKENS` | `0.0157` | `0.0371` | `0.0213` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.0298` | `0.1025` |
| 2 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.0268` | `0.0873` |
| 3 | `TRANSACTION_TYPE_CODE` | `PARTICIPANT_COUNT` | `0.8355` | `0.8869` | `0.0514` |
| 4 | `HLAST_CC` | `H1_CC` | `0.0394` | `0.0046` | `0.0348` |
| 5 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0070` | `0.0341` |
| 6 | `H1_CC` | `HLAST_CC` | `0.0375` | `0.0044` | `0.0331` |
| 7 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5585` | `0.5904` | `0.0319` |
| 8 | `HLAST_CC` | `O_CC` | `0.0364` | `0.0046` | `0.0318` |
| 9 | `B_CC` | `H1_CC` | `0.0364` | `0.0046` | `0.0318` |
| 10 | `O_CC` | `HLAST_CC` | `0.0347` | `0.0043` | `0.0303` |
| 11 | `H1_CC` | `B_CC` | `0.0346` | `0.0043` | `0.0303` |
| 12 | `CURRENCY_CODE` | `HLAST_CC` | `0.0348` | `0.0056` | `0.0292` |
| 13 | `B_CC` | `O_CC` | `0.0337` | `0.0045` | `0.0292` |
| 14 | `O_CC` | `B_CC` | `0.0321` | `0.0043` | `0.0277` |
| 15 | `CURRENCY_CODE` | `B_CC` | `0.0321` | `0.0055` | `0.0267` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=149,971 gen=150,486 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=414,097 gen=417,964 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.88877` | distinct ref=615,256 gen=794,061 |
| 4 | `graph_endpoint.out_unw` | `graph` | `0.17815` | log_40bins |
| 5 | `graph_endpoint.edge_w` | `graph` | `0.13254` | log_40bins |
| 6 | `graph_endpoint.in_unw` | `graph` | `0.12749` | log_40bins |
| 7 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.10532` | tag_length |
| 8 | `graph_hop.out_unw` | `graph` | `0.09361` | log_40bins |
| 9 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.07806` | tag_length |
| 10 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.07773` | base_metric |
| 11 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.07307` | base_metric |
| 12 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.07145` | tag_length |
| 13 | `graph_hop.in_unw` | `graph` | `0.06956` | log_40bins |
| 14 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.06614` | tag_length |
| 15 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.06191` | base_metric |
| 16 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.05792` | tag_length |
| 17 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05786` | tag_length |
| 18 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.05745` | base_metric |
| 19 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.05712` | base_metric |
| 20 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.05688` | base_metric |
| 21 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.05649` | base_metric |
| 22 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.05486` | tag_length |
| 23 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05473` | tag_length |
| 24 | `ORDERING_BIC8` | `ref_categorical` | `0.05167` | distinct ref=6,924 gen=6,910 |
| 25 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.05143` | tag_length |
| 26 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05128` | tag_length |
| 27 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05121` | distinct ref=6,755 gen=6,748 |
| 28 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05084` | tag_length |
| 29 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.05078` | base_metric |
| 30 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05063` | tag_length |
| 31 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.05051` | base_metric |
| 32 | `BENEFICIARY_DETAILS.tag_count` | `text_metric` | `0.05027` | base_metric |
| 33 | `graph_hop.edge_w` | `graph` | `0.04874` | log_40bins |
| 34 | `TRANSACTION_TYPE_CODE` | `ref_categorical` | `0.04847` | distinct ref=3 gen=3 |
| 35 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.04731` | tag_length |
| 36 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.04651` | base_metric |
| 37 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04622` | base_metric |
| 38 | `ORDERING_DETAILS.tag_count` | `text_metric` | `0.04480` | base_metric |
| 39 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.04477` | base_metric |
| 40 | `BENEFICIARY_TOKENS.tag_count[last_name]` | `tokens_tag_count` | `0.04386` | per_row_count |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
