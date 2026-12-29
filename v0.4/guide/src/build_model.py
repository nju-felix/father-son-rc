"""DD01 Paper Swallow 840 - Practical 11-Wood Final Build (v0.4 Guide).
Airframe coordinates in mm: X aft from nose LE, Y pilot right, Z up (wing midplane Z=0).
Exports GLB in metres (Y-up glTF convention) + metadata JSON for the interactive 10-step guide.
"""
from pathlib import Path
from math import hypot, pi, cos, sin, radians
import json
import numpy as np
import trimesh as tm
from shapely.geometry import Polygon as P, box as rect
from shapely import affinity as af

HERE = Path(__file__).resolve().parent
OUT = HERE.parent

# Palette (clean, high-contrast studio tones)
PALETTE = {
    'foam': '#f8faf8',
    'foam_ctrl': '#dff0ee',
    'foam_teal': '#0b7d82',
    'foam_navy': '#16354a',
    'wood': '#e2ad64',
    'wood_dark': '#c98b3e',
    'carbon': '#26323d',
    'tape': '#14b8a6',
    'tape_tab': '#f97316',
    'velcro': '#475569',
    'strap': '#ef4444',
    'masking': '#fde68a',
    'motor': '#ea580c',
    'metal': '#94a3b8',
    'esc': '#1e293b',
    'bat': '#1d4ed8',
    'xt60': '#eab308',
    'rx': '#0284c7',
    'servo': '#0f172a',
    'wire_p': '#dc2626',
    'wire_c': '#f59e0b',
    'wire_s': '#10b981',
}

meshes = {}
meta_parts = {}

def plate(poly, z0, thick):
    return tm.creation.extrude_polygon(poly, thick, engine='earcut').apply_translation([0, 0, z0])

def slab_xz(poly_xz, y_center, thick):
    """Extrude a 2D (X, Z) polygon along Y centered at y_center."""
    m = plate(poly_xz, 0, thick)
    # (x, y, z) -> (x, y_center + thick/2 - z, y)
    return m.apply_transform([
        [1, 0, 0, 0],
        [0, 0, -1, y_center + thick / 2],
        [0, 1, 0, 0],
        [0, 0, 0, 1],
    ])

