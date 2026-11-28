#!/usr/bin/env python3
"""Envelope, MC statistics, DC-point summary and the recommended operating range. Run with system python3."""
import json, os, math, random, statistics
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from analyze import C, INK, INK2, OUT, load, cond_str

H = os.path.dirname(os.path.abspath(__file__))
CLV = {"0.5p": 0.5, "1p": 1, "2p": 2, "5p": 5, "10p": 10, "20p": 20}


def find(res, **kw):
    for t, r in res.items():
        c = r["cond"]
        if all(c.get(k) == v for k, v in kw.items()): return r
    return None


# ------------------------------------------------------------------ envelope
def envelope(env):
    md = "## Operating envelope through the Tiny Tapeout analog path (post-layout core R+C, tt, 27 °C, 1.8 V)\n\n"
    md += ("Path cases: **core-only** = ua pins driven/loaded directly; **switch** = official tt_asw_3v3 (Magic R+C extraction, "
           "Ron 36–72 Ω, 0.32 pF); **full path Rt/Ct** = switch + extra series R and shunt C so that the *totals* are Rt/Ct "
           "(switch Ron_max and C counted once). CL = external load at the board side of the path.\n\n")
    cases = [("core-only", dict(path="none")), ("switch only", dict(path="A"))] + \
            [(f"Rt={rt} Ω, Ct={ct*1e12:g} pF", dict(path="G", rt=rt, ct=ct)) for rt in (150, 250, 350, 500) for ct in (1e-12, 2e-12, 3.5e-12, 5e-12)]
    for key, lab, sc, unit in (("PM_deg", "Phase margin", 1, "°"), ("GM_dB", "Gain margin", 1, "dB"), ("overshoot_pct", "Overshoot (100 mV step)", 1, "%"),
                               ("CL_peak_dB", "Closed-loop peaking", 1, "dB"), ("settle_1pct_ns", "Settling to 1 %", 1, "ns")):
        md += f"### {lab} [{unit}]\n\n| path \\ CL (pF) | " + " | ".join(str(v) for v in CLV.values()) + " |\n|---|" + "---|" * len(CLV) + "\n"
        for name, kw in cases:
            row = f"| {name} |"
            for cl in CLV:
                r = find(env, kind="post_rc", lib="tt", temp=27, vdd=1.8, cl=cl, **kw)
                v = r.get(key) if r else None
                row += f" {v*sc:.3g} |" if isinstance(v, (int, float)) else " n/a |"
            md += row + "\n"
        md += "\n"
    # PVT worst per path case
    md += "### PVT worst case (MOS corners × −40/125 °C × 1.62/1.98 V; plus tt) — post-layout core\n\n| path | CL (pF) | min PM [°] (cond.) | min GM [dB] | max overshoot [%] | max peaking [dB] | max settling 1 % [ns] |\n|---|---|---|---|---|---|---|\n"
    for name, kw in (("switch only", dict(path="A")), ("full path 500 Ω / 5 pF", dict(path="G", rt=500, ct=5e-12))):
        for cl in ("0.5p", "2p", "5p", "10p", "20p"):
            rs = [r for r in env.values() if r["cond"]["kind"] == "post_rc" and r["cond"]["cl"] == cl and r["cond"]["temp"] in (-40, 125)
                  and all(r["cond"].get(k) == v for k, v in kw.items())]
            if not rs: continue
            pm = min((r for r in rs if r.get("PM_deg") is not None), key=lambda r: r["PM_deg"], default=None)
            g = lambda k, f: f([r[k] for r in rs if r.get(k) is not None]) if any(r.get(k) is not None for r in rs) else float("nan")
            md += (f"| {name} | {CLV[cl]} | {pm['PM_deg']:.1f} ({cond_str(pm['cond'])}) | {g('GM_dB', min):.1f} | {g('overshoot_pct', max):.1f} | "
                   f"{g('CL_peak_dB', max):.2f} | {g('settle_1pct_ns', max):.0f} |\n")
    md += "\n### Cross-check: full wrapper extraction (wrap_rc) vs core + path model\n\n| CL | Rt/Ct | PM core+path | PM wrapper+path | overshoot core+path | overshoot wrapper+path |\n|---|---|---|---|---|---|\n"
    for cl in ("1p", "5p", "20p"):
        for rt, ct in ((250, 2e-12), (500, 5e-12)):
            a = find(env, kind="post_rc", lib="tt", temp=27, vdd=1.8, cl=cl, path="G", rt=rt, ct=ct)
            b = find(env, kind="wrap_rc", lib="tt", temp=27, vdd=1.8, cl=cl, path="G", rt=rt, ct=ct)
            if a and b:
                md += f"| {CLV[cl]} pF | {rt} Ω / {ct*1e12:g} pF | {a.get('PM_deg', float('nan')):.1f} | {b.get('PM_deg', float('nan')):.1f} | {a.get('overshoot_pct', float('nan')):.1f} | {b.get('overshoot_pct', float('nan')):.1f} |\n"
    # plots
    fig, axs = plt.subplots(2, 3, figsize=(13, 7.5), constrained_layout=True)
    show = [("core-only", dict(path="none")), ("switch only (extracted)", dict(path="A")), ("full path 250 Ω / 2 pF", dict(path="G", rt=250, ct=2e-12)),
            ("full path 500 Ω / 5 pF (spec bound)", dict(path="G", rt=500, ct=5e-12))]
    for ax, (key, lab) in zip(axs.flat, (("PM_deg", "Phase margin (°)"), ("GM_dB", "Gain margin (dB)"), ("overshoot_pct", "Overshoot, 100 mV step (%)"),
                                          ("CL_peak_dB", "Closed-loop peaking (dB)"), ("settle_1pct_ns", "Settling to 1 % (ns)"), ("CL_bw_Hz", "Closed-loop −3 dB BW (MHz)"))):
        for i, (name, kw) in enumerate(show):
            ys = []
            for cl in CLV:
                r = find(env, kind="post_rc", lib="tt", temp=27, vdd=1.8, cl=cl, **kw)
                v = r.get(key) if r else None
                ys.append((v / 1e6 if key == "CL_bw_Hz" else v) if isinstance(v, (int, float)) else float("nan"))
            ax.plot(list(CLV.values()), ys, marker="o", color=C[i], label=name)
        ax.set_xscale("log"); ax.set_xticks(list(CLV.values())); ax.set_xticklabels([str(v) for v in CLV.values()])
        ax.set_xlabel("External load CL (pF)"); ax.set_title(lab, loc="left", fontsize=9)
    axs[0, 0].axhline(45, color=INK2, lw=1, ls="--"); axs[0, 0].legend(loc="lower left", fontsize=8)
    fig.suptitle("Unity-gain follower through the TT analog path — post-layout core R+C, tt, 27 °C, 1.8 V", fontsize=10)
    fig.savefig(os.path.join(OUT, "envelope_vs_load.png"), dpi=180); plt.close(fig)
    # PM map Rt x Ct per CL (sequential single hue)
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.2), constrained_layout=True)
    import matplotlib.colors as mc
    cmap = mc.LinearSegmentedColormap.from_list("blue", ["#cde2fb", "#86b6ef", "#3987e5", "#1c5cab", "#0d366b"])
    for ax, cl in zip(axs, ("1p", "5p", "20p")):
        rts, cts = (150, 250, 350, 500), (1e-12, 2e-12, 3.5e-12, 5e-12)
        M = [[(find(env, kind="post_rc", lib="tt", temp=27, vdd=1.8, cl=cl, path="G", rt=rt, ct=ct) or {}).get("PM_deg", float("nan")) for rt in rts] for ct in cts]
        im = ax.imshow(M, cmap=cmap, origin="lower", aspect="auto", vmin=20, vmax=65)
        for j, ct in enumerate(cts):
            for i, rt in enumerate(rts):
                v = M[j][i]; ax.text(i, j, f"{v:.0f}°", ha="center", va="center", color="white" if v < 45 else INK, fontsize=9)
        ax.set_xticks(range(4)); ax.set_xticklabels([str(x) for x in rts]); ax.set_yticks(range(4)); ax.set_yticklabels([f"{c*1e12:g}" for c in cts])
        ax.set_xlabel("Total path R (Ω)"); ax.set_ylabel("Total path C (pF)"); ax.set_title(f"Phase margin, CL = {CLV[cl]} pF", loc="left", fontsize=9); ax.grid(False)
    fig.colorbar(im, ax=axs, label="Phase margin (°)", shrink=0.9)
    fig.savefig(os.path.join(OUT, "envelope_pm_map.png"), dpi=180); plt.close(fig)
    return md


