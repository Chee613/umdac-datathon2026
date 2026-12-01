# Local Scorer Report: `chk_v37_linux_a`

- **Target:** `C:\Users\Chee\AppData\Local\Temp\claude\54d471a26ce2280b\4d7005b7-aebd-4811-b4a9-be0b4937e12b\scratchpad\wsltest\linux_output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.26 / 100** (composite distance `0.00744`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00973` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.00339` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00063` (max `0.0091`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02321` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00038` |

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
| 3 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0480` | `0.0558` | `0.0077` |
| 4 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2144` | `0.2218` | `0.0074` |
| 5 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0762` | `0.0823` | `0.0061` |
| 6 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0205` | `0.0061` |
| 7 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5685` | `0.5628` | `0.0056` |
| 8 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6181` | `0.6234` | `0.0054` |
| 9 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0798` | `0.0845` | `0.0048` |
| 10 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3427` | `0.3474` | `0.0047` |
| 11 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0110` | `0.0156` | `0.0046` |
| 12 | `ANOMALY_TYPE` | `BENEFICIARY_DETAILS` | `0.0153` | `0.0109` | `0.0044` |
| 13 | `ORDERING_BIC8` | `ORDERING_DETAILS` | `0.0873` | `0.0917` | `0.0044` |
| 14 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3229` | `0.3272` | `0.0043` |
| 15 | `BIC8_PATH` | `BENEFICIARY_ACCOUNT` | `0.0769` | `0.0726` | `0.0043` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.1793` | `0.0141` |
| 2 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.1799` | `0.0129` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.0873` | `0.0091` |
| 4 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.1391` | `0.0068` |
| 5 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.1186` | `0.0066` |
| 6 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.1203` | `0.0062` |
| 7 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.1195` | `0.0062` |
| 8 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6181` | `0.6234` | `0.0054` |
| 9 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0451` | `0.0040` |
| 10 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5585` | `0.5625` | `0.0039` |
| 11 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5351` | `0.5388` | `0.0037` |
| 12 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0121` | `0.0036` |
| 13 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0187` | `0.0033` |
| 14 | `ANOMALY_TYPE` | `CURRENCY_CONVERSION_COUNT` | `0.0067` | `0.0034` | `0.0033` |
| 15 | `CURRENCY_CODE` | `H1_CC` | `0.8871` | `0.8904` | `0.0032` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99704` | distinct ref=414,097 gen=413,356 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.98977` | distinct ref=149,971 gen=149,066 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73489` | distinct ref=615,256 gen=616,736 |
| 4 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05357` | distinct ref=6,755 gen=6,752 |
| 5 | `ORDERING_BIC8` | `ref_categorical` | `0.05210` | distinct ref=6,924 gen=6,945 |
| 6 | `graph_endpoint.in_unw` | `graph` | `0.03296` | log_40bins |
| 7 | `graph_hop.out_unw` | `graph` | `0.03142` | log_40bins |
| 8 | `graph_hop.out_w` | `graph` | `0.03095` | log_40bins |
| 9 | `graph_endpoint.out_w` | `graph` | `0.02973` | log_40bins |
| 10 | `graph_endpoint.out_unw` | `graph` | `0.02934` | log_40bins |
| 11 | `graph_hop.in_w` | `graph` | `0.02822` | log_40bins |
| 12 | `graph_endpoint.in_w` | `graph` | `0.02438` | log_40bins |
| 13 | `graph_hop.in_unw` | `graph` | `0.02290` | log_40bins |
| 14 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 15 | `graph_hop.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 16 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01795` | tag_length |
| 17 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01738` | tag_length |
| 18 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01524` | tag_length |
| 19 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01410` | tag_length |
| 20 | `BENEFICIARY_ACCOUNT.tx_per_acct` | `account_struct` | `0.01349` | distinct ref=414,097 gen=413,356 |
| 21 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01290` | tag_length |
| 22 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.01268` | tag_length |
| 23 | `ORDERING_ACCOUNT.tx_per_acct` | `account_struct` | `0.01172` | distinct ref=149,971 gen=149,066 |
| 24 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.01139` | tag_length |
| 25 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01081` | tag_length |
| 26 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01074` | tag_length |
| 27 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01028` | tag_length |
| 28 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.00999` | tag_length |
| 29 | `USD_AMOUNT` | `numeric` | `0.00964` | log10_100bins |
| 30 | `CURRENCY_CODE` | `ref_categorical` | `0.00914` | distinct ref=153 gen=154 |
| 31 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.00913` | tag_length |
| 32 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.00831` | tag_length |
| 33 | `BENEFICIARY_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.00798` | tag_length |
| 34 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.00691` | tag_length |
| 35 | `ORDERING_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `0.00622` | tag_length |
| 36 | `BENEFICIARY_TOKENS.tag_count[stop_word]` | `tokens_tag_count` | `0.00613` | per_row_count |
| 37 | `TOTAL_DURATION` | `numeric` | `0.00606` | log10_100bins |
| 38 | `EPOCH_SECONDS` | `numeric` | `0.00582` | quantile_100bins |
| 39 | `BENEFICIARY_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `0.00559` | tag_length |
| 40 | `graph_endpoint.edge_w` | `graph` | `0.00534` | log_40bins |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
