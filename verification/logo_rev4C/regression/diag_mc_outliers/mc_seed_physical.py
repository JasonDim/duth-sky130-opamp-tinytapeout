#!/usr/bin/env python3
"""Monte Carlo outlier diagnostic: for given seeds, build exactly the run_family.py 'mc' deck (tt_mm, seed option,
follower, VIN 0.9 V, CL 5 pF) for a revision, then (a) 'op' + print all -> out-of-rail check of the DC solution,
(b) the same circuit after a physical power-up (VDD pwl 0 -> 1.8 V in 10 us, uic, 60 us), vos and IDD at the end.
Usage: mc_seed_physical.py <rev3|C> <seed> [<seed>...]   (run from this directory)"""
import os, re, subprocess, sys
REV = sys.argv[1]; SEEDS = [int(x) for x in sys.argv[2:]]
H = "/foss/designs/opamp_research/layout/rev4_logo/sim/regression_resume_20261128"
P = "/foss/designs/opamp_research"
NET = {"rev3": f"{P}/tt_submission/pex_shuttlepdk/tt_um_duth_opamp_pex_rc.spice",
       "C": f"{P}/layout/rev4_logo/sim/C_logo90_pex_rc_simshunt.spice"}[REV]
sys.path.insert(0, os.path.join(H, REV)); os.chdir(os.path.dirname(os.path.abspath(__file__)))
import simlib as S
S.WRAP_RC = NET
for seed in SEEDS:
    c = dict(kind="wrap_rc", lib="tt_mm", temp=27, vdd=1.8, cl="5p", path="none")
    body = "VFB eout einn 0\nCL eout 0 5p\nVIN einp 0 0.9\n"
    op = S.deck(c, body, "op\nlet vos = v(eout)-v(einp)\nlet idd = -i(VDD)\nprint vos idd\nprint all\n").replace("\n.lib ", f"\n.option seed={seed}\n.lib ", 1)
    tr = S.deck(c, body, "tran 20n 60u uic\nlet vos = v(eout)-v(einp)\nlet idd = -i(VDD)\nmeas tran vos_end find vos at=60u\nmeas tran idd_end find idd at=60u\n").replace("\n.lib ", f"\n.option seed={seed}\n.lib ", 1)
    tr = tr.replace("VDD vdd 0 1.8\n", "VDD vdd 0 pwl(0 0 10u 1.8)\n", 1)
    assert "pwl(0 0 10u 1.8)" in tr, "supply line not found"
    res = {}
    for name, txt in (("op", op), ("ramp", tr)):
        fn = f"{REV}_seed{seed}_{name}.cir"; open(fn, "w").write(txt)
        out = subprocess.run(["ngspice", "-b", fn], capture_output=True, text=True, env=S.ENV, timeout=3000).stdout
        open(fn[:-4] + ".log", "w").write(out)
        g = lambda k: (lambda m: float(m.group(1)) if m else None)(re.search(rf"^{k}\s*=\s*([-+.\deE]+)", out, re.M))
        if name == "op":
            nodes = [float(m.group(2)) for m in re.finditer(r"^(\S+)\s*=\s*([-+0-9.eE]+)\s*$", out, re.M) if "#" not in m.group(1)]
            res.update(op_vos=g("vos"), op_idd=g("idd"), op_min_node=min(nodes), op_max_node=max(nodes), op_nodes_below_m0p1=sum(1 for v in nodes if v < -0.1))
        else:
            res.update(ramp_vos=g("vos_end"), ramp_idd=g("idd_end"))
    print(REV, seed, res, flush=True)