# ------------------------------------------------------------------ Monte Carlo statistics
def chi2_ppf(p, k):
    """Wilson-Hilferty approximation (k large)"""
    from statistics import NormalDist
    z = NormalDist().inv_cdf(p)
    return k * (1 - 2 / (9 * k) + z * math.sqrt(2 / (9 * k))) ** 3


def pct(xs, p):
    s = sorted(xs); i = (len(s) - 1) * p; lo = int(math.floor(i)); hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (i - lo)


def boot(xs, f, n=2000, seed=1):
    rnd = random.Random(seed); vals = sorted(f([rnd.choice(xs) for _ in xs]) for _ in range(n))
    return vals[int(0.025 * n)], vals[int(0.975 * n)]


def mcstats(mc):
    from statistics import NormalDist
    md = "## Monte Carlo mismatch (tt_mm, seeds 1..N via `.option seed`, unity follower, 1.8 V, VCM 0.9 V, CL 5 pF, 27 °C)\n\n"
    md += "| DUT | N | mean Vos [mV] (95 % CI) | σ [mV] (95 % CI) | P0.13 / P2.5 / P50 / P97.5 / P99.87 [mV] | min / max [mV] | IDD mean ± σ [µA] |\n|---|---|---|---|---|---|---|\n"
    for k, r in mc.items():
        v = [x * 1e3 for x in r["vos_samples"]]; n = len(v); m = statistics.mean(v); s = statistics.stdev(v)
        t = NormalDist().inv_cdf(0.975); cim = (m - t * s / math.sqrt(n), m + t * s / math.sqrt(n))
        cis = (s * math.sqrt((n - 1) / chi2_ppf(0.975, n - 1)), s * math.sqrt((n - 1) / chi2_ppf(0.025, n - 1)))
        ps = [pct(v, p) for p in (0.00135, 0.025, 0.5, 0.975, 0.99865)]
        idd = [x * 1e6 for x in r["idd_samples"]]
        md += (f"| {k} | {n} | {m:.3f} ({cim[0]:.3f} … {cim[1]:.3f}) | {s:.3f} ({cis[0]:.3f} … {cis[1]:.3f}) | "
               + " / ".join(f"{x:.2f}" for x in ps) + f" | {min(v):.2f} / {max(v):.2f} | {statistics.mean(idd):.1f} ± {statistics.stdev(idd):.1f} |\n")
    md += "\nPercentile 95 % CIs (bootstrap, 2000 resamples):\n\n| DUT | P2.5 CI [mV] | P97.5 CI [mV] |\n|---|---|---|\n"
    for k, r in mc.items():
        v = [x * 1e3 for x in r["vos_samples"]]
        a = boot(v, lambda s: pct(s, 0.025)); b = boot(v, lambda s: pct(s, 0.975))
        md += f"| {k} | {a[0]:.2f} … {a[1]:.2f} | {b[0]:.2f} … {b[1]:.2f} |\n"
    if "pre" in mc and "pre_eq" in mc:
        d = [abs(a - b) for a, b in zip(mc["pre"]["vos_samples"], mc["pre_eq"]["vos_samples"])]
        md += f"\nPaired check pre vs pre_eq (same seeds, identical device list): max |ΔVos| = {max(d)*1e6:.3f} µV over {len(d)} pairs.\n"
    if "pre" in mc and "post_rc" in mc:
        a = mc["pre"]; b = mc["post_rc"]; n1, n2 = len(a["vos_samples"]), len(b["vos_samples"])
        F = (a["vos_sigma_V"] / b["vos_sigma_V"]) ** 2
        # F-test via normal approximation of ln F
        z = math.log(F) / math.sqrt(2 / (n1 - 1) + 2 / (n2 - 1)); p = 2 * (1 - NormalDist().cdf(abs(z)))
        md += f"Variance ratio pre/post σ² = {F:.3f}, z = {z:.2f}, two-sided p ≈ {p:.3g} (independent samples; device-level pairing between the schematic and the extracted netlist is not possible).\n"
    fig, ax = plt.subplots(figsize=(8.5, 4.6), constrained_layout=True)
    allv = [x * 1e3 for k in ("pre", "post_rc") if k in mc for x in mc[k]["vos_samples"]]
    bins = [min(allv) + i * (max(allv) - min(allv)) / 40 for i in range(41)]
    lab = {"pre": "pre-layout (schematic)", "post_rc": "post-layout (R+C)"}
    for i, k in enumerate(("pre", "post_rc")):
        if k not in mc: continue
        v = [x * 1e3 for x in mc[k]["vos_samples"]]
        ax.hist(v, bins=bins, histtype="step", lw=2, color=C[i], label=f"{lab[k]}: σ = {statistics.stdev(v):.2f} mV, N = {len(v)}")
    ax.set_xlabel("Input offset (mV)"); ax.set_ylabel("Count"); ax.legend(loc="upper left")
    ax.set_title("Monte Carlo mismatch offset (tt_mm, 27 °C, 1.8 V)", loc="left", fontsize=10)
    fig.savefig(os.path.join(OUT, "mc_offset_N1000.png"), dpi=180); plt.close(fig)
    return md


