"""Simulation engine for the DUTh op-amp final validation (commit 995c706, layout rev3).

DUT kinds (testbench is identical for all; only the DUT block differs):
  pre      unchanged opamp_for_symbol.sch Xschem netlist (M1/M2/R5 bulks on global node 0)
  pre_eq   Xschem-derived LVS reference (0 -> Vss); electrically identical to 'pre' except bulks follow Vss
  post_rc  Magic R+C extraction of duth_opamp_core
  wrap_rc  Magic R+C extraction of the complete rev3 wrapper tt_um_duth_opamp (stripes, ties, ua routes)
Analog path (only with wrap_rc):
  none     ua pins are the measurement nodes
  A        official tt_asw_3v3 switch (Magic R+C extraction of the ttsky26c layout) per used ua pin
  B        A + remainder of the path at the published limits: series R so the total is 500 ohm, shunt C so the
           total is 5 pF (lumped at the pad side)
All files are simulation-only; nothing in the PDK, the schematic or the layout is modified.
"""
import math, os, re, subprocess, json
from concurrent.futures import ThreadPoolExecutor

H = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("REPO") or os.path.dirname(H)
# SKY130 shuttle PDK root (contains sky130A/). SKY130_PDK_ROOT takes precedence over PDK_ROOT, so that inside
# IIC-OSIC-TOOLS the container PDK_ROOT (used by its ngspice spinit) can stay unchanged.
PDK_ROOT = os.environ.get("SKY130_PDK_ROOT") or os.environ.get("PDK_ROOT", "")
PDKLIB = os.path.join(PDK_ROOT, "sky130A/libs.tech/combined/sky130.lib.spice")   # shuttle (ttsky26d) PDK 0536d02d
RLIB = os.path.join(REPO, "build", "rlib", "res_sensitivity.lib.spice")


def _materialize_rlib():
    """build/rlib/res_sensitivity.lib.spice from the template rlib/res_sensitivity.lib.spice.in (@RLIB@, @PDK_ROOT@)"""
    if not os.path.exists(RLIB):
        os.makedirs(os.path.dirname(RLIB), exist_ok=True)
        s = open(os.path.join(H, "rlib", "res_sensitivity.lib.spice.in")).read()
        open(RLIB, "w").write(s.replace("@RLIB@", os.path.join(H, "rlib")).replace("@PDK_ROOT@", PDK_ROOT))
    return RLIB
RAW_PRE = f"{REPO}/design/xschem/netlists/opamp_for_symbol.spice"
PRE_EQ = f"{REPO}/design/xschem/netlists/duth_opamp_core_lvs.spice"
CORE_RC = f"{REPO}/verification/extracted/duth_opamp_core_pex_rc.spice"
WRAP_RC = f"{REPO}/simulation/models/tt_um_duth_opamp_pex_rc_simshunt.spice"   # wrapper PEX + simulation-only 1 Tohm shunts on the 53 floating logo nodes (see documentation/PORTABILITY_CHANGES.md)
ASW = f"{REPO}/simulation/models/tt_asw_3v3_pex_rc.spice"
WRAP_PWR = os.environ.get("WRAP_PWR", "")  # scratch what-if (not production)
ASW_RON_MAX, ASW_C = 72.0, 0.32e-12      # measured on the extracted switch (tt, 27C)
NETS = ["net1", "net2", "net3", "net4", "net5", "net6", "net7", "net8"]
ENV = dict(os.environ); ENV.pop("PYTHONPATH", None); ENV["OMP_NUM_THREADS"] = "1"   # ngspice is OpenMP-enabled; avoid oversubscription


def _pre_file():
    out = os.path.join(H, "dut_pre.spice")
    if not os.path.exists(out):
        s = open(RAW_PRE).read().replace("**.subckt opamp_for_symbol", ".subckt opamp_for_symbol").replace("**.ends", ".ends")
        open(out, "w").write("* derived from %s ('**' comment markers on .subckt/.ends removed; nothing else)\n" % RAW_PRE + s.replace("\n.end\n", "\n"))
    return out


