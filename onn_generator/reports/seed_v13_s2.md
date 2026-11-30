# Local Scorer Report: `seed_v13_s2`

- **Target:** `C:/Users/yongj/AppData/Local/Temp/claude/99a1860c2bee15a1/9dbffef8-0002-4f23-8d05-e3984d790b1c/scratchpad/variants\seed_v13_s2\output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.61 / 100** (composite distance `0.01395`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00985` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.02815` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00105` (max `0.0248`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02427` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00120` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26438` | 149,971 | 150,767 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22319` | 414,097 | 417,247 |
| `BIC8_PATH` | `0.73488` | `0.00864` | 615,256 | 616,632 |
| `ORDERING_BIC8` | `0.05197` | `0.00802` | 6,924 | 6,961 |
| `BENEFICIARY_BIC8` | `0.05163` | `0.00837` | 6,755 | 6,682 |
| `CURRENCY_CODE` | `0.00695` | `0.00695` | 153 | 153 |
| `PARTICIPANT_COUNT` | `0.00201` | `0.00201` | 15 | 15 |
| `CONTINUITY_QFLAG` | `0.00200` | `0.00200` | 2 | 2 |
| `CURRENCY_CONVERSION_COUNT` | `0.00184` | `0.00184` | 14 | 13 |
| `TRANSACTION_TYPE_CODE` | `0.00164` | `0.00164` | 3 | 3 |
| `ANOMALY_TYPE` | `0.00142` | `0.00142` | 7 | 7 |
| `BENEFICIARY_TYPE` | `0.00080` | `0.00080` | 2 | 2 |
| `ORDERING_TYPE` | `0.00062` | `0.00062` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,456 | 7,423 | 348,077 | 348,034 | 49/50 | `0.0259` | `0.0327` | `0.0333` | `0.0346` | `0.0041` |
| `hop` (top-50 edges: 45/50) | 7,506 | 7,491 | 563,400 | 562,377 | 49/50 | `0.0285` | `0.0306` | `0.0257` | `0.0319` | `0.0039` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.1212` | `0.0248` |
| 2 | `ANOMALY_TYPE` | `ORDERING_TOKENS` | `0.0187` | `0.0390` | `0.0203` |
| 3 | `ANOMALY_TYPE` | `EPOCH_SECONDS` | `0.0107` | `0.0294` | `0.0188` |
| 4 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0110` | `0.0288` | `0.0178` |
| 5 | `ANOMALY_TYPE` | `BENEFICIARY_TOKENS` | `0.0157` | `0.0319` | `0.0162` |
| 6 | `ANOMALY_TYPE` | `BENEFICIARY_DETAILS` | `0.0153` | `0.0313` | `0.0160` |
| 7 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3547` | `0.3683` | `0.0136` |
| 8 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3339` | `0.3472` | `0.0133` |
| 9 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3451` | `0.3578` | `0.0126` |
| 10 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1037` | `0.0126` |
| 11 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3426` | `0.3542` | `0.0116` |
| 12 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0798` | `0.0910` | `0.0113` |
| 13 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0480` | `0.0371` | `0.0109` |
| 14 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0160` | `0.0107` |
| 15 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0710` | `0.0804` | `0.0094` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.0377` | `0.0946` |
| 2 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.0334` | `0.0807` |
| 3 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.1515` | `0.0395` |
| 4 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.1509` | `0.0375` |
| 5 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0096` | `0.0315` |
| 6 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.2197` | `0.0269` |
| 7 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.2196` | `0.0262` |
| 8 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.1212` | `0.0248` |
| 9 | `O_CC` | `O_TEXT_STYLE` | `0.0235` | `0.0067` | `0.0168` |
| 10 | `H1_CC` | `O_TEXT_STYLE` | `0.0203` | `0.0059` | `0.0143` |
| 11 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1037` | `0.0126` |
| 12 | `CURRENCY_CODE` | `O_TEXT_STYLE` | `0.0099` | `0.0023` | `0.0075` |
| 13 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0222` | `0.0068` |
| 14 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0140` | `0.0056` |
| 15 | `O_TEXT_STYLE` | `O_IS_IBAN` | `0.0049` | `0.0002` | `0.0047` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=149,971 gen=150,767 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=414,097 gen=417,247 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73488` | distinct ref=615,256 gen=616,632 |
| 4 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.10444` | tag_length |
| 5 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.08086` | base_metric |
| 6 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.07168` | tag_length |
| 7 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.07123` | base_metric |
| 8 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.06266` | tag_length |
| 9 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.06073` | base_metric |
| 10 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.06002` | tag_length |
| 11 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.05966` | base_metric |
| 12 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.05917` | base_metric |
| 13 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.05754` | base_metric |
| 14 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05628` | tag_length |
| 15 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05621` | tag_length |
| 16 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05621` | tag_length |
| 17 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.05496` | base_metric |
| 18 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05346` | tag_length |
| 19 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.05273` | tag_length |
| 20 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05205` | tag_length |
| 21 | `ORDERING_BIC8` | `ref_categorical` | `0.05197` | distinct ref=6,924 gen=6,961 |
| 22 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05163` | distinct ref=6,755 gen=6,682 |
| 23 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.05104` | base_metric |
| 24 | `BENEFICIARY_DETAILS.tag_count` | `text_metric` | `0.05056` | base_metric |
| 25 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.05024` | base_metric |
| 26 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.04856` | tag_length |
| 27 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.04777` | base_metric |
| 28 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04684` | base_metric |
| 29 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.04573` | tag_length |
| 30 | `ORDERING_DETAILS.tag_count` | `text_metric` | `0.04531` | base_metric |
| 31 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.04441` | base_metric |
| 32 | `BENEFICIARY_TOKENS.tag_count[last_name]` | `tokens_tag_count` | `0.04410` | per_row_count |
| 33 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.04222` | base_metric |
| 34 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.04199` | base_metric |
| 35 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.04105` | base_metric |
| 36 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.03993` | base_metric |
| 37 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03961` | tag_length |
| 38 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.03894` | tag_length |
| 39 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.03826` | base_metric |
| 40 | `BENEFICIARY_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.03817` | per_row_count |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
