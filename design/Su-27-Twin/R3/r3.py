"""Su-27 Twin · PP5 R3 structural update.

R3 keeps every R2 printed template. It only adds hand marks on the printed paper
and a few new parts cut from the spare (fourth) board, then re-checks:

  * prop clearance (belly landing, tail cone, elevator, fins)
  * carbon rod budget (4 x 1 m, 3 mm solid)
  * mass, CG, nose ballast and thrust-line tilt
  * new parts fit on the spare 900 x 500 board

Run in this directory:  python3 r3.py          (checks + PDF/PNG)
                        python3 r3.py --np     (also re-run the vortex-lattice NP estimate)
Needs: pymupdf>=1.24, shapely>=2 (numpy only for --np).

Coordinates follow R2: X from the nose tip backwards, Y from the centre line,
Z up from the mid-plane of the 5 mm plate. Units mm, g.
"""
import math
import sys
from itertools import combinations
from pathlib import Path

import fitz
from shapely import Point, Polygon, box, union_all
from shapely.affinity import scale, translate

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import boards as r2  # noqa: E402  (R2 geometry, also imports plan_90cm)
from boards import rgb, point, line, frame, label  # noqa: E402
from plan_90cm import RIGHT_PLANFORM, MOTOR_Y, PROP_DIA  # noqa: E402

INK, TEAL, BLUE, ORANGE, RED = r2.INK, r2.TEAL, r2.BLUE, r2.ORANGE, "C62828"
GREY, PALE, SOFT, WARM = r2.GREY, r2.PALE, r2.SOFT, "FFF1E3"

# ----------------------------------------------------------------------------
# R2 facts reused (see ../README.md and ../studio/model.js)
PLATE_TOP, PLATE_BOT = 2.5, -2.5
DUCT = dict(x0=410, x1=1040, y_in=73.5, y_out=116.5, z_floor=-50.5)  # wall centres, floor bottom
FIN_Y, FIN_X0, FIN_X1, RUDDER_HINGE_X = 125, 740, 1010, 947
R2_MOTOR_Z = -24.0

# ----------------------------------------------------------------------------
# R3 decisions
TAIL_CUT_X = 1040            # cut the tail cone flush with the nozzle edge
MOTOR = dict(x_face=1040, y=MOTOR_Y, z=40.0)   # motor axis raised from -24 to +40
PROP_X = 1080                # prop disc plane (motor + adapter behind the firewall)
PROP_R = PROP_DIA / 2
PROP_HALF_THICK = 6
FIREWALL = dict(x=1040, t=3, y0=70, y1=120, z0=-25, z1=75)      # 50 x 100 basswood
GUSSET_Y = (75, 105)         # two 5 mm PP gussets per motor, on top of the plate
GUSSET = [(935, PLATE_TOP), (1040, PLATE_TOP), (1040, FIREWALL["z1"])]
KEEL = [(5, PLATE_BOT), (560, PLATE_BOT), (560, -27.5), (140, -27.5), (5, -14.5)]   # X-Z, on Y=0
NOSE_DOUBLER_X = 138
BAY_WALL = dict(x0=70, x1=140, y=20.5, h=25)
BATTERY = dict(x0=32, len=106, w=35, h=27)
CG_TARGET, CG_BAND = 530, (520, 545)
NP_X = 585.0                 # grid vortex lattice, see vlm_np(); +/- ~15 mm
CARBON = {                   # each solid 3 mm rod is 1000 mm, 2 mm saw kerf per cut
    "rod 1": [("G1 cross spar X680 top", 800), ("G4 motor tie X1038 bottom", 195)],
    "rod 2": [("G2 longeron Y+85", 710), ("G5 rear seam stitch X925 top", 230)],
    "rod 3": [("G2 longeron Y-85", 710), ("spare", 0)],
    "rod 4": [("G3 tailplane", 198.2), ("G3 tailplane", 198.2), ("keel rod X10-560", 550)],
}
NEW_RODS = {  # (x0,y0,x1,y1,z) for drawing
    "G4": (1038.5, -97.5, 1038.5, 97.5, -4), "G5": (925, -115, 925, 115, 4),
    "KR": (10, 0, 560, 0, -29),
}


def half_planform(cut=True):
    half = Polygon(RIGHT_PLANFORM)
    return half.difference(box(TAIL_CUT_X, -1, 1300, 21)) if cut else half


def mirror(p):
    return scale(p, yfact=-1, origin=(0, 0))


PLANFORM = half_planform().union(mirror(half_planform()))


def nose_half_width(x):
    return 10 + x * 46 / 240


# ----------------------------------------------------------------------------
# Checks

