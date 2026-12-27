#!/usr/bin/env python3
"""
90 cm 双发尾推 6 通道 Su-27 参数化图纸生成器（Python 3 标准库 + Headless Chrome 导出 PDF）
运行: python3 plan_90cm.py
输出:
  1. Su27-Twin-90cm-overview.svg   (总装尺寸、碳杆、CG、舵机与电机座标注总图)
  2. Su27-Twin-90cm-A4-tiles.pdf   (1:1 原比例 A4 拼接切割纸样，半侧对称翻转描线 + 垂尾/座舱/进气道 1:1 零件页)
"""
import math
import subprocess
from pathlib import Path
from html import escape

OUT_DIR = Path(__file__).resolve().parent

# =============================================================================
# 核心几何参数 (单位: mm, 机头尖端 X=0, 中轴线 Y=0)
# =============================================================================
SPAN = 900.0
HALF_SPAN = SPAN / 2.0        # 450 mm
LENGTH = 1160.0               # X=0..1160
CG_X = 540.0                  # 重心 X=540 mm
MOTOR_X = 1045.0              # 双发电机座端面 X=1045 mm
MOTOR_Y = 95.0                # 双发中心距 190 mm (Y=±95)
PROP_DIA = 152.4              # 6040 桨直径 6 inch = 152.4 mm

# 右半侧主平面外轮廓 (X, Y >= 0)
RIGHT_PLANFORM = [
    (0, 0),
    (0, 10),
    (240, 56),
    (465, 150),
    (695, 450),     # 翼尖前缘
    (795, 450),     # 翼尖后缘
    (788, 420),     # 副翼外端
    (840, 420),     # 副翼后缘外端
    (806, 160),     # 副翼后缘内端
    (750, 160),     # 副翼内端折角
    (748, 150),
    (835, 135),     # 平尾前缘根部
    (925, 335),     # 平尾翼尖前缘
    (962, 335),     # 平尾翼尖后缘(固定段)
    (1060, 335),    # 升降舵外端后缘
    (1035, 150),    # 升降舵内端后缘 (距双发6040桨尖留足安全间隙!)
    (918, 150),     # 平尾根部切口
    (918, 135),
    (1040, 135),    # 尾喷口外缘
    (1040, 20),     # 尾椎根部
    (1160, 8),      # 尾椎尖端
    (1160, 0),
]

# 舵面铰链线 (x1, y1, x2, y2, label)
HINGES_RIGHT = [
    (750, 160, 788, 420, "副翼铰链线 (45°斜切+纤维胶带)"),
    (920, 150, 960, 335, "平尾升降舵铰链线 (45°斜切+纤维胶带)"),
]

# 3mm 实心碳杆埋槽 (x1, y1, x2, y2, label)
SPARS_RIGHT = [
    (560, 0, 560, 400, "3mm 横向主翼碳杆 (全长800mm)"),
    (260, 95, 1042, 95, "3mm 纵向尾梁碳杆 (长782mm, 直抵电机座)"),
    (855, 145, 938, 325, "3mm 平尾加强碳杆 (长195mm)"),
]

# 垂尾插槽 (x1, y1, x2, y2)
FIN_SLOT_RIGHT = (770, 125, 975, 125)

# MG90S 舵机开孔 (cx, cy, w_x, h_y, label) — 12×23mm 机身孔
SERVOS_RIGHT = [
    (700, 250, 23, 12, "副翼舵机 MG90S"),
    (832, 165, 23, 12, "平尾舵机 MG90S"),
]

# 电子舱布局示意框 (仅右半侧参考, x0, y0, x1, y1, label, color)
BAYS_RIGHT = [
    (145, 0, 255, 20, "3S 2200mAh 电池仓", "#d97706"),
    (310, 0, 360, 18, "富斯 iA6B", "#2563eb"),
    (410, 62, 475, 98, "好盈 30A V2 (进气道内)", "#2563eb"),
    (1038, 75, 1045, 115, "40×40×3mm 桦木电机座", "#b45309"),
]

# 单片垂尾 1:1 轮廓 (切 2 片, 宽 270mm × 高 168mm)
FIN_POLY = [(0, 168), (270, 168), (270, 0), (190, 0), (125, 0)]
FIN_HINGE = (207, 168, 207, 0)  # 方向舵深 63mm

# 机背座舱侧壁 1:1 轮廓 (切 2 片, 长 620mm × 高 65mm)
SPINE_POLY = [(0, 65), (620, 65), (620, 40), (420, 18), (190, 0), (50, 20), (0, 65)]

# 机腹进气道侧壁 (切 4 片, 高 43mm × 长 720mm，分段表示)
INTAKE_LEN = 720
INTAKE_H = 43


def pts_str(pts, ox=0.0, oy=0.0, sx=1.0, sy=1.0):
    return " ".join(f"{ox + x*sx:.2f},{oy + y*sy:.2f}" for x, y in pts)


