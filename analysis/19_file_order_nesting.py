"""File-order check on the raw CSV (romance groups early in the file?) and the workshop 'nesting' hint."""
import csv, sys, collections
from _db import q, con
q("Workshop hint 'nesting': first middle bank in the sender's own currency zone, vs chance", """WITH home AS (SELECT o_cc cc, arg_max(CURRENCY_CODE, n) hc FROM (SELECT o_cc, CURRENCY_CODE, count(*) n FROM p GROUP BY 1,2) GROUP BY 1),
  m AS (SELECT o_cc, substr(split_part(BIC8_PATH,';',2),5,2) mid_cc FROM p WHERE PARTICIPANT_COUNT>=3 AND NOT has_gap AND split_part(BIC8_PATH,';',1)=ORDERING_BIC8 USING SAMPLE 600000 ROWS),
  z AS (SELECT ho.hc o_hc, hm.hc m_hc FROM m JOIN home ho ON ho.cc=m.o_cc JOIN home hm ON hm.cc=m.mid_cc),
  base AS (SELECT m_hc zone, count(*)*1.0/sum(count(*)) over() s FROM z GROUP BY 1)
  SELECT round(100*avg((z.o_hc=z.m_hc)::int),2) actual_pct_same_zone, round(100*avg(base.s),2) expected_if_random FROM z JOIN base ON base.zone=z.o_hc""")

csv.field_size_limit(10**9)
path = sys.argv[1]
pos = collections.defaultdict(list); n = 0
with open(path, newline='', encoding='utf-8') as f:
    r = csv.reader(f); h = next(r); ai = h.index('ANOMALY_TYPE')
    for row in r:
        if row[ai]: pos[row[ai]].append(n)
        n += 1
print(f"\n### Position in the raw file of each anomaly type (rows: {n:,}); share of file that has passed at each quantile")
for k, v in sorted(pos.items()):
    v.sort(); qs = [v[int(len(v) * x) - (1 if x == 1 else 0)] / n for x in (0, 0.25, 0.5, 0.75, 1)]
    runs = sum(1 for i in range(1, len(v)) if v[i] != v[i - 1] + 1) + 1
    print(f"{k}: n={len(v)}, first..last file position {qs[0]:.3f} {qs[1]:.3f} {qs[2]:.3f} {qs[3]:.3f} {qs[4]:.3f}, contiguous blocks={runs}")
