#!/usr/bin/env python3
"""Logo regression: run one test family of the rev3 simulation framework on the complete-wrapper R+C extraction of
one revision, with conditions identical to the original rev3 scripts (simulation/final_995c706/run_*.py), but with
the DUT 'wrap_rc' (full wrapper incl. stripes, ties, ua routes and - for rev4 - the logo) instead of the core-only
'post_rc', so that rev3 and rev4 are compared at the level where the logo exists.

Usage: run_family.py <rev: rev3|A|B> <family> [workers]
Each revision runs in its own working directory (own simlib copy, own runs/), so tags never collide."""
import importlib.util, itertools, json, os, re, shutil, statistics, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

REV, FAM = sys.argv[1], sys.argv[2]
WORKERS = int(sys.argv[3]) if len(sys.argv) > 3 else 6
P = "/foss/designs/opamp_research"
NET = {"rev3": f"{P}/tt_submission/pex_shuttlepdk/tt_um_duth_opamp_pex_rc.spice",          # production rev3 PEX
       "A": f"{P}/layout/rev4_logo/sim/A_logo100_pex_rc_simshunt.spice",
       "B": f"{P}/layout/rev4_logo/sim/B_logo100_text_pex_rc_simshunt.spice",
       "A_conly": f"{P}/layout/rev4_logo/sim/A_logo100_pex_c_simshunt.spice",
       "rev3_conly": f"{P}/layout/rev4_logo/baseline_rev3/pex_c/tt_um_duth_opamp_pex_c.spice",
       "A_shunt1e15": f"{P}/layout/rev4_logo/sim/A_logo100_pex_rc_simshunt1e15.spice",
       "C": f"{P}/layout/rev4_logo/sim/C_logo90_pex_rc_simshunt.spice",
       "C_shunt1e15": f"{P}/layout/rev4_logo/sim/C_logo90_pex_rc_simshunt1e15.spice",
       "C_conly": f"{P}/layout/rev4_logo/sim/C_logo90_pex_c_simshunt.spice"}[REV]
WD = os.path.join(os.path.dirname(os.path.abspath(__file__)), REV); os.makedirs(WD, exist_ok=True)
if not os.path.exists(os.path.join(WD, "simlib.py")):
    shutil.copy2(f"{P}/simulation/final_995c706/simlib.py", WD)          # copy; H = WD
    t = open(os.path.join(WD, "simlib.py")).read().replace("timeout=1800, env=ENV)", "timeout=7200, env=ENV)   # regression copy: 1800 s -> 7200 s")
    t = t.replace('''    d = deck(c, body, (f"tran 10n {stop} uic\\nlet idd = -i(VDD)\\n"''', '''    d = deck(c, body, (f"save v(eout) v({nets['net4']}) i(VDD)\\n"   # regression copy: save only the measured vectors (memory)
                       f"tran 10n {stop} uic\\nlet idd = -i(VDD)\\n"''')
    open(os.path.join(WD, "simlib.py"), "w").write(t)
    os.symlink(f"{P}/simulation/final_995c706/rlib", os.path.join(WD, "rlib"))
os.chdir(WD); sys.path.insert(0, WD)
import simlib as S
S.WRAP_RC = NET
_cm = S.characterise_many
S.characterise_many = lambda conds, tests=S.DEFAULT, workers=WORKERS: _cm(conds, tests, workers)
K = "wrap_rc"
TR = ["icmr_tr", "swing_tr"]


def dump(name, r):
    json.dump(r, open(os.path.join(WD, f"results_{name}.json"), "w"), indent=1)
    print(REV, name, "conditions:", len(r), "with errors:", sum(1 for v in r.values() if isinstance(v, dict) and v.get("errors")))


t0 = time.time()
if FAM == "nominal":
    conds = [dict(kind=K, lib="tt", temp=27, vdd=1.8, cl="5p", path=p) for p in ("none", "A", "B")]
    dump("nominal", S.characterise_many(conds, S.DEFAULT + ["devop", "su_vslow", "isc"] + TR))
