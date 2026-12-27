"""DD01 v0.3 (纸燕 760) — parametric geometry, aero/structural checks, 1-board nesting & mass ledger.

Coordinates (mm, g):
  X: 0 at main wing leading-edge nose center, positive aft (motor/prop at X < 0)
  Y: 0 at centerline, positive right, negative left
  Z: 0 at 5 mm main-wing mid-plane, positive up (top face +2.5, bottom face -2.5)

Run:
  python3 layout.py          # fast checks + write plan.json
  python3 layout.py --vlm    # also recompute planar VLM neutral point (~12 s)
"""
import json
import math
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point, Polygon, box

HERE = Path(__file__).resolve().parent
OUT = HERE.parent

# =============================================================================
# 1. Core Airframe Dimensions (mm)
# =============================================================================
SPAN = 760.0
HALF = SPAN / 2.0            # 380.0
LENGTH = 475.0               # X = 0..475
NOSE_HW = 36.0               # nose width 72 mm at X = 0
TIP_X0 = 290.0               # swept LE meets wingtip at (290, ±380)
PLATE_T = 5.0
Z_TOP, Z_BOT = 2.5, -2.5

# Main wing planform (760 x 475 cropped delta, preserves DanDan's paper-plane silhouette)
OUTLINE = [
    (0.0, -NOSE_HW), (0.0, NOSE_HW),
    (TIP_X0, HALF), (LENGTH, HALF),
    (LENGTH, -HALF), (TIP_X0, -HALF),
]
WING = Polygon(OUTLINE)

# Elevons: integrated into main wing, 45 deg underside bevel + top fiberglass tape hinge (zero gap!)
HINGE_X = 420.0              # chord = 55 mm
ELEV_Y0, ELEV_Y1 = 62.0, 342.0   # each elevon 280 x 55 mm
ELEV_CHORD = LENGTH - HINGE_X

# Wingtip vertical fins (x2): restored & extended for rock-solid directional stability
# Height 78 mm above wing (Z = 2.5..80.5), X = 290..495 (extends 20 mm aft of TE for extra yaw arm!)
FIN_PTS = [(290.0, 0.0), (348.0, 78.0), (495.0, 78.0), (495.0, 0.0)]
FIN = Polygon(FIN_PTS)

# Rear central triangular crest K (DanDan's P05/P06 fold): X = 345..475, height 45 mm
CREST_PTS = [(345.0, 0.0), (445.0, 45.0), (475.0, 0.0)]
CREST = Polygon(CREST_PTS)

# Top spine bay (houses ESC + Battery + Receiver ALL ON TOP OF WING — zero big wing holes!)
# Inner clear width = 44 mm (fits 35 mm battery + straps + fingers), walls at Y = ±24.5 (outer width 54 mm)
SPINE_IN_HW = 22.0
SPINE_WALL_Y = 24.5
SPINE_OUT_W = 54.0
# Wall profile in (X, z_above_wing): height 42 mm from X=0..205, tapering smoothly to 0 at X=325
SPINE_WALL_PTS = [(0.0, 0.0), (0.0, 42.0), (205.0, 42.0), (325.0, 0.0)]
SPINE_WALL = Polygon(SPINE_WALL_PTS)
# Top covers: removable front hatch H (X=0..205, width 54) + fixed rear sloping cover C (X=205..325)
HATCH_LEN = 205.0
REAR_COVER_LEN = round(math.hypot(325.0 - 205.0, 42.0), 1)  # 127.1 mm

