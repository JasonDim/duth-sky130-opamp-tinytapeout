"""Wrapper-level PEX + TT analog path (A: official tt_asw_3v3 extracted switch; B: A + published 500 ohm / 5 pF bound),
external loads 0.5..20 pF, source-impedance sensitivity, output short-circuit current, PVT stability corners."""
import json, sys, time
sys.path.insert(0, '.')
import simlib as S
T = ["op", "ac", "clac", "slew", "settle", "su_fast", "su_slow", "isc"]
conds = [dict(kind="wrap_rc", lib="tt", temp=27, vdd=1.8, cl=cl, path=p) for p in ("none", "A", "B")
         for cl in ("0.5p", "1p", "2p", "5p", "10p", "20p")]
rs = [dict(kind="wrap_rc", lib="tt", temp=27, vdd=1.8, cl="5p", path=p, rs=r) for p in ("A", "B") for r in (1000, 10000, 100000)]
stab = [dict(kind="wrap_rc", lib=l, temp=t, vdd=v, cl=cl, path="B") for l in ("ss", "ff", "sf", "fs")
        for t in (-40, 125) for v in (1.62, 1.98) for cl in ("0.5p", "5p", "20p")]
t0 = time.time()
r = S.characterise_many(conds, T)
r.update(S.characterise_many(rs, ["clac", "settle"]))
r.update(S.characterise_many(stab, ["ac", "clac", "settle"]))
print("elapsed %.0fs" % (time.time() - t0)); json.dump(r, open("results_load.json", "w"), indent=1)
print("conditions with errors:", sum(1 for v in r.values() if v["errors"]))
