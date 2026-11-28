"""Supplementary: PDK resistor/capacitor corners (<fet>_<res><cap>, l/h) that the plain MOS corners keep nominal."""
import json, sys, time
sys.path.insert(0, '.')
import simlib as S
T = ["op", "ac", "cmrr", "psrrp", "psrrn", "slew", "settle", "su_fast", "su_slow", "clac"]
conds = [dict(kind=k, lib=f"{f}_{rc}", temp=t, vdd=v, cl="5p", path="none") for k in ("pre", "post_rc")
         for f in ("tt", "ss", "ff", "sf", "fs") for rc in ("ll", "lh", "hl", "hh") for t, v in ((27, 1.8), (-40, 1.98), (125, 1.62))]
for c in conds:
    if c["lib"].startswith("tt_"): c["lib"] = c["lib"][3:]       # PDK names tt+rc corners 'll','lh','hl','hh'
conds = [c for c in conds if c["lib"] != "sf_lh"]   # sf_lh is not provided by the PDK (0536d02d) sky130.lib.spice
t0 = time.time(); r = S.characterise_many(conds, T); print("elapsed %.0fs" % (time.time() - t0))
json.dump(r, open("results_rccorners.json", "w"), indent=1)
print("conditions with errors:", sum(1 for v in r.values() if v["errors"]))
