# Local Scorer Report: `abl_no_herding`

- **Target:** `C:/Users/yongj/AppData/Local/Temp/claude/99a1860c2bee15a1/9dbffef8-0002-4f23-8d05-e3984d790b1c/scratchpad/variants\abl_no_herding\output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.48 / 100** (composite distance `0.01524`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00962` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.03124` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00098` (max `0.0218`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02835` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00110` |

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
| 1 | `ANOMALY_TYPE` | `ORDERING_TOKENS` | `0.0187` | `0.0405` | `0.0218` |
| 2 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0110` | `0.0312` | `0.0203` |
| 3 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1109` | `0.0198` |
| 4 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0480` | `0.0340` | `0.0140` |
| 5 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3547` | `0.3686` | `0.0139` |
| 6 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0285` | `0.0131` |
| 7 | `ANOMALY_TYPE` | `BENEFICIARY_TOKENS` | `0.0157` | `0.0288` | `0.0130` |
| 8 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3339` | `0.3458` | `0.0119` |
| 9 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3426` | `0.3539` | `0.0114` |
| 10 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3451` | `0.3564` | `0.0113` |
| 11 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0161` | `0.0105` |
| 12 | `CURRENCY_CODE` | `ORDERING_DETAILS` | `0.0352` | `0.0267` | `0.0086` |
| 13 | `ANOMALY_TYPE` | `BENEFICIARY_BIC8` | `0.0730` | `0.0815` | `0.0085` |
| 14 | `ORDERING_DETAILS` | `CURRENCY_CODE` | `0.0317` | `0.0239` | `0.0078` |
| 15 | `ORDERING_DETAILS` | `ORDERING_BIC8` | `0.0862` | `0.0788` | `0.0075` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.0235` | `0.1088` |
| 2 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.0207` | `0.0934` |
| 3 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0079` | `0.0332` |
| 4 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.2162` | `0.0234` |
| 5 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.2164` | `0.0229` |
| 6 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1109` | `0.0198` |
| 7 | `O_CC` | `O_TEXT_STYLE` | `0.0235` | `0.0042` | `0.0193` |
| 8 | `H1_CC` | `O_TEXT_STYLE` | `0.0203` | `0.0037` | `0.0166` |
| 9 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0285` | `0.0131` |
| 10 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0187` | `0.0102` |
| 11 | `CURRENCY_CODE` | `O_TEXT_STYLE` | `0.0099` | `0.0019` | `0.0080` |
| 12 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.1195` | `0.0075` |
| 13 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.1194` | `0.0061` |
| 14 | `O_TEXT_STYLE` | `O_IS_IBAN` | `0.0049` | `0.0001` | `0.0047` |
| 15 | `ANOMALY_TYPE` | `O_TEXT_STYLE` | `0.0013` | `0.0059` | `0.0046` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=414,097 gen=416,724 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=149,971 gen=150,033 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73468` | distinct ref=615,256 gen=616,380 |
| 4 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.11881` | tag_length |
| 5 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.10143` | tag_length |
| 6 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.08433` | base_metric |
| 7 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.08241` | tag_length |
| 8 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.07884` | base_metric |
| 9 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.07065` | base_metric |
| 10 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.07003` | tag_length |
| 11 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.06884` | tag_length |
| 12 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.06834` | tag_length |
| 13 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.06499` | tag_length |
| 14 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.06441` | tag_length |
| 15 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.06412` | tag_length |
| 16 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.06196` | base_metric |
| 17 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05960` | tag_length |
| 18 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.05738` | base_metric |
| 19 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.05611` | base_metric |
| 20 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05531` | tag_length |
| 21 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.05434` | base_metric |
| 22 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05374` | tag_length |
| 23 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.05306` | base_metric |
| 24 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.05216` | base_metric |
| 25 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05172` | distinct ref=6,755 gen=6,698 |
| 26 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.05165` | base_metric |
| 27 | `ORDERING_BIC8` | `ref_categorical` | `0.05144` | distinct ref=6,924 gen=6,943 |
| 28 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05140` | tag_length |
| 29 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05042` | tag_length |
| 30 | `BENEFICIARY_DETAILS.tag_count` | `text_metric` | `0.05021` | base_metric |
| 31 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.04973` | base_metric |
| 32 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.04841` | base_metric |
| 33 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04829` | tag_length |
| 34 | `ORDERING_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `0.04601` | tag_length |
| 35 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.04517` | base_metric |
| 36 | `BENEFICIARY_TOKENS.tag_count[last_name]` | `tokens_tag_count` | `0.04505` | per_row_count |
| 37 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.04427` | base_metric |
| 38 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.04399` | tag_length |
| 39 | `ORDERING_DETAILS.tag_count` | `text_metric` | `0.04339` | base_metric |
| 40 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.04160` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