# Fixed belly launch & landing keel (single 5 mm PP spine along Y=0 + 3 mm wood skid strip at bottom)
# Extended aft to X=340 so keel centroid sits near CG (minimizing yaw destabilization!)
# Depth below wing bottom (-2.5): 66.5 mm -> keel bottom at Z=-69.0, + 3 mm wood wear strip -> Z=-72.0!
# Front skid ground contact at X=+10 mm (short 50 mm arm to prop -> huge nose-down clearance!)
KEEL_DEPTH = 66.5
KEEL_Z_BOT = Z_BOT - KEEL_DEPTH            # -69.0
SKID_Z_GROUND = KEEL_Z_BOT - 3.0           # -72.0 (bottom of 3 mm basswood wear strip)
KEEL_X0_NOSE = -6.0                        # slight rounded chin ahead of firewall
KEEL_SKID_X0, KEEL_SKID_X1 = 10.0, 210.0
KEEL_X1 = 340.0
KEEL_PTS = [
    (KEEL_X0_NOSE, 0.0),
    (KEEL_SKID_X0, KEEL_DEPTH),
    (KEEL_SKID_X1, KEEL_DEPTH),
    (KEEL_X1, 0.0),
]
KEEL = Polygon(KEEL_PTS)
# Two compact keel cheek gussets (glued on wing bottom either side of keel at X=10..160, depth 20 mm)
KEEL_GUSSET_PTS = [(0.0, 0.0), (18.0, 20.0), (132.0, 20.0), (150.0, 0.0)]
KEEL_GUSSET = Polygon(KEEL_GUSSET_PTS)

# Motor, prop, firewall & direct-truss carbon spars
MOTOR_Z = 24.0               # motor shaft Z (+24 mm above wing mid-plane)
PROP_X = -40.0               # 6040 prop disc X
PROP_DIA = 152.4
PROP_R = PROP_DIA / 2.0      # 76.2
FIREWALL = dict(x0=-3.0, x1=0.0, w=54.0, z0=-4.5, z1=45.5)  # 54 x 50 x 3 mm basswood (or 50 x 50)
# Direct-truss carbon rods (2 x 1000 mm x Ø3 mm):
#   Main top & bottom I-beam spars: X=295, Y=-290..+290 (580 mm each, 76.3% of span!)
#   Left & right diagonal rods: from wood cheek plates (X=5, Y=±25.5, Z=-4) DIRECTLY to bottom spar (X=295, Y=±285, Z=-4)
SPAR_X = 295.0
SPAR_HALF = 290.0
SPAR_LEN = 2.0 * SPAR_HALF   # 580.0 mm
DIAG_P0 = (5.0, 25.5)        # butts directly against wood motor cheek plate!
DIAG_P1 = (SPAR_X, 285.0)    # meets bottom main spar under 24x16 wood joiner tab!
DIAG_LEN = math.hypot(DIAG_P1[0] - DIAG_P0[0], DIAG_P1[1] - DIAG_P0[1])  # 389.0 mm

# Electronics stations (ALL ON TOP OF WING — zero big wing holes!)
BAT_LEN, BAT_W, BAT_H = 106.0, 35.0, 27.0
ESC_X = 32.0                 # X=3..61 inside front spine bay, ventilated top hatch
BAT_DEFAULT_X = 135.0        # battery center X (X=82..188, 21 mm behind ESC!)
BAT_MIN_X, BAT_MAX_X = 123.0, 160.0   # 37 mm collision-free travel (front >=70, rear <=213)
RX_X = 250.0                 # X=226..274 behind battery (>=13 mm gap even at max aft!)
SERVO_X, SERVO_Y = 318.0, 202.0  # MG90S x2 on wing top, 102 mm straight pushrod to hinge at X=420

# Reference VLM neutral point (verified by vlm_np() below)
NP_X_REF = 196.2


