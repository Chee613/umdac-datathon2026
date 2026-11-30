# Local Scorer Report: `mine_v13_holdoutB`

- **Target:** `my_generator/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.62 / 100** (composite distance `0.01382`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00955` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.02839` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00090` (max `0.0211`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02391` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00099` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22315` | 414,431 | 416,724 |
| `ORDERING_ACCOUNT` | `1.00000` | `0.26396` | 150,591 | 150,033 |
| `BIC8_PATH` | `0.73468` | `0.00823` | 616,097 | 616,380 |
| `ORDERING_BIC8` | `0.05202` | `0.00829` | 6,932 | 6,943 |
| `BENEFICIARY_BIC8` | `0.05152` | `0.00885` | 6,724 | 6,698 |
| `CURRENCY_CODE` | `0.00720` | `0.00720` | 153 | 154 |
| `PARTICIPANT_COUNT` | `0.00213` | `0.00213` | 14 | 14 |
| `CURRENCY_CONVERSION_COUNT` | `0.00183` | `0.00183` | 13 | 14 |
| `ANOMALY_TYPE` | `0.00134` | `0.00134` | 7 | 7 |
| `CONTINUITY_QFLAG` | `0.00056` | `0.00056` | 2 | 2 |
| `ORDERING_TYPE` | `0.00052` | `0.00052` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00048` | `0.00048` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00040` | `0.00040` | 3 | 3 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,439 | 7,419 | 348,390 | 348,767 | 49/50 | `0.0347` | `0.0339` | `0.0292` | `0.0365` | `0.0052` |
| `hop` (top-50 edges: 45/50) | 7,522 | 7,490 | 562,706 | 564,010 | 49/50 | `0.0315` | `0.0288` | `0.0227` | `0.0208` | `0.0036` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3548` | `0.3759` | `0.0211` |
| 2 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3426` | `0.3619` | `0.0193` |
| 3 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0940` | `0.1091` | `0.0152` |
| 4 | `ANOMALY_TYPE` | `ORDERING_TOKENS` | `0.0208` | `0.0348` | `0.0139` |
| 5 | `BIC8_PATH` | `ORDERING_BIC8` | `0.3017` | `0.2882` | `0.0135` |
| 6 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3337` | `0.3461` | `0.0124` |
| 7 | `ANOMALY_TYPE` | `BENEFICIARY_TOKENS` | `0.0170` | `0.0289` | `0.0119` |
| 8 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3446` | `0.3564` | `0.0117` |
| 9 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0151` | `0.0256` | `0.0105` |
| 10 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0264` | `0.0164` | `0.0101` |
| 11 | `CURRENCY_CODE` | `ORDERING_DETAILS` | `0.0354` | `0.0258` | `0.0097` |
| 12 | `ANOMALY_TYPE` | `BENEFICIARY_DETAILS` | `0.0115` | `0.0210` | `0.0095` |
| 13 | `ORDERING_DETAILS` | `CURRENCY_CODE` | `0.0318` | `0.0231` | `0.0088` |
| 14 | `ANOMALY_TYPE` | `BENEFICIARY_BIC8` | `0.0731` | `0.0816` | `0.0085` |
| 15 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0705` | `0.0784` | `0.0079` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_TEXT_STYLE` | `O_CC` | `0.1324` | `0.0272` | `0.1052` |
| 2 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.0242` | `0.0901` |
| 3 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0406` | `0.0095` | `0.0311` |
| 4 | `O_CC` | `O_TEXT_STYLE` | `0.0236` | `0.0048` | `0.0187` |
| 5 | `H1_CC` | `O_TEXT_STYLE` | `0.0203` | `0.0043` | `0.0160` |
| 6 | `ANOMALY_TYPE` | `HLAST_CC` | `0.2009` | `0.2162` | `0.0153` |
| 7 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0940` | `0.1091` | `0.0152` |
| 8 | `ANOMALY_TYPE` | `B_CC` | `0.2024` | `0.2164` | `0.0140` |
| 9 | `ANOMALY_TYPE` | `H1_CC` | `0.1105` | `0.1195` | `0.0090` |
| 10 | `ANOMALY_TYPE` | `O_CC` | `0.1118` | `0.1194` | `0.0077` |
| 11 | `CURRENCY_CODE` | `O_TEXT_STYLE` | `0.0098` | `0.0023` | `0.0075` |
| 12 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0212` | `0.0285` | `0.0073` |
| 13 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0137` | `0.0187` | `0.0050` |
| 14 | `O_TEXT_STYLE` | `O_IS_IBAN` | `0.0050` | `0.0002` | `0.0048` |
| 15 | `O_IS_IBAN` | `O_TEXT_STYLE` | `0.0049` | `0.0002` | `0.0047` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=414,431 gen=416,724 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,591 gen=150,033 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73468` | distinct ref=616,097 gen=616,380 |
| 4 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.10045` | tag_length |
| 5 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.08180` | tag_length |
| 6 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.08174` | base_metric |
| 7 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.07076` | base_metric |
| 8 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.06843` | tag_length |
| 9 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.06701` | tag_length |
| 10 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.06126` | base_metric |
| 11 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.05802` | tag_length |
| 12 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.05780` | base_metric |
| 13 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.05420` | base_metric |
| 14 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.05325` | base_metric |
| 15 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.05284` | tag_length |
| 16 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.05270` | base_metric |
| 17 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05212` | tag_length |
| 18 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05211` | tag_length |
| 19 | `ORDERING_BIC8` | `ref_categorical` | `0.05202` | distinct ref=6,932 gen=6,943 |
| 20 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.05197` | tag_length |
| 21 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05152` | distinct ref=6,724 gen=6,698 |
| 22 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05097` | tag_length |
| 23 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.05072` | base_metric |
| 24 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.05069` | tag_length |
| 25 | `BENEFICIARY_DETAILS.tag_count` | `text_metric` | `0.05020` | base_metric |
| 26 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.04867` | base_metric |
| 27 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.04864` | tag_length |
| 28 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.04832` | base_metric |
| 29 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.04793` | tag_length |
| 30 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.04680` | base_metric |
| 31 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.04670` | tag_length |
| 32 | `ORDERING_DETAILS.tag_count` | `text_metric` | `0.04479` | base_metric |
| 33 | `BENEFICIARY_TOKENS.tag_count[last_name]` | `tokens_tag_count` | `0.04467` | per_row_count |
| 34 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.04232` | base_metric |
| 35 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04223` | base_metric |
| 36 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.04219` | base_metric |
| 37 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04110` | tag_length |
| 38 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.04020` | base_metric |
| 39 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03977` | base_metric |
| 40 | `BENEFICIARY_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.03881` | per_row_count |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
