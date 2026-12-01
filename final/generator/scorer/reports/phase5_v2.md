# Local Scorer Report: `phase5_v2`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **97.07 / 100** (composite distance `0.02930`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01391` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.08061` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00204` (max `0.0453`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02905` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00089` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,009 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 413,639 |
| `BIC8_PATH` | `0.75394` | `0.01840` | 617,247 | 653,758 |
| `BENEFICIARY_BIC8` | `0.05351` | `0.00804` | 6,716 | 6,735 |
| `ORDERING_BIC8` | `0.05267` | `0.00903` | 6,958 | 6,895 |
| `CURRENCY_CODE` | `0.04301` | `0.04301` | 155 | 155 |
| `TRANSACTION_TYPE_CODE` | `0.00978` | `0.00978` | 3 | 3 |
| `CURRENCY_CONVERSION_COUNT` | `0.00427` | `0.00427` | 14 | 14 |
| `BENEFICIARY_TYPE` | `0.00286` | `0.00286` | 2 | 2 |
| `PARTICIPANT_COUNT` | `0.00233` | `0.00233` | 15 | 13 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `CONTINUITY_QFLAG` | `0.00043` | `0.00043` | 2 | 2 |
| `ORDERING_TYPE` | `0.00006` | `0.00006` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,399 | 348,975 | 331,039 | 49/50 | `0.0326` | `0.0401` | `0.0304` | `0.0403` | `0.0334` |
| `hop` (top-50 edges: 41/50) | 7,505 | 7,504 | 563,707 | 586,848 | 49/50 | `0.0367` | `0.0334` | `0.0294` | `0.0236` | `0.0088` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.2984` | `0.0453` |
| 2 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5758` | `0.5311` | `0.0447` |
| 3 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.2939` | `0.0299` |
| 4 | `BENEFICIARY_BIC8` | `BENEFICIARY_ACCOUNT` | `0.1395` | `0.1105` | `0.0290` |
| 5 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6404` | `0.0250` |
| 6 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3555` | `0.3771` | `0.0216` |
| 7 | `BIC8_PATH` | `BENEFICIARY_BIC8` | `0.3862` | `0.4072` | `0.0210` |
| 8 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2338` | `0.0202` |
| 9 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3617` | `0.0184` |
| 10 | `ANOMALY_TYPE` | `BENEFICIARY_BIC8` | `0.0734` | `0.0908` | `0.0174` |
| 11 | `ORDERING_TOKENS` | `ORDERING_BIC8` | `0.0900` | `0.0737` | `0.0163` |
| 12 | `ORDERING_BIC8` | `ORDERING_TOKENS` | `0.0944` | `0.0782` | `0.0162` |
| 13 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0131` | `0.0282` | `0.0151` |
| 14 | `BIC8_PATH` | `ORDERING_BIC8` | `0.2827` | `0.2978` | `0.0151` |
| 15 | `CURRENCY_CODE` | `ORDERING_BIC8` | `0.3411` | `0.3264` | `0.0147` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.8426` | `0.0444` |
| 2 | `CURRENCY_CODE` | `O_CC` | `0.8067` | `0.7701` | `0.0366` |
| 3 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1975` | `0.0145` |
| 4 | `O_IS_IBAN` | `CURRENCY_CODE` | `0.5967` | `0.6103` | `0.0135` |
| 5 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1969` | `0.0135` |
| 6 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5690` | `0.0111` |
| 7 | `HLAST_CC` | `H1_CC` | `0.0393` | `0.0291` | `0.0102` |
| 8 | `BENEFICIARY_TYPE` | `B_CC` | `0.0220` | `0.0121` | `0.0099` |
| 9 | `TRANSACTION_TYPE_CODE` | `PARTICIPANT_COUNT` | `0.8353` | `0.8452` | `0.0098` |
| 10 | `H1_CC` | `HLAST_CC` | `0.0375` | `0.0277` | `0.0097` |
| 11 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0190` | `0.0286` | `0.0096` |
| 12 | `BENEFICIARY_TYPE` | `HLAST_CC` | `0.0198` | `0.0108` | `0.0091` |
| 13 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6240` | `0.0064` |
| 14 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1387` | `0.0062` |
| 15 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5408` | `0.0060` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,009 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=413,639 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.75394` | distinct ref=617,247 gen=653,758 |
| 4 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.40849` | tag_length |
| 5 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.25526` | base_metric |
| 6 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.25443` | tag_length |
| 7 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.23591` | tag_length |
| 8 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.22417` | base_metric |
| 9 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.21638` | base_metric |
| 10 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.21460` | base_metric |
| 11 | `ORDERING_TOKENS.space_count` | `text_metric` | `0.20490` | base_metric |
| 12 | `ORDERING_TOKENS.tag_count[street]` | `tokens_tag_count` | `0.19502` | per_row_count |
| 13 | `ORDERING_TOKENS.tag_count` | `text_metric` | `0.19274` | base_metric |
| 14 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.18525` | base_metric |
| 15 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.18236` | base_metric |
| 16 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.18150` | base_metric |
| 17 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.17241` | base_metric |
| 18 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.17231` | base_metric |
| 19 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.16917` | base_metric |
| 20 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.16606` | base_metric |
| 21 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.15700` | base_metric |
| 22 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.15652` | base_metric |
| 23 | `BENEFICIARY_TOKENS.tag_count[street]` | `tokens_tag_count` | `0.15234` | per_row_count |
| 24 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.15009` | base_metric |
| 25 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.14940` | tag_length |
| 26 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.14505` | tag_length |
| 27 | `ORDERING_TOKENS.line_count` | `text_metric` | `0.14115` | base_metric |
| 28 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.13918` | base_metric |
| 29 | `BENEFICIARY_TOKENS.line_count` | `text_metric` | `0.13609` | base_metric |
| 30 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.12928` | tag_length |
| 31 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.12878` | tag_length |
| 32 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.12444` | tag_length |
| 33 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.11001` | base_metric |
| 34 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.10861` | tag_length |
| 35 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.10710` | base_metric |
| 36 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.10585` | tag_length |
| 37 | `ORDERING_TOKENS.tag_count[line_break]` | `tokens_tag_count` | `0.10205` | per_row_count |
| 38 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.09647` | base_metric |
| 39 | `BENEFICIARY_TOKENS.digit_count` | `text_metric` | `0.09636` | base_metric |
| 40 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.09420` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