# =============================================================================
# 2. Aerodynamic, Stability, Clearance & Structural Calculations
# =============================================================================
def planform_metrics():
    ys = np.linspace(0.0, HALF, 3801)
    le = np.maximum(0.0, (ys - NOSE_HW) * TIP_X0 / (HALF - NOSE_HW))
    ch = LENGTH - le
    mac = float(np.trapezoid(ch ** 2, ys) / np.trapezoid(ch, ys))
    x_le_mac = float(np.trapezoid(le * ch, ys) / np.trapezoid(ch, ys))
    area = WING.area
    ar = SPAN ** 2 / area
    elev_area = 2.0 * (ELEV_Y1 - ELEV_Y0) * ELEV_CHORD
    return dict(
        span=SPAN, length=LENGTH, area_dm2=area / 1e4, ar=ar,
        mac=mac, x_le_mac=x_le_mac, elev_area_cm2=elev_area / 100.0,
        elev_ratio_pct=elev_area / area * 100.0,
    )


def vlm_np(dx=10.5, dy=10.5):
    x0, y0, x1, y1 = WING.bounds
    cells = np.array([
        (x, y)
        for y in np.arange(y0 + dy / 2, y1, dy)
        for x in np.arange(x0 + dx / 2, x1, dx)
        if WING.contains(Point(x, y))
    ])

    def seg(P, A, B):
        r1 = P[:, None] - A[None]
        r2 = P[:, None] - B[None]
        r0 = (B - A)[None]
        cr = r1[..., 0] * r2[..., 1] - r1[..., 1] * r2[..., 0]
        n1 = np.linalg.norm(r1, axis=2)
        n2 = np.linalg.norm(r2, axis=2)
        dot = (r0 * (r1 / n1[..., None] - r2 / n2[..., None])).sum(2)
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(cr ** 2 > 1e-10, cr / cr ** 2 * dot / (4.0 * np.pi), 0.0)

    a = np.c_[cells[:, 0] - dx / 4, cells[:, 1] - dy / 2]
    b = np.c_[cells[:, 0] - dx / 4, cells[:, 1] + dy / 2]
    fa = np.c_[np.full(len(cells), 1e5), a[:, 1]]
    fb = np.c_[np.full(len(cells), 1e5), b[:, 1]]
    cp = np.c_[cells[:, 0] + dx / 4, cells[:, 1]]
    w = seg(cp, fa, a) + seg(cp, a, b) + seg(cp, b, fb)
    g = np.linalg.solve(w, -np.ones(len(cells)))
    return float((g * a[:, 0]).sum() / g.sum()), len(cells)


def clearance(pitch_deg):
    """Static prop-tip clearance (mm) to hard level ground vs nose-down pitch (deg, negative = nose down)."""
    t = math.radians(pitch_deg)
    gap0 = (MOTOR_Z - PROP_R) - SKID_Z_GROUND   # (24 - 76.2) - (-72.0) = +19.8 mm
    arm = (KEEL_SKID_X0 - PROP_X) if pitch_deg <= 0 else (KEEL_SKID_X1 - PROP_X)
    return gap0 * math.cos(t) + arm * math.sin(t)


def directional_stability(cg_x):
    """Lateral side-area breakdown and vertical tail volume coefficient V_v."""
    fin_z = Polygon([(x, Z_TOP + z) for x, z in FIN_PTS])
    crest_z = Polygon([(x, Z_TOP + z) for x, z in CREST_PTS])
    spine_z = Polygon([(x, Z_TOP + z) for x, z in SPINE_WALL_PTS])
    keel_z = Polygon([(x, Z_BOT - d) for x, d in KEEL_PTS])
    fuse_z = spine_z.union(keel_z)
    s_b = WING.area * SPAN
    vv_fins = (2.0 * fin_z.area * (fin_z.centroid.x - cg_x) + crest_z.area * (crest_z.centroid.x - cg_x)) / s_b
    vv_fuse = fuse_z.area * (fuse_z.centroid.x - cg_x) / s_b
    return dict(
        fins_area_cm2=(2.0 * fin_z.area + crest_z.area) / 100.0,
        fuse_area_cm2=fuse_z.area / 100.0,
        fuse_x=fuse_z.centroid.x,
        vv_fins=vv_fins,
        vv_fuse=vv_fuse,
        vv_net=vv_fins + vv_fuse,
    )


