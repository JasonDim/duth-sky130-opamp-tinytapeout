"""PVT: MOS corners tt/ss/ff/sf/fs (resistor/cap nominal, as in those PDK sections) x T {-40,27,85,125} C x VDD {1.62,1.8,1.98} V.
DUTs: pre (unchanged schematic) and post_rc (core R+C extraction). CL = 5 pF. Shuttle PDK 0536d02d."""
import json, sys, time
sys.path.insert(0, '.')
import simlib as S
T = ["op", "ac", "cmrr", "psrrp", "psrrn", "noise", "icmr", "swing", "slew", "settle", "su_fast", "su_slow", "clac", "devop"]
conds = [dict(kind=k, lib=l, temp=t, vdd=v, cl="5p", path="none") for k in ("pre", "post_rc")
         for l in ("tt", "ss", "ff", "sf", "fs") for t in (-40, 27, 85, 125) for v in (1.62, 1.8, 1.98)]
t0 = time.time(); r = S.characterise_many(conds, T); print("elapsed %.0fs" % (time.time() - t0))
json.dump(r, open("results_pvt.json", "w"), indent=1)
print("conditions with errors:", sum(1 for v in r.values() if v["errors"]))
