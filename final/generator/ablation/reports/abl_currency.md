# Local Scorer Report: `abl_currency`

- **Target:** `C:/Users/Chee/AppData/Local/Temp/claude/54d471a26ce2280b/4d7005b7-aebd-4811-b4a9-be0b4937e12b/scratchpad/ablate/sub/output.csv` (`1,000,000` rows vs `1,000,000` reference rows)
- **Local Proxy Composite Score:** **98.95 / 100** (composite distance `0.01047`, lower is better)

## Pillar Summary
| Pillar | Weight | Distance / Error (lower = better) |
|---|---:|---:|
| Distribution Similarity (16 non-text cols JSD) | 30% | `0.00949` |
| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `0.01110` |
| Statistical Relationships (20x20 Theil's U MAE) | 30% | `0.00510` (max `0.3360`) |
| Graph Fidelity (Endpoint + Hop graphs) | 15% | `0.02212` |
| *Diagnostic: Extended Structural Theil's U MAE* | — | `0.00989` |

## Categorical Columns (Unbucketed vs Top-200 JSD)
| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |
|---|---:|---:|---:|---:|
| `ORDERING_ACCOUNT` | `1.00000` | `0.26398` | 150,631 | 149,060 |
| `BENEFICIARY_ACCOUNT` | `1.00000` | `0.22414` | 413,452 | 413,013 |
| `BIC8_PATH` | `0.73548` | `0.00877` | 617,247 | 616,692 |
| `BENEFICIARY_BIC8` | `0.05349` | `0.00910` | 6,716 | 6,731 |
| `ORDERING_BIC8` | `0.05178` | `0.00844` | 6,958 | 6,943 |
| `CURRENCY_CODE` | `0.00923` | `0.00923` | 155 | 154 |
| `CURRENCY_CONVERSION_COUNT` | `0.00324` | `0.00324` | 14 | 15 |
| `PARTICIPANT_COUNT` | `0.00270` | `0.00270` | 15 | 15 |
| `ANOMALY_TYPE` | `0.00092` | `0.00092` | 7 | 7 |
| `ORDERING_TYPE` | `0.00032` | `0.00032` | 2 | 2 |
| `CONTINUITY_QFLAG` | `0.00015` | `0.00015` | 2 | 2 |
| `TRANSACTION_TYPE_CODE` | `0.00007` | `0.00007` | 3 | 3 |
| `BENEFICIARY_TYPE` | `0.00001` | `0.00001` | 2 | 2 |

## Graph Checks
| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `endpoint` | 7,443 | 7,440 | 348,975 | 349,908 | 49/50 | `0.0286` | `0.0299` | `0.0362` | `0.0254` | `0.0053` |
| `hop` (top-50 edges: 43/50) | 7,505 | 7,481 | 563,707 | 565,107 | 50/50 | `0.0299` | `0.0313` | `0.0275` | `0.0269` | `0.0044` |

## 15 Worst Theil's U Pairs (20x20 Official Columns)
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `CURRENCY_CODE` | `ORDERING_BIC8` | `0.3411` | `0.0051` | `0.3360` |
| 2 | `ORDERING_BIC8` | `CURRENCY_CODE` | `0.3102` | `0.0046` | `0.3056` |
| 3 | `BIC8_PATH` | `CURRENCY_CODE` | `0.2929` | `0.0246` | `0.2683` |
| 4 | `ORDERING_ACCOUNT` | `CURRENCY_CODE` | `0.2459` | `0.0108` | `0.2351` |
| 5 | `CURRENCY_CODE` | `ORDERING_ACCOUNT` | `0.0938` | `0.0042` | `0.0896` |
| 6 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0335` | `0.0696` |
| 7 | `CURRENCY_CONVERSION_COUNT` | `CURRENCY_CODE` | `0.0354` | `0.0005` | `0.0349` |
| 8 | `CURRENCY_CODE` | `ORDERING_DETAILS` | `0.0353` | `0.0008` | `0.0345` |
| 9 | `CURRENCY_CODE` | `BENEFICIARY_BIC8` | `0.0390` | `0.0052` | `0.0338` |
| 10 | `CURRENCY_CODE` | `BIC8_PATH` | `0.0353` | `0.0030` | `0.0323` |
| 11 | `ORDERING_DETAILS` | `CURRENCY_CODE` | `0.0317` | `0.0007` | `0.0310` |
| 12 | `CURRENCY_CODE` | `ORDERING_TOKENS` | `0.0306` | `0.0010` | `0.0296` |
| 13 | `BENEFICIARY_BIC8` | `CURRENCY_CODE` | `0.0326` | `0.0043` | `0.0282` |
| 14 | `ORDERING_TOKENS` | `CURRENCY_CODE` | `0.0265` | `0.0009` | `0.0256` |
| 15 | `BENEFICIARY_ACCOUNT` | `CURRENCY_CODE` | `0.0359` | `0.0135` | `0.0224` |

## 15 Worst Extended Structural Theil's U Pairs
| Rank | X (Predicted) | Y (Given) | U_ref(X\|Y) | U_gen(X\|Y) | \|Diff\| |
|---:|---|---|---:|---:|---:|
| 1 | `CURRENCY_CODE` | `H1_CC` | `0.8870` | `0.0044` | `0.8826` |
| 2 | `CURRENCY_CODE` | `O_CC` | `0.8067` | `0.0043` | `0.8024` |
| 3 | `H1_CC` | `CURRENCY_CODE` | `0.6563` | `0.0032` | `0.6531` |
| 4 | `O_IS_IBAN` | `CURRENCY_CODE` | `0.5967` | `0.0001` | `0.5966` |
| 5 | `O_CC` | `CURRENCY_CODE` | `0.5968` | `0.0032` | `0.5936` |
| 6 | `CURRENCY_CODE` | `O_IS_IBAN` | `0.1480` | `0.0000` | `0.1480` |
| 7 | `ANOMALY_TYPE` | `CURRENCY_CODE` | `0.1031` | `0.0335` | `0.0696` |
| 8 | `O_TEXT_STYLE` | `CURRENCY_CODE` | `0.0410` | `0.0004` | `0.0406` |
| 9 | `CURRENCY_CONVERSION_COUNT` | `CURRENCY_CODE` | `0.0354` | `0.0005` | `0.0349` |
| 10 | `CURRENCY_CODE` | `HLAST_CC` | `0.0347` | `0.0041` | `0.0306` |
| 11 | `CURRENCY_CODE` | `B_CC` | `0.0322` | `0.0041` | `0.0280` |
| 12 | `HLAST_CC` | `CURRENCY_CODE` | `0.0270` | `0.0032` | `0.0238` |
| 13 | `B_CC` | `CURRENCY_CODE` | `0.0250` | `0.0032` | `0.0218` |
| 14 | `USD_AMOUNT` | `CURRENCY_CODE` | `0.0222` | `0.0008` | `0.0214` |
| 15 | `TOTAL_DURATION` | `CURRENCY_CODE` | `0.0190` | `0.0006` | `0.0185` |

## All Features Sorted by Worst JSD (Top 40)
| Rank | Feature | Group | JSD (base 2) | Detail |
|---:|---|---|---:|---|
| 1 | `ORDERING_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=150,631 gen=149,060 |
| 2 | `BENEFICIARY_ACCOUNT [raw_exact]` | `entity_raw_diagnostic` | `1.00000` | distinct ref=413,452 gen=413,013 |
| 3 | `BIC8_PATH [raw_exact]` | `entity_raw_diagnostic` | `0.73548` | distinct ref=617,247 gen=616,692 |
| 4 | `ORDERING_DETAILS.letter_count` | `text_metric` | `0.05675` | base_metric |
| 5 | `BENEFICIARY_BIC8` | `ref_categorical` | `0.05349` | distinct ref=6,716 gen=6,731 |
| 6 | `ORDERING_BIC8` | `ref_categorical` | `0.05178` | distinct ref=6,958 gen=6,943 |
| 7 | `ORDERING_DETAILS.space_count` | `text_metric` | `0.04582` | base_metric |
| 8 | `ORDERING_DETAILS.digit_count` | `text_metric` | `0.03871` | base_metric |
| 9 | `ORDERING_DETAILS.punct_count` | `text_metric` | `0.03735` | base_metric |
| 10 | `ORDERING_DETAILS.word_count` | `text_metric` | `0.03699` | base_metric |
| 11 | `graph_endpoint.out_w` | `graph` | `0.03617` | log_40bins |
| 12 | `ORDERING_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.03562` | tag_length |
| 13 | `ORDERING_TOKENS.tag_len[numerical]` | `tokens_tag_len` | `0.03289` | tag_length |
| 14 | `graph_hop.in_unw` | `graph` | `0.03132` | log_40bins |
| 15 | `ORDERING_DETAILS.char_len` | `text_metric` | `0.03013` | base_metric |
| 16 | `graph_hop.out_unw` | `graph` | `0.02991` | log_40bins |
| 17 | `graph_endpoint.in_unw` | `graph` | `0.02988` | log_40bins |
| 18 | `graph_endpoint.out_unw` | `graph` | `0.02855` | log_40bins |
| 19 | `ORDERING_TOKENS.tag_len[line_break]` | `tokens_tag_len` | `0.02847` | tag_length |
| 20 | `BENEFICIARY_TOKENS.letter_count` | `text_metric` | `0.02800` | base_metric |
| 21 | `BENEFICIARY_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.02792` | tag_length |
| 22 | `graph_hop.out_w` | `graph` | `0.02755` | log_40bins |
| 23 | `graph_hop.in_w` | `graph` | `0.02693` | log_40bins |
| 24 | `graph_endpoint.in_w` | `graph` | `0.02545` | log_40bins |
| 25 | `BENEFICIARY_TOKENS.punct_count` | `text_metric` | `0.02442` | base_metric |
| 26 | `BENEFICIARY_TOKENS.tag_len[other_words]` | `tokens_tag_len` | `0.02180` | tag_length |
| 27 | `graph_endpoint.top50_node_miss` | `graph` | `0.02000` | overlap=49/50 |
| 28 | `BENEFICIARY_TOKENS.tag_len[city]` | `tokens_tag_len` | `0.01958` | tag_length |
| 29 | `ORDERING_TOKENS.tag_len[first_name]` | `tokens_tag_len` | `0.01892` | tag_length |
| 30 | `BENEFICIARY_TOKENS.tag_len[street]` | `tokens_tag_len` | `0.01858` | tag_length |
| 31 | `ORDERING_DETAILS.line_count` | `text_metric` | `0.01830` | base_metric |
| 32 | `ORDERING_TOKENS.digit_count` | `text_metric` | `0.01811` | base_metric |
| 33 | `ORDERING_TOKENS.tag_len[company_keyword]` | `tokens_tag_len` | `0.01768` | tag_length |
| 34 | `ORDERING_TOKENS.tag_len[business]` | `tokens_tag_len` | `0.01762` | tag_length |
| 35 | `ORDERING_TOKENS.letter_count` | `text_metric` | `0.01596` | base_metric |
| 36 | `BENEFICIARY_TOKENS.char_len` | `text_metric` | `0.01587` | base_metric |
| 37 | `BENEFICIARY_DETAILS.digit_count` | `text_metric` | `0.01551` | base_metric |
| 38 | `ORDERING_TOKENS.char_len` | `text_metric` | `0.01548` | base_metric |
| 39 | `BENEFICIARY_TOKENS.tag_len[last_name]` | `tokens_tag_len` | `0.01542` | tag_length |
| 40 | `BENEFICIARY_TOKENS.word_count` | `text_metric` | `0.01527` | base_metric |

## Explicit Grader Assumptions
- JSD uses base-2 logarithm (range [0, 1]).
- Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).
- High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.
- Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.
- Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.
- Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.
