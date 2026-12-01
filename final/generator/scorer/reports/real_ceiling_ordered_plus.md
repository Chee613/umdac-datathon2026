# score_plus: `real_ceiling_ordered`

- **Your Local Proxy Score (score.py, unchanged): 99.31 / 100**
- **Extended score (+ account graph + character mix, 80/20): 99.45 / 100**
- Sender accounts that also receive: generated 49.9% vs real 50.0%
- Rows identical to an original row: not checked (use --full-data)

## Extra checks (lower = better; noise floor = real sample B vs real sample A)
| check | value | noise floor | excess |
|---|---:|---:|---:|
| sender_degree | 0.0099 | 0.0099 | 0.0000 |
| receiver_degree | 0.0050 | 0.0050 | 0.0000 |
| pair_multiplicity | 0.0085 | 0.0085 | 0.0000 |
| receivers_per_sender | 0.0036 | 0.0036 | 0.0000 |
| ORDERING_DETAILS_char_mix | 0.0012 | 0.0012 | 0.0000 |
| BENEFICIARY_DETAILS_char_mix | 0.0012 | 0.0012 | 0.0000 |
| accounts_in_both_roles | 0.0004 | 0.0004 | 0.0000 |

Mean excess of the extra checks: 0.0000. Weights are a design choice; the official formula is not published.
