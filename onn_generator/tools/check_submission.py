"""Submission validator + ZIP packager for onn_generator (adapted copy of final_round/tools/check_submission.py).

Differences from the team original:
  * every path is a CLI argument (submission folder, ZIP path, original parquet, kept output);
  * the isolated run uses `python -I` (no user site, no env vars) and puts the unzip folder on sys.path
    explicitly -- `python -I -c "import main"` alone cannot import main, because -I implies -P;
  * V4 parses ALL rows with the csv module (RFC 4180) and checks BOM / UTF-8;
  * V5 checks full-row matches AND the strong key (EPOCH_SECONDS, USD_AMOUNT, ORDERING_ACCOUNT,
    BENEFICIARY_ACCOUNT) against all 10M rows, plus verbatim account / DETAILS reuse counts;
  * V6 runs twice with PYTHONHASHSEED=0 and PYTHONHASHSEED=12345;
  * V8 static AST import audit against the allowed runtime libraries;
  * peak RSS includes child processes.

Usage (from repo root):
  python onn_generator/tools/check_submission.py --sub-dir onn_generator/submission \
      --zip onn_generator/dist/submission.zip --orig data/payments.parquet \
      --keep-output onn_generator/submission/output.csv [--determinism] [--skip-collisions]
"""

from __future__ import annotations

import argparse
import ast
import csv
import gc
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

import polars as pl
import psutil

MAX_UNCOMPRESSED_DEC = 5_000_000
EXPECTED_ROWS = 1_000_000
EXPECTED_COLS = [
    "EPOCH_SECONDS", "CURRENCY_CODE", "USD_AMOUNT", "ORDERING_BIC8", "BENEFICIARY_BIC8", "BIC8_PATH",
    "TOTAL_DURATION", "CONTINUITY_QFLAG", "CURRENCY_CONVERSION_COUNT", "PARTICIPANT_COUNT",
    "TRANSACTION_TYPE_CODE", "ORDERING_ACCOUNT", "BENEFICIARY_ACCOUNT", "ORDERING_DETAILS",
    "ORDERING_TOKENS", "BENEFICIARY_DETAILS", "BENEFICIARY_TOKENS", "ORDERING_TYPE",
    "BENEFICIARY_TYPE", "ANOMALY_TYPE",
]
SCHEMA = {c: pl.String for c in EXPECTED_COLS}
INT_COL_IDXS = [0, 6, 8, 9]
USD_COL_IDX = 2
ANOM_COL_IDX = 19
EXCLUDE_NAMES = {"output.csv", ".DS_Store", "Thumbs.db"}
EXCLUDE_DIRS = {"__pycache__", ".pytest_cache", ".git"}
ALLOWED_THIRD_PARTY = {"numpy", "scipy", "pandas", "polars", "faker", "anyascii", "pycountry", "geopandas"}


def collect_submission_files(sub_dir: str) -> list[tuple[str, str, int]]:
    files = []
    for dirpath, dirnames, filenames in os.walk(sub_dir):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIRS)
        for fn in sorted(filenames):
            if fn in EXCLUDE_NAMES or fn.endswith((".pyc", ".pyo")):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, sub_dir).replace("\\", "/")
            files.append((full, rel, os.path.getsize(full)))
    return files


