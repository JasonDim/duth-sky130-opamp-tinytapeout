#!/usr/bin/env python3
"""Derive the LVS-only core reference from the independent Xschem netlists.

Auditable transformation (user decision 2026-11-24: global node 0 merged into Vss):
  primary  : opamp_for_symbol.spice
             - '**.subckt opamp_for_symbol <pins>' -> '.subckt duth_opamp_core <pins>'
             - '**.ends' -> '.ends duth_opamp_core'
             - every terminal named '0' -> 'Vss'
             - nothing else is added, removed or resized
  crosscheck: opamp.spice (standalone schematic with testbench)
             - drop testbench elements: Vdd, Vp, Vn (V sources), CL (ideal cap), .control/user code
             - every terminal '0' -> 'Vss'
             - the resulting device set must equal the primary one exactly
Usage: python3 -I make_lvs_ref.py <netlist_dir>
"""
import sys, os, re

TESTBENCH = {"Vdd", "Vp", "Vn", "CL"}


def cards(path):
    out, cur = [], None
    for raw in open(path):
        line = raw.rstrip("\n")
        if line.startswith("**** begin user architecture code"):
            break
        if line.startswith("+"):
            cur += " " + line[1:].strip()
            continue
        if cur is not None:
            out.append(cur)
        cur = line
    if cur is not None:
        out.append(cur)
    return out


def nterm(tok):
    return {"X": None}.get(tok[0])


def device_lines(cs, drop=()):
    devs = []
    for c in cs:
        t = c.split()
        if not t or t[0].startswith("*") or t[0].startswith("."):
            continue
        if t[0] in drop:
            continue
        if not t[0].startswith("X"):
            raise SystemExit(f"unexpected non-subckt element: {c}")
        i = next(k for k, x in enumerate(t) if x.startswith("sky130_fd_pr__"))
        nodes = ["Vss" if n == "0" else n for n in t[1:i]]
        devs.append([t[0]] + nodes + t[i:])
    return devs


def canon(devs):
    keep = re.compile(r"^(L|W|nf|m|MF)=")
    return sorted(" ".join(d[: next(k for k, x in enumerate(d) if x.startswith("sky130"))+1]
                           + [p for p in d if keep.match(p)]) for d in devs)


def main(d):
    fs = cards(os.path.join(d, "opamp_for_symbol.spice"))
    hdr = [c for c in fs if c.startswith("**.subckt opamp_for_symbol")]
    assert len(hdr) == 1, hdr
    pins = hdr[0].split()[2:]
    assert pins == ["Vdd", "Vout", "VinN", "VinP", "Vss"], pins
    prim = device_lines(fs)
    sa = cards(os.path.join(d, "opamp.spice"))
    dropped = [c.split()[0] for c in sa if c.split() and c.split()[0] in TESTBENCH]
    assert sorted(dropped) == sorted(TESTBENCH), dropped
    cross = device_lines(sa, TESTBENCH)
    a, b = canon(prim), canon(cross)
    if a != b:
        for x in sorted(set(a) ^ set(b)):
            print("MISMATCH", x)
        raise SystemExit("cross-check FAILED")
    out = os.path.join(d, "duth_opamp_core_lvs.spice")
    with open(out, "w") as f:
        f.write("* LVS reference for duth_opamp_core, derived by make_lvs_ref.py\n")
        f.write("* source: DUTh IC_Design_Course commit 995c706f531da82804771ebe006d9f40808a73f0\n")
        f.write("*         parameter_extraction/opamp_for_symbol.sch (blob fe53962e), netlisted by Xschem, unmodified\n")
        f.write("* transform: global node 0 -> Vss (M1/M2 bulk, R5 bulk); subckt renamed; nothing else changed\n")
        f.write(f".subckt duth_opamp_core {' '.join(pins)}\n")
        for dv in prim:
            f.write(" ".join(dv) + "\n")
        f.write(".ends duth_opamp_core\n.end\n")
    print(f"devices={len(prim)}  crosscheck vs opamp.sch: IDENTICAL  -> {out}")
    for x in a:
        print("  ", x)


if __name__ == "__main__":
    main(sys.argv[1])
