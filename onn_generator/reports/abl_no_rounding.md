# Local Scorer Report: `abl_no_rounding`

- **Target:** `C:/Users/yongj/AppData/Local/Temp/claude/99a1860c2bee15a1/9dbffef8-0002-4f23-8d05-e3984d790b1c/scratchpad/variants\abl_no_rounding\output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.49 / 100** (composite distance `0.01513`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01119` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.02883` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00104` (max `0.0211`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02835` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00105` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22319` | 414,097 | 416,724 |
| `ORDERING_ACCOUNT` | `1.00000` | `0.26438` | 149,971 | 150,033 |
| `BIC8_PATH` | `0.73468` | `0.00801` | 615,256 | 616,380 |
| `BENEFICIARY_BIC8` | `0.05172` | `0.00863` | 6,755 | 6,698 |
| `ORDERING_BIC8` | `0.05144` | `0.00845` | 6,924 | 6,943 |
| `CURRENCY_CODE` | `0.00701` | `0.00701` | 153 | 154 |
| `PARTICIPANT_COUNT` | `0.00231` | `0.00231` | 15 | 14 |
| `CURRENCY_CONVERSION_COUNT` | `0.00216` | `0.00216` | 14 | 14 |
| `ANOMALY_TYPE` | `0.00141` | `0.00141` | 7 | 7 |
| `TRANSACTION_TYPE_CODE` | `0.00110` | `0.00110` | 3 | 3 |
| `CONTINUITY_QFLAG` | `0.00081` | `0.00081` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00063` | `0.00063` | 2 | 2 |
| `ORDERING_TYPE` | `0.00006` | `0.00006` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,456 | 7,419 | 348,077 | 348,767 | 48/50 | `0.0383` | `0.0304` | `0.0290` | `0.0258` | `0.0050` |
| `hop` (top-50 edges: 46/50) | 7,506 | 7,490 | 563,400 | 564,010 | 48/50 | `0.0344` | `0.0251` | `0.0391` | `0.0301` | `0.0031` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0110` | `0.0321` | `0.0211` |
| 2 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1116` | `0.0205` |
| 3 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3547` | `0.3745` | `0.0198` |
| 4 | `ANOMALY_TYPE` | `ORDERING_TOKENS` | `0.0187` | `0.0368` | `0.0181` |
| 5 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3426` | `0.3592` | `0.0167` |
| 6 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0798` | `0.0933` | `0.0135` |
| 7 | `ANOMALY_TYPE` | `BENEFICIARY_TOKENS` | `0.0157` | `0.0289` | `0.0132` |
| 8 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0285` | `0.0131` |
| 9 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3339` | `0.3461` | `0.0122` |
| 10 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3451` | `0.3567` | `0.0116` |
| 11 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0157` | `0.0110` |
| 12 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3229` | `0.3329` | `0.0100` |
| 13 | `CURRENCY_CODE` | `ORDERING_DETAILS` | `0.0352` | `0.0259` | `0.0093` |
| 14 | `ORDERING_TYPE` | `ORDERING_TOKENS` | `0.0277` | `0.0188` | `0.0088` |
| 15 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0480` | `0.0395` | `0.0085` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.0324` | `0.0999` |
| 2 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.0290` | `0.0851` |
| 3 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0092` | `0.0319` |
| 4 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.2162` | `0.0234` |
| 5 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.2164` | `0.0229` |
| 6 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1116` | `0.0205` |
| 7 | `O_CC` | `O_TEXT_STYLE` | `0.0235` | `0.0058` | `0.0177` |
| 8 | `H1_CC` | `O_TEXT_STYLE` | `0.0203` | `0.0052` | `0.0151` |
| 9 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0285` | `0.0131` |
| 10 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0187` | `0.0102` |
| 11 | `CURRENCY_CODE` | `O_TEXT_STYLE` | `0.0099` | `0.0022` | `0.0076` |
| 12 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.1195` | `0.0075` |
| 13 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.1194` | `0.0061` |
| 14 | `O_TEXT_STYLE` | `O_IS_IBAN` | `0.0049` | `0.0001` | `0.0048` |
| 15 | `O_IS_IBAN` | `O_TEXT_STYLE` | `0.0047` | `0.0001` | `0.0046` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=414,097 gen=416,724 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=149,971 gen=150,033 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73468` | distinct ref=615,256 gen=616,380 |
| 4 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.10254` | tag_length |
| 5 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.07901` | tag_length |
| 6 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.07848` | base_metric |
| 7 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.07103` | tag_length |
| 8 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.07039` | base_metric |
| 9 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.06738` | tag_length |
| 10 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.06296` | base_metric |
| 11 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.05910` | tag_length |
| 12 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.05893` | base_metric |
| 13 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.05819` | base_metric |
| 14 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.05755` | base_metric |
| 15 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05703` | tag_length |
| 16 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05697` | tag_length |
| 17 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.05639` | base_metric |
| 18 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05464` | tag_length |
| 19 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.05353` | tag_length |
| 20 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05172` | distinct ref=6,755 gen=6,698 |
| 21 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05161` | tag_length |
| 22 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.05160` | base_metric |
| 23 | `ORDERING_BIC8` | `ref_categorical` | `0.05144` | distinct ref=6,924 gen=6,943 |
| 24 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.05122` | tag_length |
| 25 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.05109` | base_metric |
| 26 | `BENEFICIARY_DETAILS.tag_count` | `text_metric` | `0.05049` | base_metric |
| 27 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05017` | tag_length |
| 28 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.04747` | tag_length |
| 29 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.04565` | base_metric |
| 30 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.04549` | base_metric |
| 31 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04466` | base_metric |
| 32 | `ORDERING_DETAILS.tag_count` | `text_metric` | `0.04453` | base_metric |
| 33 | `BENEFICIARY_TOKENS.tag_count[last_name]` | `tokens_tag_count` | `0.04430` | per_row_count |
| 34 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04281` | tag_length |
| 35 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.04184` | base_metric |
| 36 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.04166` | base_metric |
| 37 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.04125` | base_metric |
| 38 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.04102` | base_metric |
| 39 | `graph_endpoint.top50_node_miss` | `graph` | `0.04000` | overlap=48/50 |
| 40 | `graph_hop.top50_node_miss` | `graph` | `0.04000` | overlap=48/50 |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
