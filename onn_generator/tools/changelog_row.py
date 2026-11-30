"""Print (and optionally append) a CHANGELOG.md row from a score.py report JSON (+ optional checks JSON).
Usage: python onn_generator/tools/changelog_row.py <report.json> --change "..." --decision keep [--checks c.json] [--append]"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CL = os.path.join(os.path.dirname(HERE), "CHANGELOG.md")
HEADER = ("| Version | Change (rule / hypothesis) | Score | Dist | Text | Theil MAE (max) | Graph | 5 worst features | "
          "3 worst Theil pairs | Runtime / RSS / ZIP | Decision |\n|---|---|---:|---:|---:|---:|---:|---|---|---|---|\n")


def row(rep, change, decision, checks=None, version=None):
    p = rep["pillars"]
    worst = "; ".join(f"{f['feature']} {f['jsd']:.4f}" for f in
                      [f for f in rep["features_sorted_worst"] if "raw_exact" not in f["feature"]][:5])
    th = "; ".join(f"U({t['x']}\\|{t['y']}) {t['u_gen']:.3f} vs {t['u_ref']:.3f}" for t in rep["theils_u_worst15"][:3])
    rt = ""
    if checks:
        r = checks.get("V2V3", {})
        rt = f"{r.get('elapsed_s', '?')} s / {r.get('peak_rss_mb', '?')} MB / {checks.get('V1', {}).get('uncompressed_bytes', 0):,} B"
    return (f"| {version or rep['run_name']} | {change} | {rep['composite_score_100']:.2f} | {p['dist_jsd_mean']:.5f} | "
            f"{p['text_jsd_mean']:.5f} | {p['theils_u_20x20_mae']:.5f} ({p['theils_u_20x20_max']:.4f}) | "
            f"{p['graph_dist_mean']:.5f} | {worst} | {th} | {rt} | {decision} |\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("report")
    ap.add_argument("--change", required=True)
    ap.add_argument("--decision", default="keep")
    ap.add_argument("--checks")
    ap.add_argument("--version")
    ap.add_argument("--append", action="store_true")
    a = ap.parse_args()
    rep = json.load(open(a.report))
    ch = json.load(open(a.checks)) if a.checks else None
    line = row(rep, a.change, a.decision, ch, a.version)
    print(line)
    if a.append:
        new = not os.path.exists(CL)
        with open(CL, "a", encoding="utf-8") as f:
            if new:
                f.write("# CHANGELOG - onn_generator (one row per scored iteration)\n\n"
                        "All scores are the team's LOCAL PROXY (`final_round/scorer/score.py`) against the canonical "
                        "CSV-order sample A, not the official grader. Reference points on the same sample A: real ceiling "
                        "(sample B vs A) 99.31, team champion re-scored 99.05.\n\n" + HEADER)
            f.write(line)
