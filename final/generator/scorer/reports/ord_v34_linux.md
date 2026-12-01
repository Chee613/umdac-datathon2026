# Local Scorer Report: `ord_v34_linux`

- **Target:** `C:\Users\Chee\AppData\Local\Temp\claude\54d471a26ce2280b\4d7005b7-aebd-4811-b4a9-be0b4937e12b\scratchpad\wsltest\linux_output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.99 / 100** (composite distance `0.01012`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00973` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01408` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00066` (max `0.0120`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02321` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00036` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `0.99704` | `0.22295` | 414,097 | 413,356 |
| `ORDERING_ACCOUNT` | `0.98977` | `0.26200` | 149,971 | 149,066 |
| `BIC8_PATH` | `0.73489` | `0.00813` | 615,256 | 616,736 |
| `BENEFICIARY_BIC8` | `0.05357` | `0.01091` | 6,755 | 6,752 |
| `ORDERING_BIC8` | `0.05210` | `0.00762` | 6,924 | 6,945 |
| `CURRENCY_CODE` | `0.00914` | `0.00914` | 153 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00349` | `0.00349` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00297` | `0.00297` | 15 | 15 |
| `CONTINUITY_QFLAG` | `0.00146` | `0.00146` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00142` | `0.00142` | 3 | 3 |
| `ANOMALY_TYPE` | `0.00072` | `0.00072` | 7 | 7 |
| `BENEFICIARY_TYPE` | `0.00057` | `0.00057` | 2 | 2 |
| `ORDERING_TYPE` | `0.00052` | `0.00052` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,456 | 7,443 | 348,077 | 351,460 | 49/50 | `0.0293` | `0.0330` | `0.0297` | `0.0244` | `0.0053` |
| `hop` (top-50 edges: 46/50) | 7,506 | 7,480 | 563,400 | 565,126 | 49/50 | `0.0314` | `0.0229` | `0.0309` | `0.0282` | `0.0033` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0147` | `0.0120` |
| 2 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0480` | `0.0386` | `0.0094` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.0873` | `0.0091` |
| 4 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6166` | `0.6253` | `0.0087` |
| 5 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3229` | `0.3305` | `0.0076` |
| 6 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2144` | `0.2218` | `0.0074` |
| 7 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5685` | `0.5628` | `0.0056` |
| 8 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0762` | `0.0817` | `0.0055` |
| 9 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6181` | `0.6234` | `0.0054` |
| 10 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0110` | `0.0163` | `0.0053` |
| 11 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0798` | `0.0849` | `0.0051` |
| 12 | `ORDERING_BIC8` | `ORDERING_DETAILS` | `0.0873` | `0.0918` | `0.0045` |
| 13 | `ORDERING_DETAILS` | `ORDERING_ACCOUNT` | `0.1109` | `0.1154` | `0.0045` |
| 14 | `BIC8_PATH` | `BENEFICIARY_ACCOUNT` | `0.0769` | `0.0726` | `0.0043` |
| 15 | `ORDERING_DETAILS` | `ORDERING_BIC8` | `0.0862` | `0.0904` | `0.0041` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.1793` | `0.0141` |
| 2 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.1799` | `0.0129` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.0873` | `0.0091` |
| 4 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.1186` | `0.0066` |
| 5 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.1195` | `0.0062` |
| 6 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6181` | `0.6234` | `0.0054` |
| 7 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.1366` | `0.0043` |
| 8 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5585` | `0.5625` | `0.0039` |
| 9 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.1179` | `0.0038` |
| 10 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5351` | `0.5388` | `0.0037` |
| 11 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0121` | `0.0036` |
| 12 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0187` | `0.0033` |
| 13 | `ANOMALY_TYPE` | `CURRENCY_CONVERSION_COUNT` | `0.0067` | `0.0034` | `0.0033` |
| 14 | `CURRENCY_CODE` | `H1_CC` | `0.8871` | `0.8904` | `0.0032` |
| 15 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0442` | `0.0031` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99704` | distinct ref=414,097 gen=413,356 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.98977` | distinct ref=149,971 gen=149,066 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73489` | distinct ref=615,256 gen=616,736 |
| 4 | `BENEFICIARY_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.08022` | tag_length |
| 5 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05357` | distinct ref=6,755 gen=6,752 |
| 6 | `ORDERING_BIC8` | `ref_categorical` | `0.05210` | distinct ref=6,924 gen=6,945 |
| 7 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04109` | tag_length |
| 8 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.03715` | base_metric |
| 9 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03572` | tag_length |
| 10 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.03390` | tag_length |
| 11 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.03384` | base_metric |
| 12 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.03364` | base_metric |
| 13 | `graph_endpoint.in_unw` | `graph` | `0.03296` | log_40bins |
| 14 | `graph_hop.out_unw` | `graph` | `0.03142` | log_40bins |
| 15 | `graph_hop.out_w` | `graph` | `0.03095` | log_40bins |
| 16 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.02986` | base_metric |
| 17 | `graph_endpoint.out_w` | `graph` | `0.02973` | log_40bins |
| 18 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.02964` | base_metric |
| 19 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.02956` | tag_length |
| 20 | `graph_endpoint.out_unw` | `graph` | `0.02934` | log_40bins |
| 21 | `BENEFICIARY_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.02912` | tag_length |
| 22 | `graph_hop.in_w` | `graph` | `0.02822` | log_40bins |
| 23 | `BENEFICIARY_TOKENS.tag_count[last_name]` | `tokens_tag_count` | `0.02745` | per_row_count |
| 24 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.02723` | base_metric |
| 25 | `BENEFICIARY_TOKENS.line_count` | `text_metric` | `0.02712` | base_metric |
| 26 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.02709` | base_metric |
| 27 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.02577` | base_metric |
| 28 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02558` | base_metric |
| 29 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.02448` | base_metric |
| 30 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.02448` | base_metric |
| 31 | `graph_endpoint.in_w` | `graph` | `0.02438` | log_40bins |
| 32 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.02299` | tag_length |
| 33 | `BENEFICIARY_TOKENS.tag_count[finance_word]` | `tokens_tag_count` | `0.02296` | per_row_count |
| 34 | `graph_hop.in_unw` | `graph` | `0.02290` | log_40bins |
| 35 | `BENEFICIARY_TOKENS.tag_count[separator]` | `tokens_tag_count` | `0.02245` | per_row_count |
| 36 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.02235` | base_metric |
| 37 | `BENEFICIARY_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.02232` | per_row_count |
| 38 | `BENEFICIARY_TOKENS.tag_count[numerical]` | `tokens_tag_count` | `0.02134` | per_row_count |
| 39 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.02130` | base_metric |
| 40 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.02085` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
