# Local Scorer Report: `abl_covered`

- **Target:** `C:/Users/Chee/AppData/Local/Temp/claude/54d471a26ce2280b/4d7005b7-aebd-4811-b4a9-be0b4937e12b/scratchpad/ablate/sub/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.09 / 100** (composite distance `0.00914`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00961` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01083` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00088` (max `0.0319`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02189` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00038` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,050 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22414` | 413,452 | 413,023 |
| `BIC8_PATH` | `0.73553` | `0.00866` | 617,247 | 616,729 |
| `BENEFICIARY_BIC8` | `0.05351` | `0.00911` | 6,716 | 6,731 |
| `ORDERING_BIC8` | `0.05177` | `0.00844` | 6,958 | 6,945 |
| `CURRENCY_CODE` | `0.00924` | `0.00924` | 155 | 155 |
| `CURRENCY_CONVERSION_COUNT` | `0.00335` | `0.00335` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00271` | `0.00271` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00079` | `0.00079` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00055` | `0.00055` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00046` | `0.00046` | 3 | 3 |
| `CONTINUITY_QFLAG` | `0.00041` | `0.00041` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,440 | 348,975 | 349,946 | 49/50 | `0.0283` | `0.0302` | `0.0365` | `0.0247` | `0.0054` |
| `hop` (top-50 edges: 44/50) | 7,505 | 7,482 | 563,707 | 564,795 | 50/50 | `0.0246` | `0.0306` | `0.0291` | `0.0282` | `0.0049` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `TRANSACTION_TYPE_CODE` | `ORDERING_BIC8` | `0.0321` | `0.0002` | `0.0319` |
| 2 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0867` | `0.0165` |
| 3 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6282` | `0.0128` |
| 4 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2258` | `0.0122` |
| 5 | `TRANSACTION_TYPE_CODE` | `ORDERING_ACCOUNT` | `0.0114` | `0.0003` | `0.0111` |
| 6 | `ORDERING_ACCOUNT` | `TRANSACTION_TYPE_CODE` | `0.0085` | `0.0002` | `0.0083` |
| 7 | `ORDERING_BIC8` | `TRANSACTION_TYPE_CODE` | `0.0083` | `0.0001` | `0.0082` |
| 8 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3508` | `0.0075` |
| 9 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6245` | `0.0070` |
| 10 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0198` | `0.0069` |
| 11 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3555` | `0.3618` | `0.0062` |
| 12 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0478` | `0.0536` | `0.0058` |
| 13 | `CURRENCY_CODE` | `ORDERING_ACCOUNT` | `0.0938` | `0.0994` | `0.0056` |
| 14 | `ANOMALY_TYPE` | `BIC8_PATH` | `0.0065` | `0.0117` | `0.0052` |
| 15 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3387` | `0.0052` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0867` | `0.0165` |
| 2 | `TRANSACTION_TYPE_CODE` | `H1_CC` | `0.0142` | `0.0003` | `0.0139` |
| 3 | `TRANSACTION_TYPE_CODE` | `O_CC` | `0.0128` | `0.0003` | `0.0125` |
| 4 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6245` | `0.0070` |
| 5 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5629` | `0.0050` |
| 6 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CODE` | `0.0055` | `0.0005` | `0.0050` |
| 7 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5394` | `0.0046` |
| 8 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0592` | `0.0044` |
| 9 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0114` | `0.0073` | `0.0041` |
| 10 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0445` | `0.0036` |
| 11 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1359` | `0.0034` |
| 12 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.8903` | `0.0033` |
| 13 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1198` | `0.0033` |
| 14 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1173` | `0.0030` |
| 15 | `END_SWAP` | `B_CC` | `0.0034` | `0.0005` | `0.0030` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,050 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=413,452 gen=413,023 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73553` | distinct ref=617,247 gen=616,729 |
| 4 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05351` | distinct ref=6,716 gen=6,731 |
| 5 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05347` | base_metric |
| 6 | `ORDERING_BIC8` | `ref_categorical` | `0.05177` | distinct ref=6,958 gen=6,945 |
| 7 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03863` | base_metric |
| 8 | `graph_endpoint.out_w` | `graph` | `0.03652` | log_40bins |
| 9 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.03467` | base_metric |
| 10 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.03461` | base_metric |
| 11 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03327` | tag_length |
| 12 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03257` | tag_length |
| 13 | `graph_hop.in_unw` | `graph` | `0.03065` | log_40bins |
| 14 | `graph_endpoint.in_unw` | `graph` | `0.03025` | log_40bins |
| 15 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.03014` | base_metric |
| 16 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.03006` | tag_length |
| 17 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.02918` | base_metric |
| 18 | `graph_hop.out_w` | `graph` | `0.02910` | log_40bins |
| 19 | `graph_endpoint.out_unw` | `graph` | `0.02831` | log_40bins |
| 20 | `graph_hop.in_w` | `graph` | `0.02823` | log_40bins |
| 21 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.02760` | tag_length |
| 22 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02660` | base_metric |
| 23 | `graph_endpoint.in_w` | `graph` | `0.02473` | log_40bins |
| 24 | `graph_hop.out_unw` | `graph` | `0.02455` | log_40bins |
| 25 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02441` | base_metric |
| 26 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.02297` | tag_length |
| 27 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02130` | tag_length |
| 28 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 29 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01983` | tag_length |
| 30 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.01813` | base_metric |
| 31 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01801` | tag_length |
| 32 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01715` | tag_length |
| 33 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.01704` | base_metric |
| 34 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01675` | base_metric |
| 35 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.01669` | base_metric |
| 36 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.01665` | base_metric |
| 37 | `ORDERING_TOKENS.tag_count[line_break]` | `tokens_tag_count` | `0.01637` | per_row_count |
| 38 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.01630` | base_metric |
| 39 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01623` | tag_length |
| 40 | `BENEFICIARY_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.01572` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
