# Local Scorer Report: `abl_text`

- **Target:** `C:/Users/Chee/AppData/Local/Temp/claude/54d471a26ce2280b/4d7005b7-aebd-4811-b4a9-be0b4937e12b/scratchpad/ablate/text_shuffled.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.96 / 100** (composite distance `0.01036`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00948` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01067` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00518` (max `0.3402`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02197` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00115` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,056 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 413,001 |
| `BIC8_PATH` | `0.73548` | `0.00878` | 617,247 | 616,711 |
| `BENEFICIARY_BIC8` | `0.05355` | `0.00910` | 6,716 | 6,731 |
| `ORDERING_BIC8` | `0.05176` | `0.00844` | 6,958 | 6,945 |
| `CURRENCY_CODE` | `0.00924` | `0.00924` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00324` | `0.00324` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00273` | `0.00273` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00032` | `0.00032` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00016` | `0.00016` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00008` | `0.00008` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00004` | `0.00004` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,440 | 348,975 | 349,932 | 49/50 | `0.0279` | `0.0302` | `0.0360` | `0.0251` | `0.0053` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,480 | 563,707 | 565,110 | 50/50 | `0.0300` | `0.0312` | `0.0275` | `0.0259` | `0.0045` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.0035` | `0.3402` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.0026` | `0.3212` |
| 3 | `ORDERING_TOKENS` | `ORDERING_ACCOUNT` | `0.1137` | `0.0012` | `0.1125` |
| 4 | `ORDERING_DETAILS` | `ORDERING_ACCOUNT` | `0.1109` | `0.0009` | `0.1100` |
| 5 | `ORDERING_BIC8` | `ORDERING_TOKENS` | `0.0944` | `0.0013` | `0.0931` |
| 6 | `ORDERING_TOKENS` | `ORDERING_BIC8` | `0.0900` | `0.0012` | `0.0888` |
| 7 | `ORDERING_BIC8` | `ORDERING_DETAILS` | `0.0873` | `0.0009` | `0.0863` |
| 8 | `ORDERING_DETAILS` | `ORDERING_BIC8` | `0.0862` | `0.0009` | `0.0852` |
| 9 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0801` | `0.0110` | `0.0692` |
| 10 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0767` | `0.0084` | `0.0683` |
| 11 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0478` | `0.0037` | `0.0441` |
| 12 | `CURRENCY_CODE` | `ORDERING_DETAILS` | `0.0353` | `0.0008` | `0.0345` |
| 13 | `ORDERING_DETAILS` | `CURRENCY_CODE` | `0.0317` | `0.0007` | `0.0310` |
| 14 | `CURRENCY_CODE` | `ORDERING_TOKENS` | `0.0306` | `0.0010` | `0.0295` |
| 15 | `ORDERING_TYPE` | `ORDERING_TOKENS` | `0.0271` | `0.0000` | `0.0270` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.0005` | `0.1320` |
| 2 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.0005` | `0.1138` |
| 3 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0004` | `0.0406` |
| 4 | `O_CC` | `O_TEXT_STYLE` | `0.0236` | `0.0001` | `0.0235` |
| 5 | `H1_CC` | `O_TEXT_STYLE` | `0.0204` | `0.0001` | `0.0203` |
| 6 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0885` | `0.0146` |
| 7 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1732` | `0.0098` |
| 8 | `CURRENCY_CODE` | `O_TEXT_STYLE` | `0.0099` | `0.0001` | `0.0098` |
| 9 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1739` | `0.0095` |
| 10 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1162` | `0.0068` |
| 11 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1163` | `0.0059` |
| 12 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6235` | `0.0059` |
| 13 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1016` | `0.0055` |
| 14 | `O_TEXT_STYLE` | `O_IS_IBAN` | `0.0050` | `0.0000` | `0.0050` |
| 15 | `O_IS_IBAN` | `O_TEXT_STYLE` | `0.0049` | `0.0000` | `0.0049` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,056 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=413,001 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73548` | distinct ref=617,247 gen=616,711 |
| 4 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05713` | base_metric |
| 5 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05355` | distinct ref=6,716 gen=6,731 |
| 6 | `ORDERING_BIC8` | `ref_categorical` | `0.05176` | distinct ref=6,958 gen=6,945 |
| 7 | `graph_endpoint.out_w` | `graph` | `0.03604` | log_40bins |
| 8 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03567` | tag_length |
| 9 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03438` | base_metric |
| 10 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03144` | tag_length |
| 11 | `graph_hop.in_unw` | `graph` | `0.03119` | log_40bins |
| 12 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.03082` | base_metric |
| 13 | `graph_endpoint.in_unw` | `graph` | `0.03022` | log_40bins |
| 14 | `graph_hop.out_unw` | `graph` | `0.03001` | log_40bins |
| 15 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.02947` | tag_length |
| 16 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.02856` | base_metric |
| 17 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02789` | base_metric |
| 18 | `graph_endpoint.out_unw` | `graph` | `0.02787` | log_40bins |
| 19 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.02750` | base_metric |
| 20 | `graph_hop.out_w` | `graph` | `0.02749` | log_40bins |
| 21 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.02686` | base_metric |
| 22 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02614` | tag_length |
| 23 | `graph_hop.in_w` | `graph` | `0.02585` | log_40bins |
| 24 | `graph_endpoint.in_w` | `graph` | `0.02509` | log_40bins |
| 25 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02463` | base_metric |
| 26 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02168` | tag_length |
| 27 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.02139` | tag_length |
| 28 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.02022` | tag_length |
| 29 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 30 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01883` | tag_length |
| 31 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.01817` | base_metric |
| 32 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01814` | tag_length |
| 33 | `ORDERING_TOKENS.tag_count[line_break]` | `tokens_tag_count` | `0.01777` | per_row_count |
| 34 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.01767` | base_metric |
| 35 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01751` | base_metric |
| 36 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01728` | tag_length |
| 37 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.01687` | base_metric |
| 38 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.01575` | base_metric |
| 39 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.01563` | base_metric |
| 40 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.01550` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
