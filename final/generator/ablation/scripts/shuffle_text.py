"""Text-rule ablation without regenerating: shuffle each party's (DETAILS, TOKENS) pair across rows.
Keeps every text distribution identical but breaks the link to account, bank and country."""
import sys
import numpy as np
import polars as pl

src, dst = sys.argv[1], sys.argv[2]
df = pl.read_csv(src, infer_schema_length=0)
rng = np.random.default_rng(7)
for side in ("ORDERING", "BENEFICIARY"):
    perm = rng.permutation(df.height)
    pair = df.select([f"{side}_DETAILS", f"{side}_TOKENS"])[perm]
    df = df.with_columns(pair.get_column(f"{side}_DETAILS"), pair.get_column(f"{side}_TOKENS"))
with open(dst, "wb") as f:
    df.write_csv(f, quote_style="necessary")
print("wrote", dst, df.shape)
