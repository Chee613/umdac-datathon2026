"""Scam duration vs normal payments on the SAME EXACT bank path (strictest comparison for slide 15 / D11).

For every scam payment whose exact BIC8_PATH is also used by >= 1 normal payment, compare its duration
with the median duration of the normal payments on that path. Also re-counts Covered on shared vs new
(path start, path end) pairs, and the Direct counts used on slide 8.
Run from analysis/:  python 32_scam_same_path.py > out/32_scam_same_path.txt
(set PAYMENTS_PARQUET if data/payments.parquet is elsewhere)
"""
from _db import con, q

con.execute("""
CREATE OR REPLACE TEMP TABLE normal_path AS
SELECT BIC8_PATH, median(TOTAL_DURATION) AS n_med, count(*) AS n_cnt
FROM p WHERE ANOMALY_TYPE IS NULL GROUP BY BIC8_PATH
""")
con.execute("""
CREATE OR REPLACE TEMP TABLE scam AS
SELECT s.ANOMALY_TYPE AS label, s.TOTAL_DURATION AS dur, np.n_med, np.n_cnt
FROM p s LEFT JOIN normal_path np USING (BIC8_PATH)
WHERE s.ANOMALY_TYPE IN ('CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM','ROMANCE_SCAM')
""")

q("Scam payments whose exact bank path is also used by normal payments", """
SELECT label, count(*) AS scam_rows, count(n_med) AS on_shared_path,
       round(100.0*count(n_med)/count(*),1) AS pct_shared
FROM scam GROUP BY ALL ORDER BY label""")

q("Same exact path: median scam duration vs median of the path's normal median (seconds)", """
SELECT label, count(*) AS n,
       median(dur) AS scam_median_s, median(n_med) AS normal_median_s,
       median(dur - n_med) AS median_diff_s,
       round(100.0*avg(CASE WHEN abs(dur - n_med) <= 30 THEN 1 ELSE 0 END),1) AS pct_within_30s
FROM scam WHERE n_med IS NOT NULL GROUP BY ALL ORDER BY label""")

q("Same exact path: all three scam types pooled", """
SELECT count(*) AS n, median(dur) AS scam_median_s, median(n_med) AS normal_median_s,
       median(dur - n_med) AS median_diff_s,
       round(100.0*avg(CASE WHEN abs(dur - n_med) <= 30 THEN 1 ELSE 0 END),1) AS pct_within_30s
FROM scam WHERE n_med IS NOT NULL""")

q("Same exact path, multi-bank paths only (3+ visible banks)", """
SELECT count(*) AS n, median(s.TOTAL_DURATION - n_med) AS median_diff_s,
       round(100.0*avg(CASE WHEN abs(s.TOTAL_DURATION - n_med) <= 30 THEN 1 ELSE 0 END),1) AS pct_within_30s
FROM p s JOIN normal_path np USING (BIC8_PATH)
WHERE s.ANOMALY_TYPE IN ('CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM','ROMANCE_SCAM') AND s.path_len >= 3""")

q("Direct label vs 2-bank paths without '...' (slide 8)", """
SELECT count(*) FILTER (WHERE TRANSACTION_TYPE_CODE='Direct') AS direct_label,
       count(*) FILTER (WHERE TRANSACTION_TYPE_CODE='Direct' AND NOT has_gap) AS direct_no_gap,
       count(*) FILTER (WHERE TRANSACTION_TYPE_CODE='Direct' AND has_gap) AS direct_with_gap,
       count(*) AS n FROM p""")
