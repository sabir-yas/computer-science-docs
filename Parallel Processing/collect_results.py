#!/usr/bin/env python3
"""Collect Lab 2 runtimes from Slurm output files and build the tables + charts.

Run in the folder that holds the *_out.<jobID> files:
    python3 collect_results.py [folder]
Needs matplotlib only for the PNG charts (tables print either way).
"""
import glob, os, re, sys

folder = sys.argv[1] if len(sys.argv) > 1 else "."
RUNTIME = re.compile(r"Gaussian Elimination runs in\s+([0-9.]+)\s+seconds")
NAME = re.compile(r"^(?P<job>.+)_out\.(?P<id>\d+)$")

best = {}  # job name -> (jobid, runtime); keeps the most recent job id (a re-run replaces an older one)
for path in glob.glob(os.path.join(folder, "*_out.*")):
    m = NAME.match(os.path.basename(path))
    if not m:
        continue
    with open(path, errors="replace") as f:
        r = RUNTIME.search(f.read())
    if not r:
        print(f"[no runtime yet / failed] {os.path.basename(path)}")
        continue
    job, jid = m["job"], int(m["id"])
    if job not in best or jid > best[job][0]:
        best[job] = (jid, float(r[1]))

def table(title, rows, cols, key, fname, xlabel):
    print(f"\n{title}")
    print("| | " + " | ".join(map(str, cols)) + " |")
    print("|---" * (len(cols) + 1) + "|")
    data = {}
    for row in rows:
        vals = [best.get(key(row, c), (None, None))[1] for c in cols]
        data[row] = vals
        print(f"| {row} | " + " | ".join("" if v is None else f"{v:.2f}" for v in vals) + " |")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("(matplotlib not installed: skipping chart; pip install --user matplotlib)")
        return
    plt.figure(figsize=(7, 4.5))
    for row, vals in data.items():
        pts = [(c, v) for c, v in zip(cols, vals) if v is not None]
        if pts:
            plt.plot(*zip(*pts), marker="o", label=row)
    plt.xlabel(xlabel); plt.ylabel("Runtime (seconds)")
    plt.title(title); plt.xticks(cols); plt.grid(alpha=.3); plt.legend()
    plt.tight_layout(); plt.savefig(fname, dpi=150)
    print(f"saved {fname}")

progs = ["cge-omp1", "cge-omp2", "fge-omp1", "fge-omp2"]
table("Table 1. Runtime (s), n = 6432", progs, [1, 2, 4, 8, 16, 24, 48],
      lambda p, t: f"t1_{p}_{t}", "table1_runtime.png", "Number of threads")

table("Affinity: cge-omp2, n = 6432", ["compact", "scatter"], [2, 4, 8, 16, 24],
      lambda a, t: f"aff_{a}_{t}", "affinity_runtime.png", "Number of threads")
