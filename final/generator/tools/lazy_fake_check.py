"""Numbers for the "Spot the fake" slide (25): real sample A vs a lazy fake vs our output.

Lazy fake = real sample A with every column shuffled on its own (seed 2026): each column is real, the links between
columns are not. Prints, for each dataset: rule breaks (Direct label vs 2 banks, more currency changes than banks,
faster than 1 s per bank), share paid in the sending country's main currency, and median time for direct vs 4+ banks.
Run from the repo root: python final/generator/tools/lazy_fake_check.py
"""
import polars as pl, numpy as np, os
T=os.environ["TEMP"]
cols=["CURRENCY_CODE","USD_AMOUNT","ORDERING_BIC8","BENEFICIARY_BIC8","BIC8_PATH","TOTAL_DURATION","CURRENCY_CONVERSION_COUNT","PARTICIPANT_COUNT","TRANSACTION_TYPE_CODE","EPOCH_SECONDS"]
real=pl.read_parquet("final/generator/scorer/cache/orig_sample_a.parquet",columns=cols)
ours=pl.read_csv("final/generator/submission/output.csv",columns=cols,infer_schema_length=0)
def norm(df):
    return df.with_columns(pl.col("TOTAL_DURATION").cast(pl.Int64),pl.col("CURRENCY_CONVERSION_COUNT").cast(pl.Int64),
                           pl.col("PARTICIPANT_COUNT").cast(pl.Int64),pl.col("USD_AMOUNT").cast(pl.Float64),pl.col("EPOCH_SECONDS").cast(pl.Int64))
real,ours=norm(real),norm(ours)
rng=np.random.default_rng(2026)
lazy=pl.DataFrame({c: real[c].to_numpy()[rng.permutation(real.height)] if real[c].dtype!=pl.Utf8 else real[c].gather(rng.permutation(real.height)) for c in cols})
# home currency per sending-bank country = most common currency in REAL
real_c=real.with_columns(pl.col("BIC8_PATH").str.slice(4,2).alias("cty"))
home=real_c.group_by("cty","CURRENCY_CODE").len().sort("len",descending=True).group_by("cty").first().select("cty",pl.col("CURRENCY_CODE").alias("home"))
def m(df):
    df=df.with_columns(pl.col("BIC8_PATH").str.slice(4,2).alias("cty")).join(home,on="cty",how="left")
    r=df.select(
      direct_wrong=(((pl.col("TRANSACTION_TYPE_CODE")=="Direct")!=(pl.col("PARTICIPANT_COUNT")==2))).mean(),
      conv_gt_banks=(pl.col("CURRENCY_CONVERSION_COUNT")>pl.col("PARTICIPANT_COUNT")).mean(),
      too_fast=(pl.col("TOTAL_DURATION")<pl.col("PARTICIPANT_COUNT")).mean(),
      home_ccy=(pl.col("CURRENCY_CODE")==pl.col("home")).mean(),
      med_dur_direct=pl.col("TOTAL_DURATION").filter(pl.col("PARTICIPANT_COUNT")==2).median(),
      med_dur_4p=pl.col("TOTAL_DURATION").filter(pl.col("PARTICIPANT_COUNT")>=4).median(),
    ).with_columns(any_break=pl.lit(None))
    anyb=df.select((((pl.col("TRANSACTION_TYPE_CODE")=="Direct")!=(pl.col("PARTICIPANT_COUNT")==2))|(pl.col("CURRENCY_CONVERSION_COUNT")>pl.col("PARTICIPANT_COUNT"))|(pl.col("TOTAL_DURATION")<pl.col("PARTICIPANT_COUNT"))).sum()).item()
    return r.with_columns(any_break=pl.lit(anyb))
for n,d in (("real",real),("lazy",lazy),("ours",ours)): print(n, m(d).to_dicts())