def build_zip(sub_dir: str, zip_path: str) -> dict:
    os.makedirs(os.path.dirname(os.path.abspath(zip_path)), exist_ok=True)
    files = collect_submission_files(sub_dir)
    total = sum(sz for _, _, sz in files)
    print("=== V1. UNCOMPRESSED SIZE & ZIP PACKAGING ===")
    for _, rel, sz in files:
        print(f"  {rel:45s} {sz:>10,} B")
    print(f"  TOTAL UNCOMPRESSED: {total:,} B ({total / 1e6:.3f} MB decimal; limit 5,000,000 B, target <= 4,500,000 B)")
    assert total <= MAX_UNCOMPRESSED_DEC, f"FAIL V1: {total:,} B > 5,000,000 B"
    assert "main.py" in {rel for _, rel, _ in files}, "FAIL: main.py missing from ZIP root"
    if os.path.exists(zip_path):
        os.remove(zip_path)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for full, rel, _ in files:
            zf.write(full, arcname=rel)
    with zipfile.ZipFile(zip_path) as zf:
        zip_uncomp = sum(i.file_size for i in zf.infolist())
        names = zf.namelist()
    assert zip_uncomp == total
    assert not any(n.endswith((".csv", ".parquet")) for n in names), "FAIL: data file inside ZIP"
    zsz = os.path.getsize(zip_path)
    print(f"  ZIP: {zip_path} ({zsz:,} B compressed, {zip_uncomp:,} B uncompressed) [PASS]")
    return {"uncompressed_bytes": total, "zip_bytes": zsz, "files": {rel: sz for _, rel, sz in files}}


def audit_imports(sub_dir: str) -> dict:
    print("\n=== V8. STATIC AST IMPORT AUDIT ===")
    stdlib = set(sys.stdlib_module_names)
    local = set()
    for _, rel, _ in collect_submission_files(sub_dir):
        if rel.endswith(".py"):
            parts = rel[:-3].split("/")
            local.add(parts[0])
    found, bad = set(), set()
    for full, rel, _ in collect_submission_files(sub_dir):
        if not rel.endswith(".py"):
            continue
        tree = ast.parse(open(full, encoding="utf-8").read(), filename=rel)
        for node in ast.walk(tree):
            mods = []
            if isinstance(node, ast.Import):
                mods = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                if node.level and node.level > 0:
                    continue
                mods = [node.module or ""]
            for m in mods:
                top = m.split(".")[0]
                found.add(top)
                if top not in stdlib and top not in local and top not in ALLOWED_THIRD_PARTY:
                    bad.add((rel, m))
    third = sorted(t for t in found if t not in stdlib and t not in local)
    print(f"  third-party imports: {third}")
    print(f"  stdlib imports     : {sorted(t for t in found if t in stdlib)}")
    assert not bad, f"FAIL V8: disallowed imports {sorted(bad)}"
    print("  only stdlib + allowed libraries [PASS]")
    return {"third_party": third}


