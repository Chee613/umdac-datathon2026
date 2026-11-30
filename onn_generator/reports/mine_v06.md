# Local Scorer Report: `mine_v06`

- **Target:** `my_generator/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.51 / 100** (composite distance `0.01493`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00964` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.02927` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00192` (max `0.0757`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02763` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00122` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22319` | 414,097 | 418,046 |
| `ORDERING_ACCOUNT` | `1.00000` | `0.26438` | 149,971 | 150,383 |
| `BIC8_PATH` | `0.73368` | `0.00814` | 615,256 | 614,439 |
| `ORDERING_BIC8` | `0.05158` | `0.00854` | 6,924 | 6,920 |
| `BENEFICIARY_BIC8` | `0.05121` | `0.00859` | 6,755 | 6,734 |
| `CURRENCY_CODE` | `0.00694` | `0.00694` | 153 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00244` | `0.00244` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00241` | `0.00241` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00141` | `0.00141` | 7 | 7 |
| `TRANSACTION_TYPE_CODE` | `0.00112` | `0.00112` | 3 | 3 |
| `CONTINUITY_QFLAG` | `0.00092` | `0.00092` | 2 | 2 |
| `ORDERING_TYPE` | `0.00064` | `0.00064` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00028` | `0.00028` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,456 | 7,410 | 348,077 | 344,446 | 49/50 | `0.0254` | `0.0335` | `0.0309` | `0.0252` | `0.0100` |
| `hop` (top-50 edges: 43/50) | 7,506 | 7,489 | 563,400 | 561,027 | 48/50 | `0.0400` | `0.0380` | `0.0353` | `0.0288` | `0.0045` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3229` | `0.3986` | `0.0757` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3427` | `0.4108` | `0.0681` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.0513` | `0.0451` |
| 4 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0710` | `0.0998` | `0.0288` |
| 5 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3547` | `0.3798` | `0.0251` |
| 6 | `ORDERING_DETAILS` | `ORDERING_ACCOUNT` | `0.1109` | `0.1359` | `0.0250` |
| 7 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3426` | `0.3650` | `0.0225` |
| 8 | `ORDERING_TOKENS` | `ORDERING_ACCOUNT` | `0.1137` | `0.1346` | `0.0209` |
| 9 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0798` | `0.0998` | `0.0200` |
| 10 | `ANOMALY_TYPE` | `BENEFICIARY_DETAILS` | `0.0153` | `0.0343` | `0.0190` |
| 11 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0110` | `0.0299` | `0.0189` |
| 12 | `ANOMALY_TYPE` | `BENEFICIARY_TOKENS` | `0.0157` | `0.0342` | `0.0185` |
| 13 | `ANOMALY_TYPE` | `ORDERING_TOKENS` | `0.0187` | `0.0368` | `0.0181` |
| 14 | `ORDERING_BIC8` | `ORDERING_DETAILS` | `0.0873` | `0.1054` | `0.0180` |
| 15 | `ORDERING_DETAILS` | `ORDERING_BIC8` | `0.0862` | `0.1034` | `0.0172` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.0379` | `0.0944` |
| 2 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.0340` | `0.0801` |
| 3 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.0681` | `0.0452` |
| 4 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.0513` | `0.0451` |
| 5 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.0680` | `0.0440` |
| 6 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0096` | `0.0315` |
| 7 | `O_CC` | `O_TEXT_STYLE` | `0.0235` | `0.0067` | `0.0168` |
| 8 | `H1_CC` | `O_TEXT_STYLE` | `0.0203` | `0.0060` | `0.0142` |
| 9 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1049` | `0.0138` |
| 10 | `O_TEXT_STYLE` | `HLAST_CC` | `0.0030` | `0.0116` | `0.0086` |
| 11 | `O_TEXT_STYLE` | `B_CC` | `0.0028` | `0.0109` | `0.0081` |
| 12 | `CURRENCY_CODE` | `O_TEXT_STYLE` | `0.0099` | `0.0023` | `0.0076` |
| 13 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.2002` | `0.0074` |
| 14 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.2008` | `0.0074` |
| 15 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0225` | `0.0071` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=414,097 gen=418,046 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=149,971 gen=150,383 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73368` | distinct ref=615,256 gen=614,439 |
| 4 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.11821` | tag_length |
| 5 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.09874` | tag_length |
| 6 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.08524` | tag_length |
| 7 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.07946` | tag_length |
| 8 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.07036` | base_metric |
| 9 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.06665` | base_metric |
| 10 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.06640` | base_metric |
| 11 | `ORDERING_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `0.06514` | tag_length |
| 12 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.06432` | base_metric |
| 13 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.06418` | tag_length |
| 14 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.06123` | base_metric |
| 15 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.06057` | tag_length |
| 16 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.06004` | base_metric |
| 17 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.05771` | tag_length |
| 18 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.05717` | base_metric |
| 19 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.05215` | tag_length |
| 20 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.05166` | base_metric |
| 21 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05163` | tag_length |
| 22 | `ORDERING_BIC8` | `ref_categorical` | `0.05158` | distinct ref=6,924 gen=6,920 |
| 23 | `BENEFICIARY_DETAILS.tag_count` | `text_metric` | `0.05123` | base_metric |
| 24 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05121` | distinct ref=6,755 gen=6,734 |
| 25 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.05108` | base_metric |
| 26 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05056` | tag_length |
| 27 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.04998` | base_metric |
| 28 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.04870` | tag_length |
| 29 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.04868` | base_metric |
| 30 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.04742` | base_metric |
| 31 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.04712` | tag_length |
| 32 | `ORDERING_DETAILS.tag_count` | `text_metric` | `0.04633` | base_metric |
| 33 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04560` | base_metric |
| 34 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.04485` | base_metric |
| 35 | `BENEFICIARY_TOKENS.tag_count[chr]` | `tokens_tag_count` | `0.04343` | per_row_count |
| 36 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.04316` | base_metric |
| 37 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.04277` | base_metric |
| 38 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.04207` | base_metric |
| 39 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.04083` | base_metric |
| 40 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04035` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
