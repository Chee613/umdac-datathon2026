# score_plus: `v52_a`

- **Your Local Proxy Score (score.py, unchanged): 99.32 / 100**
- **Extended score (+ account graph + character mix, 80/20): 99.36 / 100**
- Sender accounts that also receive: generated 49.4% vs real 50.0%
- Rows identical to an original row: 0

## Extra checks (lower = better; noise floor = real sample B vs real sample A)
| check | value | noise floor | excess |
|---|---:|---:|---:|
| sender_degree | 0.0112 | 0.0099 | 0.0013 |
| receiver_degree | 0.0119 | 0.0050 | 0.0069 |
| pair_multiplicity | 0.0110 | 0.0085 | 0.0025 |
| receivers_per_sender | 0.0068 | 0.0036 | 0.0032 |
| ORDERING_DETAILS_char_mix | 0.0080 | 0.0012 | 0.0068 |
| BENEFICIARY_DETAILS_char_mix | 0.0076 | 0.0012 | 0.0064 |
| accounts_in_both_roles | 0.0054 | 0.0004 | 0.0049 |

Mean excess of the extra checks: 0.0046. Weights are a design choice; the official formula is not published.
