"""v4: (1) is the fat-finger slip applied before or after the rounding step? (2) are anomalies injected per payment or per customer?"""
import random, math
from _db import q, con

# ---------- 1. Fat finger vs rounding order ----------
# Observed: digit pattern of fat-finger amounts in their own currency (USD directly; EUR/GBP/CHF via the precise daily rate)
con.execute("""CREATE TEMP TABLE fx AS SELECT c, dt, mode(r) rate FROM (SELECT CURRENCY_CODE c, CAST(ts AS DATE) dt, round(USD_AMOUNT/100000, 7) r FROM p
  WHERE (CURRENCY_CODE='EUR' AND USD_AMOUNT BETWEEN 105000 AND 126000) OR (CURRENCY_CODE='GBP' AND USD_AMOUNT BETWEEN 115000 AND 142000) OR (CURRENCY_CODE='CHF' AND USD_AMOUNT BETWEEN 115000 AND 138000)) GROUP BY 1,2""")
con.execute("""CREATE TEMP TABLE own AS SELECT anom, CASE WHEN CURRENCY_CODE='USD' THEN USD_AMOUNT ELSE USD_AMOUNT/fx.rate END amt FROM p LEFT JOIN fx ON fx.c=CURRENCY_CODE AND fx.dt=CAST(ts AS DATE)
  WHERE CURRENCY_CODE IN ('USD','EUR','GBP','CHF') AND (CURRENCY_CODE='USD' OR fx.rate IS NOT NULL) AND (anom<>'NONE' OR EPOCH_SECONDS%25=0)""")
def pattern(where):
    return f"""SELECT count(*) n, round(100*avg((abs(amt-round(amt))<0.006)::int),1) whole, round(100*avg((abs(amt/100-round(amt/100))<0.00006)::int),1) mult100,
      round(100*avg((abs(amt/10-round(amt/10))<0.0006 AND NOT abs(amt/100-round(amt/100))<0.00006)::int),1) mult10_only FROM own WHERE {where}"""
q("O1 observed digit pattern in own currency: normal vs fat finger", pattern("anom='NONE'") + " UNION ALL " + pattern("anom='FAT_FINGER_MISTAKE'"))

# Simulation: draw real normal amounts, apply the two orders, compare with observed fat-finger pattern
rows = con.execute("SELECT amt FROM own WHERE anom='NONE' AND amt>=1 USING SAMPLE 200000 ROWS").fetchall()
amts = [r[0] for r in rows]
cents = lambda x: round(x * 100)
is_round = lambda x: abs(x - round(x)) < 0.006
raw = [a for a in amts if not is_round(a)]          # stand-in for un-rounded amounts
rounded = [a for a in amts if is_round(a)]          # the generator's rounded amounts
p_round = len(rounded) / len(amts)
random.seed(7)
K = [-2, 1, 2, 3, 4]
def stats(xs):
    w = sum(abs(x - round(x)) < 0.006 for x in xs) / len(xs)
    h = sum(abs(x / 100 - round(x / 100)) < 0.00006 for x in xs) / len(xs)
    t = sum(abs(x / 10 - round(x / 10)) < 0.0006 and not abs(x / 100 - round(x / 100)) < 0.00006 for x in xs) / len(xs)
    return round(100 * w, 1), round(100 * h, 1), round(100 * t, 1)
N = 100000
# Order A: amount -> rounding (as observed) -> slip x10^k (then kept to 2 decimals)
A = [round(random.choice(amts) * 10 ** random.choice(K), 2) for _ in range(N)]
# Order B: amount -> slip x10^k -> rounding step (with the observed probability, rounding a slipped raw amount to a round value of the same size)
def round_like(x):
    r = random.choice(rounded); scale = 10 ** (math.floor(math.log10(x)) - math.floor(math.log10(r)))
    return round(r * scale, 2)
B = []
for _ in range(N):
    x = round(random.choice(raw) * 10 ** random.choice(K), 2)
    B.append(round_like(x) if random.random() < p_round else x)
