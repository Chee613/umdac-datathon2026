# score_plus: `v50_a`

- **Your Local Proxy Score (score.py, unchanged): 99.30 / 100**
- **Extended score (+ account graph + character mix, 80/20): 99.32 / 100**
- Sender accounts that also receive: generated 49.6% vs real 50.0%
- Rows identical to an original row: not checked (use --full-data)

## Extra checks (lower = better; noise floor = real sample B vs real sample A)
| check | value | noise floor | excess |
|---|---:|---:|---:|
| sender_degree | 0.0143 | 0.0099 | 0.0044 |
| receiver_degree | 0.0145 | 0.0050 | 0.0095 |
| pair_multiplicity | 0.0119 | 0.0085 | 0.0034 |
| receivers_per_sender | 0.0077 | 0.0036 | 0.0041 |
| ORDERING_DETAILS_char_mix | 0.0103 | 0.0012 | 0.0091 |
| BENEFICIARY_DETAILS_char_mix | 0.0085 | 0.0012 | 0.0074 |
| accounts_in_both_roles | 0.0043 | 0.0004 | 0.0039 |

Mean excess of the extra checks: 0.0060. Weights are a design choice; the official formula is not published.