def _pre_eq_file():
    out = os.path.join(H, "dut_pre_eq.spice")
    if not os.path.exists(out):
        s = open(PRE_EQ).read().replace("\n.end\n", "\n")
        open(out, "w").write("* copy of %s (.end removed)\n" % PRE_EQ + s)
    return out


def _pex_netmap(path, prefix):
    base = lambda n: re.sub(r"\.(t|n)\d+$", "", n)
    devs = []
    for line in open(path):
        t = line.split()
        if t and t[0].startswith("X"):
            i = next(k for k, x in enumerate(t) if x.startswith("sky130_fd_pr__"))
            p = dict(kv.split("=") for kv in t[i + 1:] if "=" in kv)
            devs.append((t[i], [base(n) for n in t[1:i]], {k: v.rstrip("u") for k, v in p.items()}))
    m = {}
    out_name = None
    for mod, n, p in devs:
        if mod.endswith("pfet_01v8") and p.get("w") == "7.43": m["net3"] = n[1]; out_name = n[2] if re.match(r"(?i)(vdd|vdpwr)", n[0]) else n[0]
    for mod, n, p in devs:
        w = p.get("w")
        if mod.endswith("nfet_01v8") and w == "8" and p.get("l") == "0.8" and (n[0] == out_name or n[2] == out_name): m["net4"] = n[1]
        if mod.endswith("pfet_01v8") and w == "11.2": m["net2"] = n[1]
        if mod.endswith("pfet_01v8") and w == "0.5": m["net6"] = n[1]
        if mod.endswith("pfet_01v8") and w == "3.2": m["net7"] = n[1]
    lvt = [n for mod, n, p in devs if mod.endswith("nfet_01v8_lvt")]
    m["net1"] = (set(lvt[0][:3:2]) & set(lvt[1][:3:2])).pop()
    for mod, n, p in devs:
        if mod.endswith("res_high_po"): m["net5"] = [x for x in n[:2] if x != m["net3"]][0]
        if mod.endswith("res_xhigh_po"): m["net8"] = [x for x in n[:2] if not re.match(r"(Vss|VGND)", x)][0]
    return {k: f"{prefix}.{v}".lower() for k, v in m.items()}


_CACHE = {}


def dut_block(kind):
    """returns (include_lines, subckt text defining 'dut VDD VSS INP INN OUT', net map)"""
    if kind in _CACHE:
        return _CACHE[kind]
    if kind == "pre":
        r = ([_pre_file()], ".subckt dut VDD VSS INP INN OUT\nXd VDD OUT INN INP VSS opamp_for_symbol\n.ends dut\n",
             {n: f"xdut.xd.{n}" for n in NETS})
    elif kind == "pre_eq":
        r = ([_pre_eq_file()], ".subckt dut VDD VSS INP INN OUT\nXd VDD OUT INN INP VSS duth_opamp_core\n.ends dut\n",
             {n: f"xdut.xd.{n}" for n in NETS})
    elif kind == "post_rc":
        r = ([CORE_RC], ".subckt dut VDD VSS INP INN OUT\nXd INN INP OUT VSS VDD duth_opamp_core_pexflat\n.ends dut\n",
             _pex_netmap(CORE_RC, "xdut.xd"))
    elif kind in ("wrap_rc", "wrap_pwr"):
        WF = WRAP_RC if kind == "wrap_rc" else WRAP_PWR
        hdr = []
        for l in open(WF):
            if l.startswith(".subckt tt_um_duth_opamp_pexflat"):
                hdr = l.split()[2:]
            elif hdr and l.startswith("+"):
                hdr += l[1:].split()
            elif hdr:
                break
        conn = {"ua[0]": "INP", "ua[1]": "INN", "ua[2]": "OUT", "VDPWR": "VDD", "VGND": "VSS"}
        pins = []
        for p in hdr:
            if p in conn: pins.append(conn[p])
            elif p.startswith(("uo_out", "uio_out", "uio_oe")): pins.append("VSS")   # tied to VGND in layout
            else: pins.append(f"NC_{re.sub(r'[^A-Za-z0-9]', '_', p)}")
        ncs = sorted(set(x for x in pins if x.startswith("NC_")))
        body = ".subckt dut VDD VSS INP INN OUT\nXd " + " ".join(pins) + " tt_um_duth_opamp_pexflat\n"
        body += "".join(f"Rnc_{i} {n} VSS 1e12\n" for i, n in enumerate(ncs)) + ".ends dut\n"
        nm = _pex_netmap(WF, "xdut.xd")
        r = ([WF], body, nm)
    else:
        raise ValueError(kind)
    _CACHE[kind] = r
    return r


