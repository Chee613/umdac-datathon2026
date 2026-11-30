"""Local evaluation scorer for UMDAC Datathon 2026 Final Round (Swift generator).

Compares a 1M-row generated CSV (or parquet, e.g. second real sample) against
the cached 1M-row original sample (orig_sample_a.parquet) on:
  1. Per-column Jensen-Shannon distance (base 2, range [0, 1])
     - Numeric columns: quantile bins (EPOCH_SECONDS), log10 bins (USD_AMOUNT, TOTAL_DURATION)
     - Categorical columns: both unbucketed exact-union JSD and top-200 bucketed JSD
     - Derived seed-invariant structural metrics for accounts and paths
     - Free-text columns: 8 basic numeric metrics + per-TOKENS-tag counts & lengths
  2. Theil's U matrix U(X|Y) across all 20 discretised columns (380 ordered pairs)
     + extended structural Theil's U diagnostic
  3. Graph checks on (ORDERING_BIC8 -> BENEFICIARY_BIC8) and BIC8_PATH hop edges:
     node/edge counts, top-50 node overlap, unweighted/weighted in/out degree JSD, edge weight JSD.
  4. Composite distance (0=identical, 1=worst) + Markdown and JSON reports.

Assumptions about the unseen official grader are documented explicitly in the JSON/MD output.
"""

from __future__ import annotations

import argparse
import gc
import json
import math
import os
import pickle
import re
import time
from collections import Counter, defaultdict
from typing import Any

import numpy as np
import polars as pl
from scipy.spatial.distance import jensenshannon

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REF = os.path.join(SCRIPT_DIR, "cache", "orig_sample_a.parquet")
DEFAULT_OUT_DIR = os.path.join(SCRIPT_DIR, "reports")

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

