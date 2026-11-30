"""Build the markdown tables for REPORT.md from score.py JSON reports (onn_generator/reports/*.json).
Usage: python onn_generator/tools/make_report_tables.py --final mine_vXX > onn_generator/reports/report_tables.md"""
import argparse
import json
import os

import numpy as np

REP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports")


def load(n):
    p = os.path.join(REP, n + ".json")
    return json.load(open(p)) if os.path.exists(p) else None


def comp(r):
    p = r["pillars"]
    return (f"{r['composite_score_100']:.2f} | {r['composite_distance']:.5f} | {p['dist_jsd_mean']:.5f} | {p['text_jsd_mean']:.5f} | "
            f"{p['theils_u_20x20_mae']:.5f} ({p['theils_u_20x20_max']:.4f}) | {p['graph_dist_mean']:.5f}")


ABL = [("abl_endpoints_indep", "Corridor (h1,hl) structure -> independent endpoint marginals"),
       ("abl_replacement", "Hypergeometric 1-in-10 thinning -> multinomial (with replacement)"),
       ("abl_covered_random", "Stored Covered pair list -> Bernoulli(3.47 %)"),
       ("abl_tz_obic", "hops[1] timezone -> ORDERING_BIC8 timezone"),
       ("abl_ccy_home_only", "Route-imposes-currency (Luce, A=108, E=11.5) -> home currency of hops[1] only"),
       ("abl_no_rounding", "Rounding mixture -> no rounding (raw 2-dp amounts)"),
       ("abl_no_mirror", "Beneficiary mirror-country identity -> bank country"),
       ("abl_o_text_per_row", "Account-fixed ordering body + noise template -> fresh ordering text per payment"),
       ("abl_no_locale_fix", "Data-derived Faker locale mixtures -> country's own locale or en_US"),
       ("abl_anomaly_random", "Anomaly mechanisms (blocks, mules, amounts) -> random labels"),
       ("abl_no_herding", "Self-consistent herding of heavy accounts -> plain Monte Carlo"),
       ("abl_residual_collide", "Residual singleton corridors kept apart from stored corridors -> independent pairing")]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", required=True)
    ap.add_argument("--seeds", nargs="*", default=[])
    a = ap.parse_args()
    F = load(a.final)
    rows = [("Naive baseline (team, their sample A)", "../../final_round/scorer/reports/phase1_naive_baseline"),
            ("My naive v00 (this sample A)", "mine_v00_naive"),
            ("My structured v01 (placeholder text)", "mine_v01"),
            (f"**Mine final ({a.final})**", a.final),
            ("Team champion re-scored (this sample A)", "team_champion_rescored"),
            ("Team champion as reported (their sample A)", "../../final_round/scorer/reports/phase6_final_v3"),
            ("Real ceiling: sample B vs A (this sample A)", "ceiling_check"),
            ("Real ceiling as reported (their samples)", "../../final_round/scorer/reports/real_ceiling")]
    print("| Run | Score | Distance | Dist JSD | Text JSD | Theil's U MAE (max) | Graph |\n|---|---:|---:|---:|---:|---:|---:|")
    for lab, n in rows:
        r = load(n)
        if r:
            print(f"| {lab} | {comp(r)} |")
    print()
    T, C = load("team_champion_rescored"), load("ceiling_check")
    print("| Column (pillar-A JSD) | Mine | Team champion | Ceiling (B vs A) |\n|---|---:|---:|---:|")
    for c, v in F["column_pillar_jsd"].items():
        print(f"| {c} | {v:.5f} | {T['column_pillar_jsd'][c]:.5f} | {C['column_pillar_jsd'][c]:.5f} |")
    print()
    if a.seeds:
        sc = [F["composite_score_100"]] + [load(s)["composite_score_100"] for s in a.seeds]
        print(f"Seed robustness ({a.final} + {', '.join(a.seeds)}): scores {', '.join(f'{x:.3f}' for x in sc)}; "
              f"mean {np.mean(sc):.3f}, range {np.ptp(sc):.3f}\n")
    print("| Ablation (rule switched off / naive alternative) | Score | dScore | dDist | dText | dTheil MAE | dGraph |\n|---|---:|---:|---:|---:|---:|---:|")
    fp = F["pillars"]
    for n, lab in ABL:
        r = load(n)
        if not r:
            continue
        p = r["pillars"]
        print(f"| {lab} | {r['composite_score_100']:.2f} | {r['composite_score_100'] - F['composite_score_100']:+.3f} | "
              f"{p['dist_jsd_mean'] - fp['dist_jsd_mean']:+.5f} | {p['text_jsd_mean'] - fp['text_jsd_mean']:+.5f} | "
              f"{p['theils_u_20x20_mae'] - fp['theils_u_20x20_mae']:+.5f} | {p['graph_dist_mean'] - fp['graph_dist_mean']:+.5f} |")
