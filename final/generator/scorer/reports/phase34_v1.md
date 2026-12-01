# Local Scorer Report: `phase34_v1`

- **Target:** `final_round/submission/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **94.75 / 100** (composite distance `0.05249`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.01969` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.12790` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00439` (max `0.1137`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.08863` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00252` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 297,312 |
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 119,205 |
| `BIC8_PATH` | `0.75060` | `0.01860` | 617,247 | 634,364 |
| `BENEFICIARY_BIC8` | `0.08832` | `0.03354` | 6,716 | 5,299 |
| `ORDERING_BIC8` | `0.05263` | `0.00904` | 6,958 | 6,896 |
| `CURRENCY_CODE` | `0.02068` | `0.02068` | 155 | 154 |
| `TRANSACTION_TYPE_CODE` | `0.00903` | `0.00903` | 3 | 3 |
| `CURRENCY_CONVERSION_COUNT` | `0.00305` | `0.00305` | 14 | 13 |
| `BENEFICIARY_TYPE` | `0.00285` | `0.00285` | 2 | 2 |
| `PARTICIPANT_COUNT` | `0.00238` | `0.00238` | 15 | 14 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00067` | `0.00067` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00009` | `0.00009` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,089 | 348,975 | 293,208 | 49/50 | `0.1049` | `0.1876` | `0.0833` | `0.1819` | `0.0991` |
| `hop` (top-50 edges: 38/50) | 7,505 | 7,254 | 563,707 | 555,217 | 49/50 | `0.0824` | `0.0969` | `0.0789` | `0.0925` | `0.0160` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `BENEFICIARY_ACCOUNT` | `BENEFICIARY_BIC8` | `0.5758` | `0.4621` | `0.1137` |
| 2 | `BENEFICIARY_BIC8` | `BENEFICIARY_ACCOUNT` | `0.1395` | `0.0286` | `0.1109` |
| 3 | `ORDERING_ACCOUNT` | `ORDERING_TOKENS` | `0.3437` | `0.2561` | `0.0876` |
| 4 | `ORDERING_ACCOUNT` | `ORDERING_DETAILS` | `0.3238` | `0.2522` | `0.0716` |
| 5 | `BENEFICIARY_TYPE` | `BENEFICIARY_ACCOUNT` | `0.0936` | `0.0245` | `0.0691` |
| 6 | `BIC8_PATH` | `BENEFICIARY_ACCOUNT` | `0.0741` | `0.0174` | `0.0568` |
| 7 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0468` | `0.0563` |
| 8 | `ORDERING_BIC8` | `ORDERING_TOKENS` | `0.0944` | `0.0490` | `0.0454` |
| 9 | `ORDERING_TOKENS` | `ORDERING_ACCOUNT` | `0.1137` | `0.0697` | `0.0440` |
| 10 | `ORDERING_TOKENS` | `ORDERING_BIC8` | `0.0900` | `0.0467` | `0.0433` |
| 11 | `ORDERING_BIC8` | `ORDERING_ACCOUNT` | `0.2135` | `0.1705` | `0.0431` |
| 12 | `ORDERING_DETAILS` | `ORDERING_ACCOUNT` | `0.1109` | `0.0703` | `0.0406` |
| 13 | `ANOMALY_TYPE` | `BENEFICIARY_BIC8` | `0.0734` | `0.1095` | `0.0361` |
| 14 | `ORDERING_DETAILS` | `ORDERING_BIC8` | `0.0862` | `0.0546` | `0.0315` |
| 15 | `ORDERING_BIC8` | `ORDERING_DETAILS` | `0.0873` | `0.0559` | `0.0313` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `ANOMALY_TYPE` | `HLAST_CC` | `0.1830` | `0.0594` | `0.1237` |
| 2 | `ANOMALY_TYPE` | `B_CC` | `0.1834` | `0.0602` | `0.1232` |
| 3 | `O_TEXT_STYLE` | `O_CC` | `0.1325` | `0.0217` | `0.1108` |
| 4 | `O_TEXT_STYLE` | `H1_CC` | `0.1143` | `0.0195` | `0.0948` |
| 5 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0468` | `0.0563` |
| 6 | `ANOMALY_TYPE` | `O_CC` | `0.1231` | `0.0700` | `0.0530` |
| 7 | `ANOMALY_TYPE` | `H1_CC` | `0.1222` | `0.0716` | `0.0506` |
| 8 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.8473` | `0.0397` |
| 9 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0069` | `0.0340` |
| 10 | `CURRENCY_CODE` | `O_CC` | `0.8067` | `0.7738` | `0.0329` |
| 11 | `O_CC` | `O_TEXT_STYLE` | `0.0236` | `0.0038` | `0.0198` |
| 12 | `H1_CC` | `O_TEXT_STYLE` | `0.0204` | `0.0035` | `0.0169` |
| 13 | `ANOMALY_TYPE` | `PARTICIPANT_COUNT` | `0.0032` | `0.0195` | `0.0163` |
| 14 | `ANOMALY_TYPE` | `TRANSACTION_TYPE_CODE` | `0.0025` | `0.0181` | `0.0156` |
| 15 | `H1_CC` | `CURRENCY_CODE` | `0.6563` | `0.6413` | `0.0150` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_TOKENS.tag_len[truncation]` | `tokens_tag_len` | `1.00000` | tag_length |
| 2 | `BENEFICIARY_TOKENS.tag_len[truncation]` | `tokens_tag_len` | `1.00000` | tag_length |
| 3 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=297,312 |
| 4 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=119,205 |
| 5 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.75060` | distinct ref=617,247 gen=634,364 |
| 6 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.39636` | tag_length |
| 7 | `BENEFICIARY_ACCOUNT.tx_per_acct` | `account_struct` | `0.35821` | distinct ref=413,452 gen=297,312 |
| 8 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.34896` | tag_length |
| 9 | `BENEFICIARY_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.34194` | tag_length |
| 10 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.33781` | tag_length |
| 11 | `BENEFICIARY_DETAILS.space_count` | `text_metric` | `0.32876` | base_metric |
| 12 | `BENEFICIARY_DETAILS.word_count` | `text_metric` | `0.29200` | base_metric |
| 13 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.26944` | tag_length |
| 14 | `BENEFICIARY_TOKENS.tag_len[post_code]` | `tokens_tag_len` | `0.26356` | tag_length |
| 15 | `BENEFICIARY_TOKENS.space_count` | `text_metric` | `0.24976` | base_metric |
| 16 | `BENEFICIARY_TOKENS.tag_count` | `text_metric` | `0.24236` | base_metric |
| 17 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.24152` | base_metric |
| 18 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.23743` | base_metric |
| 19 | `BENEFICIARY_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.23625` | tag_length |
| 20 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.23117` | base_metric |
| 21 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.22929` | base_metric |
| 22 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.22843` | tag_length |
| 23 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.22833` | tag_length |
| 24 | `ORDERING_TOKENS.punct_count` | `text_metric` | `0.22622` | base_metric |
| 25 | `ORDERING_TOKENS.tag_count` | `text_metric` | `0.22148` | base_metric |
| 26 | `ORDERING_TOKENS.word_count` | `text_metric` | `0.21206` | base_metric |
| 27 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.21167` | base_metric |
| 28 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.21064` | base_metric |
| 29 | `ORDERING_TOKENS.space_count` | `text_metric` | `0.20785` | base_metric |
| 30 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.20365` | base_metric |
| 31 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.20277` | base_metric |
| 32 | `graph_endpoint.in_unw` | `graph` | `0.18757` | log_40bins |
| 33 | `BENEFICIARY_DETAILS.char_len` | `text_metric` | `0.18687` | base_metric |
| 34 | `graph_endpoint.in_w` | `graph` | `0.18187` | log_40bins |
| 35 | `BENEFICIARY_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.17395` | tag_length |
| 36 | `ORDERING_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.16774` | per_row_count |
| 37 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.16654` | tag_length |
| 38 | `ORDERING_ACCOUNT.tx_per_acct` | `account_struct` | `0.15840` | distinct ref=150,631 gen=119,205 |
| 39 | `BENEFICIARY_TOKENS.tag_count[other_words]` | `tokens_tag_count` | `0.14454` | per_row_count |
| 40 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.14322` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
