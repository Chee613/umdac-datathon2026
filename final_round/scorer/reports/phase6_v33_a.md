# Local Scorer Report: `phase6_v33_a`

- **Target:** `submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.10 / 100** (composite distance `0.00899`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00953` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01008` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00068` (max `0.0158`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02271` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00031` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `0.99704` | `0.22387` | 413,452 | 413,356 |
| `ORDERING_ACCOUNT` | `0.98972` | `0.26191` | 150,631 | 149,066 |
| `BIC8_PATH` | `0.73548` | `0.00877` | 617,247 | 616,736 |
| `BENEFICIARY_BIC8` | `0.05417` | `0.01028` | 6,716 | 6,752 |
| `ORDERING_BIC8` | `0.05175` | `0.00845` | 6,958 | 6,945 |
| `CURRENCY_CODE` | `0.00951` | `0.00951` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00324` | `0.00324` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00270` | `0.00270` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00032` | `0.00032` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00015` | `0.00015` | 2 | 2 |
| `BENEFICIARY_TYPE` | `0.00009` | `0.00009` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00008` | `0.00008` | 3 | 3 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,443 | 348,975 | 351,460 | 49/50 | `0.0292` | `0.0320` | `0.0367` | `0.0280` | `0.0057` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,480 | 563,707 | 565,126 | 50/50 | `0.0303` | `0.0324` | `0.0274` | `0.0263` | `0.0045` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0873` | `0.0158` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6287` | `0.0133` |
| 3 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2229` | `0.0094` |
| 4 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0478` | `0.0563` | `0.0085` |
| 5 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0195` | `0.0072` |
| 6 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.3307` | `0.0069` |
| 7 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0893` | `0.0068` |
| 8 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5758` | `0.5695` | `0.0063` |
| 9 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3394` | `0.0059` |
| 10 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6234` | `0.0059` |
| 11 | `BENEFICIARY_DETAILS` | `BENEFICIARY_TOKENS` | `0.3447` | `0.3495` | `0.0048` |
| 12 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0590` | `0.0046` |
| 13 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5625` | `0.0045` |
| 14 | `ORDERING_DETAILS` | `ORDERING_ACCOUNT` | `0.1109` | `0.1153` | `0.0044` |
| 15 | `ORDERING_BIC8` | `ORDERING_DETAILS` | `0.0873` | `0.0914` | `0.0041` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0873` | `0.0158` |
| 2 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.0893` | `0.0068` |
| 3 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6234` | `0.0059` |
| 4 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0590` | `0.0046` |
| 5 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5625` | `0.0045` |
| 6 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1793` | `0.0041` |
| 7 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5388` | `0.0040` |
| 8 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1363` | `0.0038` |
| 9 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0446` | `0.0036` |
| 10 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1186` | `0.0036` |
| 11 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1195` | `0.0036` |
| 12 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1178` | `0.0035` |
| 13 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.8904` | `0.0034` |
| 14 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1799` | `0.0032` |
| 15 | `B_CC` | `HLAST_CC` | `0.9018` | `0.8991` | `0.0027` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.99704` | distinct ref=413,452 gen=413,356 |
| 2 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `0.98972` | distinct ref=150,631 gen=149,066 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73548` | distinct ref=617,247 gen=616,736 |
| 4 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05417` | distinct ref=6,716 gen=6,752 |
| 5 | `ORDERING_BIC8` | `ref_categorical` | `0.05175` | distinct ref=6,958 gen=6,945 |
| 6 | `graph_endpoint.out_w` | `graph` | `0.03672` | log_40bins |
| 7 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03586` | tag_length |
| 8 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.03457` | base_metric |
| 9 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03303` | tag_length |
| 10 | `graph_hop.in_unw` | `graph` | `0.03241` | log_40bins |
| 11 | `graph_endpoint.in_unw` | `graph` | `0.03202` | log_40bins |
| 12 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.03180` | tag_length |
| 13 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.03114` | base_metric |
| 14 | `graph_hop.out_unw` | `graph` | `0.03029` | log_40bins |
| 15 | `graph_endpoint.out_unw` | `graph` | `0.02916` | log_40bins |
| 16 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.02872` | base_metric |
| 17 | `graph_endpoint.in_w` | `graph` | `0.02800` | log_40bins |
| 18 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02755` | base_metric |
| 19 | `graph_hop.out_w` | `graph` | `0.02743` | log_40bins |
| 20 | `graph_hop.in_w` | `graph` | `0.02631` | log_40bins |
| 21 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02592` | base_metric |
| 22 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.02333` | base_metric |
| 23 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.02286` | base_metric |
| 24 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.02255` | tag_length |
| 25 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02210` | tag_length |
| 26 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.02012` | tag_length |
| 27 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 28 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01990` | tag_length |
| 29 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01883` | tag_length |
| 30 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.01865` | base_metric |
| 31 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.01743` | base_metric |
| 32 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.01708` | base_metric |
| 33 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01705` | base_metric |
| 34 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01694` | tag_length |
| 35 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.01670` | base_metric |
| 36 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01579` | tag_length |
| 37 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.01568` | base_metric |
| 38 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01531` | tag_length |
| 39 | `ORDERING_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01518` | tag_length |
| 40 | `ORDERING_TOKENS.tag_count[line_break]` | `tokens_tag_count` | `0.01479` | per_row_count |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
