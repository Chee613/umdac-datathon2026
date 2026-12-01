# Local Scorer Report: `phase5_v26`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **99.07 / 100** (composite distance `0.00928`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00948` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01149` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00076` (max `0.0187`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02220` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00040` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,046 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 412,991 |
| `BIC8_PATH` | `0.73548` | `0.00878` | 617,247 | 616,696 |
| `BENEFICIARY_BIC8` | `0.05356` | `0.00910` | 6,716 | 6,731 |
| `ORDERING_BIC8` | `0.05176` | `0.00846` | 6,958 | 6,945 |
| `CURRENCY_CODE` | `0.00924` | `0.00924` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00323` | `0.00323` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00272` | `0.00272` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00031` | `0.00031` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00013` | `0.00013` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00007` | `0.00007` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00004` | `0.00004` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,440 | 348,975 | 349,918 | 49/50 | `0.0291` | `0.0312` | `0.0365` | `0.0254` | `0.0052` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,480 | 563,707 | 565,093 | 50/50 | `0.0298` | `0.0318` | `0.0273` | `0.0258` | `0.0043` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.3251` | `0.0187` |
| 2 | `ORDERING_ACCOUNT` | `ORDERING_BIC8` | `0.6154` | `0.6306` | `0.0152` |
| 3 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1112` | `0.0150` |
| 4 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.2236` | `0.0100` |
| 5 | `ANOMALY_TYPE` | `ORDERING_BIC8` | `0.0715` | `0.0803` | `0.0088` |
| 6 | `BIC8_PATH` | `ORDERING_DETAILS` | `0.0767` | `0.0843` | `0.0075` |
| 7 | `ANOMALY_TYPE` | `EPOCH_SECONDS` | `0.0076` | `0.0143` | `0.0067` |
| 8 | `ORDERING_TOKENS` | `ORDERING_DETAILS` | `0.3432` | `0.3494` | `0.0062` |
| 9 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6235` | `0.0059` |
| 10 | `ORDERING_TYPE` | `ORDERING_TOKENS` | `0.0271` | `0.0213` | `0.0058` |
| 11 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_DETAILS` | `0.0478` | `0.0533` | `0.0055` |
| 12 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5758` | `0.5704` | `0.0054` |
| 13 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_TOKENS` | `0.0267` | `0.0214` | `0.0053` |
| 14 | `BIC8_PATH` | `CURRENCY_CODE` | `0.2929` | `0.2979` | `0.0050` |
| 15 | `BENEFICIARY_TOKENS` | `BENEFICIARY_DETAILS` | `0.3335` | `0.3382` | `0.0047` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `USD_AMOUNT` | `0.0961` | `0.1112` | `0.0150` |
| 2 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.1445` | `0.0120` |
| 3 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.1336` | `0.0114` |
| 4 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.1337` | `0.0107` |
| 5 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.1248` | `0.0105` |
| 6 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.1919` | `0.0089` |
| 7 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.1921` | `0.0087` |
| 8 | `PARTICIPANT_COUNT` | `CURRENCY_CONVERSION_COUNT` | `0.6176` | `0.6235` | `0.0059` |
| 9 | `TRANSACTION_TYPE_CODE` | `CURRENCY_CONVERSION_COUNT` | `0.5579` | `0.5625` | `0.0045` |
| 10 | `ANOMALY_TYPE` | `ORDERING_TYPE` | `0.0636` | `0.0596` | `0.0040` |
| 11 | `CURRENCY_CONVERSION_COUNT` | `PARTICIPANT_COUNT` | `0.5348` | `0.5388` | `0.0040` |
| 12 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0448` | `0.0039` |
| 13 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.8907` | `0.0037` |
| 14 | `ANOMALY_TYPE` | `TOTAL_DURATION` | `0.0190` | `0.0224` | `0.0034` |
| 15 | `END_SWAP` | `B_CC` | `0.0034` | `0.0005` | `0.0029` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,046 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=412,991 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73548` | distinct ref=617,247 gen=616,696 |
| 4 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05356` | distinct ref=6,716 gen=6,731 |
| 5 | `ORDERING_BIC8` | `ref_categorical` | `0.05176` | distinct ref=6,958 gen=6,945 |
| 6 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.04517` | base_metric |
| 7 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.04381` | tag_length |
| 8 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.04337` | base_metric |
| 9 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.04167` | base_metric |
| 10 | `graph_endpoint.out_w` | `graph` | `0.03648` | log_40bins |
| 11 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.03568` | base_metric |
| 12 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.03437` | base_metric |
| 13 | `graph_hop.in_unw` | `graph` | `0.03176` | log_40bins |
| 14 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.03151` | base_metric |
| 15 | `graph_endpoint.in_unw` | `graph` | `0.03120` | log_40bins |
| 16 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.03092` | base_metric |
| 17 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.03053` | tag_length |
| 18 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.02990` | base_metric |
| 19 | `graph_hop.out_unw` | `graph` | `0.02976` | log_40bins |
| 20 | `graph_endpoint.out_unw` | `graph` | `0.02913` | log_40bins |
| 21 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02788` | base_metric |
| 22 | `graph_hop.out_w` | `graph` | `0.02733` | log_40bins |
| 23 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02619` | tag_length |
| 24 | `graph_hop.in_w` | `graph` | `0.02584` | log_40bins |
| 25 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02581` | base_metric |
| 26 | `graph_endpoint.in_w` | `graph` | `0.02543` | log_40bins |
| 27 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.02385` | base_metric |
| 28 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.02381` | tag_length |
| 29 | `ORDERING_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.02270` | tag_length |
| 30 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02238` | tag_length |
| 31 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 32 | `BENEFICIARY_TOKENS.tag_len[chr]` | `tokens_tag_len` | `0.01973` | tag_length |
| 33 | `ORDERING_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01907` | tag_length |
| 34 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.01870` | base_metric |
| 35 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01852` | tag_length |
| 36 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01730` | base_metric |
| 37 | `ORDERING_TOKENS.tag_count` | `text_metric` | `0.01700` | base_metric |
| 38 | `ORDERING_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.01689` | tag_length |
| 39 | `ORDERING_TOKENS.tag_count[separator]` | `tokens_tag_count` | `0.01680` | per_row_count |
| 40 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01619` | tag_length |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
