# Local Scorer Report: `phase5_v11`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.49 / 100** (composite distance `0.01506`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00973` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.03166` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00103` (max `0.0246`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02611` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00043` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,113 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 413,020 |
| `BIC8_PATH` | `0.73599` | `0.00834` | 617,247 | 611,998 |
| `BENEFICIARY_BIC8` | `0.05449` | `0.00951` | 6,716 | 6,745 |
| `ORDERING_BIC8` | `0.05307` | `0.00890` | 6,958 | 6,969 |
| `CURRENCY_CODE` | `0.01090` | `0.01090` | 155 | 153 |
| `CURRENCY_CONVERSION_COUNT` | `0.00274` | `0.00274` | 14 | 14 |
| `PARTICIPANT_COUNT` | `0.00267` | `0.00267` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `TRANSACTION_TYPE_CODE` | `0.00067` | `0.00067` | 3 | 3 |
| `CONTINUITY_QFLAG` | `0.00056` | `0.00056` | 2 | 2 |
| `ORDERING_TYPE` | `0.00030` | `0.00030` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00002` | `0.00002` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,485 | 348,975 | 342,829 | 49/50 | `0.0266` | `0.0321` | `0.0353` | `0.0281` | `0.0109` |
| `hop` (top-50 edges: 44/50) | 7,505 | 7,528 | 563,707 | 560,932 | 49/50 | `0.0385` | `0.0369` | `0.0300` | `0.0295` | `0.0054` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BENEFICIARY_TYPE` | `BENEFICIARY_DETAILS` | `0.0056` | `0.0301` | `0.0246` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.3231` | `0.0206` |
| 3 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6321` | `0.0167` |
| 4 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.3079` | `0.0159` |
| 5 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0810` | `0.0152` |
| 6 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0478` | `0.0629` | `0.0150` |
| 7 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2276` | `0.0140` |
| 8 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3310` | `0.0137` |
| 9 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3205` | `0.0129` |
| 10 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0926` | `0.0106` |
| 11 | `CURRENCY_CODE` | `ORDERING_DETAILS` | `0.0353` | `0.0449` | `0.0096` |
| 12 | `ORDERING_DETAILS` | `CURRENCY_CODE` | `0.0317` | `0.0400` | `0.0083` |
| 13 | `ORDERING_TOKENS` | `ORDERING_BIC8` | `0.0900` | `0.0822` | `0.0078` |
| 14 | `ORDERING_BIC8` | `ORDERING_TOKENS` | `0.0944` | `0.0867` | `0.0077` |
| 15 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6240` | `0.0065` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0810` | `0.0152` |
| 2 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0926` | `0.0106` |
| 3 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0500` | `0.0090` |
| 4 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1920` | `0.0089` |
| 5 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1413` | `0.0088` |
| 6 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.8953` | `0.0083` |
| 7 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1917` | `0.0083` |
| 8 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1224` | `0.0080` |
| 9 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1288` | `0.0066` |
| 10 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6240` | `0.0065` |
| 11 | `CURRENCY_CODE` | `O_CC` | `0.8067` | `0.8129` | `0.0061` |
| 12 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1279` | `0.0049` |
| 13 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5624` | `0.0044` |
| 14 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5390` | `0.0042` |
| 15 | `H1_CC` | `CURRENCY_CODE` | `0.6563` | `0.6604` | `0.0041` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,113 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=413,020 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73599` | distinct ref=617,247 gen=611,998 |
| 4 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.22466` | tag_length |
| 5 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.12953` | tag_length |
| 6 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.10209` | tag_length |
| 7 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.09629` | tag_length |
| 8 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.08060` | base_metric |
| 9 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.07654` | base_metric |
| 10 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.07633` | base_metric |
| 11 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.07297` | base_metric |
| 12 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.06968` | base_metric |
| 13 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.06967` | base_metric |
| 14 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.06762` | base_metric |
| 15 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.06518` | base_metric |
| 16 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.06470` | base_metric |
| 17 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.06304` | base_metric |
| 18 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.06238` | base_metric |
| 19 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.06019` | base_metric |
| 20 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.05925` | base_metric |
| 21 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05721` | tag_length |
| 22 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.05618` | base_metric |
| 23 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.05553` | tag_length |
| 24 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.05548` | base_metric |
| 25 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05449` | distinct ref=6,716 gen=6,745 |
| 26 | `ORDERING_TOKENS.tag_count[chr]` | `tokens_tag_count` | `0.05361` | per_row_count |
| 27 | `ORDERING_BIC8` | `ref_categorical` | `0.05307` | distinct ref=6,958 gen=6,969 |
| 28 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05229` | tag_length |
| 29 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.05181` | base_metric |
| 30 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.05169` | tag_length |
| 31 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05103` | tag_length |
| 32 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.04908` | tag_length |
| 33 | `ORDERING_TOKENS.tag_count` | `text_metric` | `0.04846` | base_metric |
| 34 | `BENEFICIARY_TOKENS.digit_count` | `text_metric` | `0.04837` | base_metric |
| 35 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.04670` | base_metric |
| 36 | `ORDERING_TOKENS.space_count` | `text_metric` | `0.04626` | base_metric |
| 37 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.04471` | base_metric |
| 38 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.04395` | base_metric |
| 39 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.04388` | base_metric |
| 40 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.04385` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
