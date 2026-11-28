#!/usr/bin/env python3
"""Regression comparison rev3 vs a logo candidate for every family produced by run_family.py.
Per metric: conditions compared, rev3 range, candidate range, max |abs diff|, max |rel diff|, threshold, status.
Thresholds (regression investigation thresholds, not circuit specs):
  linear metrics 1 % rel; *_dB 0.1 dB abs; PM 0.1 deg abs; systematic offset 10 uV abs; voltages (ICMR/swing/nodes)
  max(1 %, 10 mV); settling/t90 max(1 %, 1 ns); overshoot 0.5 %-points abs.
Usage: compare_results.py <candidate: A|B|A_conly...> [<baseline: rev3|rev3_conly>] [families...]"""
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
CAND = sys.argv[1]; BASE = sys.argv[2] if len(sys.argv) > 2 else "rev3"
FAMS = sys.argv[3:] or ["nominal", "pvt", "rccorners", "res", "load", "envelope"]
SKIP = ("_v1",)


def thr(k):
    if k.endswith("_dB"): return ("abs", 0.1, "dB")
    if k == "PM_deg": return ("abs", 0.1, "°")
    if k == "vos_V": return ("abs", 10e-6, "V")
    if k == "overshoot_pct": return ("abs", 0.5, "%-pt")
    if k.endswith("_ns") : return ("absrel", (1.0, 0.01), "ns")
    if k.endswith("_t90_s"): return ("absrel", (1e-9, 0.01), "s")
    if k.endswith("_V") and not k.startswith("noise"): return ("absrel", (0.010, 0.01), "V")
    return ("rel", 0.01, "")


def load(rev, fam):
    p = os.path.join(H, rev, f"results_{fam}.json")
    return json.load(open(p)) if os.path.exists(p) else None


def fmt(x):
    if x is None or (isinstance(x, float) and math.isnan(x)): return "—"
    a = abs(x)
    return f"{x:.4g}" if a == 0 or 1e-3 <= a < 1e4 else f"{x:.3e}"


lines = [f"# Regression {BASE} → {CAND}\n"]
summary = []
for fam in FAMS:
    a, b = load(BASE, fam), load(CAND, fam)
    if a is None or b is None:
        lines.append(f"## {fam}: results missing ({BASE}: {a is not None}, {CAND}: {b is not None})\n"); continue
    tags = sorted(set(a) & set(b))
    err_a = sum(1 for t in tags if a[t].get("errors")); err_b = sum(1 for t in tags if b[t].get("errors"))
    metrics = sorted({k for t in tags for k, v in a[t].items() if isinstance(v, (int, float)) and not isinstance(v, bool) and not k.endswith(SKIP)})
    lines.append(f"## {fam}: {len(tags)} conditions; conditions with simulator errors: {BASE} {err_a}, {CAND} {err_b}\n")
    lines.append(f"| metric | {BASE} min … max | {CAND} min … max | max abs Δ | max rel Δ | threshold | status |")
    lines.append("|---|---|---|---|---|---|---|")
    for k in metrics:
        pr = [(t, a[t].get(k), b[t].get(k)) for t in tags if isinstance(a[t].get(k), (int, float)) and isinstance(b[t].get(k), (int, float))]
        if not pr: continue
        ad = max(abs(y - x) for _, x, y in pr); rd = max((abs(y - x) / abs(x) if x else 0) for _, x, y in pr)
        kind, val, unit = thr(k)
        if kind == "abs": ok = ad <= val; ts = f"{val:g} {unit}"
        elif kind == "rel": ok = rd <= val; ts = f"{100*val:g} %"
        else: ok = all(abs(y - x) <= max(val[0], val[1] * abs(x)) for _, x, y in pr); ts = f"max({val[0]:g} {unit}, {100*val[1]:g} %)"
        xa = [x for _, x, _ in pr]; xb = [y for _, _, y in pr]
        st = "PASS" if ok else "WARNING"
        lines.append(f"| {k} | {fmt(min(xa))} … {fmt(max(xa))} | {fmt(min(xb))} … {fmt(max(xb))} | {fmt(ad)} | {100*rd:.3f} % | {ts} | {st} |")
        if not ok: summary.append((fam, k, ad, rd, ts))
    # device operating regions
    dv = [(t, a[t].get("devop"), b[t].get("devop")) for t in tags if isinstance(a[t].get("devop"), dict) and isinstance(b[t].get("devop"), dict)]
    if dv:
        diff = [(t, d) for t, x, y in dv for d in x if d in y and (x[d].get("sat"), x[d].get("subvt")) != (y[d].get("sat"), y[d].get("subvt"))]
        mm = min(y[d]["margin_V"] for _, x, y in dv for d in y if isinstance(y[d], dict) and y[d].get("sat") and "margin_V" in y[d])
        lines.append(f"\nDevice operating regions (devop) compared in {len(dv)} conditions: region changes {len(diff)}"
                     f"{' — ' + str(diff[:5]) if diff else ''}; minimum saturation margin ({CAND}) {mm*1e3:.1f} mV\n")
    lines.append("")
lines.append("## Metrics above the investigation threshold\n")
lines.append("| family | metric | max abs Δ | max rel Δ | threshold |\n|---|---|---|---|---|")
for fam, k, ad, rd, ts in summary: lines.append(f"| {fam} | {k} | {fmt(ad)} | {100*rd:.3f} % | {ts} |")
if not summary: lines.append("| — | none | | | |")
out = os.path.join(H, f"compare_{BASE}_vs_{CAND}.md"); open(out, "w").write("\n".join(lines) + "\n"); print("wrote", out, "warnings:", len(summary))
