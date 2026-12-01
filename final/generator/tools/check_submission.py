"""End-to-end submission validator and ZIP packager for UMDAC Datathon 2026 Final Round.

Performs all hard-constraint checks:
  1. Uncompressed size of final/generator/submission/ (excluding output.csv, __pycache__) <= 5 MB
  2. Clean ZIP build into final/generator/dist/submission.zip and verification of ZIP contents
  3. Isolated execution from a fresh unzip directory calling main.__main__() (matching grader)
     with wall-clock timing and peak RSS tracking
  4. Strict CSV validation: exact 20 columns in exact order (no DISCLAIMER), exact 1,000,000 rows,
     RFC 4180 parsing, empty string (not NONE/nan) for normal ANOMALY_TYPE, <=2 dp for USD_AMOUNT,
     pure integer formatting (no '.0') for integer columns
  5. Zero exact duplicates vs all 10,000,000 original rows in data/payments.parquet
     (plus check for verbatim original account overlap)
  6. Optional determinism check (two independent runs -> identical SHA-256 hash)
"""

from __future__ import annotations

import argparse
import csv
import gc
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

import numpy as np
import polars as pl
import psutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SUBMISSION_DIR = os.path.join(ROOT, "final", "generator", "submission")
DIST_DIR = os.path.join(ROOT, "final", "generator", "dist")
ZIP_PATH = os.path.join(DIST_DIR, "submission.zip")
ORIG_PARQUET = os.path.join(ROOT, "data", "payments.parquet")

MAX_UNCOMPRESSED_DEC = 5_000_000
MAX_UNCOMPRESSED_BIN = 5 * 1024 * 1024
EXPECTED_ROWS = 1_000_000
EXPECTED_COLS = [
    "EPOCH_SECONDS",
    "CURRENCY_CODE",
    "USD_AMOUNT",
    "ORDERING_BIC8",
    "BENEFICIARY_BIC8",
    "BIC8_PATH",
    "TOTAL_DURATION",
    "CONTINUITY_QFLAG",
    "CURRENCY_CONVERSION_COUNT",
    "PARTICIPANT_COUNT",
    "TRANSACTION_TYPE_CODE",
    "ORDERING_ACCOUNT",
    "BENEFICIARY_ACCOUNT",
    "ORDERING_DETAILS",
    "ORDERING_TOKENS",
    "BENEFICIARY_DETAILS",
    "BENEFICIARY_TOKENS",
    "ORDERING_TYPE",
    "BENEFICIARY_TYPE",
    "ANOMALY_TYPE",
]
INT_COL_IDXS = [0, 6, 8, 9]
USD_COL_IDX = 2
ANOM_COL_IDX = 19

EXCLUDE_NAMES = {"output.csv", ".DS_Store", "Thumbs.db"}
EXCLUDE_DIRS = {"__pycache__", ".pytest_cache", ".git"}


def collect_submission_files(sub_dir: str) -> list[tuple[str, str, int]]:
    files: list[tuple[str, str, int]] = []
    for dirpath, dirnames, filenames in os.walk(sub_dir):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIRS)
        for fn in sorted(filenames):
            if fn in EXCLUDE_NAMES or fn.endswith((".pyc", ".pyo")):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, sub_dir).replace("\\", "/")
            files.append((full, rel, os.path.getsize(full)))
    return files


def build_zip(sub_dir: str, zip_path: str) -> tuple[int, int]:
    os.makedirs(os.path.dirname(zip_path), exist_ok=True)
    files = collect_submission_files(sub_dir)
    total_uncomp = sum(sz for _, _, sz in files)

    print("=== 1. SUBMISSION SIZE & ZIP PACKAGING ===")
    for _, rel, sz in files:
        print(f"  {rel:45s} {sz / 1024:8.2f} KB ({sz:,} B)")
    print(f"  TOTAL UNCOMPRESSED: {total_uncomp / (1024 * 1024):.3f} MiB ({total_uncomp:,} B)")
    assert total_uncomp <= MAX_UNCOMPRESSED_DEC, (
        f"FAIL: Uncompressed size {total_uncomp:,} B exceeds 5,000,000 B limit!"
    )

    rel_names = {rel for _, rel, _ in files}
    assert "main.py" in rel_names, "FAIL: main.py missing from ZIP root!"

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for full, rel, _ in files:
            zf.write(full, arcname=rel)

    zip_sz = os.path.getsize(zip_path)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zip_uncomp = sum(info.file_size for info in zf.infolist())
    assert zip_uncomp == total_uncomp
    print(f"  ZIP created: {zip_path} ({zip_sz / 1024:.1f} KB compressed, {zip_uncomp / 1024:.1f} KB uncompressed) [PASS]")
    return total_uncomp, zip_sz


