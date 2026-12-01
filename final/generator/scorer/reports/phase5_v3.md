# Local Scorer Report: `phase5_v3`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **97.94 / 100** (composite distance `0.02062`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01070` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.05220` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00169` (max `0.0549`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02572` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00059` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,053 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22414` | 413,452 | 412,978 |
| `BIC8_PATH` | `0.73545` | `0.00832` | 617,247 | 610,510 |
| `BENEFICIARY_BIC8` | `0.05438` | `0.00941` | 6,716 | 6,753 |
| `ORDERING_BIC8` | `0.05295` | `0.00870` | 6,958 | 6,956 |
| `CURRENCY_CODE` | `0.01235` | `0.01235` | 155 | 153 |
| `CURRENCY_CONVERSION_COUNT` | `0.00281` | `0.00281` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00269` | `0.00269` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00058` | `0.00058` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00058` | `0.00058` | 3 | 3 |
| `CONTINUITY_QFLAG` | `0.00056` | `0.00056` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00000` | `0.00000` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,486 | 348,975 | 340,268 | 49/50 | `0.0314` | `0.0334` | `0.0328` | `0.0231` | `0.0159` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,575 | 563,707 | 562,186 | 49/50 | `0.0296` | `0.0328` | `0.0316` | `0.0331` | `0.0049` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.2888` | `0.0549` |
| 2 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5758` | `0.5355` | `0.0403` |
| 3 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1349` | `0.0388` |
| 4 | `TRANSACTION_TYPE_CODE` | `TOTAL_DURATION` | `0.0506` | `0.0842` | `0.0336` |
| 5 | `BENEFICIARY_BIC8` | `BENEFICIARY_ACCOUNT` | `0.1395` | `0.1136` | `0.0260` |
| 6 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.2996` | `0.0242` |
| 7 | `ORDERING_BIC8` | `ORDERING_TOKENS` | `0.0944` | `0.0727` | `0.0217` |
| 8 | `ORDERING_TOKENS` | `ORDERING_BIC8` | `0.0900` | `0.0699` | `0.0201` |
| 9 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0478` | `0.0315` | `0.0163` |
| 10 | `ORDERING_TOKENS` | `ORDERING_ACCOUNT` | `0.1137` | `0.0986` | `0.0151` |
| 11 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3555` | `0.3409` | `0.0146` |
| 12 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0123` | `0.0144` |
| 13 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0801` | `0.0675` | `0.0126` |
| 14 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6273` | `0.0119` |
| 15 | `TOTAL_DURATION` | `TRANSACTION_TYPE_CODE` | `0.0153` | `0.0254` | `0.0101` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1349` | `0.0388` |
| 2 | `TRANSACTION_TYPE_CODE` | `TOTAL_DURATION` | `0.0506` | `0.0842` | `0.0336` |
| 3 | `O_IS_IBAN` | `CURRENCY_CODE` | `0.5967` | `0.5825` | `0.0143` |
| 4 | `TOTAL_DURATION` | `TRANSACTION_TYPE_CODE` | `0.0153` | `0.0254` | `0.0101` |
| 5 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1424` | `0.0099` |
| 6 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1235` | `0.0091` |
| 7 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1924` | `0.0090` |
| 8 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1914` | `0.0083` |
| 9 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1300` | `0.0077` |
| 10 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6238` | `0.0062` |
| 11 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1286` | `0.0055` |
| 12 | `PARTICIPANT_COUNT` | `TOTAL_DURATION` | `0.0500` | `0.0549` | `0.0049` |
| 13 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0593` | `0.0044` |
| 14 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5622` | `0.0043` |
| 15 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5387` | `0.0038` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,053 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=413,452 gen=412,978 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73545` | distinct ref=617,247 gen=610,510 |
| 4 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.18561` | tag_length |
| 5 | `ORDERING_TOKENS.space_count` | `text_metric` | `0.16234` | base_metric |
| 6 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.15317` | base_metric |
| 7 | `ORDERING_TOKENS.tag_count` | `text_metric` | `0.15252` | base_metric |
| 8 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.14792` | base_metric |
| 9 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.14526` | base_metric |
| 10 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.14482` | tag_length |
| 11 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.14413` | base_metric |
| 12 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.14295` | base_metric |
| 13 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.14139` | base_metric |
| 14 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.13969` | base_metric |
| 15 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.13681` | base_metric |
| 16 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.13041` | base_metric |
| 17 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.12881` | base_metric |
| 18 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.11664` | base_metric |
| 19 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.11002` | base_metric |
| 20 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.10281` | base_metric |
| 21 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.09993` | tag_length |
| 22 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.09985` | tag_length |
| 23 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.09634` | tag_length |
| 24 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.09561` | base_metric |
| 25 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.09499` | tag_length |
| 26 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.09469` | base_metric |
| 27 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.09412` | base_metric |
| 28 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.09116` | base_metric |
| 29 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.09056` | base_metric |
| 30 | `BENEFICIARY_TOKENS.digit_count` | `text_metric` | `0.08596` | base_metric |
| 31 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.08144` | tag_length |
| 32 | `BENEFICIARY_TOKENS.tag_count[chr]` | `tokens_tag_count` | `0.08054` | per_row_count |
| 33 | `ORDERING_TOKENS.tag_count[chr]` | `tokens_tag_count` | `0.07410` | per_row_count |
| 34 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.07390` | tag_length |
| 35 | `ORDERING_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `0.07208` | tag_length |
| 36 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.07176` | base_metric |
| 37 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.06928` | tag_length |
| 38 | `ORDERING_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.06881` | per_row_count |
| 39 | `BENEFICIARY_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.06852` | per_row_count |
| 40 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.06820` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