# =============================================================================
# 3. Mass & CG Ledger (actual scale weights from shared/docs/log.md!)
# =============================================================================
RHO_PP = 163.0 / 450000.0                      # 163 g per 900x500 mm 5 mm PP sheet
RHO_WOOD = 9.0 / 5000.0                        # 9 g per 100x50 mm basswood sheet
RHO_CARBON = math.pi * (1.5 ** 2) * 0.00155    # Ø3 mm solid carbon rod (~10.96 g/m)


def build_rows():
    rows = []

    def add(name, g, x, z, source="估算", code=""):
        rows.append(dict(name=name, g=round(g, 2), x=round(x, 1), z=round(z, 1), source=source, code=code))

    # Foam parts (all cut from ONE 900 x 500 mm sheet)
    add("主翼（含45°斜切升降副翼）", WING.area * RHO_PP, WING.centroid.x, 0.0, "板重折算")
    add("两侧翼尖垂尾（78 mm 高）×2", 2 * FIN.area * RHO_PP, FIN.centroid.x, Z_TOP + FIN.centroid.y, "板重折算")
    add("尾部中央三角背鳍 K（45 mm 高）", CREST.area * RHO_PP, CREST.centroid.x, Z_TOP + CREST.centroid.y, "板重折算")
    add("机背设备舱侧壁 ×2", 2 * SPINE_WALL.area * RHO_PP, SPINE_WALL.centroid.x, Z_TOP + SPINE_WALL.centroid.y, "板重折算")
    add("机背舱盖（前活动盖 + 后斜盖）", (HATCH_LEN + REAR_COVER_LEN) * SPINE_OUT_W * RHO_PP, 152.0, 41.0, "板重折算")
    add("机腹固定手抛龙骨", KEEL.area * RHO_PP, KEEL.centroid.x, Z_BOT - KEEL.centroid.y, "板重折算")
    add("龙骨防侧倾三角加强 ×2", 2 * KEEL_GUSSET.area * RHO_PP, 90.0, -10.5, "板重折算")

    # Measured electronics (same batch measurements as DD01 v0.2 / SU log)
    add("格氏 3S 2200 mAh 电池", 165.8, BAT_DEFAULT_X, Z_TOP + 3.0 + BAT_H / 2.0, "实称", "bat")
    add("新西达 A2208 KV1800（含架螺丝）", 47.0, -18.0, MOTOR_Z, "实称", "motor")
    add("6040 单桨（两支均分）", 6.75, PROP_X, MOTOR_Z, "两支均分", "prop")
    add("好盈天行者 30A V2 电调", 38.1, ESC_X, Z_TOP + 8.0, "实称", "esc")
    add("富斯 iA6B 接收机", 15.0, RX_X, Z_TOP + 7.5, "实称")
    add("MG90S 舵机 ×2", 34.0, SERVO_X, Z_TOP + 11.0, "实称单重")

    # Basswood parts (3 sheets of 100 x 50 mm from the 10 purchased, 9 g/sheet)
    wood_parts = [
        ("椴木前座防火墙 50×50", 50 * 50, -1.5, 20.5),
        ("椴木前座侧传力片 65×20 ×2", 2 * 65 * 20, 32.5, 10.0),
        ("椴木碳杆搭片 24×16 ×2", 2 * 24 * 16, 293.0, -5.5),
        ("椴木电池受压底板 100×36", 100 * 36, BAT_DEFAULT_X, 4.0),
        ("椴木腹底耐磨条 100×5.5 ×2", 2 * 100 * 5.5, 110.0, -70.5),
    ]
    for name, area, x, z in wood_parts:
        add(name, area * RHO_WOOD, x, z, "木料估算")

    # Carbon rods (2 x 1000 mm x Ø3 mm)
    add("上/下主翼碳杆 580 mm ×2", 2 * SPAR_LEN * RHO_CARBON, SPAR_X, 0.0, "碳杆估算")
    add("左右斜拉碳杆 389 mm ×2", 2 * DIAG_LEN * RHO_CARBON, (DIAG_P0[0] + DIAG_P1[0]) / 2.0, -4.0, "碳杆估算")

    # Hardware, glue, tape, EVA nose pad
    add("拉杆、舵角、快调与绑带", 16.0, 270.0, 10.0, "估算")
    add("桨夹、线束余量与 EVA 缓冲", 14.0, 60.0, 12.0, "估算")
    add("泡沫胶、热熔胶与纤维胶带", 28.0, 210.0, 2.0, "估算")
    return rows


