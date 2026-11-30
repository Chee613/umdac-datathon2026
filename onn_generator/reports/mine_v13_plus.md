# score_plus: `mine_v13`

- **Your Local Proxy Score (score.py, unchanged): 98.55 / 100**
- **Extended score (+ account graph + character mix, 80/20): 98.48 / 100**
- Sender accounts that also receive: generated 49.9% vs real 50.0%
- Rows identical to an original row: 0

## Extra checks (lower = better; noise floor = real sample B vs real sample A)
| check | value | noise floor | excess |
|---|---:|---:|---:|
| sender_degree | 0.0102 | 0.0099 | 0.0003 |
| receiver_degree | 0.0087 | 0.0050 | 0.0037 |
| pair_multiplicity | 0.0493 | 0.0085 | 0.0408 |
| receivers_per_sender | 0.0033 | 0.0036 | 0.0000 |
| ORDERING_DETAILS_char_mix | 0.0396 | 0.0012 | 0.0384 |
| BENEFICIARY_DETAILS_char_mix | 0.0413 | 0.0012 | 0.0401 |
| accounts_in_both_roles | 0.0012 | 0.0004 | 0.0008 |

Mean excess of the extra checks: 0.0177. Weights are a design choice; the official formula is not published.
