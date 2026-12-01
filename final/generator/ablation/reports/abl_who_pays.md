# Local Scorer Report: `abl_who_pays`

- **Target:** `C:/Users/Chee/AppData/Local/Temp/claude/54d471a26ce2280b/4d7005b7-aebd-4811-b4a9-be0b4937e12b/scratchpad/ablate/sub/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.73 / 100** (composite distance `0.01268`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01743` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01016` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00535` (max `0.3524`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02200` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00028` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 132,614 |
| `BENEFICIARY_ACCOUNT` | `0.99999` | `0.22414` | 413,452 | 362,442 |
| `BIC8_PATH` | `0.73547` | `0.00876` | 617,247 | 616,711 |
| `BENEFICIARY_BIC8` | `0.05348` | `0.00910` | 6,716 | 6,731 |
| `ORDERING_BIC8` | `0.05178` | `0.00845` | 6,958 | 6,945 |
| `CURRENCY_CODE` | `0.00916` | `0.00916` | 155 | 153 |
| `CURRENCY_CONVERSION_COUNT` | `0.00324` | `0.00324` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00271` | `0.00271` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00032` | `0.00032` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00014` | `0.00014` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00008` | `0.00008` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00003` | `0.00003` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,440 | 348,975 | 349,921 | 49/50 | `0.0274` | `0.0298` | `0.0372` | `0.0256` | `0.0054` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,480 | 563,707 | 565,111 | 50/50 | `0.0301` | `0.0305` | `0.0274` | `0.0261` | `0.0045` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5758` | `0.2235` | `0.3524` |
| 2 | `BENEFICIARY_BIC8` | `BENEFICIARY_ACCOUNT` | `0.1395` | `0.0024` | `0.1371` |
| 3 | `BENEFICIARY_ACCOUNT` | `CURRENCY_CODE` | `0.0359` | `0.1381` | `0.1021` |
| 4 | `BENEFICIARY_TYPE` | `BENEFICIARY_ACCOUNT` | `0.0936` | `0.0057` | `0.0879` |
| 5 | `BENEFICIARY_ACCOUNT` | `TOTAL_DURATION` | `0.0246` | `0.1072` | `0.0826` |
| 6 | `BENEFICIARY_ACCOUNT` | `ORDERING_TOKENS` | `0.0086` | `0.0852` | `0.0766` |
| 7 | `BENEFICIARY_ACCOUNT` | `ORDERING_DETAILS` | `0.0071` | `0.0792` | `0.0722` |
| 8 | `BENEFICIARY_ACCOUNT` | `ORDERING_BIC8` | `0.0538` | `0.1200` | `0.0662` |
| 9 | `BIC8_PATH` | `BENEFICIARY_ACCOUNT` | `0.0741` | `0.0097` | `0.0644` |
| 10 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.1502` | `0.0634` |
| 11 | `BENEFICIARY_ACCOUNT` | `BIC8_PATH` | `0.0308` | `0.0890` | `0.0582` |
| 12 | `BENEFICIARY_ACCOUNT` | `EPOCH_SECONDS` | `0.0024` | `0.0589` | `0.0565` |
| 13 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0823` | `0.0556` |
| 14 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0478` | `0.0925` | `0.0447` |
| 15 | `BENEFICIARY_ACCOUNT` | `USD_AMOUNT` | `0.0099` | `0.0425` | `0.0326` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0874` | `0.0157` |
| 2 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1039` | `0.0078` |
| 3 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6235` | `0.0059` |
| 4 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5625` | `0.0046` |
| 5 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0591` | `0.0045` |
| 6 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5388` | `0.0040` |
| 7 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1256` | `0.0034` |
| 8 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.8904` | `0.0034` |
| 9 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1292` | `0.0033` |
| 10 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1111` | `0.0032` |
| 11 | `ANOMALY_TYPE` | `O_IS_IBAN` | `0.0114` | `0.0084` | `0.0030` |
| 12 | `END_SWAP` | `B_CC` | `0.0034` | `0.0005` | `0.0029` |
| 13 | `CURRENCY_CODE` | `O_CC` | `0.8067` | `0.8094` | `0.0026` |
| 14 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1256` | `0.0025` |
| 15 | `ANOMALY_TYPE` | `CURRENCY_CONVERSION_COUNT` | `0.0059` | `0.0035` | `0.0024` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=132,614 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99999` | distinct ref=413,452 gen=362,442 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73547` | distinct ref=617,247 gen=616,711 |
| 4 | `BENEFICIARY_ACCOUNT.tx_per_acct` | `account_struct` | `0.51711` | distinct ref=413,452 gen=362,442 |
| 5 | `ORDERING_ACCOUNT.tx_per_acct` | `account_struct` | `0.26825` | distinct ref=150,631 gen=132,614 |
| 6 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05348` | distinct ref=6,716 gen=6,731 |
| 7 | `ORDERING_BIC8` | `ref_categorical` | `0.05178` | distinct ref=6,958 gen=6,945 |
| 8 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.04309` | base_metric |
| 9 | `graph_endpoint.out_w` | `graph` | `0.03721` | log_40bins |
| 10 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03282` | base_metric |
| 11 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03145` | tag_length |
| 12 | `graph_hop.in_unw` | `graph` | `0.03051` | log_40bins |
| 13 | `graph_hop.out_unw` | `graph` | `0.03006` | log_40bins |
| 14 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.03002` | base_metric |
| 15 | `graph_endpoint.in_unw` | `graph` | `0.02980` | log_40bins |
| 16 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02805` | base_metric |
| 17 | `graph_hop.out_w` | `graph` | `0.02744` | log_40bins |
| 18 | `graph_endpoint.out_unw` | `graph` | `0.02743` | log_40bins |
| 19 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.02614` | base_metric |
| 20 | `graph_hop.in_w` | `graph` | `0.02609` | log_40bins |
| 21 | `graph_endpoint.in_w` | `graph` | `0.02557` | log_40bins |
| 22 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.02485` | base_metric |
| 23 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02460` | base_metric |
| 24 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.02424` | base_metric |
| 25 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.02374` | base_metric |
| 26 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.02300` | base_metric |
| 27 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.02278` | base_metric |
| 28 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02126` | tag_length |
| 29 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.02076` | tag_length |
| 30 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.02043` | tag_length |
| 31 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 32 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01927` | tag_length |
| 33 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.01848` | base_metric |
| 34 | `ORDERING_TOKENS.tag_count[line_break]` | `tokens_tag_count` | `0.01839` | per_row_count |
| 35 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01740` | tag_length |
| 36 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01725` | tag_length |
| 37 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01661` | base_metric |
| 38 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01575` | tag_length |
| 39 | `BENEFICIARY_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.01526` | tag_length |
| 40 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.01522` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
