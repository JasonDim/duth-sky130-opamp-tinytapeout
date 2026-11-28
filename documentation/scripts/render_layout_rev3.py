#!/usr/bin/env python3
"""Render the Magic-exported GDS (tt_submission/gds/tt_um_duth_opamp.gds) with the PDK sky130A.lyp
layer colours, then overlay labels at instance coordinates parsed from the Magic .mag files.
Run with the system python3 (needs klayout.lay + matplotlib):  python3 render_layout.py
"""
import os, re
import klayout.db as db
import klayout.lay as lay
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

REPO = os.environ.get("REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
H = os.path.join(REPO, "build", "images")
os.makedirs(H, exist_ok=True)
GDS = os.path.join(REPO, "gds/tt_um_duth_opamp.gds")
LYP = os.path.join(os.environ["PDK_ROOT"], "sky130A/libs.tech/klayout/tech/sky130A.lyp")
CORE_MAG = os.path.join(REPO, "design/magic/duth_opamp_core.mag")
TOP_MAG = os.path.join(REPO, "design/magic/tt_um_duth_opamp.mag")
U = 0.005


def uses(path):
    """(cell, inst, tx, ty) from Magic 'use' + 'transform' lines (file units -> um)."""
    out, cur = [], None
    for l in open(path):
        t = l.split()
        if t and t[0] == "use":
            cur = [t[1], t[2]]
        elif t and t[0] == "transform" and cur:
            out.append((cur[0], cur[1], int(t[3]) * U, int(t[6]) * U)); cur = None
    return out


CORE_OFF = [u for u in uses(TOP_MAG) if u[0] == "duth_opamp_core"][0][2:]
INST = {i[1]: (i[2] + CORE_OFF[0], i[3] + CORE_OFF[1]) for i in uses(CORE_MAG)}

ROLE = {"XM1": "M1 LVT in (VinN)", "XM2": "M2 LVT in (VinP)", "XM3": "M3 mirror (diode)", "XM4": "M4 mirror",
        "XM5": "M5 tail ×3", "XM6": "M6 2nd-stage sink nf13", "XM7": "M7 2nd-stage PMOS nf14", "XMN1": "MN1",
        "XMN2": "MN2 ×4", "XMP1": "MP1", "XMP2": "MP2", "XMS1": "MS1 (L=8)", "XMS2": "MS2", "XMS3": "MS3",
        "XR5": "R5 1×1", "XR9": "R9 0.6×1.45", "XC1": "C1 MiM 30×30"}
BIAS = {"XMN1", "XMN2", "XMP1", "XMP2", "XMS1", "XMS2", "XMS3", "XR9"}


def render(box, png, px_w, visible=None, title="", labels=(), dpi=200):
    lv = lay.LayoutView()
    lv.set_config("background-color", "#ffffff")
    lv.set_config("grid-visible", "false")
    lv.set_config("text-visible", "false")
    lv.load_layout(GDS, True)
    lv.load_layer_props(LYP)
    lv.max_hier()
    it = lv.begin_layers()
    while not it.at_end():
        lp = it.current()
        if visible is not None:
            lp.visible = (lp.source_layer, lp.source_datatype) in visible
        if (lp.source_layer, lp.source_datatype) == (235, 4):
            lp.visible = True
        it.next()
    x1, y1, x2, y2 = box
    px_h = int(px_w * (y2 - y1) / (x2 - x1))
    lv.zoom_box(db.DBox(x1, y1, x2, y2))
    raw = png + ".raw.png"
    lv.save_image_with_options(raw, px_w, px_h, 0, 0, 0, db.DBox(x1, y1, x2, y2), False)
    img = mpimg.imread(raw)
    fig_w = px_w / dpi
    fig = plt.figure(figsize=(fig_w, fig_w * px_h / px_w + 0.6), dpi=dpi)
    ax = fig.add_axes([0.04, 0.03, 0.94, 0.90 * (1 if px_h < px_w else 0.97)])
    ax.imshow(img, extent=(x1, x2, y1, y2))
    ax.set_xlim(x1, x2); ax.set_ylim(y1, y2)
    ax.set_xlabel("x (µm)"); ax.set_ylabel("y (µm)")
    ax.set_title(title, fontsize=11)
    for (x, y, s, kw) in labels:
        style = dict(fontsize=7, ha="center", va="center", color="black",
                     bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="0.3", alpha=0.85))
        style.update(kw)
        ax.text(x, y, s, **style)
    fig.savefig(png, dpi=dpi)
    plt.close(fig)
    os.remove(raw)
    print("wrote", png, px_w, "px wide")


