# Local Scorer Report: `team_champion_holdoutB`

- **Target:** `C:/Users/yongj/AppData/Local/Temp/claude/99a1860c2bee15a1/9dbffef8-0002-4f23-8d05-e3984d790b1c/scratchpad/champion/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.10 / 100** (composite distance `0.00904`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00934` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01178` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00078` (max `0.0141`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02039` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00043` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22315` | 414,431 | 412,991 |
| `ORDERING_ACCOUNT` | `1.00000` | `0.26396` | 150,591 | 149,046 |
| `BIC8_PATH` | `0.73524` | `0.00908` | 616,097 | 616,696 |
| `BENEFICIARY_BIC8` | `0.05318` | `0.00952` | 6,724 | 6,731 |
| `ORDERING_BIC8` | `0.05222` | `0.00801` | 6,932 | 6,945 |
| `CURRENCY_CODE` | `0.00910` | `0.00910` | 153 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00256` | `0.00256` | 13 | 15 |
| `PARTICIPANT_COUNT` | `0.00198` | `0.00198` | 14 | 15 |
| `ANOMALY_TYPE` | `0.00062` | `0.00062` | 7 | 7 |
| `TRANSACTION_TYPE_CODE` | `0.00035` | `0.00035` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00029` | `0.00029` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00007` | `0.00007` | 2 | 2 |
| `ORDERING_TYPE` | `0.00005` | `0.00005` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,439 | 7,440 | 348,390 | 349,918 | 50/50 | `0.0329` | `0.0359` | `0.0251` | `0.0307` | `0.0053` |
| `hop` (top-50 edges: 45/50) | 7,522 | 7,480 | 562,706 | 565,093 | 50/50 | `0.0332` | `0.0267` | `0.0299` | `0.0209` | `0.0040` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3416` | `0.3275` | `0.0141` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6179` | `0.6314` | `0.0134` |
| 3 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2140` | `0.2239` | `0.0099` |
| 4 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3426` | `0.3524` | `0.0098` |
| 5 | `BIC8_PATH` | `ORDERING_BIC8` | `0.3017` | `0.2920` | `0.0097` |
| 6 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0705` | `0.0798` | `0.0093` |
| 7 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3548` | `0.3626` | `0.0078` |
| 8 | `BIC8_PATH` | `BENEFICIARY_ACCOUNT` | `0.0792` | `0.0729` | `0.0063` |
| 9 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0469` | `0.0531` | `0.0062` |
| 10 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6175` | `0.6235` | `0.0060` |
| 11 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3337` | `0.3395` | `0.0059` |
| 12 | `BIC8_PATH` | `CURRENCY_CODE` | `0.2921` | `0.2979` | `0.0057` |
| 13 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0264` | `0.0209` | `0.0056` |
| 14 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0940` | `0.0995` | `0.0056` |
| 15 | `ANOMALY_TYPE` | `ORDERING_ACCOUNT` | `0.0244` | `0.0294` | `0.0050` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `H1_CC` | `0.1105` | `0.1336` | `0.0231` |
| 2 | `ANOMALY_TYPE` | `O_CC` | `0.1118` | `0.1337` | `0.0219` |
| 3 | `ANOMALY_TYPE` | `B_CC` | `0.2024` | `0.1921` | `0.0102` |
| 4 | `ANOMALY_TYPE` | `HLAST_CC` | `0.2009` | `0.1919` | `0.0089` |
| 5 | `O_TEXT_STYLE` | `O_CC` | `0.1324` | `0.1391` | `0.0067` |
| 6 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0406` | `0.0469` | `0.0064` |
| 7 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1203` | `0.0060` |
| 8 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6175` | `0.6235` | `0.0060` |
| 9 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0940` | `0.0995` | `0.0056` |
| 10 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0966` | `0.1013` | `0.0047` |
| 11 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5388` | `0.0040` |
| 12 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5584` | `0.5625` | `0.0040` |
| 13 | `CURRENCY_CODE` | `H1_CC` | `0.8877` | `0.8907` | `0.0030` |
| 14 | `ANOMALY_TYPE` | `CURRENCY_CONVERSION_COUNT` | `0.0076` | `0.0047` | `0.0028` |
| 15 | `END_SWAP` | `B_CC` | `0.0033` | `0.0005` | `0.0028` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=414,431 gen=412,991 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,591 gen=149,046 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73524` | distinct ref=616,097 gen=616,696 |
| 4 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05318` | distinct ref=6,724 gen=6,731 |
| 5 | `ORDERING_BIC8` | `ref_categorical` | `0.05222` | distinct ref=6,932 gen=6,945 |
| 6 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.04713` | base_metric |
| 7 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04408` | base_metric |
| 8 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04359` | tag_length |
| 9 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.04166` | base_metric |
| 10 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03752` | base_metric |
| 11 | `graph_endpoint.in_unw` | `graph` | `0.03593` | log_40bins |
| 12 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.03444` | base_metric |
| 13 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.03351` | base_metric |
| 14 | `graph_hop.out_unw` | `graph` | `0.03320` | log_40bins |
| 15 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.03310` | base_metric |
| 16 | `graph_endpoint.out_unw` | `graph` | `0.03287` | log_40bins |
| 17 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.03179` | tag_length |
| 18 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.03143` | base_metric |
| 19 | `graph_endpoint.in_w` | `graph` | `0.03075` | log_40bins |
| 20 | `graph_hop.out_w` | `graph` | `0.02992` | log_40bins |
| 21 | `BENEFICIARY_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `0.02902` | tag_length |
| 22 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02773` | tag_length |
| 23 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02769` | base_metric |
| 24 | `graph_hop.in_unw` | `graph` | `0.02670` | log_40bins |
| 25 | `graph_endpoint.out_w` | `graph` | `0.02513` | log_40bins |
| 26 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02463` | base_metric |
| 27 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.02417` | base_metric |
| 28 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02229` | tag_length |
| 29 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.02186` | tag_length |
| 30 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.02139` | tag_length |
| 31 | `graph_hop.in_w` | `graph` | `0.02090` | log_40bins |
| 32 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.01946` | base_metric |
| 33 | `ORDERING_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.01917` | tag_length |
| 34 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01902` | tag_length |
| 35 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01708` | tag_length |
| 36 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.01708` | tag_length |
| 37 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01647` | tag_length |
| 38 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01607` | base_metric |
| 39 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01592` | tag_length |
| 40 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.01584` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
