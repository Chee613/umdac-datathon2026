# Local Scorer Report: `abl_anomaly_random`

- **Target:** `C:/Users/yongj/AppData/Local/Temp/claude/99a1860c2bee15a1/9dbffef8-0002-4f23-8d05-e3984d790b1c/scratchpad/variants\abl_anomaly_random\output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.57 / 100** (composite distance `0.01425`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00968` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.02885` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00122` (max `0.0650`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02513` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00225` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26438` | 149,971 | 150,547 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22319` | 414,097 | 417,976 |
| `BIC8_PATH` | `0.73446` | `0.00842` | 615,256 | 616,667 |
| `ORDERING_BIC8` | `0.05219` | `0.00824` | 6,924 | 6,945 |
| `BENEFICIARY_BIC8` | `0.05099` | `0.00838` | 6,755 | 6,678 |
| `CURRENCY_CODE` | `0.00665` | `0.00665` | 153 | 153 |
| `PARTICIPANT_COUNT` | `0.00258` | `0.00258` | 15 | 15 |
| `CURRENCY_CONVERSION_COUNT` | `0.00198` | `0.00198` | 14 | 13 |
| `TRANSACTION_TYPE_CODE` | `0.00187` | `0.00187` | 3 | 3 |
| `ANOMALY_TYPE` | `0.00141` | `0.00141` | 7 | 7 |
| `CONTINUITY_QFLAG` | `0.00100` | `0.00100` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00046` | `0.00046` | 2 | 2 |
| `ORDERING_TYPE` | `0.00040` | `0.00040` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,456 | 7,429 | 348,077 | 348,271 | 48/50 | `0.0322` | `0.0259` | `0.0276` | `0.0241` | `0.0047` |
| `hop` (top-50 edges: 46/50) | 7,506 | 7,499 | 563,400 | 564,431 | 49/50 | `0.0354` | `0.0265` | `0.0359` | `0.0257` | `0.0035` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.0314` | `0.0650` |
| 2 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0568` | `0.0006` | `0.0562` |
| 3 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1217` | `0.0306` |
| 4 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3547` | `0.3697` | `0.0150` |
| 5 | `ANOMALY_TYPE` | `BENEFICIARY_BIC8` | `0.0730` | `0.0587` | `0.0143` |
| 6 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0798` | `0.0927` | `0.0130` |
| 7 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0710` | `0.0587` | `0.0124` |
| 8 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3339` | `0.3461` | `0.0122` |
| 9 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3426` | `0.3544` | `0.0118` |
| 10 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3427` | `0.3544` | `0.0117` |
| 11 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3451` | `0.3567` | `0.0116` |
| 12 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0163` | `0.0104` |
| 13 | `CURRENCY_CODE` | `ORDERING_DETAILS` | `0.0352` | `0.0261` | `0.0092` |
| 14 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0480` | `0.0395` | `0.0085` |
| 15 | `BIC8_PATH` | `ORDERING_ACCOUNT` | `0.0753` | `0.0836` | `0.0083` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.0405` | `0.1530` |
| 2 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.0410` | `0.1518` |
| 3 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.0334` | `0.0989` |
| 4 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.0294` | `0.0847` |
| 5 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.0437` | `0.0696` |
| 6 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.0433` | `0.0687` |
| 7 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.0314` | `0.0650` |
| 8 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0568` | `0.0006` | `0.0562` |
| 9 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0074` | `0.0337` |
| 10 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1217` | `0.0306` |
| 11 | `O_CC` | `O_TEXT_STYLE` | `0.0235` | `0.0060` | `0.0175` |
| 12 | `H1_CC` | `O_TEXT_STYLE` | `0.0203` | `0.0053` | `0.0150` |
| 13 | `CURRENCY_CODE` | `O_TEXT_STYLE` | `0.0099` | `0.0018` | `0.0081` |
| 14 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0005` | `0.0080` |
| 15 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0086` | `0.0068` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=149,971 gen=150,547 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=414,097 gen=417,976 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73446` | distinct ref=615,256 gen=616,667 |
| 4 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.10389` | tag_length |
| 5 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.07954` | base_metric |
| 6 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.07918` | tag_length |
| 7 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.07255` | base_metric |
| 8 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.07149` | tag_length |
| 9 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.06625` | tag_length |
| 10 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.06197` | base_metric |
| 11 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05844` | tag_length |
| 12 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.05839` | base_metric |
| 13 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.05747` | tag_length |
| 14 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.05729` | base_metric |
| 15 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.05649` | base_metric |
| 16 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05625` | tag_length |
| 17 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.05522` | base_metric |
| 18 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.05510` | tag_length |
| 19 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.05376` | tag_length |
| 20 | `ORDERING_BIC8` | `ref_categorical` | `0.05219` | distinct ref=6,924 gen=6,945 |
| 21 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05165` | tag_length |
| 22 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05140` | tag_length |
| 23 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.05106` | base_metric |
| 24 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05099` | distinct ref=6,755 gen=6,678 |
| 25 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05068` | tag_length |
| 26 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.05021` | base_metric |
| 27 | `BENEFICIARY_DETAILS.tag_count` | `text_metric` | `0.04983` | base_metric |
| 28 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.04783` | tag_length |
| 29 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.04736` | tag_length |
| 30 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.04671` | base_metric |
| 31 | `ORDERING_DETAILS.tag_count` | `text_metric` | `0.04544` | base_metric |
| 32 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04498` | base_metric |
| 33 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.04423` | base_metric |
| 34 | `BENEFICIARY_TOKENS.tag_count[last_name]` | `tokens_tag_count` | `0.04415` | per_row_count |
| 35 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.04195` | base_metric |
| 36 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.04176` | base_metric |
| 37 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.04101` | base_metric |
| 38 | `graph_endpoint.top50_node_miss` | `graph` | `0.04000` | overlap=48/50 |
| 39 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.03998` | base_metric |
| 40 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03866` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
