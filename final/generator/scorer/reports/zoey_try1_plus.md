# score_plus: `zoey_try1`

- **Your Local Proxy Score (score.py, unchanged): 99.05 / 100**
- **Extended score (+ account graph + character mix, 80/20): 98.91 / 100**
- Sender accounts that also receive: generated 50.4% vs real 49.8%
- Rows identical to an original row: 0

## Extra checks (lower = better; noise floor = real sample B vs real sample A)
| check | value | noise floor | excess |
|---|---:|---:|---:|
| sender_degree | 0.0256 | 0.0156 | 0.0100 |
| receiver_degree | 0.0351 | 0.0106 | 0.0245 |
| pair_multiplicity | 0.0510 | 0.0078 | 0.0432 |
| receivers_per_sender | 0.0077 | 0.0020 | 0.0058 |
| ORDERING_DETAILS_char_mix | 0.0121 | 0.0014 | 0.0107 |
| BENEFICIARY_DETAILS_char_mix | 0.0166 | 0.0011 | 0.0154 |
| accounts_in_both_roles | 0.0063 | 0.0011 | 0.0052 |

Mean excess of the extra checks: 0.0164. Weights are a design choice; the official formula is not published.
