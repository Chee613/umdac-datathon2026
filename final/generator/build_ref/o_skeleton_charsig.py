"""v32: character-mix targets for the top-6,000 ordering skeletons.

For each skeleton row in ref/world_o_skeletons.npz, takes the real account's most common
ORDERING_DETAILS (among rows with its most common token skeleton) and stores only five numbers:
total length, letters, spaces, digits, punctuation. No text is stored.
The generator fills the skeleton with fake text as before, then swaps characters inside the
fake name/address words until those five numbers match, so the mega-accounts' letter, space,
digit and punctuation counts land on the real spikes.
Output: adds `tgt` (uint16, shape [n_skeletons, 5], all-zero = no target) to world_o_skeletons.npz.
"""
from __future__ import annotations

import lzma
import os
import re
import sys

import duckdb
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FULL_PQ = os.path.join(ROOT, "data", "payments.parquet").replace("\\", "/")
SUB = os.path.join(ROOT, "final", "generator", "submission")
NPZ = os.path.join(SUB, "ref", "world_o_skeletons.npz")
sys.path.insert(0, SUB)

def strip_noise(ctok: str) -> str:
    if re.search(r"<(finance_word|stop_word|other_word):", ctok):
        ctok = re.sub(r"(\n|<finance_word:[^>]+>|<stop_word:[^>]+>|<other_word:[^>]+>)+$", "", ctok).strip("\n")
    return ctok


def composition(det: str) -> tuple[int, int, int, int, int]:
    letters = len(re.findall(r"[A-Za-z]", det))
    spaces = det.count(" ")
    digits = len(re.findall(r"[0-9]", det))
    punct = len(re.findall(r"[^A-Za-z0-9\s]", det))
    return len(det), letters, spaces, digits, punct


def main() -> None:
    clean = r"REGEXP_REPLACE(REGEXP_REPLACE(p.ORDERING_TOKENS, '<line_break:\d+>', '', 'g'), '<truncation:\d+>', '', 'g')"
    con = duckdb.connect()
    con.execute("PRAGMA threads=8")
    rows = con.execute(f"""
    WITH acct_totals AS (
        SELECT ORDERING_BIC8, ORDERING_TYPE, ORDERING_ACCOUNT, COUNT(*) AS cnt10m
        FROM '{FULL_PQ}' WHERE ANOMALY_TYPE IS NULL
        GROUP BY 1, 2, 3 ORDER BY cnt10m DESC LIMIT 6000
    ),
    r AS (
        SELECT p.ORDERING_BIC8, p.ORDERING_TYPE, p.ORDERING_ACCOUNT, {clean} AS clean_tok, p.ORDERING_DETAILS AS det
        FROM '{FULL_PQ}' p SEMI JOIN acct_totals a USING (ORDERING_BIC8, ORDERING_TYPE, ORDERING_ACCOUNT)
        WHERE p.ANOMALY_TYPE IS NULL
    ),
    tc AS (SELECT ORDERING_BIC8, ORDERING_TYPE, ORDERING_ACCOUNT, clean_tok, COUNT(*) AS tcnt FROM r GROUP BY 1,2,3,4),
    bt AS (SELECT * FROM tc QUALIFY ROW_NUMBER() OVER (PARTITION BY ORDERING_BIC8, ORDERING_TYPE, ORDERING_ACCOUNT ORDER BY tcnt DESC) = 1),
    dc AS (SELECT r.ORDERING_BIC8, r.ORDERING_TYPE, r.ORDERING_ACCOUNT, r.det, COUNT(*) AS dcnt
           FROM r JOIN bt USING (ORDERING_BIC8, ORDERING_TYPE, ORDERING_ACCOUNT, clean_tok) GROUP BY 1,2,3,4),
    bd AS (SELECT * FROM dc QUALIFY ROW_NUMBER() OVER (PARTITION BY ORDERING_BIC8, ORDERING_TYPE, ORDERING_ACCOUNT ORDER BY dcnt DESC) = 1)
    SELECT a.ORDERING_BIC8, a.ORDERING_TYPE, bt.clean_tok, bd.det, a.cnt10m
    FROM acct_totals a JOIN bt USING (ORDERING_BIC8, ORDERING_TYPE, ORDERING_ACCOUNT)
    JOIN bd USING (ORDERING_BIC8, ORDERING_TYPE, ORDERING_ACCOUNT)
    ORDER BY a.cnt10m DESC
    """).fetchall()
    con.close()

    # Key signatures by (bic, type, stripped token); several accounts may share a key -> keep in volume order
    by_key: dict[tuple, list[str]] = {}
    for bic, ot, ctok, det, _ in rows:
        st = strip_noise(ctok)
        by_key.setdefault((bic, 1 if ot == "B" else 0, st), []).append(composition(det))

    z = dict(np.load(NPZ))
    toks = lzma.decompress(bytes(z["tok_lz"])).decode("utf-8").split("\x00")
    banks = np.load(os.path.join(SUB, "ref", "world_banks.npz"), allow_pickle=True)
    bics = [row.tobytes().decode("ascii") for row in banks["bic_bytes"]]
    tgt, n_hit = [], 0
    for bi, isb, tid in zip(z["bi"].tolist(), z["is_b"].tolist(), z["tid"].tolist()):
        lst = by_key.get((bics[bi], isb, toks[tid]))
        tgt.append(lst.pop(0) if lst else (0, 0, 0, 0, 0))
        n_hit += bool(lst is not None)
    z.pop("sig_lz", None)
    z["tgt"] = np.array(tgt, dtype=np.uint16)
    np.savez_compressed(NPZ, **z)
    print(f"skeleton rows {len(tgt)}, with target {n_hit}")

if __name__ == "__main__":
    main()
