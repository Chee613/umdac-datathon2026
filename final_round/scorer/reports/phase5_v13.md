# Local Scorer Report: `phase5_v13`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.81 / 100** (composite distance `0.01186`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00961` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.02030` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00087` (max `0.0202`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02427` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00046` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 148,994 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 413,099 |
| `BIC8_PATH` | `0.73584` | `0.00787` | 617,247 | 612,223 |
| `BENEFICIARY_BIC8` | `0.05417` | `0.00934` | 6,716 | 6,726 |
| `ORDERING_BIC8` | `0.05309` | `0.00896` | 6,958 | 6,960 |
| `CURRENCY_CODE` | `0.00978` | `0.00978` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00334` | `0.00334` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00267` | `0.00267` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `CONTINUITY_QFLAG` | `0.00053` | `0.00053` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00038` | `0.00038` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00023` | `0.00023` | 2 | 2 |
| `ORDERING_TYPE` | `0.00013` | `0.00013` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,489 | 348,975 | 343,869 | 49/50 | `0.0298` | `0.0260` | `0.0375` | `0.0333` | `0.0096` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,542 | 563,707 | 561,161 | 49/50 | `0.0247` | `0.0286` | `0.0258` | `0.0304` | `0.0055` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0829` | `0.0202` |
| 2 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0770` | `0.0191` |
| 3 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3562` | `0.0129` |
| 4 | `ORDERING_DETAILS` | `ORDERING_TOKENS` | `0.3555` | `0.3679` | `0.0124` |
| 5 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.3334` | `0.0103` |
| 6 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0478` | `0.0578` | `0.0100` |
| 7 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3545` | `0.0098` |
| 8 | `ANOMALY_TYPE` | `ORDERING_ACCOUNT` | `0.0259` | `0.0354` | `0.0095` |
| 9 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3427` | `0.0093` |
| 10 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2224` | `0.0088` |
| 11 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0715` | `0.0800` | `0.0085` |
| 12 | `ANOMALY_TYPE` | `EPOCH_SECONDS` | `0.0076` | `0.0161` | `0.0085` |
| 13 | `ANOMALY_TYPE` | `BENEFICIARY_BIC8` | `0.0734` | `0.0819` | `0.0085` |
| 14 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6225` | `0.0072` |
| 15 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6244` | `0.0068` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.2123` | `0.0289` |
| 2 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.2118` | `0.0288` |
| 3 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0829` | `0.0202` |
| 4 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0770` | `0.0191` |
| 5 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6244` | `0.0068` |
| 6 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0592` | `0.0044` |
| 7 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5619` | `0.0040` |
| 8 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5387` | `0.0039` |
| 9 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.8903` | `0.0033` |
| 10 | `ANOMALY_TYPE` | `B_IS_IBAN` | `0.0015` | `0.0045` | `0.0030` |
| 11 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1355` | `0.0030` |
| 12 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1201` | `0.0030` |
| 13 | `END_SWAP` | `B_CC` | `0.0034` | `0.0006` | `0.0029` |
| 14 | `CURRENCY_CODE` | `O_CC` | `0.8067` | `0.8096` | `0.0028` |
| 15 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0190` | `0.0218` | `0.0028` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=148,994 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=413,099 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73584` | distinct ref=617,247 gen=612,223 |
| 4 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.07308` | tag_length |
| 5 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.06699` | base_metric |
| 6 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.06650` | tag_length |
| 7 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.05641` | base_metric |
| 8 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05417` | distinct ref=6,716 gen=6,726 |
| 9 | `ORDERING_BIC8` | `ref_categorical` | `0.05309` | distinct ref=6,958 gen=6,960 |
| 10 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.05304` | base_metric |
| 11 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05242` | base_metric |
| 12 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.05201` | tag_length |
| 13 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.05149` | tag_length |
| 14 | `BENEFICIARY_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.05094` | tag_length |
| 15 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.04918` | tag_length |
| 16 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04905` | tag_length |
| 17 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.04684` | base_metric |
| 18 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.04659` | base_metric |
| 19 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.04632` | tag_length |
| 20 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.04384` | tag_length |
| 21 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.04257` | tag_length |
| 22 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.04205` | base_metric |
| 23 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.04156` | tag_length |
| 24 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.03805` | base_metric |
| 25 | `graph_endpoint.out_w` | `graph` | `0.03749` | log_40bins |
| 26 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.03679` | base_metric |
| 27 | `ORDERING_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.03340` | per_row_count |
| 28 | `graph_endpoint.in_w` | `graph` | `0.03329` | log_40bins |
| 29 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03312` | tag_length |
| 30 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03246` | base_metric |
| 31 | `ORDERING_TOKENS.tag_count` | `text_metric` | `0.03180` | base_metric |
| 32 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.03174` | tag_length |
| 33 | `BENEFICIARY_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03168` | tag_length |
| 34 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.03110` | tag_length |
| 35 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.03090` | base_metric |
| 36 | `ORDERING_TOKENS.space_count` | `text_metric` | `0.03081` | base_metric |
| 37 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.03070` | base_metric |
| 38 | `graph_hop.in_w` | `graph` | `0.03039` | log_40bins |
| 39 | `graph_endpoint.out_unw` | `graph` | `0.02983` | log_40bins |
| 40 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.02970` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
