# Local Scorer Report: `mine_v01`

- **Target:** `my_generator/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **84.18 / 100** (composite distance `0.15824`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01109` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.58970` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.01113` (max `0.4620`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02763` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00143` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22319` | 414,097 | 418,034 |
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
| 1 | `BENEFICIARY_TOKENS` | `BENEFICIARY_BIC8` | `0.0084` | `0.4704` | `0.4620` |
| 2 | `ORDERING_TOKENS` | `CURRENCY_CODE` | `0.0267` | `0.3911` | `0.3644` |
| 3 | `BENEFICIARY_DETAILS` | `BENEFICIARY_BIC8` | `0.0206` | `0.3754` | `0.3548` |
| 4 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3451` | `0.0200` | `0.3251` |
| 5 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3339` | `0.0163` | `0.3176` |
| 6 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3229` | `0.0572` | `0.2657` |
| 7 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3427` | `0.0793` | `0.2634` |
| 8 | `ORDERING_TOKENS` | `ORDERING_BIC8` | `0.0899` | `0.3465` | `0.2566` |
| 9 | `ORDERING_DETAILS` | `ORDERING_BIC8` | `0.0862` | `0.2887` | `0.2024` |
| 10 | `ORDERING_DETAILS` | `CURRENCY_CODE` | `0.0317` | `0.2194` | `0.1877` |
| 11 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3426` | `0.2282` | `0.1143` |
| 12 | `CURRENCY_CODE` | `ORDERING_TOKENS` | `0.0308` | `0.1215` | `0.0907` |
| 13 | `BENEFICIARY_TOKENS` | `BENEFICIARY_ACCOUNT` | `0.0067` | `0.0909` | `0.0843` |
| 14 | `BENEFICIARY_BIC8` | `BENEFICIARY_TOKENS` | `0.0081` | `0.0916` | `0.0836` |
| 15 | `BENEFICIARY_DETAILS` | `BENEFICIARY_ACCOUNT` | `0.0124` | `0.0771` | `0.0647` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.0000` | `0.1323` |
| 2 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.0000` | `0.1141` |
| 3 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.0681` | `0.0452` |
| 4 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.0513` | `0.0451` |
| 5 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.0680` | `0.0440` |
| 6 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0000` | `0.0411` |
| 7 | `O_CC` | `O_TEXT_STYLE` | `0.0235` | `0.0000` | `0.0235` |
| 8 | `H1_CC` | `O_TEXT_STYLE` | `0.0203` | `0.0000` | `0.0203` |
| 9 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1051` | `0.0140` |
| 10 | `CURRENCY_CODE` | `O_TEXT_STYLE` | `0.0099` | `0.0000` | `0.0099` |
| 11 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.2002` | `0.0074` |
| 12 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.2008` | `0.0074` |
| 13 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0225` | `0.0071` |
| 14 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0019` | `0.0066` |
| 15 | `O_TEXT_STYLE` | `O_IS_IBAN` | `0.0049` | `0.0000` | `0.0049` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_TOKENS.tag_len[finance_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 2 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `1.00000` | tag_length |
| 3 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `1.00000` | tag_length |
| 4 | `ORDERING_TOKENS.tag_len[other_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 5 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `1.00000` | tag_length |
| 6 | `ORDERING_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `1.00000` | tag_length |
| 7 | `ORDERING_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 8 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `1.00000` | tag_length |
| 9 | `ORDERING_TOKENS.tag_len[truncation]` | `tokens_tag_len` | `1.00000` | tag_length |
| 10 | `BENEFICIARY_TOKENS.tag_len[finance_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 11 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `1.00000` | tag_length |
| 12 | `BENEFICIARY_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `1.00000` | tag_length |
| 13 | `BENEFICIARY_TOKENS.tag_len[other_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 14 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `1.00000` | tag_length |
| 15 | `BENEFICIARY_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `1.00000` | tag_length |
| 16 | `BENEFICIARY_TOKENS.tag_len[stop_word]` | `tokens_tag_len` | `1.00000` | tag_length |
| 17 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `1.00000` | tag_length |
| 18 | `BENEFICIARY_TOKENS.tag_len[truncation]` | `tokens_tag_len` | `1.00000` | tag_length |
| 19 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=414,097 gen=418,034 |
| 20 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=149,971 gen=150,383 |
| 21 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.91718` | base_metric |
| 22 | `ORDERING_TOKENS.tag_count` | `text_metric` | `0.90745` | base_metric |
| 23 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.88807` | base_metric |
| 24 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.88769` | base_metric |
| 25 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.86806` | base_metric |
| 26 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.86790` | base_metric |
| 27 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.86788` | base_metric |
| 28 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.85850` | base_metric |
| 29 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.85233` | base_metric |
| 30 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.84717` | base_metric |
| 31 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.83685` | base_metric |
| 32 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.83206` | base_metric |
| 33 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.82382` | base_metric |
| 34 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.82364` | base_metric |
| 35 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.82108` | tag_length |
| 36 | `BENEFICIARY_DETAILS.line_count` | `text_metric` | `0.81511` | base_metric |
| 37 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.81173` | base_metric |
| 38 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.81004` | base_metric |
| 39 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.79879` | base_metric |
| 40 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.78374` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