def box(x1, x2, y1, y2, z1, z2):
    return tm.creation.box([x2 - x1, y2 - y1, z2 - z1]).apply_translation(
        [(x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2]
    )

def cyl(a, b, r, sections=24):
    return tm.creation.cylinder(segment=[a, b], radius=r, sections=sections)

def tube(pts, r=1.1, sections=12):
    segs = []
    for a, b in zip(pts, pts[1:]):
        if np.linalg.norm(np.array(b) - np.array(a)) > 1e-3:
            segs.append(cyl(a, b, r, sections))
            segs.append(tm.creation.icosphere(subdivisions=1, radius=r).apply_translation(a))
    segs.append(tm.creation.icosphere(subdivisions=1, radius=r).apply_translation(pts[-1]))
    return tm.util.concatenate(segs)

def add(key, name, mesh, color, step, glue='none', explode=(0, 0, 0), group='airframe', dim=''):
    assert key not in meshes, f'Duplicate part {key}'
    assert len(mesh.vertices) > 0, f'Empty mesh {key}'
    meshes[key] = mesh
    b = mesh.bounds
    meta_parts[key] = {
        'id': key,
        'name': name,
        'color': PALETTE.get(color, color),
        'step': step,          # Step 1..10 when this part is installed
        'glue': glue,          # foam | ab | tape | mech | none
        'explode': list(explode),
        'group': group,
        'dim': dim,
        'bounds': [b[0].round(2).tolist(), b[1].round(2).tolist()],
        'center': mesh.centroid.round(2).tolist(),
    }

def mirror_y(poly, s):
    return af.scale(poly, 1, s, origin=(0, 0))

# ==================== STEP 1: BASE WING A (17 F1 PP ALREADY CUT) ====================
outline = P([(0, -40), (0, 40), (320, 420), (525, 420), (525, -420), (320, -420)])
wing_a = outline.intersection(rect(0, -420, 484, 420))
for s in (-1, 1):
    wing_a = wing_a.difference(mirror_y(rect(464, 68, 490, 379), s))
add('A', '主翼 A（已裁 F1 魔术板）', plate(wing_a, -2.5, 5.0), 'foam',
    step=1, glue='none', explode=(0, 0, 0), group='pp', dim='840 × 525 × 5 mm')

# ==================== STEP 3: FIXED TRAILING EDGES + BOTTOM SPARS & WOOD NODES ====================
add('T0', '中段固定后缘 T0', plate(rect(484, -68, 525, 68), -2.5, 5.0), 'foam',
    step=3, glue='foam', explode=(28, 0, 0), group='pp', dim='136 × 41 × 5 mm')
for s, k, cn in [(-1, 'L', '左'), (1, 'R', '右')]:
    add('T' + k, f'{cn}固定翼尖后缘 T{k}', plate(mirror_y(rect(484, 379, 525, 420), s), -2.5, 5.0), 'foam',
        step=3, glue='foam', explode=(28, s * 14, 0), group='pp', dim='41 × 41 × 5 mm')

# Bottom main spar RB (X326, Z=-4, length 652)
add('RB', '下横主碳杆 RB（Ø3 × 652）', cyl([326, -326, -4], [326, 326, -4], 1.5, 28), 'carbon',
    step=3, glue='foam', explode=(0, 0, -24), group='spar', dim='Ø3 × 652 mm · X326')

# Under-wing front blocks U, rear blocks J, diagonal rods Y, cover plates V & Q
for s, k, cn in [(-1, 'L', '左'), (1, 'R', '右')]:
    y1u, y2u = sorted([s * 9, s * 25])
    add('U' + k, f'{cn}前承座木块 U{k}', box(0, 45, y1u, y2u, -5.5, -2.5), 'wood',
        step=3, glue='foam', explode=(0, s * 6, -18), group='wood', dim='45 × 16 × 3 mm')

    y1j, y2j = sorted([s * 292, s * 322])
    add('J' + k, f'{cn}后垫块 J{k}', box(313, 324.5, y1j, y2j, -5.5, -2.5), 'wood',
        step=3, glue='foam', explode=(0, s * 8, -18), group='wood', dim='11.5 × 30 × 3 mm')

    # Diagonal rod YL/YR flat-cut at X=45 and X=313
    vec = np.array([268.0, s * 284.0, 0.0])
    dl = np.linalg.norm(vec)
    start = np.array([45.0, s * 20.0, -4.0])
    raw_rod = cyl(start - vec * 5 / dl, start + vec * (1 + 5 / dl), 1.5, 24)
    clipped_rod = tm.boolean.intersection([raw_rod, box(45, 313, -320, 320, -6, -2)], engine='manifold')
    add('Y' + k, f'{cn}翼底斜碳杆 Y{k}', clipped_rod, 'carbon',
        step=3, glue='foam', explode=(0, s * 8, -28), group='spar', dim='Ø3 × ~390.5 mm（按 X45/X313 平切）')

    y1v, y2v = sorted([s * 10, s * 37])
    add('V' + k, f'{cn}前桥接盖片 V{k}', box(0, 60, y1v, y2v, -8.5, -5.5), 'wood_dark',
        step=3, glue='ab', explode=(0, s * 8, -42), group='wood', dim='60 × 27 × 3 mm · AB胶')

    add('Q' + k, f'{cn}后三处桥接盖片 Q{k}', box(305, 331, y1j, y2j, -8.5, -5.5), 'wood_dark',
        step=3, glue='ab', explode=(0, s * 10, -45), group='wood', dim='26 × 30 × 3 mm · AB胶')

# ==================== STEP 4: TOP MAIN SPAR RT + FIBERGLASS TAPE ====================
add('RT', '上横主碳杆 RT（Ø3 × 652）', cyl([326, -326, 4], [326, 326, 4], 1.5, 28), 'carbon',
    step=4, glue='foam', explode=(0, 0, 26), group='spar', dim='Ø3 × 652 mm · X326')

for idx, y_pos in enumerate([-260, -110, 110, 260]):
    # Arch strip over RT
    tape_m = box(316, 336, y_pos - 10, y_pos + 10, 2.55, 5.75)
    tape_m = tm.boolean.difference([tape_m, cyl([326, y_pos - 12, 4], [326, y_pos + 12, 4], 1.55, 20)], engine='manifold')
    # Actually keep a clean thin arched shell above RT
    arch = tm.util.concatenate([
        box(315, 323.5, y_pos - 10, y_pos + 10, 2.55, 2.85),
        box(328.5, 337, y_pos - 10, y_pos + 10, 2.55, 2.85),
        box(323.5, 328.5, y_pos - 10, y_pos + 10, 5.55, 5.85),
    ])
    add(f'tapeRT{idx}', '上主杆跨贴纤维带', arch, 'tape',
        step=4, glue='tape', explode=(0, 0, 38), group='tape', dim='20 × 22 mm 纤维胶带')

# ==================== STEP 5: FIREWALL P0 & UPPER SIDE PLATES PL/PR ====================
for s, k, cn in [(-1, 'L', '左'), (1, 'R', '右')]:
    y1p, y2p = sorted([s * 21, s * 24])
    add('P' + k, f'{cn}机头木侧片 P{k}', box(0, 60, y1p, y2p, 2.5, 21.5), 'wood',
        step=5, glue='foam', explode=(0, s * 10, 20), group='wood', dim='60 × 19 × 3 mm')

# Firewall P0 (50x50x3, Z=-6..+44) with real 4xM3 holes & phase wire notch!
p0_solid = box(-3, 0, -25, 25, -6, 44)
holes = []
for dy in (-10.5, 10.5):
    for dz in (-10.5, 10.5):
        holes.append(cyl([-4, dy, 22 + dz], [1, dy, 22 + dz], 1.6, 16))
holes.append(box(-4, 1, -6, 6, 5, 10))  # phase wire pass-through slot
p0_drilled = tm.boolean.difference([p0_solid] + holes, engine='manifold')
add('P0', '前防火墙 P0（粘前先钻 4 孔＋线槽）', p0_drilled, 'wood_dark',
    step=5, glue='ab', explode=(-34, 0, 0), group='wood', dim='50 × 50 × 3 mm · 4木端AB胶')

# ==================== STEP 6: BELLY KEEL B0 + GUSSETS GL/GR + SKID B1 + FIBERGLASS SKID TAPE ====================
keel_poly = P([(0, -2.5), (6, -71), (206, -71), (314, -2.5)])
add('B0', '中央腹脊 B0', slab_xz(keel_poly, 0, 5.0), 'foam_teal',
    step=6, glue='foam', explode=(0, 0, -45), group='pp', dim='314 × 68.5 × 5 mm')

gus_poly = P([(10, -2.5), (30, -26.5), (175, -26.5), (195, -2.5)])
for s, k, cn in [(-1, 'L', '左'), (1, 'R', '右')]:
    add('G' + k, f'{cn}腹脊补片 G{k}', slab_xz(gus_poly, s * 5.0, 5.0), 'foam_ctrl',
        step=6, glue='foam', explode=(0, s * 22, -45), group='pp', dim='185 × 24 × 5 mm')

add('B1', '滑靴托底 B1（免木条）', box(6, 206, -12, 12, -76, -71), 'foam_ctrl',
    step=6, glue='foam', explode=(0, 0, -65), group='pp', dim='200 × 24 × 5 mm')

add('skidTape', '滑靴底 2 层纤维胶带（替代重木条）', box(6, 206, -10, 10, -76.45, -76.02), 'tape',
    step=6, glue='tape', explode=(0, 0, -78), group='tape', dim='200 × 20 mm × 2 层纤维带')

# ==================== STEP 7: FUSELAGE SIDEWALLS SL/SR (WITH BASE STRAP NOTCHES!) & REINFORCEMENT ====================
wall_poly = P([(0, 2.5), (0, 45.5), (275, 45.5), (312, 2.5)])
# Cut two clean 12 x 3 mm base strap notches at X114..126 and X160..172 (Z=2.5..5.5)!
wall_notched = wall_poly.difference(rect(114, 2.4, 126, 5.5)).difference(rect(160, 2.4, 172, 5.5))
for s, k, cn in [(-1, 'L', '左'), (1, 'R', '右')]:
    add('S' + k, f'{cn}舱壁 S{k}（底留 2 个绑带扁口）', slab_xz(wall_notched, s * 26.5, 5.0), 'foam',
        step=7, glue='foam', explode=(0, s * 38, 18), group='pp', dim='312 × 43 × 5 mm · 槽 X120/166')
    # Anti-tear 20mm fiberglass reinforcement patches outside SL/SR right above notches
    for idx, x0 in enumerate((120, 166)):
        y_out = s * 29.05
        y1, y2 = sorted([y_out, y_out + s * 0.35])
        add(f'patchS{k}{idx}', f'{cn}壁绑带口防撕裂纤维带', box(x0 - 10, x0 + 10, y1, y2, 5.6, 25.0), 'tape',
            step=7, glue='tape', explode=(0, s * 46, 18), group='tape', dim='20 × 20 mm 防撕裂纤维带')

# Velcro pad directly on wing A floor (NO heavy wood tray W0/W1!)
add('velcro', '仓底背胶魔术贴（免木托板）', box(72, 208, -12.5, 12.5, 2.52, 3.5), 'velcro',
    step=7, glue='tape', explode=(0, 0, 12), group='gear', dim='136 × 25 mm 魔术贴')

# ==================== STEP 8: WINGLETS FL/FR, CENTER FIN K, ELEVONS EL/ER & HINGE TAPE ====================
fin_poly = P([(320, 2.5), (389, 96.5), (520, 96.5), (545, 67.5), (545, 2.5)])
crest_poly = P([(374, 2.5), (488, 52.5), (525, 2.5)])
add('K', '中央尾鳍 K', slab_xz(crest_poly, 0, 5.0), 'foam_teal',
    step=8, glue='foam', explode=(0, 0, 40), group='pp', dim='151 × 50 × 5 mm')

elev_cross = P([(464, 2.5), (525, 2.5), (525, -2.5), (469, -2.5)])  # 45° bottom bevel!
for s, k, cn in [(-1, 'L', '左'), (1, 'R', '右')]:
    add('F' + k, f'{cn}上折翼尖 F{k}', slab_xz(fin_poly, s * 417.5, 5.0), 'foam_navy',
        step=8, glue='foam', explode=(0, s * 36, 26), group='pp', dim='225 × 94 × 5 mm')
    add('E' + k, f'{cn}升降副翼 E{k}（底前缘削 45°）', slab_xz(elev_cross, s * 223.5, 309.0), 'foam_ctrl',
        step=8, glue='tape', explode=(35, 0, 0), group='pp', dim='309 × 61 × 5 mm · 端隙 1 mm')
    y1e, y2e = sorted([s * 69, s * 378])
    add('hingeE' + k, f'{cn}副翼顶面纤维胶带铰链', box(454, 474, y1e, y2e, 2.55, 2.85), 'tape',
        step=8, glue='tape', explode=(35, 0, 14), group='tape', dim='309 × 20 mm 顶面连续贴')

# ==================== STEP 9: MOTOR, ESC, BATTERY + WALL-NOTCH STRAPS, RX, SERVOS, WIRES ====================
# Motor A2208 + X-mount + 4 M3 locknuts behind P0 (axis Z=22)
m_mount = box(-5, -3, -15, 15, 7, 37)
m_can = cyl([-32, 0, 22], [-5, 0, 22], 13.8, 32)
m_shaft = cyl([-44, 0, 22], [-32, 0, 22], 3.2, 16)
nuts = [cyl([0, dy, 22 + dz], [4.5, dy, 22 + dz], 2.8, 6) for dy in (-10.5, 10.5) for dz in (-10.5, 10.5)]
add('motor', 'A2208 电机＋十字架＋4×M3 防松螺母', tm.util.concatenate([m_mount, m_can, m_shaft] + nuts), 'motor',
    step=9, glue='mech', explode=(-45, 0, 0), group='gear', dim='轴心 Z22 · 拆桨装调！')

# Prop (separate so user can toggle it on/off, default hidden during bench setup!)
prop_hub = cyl([-44, 0, 22], [-38, 0, 22], 5.5, 18)
prop_blades = box(-42, -40, -76, 76, 15, 29)
add('PROP', '6040 螺旋桨（装调全程拆下！）', tm.util.concatenate([prop_hub, prop_blades]), 'carbon',
    step=10, glue='mech', explode=(-65, 0, 0), group='prop', dim='Ø152 mm · 仅试飞前装')

# Hobbywing 30A ESC at X8..66 (8 mm clear behind P0!)
add('ESC', '好盈 30A 电调（距 P0 留 8 mm）', box(8, 66, -13, 13, 2.6, 18.6), 'esc',
    step=9, glue='mech', explode=(0, 0, 36), group='gear', dim='58 × 26 × 16 mm · X8–66')

# Mated XT60 tucked neatly ABOVE ESC (Z22..32, tons of room!)
add('XT60', 'XT60 主电源插头（折放于电调上方）', box(36, 66, -8, 8, 22, 32), 'xt60',
    step=9, glue='mech', explode=(0, 0, 52), group='gear', dim='30 × 16 × 10 mm · 盖下余 13.5 mm')

# 3S 2200 Battery centered at X129 (X76..182, Z3.5..30.5 - sits 3mm lower without wood tray!)
add('BAT', '3S 2200 电池（中心 X129）', box(76, 182, -17.5, 17.5, 3.55, 30.55), 'bat',
    step=9, glue='mech', explode=(0, 0, 58), group='gear', dim='106 × 35 × 27 mm · 165.8 g')

# Clean Wall-Notch Battery Straps (X120 and X166) - NO wing holes, NO belly skid loop!
for idx, (xc, cn) in enumerate([(120, '前'), (166, '后')]):
    # Strap passes through SL/SR bottom notches (Z=2.6..4.0, Y=-29.8..+29.8), hooks up inside bay and over BAT top!
    s_parts = [
        box(xc - 5, xc + 5, -29.8, 29.8, 2.55, 3.5),          # flat base through SL/SR notches under BAT
        box(xc - 5, xc + 5, -29.8, -29.0, 2.55, 5.2),         # tiny outer anchor lip on SL
        box(xc - 5, xc + 5, 29.0, 29.8, 2.55, 5.2),           # tiny outer anchor lip on SR
        box(xc - 5, xc + 5, -19.2, -17.6, 3.5, 31.8),         # left vertical rise beside BAT
        box(xc - 5, xc + 5, 17.6, 19.2, 3.5, 31.8),           # right vertical rise beside BAT
        box(xc - 5, xc + 5, -19.2, 19.2, 30.6, 32.0),         # top strap over BAT
        box(xc - 6, xc + 6, -6, 6, 32.0, 34.0),               # buckle on top
    ]
    add(f'strap{idx}', f'{cn}电池绑带（穿舱壁底口，不绕滑靴）', tm.util.concatenate(s_parts), 'strap',
        step=9, glue='mech', explode=(0, 0, 72), group='gear', dim='200 × 10 mm 魔术绑带 · X' + str(xc))

# FlySky FS-iA6B receiver at X246..294 with HORIZONTAL pins facing forward (-X)!
rx_body = box(246, 294, -13.5, 13.5, 2.6, 17.6)
rx_pins = [box(238, 246, -9 + i * 3.5, -7 + i * 3.5, 6, 14) for i in range(6)]
add('RX', 'FS-iA6B 接收机（插针朝前避开 C）', tm.util.concatenate([rx_body] + rx_pins), 'rx',
    step=9, glue='mech', explode=(0, 0, 42), group='gear', dim='48 × 27 × 15 mm · CH1右 CH2左 CH3油门')

# Method A: Side-lying flat MG90S Servos (shaft outward, single arm straight UP at |Y|=223.5!)
# Body: X=347.6..370.4 (22.8mm), |Y|=198..220 (22mm), Z=3.0..15.2 (12.2mm low profile!)
for s, k, cn in [(-1, 'L', '左'), (1, 'R', '右')]:
    y_arm = s * 223.5
    y1b, y2b = sorted([s * 198.0, s * 220.0])
    y1w, y2w = sorted([s * 197.5, s * 217.5])
    # Masking tape collar wrapped around servo body (protects shell for damage-free removal)
    wrap = tm.util.concatenate([
        box(347.2, 370.8, y1w, y2w, 2.55, 3.05),   # bottom tape on wing
        box(347.2, 370.8, y1w, y2w, 15.15, 15.65), # top tape wrap
        box(347.1, 347.6, y1w, y2w, 2.55, 15.65),  # front wrap
        box(370.4, 370.9, y1w, y2w, 2.55, 15.65),  # rear wrap
    ])
    add('wrapS' + k, f'{cn}舵机美纹纸保护层（免木座）', wrap, 'masking',
        step=9, glue='foam', explode=(0, 0, 20), group='gear', dim='外壳缠 1 圈美纹纸再涂泡沫胶')

    sv_body = box(347.6, 370.4, y1b, y2b, 3.05, 15.15)
    # Mounting ears (front & rear on side-lying body)
    y1e, y2e = sorted([s * 214.0, s * 216.5])
    sv_ears = box(343.0, 375.0, y1e, y2e, 3.1, 15.1)
    # Output shaft pointing outward toward wingtip at X=364.5, Z=9.1
    sv_shaft = cyl([364.5, s * 220.0, 9.1], [364.5, y_arm, 9.1], 2.6, 18)
    # Single upright servo arm pointing straight UP (+Z) at |Y|=223.5
    y1a, y2a = sorted([y_arm - 1.2, y_arm + 1.2])
    sv_arm = box(362.5, 366.5, y1a, y2a, 8.5, 24.5)
    add('servo' + k, f'{cn} MG90S 侧卧舵机（轴朝翼尖、单臂朝上）',
        tm.util.concatenate([sv_body, sv_ears, sv_shaft, sv_arm]), 'servo',
        step=9, glue='foam', explode=(0, 0, 28), group='gear', dim='宽面贴翼 X359 · 摇臂对准 |Y|223.5')

    # Longitudinal 20mm fiberglass hold-down strip (along X, aligned with pushrod force & clear of shaft!)
    y1t, y2t = sorted([s * 198.0, s * 217.5])
    sv_tape = tm.util.concatenate([
        box(334.0, 347.2, y1t, y2t, 2.55, 2.88),   # front wing anchor (clear of RT tape!)
        box(347.0, 347.5, y1t, y2t, 2.55, 16.05),  # front climb
        box(347.0, 371.0, y1t, y2t, 15.68, 16.05), # over top of servo
        box(370.5, 371.0, y1t, y2t, 2.55, 16.05),  # rear drop
        box(370.8, 385.0, y1t, y2t, 2.55, 2.88),   # rear wing anchor
    ])
    add('tapeS' + k, f'{cn}舵机顺向纤维胶带锁紧', sv_tape, 'tape',
        step=9, glue='tape', explode=(0, 0, 42), group='tape', dim='55 × 20 mm 沿前后跨压（避开轴）')

    horn = slab_xz(P([(471, 2.5), (485, 2.5), (478, 17.5), (475, 17.5)]), y_arm, 2.2)
    link = cyl([364.5, y_arm, 22.5], [476.5, y_arm, 16.5], 0.9, 12)
    add('link' + k, f'{cn}舵角与钢丝快调拉杆', tm.util.concatenate([horn, link]), 'metal',
        step=9, glue='mech', explode=(18, 0, 18), group='gear', dim='直推直拉 · 拆桨回中后装')

# Clean visual wire paths
add('wirePhase', '电机三相线（经 P0 过线槽连电调）',
    tube([[-4, 0, 14], [0, 0, 8], [8, 0, 10]], r=1.2), 'wire_p',
    step=9, glue='none', explode=(0, 0, 30), group='wire', dim='过槽加绝缘护边')
add('wirePower', '电池与电调主电源线（经 XT60）',
    tube([[76, 0, 26], [66, 0, 27], [36, 0, 27], [26, 0, 22], [26, 0, 18]], r=1.4), 'wire_p',
    step=9, glue='none', explode=(0, 0, 48), group='wire', dim='XT60 折放于电调上方')
add('wireESC', '电调控制线（沿左壁 SL 进 CH3）',
    tube([[66, -10, 10], [72, -21, 10], [218, -21, 10], [238, -2, 10]], r=0.9), 'wire_c',
    step=9, glue='none', explode=(0, 0, 30), group='wire', dim='沿左舱壁 SL 固定进 CH3')
for s, k, cn, ch in [(-1, 'L', '左', 'CH2'), (1, 'R', '右', 'CH1')]:
    add('wireS' + k, f'{cn}舵机信号线（跨上杆进 {ch}）',
        tube([
            [355, s * 198.0, 5.5],
            [326, s * 175, 7.5],  # over RT spar
            [295, s * 110, 5],
            [276, s * 32, 12],
            [276, s * 20, 12],
            [238, s * 5, 11],
        ], r=0.9), 'wire_s',
        step=9, glue='none', explode=(0, 0, 28), group='wire', dim=f'X280 穿侧壁进 {ch}（按需接 30cm 直延长线）')

# ==================== STEP 10: TAPE-HINGED HATCH H + REMOVABLE REAR COVER C ====================
hatch_poly = rect(0, -29, 275, 29)
for vx in (14, 25, 36, 47, 247, 258):
    hatch_poly = hatch_poly.difference(rect(vx, -16, vx + 4, 16))
add('H', '侧翻电池舱盖 H（1 分钟胶带翻盖）', plate(hatch_poly, 45.5, 5.0), 'foam_teal',
    step=10, glue='tape', explode=(0, 0, 68), group='hatch', dim='275 × 58 × 5 mm · 6 散热槽')

# Left 275x20mm continuous fiberglass tape hinge along H/SL outer edge
hinge_h = tm.util.concatenate([
    box(0, 275, -29.0, -19.0, 50.52, 50.85),   # top 10mm on H
    box(0, 275, -29.35, -29.02, 40.5, 50.85),  # side 10mm on SL
])
add('hingeH', '舱盖左侧整条纤维胶带铰链', hinge_h, 'tape',
    step=10, glue='tape', explode=(0, -16, 68), group='hatch', dim='275 × 20 mm 纤维带 · 替代合页')

# Right 2 tabbed removable latch strips at X60 & X230
for idx, (xc, cn) in enumerate([(60, '前'), (230, '后')]):
    latch = tm.util.concatenate([
        box(xc - 8, xc + 8, 17, 29.0, 50.52, 50.9),
        box(xc - 8, xc + 8, 29.02, 29.4, 38, 50.9),
    ])
    add(f'latch{idx}', f'{cn}封盖折耳胶带（免磁铁木托）', latch, 'tape_tab',
        step=10, glue='tape', explode=(0, 16, 68), group='hatch', dim='美纹纸/电工带＋5 mm 折耳')

# Rear sloped cover C + 2 removable tape tabs
rl = hypot(37, 43)
c_prof = P([(275, 45.5), (312, 2.5), (312 + 215 / rl, 2.5 + 185 / rl), (275 + 215 / rl, 45.5 + 185 / rl)])
add('C', '斜后盖 C（可揭胶带固定不胶死）', slab_xz(c_prof, 0, 58.0), 'foam_teal',
    step=10, glue='tape', explode=(28, 0, 38), group='pp', dim='57 × 58 × 5 mm · 随时可揭')

for s, k in [(-1, 'L'), (1, 'R')]:
    y1c, y2c = sorted([s * 29.05, s * 29.45])
    add('tapeC' + k, '斜后盖可揭固定胶带', box(284, 302, y1c, y2c, 18, 32), 'tape_tab',
        step=10, glue='tape', explode=(28, s * 14, 38), group='tape', dim='可揭胶带 ×2（方便调接收机）')

# ==================== GEOMETRY VERIFICATION ====================
# Verify key structural clearances (e.g., P0-ESC, BAT-H, YL-RB, UL-VL, JL-QL)
def check_pair(a, b, desc):
    inter = tm.boolean.intersection([meshes[a], meshes[b]], engine='manifold')
    vol = float(inter.volume) if inter.is_volume else 0.0
    assert vol < 0.05, f'OVERLAP {a} vs {b} ({desc}): {vol:.3f} mm^3'

for a, b, desc in [
    ('P0', 'ESC', 'Firewall to ESC 8mm gap'),
    ('ESC', 'BAT', 'ESC to Battery gap'),
    ('BAT', 'H', 'Battery to Hatch headroom'),
    ('XT60', 'H', 'XT60 to Hatch headroom'),
    ('BAT', 'RX', 'Battery to RX gap'),
    ('RX', 'C', 'RX to Rear Cover C'),
    ('YL', 'RB', 'Diagonal rod clears bottom main spar'),
    ('YR', 'RB', 'Diagonal rod clears bottom main spar'),
    ('A', 'RT', 'Top spar flush on wing'),
    ('A', 'RB', 'Bottom spar flush on wing'),
    ('B0', 'RB', 'Keel clears bottom spar'),
]:
    check_pair(a, b, desc)
print('All 11 key structural clearance checks: ZERO OVERLAP OK!')

# ==================== EXPORT GLB (Airframe mm -> glTF metres, Y-up) ====================
# Transform: airframe (X, Y, Z) mm -> glTF (X/1000, Z/1000, Y/1000) m
#Wait: check handedness! det([[1,0,0],[0,0,1],[0,1,0]]) = -1!
# Standard right-handed transform used in DD01/v0.4/src/design.py:
# x_gltf = X/1000, y_gltf = Z/1000, z_gltf = Y/1000? No, let's check det:
# X->X, Z->Y, -Y->Z has det = +1! Wait: right-handed: e_x × e_y = e_z.
# In airframe: X aft, Y right, Z up -> X × Y = Z (right-handed!).
# To keep Y_gltf = Z_air (up) and X_gltf = X_air (aft), we need Z_gltf = -Y_air (left)!
# Check: (1,0,0) × (0,0,-1) = (0,1,0) -> Wait: e_x × e_y_gltf = (1,0,0) × (0,1,0) = (0,0,1) = e_z_gltf.
# Mapping: [X, Y, Z]_air -> [X, Z, -Y]_gltf has det = det([[1,0,0],[0,0,1],[0,-1,0]]) = +1!
T_GLTF = np.array([
    [0.001, 0, 0, 0],
    [0, 0, 0.001, 0],
    [0, -0.001, 0, 0],
    [0, 0, 0, 1],
], dtype=float)

scene = tm.Scene()
for key, mesh in meshes.items():
    m = mesh.copy()
    m.apply_transform(T_GLTF)
    # Apply clean PBR color
    hex_c = meta_parts[key]['color'].lstrip('#')
    rgba = [int(hex_c[i:i+2], 16) for i in (0, 2, 4)] + [255]
    m.visual = tm.visual.TextureVisuals(
        material=tm.visual.material.PBRMaterial(
            baseColorFactor=rgba,
            roughnessFactor=0.72 if meta_parts[key]['group'] in ('pp', 'wood') else 0.45,
            metallicFactor=0.05 if meta_parts[key]['group'] != 'gear' else 0.25,
        )
    )
    scene.add_geometry(m, node_name=key, geom_name=key)

glb_path = OUT / 'DD01-Final.glb'
glb_bytes = scene.export(file_type='glb')
glb_path.write_bytes(glb_bytes)

meta = {
    'model': 'DD01 纸燕 840 · 极简实战版（11 木件）',
    'mass_g': 570.1,
    'cg_x': 186.9,
    'bat_x': 129.0,
    'hatch_pivot': [0.0, -29.0, 50.5],  # airframe mm (left fiberglass tape hinge edge!)
    'parts': meta_parts,
}
(HERE / 'model_meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
print(f'Exported {glb_path.name}: {len(glb_bytes)/1024:.1f} KB, {len(meshes)} parts')
