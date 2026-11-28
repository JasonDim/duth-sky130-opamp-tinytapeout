"""Authoritative transient ICMR and output swing for nominal, PVT and resistor sets (merged into the result files)."""
import json, sys, time
sys.path.insert(0, '.')
import simlib as S
for fn in ("results_nominal.json", "results_pvt.json", "results_res.json"):
    r = json.load(open(fn)); conds = []
    for tag, v in r.items():
        c = dict(v["cond"])
        if c["kind"] not in ("pre", "pre_eq", "post_rc"): continue
        c["tag"] = tag + "_tr"; conds.append(c)
    t0 = time.time(); f = S.characterise_many(conds, ["icmr_tr", "swing_tr"])
    for tag, v in r.items():
        n = f.get(tag + "_tr")
        if not n: continue
        for k in ("ICMRtr_lo_V", "ICMRtr_hi_V", "swingtr_lo_V", "swingtr_hi_V"): v[k] = n.get(k)
        if n["errors"]: v.setdefault("errors", {}).update({"tr_" + k: e for k, e in n["errors"].items()})
    json.dump(r, open(fn, "w"), indent=1); print(fn, len(conds), "elapsed %.0fs" % (time.time() - t0))