elif FAM == "vslow":      # 1 ms supply-ramp startup (timed out at the original 1800 s run limit in 'nominal')
    conds = [dict(kind=K, lib="tt", temp=27, vdd=1.8, cl="5p", path=p, tag=f"vslow_{p}") for p in ("none", "A", "B")]
    dump("vslow", S.characterise_many(conds, ["su_vslow"]))
elif FAM == "vslow_AB":   # paths A/B of the 1 ms ramp (stopped earlier for memory; now with measured-vectors-only save)
    conds = [dict(kind=K, lib="tt", temp=27, vdd=1.8, cl="5p", path=p, tag=f"vslowAB_{p}") for p in ("A", "B")]
    dump("vslow_AB", S.characterise_many(conds, ["su_vslow"]))
elif FAM == "pvt":
    T = ["op", "ac", "cmrr", "psrrp", "psrrn", "noise", "icmr", "swing", "slew", "settle", "su_fast", "su_slow", "clac", "devop", "isc"] + TR
    conds = [dict(kind=K, lib=l, temp=t, vdd=v, cl="5p", path="none") for l in ("tt", "ss", "ff", "sf", "fs")
             for t in (-40, 27, 85, 125) for v in (1.62, 1.8, 1.98)]
    dump("pvt", S.characterise_many(conds, T))
elif FAM == "rccorners":
    T = ["op", "ac", "cmrr", "psrrp", "psrrn", "slew", "settle", "su_fast", "su_slow", "clac"]
    conds = [dict(kind=K, lib=f"{f}_{rc}", temp=t, vdd=v, cl="5p", path="none") for f in ("tt", "ss", "ff", "sf", "fs")
             for rc in ("ll", "lh", "hl", "hh") for t, v in ((27, 1.8), (-40, 1.98), (125, 1.62))]
    for c in conds:
        if c["lib"].startswith("tt_"): c["lib"] = c["lib"][3:]
    conds = [c for c in conds if c["lib"] != "sf_lh"]
    dump("rccorners", S.characterise_many(conds, T))
elif FAM == "res":
    T1 = ["op", "ac", "slew", "settle", "icmr", "swing", "su_fast", "su_slow", "su_vslow", "clac", "devop"] + TR
    conds = [dict(kind=K, lib=f"tt_r9x{a}_r5x100", temp=27, vdd=1.8, cl="5p", path="none", rlib=True) for a in (70, 80, 90, 100, 110, 120, 130)]
    conds += [dict(kind=K, lib=f"tt_r9x100_r5x{b}", temp=27, vdd=1.8, cl="5p", path="none", rlib=True) for b in (70, 130)]
    conds += [dict(kind=K, lib=f"tt_r9x{a}_r5x{b}", temp=27, vdd=1.8, cl="5p", path="none", rlib=True) for a in (70, 130) for b in (70, 130)]
    T2 = ["op", "ac", "slew", "settle", "su_fast", "su_slow", "su_vslow", "clac"]
    adv = [dict(kind=K, lib=f"{f}_r9x{a}_r5x{b}", temp=t, vdd=v, cl="5p", path="none", rlib=True)
           for f in ("ss", "ff", "sf", "fs") for a in (70, 130) for b in (70, 130) for t, v in ((-40, 1.62), (125, 1.62), (-40, 1.98), (125, 1.98))]
    r = S.characterise_many(conds, T1); r.update(S.characterise_many(adv, T2)); dump("res", r)
elif FAM == "load":
    T = ["op", "ac", "clac", "slew", "settle", "su_fast", "su_slow", "isc"]
    conds = [dict(kind=K, lib="tt", temp=27, vdd=1.8, cl=cl, path=p) for p in ("none", "A", "B") for cl in ("0.5p", "1p", "2p", "5p", "10p", "20p")]
    rs = [dict(kind=K, lib="tt", temp=27, vdd=1.8, cl="5p", path=p, rs=x) for p in ("A", "B") for x in (1000, 10000, 100000)]
    stab = [dict(kind=K, lib=l, temp=t, vdd=v, cl=cl, path="B") for l in ("ss", "ff", "sf", "fs") for t in (-40, 125)
            for v in (1.62, 1.98) for cl in ("0.5p", "5p", "20p")]
    r = S.characterise_many(conds, T); r.update(S.characterise_many(rs, ["clac", "settle"])); r.update(S.characterise_many(stab, ["ac", "clac", "settle"]))
    dump("load", r)
