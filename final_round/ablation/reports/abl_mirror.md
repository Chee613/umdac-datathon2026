# Local Scorer Report: `abl_mirror`

- **Target:** `C:/Users/Chee/AppData/Local/Temp/claude/54d471a26ce2280b/4d7005b7-aebd-4811-b4a9-be0b4937e12b/scratchpad/ablate/sub/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.68 / 100** (composite distance `0.01319`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00948` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.02723` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00083` (max `0.0230`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02197` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00034` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,056 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 413,001 |
| `BIC8_PATH` | `0.73548` | `0.00878` | 617,247 | 616,711 |
| `BENEFICIARY_BIC8` | `0.05355` | `0.00910` | 6,716 | 6,731 |
| `ORDERING_BIC8` | `0.05176` | `0.00844` | 6,958 | 6,945 |
| `CURRENCY_CODE` | `0.00924` | `0.00924` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00324` | `0.00324` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00273` | `0.00273` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00032` | `0.00032` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00016` | `0.00016` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00008` | `0.00008` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00004` | `0.00004` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,440 | 348,975 | 349,932 | 49/50 | `0.0279` | `0.0302` | `0.0360` | `0.0251` | `0.0053` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,480 | 563,707 | 565,110 | 50/50 | `0.0300` | `0.0312` | `0.0275` | `0.0259` | `0.0045` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3676` | `0.0230` |
| 2 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3556` | `0.0221` |
| 3 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6301` | `0.0147` |
| 4 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0885` | `0.0146` |
| 5 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2234` | `0.0099` |
| 6 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0478` | `0.0397` | `0.0081` |
| 7 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0715` | `0.0795` | `0.0080` |
| 8 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3505` | `0.0072` |
| 9 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.3303` | `0.0065` |
| 10 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3555` | `0.3616` | `0.0061` |
| 11 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0206` | `0.0061` |
| 12 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6235` | `0.0059` |
| 13 | `ANOMALY_TYPE` | `EPOCH_SECONDS` | `0.0076` | `0.0133` | `0.0056` |
| 14 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1016` | `0.0055` |
| 15 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5758` | `0.5707` | `0.0051` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0885` | `0.0146` |
| 2 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1732` | `0.0098` |
| 3 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1739` | `0.0095` |
| 4 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1162` | `0.0068` |
| 5 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1163` | `0.0059` |
| 6 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6235` | `0.0059` |
| 7 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1016` | `0.0055` |
| 8 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1371` | `0.0046` |
| 9 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5625` | `0.0046` |
| 10 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0591` | `0.0045` |
| 11 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0453` | `0.0043` |
| 12 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1185` | `0.0042` |
| 13 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5388` | `0.0040` |
| 14 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.8907` | `0.0037` |
| 15 | `END_SWAP` | `B_CC` | `0.0034` | `0.0005` | `0.0029` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,056 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=413,001 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73548` | distinct ref=617,247 gen=616,711 |
| 4 | `BENEFICIARY_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `0.25891` | tag_length |
| 5 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.16506` | tag_length |
| 6 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.14491` | tag_length |
| 7 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.13710` | tag_length |
| 8 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.12474` | base_metric |
| 9 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.12053` | base_metric |
| 10 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.11413` | tag_length |
| 11 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.08499` | tag_length |
| 12 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.08333` | base_metric |
| 13 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.08277` | tag_length |
| 14 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.07793` | tag_length |
| 15 | `BENEFICIARY_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.06948` | tag_length |
| 16 | `BENEFICIARY_TOKENS.digit_count` | `text_metric` | `0.06376` | base_metric |
| 17 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05688` | base_metric |
| 18 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05355` | distinct ref=6,716 gen=6,731 |
| 19 | `ORDERING_BIC8` | `ref_categorical` | `0.05176` | distinct ref=6,958 gen=6,945 |
| 20 | `BENEFICIARY_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.05160` | per_row_count |
| 21 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.05110` | base_metric |
| 22 | `BENEFICIARY_TOKENS.tag_count[street]` | `tokens_tag_count` | `0.04904` | per_row_count |
| 23 | `BENEFICIARY_DETAILS.punct_count` | `text_metric` | `0.04240` | base_metric |
| 24 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.03708` | tag_length |
| 25 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.03690` | base_metric |
| 26 | `graph_endpoint.out_w` | `graph` | `0.03604` | log_40bins |
| 27 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03567` | tag_length |
| 28 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.03513` | base_metric |
| 29 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03438` | base_metric |
| 30 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.03334` | base_metric |
| 31 | `BENEFICIARY_DETAILS.letter_count` | `text_metric` | `0.03298` | base_metric |
| 32 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.03254` | base_metric |
| 33 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.03230` | base_metric |
| 34 | `graph_hop.in_unw` | `graph` | `0.03119` | log_40bins |
| 35 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.03088` | base_metric |
| 36 | `graph_endpoint.in_unw` | `graph` | `0.03022` | log_40bins |
| 37 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03021` | tag_length |
| 38 | `graph_hop.out_unw` | `graph` | `0.03001` | log_40bins |
| 39 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.02934` | tag_length |
| 40 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.02825` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
