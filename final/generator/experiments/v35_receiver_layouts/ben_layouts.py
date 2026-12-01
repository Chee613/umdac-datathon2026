"""v35: receiver text layout table (ref/world_ben_layouts.npz).

For every real payment, the receiver TOKENS are reduced to a layout with gen.text_engine.ben_layout
(field order, punctuation, house-number masks, noise words, line structure; no names, no lengths, no
account numbers). Per (party type B/C, address country, has-address) we keep every layout seen at least MIN_CNT times
in the 10M rows, with its count, plus the cell's total, so the generator can draw real layouts with their
real frequency and leave the rare tail to the grammar. Address country = the country in the tokens, else
the receiver bank's country.
"""
import lzma
import os
import sys
from collections import defaultdict

import numpy as np
import polars as pl

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
SUB = os.path.join(ROOT, "final", "generator", "submission")
sys.path.insert(0, SUB)
from gen.text_engine import ben_layout  # noqa: E402

FULL_PQ = os.path.join(ROOT, "data", "payments.parquet")
SEP = chr(0)
MIN_CNT = int(os.environ.get("BEN_LAY_MIN", "20"))


def main() -> None:
    g = (pl.scan_parquet(FULL_PQ)
         .select(t=pl.col("BENEFICIARY_TYPE"), bcc=pl.col("BENEFICIARY_BIC8").str.slice(4, 2), tok=pl.col("BENEFICIARY_TOKENS"))
         .group_by("t", "bcc", "tok").len().collect(engine="streaming"))
    print("unique (type, bank cc, tokens):", g.height, flush=True)
    # Layouts WITH an address country are keyed by that country; layouts WITHOUT one by the bank's country.
    # Per (type, bank country) we also keep how many rows carry no address at all.
    cells: dict[tuple[str, str, int], dict[str, int]] = defaultdict(lambda: defaultdict(int))
    tot: dict[tuple[str, str, int], int] = defaultdict(int)
    bank_all: dict[tuple[str, str], int] = defaultdict(int)
    bank_nocc: dict[tuple[str, str], int] = defaultdict(int)
    for t, bcc, tok, n in g.iter_rows():
        lay, cc = ben_layout(tok or "")
        has = 1 if cc else 0
        key = (t, cc if has else bcc, has)
        cells[key][lay] += n
        tot[key] += n
        bank_all[(t, bcc)] += n
        if not has:
            bank_nocc[(t, bcc)] += n
    vocab: dict[str, int] = {}
    rows = []
    kept = 0
    for (t, cc, has), d in cells.items():
        for lay, n in d.items():
            if n >= MIN_CNT:
                lid = vocab.setdefault(lay, len(vocab))
                rows.append((1 if t == "B" else 0, cc, has, lid, n))
                kept += n
    allt = sum(tot.values())
    print(f"cells {len(cells)}, kept layouts {len(rows)} (vocab {len(vocab)}), coverage {kept / allt:.3f}")
    voc = sorted(vocab, key=vocab.get)
    cell_keys = list(tot)
    bank_keys = list(bank_all)
    out = os.path.join(SUB, "ref", "world_ben_layouts.npz")
    np.savez_compressed(
        out,
        vocab_lz=np.frombuffer(lzma.compress(SEP.join(voc).encode("utf-8"), preset=9), dtype=np.uint8),
        is_b=np.array([r[0] for r in rows], dtype=np.uint8),
        cc=np.array([r[1] for r in rows], dtype="<U2"),
        has_cc=np.array([r[2] for r in rows], dtype=np.uint8),
        lid=np.array([r[3] for r in rows], dtype=np.uint32),
        cnt=np.array([r[4] for r in rows], dtype=np.uint32),
        cell_is_b=np.array([1 if k[0] == "B" else 0 for k in cell_keys], dtype=np.uint8),
        cell_cc=np.array([k[1] for k in cell_keys], dtype="<U2"),
        cell_has_cc=np.array([k[2] for k in cell_keys], dtype=np.uint8),
        cell_tot=np.array([tot[k] for k in cell_keys], dtype=np.uint32),
        bank_is_b=np.array([1 if k[0] == "B" else 0 for k in bank_keys], dtype=np.uint8),
        bank_cc=np.array([k[1] for k in bank_keys], dtype="<U2"),
        bank_all=np.array([bank_all[k] for k in bank_keys], dtype=np.uint32),
        bank_nocc=np.array([bank_nocc[k] for k in bank_keys], dtype=np.uint32),
    )
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
