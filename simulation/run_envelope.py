"""Safe operating envelope through the Tiny Tapeout analog path (task 3).
Core = post-layout core R+C; path: 'none' (core-only), 'A' (official extracted tt_asw_3v3 only),
'G' (switch + extra R/C so the TOTAL path is Rt/Ct; the switch's own Ron_max 72 ohm and 0.32 pF are subtracted,
so nothing is double-counted). Selected points are repeated with the full wrapper extraction (wrap_rc)."""
import json, sys, time
sys.path.insert(0, '.')
import simlib as S
CLS = ["0.5p", "1p", "2p", "5p", "10p", "20p"]
T = ["ac", "clac", "settle"]
conds = []
for cl in CLS:
    conds.append(dict(kind="post_rc", lib="tt", temp=27, vdd=1.8, cl=cl, path="none"))
    conds.append(dict(kind="post_rc", lib="tt", temp=27, vdd=1.8, cl=cl, path="A"))
    for rt in (150, 250, 350, 500):
        for ct in (1e-12, 2e-12, 3.5e-12, 5e-12):
            conds.append(dict(kind="post_rc", lib="tt", temp=27, vdd=1.8, cl=cl, path="G", rt=rt, ct=ct))
pvt = []
for lib in ("tt", "ss", "ff", "sf", "fs"):
    for t in (-40, 125):
        for v in (1.62, 1.98):
            for cl in ("0.5p", "2p", "5p", "10p", "20p"):
                pvt.append(dict(kind="post_rc", lib=lib, temp=t, vdd=v, cl=cl, path="A"))
                pvt.append(dict(kind="post_rc", lib=lib, temp=t, vdd=v, cl=cl, path="G", rt=500, ct=5e-12))
xval = [dict(kind="wrap_rc", lib="tt", temp=27, vdd=1.8, cl=cl, path="G", rt=rt, ct=ct)
        for cl in ("1p", "5p", "20p") for rt, ct in ((250, 2e-12), (500, 5e-12))]
t0 = time.time()
r = S.characterise_many(conds, T); r.update(S.characterise_many(pvt, T)); r.update(S.characterise_many(xval, T))
print("elapsed %.0fs" % (time.time() - t0)); json.dump(r, open("results_envelope.json", "w"), indent=1)
print("conditions with errors:", sum(1 for v in r.values() if v["errors"]))