def dev_labels(names=None, fs=7):
    out = []
    for n, (x, y) in INST.items():
        if names and n not in names:
            continue
        out.append((x, y, ROLE.get(n, n), dict(fontsize=fs)))
    return out


cx0, cy0 = CORE_OFF
core_box = (cx0 - 10, cy0 - 1.5, cx0 + 89, cy0 + 44)

# 1. complete wrapper
render((-2, -2, 163, 227.8), os.path.join(H, "01_wrapper_full.png"), 3000,
       title="tt_um_duth_opamp rev3 — complete TT 1x2 analog wrapper (production GDS, precheck 17/17)",
       labels=[(152.26, 12, "ua[0]\nVinP", {}), (132.94, 12, "ua[1]\nVinN", {}), (113.62, 3, "ua[2]\nVout", {}),
               (cx0 - 7, 120, "VDPWR\nmet4", {"rotation": 90}), (cx0 - 3, 160, "VGND\nmet4", {"rotation": 90}),
               (62, 215, "uo_out/uio_out/uio_oe → VGND tie bus (met3)", {}),
               (56, 8, "ua[3..7]: no metal (rev3, required by TT precheck)", {"color": "darkgreen"}),
               (cx0 + 40, cy0 + 50, "duth_opamp_core", {"fontsize": 9})])
# 2. detailed core, all layers
render(core_box, os.path.join(H, "02_core_detail.png"), 4800,
       title="duth_opamp_core — all layers")
# 3. device placement with names (FEOL + li + met1 only)
FEOL = {(64, 20), (65, 20), (66, 20), (67, 20), (68, 20), (93, 44), (94, 20), (95, 20), (125, 44), (79, 20), (86, 20),
        (66, 13), (89, 44), (67, 44), (66, 44), (69, 20)}
render(core_box, os.path.join(H, "03_device_placement.png"), 4800, visible=FEOL,
       title="Device placement (diffusion, poly, wells, implants, li, met1, MiM) — instance names from duth_opamp_core.mag",
       labels=dev_labels(fs=8))
# 4. bias & startup zoom
render((cx0 - 6, cy0 - 1, cx0 + 25.5, cy0 + 44), os.path.join(H, "04_bias_startup.png"), 3600,
       title="Integrated bias (beta multiplier MP1/MP2/MN1/MN2/R9) and startup (MS1–MS3)",
       labels=dev_labels(BIAS, fs=9))
# 5. analog pins + power routing (met3, via3, met4, pins)
ROUTE = {(70, 20), (70, 44), (71, 20), (71, 44), (71, 16), (71, 5), (89, 44), (69, 20)}
render((-2, -2, 163, 227.8), os.path.join(H, "05_pins_power_routing.png"), 3000, visible=ROUTE,
       title="rev3 analog pins and power routing (met2/met3/via3/met4 only)",
       labels=[(152.26, 12, "ua[0]=VinP", {}), (132.94, 18, "ua[1]=VinN", {}), (113.62, 25, "ua[2]=Vout", {}),
               (cx0 - 7, 120, "VDPWR 2 µm met4", {"rotation": 90}), (cx0 - 3, 160, "VGND 2 µm met4", {"rotation": 90}),
               (130, 40, "C1 top plate (met4)", {})])