def generate_overview_svg():
    """生成 A3 横版带完整标注的总装工程图 SVG"""
    W, H = 420, 297  # mm
    q = 0.28         # 1 mm 实机 = 0.28 mm 图纸
    ox, oy = 28, 152

    def X(x): return ox + x * q
    def Y(y): return oy + y * q

    # 拼出完整对称轮廓
    full_poly = RIGHT_PLANFORM + [(x, -y) for x, y in reversed(RIGHT_PLANFORM[1:-1])]

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif">']
    a = s.append
    a('<rect width="420" height="297" fill="#ffffff"/>')
    # Header
    a('<rect x="12" y="10" width="396" height="18" rx="2" fill="#113851"/>')
    a('<text x="18" y="21.5" fill="#ffffff" font-size="6.2" font-weight="700">Su-27 Twin · 90 cm 双发尾推 6 通道特技机  /  总装尺寸与碳杆布置图</text>')
    a('<text x="402" y="21" fill="#cbd5e1" font-size="3.8" text-anchor="end">翼展 900 mm · 机长 1160 mm · 5mm 魔术板 · 富斯 FS-i6X + A2208×2</text>')

    # Main planform
    a(f'<polygon points="{pts_str(full_poly, ox, oy, q, q)}" fill="#eef6f5" stroke="#163451" stroke-width="0.5"/>')

    # Centerline
    a(f'<line x1="{X(-20):.2f}" y1="{oy}" x2="{X(LENGTH+30):.2f}" y2="{oy}" stroke="#64748b" stroke-width="0.25" stroke-dasharray="3,2"/>')

    # Hinges, Spars, Fin slots, Servos, Props (both sides)
    for sign in (-1, 1):
        for x1, y1, x2, y2, _ in HINGES_RIGHT:
            a(f'<line x1="{X(x1):.2f}" y1="{Y(sign*y1):.2f}" x2="{X(x2):.2f}" y2="{Y(sign*y2):.2f}" stroke="#08766b" stroke-width="0.6" stroke-dasharray="2,1"/>')
        for x1, y1, x2, y2, _ in SPARS_RIGHT:
            a(f'<line x1="{X(x1):.2f}" y1="{Y(sign*y1):.2f}" x2="{X(x2):.2f}" y2="{Y(sign*y2):.2f}" stroke="#0f172a" stroke-width="1.1"/>')
        fx1, fy1, fx2, fy2 = FIN_SLOT_RIGHT
        a(f'<line x1="{X(fx1):.2f}" y1="{Y(sign*fy1):.2f}" x2="{X(fx2):.2f}" y2="{Y(sign*fy2):.2f}" stroke="#0d9488" stroke-width="1.2"/>')
        for cx, cy, wx, hy, _ in SERVOS_RIGHT:
            a(f'<rect x="{X(cx-wx/2):.2f}" y="{Y(sign*cy-hy/2):.2f}" width="{wx*q:.2f}" height="{hy*q:.2f}" fill="#2563eb" opacity="0.85"/>')
        # Motor + 6040 prop disk line
        a(f'<rect x="{X(MOTOR_X):.2f}" y="{Y(sign*MOTOR_Y-14):.2f}" width="{28*q:.2f}" height="{28*q:.2f}" rx="0.8" fill="#dc2626"/>')
        a(f'<line x1="{X(MOTOR_X+35):.2f}" y1="{Y(sign*MOTOR_Y-PROP_DIA/2):.2f}" x2="{X(MOTOR_X+35):.2f}" y2="{Y(sign*MOTOR_Y+PROP_DIA/2):.2f}" stroke="#dc2626" stroke-width="1.4" stroke-linecap="round"/>')

    # Battery & RX center bays
    a(f'<rect x="{X(145):.2f}" y="{Y(-19):.2f}" width="{110*q:.2f}" height="{38*q:.2f}" fill="#f59e0b" opacity="0.85" stroke="#92400e" stroke-width="0.3"/>')
    a(f'<text x="{X(200):.2f}" y="{Y(1.5):.2f}" font-size="3.2" fill="#ffffff" font-weight="700" text-anchor="middle">3S 2200mAh</text>')
    a(f'<rect x="{X(310):.2f}" y="{Y(-16):.2f}" width="{50*q:.2f}" height="{32*q:.2f}" fill="#3b82f6" opacity="0.9"/>')
    a(f'<text x="{X(335):.2f}" y="{Y(1.5):.2f}" font-size="3.0" fill="#ffffff" font-weight="700" text-anchor="middle">iA6B</text>')
    for sign in (-1, 1):
        a(f'<rect x="{X(410):.2f}" y="{Y(sign*80-14):.2f}" width="{65*q:.2f}" height="{28*q:.2f}" fill="#1d4ed8" opacity="0.75"/>')

    # CG line
    a(f'<line x1="{X(CG_X):.2f}" y1="{Y(-470):.2f}" x2="{X(CG_X):.2f}" y2="{Y(470):.2f}" stroke="#ea580c" stroke-width="0.6" stroke-dasharray="2.5,1.5"/>')
    a(f'<circle cx="{X(CG_X):.2f}" cy="{oy}" r="2.2" fill="#ea580c"/>')
    a(f'<text x="{X(CG_X)+2:.2f}" y="{Y(-460):.2f}" font-size="4.2" fill="#ea580c" font-weight="700">CG 重心 X = 540 mm</text>')

    # Key Dimension Lines
    def dim_h(x1, x2, y_mm, txt):
        a(f'<line x1="{X(x1):.2f}" y1="{y_mm:.2f}" x2="{X(x2):.2f}" y2="{y_mm:.2f}" stroke="#475569" stroke-width="0.3"/>')
        a(f'<line x1="{X(x1):.2f}" y1="{y_mm-2:.2f}" x2="{X(x1):.2f}" y2="{y_mm+2:.2f}" stroke="#475569" stroke-width="0.3"/>')
        a(f'<line x1="{X(x2):.2f}" y1="{y_mm-2:.2f}" x2="{X(x2):.2f}" y2="{y_mm+2:.2f}" stroke="#475569" stroke-width="0.3"/>')
        a(f'<text x="{(X(x1)+X(x2))/2:.2f}" y="{y_mm-1.5:.2f}" font-size="3.6" fill="#163451" text-anchor="middle">{escape(txt)}</text>')

    dim_h(0, LENGTH, 286, "机身总长 1160 mm")
    dim_h(0, CG_X, 276, "机头至 CG = 540 mm")
    dim_h(CG_X, MOTOR_X, 276, "CG 至双发防火墙 = 505 mm")

    # Wingspan vertical dim
    a(f'<line x1="18" y1="{Y(-HALF_SPAN):.2f}" x2="18" y2="{Y(HALF_SPAN):.2f}" stroke="#475569" stroke-width="0.3"/>')
    a(f'<text x="16" y="{oy}" font-size="3.8" fill="#163451" text-anchor="middle" transform="rotate(-90 16 {oy})">总翼展 900 mm</text>')

    # Right Info Panel
    a('<rect x="358" y="34" width="50" height="252" rx="2" fill="#f8fafc" stroke="#cbd5e1" stroke-width="0.35"/>')
    info = [
        ("核心参数", True),
        ("翼展：900 mm", False),
        ("机长：1160 mm", False),
        ("起飞重：~800 g", False),
        ("重心 CG：540 mm", False),
        ("推重比：1.25–1.40", False),
        ("", False),
        ("双发与桨距", True),
        ("电机：A2208 KV1800×2", False),
        ("坐标：X=1045, Y=±95", False),
        ("中心距：190 mm", False),
        ("6040 桨径：152.4 mm", False),
        ("桨尖净空：37.6 mm", False),
        ("左 CW / 右 CCW 对转", False),
        ("", False),
        ("4 根 3mm 碳杆", True),
        ("1根横向：X=560 长800", False),
        ("2根纵向：Y=±95 长782", False),
        ("1根裁段：平尾+垂尾", False),
        ("", False),
        ("富斯 FS-i6X 通道", True),
        ("CH1：双副翼 (Y线)", False),
        ("CH2：双平尾 (Y线)", False),
        ("CH3：左发+5V供电", False),
        ("CH4：双垂尾 (Y线)", False),
        ("CH6：右发(挑红线!)", False),
        ("Mix1：CH3→CH6 +100%", False),
        ("Mix2/3：CH4差速±30%", False),
    ]
    yy = 42
    for txt, is_hdr in info:
        if is_hdr:
            a(f'<text x="362" y="{yy}" font-size="3.8" fill="#08766b" font-weight="700">{escape(txt)}</text>')
            yy += 5.8
        elif txt:
            a(f'<text x="362" y="{yy}" font-size="3.2" fill="#334155">{escape(txt)}</text>')
            yy += 5.0
        else:
            yy += 2.5

    a('</svg>')
    svg_path = OUT_DIR / 'Su27-Twin-90cm-overview.svg'
    svg_path.write_text('\n'.join(s), encoding='utf-8')
    print('Wrote:', svg_path)


