"""Minimal .mag reader for the rev2 layout scripts (units: magscale 1 2 -> 0.005 um)."""
import re

U = 0.005


def read_mag(path):
    layers, labels, bbox, layer = {}, [], None, None
    for line in open(path):
        t = line.split()
        if not t:
            continue
        if t[0] == "<<":
            layer = t[1]
            continue
        if t[0] == "rect" and layer:
            layers.setdefault(layer, []).append(tuple(int(v) * U for v in t[1:5]))
        elif t[0] == "rlabel":
            labels.append((t[1], tuple(int(v) * U for v in t[2:6]), t[7]))
        elif t[0] == "flabel":
            # flabel layer font x1 y1 x2 y2 rot size ... name
            labels.append((t[1], tuple(int(v) * U for v in t[3:7]), t[-1]))
        elif t[0] == "string" and t[1] == "FIXED_BBOX":
            bbox = tuple(int(v) * U for v in t[2:6])
    return {"layers": layers, "labels": labels, "bbox": bbox}


def ports(m):
    out = {}
    for lay, r, name in m["labels"]:
        out.setdefault(name, []).append((lay, ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2), r))
    return out


def rects_at(m, layer, x, y, tol=0.0):
    return [r for r in m["layers"].get(layer, []) if r[0] - tol <= x <= r[2] + tol and r[1] - tol <= y <= r[3] + tol]