def path_block(path, vdd):
    """External path between ua pins (INP/INN/OUT of dut) and the board nodes einp/einn/eout."""
    if path == "none":
        return "Xdut vdd vss einp einn eout dut\n", []
    s = f"VAPW vapw 0 3.3\nVDPS vdps 0 {vdd}\nVCTL vctl 0 {vdd}\nXdut vdd vss uinp uinn uout dut\n"
    for p, e in (("uinp", "einp"), ("uinn", "einn"), ("uout", "eout")):
        mid = e if path == "A" else f"{e}_sw"
        s += f"Xsw_{p} 0 vdps vapw vctl {p} {mid} tt_asw_3v3_flat\n"
        if path == "B":
            s += f"Rpath_{p} {mid} {e} {500 - ASW_RON_MAX}\nCpath_{p} {e} 0 {5e-12 - ASW_C}\n"
    return s, [ASW]


def path_block_general(rt, ct, vdd):
    """extracted switch + extra R/C so that the TOTAL path is rt ohm / ct farad (switch counted once:
    extra R = rt - Ron_max(72 ohm), extra C = ct - C_switch(0.32 pF), lumped at the pad side)"""
    s = f"VAPW vapw 0 3.3\nVDPS vdps 0 {vdd}\nVCTL vctl 0 {vdd}\nXdut vdd vss uinp uinn uout dut\n"
    xr, xc = rt - ASW_RON_MAX, ct - ASW_C
    for p, e in (("uinp", "einp"), ("uinn", "einn"), ("uout", "eout")):
        mid = f"{e}_sw" if xr > 0 else e
        s += f"Xsw_{p} 0 vdps vapw vctl {p} {mid} tt_asw_3v3_flat\n"
        if xr > 0: s += f"Rpath_{p} {mid} {e} {xr}\n"
        if xc > 0: s += f"Cpath_{p} {e} 0 {xc}\n"
    return s, [ASW]


def deck(c, body, ctl):
    lib = _materialize_rlib() if c.get("rlib") else PDKLIB
    incs, dut, _ = dut_block(c["kind"])
    pth, pinc = (path_block_general(c["rt"], c["ct"], c["vdd"]) if c.get("path") == "G"
                 else path_block(c.get("path", "none"), c["vdd"]))
    inc = "".join(f".include {f}\n" for f in incs + pinc)
    return (f"* {c}\n.lib {lib} {c['lib']}\n.option wnflag=1\n.temp {c['temp']}\n{inc}{dut}"
            f"VDD vdd 0 {c['vdd']}\nVSS vss 0 0\n" + pth + body +
            "\n.control\nset num_threads=1\n" + ctl + "\nquit\n.endc\n.end\n")


def run(c, name, text):
    d = os.path.join(H, "runs", c["tag"]); os.makedirs(d, exist_ok=True)
    cir = os.path.join(d, name + ".cir"); open(cir, "w").write(text)
    try:
        r = subprocess.run(["ngspice", "-b", cir], cwd=d, capture_output=True, text=True, timeout=1800, env=ENV)
        out = r.stdout + "\n--- stderr ---\n" + r.stderr
    except subprocess.TimeoutExpired:
        out = "TIMEOUT"
    open(os.path.join(d, name + ".log"), "w").write(out)
    vals = {m.group(1): float(m.group(2)) for m in re.finditer(r"^\s*([a-z_0-9]+)\s*=\s*([-+0-9.eE]+)", out, re.M)}
    errs = [l.strip() for l in out.splitlines() if re.search(r"(^error|\berror:|failed|singular|timestep too small|TIMEOUT)", l, re.I)]
    return vals, errs, d


