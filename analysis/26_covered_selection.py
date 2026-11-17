"""v4: what decides which bank pairs are Covered?"""
from _db import q, con
con.execute("""CREATE TEMP TABLE c AS SELECT ORDERING_BIC8 ob, BENEFICIARY_BIC8 bb, o_cc, b_cc, PARTICIPANT_COUNT pc, TRANSACTION_TYPE_CODE tt, CURRENCY_CODE ccy
  FROM p WHERE split_part(BIC8_PATH,';',1)=ORDERING_BIC8 AND split_part(BIC8_PATH,';',path_len)=BENEFICIARY_BIC8""")
# pair label from non-direct payments; pair volume from ALL payments of the pair
con.execute("""CREATE TEMP TABLE pr AS SELECT ob, bb, any_value(o_cc) o_cc, any_value(b_cc) b_cc, count(*) n_all, count(*) FILTER (pc>=3) n_nd, bool_or(tt='Covered') cov FROM c GROUP BY 1,2""")
con.execute("CREATE TEMP TABLE prl AS SELECT * FROM pr WHERE n_nd>=3")
con.execute("CREATE TEMP TABLE sz AS SELECT b, n, ntile(10) OVER (ORDER BY n) dec, percent_rank() OVER (ORDER BY n DESC) top FROM (SELECT ob b, count(*) n FROM c GROUP BY 1)")
con.execute("CREATE TEMP TABLE rz AS SELECT b, n, ntile(10) OVER (ORDER BY n) dec FROM (SELECT bb b, count(*) n FROM c GROUP BY 1)")
con.execute("CREATE TEMP TABLE sp AS SELECT ob, avg(cov::int) prop, count(*) pairs FROM prl GROUP BY 1")
q("C1 sender propensity (share of its pairs Covered) by sender size decile", "SELECT sz.dec, count(*) banks, round(median(prop),3) med_prop, round(avg((prop>0.05)::int),3) share_above_5pct FROM sp JOIN sz ON sz.b=sp.ob WHERE pairs>=20 GROUP BY 1 ORDER BY 1")
q("C2 hub senders (propensity > 5%, 40+ pairs): Covered share by the pair's volume rank within that sender", """WITH h AS (SELECT ob FROM sp WHERE prop>0.05 AND pairs>=40), r AS (SELECT prl.*, ntile(5) OVER (PARTITION BY prl.ob ORDER BY n_all DESC) q5 FROM prl JOIN h USING(ob))
  SELECT q5 volume_fifth_1_busiest, count(*) pairs, round(avg(cov::int),3) covered FROM r GROUP BY 1 ORDER BY 1""")
q("C3 hub senders: Covered share by receiver size decile", """WITH h AS (SELECT ob FROM sp WHERE prop>0.05 AND pairs>=40) SELECT rz.dec, count(*) pairs, round(avg(cov::int),3) covered FROM prl JOIN h USING(ob) JOIN rz ON rz.b=prl.bb GROUP BY 1 ORDER BY 1""")
q("C4 hub senders: Covered share by same country / same currency zone", """WITH h AS (SELECT ob FROM sp WHERE prop>0.05 AND pairs>=40), home AS (SELECT o_cc cc, arg_max(ccy, n) hc FROM (SELECT o_cc, ccy, count(*) n FROM c GROUP BY 1,2) GROUP BY 1)
  SELECT prl.o_cc=prl.b_cc same_country, ho.hc=hb.hc same_zone, count(*) pairs, round(avg(cov::int),3) covered FROM prl JOIN h USING(ob) JOIN home ho ON ho.cc=prl.o_cc JOIN home hb ON hb.cc=prl.b_cc GROUP BY 1,2 ORDER BY 1,2""")
q("C5 is the receiver also a hub sender? Covered share (hub senders only)", """WITH h AS (SELECT ob FROM sp WHERE prop>0.05 AND pairs>=40) SELECT (prl.bb IN (SELECT ob FROM h)) receiver_is_hub, count(*) pairs, round(avg(cov::int),3) covered FROM prl JOIN h USING(ob) GROUP BY 1""")
q("C6 reciprocity: if A->B is Covered, is B->A Covered? (both directions observed, A hub)", """WITH h AS (SELECT ob FROM sp WHERE prop>0.05 AND pairs>=40) SELECT a.cov fwd, count(*) n, round(avg(b.cov::int),3) reverse_cov FROM prl a JOIN prl b ON b.ob=a.bb AND b.bb=a.ob WHERE a.ob IN (SELECT ob FROM h) AND a.bb IN (SELECT ob FROM h) GROUP BY 1""")
q("C7 does a non-hub receiver get Covered from all hubs or from one? (receivers with Covered pairs from 2+ hubs)", """WITH h AS (SELECT ob FROM sp WHERE prop>0.05 AND pairs>=40), x AS (SELECT bb, count(*) hub_pairs, sum(cov::int) cov_pairs FROM prl JOIN h USING(ob) GROUP BY 1 HAVING count(*)>=4)
  SELECT CASE WHEN cov_pairs=0 THEN 'never' WHEN cov_pairs=hub_pairs THEN 'always' ELSE 'some' END k, count(*) receivers, round(avg(cov_pairs*1.0/hub_pairs),3) mean_share FROM x GROUP BY 1""")
q("C8 within one hub, Covered pairs vs others: correlation of receiver Covered-ness across hubs (is it a receiver trait?)", """WITH h AS (SELECT ob FROM sp WHERE prop>0.05 AND pairs>=40), x AS (SELECT bb, ob, cov FROM prl JOIN h USING(ob)), rr AS (SELECT bb, avg(cov::int) rs, count(*) k FROM x GROUP BY 1 HAVING count(*)>=3)
  SELECT round(corr(x.cov::int, (rr.rs*rr.k - x.cov::int)/(rr.k-1)),3) corr_with_other_hubs_on_same_receiver, count(*) n FROM x JOIN rr USING(bb)""")
q("C9 Covered pairs among hub senders: share of the pair's payments that are direct (Covered pairs still go direct sometimes?)", """WITH h AS (SELECT ob FROM sp WHERE prop>0.05 AND pairs>=40) SELECT cov, count(*) pairs, round(sum(n_all-n_nd)*1.0/sum(n_all),3) direct_share, round(avg(n_all),1) avg_payments FROM pr JOIN h USING(ob) WHERE n_nd>=3 GROUP BY 1""")
q("C10 list of hub senders and their propensity", "SELECT ob, round(prop,3) prop, pairs FROM sp WHERE prop>0.05 AND pairs>=40 ORDER BY prop DESC", 25)