def run_isolated_from_zip(zip_path: str, keep_csv_dest: str | None, hashseed: str | None) -> dict:
    tmp_dir = tempfile.mkdtemp(prefix="mygen_check_")
    try:
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(tmp_dir)
        env = dict(os.environ)
        if hashseed is not None:
            env["PYTHONHASHSEED"] = hashseed
        code = "import sys; sys.path.insert(0, %r); import main; main.__main__()" % tmp_dir
        cmd = [sys.executable, "-I", "-c", code]
        t0 = time.perf_counter()
        proc = subprocess.Popen(cmd, cwd=tmp_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
        pu = psutil.Process(proc.pid)
        peak = 0
        while proc.poll() is None:
            try:
                rss = pu.memory_info().rss + sum(c.memory_info().rss for c in pu.children(recursive=True))
                peak = max(peak, rss)
            except psutil.Error:
                pass
            time.sleep(0.25)
        out, err = proc.communicate()
        elapsed = time.perf_counter() - t0
        if out.strip():
            print("  [stdout]", out.strip().replace("\n", "\n           "))
        if proc.returncode != 0:
            print("  [stderr]", err[-4000:])
            raise RuntimeError(f"FAIL V2: main.__main__() exited with {proc.returncode}")
        out_csv = os.path.join(tmp_dir, "output.csv")
        assert os.path.exists(out_csv), "FAIL V2: output.csv not created next to main.py"
        h = hashlib.sha256()
        with open(out_csv, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        res = {"elapsed_s": round(elapsed, 2), "peak_rss_mb": round(peak / 2**20, 1), "sha256": h.hexdigest(),
               "csv_bytes": os.path.getsize(out_csv), "hashseed": hashseed}
        if keep_csv_dest:
            os.makedirs(os.path.dirname(os.path.abspath(keep_csv_dest)), exist_ok=True)
            shutil.copy2(out_csv, keep_csv_dest)
        return res
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def check_csv_format(csv_path: str) -> dict:
    print("\n=== V4. FORMAT (all rows, RFC 4180) ===")
    with open(csv_path, "rb") as f:
        head = f.read(4)
    assert not head.startswith(b"\xef\xbb\xbf"), "FAIL V4: UTF-8 BOM present"
    int_re = re.compile(r"^-?\d+$")
    usd_re = re.compile(r"^\d+(\.\d{1,2})?$")
    bad_anom = {"NONE", "None", "none", "nan", "NaN", "NAN", "NULL", "null"}
    n = 0
    empty_anom = 0
    with open(csv_path, "r", encoding="utf-8", newline="", errors="strict") as f:
        reader = csv.reader(f, strict=True)
        header = next(reader)
        assert header == EXPECTED_COLS, f"FAIL V4: header {header}"
        for row in reader:
            assert len(row) == 20, f"FAIL V4: row {n} has {len(row)} fields"
            for i in INT_COL_IDXS:
                assert int_re.match(row[i]), f"FAIL V4: non-integer {row[i]!r} in {EXPECTED_COLS[i]} row {n}"
            assert usd_re.match(row[USD_COL_IDX]), f"FAIL V4: bad USD {row[USD_COL_IDX]!r} row {n}"
            a = row[ANOM_COL_IDX]
            assert a not in bad_anom, f"FAIL V4: {a!r} in ANOMALY_TYPE"
            empty_anom += a == ""
            n += 1
    assert n == EXPECTED_ROWS, f"FAIL V4: {n:,} rows"
    print(f"  header exact (20 cols, no DISCLAIMER), {n:,} rows, ints clean, USD <= 2 dp, no BOM, UTF-8 strict [PASS]")
    print(f"  empty ANOMALY_TYPE rows: {empty_anom:,}")
    return {"rows": n, "empty_anomaly": empty_anom}


def _keys(df: pl.DataFrame) -> tuple[pl.Series, pl.Series]:
    full = df.select(pl.struct(EXPECTED_COLS).hash(seed=7)).to_series()
    strong = df.select(pl.struct(["EPOCH_SECONDS", "USD_C", "ORDERING_ACCOUNT", "BENEFICIARY_ACCOUNT"]).hash(seed=7)).to_series()
    return full, strong


def check_no_original_records(csv_path: str, orig_parquet: str) -> dict:
    print("\n=== V5. NO COPIED RECORDS vs ALL ORIGINAL ROWS ===")
    t0 = time.perf_counter()

    def norm(lf: pl.LazyFrame) -> pl.LazyFrame:
        return lf.with_columns(
            pl.col("EPOCH_SECONDS").cast(pl.Int64), pl.col("TOTAL_DURATION").cast(pl.Int64),
            pl.col("CURRENCY_CONVERSION_COUNT").cast(pl.Int64), pl.col("PARTICIPANT_COUNT").cast(pl.Int64),
            (pl.col("USD_AMOUNT").cast(pl.Float64) * 100).round(0).cast(pl.Int64).alias("USD_C"),
            pl.col("ANOMALY_TYPE").fill_null(""),
        ).with_columns(pl.col("USD_C").alias("USD_AMOUNT"))

    gen = norm(pl.scan_csv(csv_path, schema=SCHEMA, null_values=[])).collect()
    g_full, g_strong = _keys(gen)
    g_full, g_strong = set(g_full.to_list()), set(g_strong.to_list())
    g_oa = set(gen["ORDERING_ACCOUNT"].unique().to_list())
    g_ba = set(gen["BENEFICIARY_ACCOUNT"].unique().to_list())
    g_od = set(gen["ORDERING_DETAILS"].unique().to_list())
    g_bd = set(gen["BENEFICIARY_DETAILS"].unique().to_list())
    del gen
    gc.collect()
    total = pl.scan_parquet(orig_parquet).select(pl.len()).collect().item()
    full_m = strong_m = 0
    o_oa, o_ba, o_od, o_bd = set(), set(), set(), set()
    step = 1_000_000
    for s in range(0, total, step):
        d = norm(pl.scan_parquet(orig_parquet).slice(s, step)).collect()
        f, st = _keys(d)
        full_m += int(f.is_in(list(g_full)).sum())
        strong_m += int(st.is_in(list(g_strong)).sum())
        o_oa |= g_oa.intersection(d["ORDERING_ACCOUNT"].unique().to_list())
        o_ba |= g_ba.intersection(d["BENEFICIARY_ACCOUNT"].unique().to_list())
        o_od |= g_od.intersection(d["ORDERING_DETAILS"].unique().to_list())
        o_bd |= g_bd.intersection(d["BENEFICIARY_DETAILS"].unique().to_list())
        del d, f, st
        gc.collect()
    res = {"orig_rows": total, "full_row_matches": full_m, "strong_key_matches": strong_m,
           "ordering_account_reused": len(o_oa), "beneficiary_account_reused": len(o_ba),
           "ordering_details_reused": len(o_od), "beneficiary_details_reused": len(o_bd),
           "gen_distinct": {"ORDERING_ACCOUNT": len(g_oa), "BENEFICIARY_ACCOUNT": len(g_ba),
                            "ORDERING_DETAILS": len(g_od), "BENEFICIARY_DETAILS": len(g_bd)},
           "elapsed_s": round(time.perf_counter() - t0, 1)}
    for k, v in res.items():
        print(f"  {k}: {v}")
    assert full_m == 0, "FAIL V5: full-row copies found"
    assert strong_m == 0, "FAIL V5: strong-key copies found"
    print("  0 full-row and 0 strong-key matches [PASS]")
    return res


def main() -> None:
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    ap = argparse.ArgumentParser()
    ap.add_argument("--sub-dir", default=os.path.join(root, "onn_generator", "submission"))
    ap.add_argument("--zip", default=os.path.join(root, "onn_generator", "dist", "submission.zip"))
    ap.add_argument("--orig", default=os.path.join(root, "data", "payments.parquet"))
    ap.add_argument("--keep-output", default=os.path.join(root, "onn_generator", "submission", "output.csv"))
    ap.add_argument("--determinism", action="store_true", help="V6: two more runs with PYTHONHASHSEED=0 / 12345")
    ap.add_argument("--skip-collisions", action="store_true")
    ap.add_argument("--skip-format", action="store_true")
    ap.add_argument("--json", default=None, help="write results JSON here")
    a = ap.parse_args()

    res = {"V1": build_zip(a.sub_dir, a.zip), "V8": audit_imports(a.sub_dir)}
    print("\n=== V2/V3. ISOLATED RUN FROM FRESH UNZIP ===")
    r = run_isolated_from_zip(a.zip, a.keep_output, hashseed=None)
    print(f"  runtime {r['elapsed_s']} s (limit 3600, target <= 900); peak RSS {r['peak_rss_mb']} MB; sha256 {r['sha256']}")
    assert r["elapsed_s"] <= 3600
    res["V2V3"] = r
    if a.determinism:
        print("\n=== V6. DETERMINISM ACROSS PYTHONHASHSEED ===")
        runs = [run_isolated_from_zip(a.zip, None, hashseed=s) for s in ("0", "12345")]
        for x in runs:
            print(f"  PYTHONHASHSEED={x['hashseed']}: {x['elapsed_s']} s, {x['peak_rss_mb']} MB, sha256 {x['sha256']}")
        same = len({r["sha256"]} | {x["sha256"] for x in runs}) == 1
        res["V6"] = {"runs": runs, "identical": same}
        assert same, "FAIL V6: output differs across runs"
        print("  identical SHA-256 across 3 runs [PASS]")
    if not a.skip_format:
        res["V4"] = check_csv_format(a.keep_output)
    if not a.skip_collisions:
        res["V5"] = check_no_original_records(a.keep_output, a.orig)
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        json.dump(res, open(a.json, "w"), indent=1)
    print("\nALL REQUESTED CHECKS PASSED.")


if __name__ == "__main__":
    main()