def readwr(path, ncol=2):
    rows = []
    for l in open(path):
        t = l.split()
        try: rows.append([float(x) for x in t])
        except ValueError: pass
    return rows


# ------------------------------------------------------------------ tests
def t_op(c):
    vcm = c["vdd"] / 2
    _, _, nets = dut_block(c["kind"])
    body = f"eout einn_fb 0 0\nRfb einn_fb einn 1m\nCL eout 0 {c['cl']}\nVIN einp 0 {vcm}\n" if False else \
        f"VFB eout einn 0\nCL eout 0 {c['cl']}\nVIN einp 0 {vcm}\n"
    ctl = ("op\nlet idd = -i(VDD)\nlet pwr = idd*%g\nlet vos = v(eout)-v(einp)\nprint idd pwr vos\n" % c["vdd"] +
           "".join(f"let {k} = v({v})\nprint {k}\n" for k, v in nets.items()))
    v, e, _ = run(c, "op", deck(c, body, ctl))
    return {"idd_A": v.get("idd"), "power_W": v.get("pwr"), "vos_V": v.get("vos"), "node_V": {k: v.get(k) for k in nets}}, e


def t_ac(c):
    vcm = c["vdd"] / 2
    body = f"CL eout 0 {c['cl']}\nLfb eout einn 1e6\nCfb einn 0 10\nVIP einp 0 dc {vcm} ac 1\n"
    ctl = ("ac dec 40 0.1 1e9\nlet g = vdb(eout)\nlet ph = 180/pi*cph(v(eout))\n"
           "meas ac a0db find g at=1\nmeas ac ugf when g=0 fall=1\nmeas ac phugf find ph when g=0 fall=1\n"
           "meas ac f3db when g='a0db-3' fall=1\nmeas ac f180 when ph=-180 fall=1\nmeas ac gm180 find g when ph=-180 fall=1\n"
           "let pm = 180+phugf\nprint a0db ugf pm f3db f180 gm180\nwrdata bode.txt g ph\n")
    v, e, _ = run(c, "ac", deck(c, body, ctl))
    r = {"A0_dB": v.get("a0db"), "UGF_Hz": v.get("ugf"), "PM_deg": v.get("pm"), "f3dB_Hz": v.get("f3db"),
         "GM_dB": (-v["gm180"] if "gm180" in v else None)}
    if r["A0_dB"] is not None and r["f3dB_Hz"]:
        r["GBW_Hz"] = 10 ** (r["A0_dB"] / 20) * r["f3dB_Hz"]
    return r, e


def t_cmrr(c):
    vcm = c["vdd"] / 2
    body = f"CL eout 0 {c['cl']}\nLfb eout einn 1e6\nCfb einn cm 10\nVCMS cm 0 dc 0 ac 1\nVIP einp cm dc {vcm}\n"
    ctl = "ac dec 10 0.1 1e3\nlet g = vdb(eout)\nmeas ac acm find g at=1\nprint acm\n"
    v, e, _ = run(c, "cmrr", deck(c, body, ctl))
    return {"Acm_dB": v.get("acm")}, e


def t_psrr(c, which):
    vcm = c["vdd"] / 2
    src = "VDD" if which == "p" else "VSS"
    body = (f"CL eout 0 {c['cl']}\nLfb eout einn 1e6\nCfb einn 0 10\nVIP einp 0 {vcm}\n"
            f".alter_placeholder\n")
    d = deck(c, body.replace(".alter_placeholder\n", ""), "ac dec 10 0.1 1e3\nlet g = vdb(eout)\nmeas ac asup find g at=1\nprint asup\n")
    d = d.replace(f"{src} {'vdd' if src=='VDD' else 'vss'} 0 {c['vdd'] if src=='VDD' else 0}\n",
                  f"{src} {'vdd' if src=='VDD' else 'vss'} 0 dc {c['vdd'] if src=='VDD' else 0} ac 1\n", 1)
    v, e, _ = run(c, f"psrr{which}", d)
    return {f"Asup{which}_dB": v.get("asup")}, e