def check_clearance():
    out = {}
    prop_bottom = MOTOR["z"] - PROP_R
    out["prop bottom above belly (level)"] = prop_bottom - DUCT["z_floor"]
    ground_at_prop = DUCT["z_floor"] + (PROP_X - DUCT["x1"]) * math.tan(math.radians(10))
    out["prop bottom above ground at 10 deg flare"] = prop_bottom - ground_at_prop
    out["R2 prop bottom above belly (was)"] = R2_MOTOR_Z - PROP_R - DUCT["z_floor"]
    # Anything of the plate inside the swept band of the disc, Y 18.8..171.2
    inner, outer = MOTOR["y"] - PROP_R, MOTOR["y"] + PROP_R
    band = PLANFORM.intersection(box(0, inner, 1300, outer))
    out["prop face to plate trailing edge"] = PROP_X - PROP_HALF_THICK - band.bounds[2]
    centre = PLANFORM.intersection(box(0, -inner, 1300, inner))
    out["plate behind X1040 between the props"] = centre.bounds[2] - TAIL_CUT_X
    out["prop tip to prop tip"] = 2 * inner
    out["prop face to rudder trailing edge"] = PROP_X - PROP_HALF_THICK - FIN_X1
    gap = (FIN_Y - 2.5) - (GUSSET_Y[1] + 2.5)
    out["outer gusset to fin root"] = gap
    out["rudder inward throw limit deg"] = math.degrees(math.asin(gap / (FIN_X1 - RUDDER_HINGE_X)))
    assert out["prop bottom above belly (level)"] >= 10
    assert out["prop bottom above ground at 10 deg flare"] >= 5
    assert out["prop face to plate trailing edge"] >= 25
    assert abs(out["plate behind X1040 between the props"]) < 1e-6
    assert out["prop face to rudder trailing edge"] >= 25 and gap >= 10
    # Firewall carries the motor cross mount (about 30 mm) and closes the duct end
    assert FIREWALL["z1"] - MOTOR["z"] >= 15 and MOTOR["z"] - FIREWALL["z0"] >= 15
    assert FIREWALL["y0"] <= MOTOR["y"] - 15 and FIREWALL["y1"] >= MOTOR["y"] + 15
    assert FIREWALL["z0"] < PLATE_BOT and FIREWALL["z1"] - FIREWALL["z0"] == 100
    # New rods stay inside the plate and away from fins, elevator gap and gussets
    for k, (x0, y0, x1, y1, z) in NEW_RODS.items():
        assert PLANFORM.buffer(1e-6).covers(box(min(x0, x1) - 1.5, y0, max(x0, x1) + 1.5, y1)), k
    assert NEW_RODS["G5"][0] < GUSSET[0][0] - 5 and NEW_RODS["G5"][3] < FIN_Y - 2.5 - 5
    assert NEW_RODS["G4"][3] > MOTOR["y"] and NEW_RODS["G4"][3] < DUCT["y_out"] - 2.5
    # Nose parts sit on the nose plate
    nose = r2.nose
    assert nose.covers(box(BAY_WALL["x0"], BAY_WALL["y"] - 2.5, BAY_WALL["x1"], BAY_WALL["y"] + 2.5))
    assert BATTERY["x0"] + BATTERY["len"] <= 140 - 1  # in front of cockpit end plate E1
    return out


def check_carbon():
    rows = []
    for rod, cuts in CARBON.items():
        used = sum(l for _, l in cuts if l) + 2 * sum(1 for _, l in cuts if l)
        assert used <= 1000, (rod, used)
        rows.append((rod, cuts, 1000 - used))
    return rows


# ----------------------------------------------------------------------------
# Mass and balance. Positions, structure and wiring are still estimates.
BOARD_G = 163  # One uncut 900 x 500 mm, 5 mm PP sheet (docs/log.md).
BOARD_AREA_M2 = 0.9 * 0.5
FOAM_RHO = BOARD_G / 1000 / BOARD_AREA_M2  # kg/m², applied only to installed parts


def foam_items():
    fin_local = Polygon([(0, 0), (270, 0), (270, 168), (190, 168)])
    wall = r2.wall
    keel = Polygon(KEEL)
    doubler = r2.nose.intersection(box(0, -100, NOSE_DOUBLER_X, 100))
    g_area = 0.5 * 105 * (FIREWALL["z1"] - PLATE_TOP)
    cap = math.hypot(105, FIREWALL["z1"] - PLATE_TOP) * (GUSSET_Y[1] - GUSSET_Y[0] + 5)
    plate = PLANFORM
    return [
        ("plate A+B+N", plate.area, plate.centroid.x, 0),
        ("fins F x2", 2 * fin_local.area, 740 + fin_local.centroid.x, 60),
        ("cockpit walls S x2", 2 * wall.area, 140 + wall.centroid.x, 25),
        ("duct walls D1-D4", 4 * 630 * 43, 725, -24),
        ("duct floors D5-D6", 2 * 630 * 48, 725, -48),
        ("lid H + roof K + E1 E2", 240 * 68 + 381 * 68 + 58 * 52 + 58 * 25, 430, 45),
        ("R3 keel NK", keel.area, keel.centroid.x, -15),
        ("R3 nose doubler NT", doubler.area, doubler.centroid.x, 5),
        ("R3 battery bay walls NB x2", 2 * 70 * 25, 105, 18),
        ("R3 pylon gussets PY x4", 4 * g_area, 1005, 25),
        ("R3 pylon caps PC x2", 2 * cap, 990, 40),
    ]


