# Local Scorer Report: `phase6_final`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.44 / 100** (composite distance `0.01562`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01005` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.03328` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00122` (max `0.0401`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02610` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00039` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,052 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22414` | 413,452 | 412,991 |
| `BIC8_PATH` | `0.73545` | `0.00833` | 617,247 | 610,527 |
| `BENEFICIARY_BIC8` | `0.05437` | `0.00943` | 6,716 | 6,755 |
| `ORDERING_BIC8` | `0.05294` | `0.00872` | 6,958 | 6,957 |
| `CURRENCY_CODE` | `0.01188` | `0.01188` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00281` | `0.00281` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00269` | `0.00269` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00058` | `0.00058` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00058` | `0.00058` | 3 | 3 |
| `CONTINUITY_QFLAG` | `0.00057` | `0.00057` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00003` | `0.00003` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,488 | 348,975 | 340,274 | 49/50 | `0.0313` | `0.0363` | `0.0327` | `0.0244` | `0.0158` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,576 | 563,707 | 562,182 | 49/50 | `0.0294` | `0.0338` | `0.0310` | `0.0336` | `0.0050` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.3036` | `0.0401` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.2955` | `0.0283` |
| 3 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3631` | `0.0199` |
| 4 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3644` | `0.0197` |
| 5 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3555` | `0.3751` | `0.0195` |
| 6 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6348` | `0.0194` |
| 7 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0772` | `0.0190` |
| 8 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3523` | `0.0188` |
| 9 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2278` | `0.0143` |
| 10 | `ORDERING_BIC8` | `ORDERING_TOKENS` | `0.0944` | `0.0809` | `0.0135` |
| 11 | `ORDERING_TOKENS` | `ORDERING_BIC8` | `0.0900` | `0.0769` | `0.0131` |
| 12 | `ORDERING_TOKENS` | `ORDERING_ACCOUNT` | `0.1137` | `0.1037` | `0.0100` |
| 13 | `ORDERING_DETAILS` | `ORDERING_BIC8` | `0.0862` | `0.0765` | `0.0096` |
| 14 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0715` | `0.0809` | `0.0094` |
| 15 | `ORDERING_BIC8` | `ORDERING_DETAILS` | `0.0873` | `0.0779` | `0.0094` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0772` | `0.0190` |
| 2 | `O_IS_IBAN` | `CURRENCY_CODE` | `0.5967` | `0.5813` | `0.0154` |
| 3 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1301` | `0.0079` |
| 4 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6238` | `0.0063` |
| 5 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1292` | `0.0061` |
| 6 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1385` | `0.0060` |
| 7 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1890` | `0.0056` |
| 8 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1198` | `0.0055` |
| 9 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1884` | `0.0054` |
| 10 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0591` | `0.0045` |
| 11 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5622` | `0.0043` |
| 12 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0450` | `0.0041` |
| 13 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5387` | `0.0038` |
| 14 | `CURRENCY_CODE` | `O_IS_IBAN` | `0.1480` | `0.1445` | `0.0035` |
| 15 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0114` | `0.0141` | `0.0027` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,052 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=413,452 gen=412,991 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73545` | distinct ref=617,247 gen=610,527 |
| 4 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.09588` | tag_length |
| 5 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.09587` | tag_length |
| 6 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.09437` | tag_length |
| 7 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.08595` | tag_length |
| 8 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.07719` | base_metric |
| 9 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.07252` | tag_length |
| 10 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.07233` | tag_length |
| 11 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.07086` | base_metric |
| 12 | `ORDERING_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `0.07009` | tag_length |
| 13 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.06926` | base_metric |
| 14 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.06823` | base_metric |
| 15 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.06796` | base_metric |
| 16 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.06791` | tag_length |
| 17 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.06686` | base_metric |
| 18 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.06579` | base_metric |
| 19 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.06153` | base_metric |
| 20 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.06128` | tag_length |
| 21 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.06054` | tag_length |
| 22 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.05871` | base_metric |
| 23 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.05861` | tag_length |
| 24 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.05736` | base_metric |
| 25 | `BENEFICIARY_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.05705` | tag_length |
| 26 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05690` | tag_length |
| 27 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.05448` | base_metric |
| 28 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05437` | distinct ref=6,716 gen=6,755 |
| 29 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.05436` | base_metric |
| 30 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.05425` | base_metric |
| 31 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.05320` | tag_length |
| 32 | `ORDERING_BIC8` | `ref_categorical` | `0.05294` | distinct ref=6,958 gen=6,957 |
| 33 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.05242` | tag_length |
| 34 | `ORDERING_TOKENS.tag_count` | `text_metric` | `0.05151` | base_metric |
| 35 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.05141` | tag_length |
| 36 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.04769` | base_metric |
| 37 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.04759` | base_metric |
| 38 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.04696` | base_metric |
| 39 | `ORDERING_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.04632` | per_row_count |
| 40 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.04624` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
