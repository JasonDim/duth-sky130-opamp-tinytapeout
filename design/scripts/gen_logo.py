#!/usr/bin/env python3
"""Convert the DUTh-FET logo PNG into DRC-clean SKY130 met4 (71/20) silicon art.

Method
  1. The PNG alpha channel (the logo is single-colour on a transparent background) is resampled with Lanczos
     interpolation onto a square raster whose pixel pitch is GRID um (default 0.2 um, a multiple of the 5 nm
     manufacturing grid), then thresholded at 50 %.  A raster of 0.2 um gives smooth-looking staircase edges and
     keeps every vertex on the manufacturing grid.  Only Manhattan geometry is produced (no curves, no off-grid
     vertices).
  2. Morphological clean-up with disk structuring elements:
       opening  with diameter WMIN  -> removes every feature narrower than WMIN (raster artefacts, thin slivers)
       closing  with diameter SMIN  -> fills every gap/notch narrower than SMIN
       then islands and holes smaller than AMIN um^2 are removed.
     WMIN/SMIN are chosen well above the SKY130 met4 rules (m4.1 width 0.30, m4.2 space 0.30, m4.5ab 0.40 next to
     wide metal, m4.4a area 0.24, m4.7 hole area 0.2).
  3. Pixel runs are merged into polygons with KLayout and written as one cell (default tt_um_duth_opamp_logo),
     no other layer, no boundary, no labels.  A final KLayout width/space/area/hole check on the result is printed.
  Optional: an inscription (e.g. "DUTh-FET 2026") is rendered with DejaVu Sans Bold below the logo and goes
  through the same clean-up.

Usage: gen_logo.py <logo.png> <out.gds> --size 100 [--text "DUTh-FET 2026" --text-h 8 --gap 4] [--cell NAME]
"""
import argparse, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import klayout.db as db

