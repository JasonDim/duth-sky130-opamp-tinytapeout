"""R9/R5 sensitivity (simulation-only library rlib/res_sensitivity.lib.spice, shuttle PDK). ASSUMED ranges +-30 %;
the PDK-modelled corner range is +-14.9 % (R9) / -13.8..+13.3 % (R5), see rlib/calibration.json."""
import json, sys, time
sys.path.insert(0, '.')
import simlib as S
T1 = ["op", "ac", "slew", "settle", "icmr", "swing", "su_fast", "su_slow", "su_vslow", "clac", "devop"]
conds = []
for k in ("pre", "post_rc"):
    for a in (70, 80, 90, 100, 110, 120, 130):
        conds.append(dict(kind=k, lib=f"tt_r9x{a}_r5x100", temp=27, vdd=1.8, cl="5p", path="none", rlib=True))
    for b in (70, 130):
        conds.append(dict(kind=k, lib=f"tt_r9x100_r5x{b}", temp=27, vdd=1.8, cl="5p", path="none", rlib=True))
    for a in (70, 130):
        for b in (70, 130):
            conds.append(dict(kind=k, lib=f"tt_r9x{a}_r5x{b}", temp=27, vdd=1.8, cl="5p", path="none", rlib=True))
# combined adverse: resistor extremes x MOS corners x T/V extremes (post-layout)
T2 = ["op", "ac", "slew", "settle", "su_fast", "su_slow", "su_vslow", "clac"]
adv = [dict(kind="post_rc", lib=f"{f}_r9x{a}_r5x{b}", temp=t, vdd=v, cl="5p", path="none", rlib=True)
       for f in ("ss", "ff", "sf", "fs") for a in (70, 130) for b in (70, 130) for t, v in ((-40, 1.62), (125, 1.62), (-40, 1.98), (125, 1.98))]
t0 = time.time()
r = S.characterise_many(conds, T1); r.update(S.characterise_many(adv, T2))
print("elapsed %.0fs" % (time.time() - t0)); json.dump(r, open("results_res.json", "w"), indent=1)
print("conditions with errors:", sum(1 for v in r.values() if v["errors"]))
