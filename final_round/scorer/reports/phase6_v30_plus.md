# score_plus: `phase6_v30`

- **Your Local Proxy Score (score.py, unchanged): 99.10 / 100**
- **Extended score (+ account graph + character mix, 80/20): 97.39 / 100**
- Sender accounts that also receive: generated 0.0% vs real 49.8%
- Rows identical to an original row: 0

## Extra checks (lower = better; noise floor = real sample B vs real sample A)
| check | value | noise floor | excess |
|---|---:|---:|---:|
| sender_degree | 0.0255 | 0.0156 | 0.0100 |
| receiver_degree | 0.0217 | 0.0106 | 0.0110 |
| pair_multiplicity | 0.0453 | 0.0078 | 0.0375 |
| receivers_per_sender | 0.0078 | 0.0020 | 0.0058 |
| ORDERING_DETAILS_char_mix | 0.0553 | 0.0014 | 0.0540 |
| BENEFICIARY_DETAILS_char_mix | 0.0463 | 0.0011 | 0.0451 |
| accounts_in_both_roles | 0.4977 | 0.0011 | 0.4966 |

Mean excess of the extra checks: 0.0943. Weights are a design choice; the official formula is not published.