BAT_X = BATTERY["x0"] + BATTERY["len"] / 2
BALLAST_X = 12
# Scale readings, 2026-12-27 (docs/log.md). Props weighed as a pair.
# Each 47 g motor includes its mount and screws, excluding the propeller.
# Only add prop adapters if confirmed absent from the scale readings.
SERVO_G = 17
MEASURED = [  # name, installed mass (g), X, Z
    ("battery 3S 2200", 165.8, BAT_X, PLATE_TOP + 5 + BATTERY["h"] / 2),
    ("ESC Skywalker 30A V2 x2", 2 * 38.1, 179, 12),
    ("receiver iA6B", 15, 300, 12),
    ("motors A2208 x2", 2 * 47, 1056, MOTOR["z"]),
    ("aileron MG90S x2", 2 * SERVO_G, 714, 10),
    ("elevator MG90S x2", 2 * SERVO_G, 908, 10),
    ("props 6040 x2", 13.5, PROP_X, MOTOR["z"]),
]
PARTS = MEASURED + [
    ("basswood firewalls x2", 18, 1041, 25),
    ("XT60 split lead", 15, 160, 10),
    ("motor wire extensions 6 x 0.8 m 18AWG", 43, 600, -10),
    ("pushrods, horns, clevises", 16, 800, 8),
    ("servo extensions x4 + Y leads x3", 42, 500, 6),
    ("carbon rods 3 mm (all)", 50, 640, 0),
    ("glue, fibre tape, hot glue", 70, 650, 0),
    ("velcro and strap", 10, BAT_X, 20),
]


def balance(rho=FOAM_RHO, target=CG_TARGET, extra=()):
    items = [(n, a / 1e6 * rho * 1000, x, z) for n, a, x, z in foam_items()]
    items += list(PARTS) + list(extra)
    m = sum(i[1] for i in items)
    mx = sum(i[1] * i[2] for i in items)
    mz = sum(i[1] * i[3] for i in items)
    cg0 = mx / m
    ballast = max(0.0, (target * m - mx) / (BALLAST_X - target))
    total = m + ballast
    trimmed_cg = (mx + ballast * BALLAST_X) / total
    zc = mz / total
    tilt = math.degrees(math.atan((MOTOR["z"] - zc) / (PROP_X - trimmed_cg)))
    wl = total / (PLANFORM.area / 1e4)
    return dict(items=items, mass=m, cg=cg0, ballast=ballast, auw=total, z=zc, tilt=tilt,
                trimmed_cg=trimmed_cg, wing_loading=wl, margin=(NP_X - trimmed_cg) / 542 * 100)


def r2_reference(rho=FOAM_RHO):
    """Same airframe with the R2 layout: battery at X216, ESCs at X467, no R3 parts."""
    items = [(n, a / 1e6 * rho * 1000, x, z) for n, a, x, z in foam_items() if not n.startswith("R3")]
    swap = {"ESC Skywalker 30A V2 x2": 467, "battery 3S 2200": 216, "velcro and strap": 216}
    for n, g, x, z in PARTS:
        items.append((n, g, swap.get(n, x), z))
    m = sum(i[1] for i in items)
    return sum(i[1] * i[2] for i in items) / m


def vlm_np(dx=14.0, dy=12.0):
    """Planar grid vortex lattice: X of the lift centroid of a flat plate = neutral point."""
    import numpy as np
    x0, y0, x1, y1 = PLANFORM.bounds
    cells = np.array([(x, y) for y in np.arange(y0 + dy / 2, y1, dy)
                      for x in np.arange(x0 + dx / 2, x1, dx) if PLANFORM.contains(Point(x, y))])

    def seg(P, A, B):
        r1 = P[:, None] - A[None]; r2_ = P[:, None] - B[None]; r0 = (B - A)[None]
        cr = r1[..., 0] * r2_[..., 1] - r1[..., 1] * r2_[..., 0]
        n1 = np.linalg.norm(r1, axis=2); n2 = np.linalg.norm(r2_, axis=2)
        dot = (r0 * (r1 / n1[..., None] - r2_ / n2[..., None])).sum(2)
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(cr ** 2 > 1e-10, cr / cr ** 2 * dot / (4 * np.pi), 0.0)
    a = np.c_[cells[:, 0] - dx / 4, cells[:, 1] - dy / 2]
    b = np.c_[cells[:, 0] - dx / 4, cells[:, 1] + dy / 2]
    fa = np.c_[np.full(len(cells), 1e5), a[:, 1]]
    fb = np.c_[np.full(len(cells), 1e5), b[:, 1]]
    cp = np.c_[cells[:, 0] + dx / 4, cells[:, 1]]
    w = seg(cp, fa, a) + seg(cp, a, b) + seg(cp, b, fb)
    g = np.linalg.solve(w, -np.ones(len(cells)))
    return float((g * a[:, 0]).sum() / g.sum())


# ----------------------------------------------------------------------------
# Spare board D layout (U right, V down, 900 x 500)