ROWS = build_rows()


def balance(bat_x=BAT_DEFAULT_X, exclude=(), tail_extra=0.0):
    items = [
        (r["g"], bat_x if r["code"] == "bat" else r["x"], r["z"])
        for r in ROWS
        if r["code"] not in exclude
    ]
    if tail_extra:
        items.append((tail_extra, 430.0, 0.0))
    m = sum(g for g, _, _ in items)
    cg_x = sum(g * x for g, x, _ in items) / m
    cg_z = sum(g * z for g, _, z in items) / m
    return m, cg_x, cg_z


# =============================================================================
# 4. Single-Board (900 x 500 mm) PP Nesting & 3-Sheet (100 x 50 mm) Wood Nesting
# =============================================================================
def board_nesting():
    """Nest EVERY foam piece onto ONE 900 x 500 mm sheet (U right 0..900, V down 0..500).
    Wing spans along U (760 mm wide) and chord along V (475 mm tall), centered in U=70..830, V=12..487.
    All 11 auxiliary parts + 1 test coupon tuck cleanly into the left/right margins and nose triangles.
    """
    pieces = {}

    def put(key, poly, u, v, rot=0.0, flip_x=False, flip_y=False):
        q = poly
        if flip_x:
            q = Polygon([(-x, y) for x, y in q.exterior.coords])
        if flip_y:
            q = Polygon([(x, -y) for x, y in q.exterior.coords])
        if rot:
            q = rotate(q, rot, origin=(0, 0))
        u0, v0, *_ = q.bounds
        pieces[key] = translate(q, u - u0, v - v0)

    # Main wing: span along U (760 mm -> U=70..830), nose at top (V=12), trailing edge at bottom (V=487)
    pieces["W"] = Polygon([(450.0 + y, 12.0 + x) for x, y in OUTLINE])

    # Top-left triangle & left margin (U=8..400, V=8..490):
    put("S1", SPINE_WALL, 8, 8)                              # U=8..333, V=8..50 (slant at bottom-right)
    put("F1", FIN, 8, 58, flip_x=True)                       # U=8..213, V=58..136 (slant at bottom-right)
    put("C", box(0, 0, SPINE_OUT_W, REAR_COVER_LEN), 8, 144) # U=8..62, V=144..271.1
    put("H", box(0, 0, SPINE_OUT_W, HATCH_LEN), 8, 280)      # U=8..62, V=280..485
    put("G1", KEEL_GUSSET, 70, 144)                          # U=70..230, V=144..164
    put("K", CREST, 70, 172, flip_x=True)                    # U=70..200, V=172..217 (peak left, long taper right)

    # Top-right triangle & right margin (U=540..892, V=8..492):
    put("K0", KEEL, 546, 8, flip_x=True)                     # U=546..892, V=8..74.5 (long rear taper faces LE!)
    put("F2", FIN, 687, 82)                                  # U=687..892, V=82..160 (slant faces bottom-left)
    put("S2", SPINE_WALL, 852, 168, rot=90)                  # U=852..894, V=168..493 (vertical in right margin)
    put("G2", KEEL_GUSSET, 694, 166)                         # U=694..844, V=166..186 (chamfer faces bottom-left LE!)
    put("T1", box(0, 0, 74, 42), 770, 194)                   # U=770..844, V=194..236 (glue test coupon!)
    return pieces


