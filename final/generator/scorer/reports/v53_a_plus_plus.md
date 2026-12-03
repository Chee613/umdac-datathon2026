# score_plus: `v53_a_plus`

- **Your Local Proxy Score (score.py, unchanged): 99.33 / 100**
- **Extended score (+ account graph + character mix, 80/20): 99.36 / 100**
- Sender accounts that also receive: generated 50.5% vs real 50.0%
- Rows identical to an original row: not checked (use --full-data)

## Extra checks (lower = better; noise floor = real sample B vs real sample A)
| check | value | noise floor | excess |
|---|---:|---:|---:|
| sender_degree | 0.0128 | 0.0099 | 0.0029 |
| receiver_degree | 0.0137 | 0.0050 | 0.0087 |
| pair_multiplicity | 0.0126 | 0.0085 | 0.0041 |
| receivers_per_sender | 0.0057 | 0.0036 | 0.0022 |
| ORDERING_DETAILS_char_mix | 0.0069 | 0.0012 | 0.0057 |
| BENEFICIARY_DETAILS_char_mix | 0.0063 | 0.0012 | 0.0052 |
| accounts_in_both_roles | 0.0051 | 0.0004 | 0.0047 |

Mean excess of the extra checks: 0.0048. Weights are a design choice; the official formula is not published.