def run_isolated_from_zip(zip_path: str, keep_csv_dest: str | None = None) -> tuple[str, float, float, str]:
    """Unzip into fresh temp dir and run `import main; main.__main__()` in a fresh Python subprocess."""
    tmp_dir = tempfile.mkdtemp(prefix="swift_sub_check_")
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(tmp_dir)

        cmd = [sys.executable, "-c", "import main; main.__main__()"]
        t0 = time.perf_counter()
        proc = subprocess.Popen(
            cmd,
            cwd=tmp_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        p_util = psutil.Process(proc.pid)
        peak_rss = 0
        while proc.poll() is None:
            try:
                rss = p_util.memory_info().rss
                if rss > peak_rss:
                    peak_rss = rss
            except psutil.Error:
                pass
            time.sleep(0.5)
        stdout, stderr = proc.communicate()
        elapsed = time.perf_counter() - t0

        if stdout.strip():
            print("  [stdout]", stdout.strip().replace("\n", "\n           "))
        if proc.returncode != 0:
            print("  [stderr]", stderr)
            raise RuntimeError(f"FAIL: main.__main__() exited with code {proc.returncode}")

        out_csv = os.path.join(tmp_dir, "output.csv")
        assert os.path.exists(out_csv), "FAIL: output.csv not created in ZIP root!"

        # Compute SHA-256
        h = hashlib.sha256()
        with open(out_csv, "rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        sha = h.hexdigest()

        if keep_csv_dest:
            os.makedirs(os.path.dirname(keep_csv_dest), exist_ok=True)
            shutil.copy2(out_csv, keep_csv_dest)
            final_path = keep_csv_dest
        else:
            final_path = ""
        return final_path, elapsed, peak_rss / (1024 * 1024), sha
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def check_csv_format(csv_path: str) -> None:
    print("\n=== 3. SCHEMA, ROW COUNT & FORMATTING CHECKS ===")
    # A. Strict RFC 4180 raw token check on first 50,000 rows + full row count via Polars
    int_re = re.compile(r"^-?\d+$")
    usd_re = re.compile(r"^\d+(\.\d{1,2})?$")
    bad_anom_tokens = {"NONE", "None", "none", "nan", "NaN", "NAN", "NULL", "null"}

    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        assert header == EXPECTED_COLS, f"FAIL: Header mismatch!\nExpected: {EXPECTED_COLS}\nGot:      {header}"
        assert "DISCLAIMER" not in header, "FAIL: DISCLAIMER column must be excluded!"

        checked = 0
        for row in reader:
            assert len(row) == 20, f"FAIL: Row {checked} has {len(row)} columns, expected 20"
            for idx in INT_COL_IDXS:
                assert int_re.match(row[idx]), f"FAIL: Non-integer token {row[idx]!r} in col {EXPECTED_COLS[idx]} row {checked}"
            assert usd_re.match(row[USD_COL_IDX]), f"FAIL: Bad USD_AMOUNT token {row[USD_COL_IDX]!r} at row {checked}"
            assert row[ANOM_COL_IDX] not in bad_anom_tokens, f"FAIL: Forbidden ANOMALY_TYPE token {row[ANOM_COL_IDX]!r}"
            checked += 1
            if checked >= 50_000:
                break

    # B. Full 1,000,000-row Polars parse check
    schema = {
        "EPOCH_SECONDS": pl.Int64,
        "CURRENCY_CODE": pl.String,
        "USD_AMOUNT": pl.Float64,
        "ORDERING_BIC8": pl.String,
        "BENEFICIARY_BIC8": pl.String,
        "BIC8_PATH": pl.String,
        "TOTAL_DURATION": pl.Int64,
        "CONTINUITY_QFLAG": pl.String,
        "CURRENCY_CONVERSION_COUNT": pl.Int64,
        "PARTICIPANT_COUNT": pl.Int64,
        "TRANSACTION_TYPE_CODE": pl.String,
        "ORDERING_ACCOUNT": pl.String,
        "BENEFICIARY_ACCOUNT": pl.String,
        "ORDERING_DETAILS": pl.String,
        "ORDERING_TOKENS": pl.String,
        "BENEFICIARY_DETAILS": pl.String,
        "BENEFICIARY_TOKENS": pl.String,
        "ORDERING_TYPE": pl.String,
        "BENEFICIARY_TYPE": pl.String,
        "ANOMALY_TYPE": pl.String,
    }
    lf = pl.scan_csv(csv_path, schema=schema, null_values=[], ignore_errors=False)
    stats = lf.select(
        n_rows=pl.len(),
        usd_nulls=pl.col("USD_AMOUNT").is_null().sum(),
        usd_nan=pl.col("USD_AMOUNT").is_nan().sum(),
        usd_inf=pl.col("USD_AMOUNT").is_infinite().sum(),
        usd_min=pl.col("USD_AMOUNT").min(),
        usd_max=pl.col("USD_AMOUNT").max(),
        bad_anom=pl.col("ANOMALY_TYPE").is_in(list(bad_anom_tokens)).sum(),
        empty_anom=(pl.col("ANOMALY_TYPE") == "").sum(),
    ).collect()

    n_rows = int(stats["n_rows"][0])
    assert n_rows == EXPECTED_ROWS, f"FAIL: Expected {EXPECTED_ROWS:,} rows, got {n_rows:,}"
    assert int(stats["usd_nulls"][0]) == 0 and int(stats["usd_nan"][0]) == 0 and int(stats["usd_inf"][0]) == 0
    assert int(stats["bad_anom"][0]) == 0, "FAIL: Found NONE/nan/NULL literal in ANOMALY_TYPE"

    print(f"  Header: exact 20 columns, no DISCLAIMER [PASS]")
    print(f"  Row count: {n_rows:,} [PASS]")
    print(f"  Raw token check (first 50,000 rows): int cols pure int, USD_AMOUNT <=2 dp [PASS]")
    print(f"  USD_AMOUNT range: [{stats['usd_min'][0]:.2f}, {stats['usd_max'][0]:,.2f}]")
    print(f"  ANOMALY_TYPE empty rows: {int(stats['empty_anom'][0]):,} / {n_rows:,} [PASS]")


def check_no_original_duplicates(csv_path: str) -> None:
    print("\n=== 4. ZERO EXACT DUPLICATES VS 10M ORIGINAL ROWS ===")
    t0 = time.perf_counter()
    key_cols = [
        "EPOCH_SECONDS",
        "USD_AMOUNT",
        "ORDERING_BIC8",
        "BENEFICIARY_BIC8",
        "ORDERING_ACCOUNT",
        "BENEFICIARY_ACCOUNT",
    ]
    gen_df = (
        pl.scan_csv(
            csv_path,
            schema={
                "EPOCH_SECONDS": pl.Int64,
                "CURRENCY_CODE": pl.String,
                "USD_AMOUNT": pl.Float64,
                "ORDERING_BIC8": pl.String,
                "BENEFICIARY_BIC8": pl.String,
                "BIC8_PATH": pl.String,
                "TOTAL_DURATION": pl.Int64,
                "CONTINUITY_QFLAG": pl.String,
                "CURRENCY_CONVERSION_COUNT": pl.Int64,
                "PARTICIPANT_COUNT": pl.Int64,
                "TRANSACTION_TYPE_CODE": pl.String,
                "ORDERING_ACCOUNT": pl.String,
                "BENEFICIARY_ACCOUNT": pl.String,
                "ORDERING_DETAILS": pl.String,
                "ORDERING_TOKENS": pl.String,
                "BENEFICIARY_DETAILS": pl.String,
                "BENEFICIARY_TOKENS": pl.String,
                "ORDERING_TYPE": pl.String,
                "BENEFICIARY_TYPE": pl.String,
                "ANOMALY_TYPE": pl.String,
            },
            null_values=[],
        )
        .select(key_cols)
        .collect()
    )

    # Hash strong composite key into uint64 set + separate account hash sets
    gen_key_hashes = set(
        gen_df.select(
            pl.struct(
                [
                    pl.col("EPOCH_SECONDS"),
                    (pl.col("USD_AMOUNT") * 100.0).round(0).cast(pl.Int64).alias("usd_c"),
                    pl.col("ORDERING_BIC8"),
                    pl.col("BENEFICIARY_BIC8"),
                    pl.col("ORDERING_ACCOUNT"),
                    pl.col("BENEFICIARY_ACCOUNT"),
                ]
            ).hash(seed=42)
        ).to_series().to_list()
    )
    gen_o_accts = set(gen_df["ORDERING_ACCOUNT"].unique().to_list())
    gen_b_accts = set(gen_df["BENEFICIARY_ACCOUNT"].unique().to_list())
    del gen_df
    gc.collect()

    # Stream original 10M parquet in 1M-row chunks to keep RAM tiny
    lf_orig = pl.scan_parquet(ORIG_PARQUET).select(key_cols)
    total_orig = pl.scan_parquet(ORIG_PARQUET).select(pl.len()).collect().item()
    key_matches = 0
    o_acct_matches = 0
    b_acct_matches = 0
    chunk = 1_000_000
    for start in range(0, total_orig, chunk):
        df_c = lf_orig.slice(start, min(chunk, total_orig - start)).collect()
        h_series = df_c.select(
            pl.struct(
                [
                    pl.col("EPOCH_SECONDS"),
                    (pl.col("USD_AMOUNT") * 100.0).round(0).cast(pl.Int64).alias("usd_c"),
                    pl.col("ORDERING_BIC8"),
                    pl.col("BENEFICIARY_BIC8"),
                    pl.col("ORDERING_ACCOUNT"),
                    pl.col("BENEFICIARY_ACCOUNT"),
                ]
            ).hash(seed=42)
        ).to_series()
        # Fast Polars membership check
        m_key = int(h_series.is_in(gen_key_hashes).sum())
        key_matches += m_key
        o_acct_matches += len(gen_o_accts.intersection(df_c["ORDERING_ACCOUNT"].unique().to_list()))
        b_acct_matches += len(gen_b_accts.intersection(df_c["BENEFICIARY_ACCOUNT"].unique().to_list()))
        del df_c, h_series
        gc.collect()

    elapsed = time.perf_counter() - t0
    print(f"  Checked against {total_orig:,} original rows in {elapsed:.1f}s:")
    print(f"    Strong composite-key collisions : {key_matches}")
    print(f"    Exact ORDERING_ACCOUNT overlap  : {o_acct_matches}")
    print(f"    Exact BENEFICIARY_ACCOUNT overlap: {b_acct_matches}")
    assert key_matches == 0, f"FAIL: Found {key_matches} exact record collisions with original dataset!"
    print("  Zero exact original records reproduced [PASS]")


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate submission ZIP, run main.__main__(), and verify output.csv.")
    parser.add_argument("--check-determinism", action="store_true", help="Run twice from ZIP and assert identical SHA-256.")
    parser.add_argument(
        "--keep-output",
        default=os.path.join(SUBMISSION_DIR, "output.csv"),
        help="Where to copy the generated output.csv for downstream scoring.",
    )
    args = parser.parse_args()

    build_zip(SUBMISSION_DIR, ZIP_PATH)

    print("\n=== 2. ISOLATED ZIP EXECUTION (main.__main__()) ===")
    csv_path, elapsed, peak_mb, sha1 = run_isolated_from_zip(ZIP_PATH, keep_csv_dest=args.keep_output)
    print(f"  Runtime   : {elapsed:.2f}s (limit: 3600s, target: <=900s)")
    print(f"  Peak RSS  : {peak_mb:.1f} MB (target: <=4096 MB)")
    print(f"  SHA-256   : {sha1}")
    assert elapsed <= 3600.0, "FAIL: Exceeded 60-minute runtime limit!"

    if args.check_determinism:
        print("\n=== 2b. DETERMINISM CHECK (2nd independent run) ===")
        _, elapsed2, peak_mb2, sha2 = run_isolated_from_zip(ZIP_PATH, keep_csv_dest=None)
        print(f"  Run 2     : {elapsed2:.2f}s, peak RSS {peak_mb2:.1f} MB, SHA-256 {sha2}")
        assert sha1 == sha2, f"FAIL: Non-deterministic output! {sha1} != {sha2}"
        print("  Determinism verified (identical SHA-256) [PASS]")

    check_csv_format(csv_path)
    check_no_original_duplicates(csv_path)
    print("\nALL SUBMISSION CHECKS PASSED.")


if __name__ == "__main__":
    main()