def board_d():
    keel_local = Polygon([(x - 5, -z + PLATE_BOT) for x, z in KEEL])          # 555 x 25
    dbl = r2.nose.intersection(box(0, -100, NOSE_DOUBLER_X, 100))
    tri = Polygon([(0, 0), (105, 0), (105, FIREWALL["z1"] - PLATE_TOP)])      # 105 x 72.5
    tri_b = Polygon([(0, 0), (0, FIREWALL["z1"] - PLATE_TOP), (105, FIREWALL["z1"] - PLATE_TOP)])
    cap_len = math.ceil(math.hypot(105, FIREWALL["z1"] - PLATE_TOP))
    cap_w = GUSSET_Y[1] - GUSSET_Y[0] + 5
    parts = {
        "NK": translate(keel_local, 15, 15),
        "NT": translate(dbl, 15, 95),
        "NB1": box(170, 60, 240, 85), "NB2": box(170, 92, 240, 117),
        "PY1": translate(tri, 255, 60), "PY2": translate(tri_b, 370, 60),
        "PY3": translate(tri, 485, 60), "PY4": translate(tri_b, 600, 60),
        "PC1": box(255, 145, 255 + cap_len, 145 + cap_w),
        "PC2": box(395, 145, 395 + cap_len, 145 + cap_w),
        "T3": box(535, 145, 635, 185),
    }
    stock = box(0, 0, 900, 500)
    for k, p in parts.items():
        assert p.is_valid and stock.buffer(-9.99).covers(p), (k, p.bounds)
    d = min(p.distance(q) for p, q in combinations(parts.values(), 2))
    assert d >= 4.99, d
    return parts, cap_len, cap_w


# ----------------------------------------------------------------------------
# Drawing helpers

def page(doc):
    return doc.new_page(width=297 * r2.PT, height=210 * r2.PT)


def heading(pg, n, title, sub):
    frame(pg, 12, 12, 3, 14, RED, 0, RED)
    label(pg, 20, 19, title, 6.8)
    label(pg, 20, 26, sub, 3.25, GREY)
    label(pg, 234, 18, "SU-27    /    TWIN", 4.5, TEAL, True)
    label(pg, 234, 25, f"PP5     R3     /     {n:02d}", 3.4, GREY, True)
    line(pg, [(12, 32), (285, 32)], TEAL, .45)


def poly(pg, p, f, c=INK, w=.25, fill=None, dash=None):
    geoms = getattr(p, "geoms", [p])
    for g in geoms:
        line(pg, [f(*a) for a in g.exterior.coords], c, w, dash, fill)


def lines_of(pg, rows, x, y, step=6.2, size=3.45, c=INK):
    for i, t in enumerate(rows):
        if t:
            label(pg, x, y + i * step, t, size, c, t.startswith("·") is False and False)
    return y + len(rows) * step


# ----------------------------------------------------------------------------
# Page 1: plan view of all changes

