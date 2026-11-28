#!/usr/bin/env python3
"""Geometric XOR of two GDS files (all layers, flattened top cell). Exit 0 if identical geometry.
Usage: python3 gds_xor.py a.gds b.gds [top]"""
import sys
import klayout.db as db

a, b = sys.argv[1], sys.argv[2]
top = sys.argv[3] if len(sys.argv) > 3 else "tt_um_duth_opamp"
la, lb = db.Layout(), db.Layout()
la.read(a); lb.read(b)
ca, cb = la.cell(top), lb.cell(top)
keys = {(la.get_info(i).layer, la.get_info(i).datatype) for i in la.layer_indexes()} | \
       {(lb.get_info(i).layer, lb.get_info(i).datatype) for i in lb.layer_indexes()}
bad = 0
for l, d in sorted(keys):
    ia, ib = la.find_layer(l, d), lb.find_layer(l, d)
    ra = db.Region(ca.begin_shapes_rec(ia)) if ia is not None else db.Region()
    rb = db.Region(cb.begin_shapes_rec(ib)) if ib is not None else db.Region()
    x = ra ^ rb
    if not x.is_empty():
        bad += 1; print(f"XOR DIFF layer {l}/{d}: {x.count()} polygons, area {x.area() * la.dbu ** 2:.6f} um^2")
cells_a = sorted(c.name for c in la.each_cell()); cells_b = sorted(c.name for c in lb.each_cell())
print(f"layers compared: {len(keys)}; cells: {len(cells_a)} vs {len(cells_b)}; same cell names: {cells_a == cells_b}")
print("XOR_RESULT=" + ("IDENTICAL_GEOMETRY" if bad == 0 else f"DIFFERENT ({bad} layers)"))
sys.exit(0 if bad == 0 else 1)
