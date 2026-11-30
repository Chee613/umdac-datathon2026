# Local Scorer Report: `abl_replacement`

- **Target:** `C:/Users/yongj/AppData/Local/Temp/claude/99a1860c2bee15a1/9dbffef8-0002-4f23-8d05-e3984d790b1c/scratchpad/variants\abl_replacement\output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.51 / 100** (composite distance `0.01495`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01046` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.02895` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00106` (max `0.0267`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02837` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00107` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26438` | 149,971 | 146,897 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22319` | 414,097 | 400,308 |
| `BIC8_PATH` | `0.73581` | `0.00797` | 615,256 | 613,199 |
| `ORDERING_BIC8` | `0.05362` | `0.00915` | 6,924 | 6,905 |
| `BENEFICIARY_BIC8` | `0.05313` | `0.00827` | 6,755 | 6,652 |
| `CURRENCY_CODE` | `0.00750` | `0.00750` | 153 | 153 |
| `CURRENCY_CONVERSION_COUNT` | `0.00229` | `0.00229` | 14 | 14 |
| `PARTICIPANT_COUNT` | `0.00216` | `0.00216` | 15 | 14 |
| `CONTINUITY_QFLAG` | `0.00151` | `0.00151` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00103` | `0.00103` | 3 | 3 |
| `ANOMALY_TYPE` | `0.00086` | `0.00086` | 7 | 7 |
| `ORDERING_TYPE` | `0.00031` | `0.00031` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00025` | `0.00025` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,456 | 7,395 | 348,077 | 342,278 | 48/50 | `0.0352` | `0.0370` | `0.0327` | `0.0294` | `0.0119` |
| `hop` (top-50 edges: 43/50) | 7,506 | 7,447 | 563,400 | 559,960 | 48/50 | `0.0283` | `0.0242` | `0.0286` | `0.0284` | `0.0047` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0710` | `0.0977` | `0.0267` |
| 2 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0110` | `0.0284` | `0.0174` |
| 3 | `ANOMALY_TYPE` | `ORDERING_TOKENS` | `0.0187` | `0.0360` | `0.0173` |
| 4 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3547` | `0.3718` | `0.0171` |
| 5 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3426` | `0.3579` | `0.0153` |
| 6 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0798` | `0.0941` | `0.0143` |
| 7 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3339` | `0.3455` | `0.0116` |
| 8 | `ANOMALY_TYPE` | `BENEFICIARY_BIC8` | `0.0730` | `0.0846` | `0.0115` |
| 9 | `ANOMALY_TYPE` | `BENEFICIARY_TOKENS` | `0.0157` | `0.0273` | `0.0115` |
| 10 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0263` | `0.0109` |
| 11 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3451` | `0.3558` | `0.0107` |
| 12 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0160` | `0.0106` |
| 13 | `ANOMALY_TYPE` | `BENEFICIARY_DETAILS` | `0.0153` | `0.0248` | `0.0095` |
| 14 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3427` | `0.3518` | `0.0091` |
| 15 | `ANOMALY_TYPE` | `ORDERING_ACCOUNT` | `0.0259` | `0.0348` | `0.0089` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.0334` | `0.0989` |
| 2 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.0296` | `0.0844` |
| 3 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0093` | `0.0318` |
| 4 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.2217` | `0.0282` |
| 5 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.2209` | `0.0281` |
| 6 | `O_CC` | `O_TEXT_STYLE` | `0.0235` | `0.0060` | `0.0175` |
| 7 | `H1_CC` | `O_TEXT_STYLE` | `0.0203` | `0.0053` | `0.0149` |
| 8 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0201` | `0.0116` |
| 9 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0263` | `0.0109` |
| 10 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.1215` | `0.0095` |
| 11 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.1225` | `0.0092` |
| 12 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.0997` | `0.0086` |
| 13 | `CURRENCY_CODE` | `O_TEXT_STYLE` | `0.0099` | `0.0023` | `0.0076` |
| 14 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.1018` | `0.0055` |
| 15 | `O_TEXT_STYLE` | `O_IS_IBAN` | `0.0049` | `0.0002` | `0.0046` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=149,971 gen=146,897 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=414,097 gen=400,308 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73581` | distinct ref=615,256 gen=613,199 |
| 4 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.10318` | tag_length |
| 5 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.07896` | tag_length |
| 6 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.07746` | base_metric |
| 7 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.07225` | tag_length |
| 8 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.07170` | base_metric |
| 9 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.06516` | tag_length |
| 10 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.06235` | base_metric |
| 11 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05839` | tag_length |
| 12 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05829` | tag_length |
| 13 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.05823` | base_metric |
| 14 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.05734` | base_metric |
| 15 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.05704` | base_metric |
| 16 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.05704` | tag_length |
| 17 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.05655` | base_metric |
| 18 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.05416` | tag_length |
| 19 | `ORDERING_BIC8` | `ref_categorical` | `0.05362` | distinct ref=6,924 gen=6,905 |
| 20 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05345` | tag_length |
| 21 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05313` | distinct ref=6,755 gen=6,652 |
| 22 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05270` | tag_length |
| 23 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.05254` | base_metric |
| 24 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05237` | tag_length |
| 25 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.05196` | tag_length |
| 26 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.05121` | base_metric |
| 27 | `BENEFICIARY_DETAILS.tag_count` | `text_metric` | `0.05062` | base_metric |
| 28 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.05026` | tag_length |
| 29 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.04730` | tag_length |
| 30 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.04711` | base_metric |
| 31 | `ORDERING_DETAILS.tag_count` | `text_metric` | `0.04532` | base_metric |
| 32 | `BENEFICIARY_TOKENS.tag_count[last_name]` | `tokens_tag_count` | `0.04456` | per_row_count |
| 33 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.04455` | base_metric |
| 34 | `BENEFICIARY_ACCOUNT.tx_per_acct` | `account_struct` | `0.04409` | distinct ref=414,097 gen=400,308 |
| 35 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04359` | base_metric |
| 36 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.04225` | base_metric |
| 37 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.04163` | base_metric |
| 38 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.04100` | base_metric |
| 39 | `graph_endpoint.top50_node_miss` | `graph` | `0.04000` | overlap=48/50 |
| 40 | `graph_hop.top50_node_miss` | `graph` | `0.04000` | overlap=48/50 |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