def page_plan(doc, bal):
    pg = page(doc)
    heading(pg, 1, "R3 改了什么    /    俯视总图",
            "已打印的 R2 纸样全部照用。红色是 R3 新增或改动，蓝色是 R2 原有碳杆。单位 mm，X 从机头往后量。")
    s, ox, oy = .178, 14, 121

    def f(x, y):
        return ox + x * s, oy + y * s
    old = Polygon(RIGHT_PLANFORM)
    old = old.union(mirror(old))
    poly(pg, PLANFORM, f, INK, .3, SOFT)
    cut = old.difference(PLANFORM)
    poly(pg, cut, f, RED, .35, "F9D5D3", "[1.2 1] 0")
    for sgn in (1, -1):
        line(pg, [f(x, sgn * y) for x, y in r2.joint], ORANGE, .3)
        line(pg, [f(330, 85 * sgn), f(1040, 85 * sgn)], BLUE, .35)
        line(pg, [f(140, 31.5 * sgn), f(760, 31.5 * sgn)], GREY, .25)
        for yy in (DUCT["y_in"], DUCT["y_out"]):
            line(pg, [f(DUCT["x0"], sgn * yy), f(DUCT["x1"], sgn * yy)], GREY, .2, "[1 1] 0")
        line(pg, [f(FIN_X0, FIN_Y * sgn), f(FIN_X1, FIN_Y * sgn)], INK, .55)
        for gy in GUSSET_Y:
            line(pg, [f(GUSSET[0][0], gy * sgn), f(1040, gy * sgn)], RED, .55)
        frame(pg, *f(1040, min(sgn * 70, sgn * 120)), 3 * s, 50 * s, RED, .3, RED)
        frame(pg, *f(1043, MOTOR["y"] * sgn - 14), 26 * s, 28 * s, INK, .25, "F3B04A")
        line(pg, [f(PROP_X, sgn * (MOTOR["y"] - PROP_R)), f(PROP_X, sgn * (MOTOR["y"] + PROP_R))], INK, .7)
        frame(pg, *f(150, -27 if sgn > 0 else 1), 58 * s, 26 * s, INK, .2, "E8B5B5")
    line(pg, [f(455, 0), f(1040, 0)], ORANGE, .3)
    line(pg, [f(680, -400), f(680, 400)], BLUE, .35)
    line(pg, [f(855, 145), f(938, 325)], BLUE, .35)
    line(pg, [f(855, -145), f(938, -325)], BLUE, .35)
    for k, (x0, y0, x1, y1, z) in NEW_RODS.items():
        line(pg, [f(x0, y0), f(x1, y1)], RED, .75)
    dbl = r2.nose.intersection(box(0, -100, NOSE_DOUBLER_X, 100))
    poly(pg, dbl, f, RED, .3, "FBE3E1")
    for sgn in (1, -1):
        frame(pg, *f(BAY_WALL["x0"], sgn * BAY_WALL["y"] - 2.5), 70 * s, 5 * s, RED, .2, RED)
    frame(pg, *f(BATTERY["x0"], -17.5), 106 * s, 35 * s, INK, .3, "36454F")
    frame(pg, *f(280, -13), 48 * s, 27 * s, INK, .2, "8FB7C9")
    # CG / NP markers
    cx, cy = f(CG_TARGET, 0)
    pg.draw_circle(point(cx, cy), 2.2 * r2.PT, color=rgb(RED), width=.35 * r2.PT, fill=rgb("FFFFFF"))
    line(pg, [(cx - 2.2, cy), (cx + 2.2, cy)], RED, .3)
    line(pg, [(cx, cy - 2.2), (cx, cy + 2.2)], RED, .3)
    nx, ny = f(NP_X, 0)
    line(pg, [(nx, ny + 2.4), (nx - 2, ny + 5.6), (nx + 2, ny + 5.6), (nx, ny + 2.4)], TEAL, .3, None, PALE)
    tags = [
        (f(20, -80), "① 电池前移到机头 X32-138", RED), (f(65, 87), "② ESC + 接收机进座舱", RED),
        (f(40, 135), "③ 机头加强：NT 叠板 + NB 侧板 + NK 龙骨", RED),
        (f(1090, -32), "④ 切尾锥", RED), (f(930, -195), "⑤ 抬高电机", RED),
        (f(870, 62), "⑥ G5", RED), (f(975, 62), "G4", RED),
        (f(CG_TARGET - 40, 62), f"CG {CG_TARGET}", RED), (f(NP_X + 4, 62), f"NP≈{NP_X:.0f}", TEAL),
    ]
    for (x, y), t, c in tags:
        label(pg, x, y, t, 2.9, c, True)
    # legend / numbers
    x = 226
    rows = [
        ("关键数字", TEAL, 4.3),
        (f"桨下沿高于机腹    {check_clearance()['prop bottom above belly (level)']:.0f} mm", INK, 3.3),
        ("R2 原位置是       低于机腹 50 mm", RED, 3.3),
        (f"桨到升降舵后缘    {check_clearance()['prop face to plate trailing edge']:.0f} mm", INK, 3.3),
        ("两桨之间           无任何结构", INK, 3.3),
        ("", INK, 3),
        ("重心（估算）", TEAL, 4.3),
        (f"R2 布局            X{r2_reference():.0f}", RED, 3.3),
        (f"R3 不加配重        X{bal['cg']:.0f}", INK, 3.3),
        (f"目标                X{CG_TARGET}  ({CG_BAND[0]}-{CG_BAND[1]})", INK, 3.3),
        (f"机头 X{BALLAST_X} 配重约     {bal['ballast']:.0f} g", INK, 3.3),
        (f"全重约              {bal['auw']:.0f} g", INK, 3.3),
        (f"翼载约              {bal['wing_loading']:.1f} g/dm²", INK, 3.3),
        ("", INK, 3),
        ("NP 为平板涡格法估算，误差约 ±15。", GREY, 2.9),
        (f"整板实测 {BOARD_G} g。配重以实测为准。", GREY, 2.9),
    ]
    y = 44
    for t, c, sz in rows:
        if t:
            label(pg, x, y, t, sz, c, sz > 4)
        y += 6.6 if sz > 4 else 5.6
    label(pg, 14, 201, "机头朝左。粉色为切除的尾锥，橙色为电机，黑竖线为桨盘。", 3.1, GREY)


# ----------------------------------------------------------------------------
# Page 2: side view, motor pylon detail

