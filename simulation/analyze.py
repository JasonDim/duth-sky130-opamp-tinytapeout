#!/usr/bin/env python3
"""Tables + plots for the final validation. Run: python3 analyze.py  (system python with matplotlib)."""
import json, os, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, "report"); os.makedirs(OUT, exist_ok=True)
C = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]     # validated categorical slots 1-5 (light)
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
plt.rcParams.update({"figure.facecolor": SURF, "axes.facecolor": SURF, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 2,
                     "lines.markersize": 6, "font.size": 9, "legend.frameon": False})


def load(name):
    p = os.path.join(H, name)
    return json.load(open(p)) if os.path.exists(p) else {}


# metric: (key, scale, unit, worst = 'min' | 'max', label)
MET = [("idd_A", 1e6, "µA", "max", "Supply current (max)"), ("idd_A", 1e6, "µA", "min", "Supply current (min)"),
       ("power_W", 1e6, "µW", "max", "Power (max)"), ("vos_V", 1e6, "µV", "absmax", "Systematic offset |max|"),
       ("A0_dB", 1, "dB", "min", "Open-loop gain"), ("UGF_Hz", 1e-6, "MHz", "min", "UGF"), ("GBW_Hz", 1e-6, "MHz", "min", "GBW"),
       ("PM_deg", 1, "°", "min", "Phase margin"), ("GM_dB", 1, "dB", "min", "Gain margin"), ("CMRR_dB", 1, "dB", "min", "CMRR (1 Hz)"),
       ("PSRRp_dB", 1, "dB", "min", "PSRR+ (1 Hz)"), ("PSRRn_dB", 1, "dB", "min", "PSRR− (1 Hz)"),
       ("noise_1k_V_rtHz", 1e9, "nV/√Hz", "max", "Input noise @1 kHz"), ("noise_1M_V_rtHz", 1e9, "nV/√Hz", "max", "Input noise @1 MHz"),
       ("ICMRtr_lo_V", 1, "V", "max", "ICMR lower limit (transient, authoritative)"), ("ICMRtr_hi_V", 1, "V", "min", "ICMR upper limit (transient, authoritative)"),
       ("swingtr_lo_V", 1, "V", "max", "Output swing low (inverting G=-1, 100 kΩ, authoritative)"), ("swingtr_hi_V", 1, "V", "min", "Output swing high (inverting G=-1, 100 kΩ, authoritative)"),
       ("ICMR_lo_V", 1, "V", "max", "ICMR lower (DC sweep — superseded)"), ("ICMR_hi_V", 1, "V", "min", "ICMR upper (DC sweep — superseded)"),
       ("Isc_src_A", 1e3, "mA", "max", "Output short-circuit source current"), ("Isc_snk_A", 1e3, "mA", "min", "Output short-circuit sink current (min)"),
       ("SR_rise_V_us", 1, "V/µs", "min", "Slew rate rise"), ("SR_fall_V_us", 1, "V/µs", "min", "Slew rate fall"),
       ("settle_1pct_ns", 1, "ns", "max", "Settling 1 %"), ("settle_0p1pct_ns", 1, "ns", "max", "Settling 0.1 %"),
       ("overshoot_pct", 1, "%", "max", "Overshoot (100 mV step)"), ("CL_peak_dB", 1, "dB", "max", "Closed-loop peaking"),
       ("su100n_t90_s", 1e9, "ns", "max", "Startup t90 (100 ns ramp)")]


def cond_str(c):
    s = f"{c['lib']}, {c['temp']} °C, {c['vdd']} V"
    if c.get("path", "none") != "none": s += f", path {c['path']}"
    if c.get("cl") not in (None, "5p"): s += f", CL {c['cl']}"
    if c.get("rs"): s += f", Rs {c['rs']}"
    return s


def worst(res, kind, key, mode):
    best = None
    for t, r in res.items():
        if r["cond"]["kind"] != kind or r.get(key) is None: continue
        v = r[key]; sc = abs(v) if mode == "absmax" else v
        if best is None or (sc > best[0] if mode in ("max", "absmax") else sc < best[0]):
            best = (sc, v, r["cond"])
    return best


def nominal(res, kind):
    for t, r in res.items():
        c = r["cond"]
        if c["kind"] == kind and c["lib"] in ("tt", "tt_r9x100_r5x100") and c["temp"] == 27 and c["vdd"] == 1.8: return r
    return {}


def worst_table(res, kinds, title):
    s = f"### {title}\n\n| Metric | " + " | ".join(f"{k} nominal | {k} worst | {k} worst-case condition" for k in kinds) + " |\n"
    s += "|---|" + "---|---|---|" * len(kinds) + "\n"
    for key, sc, u, mode, lab in MET:
        row = f"| {lab} [{u}] |"
        for k in kinds:
            n = nominal(res, k).get(key); w = worst(res, k, key, mode)
            row += (f" {n*sc:.4g} |" if isinstance(n, (int, float)) else " n/a |")
            row += (f" **{w[1]*sc:.4g}** | {cond_str(w[2])} |" if w else " n/a | — |")
        s += row + "\n"
    return s + "\n"


