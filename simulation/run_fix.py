"""Re-run icmr / swing / slew with the corrected definitions (outward DC sweeps from the operating point;
slew step inside the worst-case ICMR) for the PVT and nominal sets; superseded values kept as <key>_v1."""
import json, sys, time
sys.path.insert(0, '.')
import simlib as S
KEYS = ["ICMR_lo_V", "ICMR_hi_V", "swing_lo_V", "swing_hi_V", "SR_rise_V_us", "SR_fall_V_us", "Isc_src_A", "Isc_snk_A"]
TESTS = {"results_pvt.json": ["icmr", "swing", "slew", "isc"], "results_nominal.json": ["icmr", "swing", "slew", "isc"],
         "results_res.json": ["icmr", "swing", "slew"], "results_load.json": ["slew"], "results_rccorners.json": ["slew"]}
for fn in TESTS:
    r = json.load(open(fn))
    conds = []
    for tag, v in r.items():
        c = dict(v["cond"]); c["tag"] = tag + "_fix"; conds.append(c)
    t0 = time.time(); f = S.characterise_many(conds, TESTS[fn])
    for tag, v in r.items():
        n = f[tag + "_fix"]
        for k in KEYS:
            if k in n:
                v[k + "_v1"] = v.get(k); v[k] = n.get(k)
        v["swing_idd_max_A"] = n.get("swing_idd_max_A")
        if n["errors"]: v.setdefault("errors", {}).update({"fix_" + k: e for k, e in n["errors"].items()})
    json.dump(r, open(fn, "w"), indent=1); print(fn, "elapsed %.0fs" % (time.time() - t0))