elif FAM == "envelope":
    CLS = ["0.5p", "1p", "2p", "5p", "10p", "20p"]; T = ["ac", "clac", "settle"]; conds = []
    for cl in CLS:
        conds.append(dict(kind=K, lib="tt", temp=27, vdd=1.8, cl=cl, path="none"))
        conds.append(dict(kind=K, lib="tt", temp=27, vdd=1.8, cl=cl, path="A"))
        for rt in (150, 250, 350, 500):
            for ct in (1e-12, 2e-12, 3.5e-12, 5e-12):
                conds.append(dict(kind=K, lib="tt", temp=27, vdd=1.8, cl=cl, path="G", rt=rt, ct=ct))
    pvt = [dict(kind=K, lib=lib, temp=t, vdd=v, cl=cl, path=pa, **({"rt": 500, "ct": 5e-12} if pa == "G" else {}))
           for lib in ("tt", "ss", "ff", "sf", "fs") for t in (-40, 125) for v in (1.62, 1.98) for cl in ("0.5p", "2p", "5p", "10p", "20p") for pa in ("A", "G")]
    r = S.characterise_many(conds, T); r.update(S.characterise_many(pvt, T)); dump("envelope", r)
elif FAM == "mc":
    N = 1000; D = os.path.join(WD, "mc"); os.makedirs(D, exist_ok=True)
    def one(seed):
        c = dict(kind=K, lib="tt_mm", temp=27, vdd=1.8, cl="5p", path="none")
        txt = S.deck(c, "VFB eout einn 0\nCL eout 0 5p\nVIN einp 0 0.9\n", "op\nlet vos = v(eout)-v(einp)\nlet idd = -i(VDD)\nprint vos idd\n")
        txt = txt.replace("\n.lib ", f"\n.option seed={seed}\n.lib ", 1)
        fn = os.path.join(D, f"mc_{seed}.cir"); open(fn, "w").write(txt)
        o = subprocess.run(["ngspice", "-b", fn], cwd=D, capture_output=True, text=True, env=S.ENV, timeout=900).stdout
        os.remove(fn)
        g = lambda k: float(re.search(rf"^{k}\s*=\s*([-+.\deE]+)", o, re.M).group(1)) if re.search(rf"^{k}\s*=", o, re.M) else None
        return seed, g("vos"), g("idd")
    with ThreadPoolExecutor(WORKERS) as ex:
        rows = list(ex.map(one, range(1, N + 1)))
    json.dump({"N": N, "rows": rows}, open(os.path.join(WD, "results_mc_N1000.json"), "w"))
    v = [x[1] for x in rows if x[1] is not None]; print(REV, "mc", len(v), statistics.mean(v), statistics.stdev(v))