def startup_ok(res):
    bad = []
    for t, r in res.items():
        for k in ("su100n_idd_end_A", "su10u_idd_end_A", "su1m_idd_end_A"):
            v = r.get(k)
            if v is not None and v < 20e-6: bad.append((cond_str(r["cond"]), r["cond"]["kind"], k, v))
    return bad


def errors(res):
    return [(t, r["errors"]) for t, r in res.items() if r.get("errors")]


def devop_issues(res):
    out = []
    for t, r in res.items():
        d = r.get("devop")
        if not d: continue
        for dev, v in d.items():
            if dev in ("ms2", "ms3"): continue       # startup devices: MS2 triode / MS3 off by design
            if not v["sat"]: out.append((cond_str(r["cond"]), r["cond"]["kind"], dev, round(v["margin_V"], 3)))
    return out


# ----------------------------------------------------------------- plots
def fig_res(res):
    cal = json.load(open(os.path.join(H, "rlib", "calibration.json")))
    n9 = cal["tt_r9x100_r5x100"]["r9"]; n5 = cal["tt_r9x100_r5x100"]["r5"]
    mets = [("idd_A", 1e6, "Supply current (µA)"), ("UGF_Hz", 1e-6, "UGF (MHz)"), ("PM_deg", 1, "Phase margin (°)"),
            ("A0_dB", 1, "Open-loop gain (dB)"), ("SR_rise_V_us", 1, "Slew rate rise (V/µs)"), ("power_W", 1e6, "Power (µW)")]
    for which, keyfmt, nomv, xl in (("R9", lambda a: f"tt_r9x{a}_r5x100", n9, "R9 change vs nominal (%)"),
                                     ("R5", lambda a: f"tt_r9x100_r5x{a}", n5, "R5 change vs nominal (%)")):
        steps = (70, 80, 90, 100, 110, 120, 130) if which == "R9" else (70, 100, 130)
        fig, axs = plt.subplots(2, 3, figsize=(11, 6.2), constrained_layout=True)
        for ax, (k, sc, lab) in zip(axs.flat, mets):
            for i, kind in enumerate(("pre", "post_rc")):
                xs, ys = [], []
                for a in steps:
                    lib = keyfmt(a)
                    r = next((v for v in res.values() if v["cond"]["kind"] == kind and v["cond"]["lib"] == lib
                              and v["cond"]["temp"] == 27 and v["cond"]["vdd"] == 1.8), None)
                    if r and r.get(k) is not None:
                        xs.append(100 * (cal[lib]["r9" if which == "R9" else "r5"] / nomv - 1)); ys.append(r[k] * sc)
                ax.plot(xs, ys, marker="o", color=C[i], label={"pre": "pre-layout (schematic)", "post_rc": "post-layout (R+C)"}[kind])
            ax.axvspan(-14.9 if which == "R9" else -13.8, 14.9 if which == "R9" else 13.3, color="#e4e3df", alpha=0.6, lw=0)
            ax.set_title(lab, fontsize=9, loc="left"); ax.set_xlabel(xl)
        axs.flat[0].legend(loc="best")
        fig.suptitle(f"{which} sensitivity (tt, 27 °C, 1.8 V, CL 5 pF) — shaded: PDK-modelled corner range; outside: assumed range", fontsize=10)
        fig.savefig(os.path.join(OUT, f"res_sensitivity_{which}.png"), dpi=180); plt.close(fig)


def fig_load(res):
    cls = ["0.5p", "1p", "2p", "5p", "10p", "20p"]; xv = [0.5, 1, 2, 5, 10, 20]
    labs = {"none": "ua pins direct (no path)", "A": "official tt_asw_3v3 switch (extracted)", "B": "switch + spec bound (500 Ω / 5 pF)"}
    mets = [("PM_deg", 1, "Open-loop phase margin (°)"), ("overshoot_pct", 1, "Follower overshoot, 100 mV step (%)"),
            ("CL_peak_dB", 1, "Follower closed-loop peaking (dB)"), ("settle_1pct_ns", 1, "Follower settling to 1 % (ns)")]
    fig, axs = plt.subplots(2, 2, figsize=(10, 7), constrained_layout=True)
    for ax, (k, sc, lab) in zip(axs.flat, mets):
        for i, p in enumerate(("none", "A", "B")):
            ys = []
            for cl in cls:
                r = next((v for v in res.values() if v["cond"]["kind"] == "wrap_rc" and v["cond"].get("path") == p and v["cond"]["cl"] == cl
                          and v["cond"]["lib"] == "tt" and not v["cond"].get("rs")), None)
                ys.append(r.get(k) * sc if r and r.get(k) is not None else float("nan"))
            ax.plot(xv, ys, marker="o", color=C[i], label=labs[p])
        ax.set_xscale("log"); ax.set_xticks(xv); ax.set_xticklabels([str(x) for x in xv]); ax.set_xlabel("External load CL (pF)")
        ax.set_title(lab, fontsize=9, loc="left")
    axs.flat[0].axhline(45, color=INK2, lw=1, ls="--"); axs.flat[0].text(0.55, 46, "45°", color=INK2, fontsize=8)
    axs.flat[0].legend(loc="lower left")
    fig.suptitle("Wrapper-level R+C extraction with the Tiny Tapeout analog path (tt, 27 °C, 1.8 V)", fontsize=10)
    fig.savefig(os.path.join(OUT, "load_stability.png"), dpi=180); plt.close(fig)


