# Local Scorer Report: `phase5_v4`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.39 / 100** (composite distance `0.01614`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00997` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.03572` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00110` (max `0.0209`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02594` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00039` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,054 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22414` | 413,452 | 412,993 |
| `BIC8_PATH` | `0.73544` | `0.00833` | 617,247 | 610,529 |
| `BENEFICIARY_BIC8` | `0.05447` | `0.00944` | 6,716 | 6,754 |
| `ORDERING_BIC8` | `0.05294` | `0.00868` | 6,958 | 6,958 |
| `CURRENCY_CODE` | `0.01190` | `0.01190` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00280` | `0.00280` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00269` | `0.00269` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00059` | `0.00059` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00059` | `0.00059` | 3 | 3 |
| `CONTINUITY_QFLAG` | `0.00057` | `0.00057` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00002` | `0.00002` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,489 | 348,975 | 340,278 | 49/50 | `0.0310` | `0.0368` | `0.0324` | `0.0238` | `0.0158` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,577 | 563,707 | 562,188 | 49/50 | `0.0295` | `0.0332` | `0.0315` | `0.0324` | `0.0049` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6363` | `0.0209` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.3034` | `0.0204` |
| 3 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.3237` | `0.0201` |
| 4 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3612` | `0.0165` |
| 5 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3492` | `0.0157` |
| 6 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0478` | `0.0327` | `0.0151` |
| 7 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2284` | `0.0149` |
| 8 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0120` | `0.0147` |
| 9 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3555` | `0.3665` | `0.0110` |
| 10 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3538` | `0.0105` |
| 11 | `ORDERING_TOKENS` | `ORDERING_BIC8` | `0.0900` | `0.0797` | `0.0103` |
| 12 | `ORDERING_BIC8` | `ORDERING_TOKENS` | `0.0944` | `0.0841` | `0.0103` |
| 13 | `ORDERING_DETAILS` | `ORDERING_BIC8` | `0.0862` | `0.0772` | `0.0089` |
| 14 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0767` | `0.0680` | `0.0088` |
| 15 | `ORDERING_BIC8` | `ORDERING_DETAILS` | `0.0873` | `0.0787` | `0.0085` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.2004` | `0.0170` |
| 2 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.2000` | `0.0169` |
| 3 | `O_IS_IBAN` | `CURRENCY_CODE` | `0.5967` | `0.5813` | `0.0154` |
| 4 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1286` | `0.0064` |
| 5 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6238` | `0.0062` |
| 6 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0971` | `0.0060` |
| 7 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0903` | `0.0058` |
| 8 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5622` | `0.0043` |
| 9 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5387` | `0.0038` |
| 10 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0601` | `0.0035` |
| 11 | `CURRENCY_CODE` | `O_IS_IBAN` | `0.1480` | `0.1445` | `0.0035` |
| 12 | `ANOMALY_TYPE` | `CURRENCY_CONVERSION_COUNT` | `0.0059` | `0.0026` | `0.0033` |
| 13 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1261` | `0.0030` |
| 14 | `END_SWAP` | `B_CC` | `0.0034` | `0.0007` | `0.0027` |
| 15 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0435` | `0.0025` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,054 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=413,452 gen=412,993 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73544` | distinct ref=617,247 gen=610,529 |
| 4 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.12737` | tag_length |
| 5 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.10215` | tag_length |
| 6 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.09697` | tag_length |
| 7 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.09440` | tag_length |
| 8 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.08535` | tag_length |
| 9 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.08477` | base_metric |
| 10 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.08122` | base_metric |
| 11 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.07999` | tag_length |
| 12 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.07420` | tag_length |
| 13 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.07411` | tag_length |
| 14 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.07235` | base_metric |
| 15 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.07150` | base_metric |
| 16 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.06925` | base_metric |
| 17 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.06630` | base_metric |
| 18 | `ORDERING_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.06575` | per_row_count |
| 19 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.06478` | base_metric |
| 20 | `BENEFICIARY_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.06355` | per_row_count |
| 21 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.06202` | tag_length |
| 22 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.06177` | base_metric |
| 23 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.06139` | base_metric |
| 24 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.06076` | base_metric |
| 25 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.06001` | base_metric |
| 26 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05941` | base_metric |
| 27 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.05873` | base_metric |
| 28 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05714` | tag_length |
| 29 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.05700` | base_metric |
| 30 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.05666` | tag_length |
| 31 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.05627` | base_metric |
| 32 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.05618` | base_metric |
| 33 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.05591` | base_metric |
| 34 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05447` | distinct ref=6,716 gen=6,754 |
| 35 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.05429` | base_metric |
| 36 | `ORDERING_TOKENS.space_count` | `text_metric` | `0.05417` | base_metric |
| 37 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.05381` | base_metric |
| 38 | `BENEFICIARY_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.05368` | tag_length |
| 39 | `ORDERING_BIC8` | `ref_categorical` | `0.05294` | distinct ref=6,958 gen=6,958 |
| 40 | `ORDERING_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `0.05149` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
