# Local Scorer Report: `chee_v34a_rescored`

- **Target:** `C:/Users/yongj/AppData/Local/Temp/claude/99a1860c2bee15a1/9dbffef8-0002-4f23-8d05-e3984d790b1c/scratchpad/chee_zip/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.09 / 100** (composite distance `0.00911`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00973` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01010` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00063` (max `0.0091`) |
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
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.0873` | `0.0091` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6166` | `0.6253` | `0.0087` |
| 3 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0480` | `0.0560` | `0.0080` |
| 4 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3229` | `0.3305` | `0.0076` |
| 5 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2144` | `0.2218` | `0.0074` |
| 6 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0195` | `0.0072` |
| 7 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5685` | `0.5628` | `0.0056` |
| 8 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6181` | `0.6234` | `0.0054` |
| 9 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0762` | `0.0811` | `0.0049` |
| 10 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0798` | `0.0842` | `0.0045` |
| 11 | `ORDERING_DETAILS` | `ORDERING_ACCOUNT` | `0.1109` | `0.1154` | `0.0045` |
| 12 | `ORDERING_BIC8` | `ORDERING_DETAILS` | `0.0873` | `0.0918` | `0.0045` |
| 13 | `BIC8_PATH` | `BENEFICIARY_ACCOUNT` | `0.0769` | `0.0726` | `0.0043` |
| 14 | `ORDERING_DETAILS` | `ORDERING_BIC8` | `0.0862` | `0.0903` | `0.0041` |
| 15 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0110` | `0.0149` | `0.0039` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.1793` | `0.0141` |
| 2 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.1799` | `0.0129` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.0873` | `0.0091` |
| 4 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.1186` | `0.0066` |
| 5 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.1195` | `0.0062` |
| 6 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6181` | `0.6234` | `0.0054` |
| 7 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.1367` | `0.0044` |
| 8 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5585` | `0.5625` | `0.0039` |
| 9 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.1180` | `0.0039` |
| 10 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5351` | `0.5388` | `0.0037` |
| 11 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0121` | `0.0036` |
| 12 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0187` | `0.0033` |
| 13 | `ANOMALY_TYPE` | `CURRENCY_CONVERSION_COUNT` | `0.0067` | `0.0034` | `0.0033` |
| 14 | `CURRENCY_CODE` | `H1_CC` | `0.8871` | `0.8904` | `0.0032` |
| 15 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0443` | `0.0032` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99704` | distinct ref=414,097 gen=413,356 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.98977` | distinct ref=149,971 gen=149,066 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73489` | distinct ref=615,256 gen=616,736 |
| 4 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05357` | distinct ref=6,755 gen=6,752 |
| 5 | `ORDERING_BIC8` | `ref_categorical` | `0.05210` | distinct ref=6,924 gen=6,945 |
| 6 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03572` | tag_length |
| 7 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.03357` | base_metric |
| 8 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.03328` | tag_length |
| 9 | `graph_endpoint.in_unw` | `graph` | `0.03296` | log_40bins |
| 10 | `graph_hop.out_unw` | `graph` | `0.03142` | log_40bins |
| 11 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03105` | tag_length |
| 12 | `graph_hop.out_w` | `graph` | `0.03095` | log_40bins |
| 13 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.03002` | base_metric |
| 14 | `graph_endpoint.out_w` | `graph` | `0.02973` | log_40bins |
| 15 | `graph_endpoint.out_unw` | `graph` | `0.02934` | log_40bins |
| 16 | `graph_hop.in_w` | `graph` | `0.02822` | log_40bins |
| 17 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02789` | base_metric |
| 18 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02578` | base_metric |
| 19 | `graph_endpoint.in_w` | `graph` | `0.02438` | log_40bins |
| 20 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.02437` | base_metric |
| 21 | `graph_hop.in_unw` | `graph` | `0.02290` | log_40bins |
| 22 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.02277` | tag_length |
| 23 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02274` | tag_length |
| 24 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.02135` | base_metric |
| 25 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.02079` | tag_length |
| 26 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.02071` | tag_length |
| 27 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.02031` | tag_length |
| 28 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 29 | `graph_hop.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 30 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.01914` | base_metric |
| 31 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.01770` | base_metric |
| 32 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01759` | tag_length |
| 33 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01742` | base_metric |
| 34 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01706` | tag_length |
| 35 | `ORDERING_TOKENS.tag_count[line_break]` | `tokens_tag_count` | `0.01670` | per_row_count |
| 36 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.01599` | base_metric |
| 37 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.01583` | base_metric |
| 38 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01540` | tag_length |
| 39 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01531` | tag_length |
| 40 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.01514` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
