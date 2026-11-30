# Local Scorer Report: `mine_v07`

- **Target:** `my_generator/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.52 / 100** (composite distance `0.01485`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00963` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.02889` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00183` (max `0.0699`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02791` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00112` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22319` | 414,097 | 416,734 |
| `ORDERING_ACCOUNT` | `1.00000` | `0.26438` | 149,971 | 150,020 |
| `BIC8_PATH` | `0.73468` | `0.00802` | 615,256 | 616,388 |
| `BENEFICIARY_BIC8` | `0.05174` | `0.00861` | 6,755 | 6,698 |
| `ORDERING_BIC8` | `0.05143` | `0.00847` | 6,924 | 6,943 |
| `CURRENCY_CODE` | `0.00705` | `0.00705` | 153 | 154 |
| `PARTICIPANT_COUNT` | `0.00232` | `0.00232` | 15 | 14 |
| `CURRENCY_CONVERSION_COUNT` | `0.00216` | `0.00216` | 14 | 14 |
| `ANOMALY_TYPE` | `0.00141` | `0.00141` | 7 | 7 |
| `TRANSACTION_TYPE_CODE` | `0.00110` | `0.00110` | 3 | 3 |
| `CONTINUITY_QFLAG` | `0.00079` | `0.00079` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00062` | `0.00062` | 2 | 2 |
| `ORDERING_TYPE` | `0.00007` | `0.00007` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,456 | 7,421 | 348,077 | 348,770 | 48/50 | `0.0371` | `0.0297` | `0.0284` | `0.0255` | `0.0050` |
| `hop` (top-50 edges: 46/50) | 7,506 | 7,492 | 563,400 | 564,017 | 48/50 | `0.0342` | `0.0240` | `0.0388` | `0.0290` | `0.0032` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3229` | `0.3928` | `0.0699` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3427` | `0.4110` | `0.0683` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.0554` | `0.0410` |
| 4 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3547` | `0.3808` | `0.0261` |
| 5 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0798` | `0.1037` | `0.0239` |
| 6 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3426` | `0.3660` | `0.0234` |
| 7 | `ORDERING_DETAILS` | `ORDERING_ACCOUNT` | `0.1109` | `0.1336` | `0.0227` |
| 8 | `ANOMALY_TYPE` | `BENEFICIARY_TOKENS` | `0.0157` | `0.0369` | `0.0212` |
| 9 | `ORDERING_TOKENS` | `ORDERING_ACCOUNT` | `0.1137` | `0.1344` | `0.0207` |
| 10 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0762` | `0.0963` | `0.0201` |
| 11 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1095` | `0.0183` |
| 12 | `ORDERING_BIC8` | `ORDERING_TOKENS` | `0.0942` | `0.1104` | `0.0162` |
| 13 | `ORDERING_BIC8` | `ORDERING_DETAILS` | `0.0873` | `0.1035` | `0.0161` |
| 14 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3339` | `0.3497` | `0.0158` |
| 15 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3451` | `0.3609` | `0.0157` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.0386` | `0.0937` |
| 2 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.0344` | `0.0797` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.0554` | `0.0410` |
| 4 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0110` | `0.0301` |
| 5 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.0829` | `0.0292` |
| 6 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.0843` | `0.0290` |
| 7 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1095` | `0.0183` |
| 8 | `O_CC` | `O_TEXT_STYLE` | `0.0235` | `0.0069` | `0.0166` |
| 9 | `H1_CC` | `O_TEXT_STYLE` | `0.0203` | `0.0061` | `0.0141` |
| 10 | `O_TEXT_STYLE` | `HLAST_CC` | `0.0030` | `0.0116` | `0.0086` |
| 11 | `O_TEXT_STYLE` | `B_CC` | `0.0028` | `0.0109` | `0.0081` |
| 12 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0228` | `0.0074` |
| 13 | `CURRENCY_CODE` | `O_TEXT_STYLE` | `0.0099` | `0.0027` | `0.0072` |
| 14 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0019` | `0.0066` |
| 15 | `O_TEXT_STYLE` | `O_IS_IBAN` | `0.0049` | `0.0005` | `0.0044` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=414,097 gen=416,734 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=149,971 gen=150,020 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73468` | distinct ref=615,256 gen=616,388 |
| 4 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.11745` | tag_length |
| 5 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.10019` | tag_length |
| 6 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.08444` | tag_length |
| 7 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.07903` | tag_length |
| 8 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.07046` | base_metric |
| 9 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.06654` | base_metric |
| 10 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.06617` | base_metric |
| 11 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.06472` | tag_length |
| 12 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.06366` | base_metric |
| 13 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.06192` | base_metric |
| 14 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.05910` | base_metric |
| 15 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05817` | tag_length |
| 16 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.05642` | tag_length |
| 17 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.05608` | base_metric |
| 18 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.05541` | tag_length |
| 19 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05209` | tag_length |
| 20 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05174` | distinct ref=6,755 gen=6,698 |
| 21 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.05167` | base_metric |
| 22 | `ORDERING_BIC8` | `ref_categorical` | `0.05143` | distinct ref=6,924 gen=6,943 |
| 23 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.05094` | base_metric |
| 24 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.05042` | base_metric |
| 25 | `BENEFICIARY_DETAILS.tag_count` | `text_metric` | `0.05020` | base_metric |
| 26 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.04975` | tag_length |
| 27 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.04880` | tag_length |
| 28 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.04736` | base_metric |
| 29 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.04707` | base_metric |
| 30 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.04701` | tag_length |
| 31 | `ORDERING_DETAILS.tag_count` | `text_metric` | `0.04591` | base_metric |
| 32 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.04539` | base_metric |
| 33 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04517` | base_metric |
| 34 | `BENEFICIARY_TOKENS.tag_count[chr]` | `tokens_tag_count` | `0.04429` | per_row_count |
| 35 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.04300` | base_metric |
| 36 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.04248` | base_metric |
| 37 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04241` | tag_length |
| 38 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.04224` | base_metric |
| 39 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.04044` | base_metric |
| 40 | `graph_endpoint.top50_node_miss` | `graph` | `0.04000` | overlap=48/50 |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
