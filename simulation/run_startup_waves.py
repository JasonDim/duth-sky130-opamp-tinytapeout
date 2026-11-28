"""Startup waveforms (uic, all nodes 0, VDD 0->VDD in 100 ns) for nominal and extreme conditions."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simlib as S
from concurrent.futures import ThreadPoolExecutor

CASES = [("pre, tt 27 °C 1.8 V", dict(kind="pre", lib="tt", temp=27, vdd=1.8)),
         ("post R+C, tt 27 °C 1.8 V", dict(kind="post_rc", lib="tt", temp=27, vdd=1.8)),
         ("post R+C, ss −40 °C 1.62 V", dict(kind="post_rc", lib="ss", temp=-40, vdd=1.62)),
         ("post R+C, ff 125 °C 1.98 V", dict(kind="post_rc", lib="ff", temp=125, vdd=1.98)),
         ("post R+C, ss −40 °C 1.62 V, R9 +29 %", dict(kind="post_rc", lib="ss_r9x130_r5x100", temp=-40, vdd=1.62, rlib=True)),
         ("wrapper + path B, tt 27 °C 1.8 V", dict(kind="wrap_rc", lib="tt", temp=27, vdd=1.8, path="B"))]


def one(item):
    lab, c = item
    c = dict(c); c.setdefault("cl", "5p"); c.setdefault("path", "none"); c["tag"] = "waves_" + S.tagof(c)
    _, _, nets = S.dut_block(c["kind"])
    vcm = c["vdd"] / 2
    d = S.deck(c, f"VFB eout einn 0\nCL eout 0 5p\nVIN einp 0 {vcm}\n",
               f"tran 5n 20u uic\nlet idd = -i(VDD)\nwrdata wave.txt idd v({nets['net4']}) v(eout)\n")
    d = d.replace(f"VDD vdd 0 {c['vdd']}\n", f"VDD vdd 0 pwl(0 0 100n {c['vdd']})\n", 1)
    _, e, dd = S.run(c, "wave", d)
    rows = S.readwr(os.path.join(dd, "wave.txt"))
    # wrdata with 3 vectors: t idd t n4 t vout
    return lab, {"t": [r[0] for r in rows], "idd": [r[1] for r in rows], "n4": [r[3] for r in rows], "vout": [r[5] for r in rows], "errors": e}


with ThreadPoolExecutor(6) as ex:
    out = dict(ex.map(one, CASES))
json.dump(out, open(os.path.join(S.H, "startup_waves.json"), "w"))
for k, v in out.items():
    print(f"{k:42s} IDD(20us)={v['idd'][-1]*1e6:7.1f} uA  net4={v['n4'][-1]:.3f} V  vout={v['vout'][-1]:.3f} V  errors={len(v['errors'])}")
