"""Run generator variants (ablations / other seeds) in parallel scratch copies and score each with
final_round/scorer/score.py (unchanged). Usage:
  python onn_generator/tools/run_variants.py --scratch <dir> --jobs 3 name1=ABL1,ABL2 name2=seed:123 ...
A spec is a comma list of ablation switches (MYGEN_ABLATE) and/or seed:<int> (MYGEN_SEED).
Reports go to onn_generator/reports/<name>.json/.md; generated CSVs are deleted after scoring."""
import argparse
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
MY = os.path.dirname(HERE)
ROOT = os.path.dirname(MY)


def run(name, spec, scratch, ref):
    d = os.path.join(scratch, name)
    if os.path.exists(d):
        shutil.rmtree(d)
    shutil.copytree(os.path.join(MY, "submission"), d, ignore=shutil.ignore_patterns("output.csv", "__pycache__"))
    env = dict(os.environ)
    abl = [x for x in spec.split(",") if x and not x.startswith("seed:")]
    seeds = [x.split(":")[1] for x in spec.split(",") if x.startswith("seed:")]
    env["MYGEN_ABLATE"] = ",".join(abl)
    if seeds:
        env["MYGEN_SEED"] = seeds[0]
    env["PYTHONIOENCODING"] = "utf-8"
    t0 = time.time()
    code = "import sys; sys.path.insert(0, %r); import main; main.__main__()" % d
    p = subprocess.run([sys.executable, "-c", code], cwd=d, env=env, capture_output=True, text=True)
    gen_s = time.time() - t0
    if p.returncode != 0:
        return name, f"GEN FAIL: {p.stderr[-2000:]}"
    out = os.path.join(d, "output.csv")
    args = [sys.executable, os.path.join(ROOT, "final_round", "scorer", "score.py"), "--target", out, "--name", name,
            "--out-dir", os.path.join(MY, "reports")]
    if ref:
        args += ["--ref", ref]
    s = subprocess.run(args, capture_output=True, text=True)
    shutil.rmtree(d, ignore_errors=True)
    tail = "\n".join(s.stdout.strip().splitlines()[-7:])
    return name, f"gen {gen_s:.0f}s\n{tail}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--ref", default=None)
    ap.add_argument("specs", nargs="+")
    a = ap.parse_args()
    os.makedirs(a.scratch, exist_ok=True)
    items = [s.split("=", 1) if "=" in s else (s, "") for s in a.specs]
    with ThreadPoolExecutor(a.jobs) as ex:
        for name, msg in ex.map(lambda it: run(it[0], it[1], a.scratch, a.ref), items):
            print(f"=== {name}\n{msg}", flush=True)
