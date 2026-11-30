# Local Scorer Report: `abl_residual_collide`

- **Target:** `C:/Users/yongj/AppData/Local/Temp/claude/99a1860c2bee15a1/9dbffef8-0002-4f23-8d05-e3984d790b1c/scratchpad/variants\abl_residual_collide\output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.57 / 100** (composite distance `0.01428`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00976` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.02872` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00118` (max `0.0213`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02543` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00104` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26438` | 149,971 | 150,401 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22319` | 414,097 | 417,706 |
| `BIC8_PATH` | `0.73376` | `0.00798` | 615,256 | 614,625 |
| `ORDERING_BIC8` | `0.05167` | `0.00838` | 6,924 | 6,938 |
| `BENEFICIARY_BIC8` | `0.05134` | `0.00866` | 6,755 | 6,746 |
| `CURRENCY_CODE` | `0.00715` | `0.00715` | 153 | 153 |
| `PARTICIPANT_COUNT` | `0.00238` | `0.00238` | 15 | 16 |
| `CURRENCY_CONVERSION_COUNT` | `0.00230` | `0.00230` | 14 | 15 |
| `TRANSACTION_TYPE_CODE` | `0.00152` | `0.00152` | 3 | 3 |
| `ANOMALY_TYPE` | `0.00141` | `0.00141` | 7 | 7 |
| `CONTINUITY_QFLAG` | `0.00099` | `0.00099` | 2 | 2 |
| `ORDERING_TYPE` | `0.00065` | `0.00065` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00031` | `0.00031` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,456 | 7,424 | 348,077 | 344,730 | 49/50 | `0.0314` | `0.0303` | `0.0259` | `0.0254` | `0.0095` |
| `hop` (top-50 edges: 44/50) | 7,506 | 7,483 | 563,400 | 561,363 | 48/50 | `0.0278` | `0.0327` | `0.0308` | `0.0277` | `0.0038` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `BENEFICIARY_TOKENS` | `0.0157` | `0.0371` | `0.0213` |
| 2 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3547` | `0.3751` | `0.0204` |
| 3 | `ANOMALY_TYPE` | `ORDERING_DETAILS` | `0.0110` | `0.0301` | `0.0191` |
| 4 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0710` | `0.0897` | `0.0187` |
| 5 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3426` | `0.3610` | `0.0184` |
| 6 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1093` | `0.0182` |
| 7 | `ANOMALY_TYPE` | `ORDERING_TOKENS` | `0.0187` | `0.0368` | `0.0181` |
| 8 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0798` | `0.0941` | `0.0143` |
| 9 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0295` | `0.0141` |
| 10 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3427` | `0.3551` | `0.0124` |
| 11 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3229` | `0.3352` | `0.0123` |
| 12 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3339` | `0.3454` | `0.0115` |
| 13 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0158` | `0.0108` |
| 14 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3451` | `0.3559` | `0.0108` |
| 15 | `ANOMALY_TYPE` | `BENEFICIARY_BIC8` | `0.0730` | `0.0834` | `0.0104` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.0416` | `0.0907` |
| 2 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.0372` | `0.0769` |
| 3 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0411` | `0.0125` | `0.0286` |
| 4 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.2151` | `0.0223` |
| 5 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.2136` | `0.0202` |
| 6 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1093` | `0.0182` |
| 7 | `O_CC` | `O_TEXT_STYLE` | `0.0235` | `0.0074` | `0.0161` |
| 8 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0295` | `0.0141` |
| 9 | `H1_CC` | `O_TEXT_STYLE` | `0.0203` | `0.0066` | `0.0136` |
| 10 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.1234` | `0.0113` |
| 11 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0189` | `0.0104` |
| 12 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.1224` | `0.0091` |
| 13 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.1045` | `0.0081` |
| 14 | `CURRENCY_CODE` | `O_TEXT_STYLE` | `0.0099` | `0.0030` | `0.0068` |
| 15 | `O_TEXT_STYLE` | `O_IS_IBAN` | `0.0049` | `0.0004` | `0.0044` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=149,971 gen=150,401 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=414,097 gen=417,706 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73376` | distinct ref=615,256 gen=614,625 |
| 4 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.10321` | tag_length |
| 5 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.07931` | tag_length |
| 6 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.07914` | base_metric |
| 7 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.07232` | tag_length |
| 8 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.07001` | base_metric |
| 9 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.06610` | tag_length |
| 10 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.06160` | base_metric |
| 11 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.05739` | base_metric |
| 12 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.05721` | base_metric |
| 13 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05718` | tag_length |
| 14 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05661` | tag_length |
| 15 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.05626` | tag_length |
| 16 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.05624` | base_metric |
| 17 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.05547` | base_metric |
| 18 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.05392` | tag_length |
| 19 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.05234` | tag_length |
| 20 | `ORDERING_BIC8` | `ref_categorical` | `0.05167` | distinct ref=6,924 gen=6,938 |
| 21 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05134` | distinct ref=6,755 gen=6,746 |
| 22 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.05093` | base_metric |
| 23 | `BENEFICIARY_DETAILS.tag_count` | `text_metric` | `0.05088` | base_metric |
| 24 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05081` | tag_length |
| 25 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05064` | tag_length |
| 26 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.05007` | base_metric |
| 27 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.04904` | tag_length |
| 28 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.04900` | tag_length |
| 29 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.04800` | tag_length |
| 30 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.04578` | base_metric |
| 31 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.04483` | base_metric |
| 32 | `BENEFICIARY_TOKENS.tag_count[last_name]` | `tokens_tag_count` | `0.04472` | per_row_count |
| 33 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04462` | base_metric |
| 34 | `ORDERING_DETAILS.tag_count` | `text_metric` | `0.04400` | base_metric |
| 35 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.04251` | base_metric |
| 36 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.04219` | base_metric |
| 37 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.04204` | base_metric |
| 38 | `graph_hop.top50_node_miss` | `graph` | `0.04000` | overlap=48/50 |
| 39 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.03976` | base_metric |
| 40 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03895` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