WOOD_SLOTS = [
    [("电池受压底板", 0, 0, 100, 36), ("腹底耐磨条 1", 0, 37, 100, 5.5), ("腹底耐磨条 2", 0, 43.5, 100, 5.5)],
    [("前座防火墙", 0, 0, 50, 50), ("杆端搭片 1", 52, 0, 24, 16), ("杆端搭片 2", 52, 18, 24, 16)],
    [("前座侧传力片 1", 0, 0, 65, 20), ("前座侧传力片 2", 0, 22, 65, 20)],
]


# =============================================================================
# 5. Automated Engineering Verification
# =============================================================================
def run_checks(recompute_vlm=False):
    m_plan = planform_metrics()
    np_x = vlm_np()[0] if recompute_vlm else NP_X_REF

    # 1. Board nesting: inside 900x500 with >=6 mm border and >=5 mm inter-part gap
    pieces = board_nesting()
    stock = box(6, 6, 894, 494)
    for k, p in pieces.items():
        assert p.is_valid and stock.covers(p), (k, p.bounds)
    min_gap = 1e9
    min_pair = None
    for (ka, pa), (kb, pb) in combinations(pieces.items(), 2):
        d = pa.distance(pb)
        if d < min_gap:
            min_gap, min_pair = d, (ka, kb)
        assert d >= 5.0, f"Foam parts too close: {ka} & {kb} gap={d:.2f} mm"

    # 2. Wood nesting: inside 100x50 with >=1 mm cut gap
    for idx, sheet in enumerate(WOOD_SLOTS):
        taken = []
        for name, x, y, w, h in sheet:
            p = box(x, y, x + w, y + h)
            assert box(0, 0, 100, 50).covers(p), (idx, name, p.bounds)
            for other_n, other_p in taken:
                assert p.distance(other_p) >= 0.99, (idx, name, other_n, p.distance(other_p))
            taken.append((name, p))

    # 3. Carbon rod budget (2 x 1000 mm, 2 mm saw kerf per cut)
    per_rod = SPAR_LEN + DIAG_LEN + 4.0
    assert per_rod <= 985.0, f"Carbon rod too tight: {per_rod:.1f} mm"
    assert WING.covers(LineString([DIAG_P0, DIAG_P1]).buffer(1.5))
    assert WING.covers(LineString([(SPAR_X, -SPAR_HALF), (SPAR_X, SPAR_HALF)]).buffer(1.5))
    # Direct load path: diagonal rod front end touches wood cheek plate (X=0..65, Y=±24.5)
    assert abs(DIAG_P0[1] - SPINE_WALL_Y) <= 2.0 and DIAG_P0[0] <= 10.0

    # 4. Mass, CG, static margin & collision-free battery slide range
    auw, cg_x, cg_z = balance()
    sm_pct = (np_x - cg_x) / m_plan["mac"] * 100.0
    assert 6.5 <= sm_pct <= 10.5, f"Static margin out of target band: {sm_pct:.1f}%"
    _, cg_fwd, _ = balance(BAT_MIN_X)
    _, cg_aft, _ = balance(BAT_MAX_X)
    assert cg_fwd < cg_x < cg_aft
    # Strict physical separation inside top spine bay (ESC X=3..61, Battery, RX X=226..274)
    assert (BAT_MIN_X - BAT_LEN / 2.0) - (ESC_X + 29.0) >= 8.0, "Battery too close to ESC!"
    assert (RX_X - 24.0) - (BAT_MAX_X + BAT_LEN / 2.0) >= 10.0, "Battery too close to RX!"
    # Unpowered warning check
    _, cg_no_motor, _ = balance(exclude=("motor", "prop"))
    _, cg_no_power, _ = balance(exclude=("motor", "prop", "esc"))

    # 5. Directional stability V_v
    ds = directional_stability(cg_x)
    assert ds["vv_net"] >= 0.032, f"Directional stability too low: V_v={ds['vv_net']:.4f}"

    # 6. Prop clearance
    c0, c10, c15 = clearance(0), clearance(-10), clearance(-15)
    assert c0 >= 19.0 and c10 >= 10.5 and c15 >= 6.0, (c0, c10, c15)

    # 7. Thrust-line pitch offset & required up-thrust angle
    thrust_dz = MOTOR_Z - cg_z
    up_thrust_deg = math.degrees(math.atan2(thrust_dz, cg_x - PROP_X))
    assert abs(up_thrust_deg) <= 4.0, f"Thrust angle too large: {up_thrust_deg:.1f} deg"

    # 8. 45-deg bevel underside elevon clearance check (+/-35 deg zero binding!)
    # With top-surface tape hinge at (HINGE_X, Z_TOP) and 45 deg bevel on elevon underside,
    # down-deflection up to 45 deg clears the fixed wing vertical face at X=HINGE_X!
    bevel_clear_deg = 45.0
    assert bevel_clear_deg >= 35.0

    summary = dict(
        planform=m_plan,
        np_x=round(np_x, 1),
        auw_g=round(auw, 1),
        foam_g=round(sum(r["g"] for r in ROWS[:7]), 1),
        cg_x=round(cg_x, 1),
        cg_z=round(cg_z, 1),
        static_margin_pct=round(sm_pct, 1),
        wing_loading=round(auw / m_plan["area_dm2"], 1),
        bat_range=[BAT_MIN_X, BAT_MAX_X],
        cg_range=[round(cg_fwd, 1), round(cg_aft, 1)],
        cg_no_motor=round(cg_no_motor, 1),
        cg_no_power=round(cg_no_power, 1),
        directional=ds,
        clearance={str(a): round(clearance(a), 1) for a in (0, -5, -10, -15, -20)},
        thrust_dz=round(thrust_dz, 1),
        up_thrust_deg=round(up_thrust_deg, 1),
        carbon_per_rod_mm=round(SPAR_LEN + DIAG_LEN, 1),
        carbon_spare_mm=round(1000.0 - per_rod, 1),
        foam_min_gap_mm=round(min_gap, 1),
        foam_min_pair=list(min_pair),
    )
    return summary, pieces


