"""Second DC operating point / startup robustness study (task 5). Post-layout core R+C netlist (and schematic for
cross-check). All transients use 'uic' with explicit .ic so the starting state is forced, then released."""
import json, os, sys, time, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simlib as S
from concurrent.futures import ThreadPoolExecutor

CONDS = [("tt", 27, 1.8, False), ("ss", -40, 1.62, False), ("ff", 125, 1.98, False), ("sf", -40, 1.62, False),
         ("fs", 125, 1.98, False), ("ss", 125, 1.62, False), ("ff", -40, 1.98, False),
         ("ss_r9x130_r5x130", -40, 1.62, True), ("ff_r9x70_r5x70", 125, 1.98, True),
         ("ss_r9x70_r5x70", -40, 1.62, True), ("ff_r9x130_r5x130", 125, 1.98, True)]
KINDS = ["post_rc", "pre"]


def mk(kind, lib, t, v, rl, tag):
    return dict(kind=kind, lib=lib, temp=t, vdd=v, cl="5p", path="none", rlib=rl, tag=tag)


def job_normal(a):
    kind, (lib, t, v, rl) = a
    c = mk(kind, lib, t, v, rl, f"dcp_norm_{kind}_{lib}_{t}_{v}")
    _, _, n = S.dut_block(kind)
    r, e, _ = S.run(c, "op", S.deck(c, f"VFB eout einn 0\nCL eout 0 5p\nVIN einp 0 {v/2}\n",
                                    f"op\nlet idd=-i(VDD)\nprint idd v({n['net4']})\n"))
    return (kind, lib, t, v), r.get("idd")


def job_dcsol(a):
    """(a) does a high-current DC equilibrium exist? nodeset into it, in follower and open-loop configurations"""
    kind, (lib, t, v, rl), cfg = a
    c = mk(kind, lib, t, v, rl, f"dcp_dcsol_{kind}_{lib}_{t}_{v}_{cfg}")
    _, _, n = S.dut_block(kind)
    if cfg == "follower":
        body = f"VFB eout einn 0\nCL eout 0 5p\nVIN einp 0 {v/2}\n"
    else:
        body = f"CL eout 0 5p\nVIN einn 0 {v/2}\nVID einp einn -0.03\n"
    body += f".nodeset v({n['net4']})=1.14 v(eout)=0.1\n"
    r, e, _ = S.run(c, "dcsol", S.deck(c, body, f"op\nlet idd=-i(VDD)\nprint idd v({n['net4']}) v(eout)\n"))
    return (kind, lib, t, v, cfg), {"idd": r.get("idd"), "net4": r.get(f"v({n['net4']})".lower()), "errors": e[:2]}


def job_ic(a):
    """(b) transient from a forced initial state"""
    kind, (lib, t, v, rl), (n4, n6, n7, vo) = a
    tag = f"dcp_ic_{kind}_{lib}_{t}_{v}_{n4}_{n6}_{n7}_{vo}"
    c = mk(kind, lib, t, v, rl, tag)
    _, _, n = S.dut_block(kind)
    ic = f".ic v({n['net4']})={n4} v({n['net6']})={n6} v({n['net7']})={n7} v(eout)={vo}\n"
    body = f"VFB eout einn 0\nCL eout 0 5p\nVIN einp 0 {v/2}\n" + ic
    ctl = (f"tran 10n 30u uic\nlet idd=-i(VDD)\nmeas tran i_end find idd at=30u\nmeas tran n4_end find v({n['net4']}) at=30u\n"
           f"meas tran imax max idd\nprint i_end n4_end imax\n")
    r, e, _ = S.run(c, "ic", S.deck(c, body, ctl))
    return (kind, lib, t, v, n4, n6, n7, vo), {"i_end": r.get("i_end"), "n4_end": r.get("n4_end"), "imax": r.get("imax"), "errors": e[:2]}


def job_supply(a):
    """(c)/(d) power cycling, brown-out dips and ramp rates (all nodes start at 0)"""
    kind, (lib, t, v, rl), name, pwl, stop = a
    c = mk(kind, lib, t, v, rl, f"dcp_sup_{kind}_{lib}_{t}_{v}_{name}")
    _, _, n = S.dut_block(kind)
    d = S.deck(c, f"VFB eout einn 0\nCL eout 0 5p\nVIN einp 0 {v/2}\n",
               f"tran {stop/4000:.3g} {stop+1e-6:.4g} uic\nlet idd=-i(VDD)\nmeas tran i_end find idd at={stop:.4g}\n"
               f"meas tran n4_end find v({n['net4']}) at={stop:.4g}\nmeas tran vo_end find v(eout) at={stop:.4g}\nprint i_end n4_end vo_end\n")
    d = d.replace(f"VDD vdd 0 {v}\n", f"VDD vdd 0 pwl({pwl})\n", 1)
    r, e, _ = S.run(c, "sup", d)
    return (kind, lib, t, v, name), {"i_end": r.get("i_end"), "n4_end": r.get("n4_end"), "vo_end": r.get("vo_end"), "errors": e[:2]}


