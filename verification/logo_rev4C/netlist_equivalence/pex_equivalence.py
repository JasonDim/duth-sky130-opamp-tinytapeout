#!/usr/bin/env python3
"""rev3 vs rev4C extracted-netlist equivalence (R+C wrapper PEX, shuttle PDK).
1. Parse R, C, X elements; strip element names; canonicalise 2-terminal node order.
2. Partition rev4C elements into those touching a logo node (m4_<x>_<y>#) and the rest.
3. Compare the rest with rev3: (a) exact; (b) with VGND sub-node names (VGND.tN) wildcarded.
4. For resistors that differ, report value deltas; for capacitors, total per net pair."""
import collections, re, sys, json
LOGO = re.compile(r"^m4_\d+_\d+#$")
def parse(f):
    els, subckt_lines = [], 0
    for l in open(f):
        s = l.split(";")[0].split()
        if not s: continue
        if s[0].lower().startswith((".subckt", ".ends")): subckt_lines += 1; continue
        k = s[0][0].upper()
        if k in "RC": els.append((k, tuple(sorted(s[1:3])), tuple(s[3:])))
        elif k == "X":
            # device: nodes then model then params; model = first token containing 'sky130'
            i = next(j for j, t in enumerate(s) if "sky130" in t)
            els.append((k, tuple(s[1:i]), tuple(s[i:])))
    return els
def wild(n): return re.sub(r"^(VGND)\.t\d+$", r"\1.*", n)
def key(e, w=False):
    k, nodes, rest = e
    nodes = tuple(wild(n) for n in nodes) if w else nodes
    if k in "RC": nodes = tuple(sorted(nodes))
    return (k, nodes, rest)
a, b = parse(sys.argv[1]), parse(sys.argv[2])
blogo = [e for e in b if any(LOGO.match(n) for n in e[1])]
brest = [e for e in b if not any(LOGO.match(n) for n in e[1])]
alogo = [e for e in a if any(LOGO.match(n) for n in e[1])]
out = {"rev3_elements": len(a), "rev4C_elements": len(b), "rev3_logo_elements": len(alogo),
       "rev4C_logo_elements": len(blogo), "rev4C_non_logo_elements": len(brest)}
by = collections.Counter(e[0] for e in blogo); out["rev4C_logo_by_type"] = dict(by)
tgt = collections.Counter()
for e in blogo:
    if e[0] == "C":
        o = [n for n in e[1] if not LOGO.match(n)]
        tgt["LOGO" if not o else wild(o[0])] += 1
out["logo_capacitor_targets"] = dict(tgt)
out["logo_to_VGND_fF"] = round(sum(float(e[2][0].rstrip("f")) for e in blogo if e[0]=="C" and any(n.startswith("VGND") for n in e[1])), 4)
out["logo_resistors_touch_non_logo"] = sum(1 for e in blogo if e[0]=="R" and not all(LOGO.match(n) for n in e[1]))
out["logo_devices"] = by.get("X", 0)
for w in (False, True):
    ca, cb = collections.Counter(key(e, w) for e in a), collections.Counter(key(e, w) for e in brest)
    out[f"{'wildcard' if w else 'exact'}_only_rev3"] = sum((ca-cb).values())
    out[f"{'wildcard' if w else 'exact'}_only_rev4C"] = sum((cb-ca).values())
ca, cb = collections.Counter(key(e, True) for e in a), collections.Counter(key(e, True) for e in brest)
out["wildcard_residual_rev3"] = [list(map(str, k)) for k in list((ca-cb).elements())[:20]]
out["wildcard_residual_rev4C"] = [list(map(str, k)) for k in list((cb-ca).elements())[:20]]
# devices
dev = lambda L: collections.Counter(key(e, True) for e in L if e[0] == "X")
out["devices_rev3"], out["devices_rev4C_non_logo"] = sum(dev(a).values()), sum(dev(brest).values())
out["devices_identical_modulo_VGND_subnode_names"] = dev(a) == dev(brest)
# value-level comparison of R and C ignoring all VGND sub-node identities
def tot(L, k):
    t = collections.defaultdict(float)
    for e in L:
        if e[0] != k: continue
        v = e[2][0]; m = {"f":1e-15,"p":1e-12,"n":1e-9,"u":1e-6,"m":1e-3,"k":1e3}
        val = float(v[:-1])*m[v[-1]] if v[-1] in m else float(v)
        t[tuple(sorted(wild(n) for n in e[1]))] += val if k == "C" else 1
    return t
for k in "RC":
    ta, tb = tot(a, k), tot(brest, k)
    diffs = sorted(((abs(ta.get(p,0)-tb.get(p,0)), p, ta.get(p,0), tb.get(p,0)) for p in set(ta)|set(tb)), reverse=True)
    out[f"{k}_netpair_groups"] = len(set(ta)|set(tb))
    out[f"{k}_netpair_max_diff"] = [[str(x) for x in d] for d in diffs[:5]]
json.dump(out, open(sys.argv[3], "w"), indent=1)
for k, v in out.items():
    if not isinstance(v, list): print(f"{k}: {v}")
    else: print(f"{k}:"); [print("   ", x) for x in v[:6]]
