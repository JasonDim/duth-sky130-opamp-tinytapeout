"""What-if (scratch, NOT production): wider rails + second via stacks + second stripe pair, vs production rev3 wrapper."""
import json, sys
sys.path.insert(0, '.')
import simlib as S
conds = [dict(kind=k, lib=l, temp=t, vdd=v, cl="5p", path="none") for k in ("wrap_rc", "wrap_pwr")
         for l, t, v in (("tt", 27, 1.8), ("ss", 125, 1.62), ("ff", -40, 1.98))]
r = S.characterise_many(conds, ["op", "ac", "psrrp", "psrrn", "settle"]); json.dump(r, open("results_pwr.json", "w"), indent=1)
print("conditions with errors:", sum(1 for v in r.values() if v["errors"]))
