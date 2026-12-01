# Local Scorer Report: `abl_duration`

- **Target:** `C:/Users/Chee/AppData/Local/Temp/claude/54d471a26ce2280b/4d7005b7-aebd-4811-b4a9-be0b4937e12b/scratchpad/ablate/sub/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.04 / 100** (composite distance `0.00958`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00949` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01066` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00255` (max `0.2172`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02204` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00135` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,083 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22414` | 413,452 | 413,155 |
| `BIC8_PATH` | `0.73547` | `0.00877` | 617,247 | 616,724 |
| `BENEFICIARY_BIC8` | `0.05356` | `0.00912` | 6,716 | 6,731 |
| `ORDERING_BIC8` | `0.05176` | `0.00845` | 6,958 | 6,945 |
| `CURRENCY_CODE` | `0.00924` | `0.00924` | 155 | 153 |
| `CURRENCY_CONVERSION_COUNT` | `0.00324` | `0.00324` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00271` | `0.00271` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `BENEFICIARY_TYPE` | `0.00050` | `0.00050` | 2 | 2 |
| `ORDERING_TYPE` | `0.00041` | `0.00041` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00015` | `0.00015` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00007` | `0.00007` | 3 | 3 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,440 | 348,975 | 349,955 | 49/50 | `0.0278` | `0.0306` | `0.0366` | `0.0255` | `0.0054` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,480 | 563,707 | 565,137 | 50/50 | `0.0301` | `0.0311` | `0.0274` | `0.0256` | `0.0045` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BIC8_PATH` | `TOTAL_DURATION` | `0.2230` | `0.0058` | `0.2172` |
| 2 | `TRANSACTION_TYPE_CODE` | `TOTAL_DURATION` | `0.0506` | `0.0000` | `0.0506` |
| 3 | `PARTICIPANT_COUNT` | `TOTAL_DURATION` | `0.0500` | `0.0001` | `0.0498` |
| 4 | `TOTAL_DURATION` | `ORDERING_BIC8` | `0.0494` | `0.0007` | `0.0486` |
| 5 | `TOTAL_DURATION` | `BENEFICIARY_BIC8` | `0.0441` | `0.0007` | `0.0434` |
| 6 | `ORDERING_BIC8` | `TOTAL_DURATION` | `0.0420` | `0.0006` | `0.0414` |
| 7 | `ORDERING_ACCOUNT` | `TOTAL_DURATION` | `0.0430` | `0.0018` | `0.0412` |
| 8 | `CURRENCY_CONVERSION_COUNT` | `TOTAL_DURATION` | `0.0356` | `0.0001` | `0.0355` |
| 9 | `BENEFICIARY_BIC8` | `TOTAL_DURATION` | `0.0345` | `0.0006` | `0.0339` |
| 10 | `TOTAL_DURATION` | `BIC8_PATH` | `0.0287` | `0.0007` | `0.0280` |
| 11 | `BENEFICIARY_ACCOUNT` | `TOTAL_DURATION` | `0.0246` | `0.0024` | `0.0222` |
| 12 | `TOTAL_DURATION` | `PARTICIPANT_COUNT` | `0.0200` | `0.0000` | `0.0199` |
| 13 | `TOTAL_DURATION` | `CURRENCY_CODE` | `0.0190` | `0.0006` | `0.0185` |
| 14 | `CURRENCY_CODE` | `TOTAL_DURATION` | `0.0178` | `0.0005` | `0.0173` |
| 15 | `TOTAL_DURATION` | `ORDERING_ACCOUNT` | `0.0176` | `0.0007` | `0.0168` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `TRANSACTION_TYPE_CODE` | `TOTAL_DURATION` | `0.0506` | `0.0000` | `0.0506` |
| 2 | `PARTICIPANT_COUNT` | `TOTAL_DURATION` | `0.0500` | `0.0001` | `0.0498` |
| 3 | `CURRENCY_CONVERSION_COUNT` | `TOTAL_DURATION` | `0.0356` | `0.0001` | `0.0355` |
| 4 | `TOTAL_DURATION` | `H1_CC` | `0.0333` | `0.0008` | `0.0325` |
| 5 | `TOTAL_DURATION` | `O_CC` | `0.0301` | `0.0008` | `0.0292` |
| 6 | `TOTAL_DURATION` | `HLAST_CC` | `0.0272` | `0.0008` | `0.0264` |
| 7 | `TOTAL_DURATION` | `B_CC` | `0.0248` | `0.0008` | `0.0240` |
| 8 | `H1_CC` | `TOTAL_DURATION` | `0.0231` | `0.0006` | `0.0225` |
| 9 | `O_CC` | `TOTAL_DURATION` | `0.0208` | `0.0006` | `0.0202` |
| 10 | `TOTAL_DURATION` | `PARTICIPANT_COUNT` | `0.0200` | `0.0000` | `0.0199` |
| 11 | `HLAST_CC` | `TOTAL_DURATION` | `0.0198` | `0.0006` | `0.0192` |
| 12 | `TOTAL_DURATION` | `CURRENCY_CODE` | `0.0190` | `0.0006` | `0.0185` |
| 13 | `B_CC` | `TOTAL_DURATION` | `0.0180` | `0.0006` | `0.0174` |
| 14 | `CURRENCY_CODE` | `TOTAL_DURATION` | `0.0178` | `0.0005` | `0.0173` |
| 15 | `TOTAL_DURATION` | `CURRENCY_CONVERSION_COUNT` | `0.0164` | `0.0000` | `0.0164` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,083 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=413,452 gen=413,155 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73547` | distinct ref=617,247 gen=616,724 |
| 4 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05569` | base_metric |
| 5 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05356` | distinct ref=6,716 gen=6,731 |
| 6 | `ORDERING_BIC8` | `ref_categorical` | `0.05176` | distinct ref=6,958 gen=6,945 |
| 7 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03739` | base_metric |
| 8 | `graph_endpoint.out_w` | `graph` | `0.03661` | log_40bins |
| 9 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03421` | tag_length |
| 10 | `graph_hop.in_unw` | `graph` | `0.03106` | log_40bins |
| 11 | `graph_endpoint.in_unw` | `graph` | `0.03062` | log_40bins |
| 12 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.03056` | base_metric |
| 13 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.03020` | tag_length |
| 14 | `graph_hop.out_unw` | `graph` | `0.03007` | log_40bins |
| 15 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.02976` | base_metric |
| 16 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.02937` | base_metric |
| 17 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.02911` | tag_length |
| 18 | `graph_endpoint.out_unw` | `graph` | `0.02780` | log_40bins |
| 19 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02755` | base_metric |
| 20 | `graph_hop.out_w` | `graph` | `0.02740` | log_40bins |
| 21 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02682` | tag_length |
| 22 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.02632` | base_metric |
| 23 | `graph_hop.in_w` | `graph` | `0.02558` | log_40bins |
| 24 | `graph_endpoint.in_w` | `graph` | `0.02550` | log_40bins |
| 25 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02489` | base_metric |
| 26 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02217` | tag_length |
| 27 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.02086` | tag_length |
| 28 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 29 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01965` | tag_length |
| 30 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01958` | tag_length |
| 31 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01915` | tag_length |
| 32 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.01886` | base_metric |
| 33 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01746` | tag_length |
| 34 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.01693` | base_metric |
| 35 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.01646` | base_metric |
| 36 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01635` | base_metric |
| 37 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.01601` | base_metric |
| 38 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01585` | tag_length |
| 39 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.01567` | base_metric |
| 40 | `ORDERING_TOKENS.tag_count[line_break]` | `tokens_tag_count` | `0.01562` | per_row_count |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