def page_side(doc, bal):
    pg = page(doc)
    heading(pg, 2, "侧视    /    为什么必须抬高电机",
            "R2 把电机装在进气道中心（板下 24 mm），6 英寸桨的下沿比机腹低约 50 mm，机腹着陆或手抛失手必打桨。")
    s, ox, oz = .215, 18, 92

    def f(x, z):
        return ox + x * s, oz - z * s
    # ground and belly
    line(pg, [f(0, DUCT["z_floor"]), f(1160, DUCT["z_floor"])], GREY, .2, "[1 1] 0")
    line(pg, [f(DUCT["x1"], DUCT["z_floor"]), f(1180, DUCT["z_floor"] + 140 * math.tan(math.radians(10)))], GREY, .25, "[3 1.5] 0")
    # airframe
    frame(pg, *f(0, PLATE_TOP), 1040 * s, 5 * s, INK, .25, SOFT)
    wall = [(140, PLATE_TOP), (140, 54.5), (380, 54.5), (760, 27.5), (760, PLATE_TOP)]
    line(pg, [f(*p) for p in wall], INK, .3, None, "D8E5EC")
    frame(pg, *f(DUCT["x0"], PLATE_BOT), 630 * s, 48 * s, INK, .25, "E2E8EB")
    fin = [(740, PLATE_TOP), (1010, PLATE_TOP), (1010, 170.5), (930, 170.5), (740, PLATE_TOP)]
    line(pg, [f(*p) for p in fin], INK, .3, None, SOFT)
    line(pg, [f(*p) for p in KEEL + [KEEL[0]]], RED, .35, None, "FBE3E1")
    line(pg, [f(10, -29), f(560, -29)], RED, .6)
    frame(pg, *f(0, 7.5), NOSE_DOUBLER_X * s, 5 * s, RED, .25, "FBE3E1")
    frame(pg, *f(BATTERY["x0"], 7.5 + BATTERY["h"]), BATTERY["len"] * s, BATTERY["h"] * s, INK, .3, "36454F")
    frame(pg, *f(BAY_WALL["x0"], 7.5 + BAY_WALL["h"]), 70 * s, BAY_WALL["h"] * s, RED, .25)
    frame(pg, *f(BALLAST_X - 8, 2.5), 16 * s, 10 * s, INK, .2, "9AA5AB")
    # old motor (ghost) and new motor
    line(pg, [f(PROP_X + 14, R2_MOTOR_Z - PROP_R), f(PROP_X + 14, R2_MOTOR_Z + PROP_R)], RED, .45, "[1.4 1] 0")
    label(pg, *f(PROP_X + 20, R2_MOTOR_Z - PROP_R + 6), "R2 桨盘", 2.9, RED, True)
    line(pg, [f(*p) for p in GUSSET + [GUSSET[0]]], RED, .35, None, "FBE3E1")
    frame(pg, *f(FIREWALL["x"], FIREWALL["z1"]), 3 * s, 100 * s, RED, .3, "C98A54")
    frame(pg, *f(1043, MOTOR["z"] + 14), 26 * s, 28 * s, INK, .25, "F3B04A")
    line(pg, [f(PROP_X, MOTOR["z"] - PROP_R), f(PROP_X, MOTOR["z"] + PROP_R)], INK, .8)
    cx, cy = f(CG_TARGET, 0)
    pg.draw_circle(point(cx, cy), 2 * r2.PT, color=rgb(RED), width=.35 * r2.PT, fill=rgb("FFFFFF"))
    for (x, z), t, c in [((20, 50), "电池 + 配重在机头", INK), ((200, -45), "NK 龙骨 + 550 碳杆", RED),
                         ((560, -62), "进气道（机腹最低面）", GREY), ((1100, 22), "← 挂架 + 防火墙", RED),
                         ((1095, 70), "R3 桨盘", INK), ((470, 10), "CG", RED),
                         ((950, -70), "抬头 10° 着地线", GREY)]:
        label(pg, *f(x, z), t, 2.9, c, True)
    # numbers
    c = check_clearance()
    rows = [
        f"电机轴：板中面下 24 mm → 板中面上 {MOTOR['z']:.0f} mm。桨下沿高于机腹 {c['prop bottom above belly (level)']:.0f} mm，抬头 10° 仍余 {c['prop bottom above ground at 10 deg flare']:.0f} mm。",
        f"推力线高于估算重心约 {MOTOR['z'] - bal['z']:.0f} mm，加油门会压机头。电机前端朝下约 {bal['tilt']:.1f}°，让推力线穿过重心：",
        "电机十字座下面两颗螺丝各垫约 1.5 mm（2-3 片 M3 垫片），上面两颗不垫。试飞时平飞推满油门，仍低头就再加一片。",
        f"外侧挂架板离垂尾根部 {c['outer gusset to fin root']:.0f} mm。以后装方向舵舵机时，向内打舵不超过 {c['rudder inward throw limit deg']:.0f}°（遥控器 End Point 限位）。",
    ]
    y = 140
    for t in rows:
        label(pg, 18, y, t, 3.25)
        y += 6.4
    # pylon detail box
    frame(pg, 12, 168, 273, 32, WARM, 0, WARM)
    label(pg, 18, 176, "挂架做法（每台电机一套）", 4.2, ORANGE)
    for i, t in enumerate([
        "防火墙 FW：椴木板 50 × 100（实购 5×10 cm 原片，不用裁）。薄于 2 mm 就两片对粘。下沿伸进进气道尾端 22 mm，上沿高出板面 72 mm。",
        "两片三角板 PY 立在板面 Y75 与 Y105，长 105、后端高 72.5，后端顶住防火墙；顶上盖 PC（128 × 35）成闭合三角盒。热熔胶填角，纤维胶带 L 形包到防火墙背面。",
        "G2 碳杆后端、G4 横杆都顶住防火墙前面并点胶。电机十字座孔位按实物描，中心孔 Ø10 给后轴卡簧让位。",
    ]):
        label(pg, 18, 183 + i * 6, t, 3.1)


# ----------------------------------------------------------------------------
# Page 3: cut list on the spare board + firewall