def t_noise(c):
    vcm = c["vdd"] / 2
    body = f"CL eout 0 {c['cl']}\nLfb eout einn 1e6\nCfb einn 0 10\nVIP einp 0 dc {vcm} ac 1\n"
    ctl = "noise v(eout) VIP dec 20 1 1e8\nsetplot noise1\nwrdata noise_in.txt inoise_spectrum\nsetplot noise2\nprint inoise_total\n"
    v, e, d = run(c, "noise", deck(c, body, ctl))
    r = {"noise_int_Vrms": v.get("inoise_total")}
    try:
        rows = readwr(os.path.join(d, "noise_in.txt"))
        for f, k in ((1e3, "noise_1k"), (1e5, "noise_100k"), (1e6, "noise_1M")):
            r[k + "_V_rtHz"] = min(rows, key=lambda q: abs(math.log10(q[0] / f)))[1]
    except Exception as ex:
        e = e + [str(ex)]
    return r, e


def t_icmr(c, vos0=0.0):
    """unity follower; DC sweeps start at VCM (normal operating point) and go outward, so the solver follows the
    physical branch (a sweep entered at an extreme can land on an unstable high-current DC solution of the bias loop)"""
    vcm = c["vdd"] / 2
    body = f"VFB eout einn 0\nCL eout 0 {c['cl']}\nVIN einp 0 {vcm}\n"
    ctl = (f"dc VIN {vcm} {c['vdd']} 0.005\nlet err = v(eout)-v(einp)\nwrdata icmr_up.txt err\n"
           f"dc VIN {vcm} 0 -0.005\nlet err = v(eout)-v(einp)\nwrdata icmr_dn.txt err\n")
    v, e, d = run(c, "icmr", deck(c, body, ctl))
    try:
        up = readwr(os.path.join(d, "icmr_up.txt")); dn = readwr(os.path.join(d, "icmr_dn.txt"))
        ref = up[0][1]
        hi = up[0][0]
        for q in up:
            if abs(q[1] - ref) > 0.010: break
            hi = q[0]
        lo = dn[0][0]
        for q in dn:
            if abs(q[1] - ref) > 0.010: break
            lo = q[0]
        return {"ICMR_lo_V": lo, "ICMR_hi_V": hi}, e
    except Exception as ex:
        return {}, e + [str(ex)]


def t_swing(c):
    """open-loop DC transfer at VCM, swept from Vid=0 outward in both directions (physical branch)"""
    vcm = c["vdd"] / 2
    body = f"CL eout 0 {c['cl']}\nVIN einn 0 {vcm}\nVID einp einn 0\n"
    ctl = ("dc VID 0 0.03 0.00002\nlet iddv = -i(VDD)\nwrdata swing_up.txt v(eout) iddv\n"
           "dc VID 0 -0.03 -0.00002\nlet iddv = -i(VDD)\nwrdata swing_dn.txt v(eout) iddv\n")
    v, e, d = run(c, "swing", deck(c, body, ctl))
    try:
        up = readwr(os.path.join(d, "swing_up.txt")); dn = readwr(os.path.join(d, "swing_dn.txt"))
        rows = sorted([(q[0], q[1], q[3]) for q in dn] + [(q[0], q[1], q[3]) for q in up[1:]])
        x = [q[0] for q in rows]; y = [q[1] for q in rows]
        g = [(y[i + 1] - y[i - 1]) / (x[i + 1] - x[i - 1]) for i in range(1, len(x) - 1)]
        gm = max(g); sel = [y[i + 1] for i in range(len(g)) if g[i] >= 0.1 * gm]
        return {"swing_lo_V": min(sel), "swing_hi_V": max(sel), "swing_idd_max_A": max(q[2] for q in rows)}, e
    except Exception as ex:
        return {}, e + [str(ex)]