# ------------------------------------------------------------------ DC point summary
def dcpoint(d):
    if not d: return ""
    norm = {eval(k): v for k, v in d["normal"].items()}
    def ok(key, i):
        nn = norm.get(tuple(key[:4])); return i is not None and nn is not None and abs(i - nn) / nn < 0.05
    md = "## Second DC operating point / startup robustness\n\n"
    hc = [(k, r) for k, r in d["dcsol"].items() if r["idd"] and r["idd"] > 1e-3]
    md += f"- DC solutions forced by `.nodeset v(net4)=1.14 V, v(out)=0.1 V`: {len(d['dcsol'])} runs; high-current (> 1 mA) DC solutions found: **{len(hc)}**.\n"
    for k, r in hc[:12]: md += f"  - {k}: IDD = {r['idd']*1e3:.2f} mA\n"
    bad_ic = [k for k, r in d["ic"].items() if not ok(eval(k), r["i_end"])]
    imax = max((r["imax"] for r in d["ic"].values() if r.get("imax")), default=None)
    md += (f"- Transients from forced initial states (net4 ∈ {{0, 0.3, 0.6, 0.9, 1.14, 1.4, VDD}} × net6, net7, out ∈ {{0, VDD}}; 11 PVT/resistor conditions; "
           f"schematic cross-check subset): **{len(d['ic'])} runs, {len(bad_ic)} not back at the normal bias (±5 % IDD) after 30 µs**. "
           f"Peak transient IDD over all runs: {imax*1e3:.2f} mA.\n" if imax else "")
    for k in bad_ic[:20]: md += f"  - NOT RECOVERED: {k} -> {d['ic'][k]}\n"
    bad_s = [k for k, r in d["supply"].items() if not ok(eval(k), r["i_end"])]
    md += (f"- Supply tests (ramps 1 ns…10 ms, 5 full power cycles, 5 fast 1 ns-edge cycles, brown-out dips to 0.3/0.6/0.9/1.2 V): "
           f"**{len(d['supply'])} runs, {len(bad_s)} not at the normal bias at the end**.\n")
    for k in bad_s[:20]: md += f"  - NOT RECOVERED: {k} -> {d['supply'][k]}\n"
    return md + "\n"


if __name__ == "__main__":
    env = load("results_envelope.json"); mc = load("results_mc_N1000.json"); d = load("results_dcpoint.json")
    md = "# Envelope, Monte Carlo and DC-point results (generated by analyze2.py)\n\n"
    if env: md += envelope(env)
    if mc: md += mcstats(mc)
    if d: md += dcpoint(d)
    open(os.path.join(OUT, "tables2.md"), "w").write(md); print("wrote tables2.md")