def page_cut(doc, parts, cap_len, cap_w):
    pg = page(doc)
    heading(pg, 3, "第四张备用板下料    /    直接用尺画",
            "新增件都是直线形状，不需要再打印 1:1 纸样。下图按 900 × 500 板缩小，尺寸照右表在板上画线即可。")
    s, ox, oy = .2, 14, 40

    def f(u, v):
        return ox + u * s, oy + v * s
    frame(pg, ox, oy, 900 * s, 500 * s, GREY, .25)
    for k, p in parts.items():
        poly(pg, p, f, INK, .25, "FBE3E1" if k != "T3" else SOFT)
        c = p.centroid
        label(pg, *f(c.x - 10, c.y + 5), k, 2.5, RED, True)
    label(pg, *f(330, 330), "其余留作返工料", 3.4, GREY)
    x = 202
    rows = [
        ("NK 机腹龙骨 ×1", "长 555，后段高 25，前端高 12，"),
        ("", "前 135 斜削。粘在机腹中线 X5-560。"),
        ("NT 机头叠板 ×1", "把切好的机头 N 前 138 mm 描下来，"),
        ("", "叠粘在 N 上面，机头变 10 mm 厚。"),
        ("NB 电池侧板 ×2", "70 × 25，立在 NT 上 Y±20.5。"),
        ("PY 挂架三角板 ×4", "直角边 105 × 72.5，见第 2 页。"),
        ("PC 挂架顶盖 ×2", f"{cap_len} × {cap_w:.0f}，盖在一对 PY 斜边上。"),
        ("T3 试片 ×1", "100 × 40，先试热熔胶粘椴木与 PP。"),
        ("FW 防火墙 ×2", "椴木 50 × 100 原片，见左下图。"),
    ]
    y = 43
    for a, b in rows:
        if a:
            label(pg, x, y, a, 3.3, TEAL, True)
            y += 4.8
        label(pg, x, y, b, 2.8)
        y += 5.3
    # firewall drawing
    fx, fy, k = 16, 150, .5
    frame(pg, fx, fy, 50 * k, 100 * k, INK, .3, "E9C9A0")
    mz = FIREWALL["z1"] - MOTOR["z"]
    pg.draw_circle(point(fx + 25 * k, fy + mz * k), 5 * k * r2.PT, color=rgb(INK), width=.25 * r2.PT)
    pg.draw_circle(point(fx + 25 * k, fy + mz * k), 15 * k * r2.PT, color=rgb(GREY), width=.2 * r2.PT, dashes="[1 1] 0")
    line(pg, [(fx, fy + (FIREWALL["z1"] - PLATE_TOP) * k), (fx + 50 * k, fy + (FIREWALL["z1"] - PLATE_TOP) * k)], BLUE, .3, "[1 1] 0")
    for i, (t, c) in enumerate([("FW 后视（50 × 100）", TEAL), ("电机中心：左右居中，距上沿 35", INK),
                                ("中心孔 Ø10，十字座孔按实物描", INK), ("蓝虚线 = 板面高度（距上沿 72.5）", BLUE),
                                ("下沿伸进进气道 22，下方留通风口", INK), ("薄于 2 mm 就两片对粘", INK)]):
        label(pg, fx + 30, fy + 5 + i * 7, t, 2.9, c, c == TEAL)
    # carbon budget
    x, y = 130, 152
    label(pg, x, y, "碳杆分配（4 根 × 1 m，每刀留 2 mm）", 3.6, TEAL, True)
    for i, (rod, cuts, left) in enumerate(check_carbon()):
        txt = " + ".join(f"{n.split(' ')[0]} {l:g}" for n, l in cuts if l) + f"    余 {left:.0f}"
        label(pg, x, y + 7 + i * 6, f"{rod}:  {txt}", 3.0)
    label(pg, x, y + 34, "G4、G5、龙骨杆都用 R2 剩下的料头，", 3.0, GREY)
    label(pg, x, y + 40, "不用再买碳杆。到货若不是 1 m 长，先停下复核。", 3.0, GREY)


# ----------------------------------------------------------------------------
# Page 4: build order, balance and electrics

def page_steps(doc, bal):
    pg = page(doc)
    heading(pg, 4, "施工顺序    /    配平与电装",
            "在 R2 拼接步骤上插入以下动作。带 ★ 的是 R3 新增。所有通电检查都拆桨进行。")
    left = [
        ("1  纸样上先改", TEAL),
        ("★ A、B 纸样：把 X1040 处喷口竖边延长到中线，后面尾锥不要。", INK),
        ("★ C 纸样：E1 下沿中间开 15 × 12 缺口，给电池线穿过。", INK),
        ("2  切板、试片、拼 J0 / J1（同 R2）", TEAL),
        ("3  先装加强件，再装立体件", TEAL),
        ("G1 上 / G2 下（同 R2）。★ G5 上表面 X925，Y±115。", INK),
        ("★ NK 龙骨 + 550 碳杆粘在机腹中线，跨过 J1，纤维胶带包住底边。", INK),
        ("★ NT 叠板粘在机头上面；NB 两片侧板立在 NT 上。", INK),
        ("★ 进气道内侧壁尾端顶部开 3.5 mm 缺口，G4 从中穿过。", INK),
        ("4  座舱、进气道、垂尾（同 R2）", TEAL),
        ("5  挂架：FW + PY + PC，见第 2 页；G2、G4 顶住 FW", TEAL),
        ("6  舵机先装 4 只（副翼 + 升降）。方向舵先用胶带固定。", TEAL),
        ("7  机头保护", TEAL),
        ("前缘倒圆，贴一块实购 EVA 垫（30×10×10）当缓冲，", INK),
        ("再用纤维胶带从上到下包住机头前 40 mm。", INK),
    ]
    y = 42
    for t, c in left:
        label(pg, 14, y, t, 3.75 if c == TEAL else 3.2, c, c == TEAL)
        y += 6.6 if c == TEAL else 5.5
    right = [
        ("8  电装位置", TEAL),
        ("电池 X32-138（NB 两侧板之间，魔术贴 + 绑带）。", INK),
        ("两只 ESC 并排放座舱前段 X150-208，接收机 X≈300。", INK),
        ("活动盖 H 开 2-3 个通风孔。XT60 一分二在座舱内。", INK),
        ("电机线每根延长约 80 cm，在座舱内向后，X≈400 穿板进", INK),
        ("进气道，沿 G2 走到尾部再上到电机。三根线绞在一起。", INK),
        ("接线用手册第 6 页方案 B：左 ESC→CH3，右 ESC 拔红线", INK),
        ("→CH6，遥控器混控 CH3→CH6 100%。3 根 Y 线正好够。", INK),
        ("9  配平（最重要）", TEAL),
        (f"从原纸样机头向后量 {CG_TARGET} mm，在翼下左右对称做标记。", INK),
        (f"不加配重估计 X{bal['cg']:.0f}，偏后。机头 X{BALLAST_X} 处估需 {bal['ballast']:.0f} g。", RED),
        ("电池固定并断开，按飞行配置装齐，拆桨时在桨位放等重物。", INK),
        (f"两侧托住 X{CG_TARGET}，逐步调到平衡。固定配重后复测平衡点。", INK),
        (f"实测不在 X{CG_BAND[0]}-{CG_BAND[1]} 内不试飞。更换设备后重新配平。", RED),
        ("10  装桨前", TEAL),
        ("纸圆盘 Ø152 复核桨盘；两桨旋向相反、都向前推；", INK),
        ("失控保护设油门最低；首飞请有经验的飞手。", INK),
    ]
    y = 42
    for t, c in right:
        label(pg, 153, y, t, 3.75 if c == TEAL else 3.2, c, c == TEAL)
        y += 6.6 if c == TEAL else 5.5
    frame(pg, 12, 186, 273, 15, WARM, 0, WARM)
    label(pg, 18, 193, "需要补买：18AWG 硅胶线 红/黑/黄 各 2 m、3.5 mm 香蕉头 6 对、热缩管、热熔胶枪（家里有就不用）、M3 薄垫片。", 3.25, ORANGE)
    label(pg, 18, 198.5, "升降舵线若不够长，再买 2 根 30 cm 舵机延长线串接。其余全部用已购物料。", 3.25, ORANGE)


