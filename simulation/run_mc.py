"""Monte Carlo mismatch: pre-layout (pre, pre_eq) vs post-layout (post_rc), identical settings.
tt_mm (mismatch only; process MC switch off), seeds 1..N via '.option seed', unity follower, VDD 1.8 V, VCM 0.9 V, CL 5 pF, 27 C.
"""
import json, os, re, statistics, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simlib as S

N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
KINDS = sys.argv[2].split(",") if len(sys.argv) > 2 else ["pre", "pre_eq", "post_rc"]
D = os.path.join(S.H, "mc"); os.makedirs(D, exist_ok=True)


def one(job):
    kind, seed = job
    c = dict(kind=kind, lib="tt_mm", temp=27, vdd=1.8, cl="5p", path="none")
    body = f"VFB eout einn 0\nCL eout 0 5p\nVIN einp 0 0.9\n"
    txt = S.deck(c, body, "op\nlet vos = v(eout)-v(einp)\nlet idd = -i(VDD)\nprint vos idd\n")
    txt = txt.replace("\n.lib ", f"\n.option seed={seed}\n.lib ", 1)
    fn = os.path.join(D, f"{kind}_{seed}.cir"); open(fn, "w").write(txt)
    o = subprocess.run(["ngspice", "-b", fn], cwd=D, capture_output=True, text=True, env=S.ENV, timeout=600).stdout
    os.remove(fn)
    g = lambda k: float(re.search(rf"^{k}\s*=\s*([-+.\deE]+)", o, re.M).group(1)) if re.search(rf"^{k}\s*=", o, re.M) else None
    return kind, seed, g("vos"), g("idd")

# NOTE: seeds 1..N are shared across DUTs; for pre vs pre_eq (identical device list) this pairs the samples exactly.
# pre vs post_rc cannot be paired device-by-device (merged m/nf instances vs individual fingers).


jobs = [(k, s) for k in KINDS for s in range(1, N + 1)]
with ThreadPoolExecutor(18) as ex:
    rows = list(ex.map(one, jobs))
res = {}
for k in KINDS:
    v = [r[2] for r in rows if r[0] == k and r[2] is not None]
    i = [r[3] for r in rows if r[0] == k and r[3] is not None]
    res[k] = {"N": len(v), "failed": N - len(v), "vos_mean_V": statistics.mean(v), "vos_sigma_V": statistics.stdev(v),
              "vos_min_V": min(v), "vos_max_V": max(v), "idd_mean_A": statistics.mean(i), "idd_sigma_A": statistics.stdev(i),
              "vos_samples": v, "idd_samples": i}
json.dump(res, open(os.path.join(S.H, f"results_mc_N{N}.json"), "w"), indent=1)
for k, r in res.items():
    print(k, {a: b for a, b in r.items() if not a.endswith("samples")})
