# score_plus: `phase6_v33_a`

- **Your Local Proxy Score (score.py, unchanged): 99.10 / 100**
- **Extended score (+ account graph + character mix, 80/20): 99.10 / 100**
- Sender accounts that also receive: generated 49.5% vs real 49.8%
- Rows identical to an original row: not checked (use --full-data)

## Extra checks (lower = better; noise floor = real sample B vs real sample A)
| check | value | noise floor | excess |
|---|---:|---:|---:|
| sender_degree | 0.0255 | 0.0156 | 0.0099 |
| receiver_degree | 0.0234 | 0.0106 | 0.0128 |
| pair_multiplicity | 0.0099 | 0.0078 | 0.0021 |
| receivers_per_sender | 0.0083 | 0.0020 | 0.0063 |
| ORDERING_DETAILS_char_mix | 0.0143 | 0.0014 | 0.0129 |
| BENEFICIARY_DETAILS_char_mix | 0.0179 | 0.0011 | 0.0167 |
| accounts_in_both_roles | 0.0023 | 0.0011 | 0.0012 |

Mean excess of the extra checks: 0.0089. Weights are a design choice; the official formula is not published.