def t_slew(c):
    """unity follower, 0.5 -> 1.0 V step (inside the worst-case PVT ICMR 0.225..1.04 V with tail headroom), 20-80 % slope"""
    lo, hi = 0.5, 1.0; a, b = 0.6, 0.9
    body = f"VFB eout einn 0\nCL eout 0 {c['cl']}\nVIN einp 0 pulse({lo} {hi} 2u 1n 1n 10u 20u)\n"
    ctl = (f"tran 2n 24u\nmeas tran tr1 when v(eout)={a} rise=1\nmeas tran tr2 when v(eout)={b} rise=1\n"
           f"meas tran tf1 when v(eout)={b} fall=1\nmeas tran tf2 when v(eout)={a} fall=1\n"
           "let srp = 0.3/(tr2-tr1)\nlet srn = 0.3/(tf2-tf1)\nprint srp srn\n")
    v, e, _ = run(c, "slew", deck(c, body, ctl))
    return {"SR_rise_V_us": v["srp"] * 1e-6 if "srp" in v else None, "SR_fall_V_us": v["srn"] * 1e-6 if "srn" in v else None}, e


def t_settle(c):
    vcm = c["vdd"] / 2
    rs = c.get("rs", 0)
    body = (f"VFB eout einn 0\nCL eout 0 {c['cl']}\nVIN src 0 pulse({vcm-0.05} {vcm+0.05} 2u 1n 1n 20u 40u)\n"
            + (f"RS src einp {rs}\n" if rs else "VRS src einp 0\n"))
    ctl = "tran 0.5n 12u\nwrdata settle.txt v(eout)\n"
    v, e, d = run(c, "settle", deck(c, body, ctl))
    try:
        rows = readwr(os.path.join(d, "settle.txt")); x = [q[0] for q in rows]; y = [q[1] for q in rows]
        fin = y[-1]; r = {}
        for tol, k in ((0.01, "settle_1pct_ns"), (0.001, "settle_0p1pct_ns")):
            last = max((xi for xi, yi in zip(x, y) if xi >= 2e-6 and abs(yi - fin) > tol * 0.1), default=None)
            r[k] = (last - 2e-6) * 1e9 if last is not None else None
        r["overshoot_pct"] = 100 * (max(yi for xi, yi in zip(x, y) if xi >= 2e-6) - fin) / 0.1
        return r, e
    except Exception as ex:
        return {}, e + [str(ex)]


def t_startup(c, ramp):
    _, _, nets = dut_block(c["kind"])
    vcm = c["vdd"] / 2
    stop = {"100n": "20u", "10u": "60u", "1m": "1.3m"}[ramp]
    body = f"VFB eout einn 0\nCL eout 0 {c['cl']}\nVIN einp 0 {vcm}\n"
    d = deck(c, body, (f"tran 10n {stop} uic\nlet idd = -i(VDD)\n"
                       f"meas tran idd_end find idd at={stop}\nmeas tran vout_end find v(eout) at={stop}\n"
                       f"meas tran n4_end find v({nets['net4']}) at={stop}\nmeas tran t90 when idd='0.9*idd_end' rise=last\n"
                       "print idd_end vout_end n4_end t90\n"))
    d = d.replace(f"VDD vdd 0 {c['vdd']}\n", f"VDD vdd 0 pwl(0 0 {ramp} {c['vdd']})\n", 1)
    v, e, _ = run(c, f"startup_{ramp}", d)
    return {f"su{ramp}_idd_end_A": v.get("idd_end"), f"su{ramp}_vout_end_V": v.get("vout_end"),
            f"su{ramp}_net4_V": v.get("n4_end"), f"su{ramp}_t90_s": v.get("t90")}, e


def t_clac(c):
    """closed-loop unity-gain AC: peaking and bandwidth (stability indicator)"""
    vcm = c["vdd"] / 2
    rs = c.get("rs", 0)
    body = f"VFB eout einn 0\nCL eout 0 {c['cl']}\nVIN src 0 dc {vcm} ac 1\n" + (f"RS src einp {rs}\n" if rs else "VRS src einp 0\n")
    ctl = ("ac dec 40 1e3 1e9\nlet g = vdb(eout)\nmeas ac pk max g\nmeas ac bw when g=-3 fall=1\nprint pk bw\n")
    v, e, _ = run(c, "clac", deck(c, body, ctl))
    return {"CL_peak_dB": v.get("pk"), "CL_bw_Hz": v.get("bw")}, e