elif FAM in ("dcpoint", "dcpoint_supply"):
    spec = importlib.util.spec_from_file_location("dcp", f"{P}/simulation/final_995c706/run_dcpoint.py")
    src = open(f"{P}/simulation/final_995c706/run_dcpoint.py").read().split('if __name__ == "__main__"')[0]
    src = src.replace('KINDS = ["post_rc", "pre"]', 'KINDS = ["wrap_rc"]')
    # memory: save only the vectors the measurements use (results identical; wrapper netlist has thousands of nodes)
    src = src.replace('''ctl = (f"tran 10n 30u uic''', '''ctl = (f"save v(eout) v({n['net4']}) i(VDD)\\ntran 10n 30u uic''')
    src = src.replace('''f"tran {stop/4000:.3g} {stop+1e-6:.4g} uic''', '''f"save v(eout) v({n['net4']}) i(VDD)\\ntran {stop/4000:.3g} {stop+1e-6:.4g} uic''')
    assert src.count("save v(eout)") == 2, "dcpoint save patch did not apply"
    g = {"__file__": os.path.join(WD, "run_dcpoint.py")}; sys.argv = [sys.argv[0]]
    exec(compile(src, "run_dcpoint_wrap", "exec"), g)
    out = {"normal": {}, "dcsol": {}, "ic": {}, "supply": {}}
    C = g["CONDS"]
    with ThreadPoolExecutor(WORKERS) as ex:
        for k, r in ex.map(g["job_normal"], [(K, c) for c in C]): out["normal"][str(k)] = r
        if FAM == "dcpoint":
            for k, r in ex.map(g["job_dcsol"], [(K, c, cfg) for c in C for cfg in ("follower", "openloop")]): out["dcsol"][str(k)] = r
            grid = [(K, c, x) for c in C for x in itertools.product((0, 0.3, 0.6, 0.9, 1.14, 1.4, c[2]), (0, c[2]), (0, c[2]), (0, c[2]))]
            for k, r in ex.map(g["job_ic"], grid): out["ic"][str(k)] = r
        sup = [(K, c, name, pwl, stop) for c in C for (name, pwl, stop) in g["supply_cases"](c[2])]
        for k, r in ex.map(g["job_supply"], sup): out["supply"][str(k)] = r
    json.dump(out, open(os.path.join(WD, f"results_{FAM}.json"), "w"), indent=1)
    norm = {eval(k): v for k, v in out["normal"].items()}
    ok = lambda key, i: i is not None and norm.get(key) and abs(i - norm[key]) / norm[key] < 0.05
    bi = [k for k, r in out["ic"].items() if not ok(eval(k)[:4], r["i_end"])]
    bs = [k for k, r in out["supply"].items() if not ok(eval(k)[:4], r["i_end"])]
    hc = [k for k, r in out["dcsol"].items() if r["idd"] and r["idd"] > 1e-3]
    print(REV, FAM, "ic runs", len(out["ic"]), "bad", len(bi), "| supply runs", len(out["supply"]), "bad", len(bs), "| high-current DC eq.", len(hc))
elif FAM == "waves":
    CASES = [(f"wrapper {p}, {l} {t} °C {v} V", dict(kind=K, lib=l, temp=t, vdd=v, path=p)) for p in ("none", "B")
             for l, t, v in (("tt", 27, 1.8), ("ss", -40, 1.62), ("ff", 125, 1.98))]
    def one(item):
        lab, c = item; c = dict(c); c.setdefault("cl", "5p"); c["tag"] = "waves_" + S.tagof(c)
        _, _, nets = S.dut_block(c["kind"])
        d = S.deck(c, f"VFB eout einn 0\nCL eout 0 5p\nVIN einp 0 {c['vdd']/2}\n",
                   f"tran 5n 20u uic\nlet idd = -i(VDD)\nwrdata wave.txt idd v({nets['net4']}) v(eout)\n")
        d = d.replace(f"VDD vdd 0 {c['vdd']}\n", f"VDD vdd 0 pwl(0 0 100n {c['vdd']})\n", 1)
        _, e, dd = S.run(c, "wave", d); rows = S.readwr(os.path.join(dd, "wave.txt"))
        return lab, {"t": [r[0] for r in rows], "idd": [r[1] for r in rows], "n4": [r[3] for r in rows], "vout": [r[5] for r in rows], "errors": e}
    with ThreadPoolExecutor(WORKERS) as ex:
        out = dict(ex.map(one, CASES))
    json.dump(out, open(os.path.join(WD, "results_waves.json"), "w"))
    for k, v in out.items(): print(REV, k, "IDD(20us)=%.2f uA" % (v["idd"][-1] * 1e6), "errors", len(v["errors"]))
else:
    raise SystemExit("unknown family")
print(REV, FAM, "elapsed %.0fs" % (time.time() - t0))
