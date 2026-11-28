#!/usr/bin/env python3
"""Completeness check for rev3-vs-candidate regression JSONs (complements compare_results.py, which skips nulls).
For each family: conditions in each revision, missing conditions, conditions with simulator errors (by test),
null metric counts per revision, and ASYMMETRIC nulls (numeric in one revision, null in the other).
A family is COMPLETE only if both JSONs exist, the condition sets match, and there are no asymmetric nulls.
Errors/nulls that occur identically in both revisions are reported (not hidden) but are not regressions.
Usage: completeness_check.py <dir_with_rev_subdirs> <base> <cand> <family>..."""
import json, os, sys, collections
H, BASE, CAND, FAMS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
def load(rev, fam):
    p = os.path.join(H, rev, f"results_{fam}.json")
    return json.load(open(p)) if os.path.exists(p) else None
def num(v): return isinstance(v, (int, float)) and not isinstance(v, bool)
for fam in FAMS:
    a, b = load(BASE, fam), load(CAND, fam)
    print(f"== {fam}")
    if a is None or b is None:
        print(f"  STATUS: INCOMPLETE (results missing: {BASE} {a is not None}, {CAND} {b is not None})"); continue
    if fam in ("mc",):
        ra = {r[0]: r for r in a["rows"]}; rb = {r[0]: r for r in b["rows"]}
        na = sum(1 for r in a["rows"] if r[1] is None); nb = sum(1 for r in b["rows"] if r[1] is None)
        asym = [s for s in ra if (ra[s][1] is None) != (rb.get(s, [None, None])[1] is None)]
        print(f"  seeds {len(ra)} vs {len(rb)}; null vos {na} vs {nb}; asymmetric {len(asym)}")
        print(f"  STATUS: {'COMPLETE' if len(ra)==len(rb)==a['N'] and not asym and na==nb==0 else 'CHECK'}"); continue
    if fam in ("waves", "dcpoint", "dcpoint_supply"):
        ka, kb = set(a), set(b)
        print(f"  top-level keys {sorted(ka)} vs {sorted(kb)}")
        if fam == "waves":
            for k in sorted(ka & kb): print(f"   {k}: errors {len(a[k].get('errors') or [])} / {len(b[k].get('errors') or [])}; samples {len(a[k]['t'])} / {len(b[k]['t'])}")
        else:
            for k in sorted(ka & kb):
                ea = sum(1 for v in a[k].values() if isinstance(v, dict) and v.get("errors")); eb = sum(1 for v in b[k].values() if isinstance(v, dict) and v.get("errors"))
                print(f"   {k}: entries {len(a[k])} / {len(b[k])}; entries with errors {ea} / {eb}; key sets equal {set(a[k]) == set(b[k])}")
        print(f"  STATUS: {'COMPLETE' if ka == kb else 'CHECK'} (structure); see family-specific analysis"); continue
    ta, tb = set(a), set(b)
    miss = (ta ^ tb)
    tags = sorted(ta & tb)
    err = collections.Counter(); erra = collections.Counter(); errb = collections.Counter()
    for t in tags:
        for test in a[t].get("errors", {}): erra[test] += 1
        for test in b[t].get("errors", {}): errb[test] += 1
    nulls = collections.defaultdict(lambda: [0, 0]); asym = []
    keys = {k for t in tags for k in list(a[t]) + list(b[t]) if k not in ("cond", "errors", "devop")}
    for t in tags:
        for k in keys:
            va, vb = a[t].get(k), b[t].get(k)
            if va is None: nulls[k][0] += 1
            if vb is None: nulls[k][1] += 1
            if num(va) != num(vb) and not (isinstance(va, (dict, list)) and isinstance(vb, (dict, list))): asym.append((t, k, va, vb))
    print(f"  conditions {len(ta)} vs {len(tb)}; only in one: {sorted(miss)[:5]}")
    print(f"  conditions with errors, by test: {BASE} {dict(erra)} | {CAND} {dict(errb)}")
    nz = {k: v for k, v in nulls.items() if v != [0, 0]}
    print(f"  null metrics (count {BASE}/{CAND}): {nz if nz else 'none'}")
    print(f"  asymmetric nulls: {len(asym)} {asym[:5]}")
    if miss or asym: st = "CHECK (missing conditions or asymmetric nulls)"
    elif nz or erra or errb: st = f"PARTIAL — NOT PASSED for the null/errored items ({sum(v[0] for v in nz.values())} null values in {BASE}, {sum(v[1] for v in nz.values())} in {CAND}; identical in both revisions)"
    else: st = "COMPLETE"
    print(f"  STATUS: {st}")