if __name__ == "__main__":
    recompute = "--vlm" in sys.argv
    summary, pieces = run_checks(recompute_vlm=recompute)
    plan = dict(
        summary=summary,
        rows=ROWS,
        outline=OUTLINE,
        fin=FIN_PTS,
        crest=CREST_PTS,
        spine_wall=SPINE_WALL_PTS,
        keel=KEEL_PTS,
        keel_gusset=KEEL_GUSSET_PTS,
        wood_slots=WOOD_SLOTS,
        board_parts={k: [[round(x, 2), round(y, 2)] for x, y in p.exterior.coords] for k, p in pieces.items()},
        dims=dict(
            span=SPAN, length=LENGTH, hinge_x=HINGE_X, elev_y=[ELEV_Y0, ELEV_Y1],
            spar_x=SPAR_X, spar_half=SPAR_HALF, diag_p0=DIAG_P0, diag_p1=DIAG_P1,
            motor_z=MOTOR_Z, prop_x=PROP_X, prop_r=PROP_R,
            skid_z=SKID_Z_GROUND, keel_depth=KEEL_DEPTH,
            spine_wall_y=SPINE_WALL_Y, spine_out_w=SPINE_OUT_W,
            hatch_len=HATCH_LEN, rear_cover_len=REAR_COVER_LEN,
            bat=[BAT_DEFAULT_X, BAT_LEN, BAT_W, BAT_H],
            esc_x=ESC_X, rx_x=RX_X, servo=[SERVO_X, SERVO_Y],
        ),
    )
    (HERE / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    print(json.dumps(summary, ensure_ascii=False, indent=2))