def generate_a4_tiled_pdf():
    """生成 1:1 原比例 A4 拼接切割纸样 PDF (含比例校准页 + 右半侧非空拼接页 + 垂尾/座舱 1:1 零件页)"""
    # A4 portrait: 210 x 297 mm; printable tile window: 190 x 277 mm (10mm margin)
    TW, TH = 190.0, 277.0
    # Model coordinates on tiled sheet: X goes vertically down (0..1160 -> 5 rows: 0..1385), Y goes horizontally right (0..450 -> 3 cols: 0..570)
    # Using X vertical (down) and Y horizontal (right) gives 3 cols x 5 rows, and many corner tiles are empty!
    ROWS = math.ceil((LENGTH + 10) / TH)    # 5 rows (X: 0..1160)
    COLS = math.ceil((HALF_SPAN + 10) / TW) # 3 cols (Y: 0..450)

    def tile_has_geometry(r, c):
        x0, x1 = r * TH - 5, (r + 1) * TH + 5
        y0, y1 = c * TW - 5, (c + 1) * TW + 5
        # Check bounding box overlap with each polygon edge
        for i in range(len(RIGHT_PLANFORM)):
            ax, ay = RIGHT_PLANFORM[i]
            bx, by = RIGHT_PLANFORM[(i + 1) % len(RIGHT_PLANFORM)]
            if max(ax, bx) >= x0 and min(ax, bx) <= x1 and max(ay, by) >= y0 and min(ay, by) <= y1:
                return True
        return False

    active_tiles = [(r, c) for r in range(ROWS) for c in range(COLS) if tile_has_geometry(r, c)]

    # Build Master 1:1 SVG body (in mm: x_svg = Y [0..450], y_svg = X [0..1160])
    def master_elements():
        e = []
        # Light 50mm grid
        for gx in range(0, 500, 50):
            e.append(f'<line x1="{gx}" y1="0" x2="{gx}" y2="1200" stroke="#e2e8f0" stroke-width="0.25"/>')
        for gy in range(0, 1250, 50):
            e.append(f'<line x1="0" y1="{gy}" x2="500" y2="{gy}" stroke="#e2e8f0" stroke-width="0.25"/>')
        # Planform (note: svg_x = model_Y, svg_y = model_X)
        poly_pts = " ".join(f"{y:.2f},{x:.2f}" for x, y in RIGHT_PLANFORM)
        e.append(f'<polygon points="{poly_pts}" fill="#f0fdfa" stroke="#0f172a" stroke-width="0.9"/>')
        # Centerline Y=0 (mirror fold line)
        e.append('<line x1="0" y1="0" x2="0" y2="1160" stroke="#dc2626" stroke-width="0.8" stroke-dasharray="6,3"/>')
        e.append('<text x="4" y="90" font-size="5" fill="#dc2626" font-weight="700" transform="rotate(90 4 90)">← 对称中轴线 Y=0（先描右半侧，再沿此线翻转描左半侧！）</text>')
        # Hinges
        for x1, y1, x2, y2, lbl in HINGES_RIGHT:
            e.append(f'<line x1="{y1}" y1="{x1}" x2="{y2}" y2="{x2}" stroke="#08766b" stroke-width="0.8" stroke-dasharray="4,2"/>')
            e.append(f'<text x="{(y1+y2)/2:.1f}" y="{(x1+x2)/2-4:.1f}" font-size="4.5" fill="#08766b" text-anchor="middle">{escape(lbl)}</text>')
        # Carbon Spars
        for x1, y1, x2, y2, lbl in SPARS_RIGHT:
            e.append(f'<line x1="{y1}" y1="{x1}" x2="{y2}" y2="{x2}" stroke="#0f172a" stroke-width="2.2" stroke-dasharray="8,3"/>')
            e.append(f'<text x="{(y1+y2)/2+4:.1f}" y="{(x1+x2)/2-3:.1f}" font-size="4.2" fill="#0f172a" font-weight="700">{escape(lbl)}</text>')
        # Fin Slot
        fx1, fy1, fx2, fy2 = FIN_SLOT_RIGHT
        e.append(f'<rect x="{fy1-2.5}" y="{fx1}" width="5" height="{fx2-fx1}" fill="none" stroke="#0d9488" stroke-width="0.7" stroke-dasharray="3,2"/>')
        e.append(f'<text x="{fy1+5}" y="{(fx1+fx2)/2}" font-size="4.2" fill="#0d9488" font-weight="700" transform="rotate(90 {fy1+5} {(fx1+fx2)/2})">垂尾插槽 (宽5mm)</text>')
        # Servo Cutouts
        for cx, cy, wx, hy, lbl in SERVOS_RIGHT:
            e.append(f'<rect x="{cy-hy/2}" y="{cx-wx/2}" width="{hy}" height="{wx}" fill="#dbeafe" stroke="#2563eb" stroke-width="0.7"/>')
            e.append(f'<text x="{cy+hy/2+3}" y="{cx}" font-size="4" fill="#1d4ed8">{escape(lbl)} (12×23)</text>')
        # Bays
        for x0, y0, x1, y1, lbl, col in BAYS_RIGHT:
            e.append(f'<rect x="{y0}" y="{x0}" width="{y1-y0}" height="{x1-x0}" fill="none" stroke="{col}" stroke-width="0.6" stroke-dasharray="3,2"/>')
            e.append(f'<text x="{y0+2}" y="{(x0+x1)/2}" font-size="4" fill="{col}" font-weight="700">{escape(lbl)}</text>')
        # CG Line
        e.append(f'<line x1="0" y1="{CG_X}" x2="450" y2="{CG_X}" stroke="#ea580c" stroke-width="0.9" stroke-dasharray="5,2"/>')
        e.append(f'<circle cx="0" cy="{CG_X}" r="3.5" fill="#ea580c"/>')
        e.append(f'<text x="12" y="{CG_X-3}" font-size="5" fill="#ea580c" font-weight="700">CG 重心线 X = 540 mm</text>')
        # Motor center & 6040 prop clearance line
        e.append(f'<circle cx="{MOTOR_Y}" cy="{MOTOR_X}" r="3" fill="#dc2626"/>')
        e.append(f'<line x1="{MOTOR_Y-PROP_DIA/2:.1f}" y1="{MOTOR_X+35}" x2="{MOTOR_Y+PROP_DIA/2:.1f}" y2="{MOTOR_X+35}" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="3,2"/>')
        e.append(f'<text x="{MOTOR_Y}" y="{MOTOR_X+43}" font-size="4.2" fill="#dc2626" text-anchor="middle" font-weight="700">6040 桨面 (Ø152.4mm)</text>')
        return "\n".join(e)

    master_svg = master_elements()

    # Build Tile Map for Page 1
    tile_map_svg = []
    scale_m = 0.095
    for r in range(ROWS):
        for c in range(COLS):
            active = (r, c) in active_tiles
            tx, ty = 10 + c * TW * scale_m, 10 + r * TH * scale_m
            tw_s, th_s = TW * scale_m, TH * scale_m
            fill = "#e6fffa" if active else "#f8fafc"
            stroke = "#08766b" if active else "#cbd5e1"
            tile_map_svg.append(f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{tw_s:.1f}" height="{th_s:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="0.7"/>')
            lbl = f"R{r+1}-C{c+1}" if active else "空白跳过"
            tile_map_svg.append(f'<text x="{tx+tw_s/2:.1f}" y="{ty+th_s/2+2:.1f}" font-size="4" fill="{stroke}" text-anchor="middle" font-weight="700">{lbl}</text>')
    # Overlay mini planform on tile map
    mini_pts = " ".join(f"{10 + y*scale_m:.1f},{10 + x*scale_m:.1f}" for x, y in RIGHT_PLANFORM)
    tile_map_svg.append(f'<polygon points="{mini_pts}" fill="none" stroke="#113851" stroke-width="0.9"/>')

    pages = []

    # PAGE 1: Cover, Tile Index & 100mm Calibration Square
    pages.append(f"""
    <div class="page cover">
      <div class="hdr">
        <div>
          <h1>Su-27 Twin · 90 cm 双发尾推 1:1 A4 拼接切割图纸</h1>
          <div class="sub">父子造飞机计划 · Project D ｜ 翼展 900 mm · 机长 1160 mm · 5mm 魔术板 · 富斯 FS-i6X + 新西达 A2208 ×2</div>
        </div>
        <div class="tag">打印设置：100% 实际大小</div>
      </div>

      <div class="warn">
        <strong>打印前必看：</strong>在打印对话框中务必选择 <strong>“实际大小 (100% / Actual Size)”</strong>，切勿勾选“适合页面缩放”！打印出本页后，先用直尺量一下右侧 <strong>100 mm × 100 mm 校准框</strong>，误差在 ±1 mm 内即可开始拼接切割。
      </div>

      <div class="row">
        <div class="col">
          <h2>1. A4 拼接索引图（共 {len(active_tiles)} 张主平面 + 2 张独立零件页）</h2>
          <p class="note">为节省纸张并保证绝对左右对称，主平面仅提供<strong>右半侧（Y = 0 ~ 450 mm）</strong>。拼好后压在 5mm 魔术板上描完右半边，再沿红色 <code>Y=0</code> 中轴线翻面描左半边即可！</p>
          <svg viewBox="0 0 85 155" style="width:72mm;height:auto;display:block;margin:4mm auto;">
            {"".join(tile_map_svg)}
          </svg>
        </div>
        <div class="col">
          <h2>2. 打印比例校准框（实测应为 100 × 100 mm）</h2>
          <svg width="104mm" height="104mm" viewBox="0 0 104 104" style="display:block;margin:4mm auto;">
            <rect x="2" y="2" width="100" height="100" fill="#fff7ed" stroke="#ea580c" stroke-width="0.6"/>
            <line x1="2" y1="52" x2="102" y2="52" stroke="#ea580c" stroke-width="0.3" stroke-dasharray="2,2"/>
            <line x1="52" y1="2" x2="52" y2="102" stroke="#ea580c" stroke-width="0.3" stroke-dasharray="2,2"/>
            <text x="52" y="48" font-size="5" fill="#c2410c" text-anchor="middle" font-weight="700">100 mm × 100 mm</text>
            <text x="52" y="59" font-size="3.8" fill="#7c2d12" text-anchor="middle">请用钢尺实测此框边长</text>
          </svg>
          <h2>3. 切割与装机顺序速查</h2>
          <ol class="steps">
            <li>用 5mm 魔术板切出：<strong>整张对称主平面 ×1、垂尾 ×2、座舱侧壁 ×2、机腹进气道条 ×4</strong>。</li>
            <li>背面划 3mm 深槽埋入 <strong>4 根 3mm 实心碳杆</strong>（1 根横主翼 + 2 根纵尾梁 + 1 根平尾/垂尾），热熔胶封槽贴纤维胶带。</li>
            <li>副翼、平尾、垂尾切 45° 斜角，双面贴 20mm 纤维胶带做铰链。</li>
            <li>粘好机背座舱、机腹双进气道滑撬、双垂尾和 2 块 40×40×3mm 桦木电机座。</li>
            <li><strong>MG90S 舵机缠美纹纸再打胶</strong>埋槽；右发 30A V2 电调插 CH6 前<strong>挑掉红线</strong>；复核 CG = 540mm！</li>
          </ol>
        </div>
      </div>
    </div>""")

    # PAGES 2..N: Active 1:1 Tiles of Right Half Planform
    for idx, (r, c) in enumerate(active_tiles, start=2):
        vx, vy = c * TW, r * TH
        pages.append(f"""
        <div class="page tile">
          <svg width="210mm" height="297mm" viewBox="{vx - 10:.2f} {vy - 10:.2f} 210 297">
            <!-- Printable tile frame (190 x 277 mm) -->
            <rect x="{vx:.2f}" y="{vy:.2f}" width="{TW:.2f}" height="{TH:.2f}" fill="none" stroke="#94a3b8" stroke-width="0.35" stroke-dasharray="3,2"/>
            <!-- Corner alignment crosshairs -->
            <g stroke="#0f172a" stroke-width="0.4">
              <line x1="{vx-4}" y1="{vy}" x2="{vx+4}" y2="{vy}"/><line x1="{vx}" y1="{vy-4}" x2="{vx}" y2="{vy+4}"/>
              <line x1="{vx+TW-4}" y1="{vy}" x2="{vx+TW+4}" y2="{vy}"/><line x1="{vx+TW}" y1="{vy-4}" x2="{vx+TW}" y2="{vy+4}"/>
              <line x1="{vx-4}" y1="{vy+TH}" x2="{vx+4}" y2="{vy+TH}"/><line x1="{vx}" y1="{vy+TH-4}" x2="{vx}" y2="{vy+TH+4}"/>
              <line x1="{vx+TW-4}" y1="{vy+TH}" x2="{vx+TW+4}" y2="{vy+TH}"/><line x1="{vx+TW}" y1="{vy+TH-4}" x2="{vx+TW}" y2="{vy+TH+4}"/>
            </g>
            <!-- Clipped 1:1 geometry -->
            <defs><clipPath id="clip_{r}_{c}"><rect x="{vx:.2f}" y="{vy:.2f}" width="{TW:.2f}" height="{TH:.2f}"/></clipPath></defs>
            <g clip-path="url(#clip_{r}_{c})">
              {master_svg}
            </g>
            <!-- Tile label -->
            <text x="{vx+3:.2f}" y="{vy+7:.2f}" font-size="4.5" fill="#08766b" font-weight="700">Su-27 Twin 1:1 ｜ 拼接块 R{r+1}-C{c+1} (第 {idx} 页 / X={int(vy)}~{int(vy+TH)}, Y={int(vx)}~{int(vx+TW)} mm)</text>
          </svg>
        </div>""")

    # EXTRA PART PAGE: 1:1 Vertical Fin (cut 2) + 40x40mm Twin Birch Motor Mounts (cut 2)
    fin_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in [(0, 168), (270, 168), (270, 0), (190, 0)])
    # Rotate fin 90 deg so 270mm fits cleanly vertically on 190x277mm A4!
    fin_rot_pts = " ".join(f"{15 + (168-y):.1f},{14 + x:.1f}" for x, y in [(0, 168), (270, 168), (270, 0), (190, 0)])
    pages.append(f"""
    <div class="page tile">
      <svg width="210mm" height="297mm" viewBox="0 0 210 297">
        <rect x="10" y="10" width="190" height="277" fill="none" stroke="#94a3b8" stroke-width="0.35" stroke-dasharray="3,2"/>
        <text x="14" y="18" font-size="4.5" fill="#08766b" font-weight="700">1:1 独立零件页 A ｜ 外倾双垂尾（5mm 魔术板切 2 片）+ 桦木电机防火墙（3mm 木板切 2 块）</text>

        <!-- 1:1 Vertical Fin (270mm long along Y, 168mm tall along X) -->
        <polygon points="{fin_rot_pts}" fill="#f0fdfa" stroke="#0f172a" stroke-width="0.9"/>
        <!-- Rudder hinge at x_fin = 207 -> y_svg = 14 + 207 = 221 -->
        <line x1="15" y1="221" x2="183" y2="221" stroke="#08766b" stroke-width="0.8" stroke-dasharray="4,2"/>
        <text x="99" y="217" font-size="4.2" fill="#08766b" text-anchor="middle" font-weight="700">方向舵铰链线 (舵深 63 mm，切45°斜角贴纤维胶带)</text>
        <!-- Fin root tab (bottom edge is x_svg = 15) -->
        <line x1="15" y1="14" x2="15" y2="219" stroke="#dc2626" stroke-width="1.2"/>
        <text x="20" y="120" font-size="4.2" fill="#dc2626" font-weight="700" transform="rotate(90 20 120)">垂尾底边（插入主平面 Y=±125mm 槽内，外倾 8°）</text>
        <!-- Servo slot on fin -->
        <rect x="35" y="165" width="12" height="23" fill="#dbeafe" stroke="#2563eb" stroke-width="0.7"/>
        <text x="50" y="178" font-size="3.8" fill="#1d4ed8">MG90S 方向舵机 (12×23)</text>

        <!-- Two 1:1 40x40mm Birch Motor Mounts at bottom right -->
        <g transform="translate(132, 232)">
          <rect x="0" y="0" width="40" height="40" fill="#fef3c7" stroke="#b45309" stroke-width="0.9"/>
          <circle cx="20" cy="20" r="5" fill="none" stroke="#b45309" stroke-width="0.5"/>
          <circle cx="11" cy="11" r="1.5" fill="#b45309"/><circle cx="29" cy="11" r="1.5" fill="#b45309"/>
          <circle cx="11" cy="29" r="1.5" fill="#b45309"/><circle cx="29" cy="29" r="1.5" fill="#b45309"/>
          <text x="20" y="46" font-size="3.6" fill="#92400e" text-anchor="middle" font-weight="700">40×40×3mm 桦木电机座 (切2块)</text>
        </g>
      </svg>
    </div>""")

    # EXTRA PART PAGE B: Cockpit Sidewall & Intake Cutting Dimensions (1:1 reference)
    pages.append("""
    <div class="page cover">
      <div class="hdr">
        <div>
          <h1>1:1 独立零件页 B ｜ 座舱盒、机腹双进气道滑撬与装机速查</h1>
          <div class="sub">矩形直条零件直接用钢尺在 5mm 魔术板上画线切割，比拼纸更快更准！</div>
        </div>
        <div class="tag">5mm 魔术板直切尺寸</div>
      </div>

      <table class="part-tbl">
        <thead>
          <tr><th>零件名称</th><th>材料</th><th>切几片</th><th>精确裁切尺寸 (mm)</th><th>粘接位置与用途</th></tr>
        </thead>
        <tbody>
          <tr><td><strong>1. 主翼身平面</strong></td><td>5mm 魔术板</td><td>1 整张</td><td>按前序 R1–R5 A4 纸样翻面描线</td><td>机身核心平面（900 × 1160 mm）</td></tr>
          <tr><td><strong>2. 外倾双垂尾</strong></td><td>5mm 魔术板</td><td>2 片</td><td>按独立零件页 A 1:1 纸样</td><td>插在 Y=±125mm 槽内，向外倾 8°</td></tr>
          <tr><td><strong>3. 机背座舱侧壁</strong></td><td>5mm 魔术板</td><td>2 片</td><td>长 620 × 前高 52 → 后高 25（梯形）</td><td>粘在机背 Y=±34mm，X=140~760mm，内部放电池与 iA6B</td></tr>
          <tr><td><strong>4. 机背磁吸舱盖</strong></td><td>5mm 魔术板</td><td>1 片</td><td>宽 68 × 长 240（X=140~380mm）</td><td>前端插竹签定位，后端粘磁铁或魔术贴，方便换电池</td></tr>
          <tr><td><strong>5. 机腹进气道侧壁</strong></td><td>5mm 魔术板</td><td>4 条</td><td>长 720 × 宽 43（X=320~1040mm）</td><td>左右各 2 条配 1 条 48mm 宽底板，组成双进气道+滑撬</td></tr>
          <tr><td><strong>6. 机腹进气道底板</strong></td><td>5mm 魔术板</td><td>2 条</td><td>长 720 × 宽 48</td><td>贴满 20mm 玻璃纤维胶带防草地磨损；内壁粘 2 颗 30A 电调</td></tr>
          <tr><td><strong>7. 双尾电机防火墙</strong></td><td>3mm 桦木片</td><td>2 块</td><td>40 × 40 mm（按零件页 A 钻孔）</td><td>粘在 X=1040mm, Y=±95mm 尾端，背后顶死 3mm 纵向碳杆</td></tr>
          <tr><td><strong>8. 3mm 实心碳杆</strong></td><td>3mm 碳杆</td><td>4 根</td><td>① 800mm×1；② 782mm×2；③ 195mm×2</td><td>主翼 X=560、双尾梁 Y=±95、左右平尾前缘</td></tr>
        </tbody>
      </table>

      <div class="warn" style="margin-top:10px;">
        <strong>富斯 FS-i6X 首飞前 6 条铁律：</strong><br/>
        1. <strong>右发 30A V2 电调插 CH6 前必须挑出中间红线包胶带</strong>，只让左发 CH3 供电。<br/>
        2. <strong>拆桨校准双电调油门行程</strong>：在 FS-i6X 设好 Mix #1（CH3→CH6 +100%）后，油门推满上电同步校准两颗电调。<br/>
        3. <strong>核对对转风向</strong>：6040 正反桨印字凸面均朝机头！轻推油门确认两侧风都向机尾吹，且左逆右顺（对转）。<br/>
        4. <strong>核对差速方向</strong>：向左打方向舵（CH4）时，应看到<strong>右发加速、左发减速</strong>（帮机头向左转）。<br/>
        5. <strong>复核重心 CG = 540 mm</strong>：装上电池和 BB 响，双指托在 X=540mm 处机头略微低头 2° 为最佳。<br/>
        6. <strong>BB 响设 3.6V 报警</strong>，逆风手抛 60% 油门顺势推出，草地机腹滑降前 1 秒彻底收零油门停桨！
      </div>
    </div>""")

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8"/>
<style>
  @page {{ size: A4 portrait; margin: 0; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 0; font-family: "Noto Sans CJK SC", "Microsoft YaHei", sans-serif; color: #163448; }}
  .page {{ width: 210mm; height: 297mm; page-break-after: always; position: relative; overflow: hidden; }}
  .page:last-child {{ page-break-after: auto; }}
  .cover {{ padding: 12mm; }}
  .tile {{ padding: 0; }}
  .hdr {{ background: #113851; color: #fff; padding: 10px 14px; border-radius: 6px; display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }}
  .hdr h1 {{ margin: 0; font-size: 13pt; }}
  .hdr .sub {{ font-size: 8pt; color: #cbd5e1; margin-top: 2px; }}
  .tag {{ background: #08766B; color: #fff; padding: 4px 9px; border-radius: 999px; font-size: 8pt; font-weight: 700; white-space: nowrap; }}
  .warn {{ background: #FFF4E5; border-left: 4px solid #D97706; color: #7C2D12; padding: 7px 10px; border-radius: 4px; font-size: 8.5pt; line-height: 1.5; margin-bottom: 8px; }}
  .row {{ display: flex; gap: 8mm; }}
  .col {{ flex: 1; }}
  h2 {{ font-size: 10pt; color: #08766B; border-bottom: 1.2px solid #08766B; padding-bottom: 2px; margin: 6px 0 4px 0; }}
  .note {{ font-size: 8pt; color: #475569; margin: 3px 0; line-height: 1.4; }}
  .steps {{ margin: 4px 0; padding-left: 16px; font-size: 8.2pt; line-height: 1.55; }}
  .part-tbl {{ width: 100%; border-collapse: collapse; font-size: 8.3pt; margin-top: 6px; }}
  .part-tbl th {{ background: #08766B; color: #fff; padding: 6px 5px; border: 1px solid #cbd5e1; text-align: left; }}
  .part-tbl td {{ padding: 5.5px 6px; border: 1px solid #cbd5e1; vertical-align: top; line-height: 1.4; }}
  .part-tbl tr:nth-child(even) td {{ background: #f8fafc; }}
</style>
</head>
<body>
{"".join(pages)}
</body>
</html>"""

    tmp_html = OUT_DIR / '_tiles_tmp.html'
    pdf_path = OUT_DIR / 'Su27-Twin-90cm-A4-tiles.pdf'
    tmp_html.write_text(html_doc, encoding='utf-8')
    subprocess.run([
        'google-chrome', '--headless', '--disable-gpu', '--no-sandbox',
        '--no-pdf-header-footer', f'--print-to-pdf={pdf_path}', str(tmp_html)
    ], check=True)
    tmp_html.unlink(missing_ok=True)
    print(f'Wrote: {pdf_path} ({pdf_path.stat().st_size} bytes, {len(pages)} A4 pages)')


if __name__ == '__main__':
    generate_overview_svg()
    generate_a4_tiled_pdf()
