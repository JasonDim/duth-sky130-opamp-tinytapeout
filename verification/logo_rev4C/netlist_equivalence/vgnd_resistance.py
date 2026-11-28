#!/usr/bin/env python3
"""Effective DC resistance from the VGND port to every device terminal on VGND in an extracted R+C netlist.
Used to quantify how the extracted VGND resistor mesh differs between two extractions of identical VGND geometry.
Usage: vgnd_resistance.py a.spice b.spice [net]"""
import sys, re
import numpy as np
NET = sys.argv[3] if len(sys.argv) > 3 else "VGND"
def val(v):
    m = {'k': 1e3, 'm': 1e-3, 'u': 1e-6, 'meg': 1e6}
    for s in ("meg", "k", "m", "u"):
        if v.lower().endswith(s): return float(v[:-len(s)]) * m[s]
    return float(v)
def load(f):
    txt = open(f).read().replace("\n+", " "); R = []; term = {}
    for l in txt.splitlines():
        t = l.split()
        if not t: continue
        if t[0][0] == "R" and all(x == NET or x.startswith(NET + ".") for x in t[1:3]): R.append((t[1], t[2], val(t[3])))
        if t[0][0] == "X" and any(x.startswith("sky130_fd_pr__") for x in t):
            i = next(k for k, x in enumerate(t) if x.startswith("sky130_fd_pr__"))
            key = (t[i], tuple(x for x in t[i+1:] if "=" in x and x.split("=")[0] in ("w", "l", "nf", "m", "mult")))
            base = tuple(re.sub(r"\.(t|n)\d+$", "", x) for x in t[1:i])
            sig = (t[i], base, tuple(sorted(x for x in t[i + 1:] if "=" in x)))   # identity independent of X numbering
            for j, n in enumerate(t[1:i]):
                if n == NET or n.startswith(NET + "."): term.setdefault((sig, j), []).append(n)
    nodes = sorted({a for a, b, r in R} | {b for a, b, r in R}); ix = {n: k for k, n in enumerate(nodes)}
    G = np.zeros((len(nodes), len(nodes)))
    for a, b, r in R:
        g = 1 / max(r, 1e-6); i, j = ix[a], ix[b]; G[i, i] += g; G[j, j] += g; G[i, j] -= g; G[j, i] -= g
    p = ix[NET]; keep = [k for k in range(len(nodes)) if k != p]; Gr = G[np.ix_(keep, keep)]
    Ginv = np.linalg.pinv(Gr); kk = {n: q for q, n in enumerate(nodes[k] for k in keep)}
    res = {}
    for key, ns in term.items():
        res[key] = sorted(0.0 if n == NET else (Ginv[kk[n], kk[n]] if n in kk else float("nan")) for n in ns)
    return res, len(R)
a, na = load(sys.argv[1]); b, nb = load(sys.argv[2])
print(f"{NET} resistors: {na} vs {nb}; device terminals on {NET}: {len(a)} vs {len(b)}")
keys = sorted(set(a) & set(b), key=str); print("unmatched device signatures:", len(set(a) ^ set(b)))
d = [((k[0][0], k[0][1], k[1]), x, y) for k in keys for x, y in zip(a[k], b[k])]
d.sort(key=lambda x: -abs(x[2] - x[1]))
print("largest |dR| (device, terminal index): R_a -> R_b [ohm]")
for k, x, y in d[:12]: print(f"  {k}: {x:.3f} -> {y:.3f}  ({y-x:+.3f})")
print("max |dR| = %.3f ohm, median R = %.3f ohm" % (max(abs(y - x) for _, x, y in d), float(np.median([x for _, x, _ in d]))))