DEVS = {"m1": "nfet_01v8_lvt", "m2": "nfet_01v8_lvt", "m3": "pfet_01v8", "m4": "pfet_01v8", "m5": "nfet_01v8",
        "m6": "nfet_01v8", "m7": "pfet_01v8", "mn1": "nfet_01v8", "mn2": "nfet_01v8", "mp1": "pfet_01v8",
        "mp2": "pfet_01v8", "ms1": "pfet_01v8", "ms2": "nfet_01v8", "ms3": "nfet_01v8"}


def t_devop(c):
    """per-device operating region (schematic DUTs only: device names are unambiguous there)"""
    if c["kind"] not in ("pre", "pre_eq"):
        return {}, []
    vcm = c["vdd"] / 2
    body = f"VFB eout einn 0\nCL eout 0 {c['cl']}\nVIN einp 0 {vcm}\n"
    ctl = "op\n" + "".join(f"print @m.xdut.xd.x{d}.msky130_fd_pr__{m}[{p}]\n" for d, m in DEVS.items() for p in ("id", "vds", "vdsat", "vgs", "vth"))
    v, e, d = run(c, "devop", deck(c, body, ctl))
    out = open(os.path.join(d, "devop.log")).read()
    vals = {}
    for m in re.finditer(r"@m\.xdut\.xd\.x(\w+)\.msky130_fd_pr__\w+\[(\w+)\]\s*=\s*([-+0-9.eE]+)", out):
        vals[(m.group(1), m.group(2))] = float(m.group(3))
    reg = {}
    for dv in DEVS:
        g = lambda p: abs(vals.get((dv, p), float("nan")))
        reg[dv] = {"id_A": g("id"), "vds_V": g("vds"), "vdsat_V": g("vdsat"), "margin_V": g("vds") - g("vdsat"),
                   "sat": g("vds") > g("vdsat"), "subvt": g("vgs") < g("vth")}
    return {"devop": reg}, e


def t_isc(c):
    """output short-circuit current (overdriven open loop, output held by a 0 V / VDD source): checks the 4 mA pin limit"""
    vcm = c["vdd"] / 2
    r = {}; errs = []
    for tag, vin, vout in (("src", vcm + 0.2, 0.0), ("snk", vcm - 0.2, c["vdd"])):
        body = f"VIN einn 0 {vcm}\nVIP einp 0 {vin}\nVOF eout 0 {vout}\n"
        v, e, _ = run(c, f"isc_{tag}", deck(c, body, "op\nlet iout = -i(VOF)\nprint iout\n"))
        r[f"Isc_{tag}_A"] = abs(v["iout"]) if "iout" in v else None
        errs += e
    return r, errs


def t_icmr_tr(c):
    """AUTHORITATIVE ICMR: unity follower, physical slow input ramps (1 V/ms) from VCM to each rail, starting at the
    true operating point; limit = last Vin where |err - err(VCM)| <= 10 mV"""
    vcm = c["vdd"] / 2; out = {}; errs = []
    for d, v1 in (("up", c["vdd"]), ("dn", 0.0)):
        body = f"VFB eout einn 0\nCL eout 0 {c['cl']}\nVIN einp 0 pwl(0 {vcm} 10u {vcm} {10e-6 + abs(v1 - vcm) * 1e-3:.6g} {v1})\n"
        stop = 10e-6 + abs(v1 - vcm) * 1e-3
        v, e, dd = run(c, f"icmrtr_{d}", deck(c, body, f"tran 0.5u {stop:.6g}\nlet err = v(eout)-v(einp)\nwrdata icmrtr_{d}.txt v(einp) err\n"))
        errs += e
        try:
            rows = readwr(os.path.join(dd, f"icmrtr_{d}.txt")); pts = [(q[1], q[3]) for q in rows if q[0] >= 10e-6]
            ref = pts[0][1]; lim = pts[0][0]
            for vin, er in pts:
                if abs(er - ref) > 0.010: break
                lim = vin
            out["ICMRtr_hi_V" if d == "up" else "ICMRtr_lo_V"] = lim
        except Exception as ex:
            errs.append(str(ex))
    return out, errs


