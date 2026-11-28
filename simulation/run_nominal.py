import json, time, sys
sys.path.insert(0, '.')
import simlib as S
conds = [dict(kind=k, lib="tt", temp=27, vdd=1.8, cl="5p", path=p) for k, p in
         (("pre", "none"), ("pre_eq", "none"), ("post_rc", "none"), ("wrap_rc", "none"), ("wrap_rc", "A"), ("wrap_rc", "B"))]
t = time.time(); r = S.characterise_many(conds, S.DEFAULT + ["devop", "su_vslow"]); print("elapsed %.0fs" % (time.time() - t))
json.dump(r, open("results_nominal.json", "w"), indent=1)
for tag, v in r.items(): print(tag, "ERR" if v["errors"] else "ok", {k: e[:1] for k, e in v["errors"].items()})