def fig_mc(mc):
    if not mc: return
    fig, ax = plt.subplots(figsize=(8, 4.5), constrained_layout=True)
    labs = {"pre": "pre-layout (schematic)", "pre_eq": "pre-layout, bulks on Vss", "post_rc": "post-layout (R+C)"}
    allv = [x * 1e3 for k in mc for x in mc[k]["vos_samples"]]
    bins = [min(allv) + i * (max(allv) - min(allv)) / 30 for i in range(31)]
    for i, k in enumerate(("pre", "post_rc")):
        if k not in mc: continue
        v = [x * 1e3 for x in mc[k]["vos_samples"]]
        ax.hist(v, bins=bins, histtype="step", lw=2, color=C[i],
                label=f"{labs[k]}: μ = {mc[k]['vos_mean_V']*1e3:.2f} mV, σ = {mc[k]['vos_sigma_V']*1e3:.2f} mV (N = {mc[k]['N']})")
    ax.set_xlabel("Input offset voltage (mV), unity follower, tt_mm, 27 °C, 1.8 V"); ax.set_ylabel("Count")
    ax.legend(loc="upper left"); ax.set_title("Monte Carlo mismatch offset distribution", loc="left", fontsize=10)
    fig.savefig(os.path.join(OUT, "mc_offset.png"), dpi=180); plt.close(fig)


def fig_startup(wave):
    if not wave: return
    fig, axs = plt.subplots(2, 1, figsize=(9, 6.5), constrained_layout=True, sharex=True)
    for i, (lab, d) in enumerate(wave.items()):
        axs[0].plot([t * 1e6 for t in d["t"]], [x * 1e6 for x in d["idd"]], color=C[i % 5], label=lab)
        axs[1].plot([t * 1e6 for t in d["t"]], d["n4"], color=C[i % 5], label=lab)
    axs[0].set_ylabel("Supply current (µA)"); axs[1].set_ylabel("Bias node net4 (V)"); axs[1].set_xlabel("Time (µs)")
    axs[0].legend(loc="lower right", fontsize=8); axs[0].set_title("Startup from an all-zero state (uic), VDD ramp 0 → VDD in 100 ns", loc="left", fontsize=10)
    fig.savefig(os.path.join(OUT, "startup.png"), dpi=180); plt.close(fig)


if __name__ == "__main__":
    nom, pvt, res, load_, rcc, pwr, mc = (load(f) for f in ("results_nominal.json", "results_pvt.json", "results_res.json", "results_load.json",
                                                            "results_rccorners.json", "results_pwr.json", "results_mc.json"))
    md = "# Final validation tables (generated by analyze.py)\n\n"
    if pvt: md += worst_table(pvt, ["pre", "post_rc"], "PVT worst case — MOS corners tt/ss/ff/sf/fs × −40/27/85/125 °C × 1.62/1.8/1.98 V (CL 5 pF)")
    if rcc: md += worst_table(rcc, ["pre", "post_rc"], "Supplementary: PDK resistor/cap corners (<fet>_<res><cap>) at (27 °C, 1.8 V), (−40 °C, 1.98 V), (125 °C, 1.62 V)")
    if res:
        md += worst_table({t: r for t, r in res.items() if r["cond"]["temp"] != 27 or r["cond"]["lib"].startswith("tt")}, ["post_rc"],
                          "Resistor sensitivity incl. combined adverse cases (assumed ±30 % R9/R5 × MOS corners × T/V extremes)")
    for name, rr in (("PVT", pvt), ("resistor", res), ("load", load_), ("rc-corner", rcc), ("what-if power", pwr), ("nominal", nom)):
        if not rr: continue
        e = errors(rr); su = startup_ok(rr); dv = devop_issues(rr)
        md += f"#### {name}: {len(rr)} conditions; conditions with simulator errors: {len(e)}; startup failures (IDD < 20 µA at end): {len(su)}; signal-path devices out of saturation: {len(dv)}\n\n"
        for x in e[:10]: md += f"- error: `{x[0]}`: {json.dumps(x[1])[:300]}\n"
        for x in su[:20]: md += f"- startup FAIL: {x}\n"
        for x in dv[:30]: md += f"- not saturated: {x}\n"
        md += "\n"
    open(os.path.join(OUT, "tables.md"), "w").write(md)
    if res: fig_res(res)
    if load_: fig_load(load_)
    if mc: fig_mc(mc)
    w = load("startup_waves.json")
    if w: fig_startup(w)
    print("wrote", OUT)