def supply_cases(v):
    cases = []
    for rt, stop in (("1n", 30e-6), ("100n", 30e-6), ("10u", 60e-6), ("1m", 1.3e-3), ("10m", 12e-3)):
        cases.append((f"ramp_{rt}", f"0 0 {rt} {v}", stop))
    # 5 full power cycles: on 20 us, off (0 V) 5 us, 100 ns edges
    p = ["0 0"]; tt = 0.0
    for k in range(5):
        p += [f"{tt+100e-9:.9g} {v}", f"{tt+20e-6:.9g} {v}", f"{tt+20.1e-6:.9g} 0", f"{tt+25e-6:.9g} 0"]; tt += 25e-6
    p += [f"{tt+100e-9:.9g} {v}"]
    cases.append(("cycle5_full", " ".join(p), tt + 30e-6))
    # brown-out dips (2 us) to several levels after a normal start, then recovery
    for lvl in (0.3, 0.6, 0.9, 1.2):
        cases.append((f"dip_{lvl}", f"0 0 100n {v} 20u {v} 20.1u {lvl} 22u {lvl} 22.1u {v}", 52e-6))
    # very fast cycling: 10 us on / 1 us off, 1 ns edges, 5 times
    p = ["0 0"]; tt = 0.0
    for k in range(5):
        p += [f"{tt+1e-9:.9g} {v}", f"{tt+10e-6:.9g} {v}", f"{tt+10.001e-6:.9g} 0", f"{tt+11e-6:.9g} 0"]; tt += 11e-6
    p += [f"{tt+1e-9:.9g} {v}"]
    cases.append(("cycle5_fast", " ".join(p), tt + 30e-6))
    return cases


def rerun_supply():
    out = json.load(open(os.path.join(S.H, "results_dcpoint.json")))
    sup = [(k, c, name, pwl, stop) for k in KINDS for c in CONDS for (name, pwl, stop) in supply_cases(c[2])]
    with ThreadPoolExecutor(18) as ex:
        out["supply"] = {str(k): r for k, r in ex.map(job_supply, sup)}
    json.dump(out, open(os.path.join(S.H, "results_dcpoint.json"), "w"), indent=1)
    norm = {eval(k): v for k, v in out["normal"].items()}
    bad = [k for k, r in out["supply"].items() if r["i_end"] is None or abs(r["i_end"] - norm[eval(k)[:4]]) / norm[eval(k)[:4]] > 0.05]
    print("supply runs:", len(out["supply"]), "not at normal bias at end (or unmeasured):", len(bad))
    for k in bad: print("  ", k, out["supply"][k])


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "supply":
    rerun_supply(); sys.exit(0)

if __name__ == "__main__":
    t0 = time.time(); out = {"normal": {}, "dcsol": {}, "ic": {}, "supply": {}}
    with ThreadPoolExecutor(18) as ex:
        for k, r in ex.map(job_normal, [(k, c) for k in KINDS for c in CONDS]): out["normal"][str(k)] = r
        for k, r in ex.map(job_dcsol, [(k, c, cfg) for k in KINDS for c in CONDS for cfg in ("follower", "openloop")]): out["dcsol"][str(k)] = r
        grid = []
        for c in CONDS:
            v = c[2]
            for n4, n6, n7, vo in itertools.product((0, 0.3, 0.6, 0.9, 1.14, 1.4, v), (0, v), (0, v), (0, v)):
                grid.append(("post_rc", c, (n4, n6, n7, vo)))
        for c in CONDS[:3]:   # schematic cross-check on a subset
            v = c[2]
            for n4, n6, n7, vo in itertools.product((0, 0.6, 1.14, v), (0, v), (0, v), (0, v)):
                grid.append(("pre", c, (n4, n6, n7, vo)))
        for k, r in ex.map(job_ic, grid): out["ic"][str(k)] = r
        sup = [(k, c, name, pwl, stop) for k in KINDS for c in CONDS for (name, pwl, stop) in supply_cases(c[2])]
        for k, r in ex.map(job_supply, sup): out["supply"][str(k)] = r
    json.dump(out, open(os.path.join(S.H, "results_dcpoint.json"), "w"), indent=1)
    print("elapsed %.0fs" % (time.time() - t0))
    # summary
    norm = {eval(k): v for k, v in out["normal"].items()}
    def ok(kind, lib, t, v, i):
        nn = norm.get((kind, lib, t, v)); return i is not None and nn is not None and abs(i - nn) / nn < 0.05
    bad_ic = [k for k, r in out["ic"].items() if not ok(*eval(k)[:4], r["i_end"])]
    bad_sup = [k for k, r in out["supply"].items() if not ok(*eval(k)[:4], r["i_end"])]
    print("IC grid runs:", len(out["ic"]), "not returning to normal bias (|dI|>5%):", len(bad_ic))
    print("supply runs:", len(out["supply"]), "not at normal bias at end:", len(bad_sup))
    for k in bad_ic[:20] + bad_sup[:20]: print("  ", k)
    hc = {k: r for k, r in out["dcsol"].items() if r["idd"] and r["idd"] > 1e-3}
    print("high-current DC equilibria found by nodeset (IDD > 1 mA):", len(hc))
    for k, r in list(hc.items())[:20]: print("  ", k, r)