# ----------------------------------------------------------------------------

def report(bal, clear):
    print("== clearance (mm / deg)")
    for k, v in clear.items():
        print(f"  {k:42s} {v:7.1f}")
    print("== carbon")
    for rod, cuts, left in check_carbon():
        print(f"  {rod}: {[c for c in cuts if c[1]]} left {left:.0f}")
    foam_area = sum(area for _, area, _, _ in foam_items()) / 1e6
    print(f"== balance ({BOARD_G} g/sheet, {FOAM_RHO:.4f} kg/m2)")
    print(f"  installed foam: {foam_area:.4f} m2, {foam_area * FOAM_RHO * 1000:.1f} g")
    print(f"  measured equipment: {sum(item[1] for item in MEASURED):.1f} g")
    print(f"  R2 layout CG X{r2_reference():.0f}   NP X{NP_X:.0f}")
    print(f"  R3 no ballast: mass {bal['mass']:.1f} g, CG X{bal['cg']:.1f}")
    old_cg = (bal['mass'] * bal['cg'] + 40 * BALLAST_X) / (bal['mass'] + 40)
    print(f"  previous 40 g at X{BALLAST_X}: CG X{old_cg:.1f}")
    print(f"  ballast at X{BALLAST_X}: {bal['ballast']:.1f} g -> CG X{bal['trimmed_cg']:.1f}, AUW {bal['auw']:.1f} g, "
          f"{bal['wing_loading']:.1f} g/dm2, static margin {bal['margin']:.0f}% MAC")
    print(f"  CG height Z{bal['z']:.0f}, thrust tilt {bal['tilt']:.1f} deg nose-down")
    for rho in (0.22, 0.26, 0.30, 0.34, FOAM_RHO):
        b = balance(rho)
        print(f"    {rho * BOARD_AREA_M2 * 1000:.0f} g/sheet: no-ballast CG X{b['cg']:.1f}, ballast {b['ballast']:.1f} g, AUW {b['auw']:.1f} g")


def main():
    if "--np" in sys.argv:
        print("vortex lattice NP X", round(vlm_np(), 1))
    clear = check_clearance()
    bal = balance()
    report(bal, clear)
    assert CG_BAND[0] <= CG_TARGET <= CG_BAND[1] < NP_X - 30
    assert math.isclose(bal["trimmed_cg"], CG_TARGET)
    parts, cap_len, cap_w = board_d()
    doc = fitz.open()
    page_plan(doc, bal)
    page_side(doc, bal)
    page_cut(doc, parts, cap_len, cap_w)
    page_steps(doc, bal)
    out = HERE / "Su27-R3-guide.pdf"
    doc.subset_fonts()
    doc.save(out, garbage=4, deflate=True, no_new_id=True)
    with fitz.open(out) as d:
        assert len(d) == 4
        for i, name in [(0, "Su27-R3-plan.png"), (1, "Su27-R3-side.png"), (2, "Su27-R3-cut.png"), (3, "Su27-R3-steps.png")]:
            d[i].get_pixmap(matrix=fitz.Matrix(2.2, 2.2)).save(HERE / name)
    print("wrote", out.name, "+ 4 PNG")


if __name__ == "__main__":
    main()