CSV_SCHEMA = {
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

NUMERIC_COLS = ["EPOCH_SECONDS", "USD_AMOUNT", "TOTAL_DURATION"]
REF_CATEGORICAL_COLS = [
    "CURRENCY_CODE",
    "ORDERING_BIC8",
    "BENEFICIARY_BIC8",
    "CONTINUITY_QFLAG",
    "CURRENCY_CONVERSION_COUNT",
    "PARTICIPANT_COUNT",
    "TRANSACTION_TYPE_CODE",
    "ORDERING_TYPE",
    "BENEFICIARY_TYPE",
    "ANOMALY_TYPE",
]
HIGH_CARD_ENTITY_COLS = ["BIC8_PATH", "ORDERING_ACCOUNT", "BENEFICIARY_ACCOUNT"]
TEXT_COLS = [
    "ORDERING_DETAILS",
    "ORDERING_TOKENS",
    "BENEFICIARY_DETAILS",
    "BENEFICIARY_TOKENS",
]
TOKENS_COLS = ["ORDERING_TOKENS", "BENEFICIARY_TOKENS"]
TOP_K_CAT = 200
THEIL_TOP_K = 200

TAG_RE = re.compile(r"<([^>:]+)(?::([^>]+))?>")
# Tags whose payload carries a meaningful numeric length (directly or via :CC:N or len(payload))
NUMERIC_PAYLOAD_TAGS = {
    "iban",
    "street",
    "business",
    "company_keyword",
    "other_words",
    "other_word",
    "last_name",
    "first_name",
    "numerical",
    "truncation",
    "line_break",
}
CC_LEN_TAGS = {"city", "post_code"}
STR_LEN_TAGS = {"chr", "finance_word", "stop_word"}


def jsd_from_counts(p_counts: np.ndarray, q_counts: np.ndarray) -> float:
    """Jensen-Shannon distance (base 2, in [0, 1]) from two non-negative count arrays."""
    p = np.asarray(p_counts, dtype=np.float64)
    q = np.asarray(q_counts, dtype=np.float64)
    ps, qs = p.sum(), q.sum()
    if ps <= 0 and qs <= 0:
        return 0.0
    if ps <= 0 or qs <= 0:
        return 1.0
    p = p / ps
    q = q / qs
    val = float(jensenshannon(p, q, base=2.0))
    if math.isnan(val):
        return 0.0
    return max(0.0, min(1.0, val))


def jsd_from_counter_dicts(
    ref_counts: dict[Any, int], gen_counts: dict[Any, int], top_k: int | None = None
) -> float:
    """Compute JSD (base 2) between two category frequency dicts.

    If top_k is given, keeps the top_k most frequent keys from ref_counts and buckets
    everything else (including unseen gen keys) into '__OTHER__'.
    """
    if top_k is None:
        keys = list(set(ref_counts.keys()) | set(gen_counts.keys()))
        p = np.fromiter((ref_counts.get(k, 0) for k in keys), dtype=np.float64, count=len(keys))
        q = np.fromiter((gen_counts.get(k, 0) for k in keys), dtype=np.float64, count=len(keys))
        return jsd_from_counts(p, q)

    sorted_ref = sorted(ref_counts.items(), key=lambda kv: (-kv[1], str(kv[0])))
    top_keys = [k for k, _ in sorted_ref[:top_k]]
    top_set = set(top_keys)

    ref_other = sum(v for k, v in ref_counts.items() if k not in top_set)
    gen_other = sum(v for k, v in gen_counts.items() if k not in top_set)

    p = np.array([ref_counts.get(k, 0) for k in top_keys] + [ref_other], dtype=np.float64)
    q = np.array([gen_counts.get(k, 0) for k in top_keys] + [gen_other], dtype=np.float64)
    return jsd_from_counts(p, q)


def make_quantile_edges(arr: np.ndarray, n_bins: int = 100) -> np.ndarray:
    qs = np.linspace(0.0, 1.0, n_bins + 1)
    edges = np.unique(np.quantile(arr, qs))
    if len(edges) < 2:
        edges = np.array([float(arr.min()), float(arr.max()) + 1.0], dtype=np.float64)
    return edges


def make_log_edges(arr: np.ndarray, n_bins: int = 100, floor: float = 1e-4) -> np.ndarray:
    pos = arr[arr > 0]
    lo = math.log10(max(float(pos.min()), floor))
    hi = math.log10(max(float(pos.max()), floor * 10.0))
    if hi <= lo:
        hi = lo + 1.0
    return np.linspace(lo, hi, n_bins + 1)


def hist_with_overflow(arr: np.ndarray, edges: np.ndarray, is_log: bool = False, floor: float = 1e-4) -> np.ndarray:
    """Bin array into [non_pos (if log), underflow, bin_0..bin_{M-1}, overflow]."""
    arr = np.asarray(arr, dtype=np.float64)
    if is_log:
        non_pos = int(np.sum(arr <= 0))
        vals = np.log10(np.maximum(arr[arr > 0], floor))
    else:
        non_pos = 0
        vals = arr

    n_inner = len(edges) - 1
    under = int(np.sum(vals < edges[0]))
    over = int(np.sum(vals > edges[-1]))
    in_mask = (vals >= edges[0]) & (vals <= edges[-1])
    inner, _ = np.histogram(vals[in_mask], bins=edges)
    if is_log:
        return np.concatenate(([non_pos, under], inner, [over])).astype(np.float64)
    return np.concatenate(([under], inner, [over])).astype(np.float64)


def scan_dataset(path: str) -> pl.LazyFrame:
    if path.lower().endswith(".parquet"):
        lf = pl.scan_parquet(path)
    else:
        lf = pl.scan_csv(
            path,
            schema=CSV_SCHEMA,
            null_values=[],
            ignore_errors=False,
        )
    return lf.with_columns(pl.col("ANOMALY_TYPE").fill_null(""))


def validate_columns(path: str) -> list[str]:
    lf = scan_dataset(path)
    cols = lf.collect_schema().names()
    if cols != EXPECTED_COLS:
        raise ValueError(f"Column mismatch in {path}!\nExpected: {EXPECTED_COLS}\nGot:      {cols}")
    return cols


def value_counts_dict(series: pl.Series) -> dict[Any, int]:
    vc = series.value_counts(sort=False)
    col_name = series.name
    keys = vc[col_name].to_list()
    cnts = vc["count"].to_list()
    return dict(zip(keys, cnts))


def extract_text_metrics_single_col(series: pl.Series, is_tokens: bool) -> dict[str, Any]:
    """Compute basic numeric metrics (and TOKENS tag counts/lengths) for one text column."""
    df_m = pl.DataFrame({"s": series}).select(
        char_len=pl.col("s").str.len_chars().cast(pl.Int32),
        line_count=(pl.col("s").str.count_matches("\n", literal=True) + 1).cast(pl.Int32),
        word_count=pl.col("s").str.count_matches(r"\S+").cast(pl.Int32),
        digit_count=pl.col("s").str.count_matches(r"[0-9]").cast(pl.Int32),
        letter_count=pl.col("s").str.count_matches(r"[A-Za-z]").cast(pl.Int32),
        space_count=pl.col("s").str.count_matches(" ", literal=True).cast(pl.Int32),
        punct_count=pl.col("s").str.count_matches(r"[^A-Za-z0-9\s]").cast(pl.Int32),
        tag_count=pl.col("s").str.count_matches("<", literal=True).cast(pl.Int32),
    )

    metrics = {c: df_m[c].to_numpy() for c in df_m.columns}
    # Summary style indicator for extended Theil's U
    is_123 = series.str.contains(r"(?m)^1/").to_numpy()
    has_nl = (metrics["line_count"] > 1)
    starts_slash = series.str.starts_with("/").to_numpy()
    # 0=bic_bare (1 line, no slash), 1=bic_acct_or_2line_bic, 2=structured_123, 3=unstructured
    style = np.where(
        ~has_nl,
        0,
        np.where(is_123, 2, np.where(starts_slash, 3, 1)),
    ).astype(np.int32)

    out: dict[str, Any] = {
        "metrics": metrics,
        "style": style,
    }

    if is_tokens:
        # Deduplicate strings first for fast tag extraction
        vc = series.value_counts(sort=False)
        uniq_strs = vc[series.name].to_list()
        uniq_cnts = vc["count"].to_list()
        total_rows = int(sum(uniq_cnts))

        # Per-tag count-per-row distribution: tag -> Counter(count_in_row -> weighted_rows)
        tag_row_counts: dict[str, Counter[int]] = defaultdict(Counter)
        tag_nonzero_rows: Counter[str] = Counter()
        # Per-tag length distribution: tag -> Counter(length_val -> weighted_occurrences)
        tag_len_counts: dict[str, Counter[int]] = defaultdict(Counter)

        for s_val, freq in zip(uniq_strs, uniq_cnts):
            if not s_val:
                continue
            local_counts: dict[str, int] = {}
            for m in TAG_RE.finditer(s_val):
                t = m.group(1)
                payload = m.group(2)
                local_counts[t] = local_counts.get(t, 0) + 1
                if payload is not None:
                    if t in NUMERIC_PAYLOAD_TAGS:
                        try:
                            tag_len_counts[t][int(payload)] += freq
                        except ValueError:
                            tag_len_counts[t][len(payload)] += freq
                    elif t in CC_LEN_TAGS:
                        parts = payload.rsplit(":", 1)
                        if len(parts) == 2:
                            try:
                                tag_len_counts[t][int(parts[1])] += freq
                            except ValueError:
                                pass
                    elif t in STR_LEN_TAGS:
                        tag_len_counts[t][len(payload)] += freq
            for t, c_in_row in local_counts.items():
                tag_row_counts[t][c_in_row] += freq
                tag_nonzero_rows[t] += freq

        # Fill zero-occurrence rows for each discovered tag
        for t in list(tag_row_counts.keys()):
            z = total_rows - tag_nonzero_rows[t]
            if z > 0:
                tag_row_counts[t][0] += z

        out["tag_row_counts"] = {t: dict(c) for t, c in tag_row_counts.items()}
        out["tag_len_counts"] = {t: dict(c) for t, c in tag_len_counts.items()}
        out["total_rows"] = total_rows

    return out


def extract_account_metrics(series: pl.Series) -> dict[str, Any]:
    """Seed-invariant structural metrics for ORDERING_ACCOUNT / BENEFICIARY_ACCOUNT."""
    s_stripped = series.str.strip_prefix("_FAKE_")
    is_iban = s_stripped.str.contains(r"^[A-Z]{2}[0-9]{2}").cast(pl.Int32).to_numpy()
    char_len = series.str.len_chars().cast(pl.Int32).to_numpy()
    digit_count = s_stripped.str.count_matches(r"[0-9]").cast(pl.Int32).to_numpy()
    letter_count = s_stripped.str.count_matches(r"[A-Za-z]").cast(pl.Int32).to_numpy()
    punct_count = s_stripped.str.count_matches(r"[^A-Za-z0-9]").cast(pl.Int32).to_numpy()
    vc = series.value_counts(sort=False)
    tx_per_acct = vc["count"].to_numpy().astype(np.float64)
    return {
        "is_iban": is_iban,
        "char_len": char_len,
        "digit_count": digit_count,
        "letter_count": letter_count,
        "punct_count": punct_count,
        "tx_per_acct": tx_per_acct,
        "n_distinct": int(len(tx_per_acct)),
    }


def extract_path_graph(path_series: pl.Series, obic_series: pl.Series, bbic_series: pl.Series) -> dict[str, Any]:
    """Extract endpoint graph (OBIC->BBIC) and hop graph (consecutive non-'...' BIC8_PATH edges)."""
    # 1. Endpoint graph
    ep_df = pl.DataFrame({"u": obic_series, "v": bbic_series})
    ep_edges = ep_df.group_by(["u", "v"]).len(name="w")
    ep_u = ep_edges["u"].to_list()
    ep_v = ep_edges["v"].to_list()
    ep_w = ep_edges["w"].to_numpy()

    ep_out_unw: Counter[str] = Counter()
    ep_in_unw: Counter[str] = Counter()
    ep_out_w: Counter[str] = Counter()
    ep_in_w: Counter[str] = Counter()
    for u, v, w in zip(ep_u, ep_v, ep_w):
        wi = int(w)
        ep_out_unw[u] += 1
        ep_in_unw[v] += 1
        ep_out_w[u] += wi
        ep_in_w[v] += wi
    ep_nodes = set(ep_out_w.keys()) | set(ep_in_w.keys())
    ep_total_w = {n: ep_out_w[n] + ep_in_w[n] for n in ep_nodes}
    ep_top50_nodes = [n for n, _ in sorted(ep_total_w.items(), key=lambda kv: (-kv[1], kv[0]))[:50]]

    # 2. Hop graph + path structural flags (deduplicate paths first!)
    p_vc = path_series.value_counts(sort=False)
    uniq_paths = p_vc[path_series.name].to_list()
    uniq_p_cnts = p_vc["count"].to_list()

    hop_edge_w: Counter[tuple[str, str]] = Counter()
    for p_str, freq in zip(uniq_paths, uniq_p_cnts):
        parts = p_str.split(";")
        for i in range(len(parts) - 1):
            a, b = parts[i], parts[i + 1]
            if a != "..." and b != "...":
                hop_edge_w[(a, b)] += freq

    hop_out_unw: Counter[str] = Counter()
    hop_in_unw: Counter[str] = Counter()
    hop_out_w: Counter[str] = Counter()
    hop_in_w: Counter[str] = Counter()
    for (u, v), wi in hop_edge_w.items():
        hop_out_unw[u] += 1
        hop_in_unw[v] += 1
        hop_out_w[u] += wi
        hop_in_w[v] += wi
    hop_nodes = set(hop_out_w.keys()) | set(hop_in_w.keys())
    hop_total_w = {n: hop_out_w[n] + hop_in_w[n] for n in hop_nodes}
    hop_top50_nodes = [n for n, _ in sorted(hop_total_w.items(), key=lambda kv: (-kv[1], kv[0]))[:50]]
    hop_top50_edges = [e for e, _ in sorted(hop_edge_w.items(), key=lambda kv: (-kv[1], kv[0]))[:50]]

    # 3. Per-row path structural indicators
    first_hop = path_series.str.split(";").list.first()
    last_hop = path_series.str.split(";").list.last()
    hop_count = path_series.str.count_matches(";").cast(pl.Int32).to_numpy() + 1
    has_ellipsis = path_series.str.contains("...", literal=True).cast(pl.Int32).to_numpy()
    start_swap = (first_hop != obic_series).cast(pl.Int32).to_numpy()
    end_swap = (last_hop != bbic_series).cast(pl.Int32).to_numpy()

    return {
        "endpoint": {
            "n_nodes": len(ep_nodes),
            "n_edges": len(ep_w),
            "out_unw": np.fromiter((ep_out_unw.get(n, 0) for n in ep_nodes), dtype=np.float64, count=len(ep_nodes)),
            "in_unw": np.fromiter((ep_in_unw.get(n, 0) for n in ep_nodes), dtype=np.float64, count=len(ep_nodes)),
            "out_w": np.fromiter((ep_out_w.get(n, 0) for n in ep_nodes), dtype=np.float64, count=len(ep_nodes)),
            "in_w": np.fromiter((ep_in_w.get(n, 0) for n in ep_nodes), dtype=np.float64, count=len(ep_nodes)),
            "edge_w": ep_w.astype(np.float64),
            "top50_nodes": ep_top50_nodes,
        },
        "hop": {
            "n_nodes": len(hop_nodes),
            "n_edges": len(hop_edge_w),
            "out_unw": np.fromiter((hop_out_unw.get(n, 0) for n in hop_nodes), dtype=np.float64, count=len(hop_nodes)),
            "in_unw": np.fromiter((hop_in_unw.get(n, 0) for n in hop_nodes), dtype=np.float64, count=len(hop_nodes)),
            "out_w": np.fromiter((hop_out_w.get(n, 0) for n in hop_nodes), dtype=np.float64, count=len(hop_nodes)),
            "in_w": np.fromiter((hop_in_w.get(n, 0) for n in hop_nodes), dtype=np.float64, count=len(hop_nodes)),
            "edge_w": np.fromiter(hop_edge_w.values(), dtype=np.float64, count=len(hop_edge_w)),
            "top50_nodes": hop_top50_nodes,
            "top50_edges": hop_top50_edges,
        },
        "row_struct": {
            "hop_count": hop_count,
            "has_ellipsis": has_ellipsis,
            "start_swap": start_swap,
            "end_swap": end_swap,
            "first_hop_cc": first_hop.str.slice(4, 2).to_numpy(),
            "last_hop_cc": last_hop.str.slice(4, 2).to_numpy(),
        },
    }


def encode_categorical_codes(series: pl.Series, top_keys: list[Any] | None = None, own_top_k: int | None = None) -> tuple[np.ndarray, int]:
    """Encode a Polars Series into dense int32 codes [0..K-1]."""
    if top_keys is not None:
        mapping = {k: i for i, k in enumerate(top_keys)}
        other_id = len(top_keys)
        codes = series.replace_strict(mapping, default=other_id, return_dtype=pl.Int32).to_numpy()
        return codes, other_id + 1

    if own_top_k is not None:
        vc = series.value_counts(sort=True)
        k_list = vc[series.name].head(own_top_k).to_list()
        mapping = {k: i for i, k in enumerate(k_list)}
        other_id = len(k_list)
        codes = series.replace_strict(mapping, default=other_id, return_dtype=pl.Int32).to_numpy()
        return codes, other_id + 1

    vc = series.value_counts(sort=False)
    k_list = vc[series.name].to_list()
    mapping = {k: i for i, k in enumerate(k_list)}
    codes = series.replace_strict(mapping, return_dtype=pl.Int32).to_numpy()
    return codes, len(k_list)


def entropy_from_counts(counts: np.ndarray) -> float:
    total = counts.sum()
    if total <= 0:
        return 0.0
    nz = counts[counts > 0].astype(np.float64)
    p = nz / total
    return float(-np.sum(p * np.log2(p)))


def compute_theils_u_matrix(code_dict: dict[str, tuple[np.ndarray, int]], col_order: list[str]) -> np.ndarray:
    """Compute U(X|Y) matrix where entry [i, j] = U(col_order[i] | col_order[j])."""
    m = len(col_order)
    ent = np.zeros(m, dtype=np.float64)
    for i, c in enumerate(col_order):
        arr, k = code_dict[c]
        ent[i] = entropy_from_counts(np.bincount(arr, minlength=k))

    u_mat = np.zeros((m, m), dtype=np.float64)
    for i in range(m):
        u_mat[i, i] = 1.0 if ent[i] > 1e-12 else 0.0

    for i in range(m):
        xi, ki = code_dict[col_order[i]]
        xi64 = xi.astype(np.int64)
        for j in range(i + 1, m):
            xj, kj = code_dict[col_order[j]]
            joint_size = ki * kj
            if joint_size <= 2_000_000:
                joint_codes = xi64 * kj + xj.astype(np.int64)
                joint_counts = np.bincount(joint_codes, minlength=joint_size)
            else:
                joint_codes = xi64 * kj + xj.astype(np.int64)
                _, joint_counts = np.unique(joint_codes, return_counts=True)
            h_xy = entropy_from_counts(joint_counts)
            mi = max(0.0, ent[i] + ent[j] - h_xy)
            u_mat[i, j] = min(1.0, mi / ent[i]) if ent[i] > 1e-12 else 0.0
            u_mat[j, i] = min(1.0, mi / ent[j]) if ent[j] > 1e-12 else 0.0

    return u_mat


def extract_dataset_profile(
    path: str,
    ref_spec: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Extract all distributions, text metrics, graph statistics, and Theil's U matrix.

    Reads non-text columns first, then each text column individually to keep peak RAM low.
    If ref_spec is None, builds binning specs from this dataset (reference mode).
    """
    t0 = time.perf_counter()
    validate_columns(path)
    lf = scan_dataset(path)

    non_text_cols = [c for c in EXPECTED_COLS if c not in TEXT_COLS]
    df_nt = lf.select(non_text_cols).collect()
    n_rows = df_nt.height

    is_ref = ref_spec is None
    spec: dict[str, Any] = {} if is_ref else ref_spec

    # 1. Numeric distributions
    num_hists: dict[str, np.ndarray] = {}
    theil_codes: dict[str, tuple[np.ndarray, int]] = {}
    if is_ref:
        spec["num_edges"] = {}
        spec["theil_num_edges"] = {}

    for col in NUMERIC_COLS:
        arr = df_nt[col].to_numpy().astype(np.float64)
        is_log = col in ("USD_AMOUNT", "TOTAL_DURATION")
        floor = 1e-4 if col == "USD_AMOUNT" else 0.5
        if is_ref:
            edges = make_log_edges(arr, 100, floor=floor) if is_log else make_quantile_edges(arr, 100)
            t_edges = make_log_edges(arr, 20, floor=floor) if is_log else make_quantile_edges(arr, 20)
            spec["num_edges"][col] = edges
            spec["theil_num_edges"][col] = t_edges
        else:
            edges = spec["num_edges"][col]
            t_edges = spec["theil_num_edges"][col]

        num_hists[col] = hist_with_overflow(arr, edges, is_log=is_log, floor=floor)
        vals = np.log10(np.maximum(arr, floor)) if is_log else arr
        bins = np.searchsorted(t_edges[1:-1], vals, side="right").astype(np.int32)
        theil_codes[col] = (bins, len(t_edges) - 1)

    # 2. Categorical value counts & Theil codes
    cat_counts: dict[str, dict[Any, int]] = {}
    if is_ref:
        spec["bic_top"] = {}

    for col in REF_CATEGORICAL_COLS:
        s = df_nt[col]
        cat_counts[col] = value_counts_dict(s)
        if col in ("ORDERING_BIC8", "BENEFICIARY_BIC8"):
            if is_ref:
                top_bics = [
                    k for k, _ in sorted(cat_counts[col].items(), key=lambda kv: (-kv[1], str(kv[0])))[:THEIL_TOP_K]
                ]
                spec["bic_top"][col] = top_bics
            theil_codes[col] = encode_categorical_codes(s, top_keys=spec["bic_top"][col])
        else:
            theil_codes[col] = encode_categorical_codes(s)

    for col in HIGH_CARD_ENTITY_COLS:
        s = df_nt[col]
        cat_counts[col] = value_counts_dict(s)
        # Seed-invariant internal top-K encoding for Theil's U
        theil_codes[col] = encode_categorical_codes(s, own_top_k=THEIL_TOP_K)

    # 3. Account structural metrics (seed-invariant)
    acct_struct: dict[str, Any] = {}
    if is_ref:
        spec["acct_edges"] = {}
    for col in ("ORDERING_ACCOUNT", "BENEFICIARY_ACCOUNT"):
        am = extract_account_metrics(df_nt[col])
        if is_ref:
            spec["acct_edges"][col] = {
                "tx_per_acct": make_log_edges(am["tx_per_acct"], 40, floor=0.5),
            }
        acct_struct[col] = {
            "n_distinct": am["n_distinct"],
            "is_iban": {int(k): int(v) for k, v in zip(*np.unique(am["is_iban"], return_counts=True))},
            "char_len": {int(k): int(v) for k, v in zip(*np.unique(am["char_len"], return_counts=True))},
            "digit_count": {int(k): int(v) for k, v in zip(*np.unique(am["digit_count"], return_counts=True))},
            "letter_count": {int(k): int(v) for k, v in zip(*np.unique(am["letter_count"], return_counts=True))},
            "punct_count": {int(k): int(v) for k, v in zip(*np.unique(am["punct_count"], return_counts=True))},
            "tx_per_acct_hist": hist_with_overflow(
                am["tx_per_acct"], spec["acct_edges"][col]["tx_per_acct"], is_log=True, floor=0.5
            ),
            "_is_iban_arr": am["is_iban"],
        }

    # 4. Graph & path structural metrics
    graph_raw = extract_path_graph(df_nt["BIC8_PATH"], df_nt["ORDERING_BIC8"], df_nt["BENEFICIARY_BIC8"])
    if is_ref:
        spec["graph_edges"] = {}
        for gname in ("endpoint", "hop"):
            spec["graph_edges"][gname] = {}
            for mname in ("out_unw", "in_unw", "out_w", "in_w", "edge_w"):
                spec["graph_edges"][gname][mname] = make_log_edges(graph_raw[gname][mname], 40, floor=0.5)

    graph_summary: dict[str, Any] = {}
    for gname in ("endpoint", "hop"):
        graph_summary[gname] = {
            "n_nodes": graph_raw[gname]["n_nodes"],
            "n_edges": graph_raw[gname]["n_edges"],
            "top50_nodes": graph_raw[gname]["top50_nodes"],
            "hists": {
                mname: hist_with_overflow(
                    graph_raw[gname][mname], spec["graph_edges"][gname][mname], is_log=True, floor=0.5
                )
                for mname in ("out_unw", "in_unw", "out_w", "in_w", "edge_w")
            },
        }
        if gname == "hop":
            graph_summary[gname]["top50_edges"] = graph_raw[gname]["top50_edges"]

    path_struct_counts = {
        k: {int(u): int(c) for u, c in zip(*np.unique(graph_raw["row_struct"][k], return_counts=True))}
        for k in ("hop_count", "has_ellipsis", "start_swap", "end_swap")
    }

    # Prepare extended structural Theil codes before freeing df_nt
    ext_theil_codes: dict[str, tuple[np.ndarray, int]] = {}
    ext_theil_codes["O_CC"] = encode_categorical_codes(df_nt["ORDERING_BIC8"].str.slice(4, 2))
    ext_theil_codes["B_CC"] = encode_categorical_codes(df_nt["BENEFICIARY_BIC8"].str.slice(4, 2))
    ext_theil_codes["H1_CC"] = encode_categorical_codes(pl.Series("h1", graph_raw["row_struct"]["first_hop_cc"]))
    ext_theil_codes["HLAST_CC"] = encode_categorical_codes(pl.Series("hl", graph_raw["row_struct"]["last_hop_cc"]))
    ext_theil_codes["O_IS_IBAN"] = (acct_struct["ORDERING_ACCOUNT"].pop("_is_iban_arr"), 2)
    ext_theil_codes["B_IS_IBAN"] = (acct_struct["BENEFICIARY_ACCOUNT"].pop("_is_iban_arr"), 2)
    ext_theil_codes["HAS_ELLIPSIS"] = (graph_raw["row_struct"]["has_ellipsis"], 2)
    ext_theil_codes["START_SWAP"] = (graph_raw["row_struct"]["start_swap"], 2)
    ext_theil_codes["END_SWAP"] = (graph_raw["row_struct"]["end_swap"], 2)

    del df_nt, graph_raw
    gc.collect()

    # 5. Text columns — loaded ONE AT A TIME to keep peak RAM low
    text_summary: dict[str, Any] = {}
    if is_ref:
        spec["text_edges"] = {}
        spec["text_theil_len_edges"] = {}

    for col in TEXT_COLS:
        s = lf.select(col).collect()[col]
        is_tok = col in TOKENS_COLS
        tm = extract_text_metrics_single_col(s, is_tokens=is_tok)
        del s
        gc.collect()

        if is_ref:
            spec["text_edges"][col] = {}
            spec["text_theil_len_edges"][col] = make_quantile_edges(tm["metrics"]["char_len"].astype(np.float64), 10)

        col_hists: dict[str, Any] = {}
        for mname, arr in tm["metrics"].items():
            # Integer exact counts for small-range metrics, quantile bins for wide ones
            if mname in ("line_count", "tag_count"):
                col_hists[mname] = {int(u): int(c) for u, c in zip(*np.unique(arr, return_counts=True))}
            else:
                if is_ref:
                    spec["text_edges"][col][mname] = make_quantile_edges(arr.astype(np.float64), 50)
                col_hists[mname] = hist_with_overflow(
                    arr.astype(np.float64), spec["text_edges"][col][mname], is_log=False
                )

        # Discretised code for 20x20 Theil's U: (clipped line_count 1..6) x (char_len decile 0..9)
        lc_clip = np.clip(tm["metrics"]["line_count"] - 1, 0, 5).astype(np.int32)
        len_edges = spec["text_theil_len_edges"][col]
        len_bin = np.searchsorted(len_edges[1:-1], tm["metrics"]["char_len"].astype(np.float64), side="right").astype(np.int32)
        n_lb = len(len_edges) - 1
        theil_codes[col] = (lc_clip * n_lb + len_bin, 6 * n_lb)
        if col == "ORDERING_DETAILS":
            ext_theil_codes["O_TEXT_STYLE"] = (tm["style"], 4)
        elif col == "BENEFICIARY_DETAILS":
            ext_theil_codes["B_TEXT_STYLE"] = (tm["style"], 4)

        entry: dict[str, Any] = {"metric_hists": col_hists}
        if is_tok:
            entry["tag_row_counts"] = tm["tag_row_counts"]
            entry["tag_len_counts"] = tm["tag_len_counts"]
            entry["total_rows"] = tm["total_rows"]
        text_summary[col] = entry
        del tm
        gc.collect()

    # 6. Compute 20x20 Theil's U matrix
    u_mat_20 = compute_theils_u_matrix(theil_codes, EXPECTED_COLS)

    # Extended structural Theil's U (combining core columns + structural indicators)
    ext_cols = [
        "CURRENCY_CODE",
        "USD_AMOUNT",
        "TOTAL_DURATION",
        "CONTINUITY_QFLAG",
        "CURRENCY_CONVERSION_COUNT",
        "PARTICIPANT_COUNT",
        "TRANSACTION_TYPE_CODE",
        "ORDERING_TYPE",
        "BENEFICIARY_TYPE",
        "ANOMALY_TYPE",
        "O_CC",
        "B_CC",
        "H1_CC",
        "HLAST_CC",
        "O_IS_IBAN",
        "B_IS_IBAN",
        "HAS_ELLIPSIS",
        "START_SWAP",
        "END_SWAP",
        "O_TEXT_STYLE",
        "B_TEXT_STYLE",
    ]
    combined_ext = {c: (theil_codes[c] if c in theil_codes else ext_theil_codes[c]) for c in ext_cols}
    u_mat_ext = compute_theils_u_matrix(combined_ext, ext_cols)

    profile = {
        "n_rows": n_rows,
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "num_hists": num_hists,
        "cat_counts": cat_counts,
        "acct_struct": acct_struct,
        "path_struct_counts": path_struct_counts,
        "graph": graph_summary,
        "text": text_summary,
        "u_mat_20": u_mat_20,
        "u_mat_ext": u_mat_ext,
        "ext_cols": ext_cols,
    }
    return profile, spec


def compare_profiles(ref: dict[str, Any], gen: dict[str, Any], run_name: str, target_path: str) -> dict[str, Any]:
    """Compare two extracted dataset profiles and build full scoring report."""
    feature_rows: list[dict[str, Any]] = []

    # --- Pillar A: Numeric & Categorical & Structural Distributions ---
    col_jsd_for_pillar: dict[str, float] = {}

    for col in NUMERIC_COLS:
        d = jsd_from_counts(ref["num_hists"][col], gen["num_hists"][col])
        col_jsd_for_pillar[col] = d
        feature_rows.append(
            {
                "feature": col,
                "group": "numeric",
                "jsd": d,
                "detail": "log10_100bins" if col in ("USD_AMOUNT", "TOTAL_DURATION") else "quantile_100bins",
            }
        )

    cat_table: dict[str, dict[str, Any]] = {}
    for col in REF_CATEGORICAL_COLS + HIGH_CARD_ENTITY_COLS:
        d_unb = jsd_from_counter_dicts(ref["cat_counts"][col], gen["cat_counts"][col], top_k=None)
        d_top = jsd_from_counter_dicts(ref["cat_counts"][col], gen["cat_counts"][col], top_k=TOP_K_CAT)
        cat_table[col] = {
            "jsd_unbucketed": d_unb,
            "jsd_top200": d_top,
            "ref_distinct": len(ref["cat_counts"][col]),
            "gen_distinct": len(gen["cat_counts"][col]),
        }
        if col in REF_CATEGORICAL_COLS:
            col_jsd_for_pillar[col] = d_unb
            feature_rows.append(
                {
                    "feature": col,
                    "group": "ref_categorical",
                    "jsd": d_unb,
                    "jsd_top200": d_top,
                    "detail": f"distinct ref={len(ref['cat_counts'][col]):,} gen={len(gen['cat_counts'][col]):,}",
                }
            )
        else:
            feature_rows.append(
                {
                    "feature": f"{col} [raw_exact]",
                    "group": "entity_raw_diagnostic",
                    "jsd": d_unb,
                    "jsd_top200": d_top,
                    "detail": f"distinct ref={len(ref['cat_counts'][col]):,} gen={len(gen['cat_counts'][col]):,}",
                }
            )

    # Seed-invariant account & path structural metrics (count toward Pillar A for the 3 entity cols)
    for col in ("ORDERING_ACCOUNT", "BENEFICIARY_ACCOUNT"):
        sub_jsds = []
        for m in ("is_iban", "char_len", "digit_count", "letter_count", "punct_count"):
            d = jsd_from_counter_dicts(ref["acct_struct"][col][m], gen["acct_struct"][col][m])
            sub_jsds.append(d)
            feature_rows.append({"feature": f"{col}.{m}", "group": "account_struct", "jsd": d, "detail": "discrete"})
        d_tx = jsd_from_counts(ref["acct_struct"][col]["tx_per_acct_hist"], gen["acct_struct"][col]["tx_per_acct_hist"])
        sub_jsds.append(d_tx)
        feature_rows.append(
            {
                "feature": f"{col}.tx_per_acct",
                "group": "account_struct",
                "jsd": d_tx,
                "detail": f"distinct ref={ref['acct_struct'][col]['n_distinct']:,} gen={gen['acct_struct'][col]['n_distinct']:,}",
            }
        )
        col_jsd_for_pillar[col] = float(np.mean(sub_jsds))

    path_sub_jsds = []
    for m in ("hop_count", "has_ellipsis", "start_swap", "end_swap"):
        d = jsd_from_counter_dicts(ref["path_struct_counts"][m], gen["path_struct_counts"][m])
        path_sub_jsds.append(d)
        feature_rows.append({"feature": f"BIC8_PATH.{m}", "group": "path_struct", "jsd": d, "detail": "discrete"})
    col_jsd_for_pillar["BIC8_PATH"] = float(np.mean(path_sub_jsds))

    pillar_dist_jsd = float(np.mean(list(col_jsd_for_pillar.values())))

    # --- Pillar B: Free-text derived metrics & TOKENS tag counts/lengths ---
    text_jsds: list[float] = []
    for col in TEXT_COLS:
        for mname, ref_h in ref["text"][col]["metric_hists"].items():
            gen_h = gen["text"][col]["metric_hists"][mname]
            if isinstance(ref_h, dict):
                d = jsd_from_counter_dicts(ref_h, gen_h)
            else:
                d = jsd_from_counts(ref_h, gen_h)
            text_jsds.append(d)
            feature_rows.append({"feature": f"{col}.{mname}", "group": "text_metric", "jsd": d, "detail": "base_metric"})

        if col in TOKENS_COLS:
            ref_trc = ref["text"][col]["tag_row_counts"]
            gen_trc = gen["text"][col]["tag_row_counts"]
            ref_tlc = ref["text"][col]["tag_len_counts"]
            gen_tlc = gen["text"][col]["tag_len_counts"]
            ref_n = ref["text"][col]["total_rows"]
            gen_n = gen["text"][col]["total_rows"]

            all_tags = sorted(set(ref_trc.keys()) | set(gen_trc.keys()))
            for t in all_tags:
                rc_r = ref_trc.get(t, {0: ref_n})
                rc_g = gen_trc.get(t, {0: gen_n})
                d_cnt = jsd_from_counter_dicts(rc_r, rc_g)
                text_jsds.append(d_cnt)
                feature_rows.append(
                    {"feature": f"{col}.tag_count[{t}]", "group": "tokens_tag_count", "jsd": d_cnt, "detail": "per_row_count"}
                )

                if t in ref_tlc or t in gen_tlc:
                    lc_r = ref_tlc.get(t, {})
                    lc_g = gen_tlc.get(t, {})
                    # Ignore ultra-rare tag (<5 occurrences in ref and gen) from distorting mean? Keep all, report clearly
                    d_len = jsd_from_counter_dicts(lc_r, lc_g)
                    text_jsds.append(d_len)
                    feature_rows.append(
                        {"feature": f"{col}.tag_len[{t}]", "group": "tokens_tag_len", "jsd": d_len, "detail": "tag_length"}
                    )

    pillar_text_jsd = float(np.mean(text_jsds)) if text_jsds else 0.0

    # --- Pillar C: Theil's U 20x20 Matrix ---
    u_ref = ref["u_mat_20"]
    u_gen = gen["u_mat_20"]
    u_diff = np.abs(u_ref - u_gen)
    pairs_20: list[dict[str, Any]] = []
    m20 = len(EXPECTED_COLS)
    for i in range(m20):
        for j in range(m20):
            if i == j:
                continue
            pairs_20.append(
                {
                    "x": EXPECTED_COLS[i],
                    "y": EXPECTED_COLS[j],
                    "u_ref": float(u_ref[i, j]),
                    "u_gen": float(u_gen[i, j]),
                    "abs_diff": float(u_diff[i, j]),
                }
            )
    pairs_20.sort(key=lambda r: -r["abs_diff"])
    theils_u_mae = float(np.mean([r["abs_diff"] for r in pairs_20]))
    theils_u_max = float(pairs_20[0]["abs_diff"])

    # Extended structural Theil's U
    u_ref_ext = ref["u_mat_ext"]
    u_gen_ext = gen["u_mat_ext"]
    ext_cols = ref["ext_cols"]
    pairs_ext: list[dict[str, Any]] = []
    for i in range(len(ext_cols)):
        for j in range(len(ext_cols)):
            if i == j:
                continue
            pairs_ext.append(
                {
                    "x": ext_cols[i],
                    "y": ext_cols[j],
                    "u_ref": float(u_ref_ext[i, j]),
                    "u_gen": float(u_gen_ext[i, j]),
                    "abs_diff": float(abs(u_ref_ext[i, j] - u_gen_ext[i, j])),
                }
            )
    pairs_ext.sort(key=lambda r: -r["abs_diff"])
    theils_u_ext_mae = float(np.mean([r["abs_diff"] for r in pairs_ext]))

    # --- Pillar D: Graph checks ---
    graph_report: dict[str, Any] = {}
    graph_dist_terms: list[float] = []
    for gname in ("endpoint", "hop"):
        rg = ref["graph"][gname]
        gg = gen["graph"][gname]
        t50_r = set(rg["top50_nodes"])
        t50_g = set(gg["top50_nodes"])
        ov_nodes = len(t50_r & t50_g)
        ov_rate = ov_nodes / 50.0
        metric_jsds = {}
        for mname in ("out_unw", "in_unw", "out_w", "in_w", "edge_w"):
            d = jsd_from_counts(rg["hists"][mname], gg["hists"][mname])
            metric_jsds[mname] = d
            graph_dist_terms.append(d)
            feature_rows.append({"feature": f"graph_{gname}.{mname}", "group": "graph", "jsd": d, "detail": "log_40bins"})
        graph_dist_terms.append(1.0 - ov_rate)
        feature_rows.append(
            {
                "feature": f"graph_{gname}.top50_node_miss",
                "group": "graph",
                "jsd": 1.0 - ov_rate,
                "detail": f"overlap={ov_nodes}/50",
            }
        )
        g_entry: dict[str, Any] = {
            "ref_nodes": rg["n_nodes"],
            "gen_nodes": gg["n_nodes"],
            "ref_edges": rg["n_edges"],
            "gen_edges": gg["n_edges"],
            "top50_node_overlap": ov_nodes,
            "top50_node_jaccard": len(t50_r & t50_g) / max(1, len(t50_r | t50_g)),
            "jsds": metric_jsds,
        }
        if gname == "hop":
            e50_r = set(rg["top50_edges"])
            e50_g = set(gg["top50_edges"])
            g_entry["top50_edge_overlap"] = len(e50_r & e50_g)
        graph_report[gname] = g_entry

    pillar_graph = float(np.mean(graph_dist_terms))

    # --- Composite Score ---
    composite_distance = (
        0.30 * pillar_dist_jsd
        + 0.25 * pillar_text_jsd
        + 0.30 * theils_u_mae
        + 0.15 * pillar_graph
    )
    composite_score_100 = 100.0 * (1.0 - composite_distance)

    feature_rows.sort(key=lambda r: -r["jsd"])

    return {
        "run_name": run_name,
        "target_path": target_path,
        "ref_rows": ref["n_rows"],
        "gen_rows": gen["n_rows"],
        "composite_distance": composite_distance,
        "composite_score_100": composite_score_100,
        "pillars": {
            "dist_jsd_mean": pillar_dist_jsd,
            "text_jsd_mean": pillar_text_jsd,
            "theils_u_20x20_mae": theils_u_mae,
            "theils_u_20x20_max": theils_u_max,
            "theils_u_ext_mae": theils_u_ext_mae,
            "graph_dist_mean": pillar_graph,
        },
        "weights": {"dist": 0.30, "text": 0.25, "theils_u": 0.30, "graph": 0.15},
        "column_pillar_jsd": col_jsd_for_pillar,
        "categorical_detail": cat_table,
        "graph": graph_report,
        "theils_u_worst15": pairs_20[:15],
        "theils_u_ext_worst15": pairs_ext[:15],
        "features_sorted_worst": feature_rows,
        "grader_assumptions": [
            "JSD uses base-2 logarithm (range [0, 1]).",
            "Continuous numeric columns use 100 shared bins from original (quantile for EPOCH_SECONDS; log10 for USD_AMOUNT and TOTAL_DURATION).",
            "High-cardinality sampled entity columns (ORDERING_ACCOUNT, BENEFICIARY_ACCOUNT, BIC8_PATH) are scored in Pillar A using seed-invariant structural metrics (IBAN flag, char/digit/letter/punct counts, tx-per-account concentration, path hops/ellipsis/swaps), while exact raw string JSD (unbucketed and top-200) is reported separately as a diagnostic.",
            "Free-text metrics assumed: char_len, line_count, word_count, digit_count, letter_count, space_count, punct_count, tag_count ('<'), plus per-TOKENS-tag occurrence counts and parsed tag lengths.",
            "Theil's U 20x20 discretisation: 20 bins for numeric columns, exact values for low-card categoricals, original top-200 for BIC8s, dataset-own top-200 for accounts and BIC8_PATH (seed-invariant), and (line_count x char_len_decile) for free-text columns.",
            "Composite score (0-100) is an internal diagnostic proxy (30% dist, 25% text, 30% Theil's U, 15% graph) and NOT the official leaderboard formula.",
        ],
    }


def render_markdown(rep: dict[str, Any]) -> str:
    p = rep["pillars"]
    lines = [
        f"# Local Scorer Report: `{rep['run_name']}`",
        "",
        f"- **Target:** `{rep['target_path']}` (`{rep['gen_rows']:,}` rows vs `{rep['ref_rows']:,}` reference rows)",
        f"- **Local Proxy Composite Score:** **{rep['composite_score_100']:.2f} / 100** (composite distance `{rep['composite_distance']:.5f}`, lower is better)",
        "",
        "## Pillar Summary",
        "| Pillar | Weight | Distance / Error (lower = better) |",
        "|---|---:|---:|",
        f"| Distribution Similarity (16 non-text cols JSD) | 30% | `{p['dist_jsd_mean']:.5f}` |",
        f"| Free-Text & TOKENS Quality (derived metrics JSD) | 25% | `{p['text_jsd_mean']:.5f}` |",
        f"| Statistical Relationships (20x20 Theil's U MAE) | 30% | `{p['theils_u_20x20_mae']:.5f}` (max `{p['theils_u_20x20_max']:.4f}`) |",
        f"| Graph Fidelity (Endpoint + Hop graphs) | 15% | `{p['graph_dist_mean']:.5f}` |",
        f"| *Diagnostic: Extended Structural Theil's U MAE* | — | `{p['theils_u_ext_mae']:.5f}` |",
        "",
        "## Categorical Columns (Unbucketed vs Top-200 JSD)",
        "| Column | Unbucketed JSD | Top-200 JSD | Ref Distinct | Gen Distinct |",
        "|---|---:|---:|---:|---:|",
    ]
    for col, info in sorted(rep["categorical_detail"].items(), key=lambda kv: -kv[1]["jsd_unbucketed"]):
        lines.append(
            f"| `{col}` | `{info['jsd_unbucketed']:.5f}` | `{info['jsd_top200']:.5f}` | {info['ref_distinct']:,} | {info['gen_distinct']:,} |"
        )

    lines += [
        "",
        "## Graph Checks",
        "| Graph | Ref Nodes | Gen Nodes | Ref Edges | Gen Edges | Top-50 Node Overlap | Out-Deg Unw JSD | In-Deg Unw JSD | Out-Deg W JSD | In-Deg W JSD | Edge W JSD |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for gname in ("endpoint", "hop"):
        g = rep["graph"][gname]
        j = g["jsds"]
        extra = f" (top-50 edges: {g['top50_edge_overlap']}/50)" if "top50_edge_overlap" in g else ""
        lines.append(
            f"| `{gname}`{extra} | {g['ref_nodes']:,} | {g['gen_nodes']:,} | {g['ref_edges']:,} | {g['gen_edges']:,} | "
            f"{g['top50_node_overlap']}/50 | `{j['out_unw']:.4f}` | `{j['in_unw']:.4f}` | `{j['out_w']:.4f}` | `{j['in_w']:.4f}` | `{j['edge_w']:.4f}` |"
        )

    lines += [
        "",
        "## 15 Worst Theil's U Pairs (20x20 Official Columns)",
        "| Rank | X (Predicted) | Y (Given) | U_ref(X\\|Y) | U_gen(X\\|Y) | \\|Diff\\| |",
        "|---:|---|---|---:|---:|---:|",
    ]
    for idx, r in enumerate(rep["theils_u_worst15"], 1):
        lines.append(
            f"| {idx} | `{r['x']}` | `{r['y']}` | `{r['u_ref']:.4f}` | `{r['u_gen']:.4f}` | `{r['abs_diff']:.4f}` |"
        )

    lines += [
        "",
        "## 15 Worst Extended Structural Theil's U Pairs",
        "| Rank | X (Predicted) | Y (Given) | U_ref(X\\|Y) | U_gen(X\\|Y) | \\|Diff\\| |",
        "|---:|---|---|---:|---:|---:|",
    ]
    for idx, r in enumerate(rep["theils_u_ext_worst15"], 1):
        lines.append(
            f"| {idx} | `{r['x']}` | `{r['y']}` | `{r['u_ref']:.4f}` | `{r['u_gen']:.4f}` | `{r['abs_diff']:.4f}` |"
        )

    lines += [
        "",
        "## All Features Sorted by Worst JSD (Top 40)",
        "| Rank | Feature | Group | JSD (base 2) | Detail |",
        "|---:|---|---|---:|---|",
    ]
    for idx, r in enumerate(rep["features_sorted_worst"][:40], 1):
        lines.append(f"| {idx} | `{r['feature']}` | `{r['group']}` | `{r['jsd']:.5f}` | {r['detail']} |")

    lines += ["", "## Explicit Grader Assumptions"]
    for a in rep["grader_assumptions"]:
        lines.append(f"- {a}")

    return "\n".join(lines) + "\n"


def load_or_extract_ref(ref_path: str) -> tuple[dict[str, Any], dict[str, Any]]:
    cache_path = os.path.join(SCRIPT_DIR, "cache", "ref_profile_cache_v1.pkl")
    ref_stat = (os.path.abspath(ref_path), os.path.getsize(ref_path), int(os.path.getmtime(ref_path)))
    if os.path.exists(cache_path):
        try:
            with open(cache_path, "rb") as f:
                cached = pickle.load(f)
            if cached.get("ref_stat") == ref_stat:
                print(f"[scorer] Loaded cached reference profile ({cached['ref_prof']['n_rows']:,} rows)", flush=True)
                return cached["ref_prof"], cached["spec"]
        except Exception:
            pass
    print(f"[scorer] Extracting reference profile: {ref_path}", flush=True)
    ref_prof, spec = extract_dataset_profile(ref_path, ref_spec=None)
    print(f"[scorer] Reference profile done in {ref_prof['elapsed_s']:.1f}s ({ref_prof['n_rows']:,} rows)", flush=True)
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    with open(cache_path, "wb") as f:
        pickle.dump({"ref_stat": ref_stat, "ref_prof": ref_prof, "spec": spec}, f, protocol=pickle.HIGHEST_PROTOCOL)
    return ref_prof, spec


def main() -> None:
    parser = argparse.ArgumentParser(description="Score a 1M-row generated Swift dataset against original 1M sample.")
    parser.add_argument("--target", required=True, help="Path to generated CSV or Parquet file.")
    parser.add_argument("--ref", default=DEFAULT_REF, help="Path to reference 1M Parquet (orig_sample_a.parquet).")
    parser.add_argument("--name", required=True, help="Run name for report files.")
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR, help="Directory to write .json and .md reports.")
    args = parser.parse_args()

    t0 = time.perf_counter()
    ref_prof, spec = load_or_extract_ref(args.ref)

    print(f"[scorer] Extracting target profile:    {args.target}", flush=True)
    gen_prof, _ = extract_dataset_profile(args.target, ref_spec=spec)
    print(f"[scorer] Target profile done in    {gen_prof['elapsed_s']:.1f}s ({gen_prof['n_rows']:,} rows)", flush=True)

    report = compare_profiles(ref_prof, gen_prof, run_name=args.name, target_path=args.target)
    report["scorer_runtime_s"] = round(time.perf_counter() - t0, 2)

    os.makedirs(args.out_dir, exist_ok=True)
    json_path = os.path.join(args.out_dir, f"{args.name}.json")
    md_path = os.path.join(args.out_dir, f"{args.name}.md")

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(render_markdown(report))

    p = report["pillars"]
    print(f"\n=== SCORE SUMMARY: {args.name} (total {report['scorer_runtime_s']:.1f}s) ===")
    print(f"  Local Proxy Score : {report['composite_score_100']:.2f} / 100 (dist={report['composite_distance']:.5f})")
    print(f"  Dist JSD (16 cols): {p['dist_jsd_mean']:.5f}")
    print(f"  Text JSD (metrics): {p['text_jsd_mean']:.5f}")
    print(f"  Theil's U 20x20   : MAE={p['theils_u_20x20_mae']:.5f}  MAX={p['theils_u_20x20_max']:.4f}")
    print(f"  Theil's U Ext     : MAE={p['theils_u_ext_mae']:.5f}")
    print(f"  Graph dist mean   : {p['graph_dist_mean']:.5f}")
    print(f"  Reports saved to  : {md_path}")


if __name__ == "__main__":
    main()