ap = argparse.ArgumentParser()
ap.add_argument("png"); ap.add_argument("gds")
ap.add_argument("--size", type=float, required=True, help="logo edge length in um")
ap.add_argument("--grid", type=float, default=0.2)
ap.add_argument("--wmin", type=float, default=0.8, help="min feature width after clean-up [um]")
ap.add_argument("--smin", type=float, default=0.8, help="min gap after clean-up [um]")
ap.add_argument("--sq", type=float, default=0.6, help="final square clean-up kernel [um] (>= 0.4)")
ap.add_argument("--amin", type=float, default=2.0, help="min island / hole area [um^2]")
ap.add_argument("--text", default=None); ap.add_argument("--text-h", type=float, default=8.0)
ap.add_argument("--gap", type=float, default=4.0)
ap.add_argument("--font", default="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
ap.add_argument("--cell", default="tt_um_duth_opamp_logo")
ap.add_argument("--layer", default="71/20")
ap.add_argument("--preview", default=None, help="PNG preview of the cleaned raster")
a = ap.parse_args()
L, D = (int(x) for x in a.layer.split("/"))
assert (L, D) != (72, 20), "met5 is forbidden"
assert abs(a.grid / 0.005 - round(a.grid / 0.005)) < 1e-9, "grid must be a multiple of 5 nm"
g = a.grid
SQ = int(np.ceil(a.sq / g)) | 1          # odd square kernel, e.g. 3 px at 0.2 um


def disk(dpx):
    r = dpx / 2.0; n = int(np.ceil(r))
    y, x = np.mgrid[-n:n + 1, -n:n + 1]
    return (x * x + y * y) <= r * r + 1e-9


def _shift_or(m, k, op):
    n = k.shape[0] // 2; out = np.zeros_like(m) if op == "or" else np.ones_like(m)
    P = np.pad(m, n, constant_values=(op != "or") and False)
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            if k[dy + n, dx + n]:
                s = P[n + dy:n + dy + m.shape[0], n + dx:n + dx + m.shape[1]]
                out = (out | s) if op == "or" else (out & s)
    return out


def dilate(m, k): return _shift_or(m, k, "or")
def erode(m, k): return _shift_or(m, k, "and")
def opening(m, k): return dilate(erode(m, k), k)
def closing(m, k): return erode(dilate(m, k), k)


def label(m):
    """4-connected component labels (iterative flood fill, no scipy)."""
    lab = np.zeros(m.shape, np.int32); cur = 0
    H, W = m.shape
    for y0, x0 in zip(*np.nonzero(m)):
        if lab[y0, x0]: continue
        cur += 1; st = [(y0, x0)]; lab[y0, x0] = cur
        while st:
            y, x = st.pop()
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < H and 0 <= xx < W and m[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = cur; st.append((yy, xx))
    return lab, cur


def drop_small(m, amin_px):
    lab, n = label(m); cnt = np.bincount(lab.ravel())
    small = np.nonzero(cnt < amin_px)[0]; small = small[small != 0]
    return m & ~np.isin(lab, small), len(small)


def clean(mask):
    st = {}
    mask = opening(mask, disk(a.wmin / g)); mask = closing(mask, disk(a.smin / g))
    # Manhattan rasters keep 1-pixel bumps/notches at disk corners; a final square opening/closing with a
    # SQ-pixel square (SQ*grid >= 0.6 um) guarantees that every metal and every gap contains an SQ x SQ square.
    sq = np.ones((SQ, SQ), bool) if SQ % 2 else None
    mask = closing(opening(mask, sq), sq)
    mask, st["islands_removed"] = drop_small(mask, a.amin / g / g)
    holes = ~mask; holes_p = np.pad(holes, 1, constant_values=True)
    h2, st["holes_filled"] = drop_small(holes_p, a.amin / g / g)
    mask = ~h2[1:-1, 1:-1]
    return mask, st


npx = int(round(a.size / g))
alpha = Image.open(a.png).convert("RGBA").split()[3]
logo = np.array(alpha.resize((npx, npx), Image.LANCZOS)) >= 128
logo, stats = clean(logo)
mask = logo
if a.text:
    th = int(round(a.text_h / g)); font = ImageFont.truetype(a.font, size=th * 4)
    tmp = Image.new("L", (npx * 4, th * 8), 0); dr = ImageDraw.Draw(tmp)
    bb = dr.textbbox((0, 0), a.text, font=font); dr.text((-bb[0], -bb[1]), a.text, fill=255, font=font)
    tmp = tmp.crop((0, 0, bb[2] - bb[0], bb[3] - bb[1]))
    w = int(round(tmp.width * th / tmp.height))
    if w > npx: th = int(th * npx / w); w = npx
    t = np.array(tmp.resize((w, th), Image.LANCZOS)) >= 128
    t, tst = clean(t); stats["text"] = tst
    gap = int(round(a.gap / g)); H = npx + gap + th
    full = np.zeros((H, npx), bool); full[:npx] = logo; x0 = (npx - w) // 2; full[npx + gap:, x0:x0 + w] = t
    mask = full

# raster -> polygons (row runs -> rectangles -> merged region); image row 0 is the TOP
ly = db.Layout(); ly.dbu = 0.001; c = ly.create_cell(a.cell); li = ly.layer(L, D)
G = int(round(g * 1000)); H, W = mask.shape; reg = db.Region()
for r in range(H):
    row = mask[r]; y = (H - 1 - r) * G
    xs = np.flatnonzero(np.diff(np.concatenate(([0], row.astype(np.int8), [0]))))
    for x1, x2 in zip(xs[::2], xs[1::2]):
        reg.insert(db.Box(int(x1) * G, y, int(x2) * G, y + G))
reg.merge()
c.shapes(li).insert(reg)
os.makedirs(os.path.dirname(os.path.abspath(a.gds)), exist_ok=True)
ly.write(a.gds)

# self-check against the SKY130 met4 rules (KLayout, same semantics as sky130A_mr.drc)
um2 = 1e-6
chk = {
    "m4.1_width_0.30": reg.width_check(300).count(),
    "m4.2_space_0.30": reg.space_check(300).count(),
    "m4.5ab_space_0.40_(conservative,all)": reg.space_check(400).count(),
    "m4.4a_area_0.24": reg.with_area(0, 240000, False).count(),
    "m4.7_hole_area_0.2": reg.holes().with_area(0, 200000, False).count(),
    "notch_0.30": reg.notch_check(300).count(),
    "offgrid_5nm": sum(1 for p in reg.each() for pt in p.each_point_hull() if pt.x % 5 or pt.y % 5),
}
bb = reg.bbox()
info = {"cell": a.cell, "layer": f"{L}/{D}", "size_um": [bb.width() / 1000, bb.height() / 1000], "grid_um": g,
        "wmin_um": a.wmin, "smin_um": a.smin, "amin_um2": a.amin, "polygons": reg.count(),
        "vertices": sum(p.num_points() for p in reg.each()), "metal_area_um2": reg.area() * um2,
        "fill_fraction": reg.area() / max(1, bb.area()), "cleanup": stats, "drc_selfcheck": chk, "text": a.text}
json.dump(info, open(os.path.splitext(a.gds)[0] + ".json", "w"), indent=1)
print(json.dumps(info))
if a.preview:
    Image.fromarray(np.where(mask, 40, 255).astype(np.uint8)).save(a.preview)
sys.exit(0 if all(v == 0 for v in chk.values() if v is not None) else 2)
