| Run | Score | Distance | Dist JSD | Text JSD | Theil's U MAE (max) | Graph |
|---|---:|---:|---:|---:|---:|---:|
| Naive baseline (team, their sample A) | 81.92 | 0.18078 | 0.07980 | 0.52590 | 0.03342 (0.8353) | 0.10226 |
| My naive v00 (this sample A) | 75.91 | 0.24089 | 0.09849 | 0.74752 | 0.03372 (0.8354) | 0.09563 |
| My structured v01 (placeholder text) | 84.18 | 0.15824 | 0.01109 | 0.58970 | 0.01113 (0.4620) | 0.02763 |
| **Mine final (mine_v18)** | 98.55 | 0.01448 | 0.00958 | 0.02827 | 0.00097 (0.0196) | 0.02835 |
| Team champion re-scored (this sample A) | 99.05 | 0.00952 | 0.00957 | 0.01176 | 0.00078 (0.0155) | 0.02322 |
| Team champion as reported (their sample A) | 99.08 | 0.00924 | 0.00947 | 0.01139 | 0.00074 (0.0152) | 0.02220 |
| Real ceiling: sample B vs A (this sample A) | 99.31 | 0.00689 | 0.00916 | 0.00249 | 0.00031 (0.0098) | 0.02285 |
| Real ceiling as reported (their samples) | 99.31 | 0.00690 | 0.00943 | 0.00258 | 0.00031 (0.0078) | 0.02225 |

| Column (pillar-A JSD) | Mine | Team champion | Ceiling (B vs A) |
|---|---:|---:|---:|
| EPOCH_SECONDS | 0.00589 | 0.00512 | 0.00539 |
| USD_AMOUNT | 0.01007 | 0.00866 | 0.00574 |
| TOTAL_DURATION | 0.00563 | 0.00605 | 0.00561 |
| CURRENCY_CODE | 0.00701 | 0.00894 | 0.00710 |
| ORDERING_BIC8 | 0.05144 | 0.05210 | 0.05463 |
| BENEFICIARY_BIC8 | 0.05172 | 0.05264 | 0.05385 |
| CONTINUITY_QFLAG | 0.00081 | 0.00144 | 0.00137 |
| CURRENCY_CONVERSION_COUNT | 0.00216 | 0.00348 | 0.00182 |
| PARTICIPANT_COUNT | 0.00231 | 0.00300 | 0.00230 |
| TRANSACTION_TYPE_CODE | 0.00110 | 0.00142 | 0.00129 |
| ORDERING_TYPE | 0.00006 | 0.00052 | 0.00058 |
| BENEFICIARY_TYPE | 0.00064 | 0.00045 | 0.00016 |
| ANOMALY_TYPE | 0.00141 | 0.00072 | 0.00059 |
| ORDERING_ACCOUNT | 0.00732 | 0.00296 | 0.00238 |
| BENEFICIARY_ACCOUNT | 0.00451 | 0.00410 | 0.00242 |
| BIC8_PATH | 0.00120 | 0.00149 | 0.00125 |

Seed robustness (mine_v18 + seed_v16_s1, seed_v16_s2): scores 98.552, 98.608, 98.611; mean 98.590, range 0.059

| Ablation (rule switched off / naive alternative) | Score | dScore | dDist | dText | dTheil MAE | dGraph |
|---|---:|---:|---:|---:|---:|---:|
| Corridor (h1,hl) structure -> independent endpoint marginals | 97.69 | -0.858 | +0.00517 | +0.00042 | +0.00288 | +0.04038 |
| Hypergeometric 1-in-10 thinning -> multinomial (with replacement) | 98.51 | -0.046 | +0.00088 | +0.00068 | +0.00009 | +0.00002 |
| Stored Covered pair list -> Bernoulli(3.47 %) | 98.40 | -0.148 | +0.00502 | +0.00048 | +0.00071 | -0.00238 |
| hops[1] timezone -> ORDERING_BIC8 timezone | 98.53 | -0.017 | +0.00004 | +0.00056 | +0.00007 | +0.00000 |
| Route-imposes-currency (Luce, A=108, E=11.5) -> home currency of hops[1] only | 98.47 | -0.086 | +0.00182 | +0.00056 | +0.00057 | +0.00000 |
| Rounding mixture -> no rounding (raw 2-dp amounts) | 98.49 | -0.065 | +0.00161 | +0.00056 | +0.00007 | +0.00000 |
| Beneficiary mirror-country identity -> bank country | 98.32 | -0.229 | +0.00004 | +0.00882 | +0.00024 | +0.00000 |
| Account-fixed ordering body + noise template -> fresh ordering text per payment | 98.45 | -0.103 | +0.00004 | +0.00001 | +0.00338 | +0.00000 |
| Data-derived Faker locale mixtures -> country's own locale or en_US | 98.45 | -0.099 | +0.00004 | +0.00393 | -0.00001 | +0.00000 |
| Anomaly mechanisms (blocks, mules, amounts) -> random labels | 98.57 | +0.023 | +0.00010 | +0.00058 | +0.00025 | -0.00323 |
| Self-consistent herding of heavy accounts -> plain Monte Carlo | 98.48 | -0.076 | +0.00004 | +0.00297 | +0.00001 | +0.00000 |
| Residual singleton corridors kept apart from stored corridors -> independent pairing | 98.57 | +0.021 | +0.00018 | +0.00045 | +0.00021 | -0.00292 |
