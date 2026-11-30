# Local Scorer Report: `phase5_v5`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.37 / 100** (composite distance `0.01631`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01024` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.03568` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00141` (max `0.0321`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02600` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00040` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,042 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22414` | 413,452 | 412,998 |
| `BIC8_PATH` | `0.73543` | `0.00833` | 617,247 | 610,492 |
| `BENEFICIARY_BIC8` | `0.05442` | `0.00942` | 6,716 | 6,755 |
| `ORDERING_BIC8` | `0.05294` | `0.00869` | 6,958 | 6,958 |
| `CURRENCY_CODE` | `0.01253` | `0.01253` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00286` | `0.00286` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00269` | `0.00269` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00059` | `0.00059` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00058` | `0.00058` | 3 | 3 |
| `CONTINUITY_QFLAG` | `0.00057` | `0.00057` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00003` | `0.00003` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,489 | 348,975 | 340,270 | 49/50 | `0.0302` | `0.0363` | `0.0323` | `0.0247` | `0.0158` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,577 | 563,707 | 562,159 | 49/50 | `0.0296` | `0.0328` | `0.0320` | `0.0332` | `0.0050` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0588` | `0.0321` |
| 2 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0478` | `0.0770` | `0.0292` |
| 3 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3729` | `0.0282` |
| 4 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3603` | `0.0269` |
| 5 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.2987` | `0.0251` |
| 6 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.3193` | `0.0244` |
| 7 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3555` | `0.3796` | `0.0241` |
| 8 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3664` | `0.0231` |
| 9 | `ORDERING_DETAILS` | `ORDERING_BIC8` | `0.0862` | `0.0686` | `0.0176` |
| 10 | `ORDERING_BIC8` | `ORDERING_DETAILS` | `0.0873` | `0.0699` | `0.0173` |
| 11 | `ORDERING_BIC8` | `ORDERING_TOKENS` | `0.0944` | `0.0776` | `0.0168` |
| 12 | `ORDERING_TOKENS` | `ORDERING_BIC8` | `0.0900` | `0.0734` | `0.0166` |
| 13 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0767` | `0.0647` | `0.0121` |
| 14 | `ORDERING_DETAILS` | `ORDERING_ACCOUNT` | `0.1109` | `0.1007` | `0.0102` |
| 15 | `ORDERING_TOKENS` | `ORDERING_ACCOUNT` | `0.1137` | `0.1039` | `0.0098` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_IS_IBAN` | `CURRENCY_CODE` | `0.5967` | `0.5833` | `0.0134` |
| 2 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1963` | `0.0133` |
| 3 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1964` | `0.0130` |
| 4 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0947` | `0.0085` |
| 5 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0895` | `0.0067` |
| 6 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6238` | `0.0062` |
| 7 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1278` | `0.0056` |
| 8 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0462` | `0.0053` |
| 9 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1371` | `0.0046` |
| 10 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0592` | `0.0044` |
| 11 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5622` | `0.0043` |
| 12 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1271` | `0.0041` |
| 13 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1183` | `0.0040` |
| 14 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5387` | `0.0039` |
| 15 | `CURRENCY_CODE` | `O_IS_IBAN` | `0.1480` | `0.1450` | `0.0031` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,042 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=413,452 gen=412,998 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73543` | distinct ref=617,247 gen=610,492 |
| 4 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.11216` | tag_length |
| 5 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.09961` | tag_length |
| 6 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.09804` | tag_length |
| 7 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.08495` | tag_length |
| 8 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.08473` | tag_length |
| 9 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.08387` | tag_length |
| 10 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.08245` | base_metric |
| 11 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.08105` | tag_length |
| 12 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.08048` | base_metric |
| 13 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.07837` | base_metric |
| 14 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.07816` | tag_length |
| 15 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.07668` | base_metric |
| 16 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.07626` | base_metric |
| 17 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.07466` | tag_length |
| 18 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.07211` | base_metric |
| 19 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.07135` | tag_length |
| 20 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.06903` | base_metric |
| 21 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.06408` | base_metric |
| 22 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.06213` | tag_length |
| 23 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.06173` | tag_length |
| 24 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.06070` | base_metric |
| 25 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.06007` | base_metric |
| 26 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.05995` | base_metric |
| 27 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.05928` | base_metric |
| 28 | `BENEFICIARY_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.05836` | tag_length |
| 29 | `ORDERING_TOKENS.space_count` | `text_metric` | `0.05803` | base_metric |
| 30 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05720` | tag_length |
| 31 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.05637` | tag_length |
| 32 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.05636` | base_metric |
| 33 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.05561` | base_metric |
| 34 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.05554` | base_metric |
| 35 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.05529` | base_metric |
| 36 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05442` | distinct ref=6,716 gen=6,755 |
| 37 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.05421` | base_metric |
| 38 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.05394` | tag_length |
| 39 | `ORDERING_BIC8` | `ref_categorical` | `0.05294` | distinct ref=6,958 gen=6,958 |
| 40 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.05290` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
