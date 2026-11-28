#!/usr/bin/env python3
"""Raw-waveform comparison rev3 vs C: for every ngspice wrdata output present (non-empty) in both revisions' run
directories with the same condition tag, report the max |Δ| of every data column and its ratio to the column's range.
Usage: raw_waveform_diff.py <dir> [<dir> ...]   (each dir contains rev3/runs and C/runs)"""
import glob, os, sys, collections
import numpy as np
worst = collections.defaultdict(lambda: (0.0, 0.0, ""))   # test -> (max rel-to-range, max abs, where)
nfiles = collections.Counter(); shape_mismatch = []
for D in sys.argv[1:]:
    for d in glob.glob(os.path.join(D, "rev3/runs/wrap_rc_*")):
        t = os.path.basename(d); c = os.path.join(D, "C/runs", t)
        for f in glob.glob(os.path.join(d, "*.txt")):
            g = os.path.join(c, os.path.basename(f))
            if not (os.path.getsize(f) and os.path.exists(g) and os.path.getsize(g)): continue
            try: A = np.loadtxt(f, ndmin=2); B = np.loadtxt(g, ndmin=2)
            except Exception as e: continue
            name = os.path.basename(f)[:-4]; nfiles[name] += 1
            if A.shape != B.shape: shape_mismatch.append((t, name, A.shape, B.shape)); continue
            for j in range(1, A.shape[1], 2):                 # wrdata: (x, y) column pairs; y columns
                rng = float(np.ptp(A[:, j])) or 1.0; dlt = float(np.max(np.abs(A[:, j] - B[:, j])))
                if dlt / rng > worst[name][0]: worst[name] = (dlt / rng, dlt, f"{t} col{j}")
print("| output | files compared | max abs Δ | max Δ / signal range | worst case |\n|---|---|---|---|---|")
for k in sorted(nfiles):
    r, a, w = worst[k]; print(f"| {k} | {nfiles[k]} | {a:.3e} | {r:.2e} | {w} |")
print("shape mismatches (different time points, e.g. adaptive transient steps):", len(shape_mismatch), shape_mismatch[:6])