print("\n### O2 simulated digit pattern of fat-finger amounts under two orders (whole %, multiple of 100 %, multiple of 10 only %)")
print("order A, slip AFTER rounding :", stats(A))
print("order B, slip BEFORE rounding:", stats(B))
print(f"(rounding probability used: {p_round:.3f}; k drawn from {K}, equal odds)")

# ---------- 2. Injection unit: per payment or per customer? ----------
con.execute("CREATE TEMP TABLE act AS SELECT ORDERING_ACCOUNT acct, any_value(ORDERING_TYPE) typ, count(*) n FROM p WHERE anom='NONE' GROUP BY 1")
q("I1 activity (normal payments) of the sender behind each anomaly vs a random payment's sender and a random account", """
  SELECT 'random payment (business)' k, round(median(n)) median_activity FROM p JOIN act ON acct=ORDERING_ACCOUNT WHERE anom='NONE' AND ORDERING_TYPE='B' AND EPOCH_SECONDS%50=0
  UNION ALL SELECT 'random payment (consumer)', round(median(n)) FROM p JOIN act ON acct=ORDERING_ACCOUNT WHERE anom='NONE' AND ORDERING_TYPE='C' AND EPOCH_SECONDS%50=0
  UNION ALL SELECT 'random account (business)', round(median(n)) FROM act WHERE typ='B'
  UNION ALL SELECT 'random account (consumer)', round(median(n)) FROM act WHERE typ='C'
  UNION ALL SELECT anom, round(median(coalesce(n,0))) FROM p LEFT JOIN act ON acct=ORDERING_ACCOUNT WHERE anom<>'NONE' GROUP BY anom ORDER BY 1""")
q("I2 share of anomaly senders with no normal payment at all", "SELECT anom, round(100*avg((n IS NULL)::int),1) pct_no_normal_payments, count(*) n FROM p LEFT JOIN act ON acct=ORDERING_ACCOUNT WHERE anom<>'NONE' GROUP BY 1 ORDER BY 1")
q("I3 anomaly rate per 100k payments by the sender's activity decile (payment-level injection => flat)", """WITH d AS (SELECT acct, ntile(5) OVER (ORDER BY n) q5 FROM act)
  SELECT q5, """ + ", ".join(f"round(1e5*avg((anom='{a}')::int),1) {a.split('_')[0].lower()}" for a in ['CEO_SCAM','ACCOUNT_REPLACEMENT_SCAM','FAT_FINGER_MISTAKE','DUPLICATE_PAYMENT','CUSTOMER_RECALL']) + """
  FROM p JOIN d ON d.acct=ORDERING_ACCOUNT GROUP BY 1 ORDER BY 1""")
q("I4 romance victims: activity outside the scam", "SELECT CASE WHEN n IS NULL THEN '0' WHEN n<5 THEN '1-4' WHEN n<50 THEN '5-49' ELSE '50+' END normal_payments, count(DISTINCT ORDERING_ACCOUNT) victims FROM p LEFT JOIN act ON acct=ORDERING_ACCOUNT WHERE anom='ROMANCE_SCAM' GROUP BY 1 ORDER BY 1")
q("I5 romance victims with no other payment: is their IBAN customer number inside their country's block? (they are real customers who never send otherwise)", """WITH blk AS (SELECT o_cc cc, min(TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT)) first, max(TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT)) last FROM p
  WHERE anom='NONE' AND regexp_matches(ORDERING_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$') GROUP BY 1)
  SELECT count(*) victims_with_iban, count(*) FILTER (TRY_CAST(substr(ORDERING_ACCOUNT,15) AS BIGINT) BETWEEN first AND last) inside_own_block FROM (SELECT DISTINCT ORDERING_ACCOUNT, o_cc FROM p WHERE anom='ROMANCE_SCAM'
  AND regexp_matches(ORDERING_ACCOUNT,'^_FAKE_[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]+$') AND ORDERING_ACCOUNT NOT IN (SELECT acct FROM act)) v JOIN blk ON blk.cc=v.o_cc""")
