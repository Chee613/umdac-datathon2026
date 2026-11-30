# Local Scorer Report: `mine_v04`

- **Target:** `my_generator/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.24 / 100** (composite distance `0.01757`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00964` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.03983` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00191` (max `0.0701`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02763` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00108` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22319` | 414,097 | 418,046 |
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
| 1 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3229` | `0.3930` | `0.0701` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3427` | `0.4091` | `0.0664` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.0513` | `0.0451` |
| 4 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0710` | `0.0998` | `0.0288` |
| 5 | `BIC8_PATH` | `ORDERING_TOKENS` | `0.0798` | `0.1068` | `0.0270` |
| 6 | `ORDERING_DETAILS` | `ORDERING_ACCOUNT` | `0.1109` | `0.1349` | `0.0240` |
| 7 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0762` | `0.0995` | `0.0233` |
| 8 | `ORDERING_TOKENS` | `ORDERING_ACCOUNT` | `0.1137` | `0.1337` | `0.0201` |
| 9 | `ORDERING_BIC8` | `ORDERING_TOKENS` | `0.0942` | `0.1138` | `0.0196` |
| 10 | `ANOMALY_TYPE` | `BENEFICIARY_TOKENS` | `0.0157` | `0.0341` | `0.0183` |
| 11 | `ORDERING_TOKENS` | `ORDERING_BIC8` | `0.0899` | `0.1072` | `0.0173` |
| 12 | `ORDERING_BIC8` | `ORDERING_DETAILS` | `0.0873` | `0.1038` | `0.0165` |
| 13 | `ORDERING_DETAILS` | `ORDERING_BIC8` | `0.0862` | `0.1026` | `0.0164` |
| 14 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0480` | `0.0331` | `0.0149` |
| 15 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3451` | `0.3598` | `0.0147` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `O_TEXT_STYLE` | `O_CC` | `0.1323` | `0.0806` | `0.0517` |
| 2 | `O_IS_IBAN` | `O_TEXT_STYLE` | `0.0047` | `0.0501` | `0.0453` |
| 3 | `ANOMALY_TYPE` | `O_CC` | `0.1133` | `0.0681` | `0.0452` |
| 4 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.0964` | `0.0513` | `0.0451` |
| 5 | `ANOMALY_TYPE` | `H1_CC` | `0.1120` | `0.0680` | `0.0440` |
| 6 | `O_TEXT_STYLE` | `H1_CC` | `0.1141` | `0.0717` | `0.0424` |
| 7 | `O_TEXT_STYLE` | `O_IS_IBAN` | `0.0049` | `0.0421` | `0.0373` |
| 8 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0911` | `0.1049` | `0.0138` |
| 9 | `ORDERING_TYPE` | `O_TEXT_STYLE` | `0.0003` | `0.0079` | `0.0076` |
| 10 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1928` | `0.2002` | `0.0074` |
| 11 | `ANOMALY_TYPE` | `B_CC` | `0.1934` | `0.2008` | `0.0074` |
| 12 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0154` | `0.0225` | `0.0071` |
| 13 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0085` | `0.0019` | `0.0066` |
| 14 | `O_CC` | `O_TEXT_STYLE` | `0.0235` | `0.0176` | `0.0059` |
| 15 | `ANOMALY_TYPE` | `O_TEXT_STYLE` | `0.0013` | `0.0072` | `0.0059` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=414,097 gen=418,046 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=149,971 gen=150,383 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73368` | distinct ref=615,256 gen=614,439 |
| 4 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.14389` | base_metric |
| 5 | `ORDERING_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `0.14222` | tag_length |
| 6 | `ORDERING_TOKENS.tag_count[business]` | `tokens_tag_count` | `0.11950` | per_row_count |
| 7 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.11824` | tag_length |
| 8 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.11652` | tag_length |
| 9 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.10446` | tag_length |
| 10 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.09943` | tag_length |
| 11 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.09224` | base_metric |
| 12 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.08743` | tag_length |
| 13 | `ORDERING_TOKENS.tag_count[iban]` | `tokens_tag_count` | `0.08594` | per_row_count |
| 14 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.08288` | base_metric |
| 15 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.07706` | base_metric |
| 16 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.07591` | base_metric |
| 17 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.07588` | base_metric |
| 18 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.07323` | tag_length |
| 19 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.07309` | tag_length |
| 20 | `ORDERING_DETAILS.tag_count` | `text_metric` | `0.06982` | base_metric |
| 21 | `ORDERING_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.06938` | tag_length |
| 22 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.06795` | tag_length |
| 23 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.06790` | tag_length |
| 24 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.06542` | base_metric |
| 25 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.06388` | base_metric |
| 26 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.06191` | tag_length |
| 27 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.06184` | base_metric |
| 28 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.06044` | base_metric |
| 29 | `ORDERING_TOKENS.tag_count[chr]` | `tokens_tag_count` | `0.06036` | per_row_count |
| 30 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.05986` | base_metric |
| 31 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.05870` | base_metric |
| 32 | `ORDERING_TOKENS.space_count` | `text_metric` | `0.05646` | base_metric |
| 33 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.05486` | tag_length |
| 34 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.05454` | base_metric |
| 35 | `ORDERING_BIC8` | `ref_categorical` | `0.05158` | distinct ref=6,924 gen=6,920 |
| 36 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05122` | tag_length |
| 37 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05121` | distinct ref=6,755 gen=6,734 |
| 38 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.05120` | tag_length |
| 39 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.05068` | tag_length |
| 40 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.05047` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