def t_swing_tr(c):
    """AUTHORITATIVE output swing: inverting unity-gain stage (Rin = Rf = 100 kohm, +input at VCM, so the op-amp inputs stay at VCM),
    slow input ramps (1 V/ms) from VCM to each rail; swing = output range where |Vout - (2*VCM - Vin)| <= 10 mV"""
    vcm = c["vdd"] / 2; out = {}; errs = []
    for d, v1 in (("a", c["vdd"]), ("b", 0.0)):
        stop = 10e-6 + abs(v1 - vcm) * 1e-3
        body = (f"CL eout 0 {c['cl']}\nVREF einp 0 {vcm}\nRIN src einn 100k\nRF einn eout 100k\n"
                f"VIN src 0 pwl(0 {vcm} 10u {vcm} {stop:.6g} {v1})\n")
        v, e, dd = run(c, f"swingtr_{d}", deck(c, body, f"tran 0.5u {stop:.6g}\nlet err = v(eout)-({2*vcm}-v(src))\nwrdata swingtr_{d}.txt v(eout) err\n"))
        errs += e
        try:
            rows = readwr(os.path.join(dd, f"swingtr_{d}.txt")); pts = [(q[1], q[3]) for q in rows if q[0] >= 10e-6]
            ref = pts[0][1]; lim = pts[0][0]
            for vo, er in pts:
                if abs(er - ref) > 0.010: break
                lim = vo
            out["swingtr_lo_V" if d == "a" else "swingtr_hi_V"] = lim
        except Exception as ex:
            errs.append(str(ex))
    return out, errs

TESTS = {"op": t_op, "ac": t_ac, "cmrr": t_cmrr, "psrrp": lambda c: t_psrr(c, "p"), "psrrn": lambda c: t_psrr(c, "n"),
         "noise": t_noise, "icmr": t_icmr, "swing": t_swing, "slew": t_slew, "settle": t_settle,
         "su_fast": lambda c: t_startup(c, "100n"), "su_slow": lambda c: t_startup(c, "10u"),
         "su_vslow": lambda c: t_startup(c, "1m"), "clac": t_clac, "devop": t_devop, "isc": t_isc, "icmr_tr": t_icmr_tr, "swing_tr": t_swing_tr}
DEFAULT = ["op", "ac", "cmrr", "psrrp", "psrrn", "noise", "icmr", "swing", "slew", "settle", "su_fast", "su_slow", "clac"]


def tagof(c):
    g = f"_R{c['rt']}_C{c['ct']}" if c.get("path") == "G" else ""
    return "_".join(str(c[k]) for k in ("kind", "lib", "temp", "vdd", "cl")) + f"_p{c.get('path','none')}{g}_rs{c.get('rs',0)}"


def characterise_many(conds, tests=DEFAULT, workers=18):
    jobs = []
    for c in conds:
        c.setdefault("tag", tagof(c))
        for t in tests:
            jobs.append((c, t))
    res = {c["tag"]: {"cond": {k: v for k, v in c.items() if k != "tag"}, "errors": {}} for c in conds}

    def one(j):
        c, t = j
        try:
            r, e = TESTS[t](c)
        except Exception as ex:
            r, e = {}, [f"python: {ex}"]
        return c["tag"], t, r, e
    with ThreadPoolExecutor(workers) as ex:
        for tag, t, r, e in ex.map(one, jobs):
            res[tag].update(r)
            if e: res[tag]["errors"][t] = e[:5]
    for tag, r in res.items():
        a0 = r.get("A0_dB")
        if a0 is not None:
            if r.get("Acm_dB") is not None: r["CMRR_dB"] = a0 - r["Acm_dB"]
            if r.get("Asupp_dB") is not None: r["PSRRp_dB"] = a0 - r["Asupp_dB"]
            if r.get("Asupn_dB") is not None: r["PSRRn_dB"] = a0 - r["Asupn_dB"]
    return res
