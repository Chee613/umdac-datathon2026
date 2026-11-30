# score_plus: `mine_v15`

- **Your Local Proxy Score (score.py, unchanged): 98.55 / 100**
- **Extended score (+ account graph + character mix, 80/20): 98.65 / 100**
- Sender accounts that also receive: generated 49.9% vs real 50.0%
- Rows identical to an original row: not checked (use --full-data)

## Extra checks (lower = better; noise floor = real sample B vs real sample A)
| check | value | noise floor | excess |
|---|---:|---:|---:|
| sender_degree | 0.0102 | 0.0099 | 0.0003 |
| receiver_degree | 0.0088 | 0.0050 | 0.0038 |
| pair_multiplicity | 0.0146 | 0.0085 | 0.0062 |
| receivers_per_sender | 0.0027 | 0.0036 | 0.0000 |
| ORDERING_DETAILS_char_mix | 0.0287 | 0.0012 | 0.0275 |
| BENEFICIARY_DETAILS_char_mix | 0.0301 | 0.0012 | 0.0289 |
| accounts_in_both_roles | 0.0013 | 0.0004 | 0.0008 |

Mean excess of the extra checks: 0.0096. Weights are a design choice; the official formula is not published.
