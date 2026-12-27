"""Generate DD01 v0.3 PDFs and preview PNGs:
  1. DD01-v03-900x500.pdf   (1:1 full-scale single-board cutting master, 900 x 500 mm)
  2. DD01-v03-A4-tiles.pdf  (1:1 home-printable A4 landscape tiled pattern + 100x100 calibration page)
  3. DD01-v03-guide.pdf     (5-page A4 landscape engineering & build guide)
  4. views/p1.png .. p5.png + views/board-map.png (high-res previews for QA & README)
"""
import math
from pathlib import Path

import fitz
from fontTools import subset
from fontTools.ttLib import TTFont
from shapely import union_all
from shapely.geometry import LineString, box

import layout as L

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
VIEWS = OUT / "views"
VIEWS.mkdir(exist_ok=True)
PT = 72.0 / 25.4

NAVY = "103348"
TEAL = "006F76"
BLUE = "1F5FA8"
ORANGE = "D94E1F"
RED = "B72828"
GREY = "516876"
SOFT = "E8F2F6"
PALE = "DCF2EE"
WARM = "FFF1E6"
WOOD_C = "E9C89B"
WHITE = "FFFFFF"


def rgb(hex_c):
    return tuple(int(hex_c[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def pt(x, y):
    return fitz.Point(x * PT, y * PT)


def rct(x, y, w, h):
    return fitz.Rect(pt(x, y), pt(x + w, y + h))


def load_fonts():
    scratch = HERE / "out"
    scratch.mkdir(exist_ok=True)
    # Collect full CJK + ASCII character set from this file, layout.py, and README/labels
    chars = (
        Path(__file__).read_text()
        + (HERE / "layout.py").read_text()
        + "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
        + "−±°×÷·—–()[]{}<>.,:;!?/\\|+-=_'\"%@#&*★①②③④⑤⑥⑦⑧⑨⑩≥≤≈"
    )
    fonts = []
    for k in ("Regular", "Bold"):
        dst = scratch / f"NotoCJK-{k}.otf"
        font = TTFont(f"/usr/share/fonts/opentype/noto/NotoSansCJK-{k}.ttc", fontNumber=2)
        opts = subset.Options()
        opts.retain_gids = True
        sub = subset.Subsetter(options=opts)
        sub.populate(text=chars)
        sub.subset(font)
        font.save(dst)
        fonts.append(fitz.Font(fontfile=str(dst)))
    return fonts


FONTS = load_fonts()


def setup_fonts(pg):
    pg.insert_font(fontname="reg", fontbuffer=FONTS[0].buffer)
    pg.insert_font(fontname="bold", fontbuffer=FONTS[1].buffer)


def draw_poly(pg, coords, c=NAVY, w=0.3, dash=None, fill=None):
    pts = [pt(x, y) for x, y in coords]
    pg.draw_polyline(pts, color=rgb(c), width=w * PT, dashes=dash, fill=rgb(fill) if fill else None)


def draw_rect(pg, x, y, w, h, c=NAVY, lw=0.25, fill=None):
    pg.draw_rect(rct(x, y, w, h), color=rgb(c) if c else None, width=lw * PT, fill=rgb(fill) if fill else None)


def draw_line(pg, a, b, c=NAVY, w=0.28, dash=None):
    pg.draw_line(pt(*a), pt(*b), color=rgb(c), width=w * PT, dashes=dash)


def txt(pg, x, y, s, size=3.5, c=NAVY, bold=False, max_w=None, align=0):
    f = FONTS[1 if bold else 0]
    w = f.text_length(s, fontsize=size)
    if max_w and w > max_w:
        size = size * max_w / w
        w = max_w
    pg.insert_text(pt(x - w * align, y), s, fontname="bold" if bold else "reg", fontsize=size * PT, color=rgb(c))


def heading(pg, n, total, title, sub):
    draw_rect(pg, 12, 11, 3.2, 14, ORANGE, 0, ORANGE)
    txt(pg, 19, 18.2, title, 6.4, NAVY, True)
    txt(pg, 19, 24.8, sub, 3.15, GREY)
    txt(pg, 285, 17.5, "DD01  /  纸燕 760", 4.4, TEAL, True, align=1)
    txt(pg, 285, 24.2, f"v0.3  结构优化版   ·   {n:02d} / {total:02d}", 3.15, GREY, True, align=1)
    draw_line(pg, (12, 29.5), (285, 29.5), TEAL, 0.45)


def footer(pg, note="单位 mm / g  ·  基于实称电装重量与平板涡格复算  ·  拆桨通电调试，首飞请有经验飞手把关"):
    draw_line(pg, (12, 199), (285, 199), GREY, 0.2)
    txt(pg, 12, 204.2, note, 2.85, GREY)
    txt(pg, 285, 204.2, "DD01 v0.3 · 单板 900×500 mm · 2 根 1 m 碳杆", 2.85, TEAL, True, align=1)


# =============================================================================
# 1. Master 900 x 500 mm Full-Scale Sheet (1:1)
# =============================================================================
def build_master_board(pieces):
    doc = fitz.open()
    pg = doc.new_page(width=900 * PT, height=500 * PT)
    setup_fonts(pg)
    # Light outer border
    draw_rect(pg, 0, 0, 900, 500, GREY, 0.25)

    # All foam piece cut contours
    for k, poly in pieces.items():
        draw_poly(pg, poly.exterior.coords, NAVY, 0.35)

    # Wing internal guide lines: (X, Y) -> (U = 450 + Y, V = 12 + X)
    def wuv(x, y):
        return (450.0 + y, 12.0 + x)

    # Centerline
    draw_line(pg, wuv(0, 0), wuv(L.LENGTH, 0), BLUE, 0.22, "[8 4] 0")
    # Main spar X=295 (top & bottom)
    draw_line(pg, wuv(L.SPAR_X, -L.SPAR_HALF), wuv(L.SPAR_X, L.SPAR_HALF), BLUE, 0.3, "[8 4] 0")
    # Diagonal carbon rods + spine walls + elevon hinge + elevon side cut lines
    for sgn in (-1, 1):
        draw_line(pg, wuv(L.DIAG_P0[0], sgn * L.DIAG_P0[1]), wuv(L.DIAG_P1[0], sgn * L.DIAG_P1[1]), BLUE, 0.3, "[8 4] 0")
        draw_line(pg, wuv(0, sgn * L.SPINE_WALL_Y), wuv(325, sgn * L.SPINE_WALL_Y), BLUE, 0.24, "[6 4] 0")
        # Elevon hinge line (orange dashed -> 45 deg underside bevel + top tape!)
        draw_line(pg, wuv(L.HINGE_X, sgn * L.ELEV_Y0), wuv(L.HINGE_X, sgn * L.ELEV_Y1), ORANGE, 0.38, "[3 3] 0")
        # Elevon side through-cuts (black solid!)
        draw_line(pg, wuv(L.HINGE_X, sgn * L.ELEV_Y0), wuv(L.LENGTH, sgn * L.ELEV_Y0), NAVY, 0.35)
        draw_line(pg, wuv(L.HINGE_X, sgn * L.ELEV_Y1), wuv(L.LENGTH, sgn * L.ELEV_Y1), NAVY, 0.35)
        # Servo cutout mark (23 x 12 mm at X=318, Y=±202)
        sx, sy = wuv(L.SERVO_X, sgn * L.SERVO_Y)
        draw_rect(pg, sx - 6, sy - 11.5, 12, 23, BLUE, 0.22)
    # CG mark at X=168.6
    for sgn in (-1, 1):
        cx, cy = wuv(168.6, sgn * 80)
        pg.draw_circle(pt(cx, cy), 4.5 * PT, color=rgb(RED), width=0.35 * PT)
        draw_line(pg, (cx - 6, cy), (cx + 6, cy), RED, 0.28)
        draw_line(pg, (cx, cy - 6), (cx, cy + 6), RED, 0.28)

    # Part labels
    names = {
        "W": ("W 主翼 760×475（黑实线切，橙虚线45°斜切铰链）", 450, 260, 1),
        "S1": ("S1 机背舱左壁 325×42", 18, 30, 0),
        "S2": ("S2 机背舱右壁", 858, 330, 0),
        "F1": ("F1 左翼尖 205×78", 22, 102, 0),
        "F2": ("F2 右翼尖 205×78", 718, 126, 0),
        "C": ("C 后斜盖", 12, 210, 0),
        "H": ("H 前盖 205×54", 11, 385, 0),
        "K0": ("K0 机腹固定龙骨 346×66.5", 660, 42, 0),
        "K": ("K 背鳍 130×45", 82, 198, 0),
        "G1": ("G1 龙骨加强", 90, 158, 0),
        "G2": ("G2 龙骨加强", 715, 180, 0),
        "T1": ("T1 试片", 780, 218, 0),
    }
    for k, (label_s, lx, ly, al) in names.items():
        if k == "W":
            txt(pg, lx, ly, label_s, 5.2, TEAL, True, align=0.5)
        elif k == "S2":
            txt(pg, 871, 275, "S2", 4.5, TEAL, True, align=0.5)
            txt(pg, 871, 290, "325×42", 3.6, GREY, False, align=0.5)
        else:
            txt(pg, lx, ly, label_s, 3.8, TEAL, True)
    txt(pg, 450, 185, "CG X168.6 (7.5% MAC)", 4.4, RED, True, align=0.5)
    txt(pg, 450, 316, "主碳杆 X295 (上下各580 mm)", 4.2, BLUE, True, align=0.5)
    txt(pg, 250, 462, "左升降副翼 280×55 (底面45°斜切)", 4.0, ORANGE, True, align=0.5)
    txt(pg, 650, 462, "右升降副翼 280×55 (底面45°斜切)", 4.0, ORANGE, True, align=0.5)
    txt(pg, 450, 495, "DD01 v0.3 · 纸燕 760 · 900×500×5 mm 单张魔术板 1:1 切割图（黑实线=切透，蓝虚线=定位，橙虚线=45°斜切铰链）", 3.6, GREY, True, align=0.5)

    out_path = OUT / "DD01-v03-900x500.pdf"
    doc.save(out_path, garbage=4, deflate=True, no_new_id=True)
    return out_path


# =============================================================================
# 2. Home-Printable 1:1 A4 Tiled Cutting Pattern (Calibration + 4x3 = 12 tiles)
# =============================================================================
def build_a4_tiles(master_path, pieces):
    masters = fitz.open(master_path)
    doc = fitz.open()

    # Page 1: 100x100 calibration & tiling index
    pg = doc.new_page(width=297 * PT, height=210 * PT)
    setup_fonts(pg)
    heading(pg, 1, 13, "1:1 家用打印校准页 & 拼纸索引",
            "选 A4 横向、单面、实际大小 100%（关闭适合纸张/无边距放大）。先只打第 1 页，量校准框横竖均为 99.5–100.5 mm 再打第 2–13 页。")
    draw_rect(pg, 16, 40, 100, 100, NAVY, 0.4)
    for j in range(1, 10):
        tick = 5 if j == 5 else 2.2
        draw_line(pg, (16 + 10 * j, 40), (16 + 10 * j, 40 + tick), NAVY, 0.25)
        draw_line(pg, (16, 40 + 10 * j), (16 + tick, 40 + 10 * j), NAVY, 0.25)
    txt(pg, 66, 88, "100 × 100 mm", 8.0, TEAL, True, align=0.5)
    txt(pg, 66, 98, "横竖分别量，取黑线中心距", 3.8, GREY, False, align=0.5)
    txt(pg, 16, 148, "允许误差：±0.5 mm（99.5–100.5 mm）。", 3.4, ORANGE, True)

    # Mini board map showing 4 cols x 3 rows grid
    ox, oy, sc = 132, 42, 0.165
    draw_rect(pg, ox, oy, 900 * sc, 500 * sc, NAVY, 0.3, SOFT)
    for k, poly in pieces.items():
        draw_poly(pg, [(ox + u * sc, oy + v * sc) for u, v in poly.exterior.coords], NAVY, 0.22, fill=PALE if k == "W" else WHITE)
    cols, dx, u0 = 4, 224, 0
    rows_n, dy, v0 = 3, 166, 0
    for r in range(rows_n):
        for c in range(cols):
            u, v = u0 + c * dx, v0 + r * dy
            draw_rect(pg, ox + u * sc, oy + v * sc, min(dx, 900 - u) * sc, min(dy, 500 - v) * sc, ORANGE, 0.2)
            idx = r * cols + c + 2
            txt(pg, ox + (u + dx * 0.45) * sc, oy + (v + dy * 0.52) * sc, f"P{idx:02d}", 3.6, ORANGE, True, align=0.5)

    notes = [
        "拼纸方法（共 12 张，3 行 × 4 列，覆盖整张 900 × 500 mm 魔术板）：",
        "1. 每张图面有效区 224 × 166 mm，四边自带 12 mm 重叠区和十字圆靶；沿右侧/下侧白边裁齐，透光对准十字圆靶粘贴。",
        "2. 拼好后复量总翼展 760 mm、主翼长 475 mm；误差超过 1 mm 请重查打印比例或拼缝。",
        "3. 用美纹纸胶带把整张大纸贴在 900×500 魔术板上，黑实线切透，蓝虚线和橙虚线用大头针扎点转印（铰链线不要一刀切透！）。",
    ]
    for i, t in enumerate(notes):
        txt(pg, 16, 162 + i * 7.2, t, 3.25, NAVY if i == 0 else GREY, i == 0)
    footer(pg, "DD01 v0.3 纸燕 760 · 第 01 页校准页 · 其余 12 页为 1:1 拼接切割纸样")

    # Pages 2..13: 3 rows x 4 cols, 12 mm overlap (tile size 236 x 178 mm centered on 297 x 210 A4)
    ov = 12.0
    tw, th = dx + ov, dy + ov
    covered = []
    for r in range(rows_n):
        for c in range(cols):
            u = u0 + c * dx - ov / 2.0
            v = v0 + r * dy - ov / 2.0
            pg = doc.new_page(width=297 * PT, height=210 * PT)
            setup_fonts(pg)
            x0 = (297.0 - tw) / 2.0
            y0 = 16.0
            src = rct(u, v, tw, th) & masters[0].rect
            if not src.is_empty:
                dst = src + ((x0 - u) * PT, (y0 - v) * PT, (x0 - u) * PT, (y0 - v) * PT)
                pg.show_pdf_page(dst, masters, 0, clip=src, keep_proportion=False)
            covered.append(box(u, v, u + tw, v + th))
            pno = len(doc)
            txt(pg, x0, 11.2, f"DD01 v0.3  /  第 {r + 1} 行 第 {c + 1} 列 (R{r + 1}C{c + 1})", 4.0, TEAL, True)
            txt(pg, x0 + tw, 11.2, f"1:1 实际大小 100%   ·   {pno:02d} / 13", 3.4, GREY, True, align=1)
            for cx in (x0 + ov / 2, x0 + tw - ov / 2):
                for cy in (y0 + ov / 2, y0 + th - ov / 2):
                    draw_line(pg, (cx - 3.5, cy), (cx + 3.5, cy), GREY, 0.2)
                    draw_line(pg, (cx, cy - 3.5), (cx, cy + 3.5), GREY, 0.2)
                    pg.draw_circle(pt(cx, cy), 1.8 * PT, color=rgb(GREY), width=0.18 * PT)
            rx = x0 + tw - 100
            draw_line(pg, (rx, 200), (rx + 100, 200), TEAL, 0.28)
            for k in range(11):
                draw_line(pg, (rx + k * 10, 198), (rx + k * 10, 200.5), TEAL, 0.22)
            txt(pg, rx - 3, 200.5, "100 mm 复核尺", 3.0, TEAL, True, align=1)
            txt(pg, x0, 200.5, f"板坐标 U={u + ov / 2:.0f}..{u + tw - ov / 2:.0f}, V={v + ov / 2:.0f}..{v + th - ov / 2:.0f} mm（四边 12 mm 重叠）", 2.9, GREY)

    assert union_all(covered).covers(union_all(list(pieces.values())).buffer(0.5))
    out_path = OUT / "DD01-v03-A4-tiles.pdf"
    doc.save(out_path, garbage=4, deflate=True, no_new_id=True)
    masters.close()
    return out_path


# =============================================================================
# 3. 5-Page Illustrated Engineering & Build Guide (DD01-v03-guide.pdf)
# =============================================================================
def build_guide(summary, pieces):
    doc = fitz.open()
    m = summary["planform"]
    ds = summary["directional"]
    cl = summary["clearance"]

    # ---------------- PAGE 1: Plan View & v0.2 -> v0.3 Optimization Overview ----------------
    pg = doc.new_page(width=297 * PT, height=210 * PT)
    setup_fonts(pg)
    heading(pg, 1, 5, "DD01 v0.3 · 纸燕 760 俯视总图与核心升级",
            "保留蛋蛋折纸的斜前缘、宽直后缘、上折翼尖与中央三角折片；一次性解决 v0.2 的航向偏弱、压头、打桨、电池倒挂和舵面卡死。")

    # Plan view sized cleanly inside Y=42..172 (sc=0.168 -> 760*0.168 = 127.7 mm tall!)
    sc, ox, oy = 0.168, 42.0, 108.0

    def fp(x, y):
        return (ox + x * sc, oy + y * sc)

    draw_poly(pg, [fp(x, y) for x, y in L.OUTLINE + [L.OUTLINE[0]]], NAVY, 0.35, fill=SOFT)
    for sgn in (-1, 1):
        ep = [(L.HINGE_X, sgn * L.ELEV_Y0), (L.LENGTH, sgn * L.ELEV_Y0),
              (L.LENGTH, sgn * L.ELEV_Y1), (L.HINGE_X, sgn * L.ELEV_Y1)]
        draw_poly(pg, [fp(x, y) for x, y in ep + [ep[0]]], NAVY, 0.25, fill=PALE)
        draw_line(pg, fp(L.HINGE_X, sgn * L.ELEV_Y0), fp(L.HINGE_X, sgn * L.ELEV_Y1), ORANGE, 0.55)
        draw_line(pg, fp(290, sgn * L.HALF), fp(495, sgn * L.HALF), NAVY, 1.15)
        draw_line(pg, fp(0, sgn * L.SPINE_WALL_Y), fp(325, sgn * L.SPINE_WALL_Y), NAVY, 0.4)
        draw_line(pg, fp(0, sgn * L.SPINE_WALL_Y), fp(65, sgn * L.SPINE_WALL_Y), ORANGE, 0.85)
        draw_line(pg, fp(L.DIAG_P0[0], sgn * L.DIAG_P0[1]), fp(L.DIAG_P1[0], sgn * L.DIAG_P1[1]), BLUE, 0.65)
        jx, jy = fp(L.SPAR_X - 2, sgn * L.DIAG_P1[1])
        draw_rect(pg, jx - 2.6, jy - 1.7, 5.2, 3.4, ORANGE, 0.22, WOOD_C)
        sx, sy = fp(L.SERVO_X, sgn * L.SERVO_Y)
        draw_rect(pg, sx - 2.4, sy - 1.3, 4.8, 2.6, NAVY, 0.2, NAVY)
        draw_line(pg, fp(L.SERVO_X + 5, sgn * L.SERVO_Y), fp(L.HINGE_X + 12, sgn * L.SERVO_Y), RED, 0.35)

    draw_line(pg, fp(L.SPAR_X, -L.SPAR_HALF), fp(L.SPAR_X, L.SPAR_HALF), BLUE, 0.8)
    draw_line(pg, fp(345, 0), fp(475, 0), ORANGE, 0.95)
    draw_rect(pg, *fp(-3, -25), 3 * sc, 50 * sc, ORANGE, 0.25, WOOD_C)
    draw_rect(pg, *fp(-31, -14), 28 * sc, 28 * sc, NAVY, 0.25, "F08A3C")
    draw_line(pg, fp(L.PROP_X, -L.PROP_R), fp(L.PROP_X, L.PROP_R), NAVY, 0.85)
    draw_rect(pg, *fp(L.ESC_X - 29, -13), 58 * sc, 26 * sc, NAVY, 0.22, "D97B7B")
    draw_rect(pg, *fp(L.BAT_DEFAULT_X - 53, -17.5), 106 * sc, 35 * sc, NAVY, 0.25, "1E6A73")
    draw_rect(pg, *fp(L.RX_X - 24, -13.5), 48 * sc, 27 * sc, NAVY, 0.22, "4E7D9A")
    cx, cy = fp(summary["cg_x"], 0)
    pg.draw_circle(pt(cx, cy), 2.1 * PT, color=rgb(RED), width=0.4 * PT, fill=rgb(WHITE))
    draw_line(pg, (cx - 2.1, cy), (cx + 2.1, cy), RED, 0.25)
    draw_line(pg, (cx, cy - 2.1), (cx, cy + 2.1), RED, 0.25)
    nx, ny = fp(summary["np_x"], 0)
    draw_poly(pg, [(nx, ny + 2.5), (nx - 2.0, ny + 6.0), (nx + 2.0, ny + 6.0), (nx, ny + 2.5)], TEAL, 0.3, fill=PALE)

    # Clean, non-overlapping callouts outside the wing contour!
    txt(pg, 14, 72, "① 前拉电机 + 50×50 木座", 2.9, ORANGE, True)
    draw_line(pg, (38, 74), fp(-12, -26), ORANGE, 0.22)
    txt(pg, 14, 52, "② 机背舱：电调/电池/接收机全在翼上", 2.9, TEAL, True)
    draw_line(pg, (58, 54), fp(120, -24), TEAL, 0.22)
    txt(pg, 14, 152, "③ 斜碳杆直顶前座木侧片(无空档)", 2.9, BLUE, True)
    draw_line(pg, (55, 149), fp(120, 128), BLUE, 0.22)
    txt(pg, 100, 38.5, "④ 翼尖垂尾加高至 78 mm 并后延", 2.9, NAVY, True)
    txt(pg, 102, 177.5, "⑤ 升降副翼 45° 斜切 + 胶带铰链(±35°)", 2.9, ORANGE, True)
    txt(pg, cx - 10, cy - 8, f"CG X{summary['cg_x']:.1f}", 2.85, RED, True)
    txt(pg, nx - 2, ny + 10.5, f"NP X{summary['np_x']:.1f}", 2.8, TEAL, True)

    # Right panel: v0.2 vs v0.3 comparison table
    tx, ty = 184, 37
    txt(pg, tx, ty, "v0.2 → v0.3 关键指标升级对比", 4.0, NAVY, True)
    cols_w = [34, 30, 37]
    tbl = [
        ("工程项目", "v0.2 现状", "v0.3 优化后"),
        ("翼展 × 翼身长", "660 × 480 mm", "760 × 475 mm"),
        ("面积 / 翼载", "23.3 dm² / 22.6", f"{m['area_dm2']:.1f} dm² / {summary['wing_loading']:.1f} g/dm²"),
        ("整机估重 / 重心", "525.6 g / X169.4", f"{summary['auw_g']:.1f} g / X{summary['cg_x']:.1f}"),
        ("名义静裕度", "6.6% MAC", f"{summary['static_margin_pct']:.1f}% MAC (零配重)"),
        ("净航向稳定 Vv", "0.0214 (偏弱)", f"{ds['vv_net']:.4f} (+50%)"),
        ("桨隙 0° / -10°", "18.8 / 4.8 mm", f"{cl['0']:.1f} / {cl['-10']:.1f} mm"),
        ("桨隙 -15° 低头", "-2.3 mm (触地)", f"+{cl['-15']:.1f} mm (安全)"),
        ("拉力线高出重心", "+21.9 mm (压头)", f"+{summary['thrust_dz']:.1f} mm (垫3°上拉)"),
        ("电池受力方式", "翼下倒挂受拉", "翼上受压 + 木底板"),
        ("手抛抓握点", "可拆腹盖(易脱)", "固定机腹龙骨(牢靠)"),
        ("升降副翼行程", "15.7° 即卡死", "45° 斜切 ≥ ±35°"),
        ("斜杆→前座传力", "隔 16.5 mm 泡沫", "直顶木侧片闭合桁架"),
        ("用料占用", "1 板 + 2 碳杆", "1 板 + 2 碳杆(余27)"),
    ]
    for r_i, row in enumerate(tbl):
        ry = ty + 4.5 + r_i * 9.7
        bg = NAVY if r_i == 0 else (SOFT if r_i % 2 else WHITE)
        draw_rect(pg, tx, ry, sum(cols_w), 9.7, None, 0, bg)
        xx = tx
        for c_i, (val, cw) in enumerate(zip(row, cols_w)):
            col = WHITE if r_i == 0 else (RED if c_i == 1 and r_i in (5, 7, 8, 9, 10, 11) else (TEAL if c_i == 2 else NAVY))
            txt(pg, xx + 1.8, ry + 6.4, val, 2.8, col, r_i == 0 or c_i == 2, max_w=cw - 3)
            xx += cw
    draw_rect(pg, tx, ty + 4.5, sum(cols_w), len(tbl) * 9.7, GREY, 0.25)

    draw_rect(pg, 12, 182.5, 273, 13.5, PALE, 0, PALE)
    txt(pg, 17, 188, "核心结论：仍然只用 1 张 900×500 魔术板 + 2 根 1 m 碳杆 + 已购单套电装，全部电子件上移免开主翼大孔，结构闭环。", 3.15, TEAL, True)
    txt(pg, 17, 193.5, "保留蛋蛋纸飞机的视觉特征（斜前缘、宽直后缘、中央腹脊、上折翼尖与尾部小三角 K），更耐摔、更稳飞。", 3.0, NAVY)
    footer(pg)

    # ---------------- PAGE 2: Side Profile, Thrust Line & Motor Mount Detail ----------------
    pg = doc.new_page(width=297 * PT, height=210 * PT)
    setup_fonts(pg)
    heading(pg, 2, 5, "侧视剖面    /    机背电池舱、固定龙骨与前座传力",
            "电池和电调全放主翼上方受压承托；机腹改为轻量固定手抛龙骨，前端着地点移到 X10，大幅缩短力臂保护 6040 桨。")

    sc, ox, oz = 0.42, 56.0, 96.0

    def fs(x, z):
        return (ox + x * sc, oz - z * sc)

    draw_line(pg, fs(-65, L.SKID_Z_GROUND), fs(510, L.SKID_Z_GROUND), GREY, 0.25, "[2 2] 0")
    t15 = math.radians(15)
    draw_line(pg, fs(L.KEEL_SKID_X0, L.SKID_Z_GROUND),
              fs(-65, L.SKID_Z_GROUND + (L.KEEL_SKID_X0 + 65) * math.tan(t15)), ORANGE, 0.35, "[4 2] 0")
    txt(pg, 14, 134, "低头 15° 地面线 (仍余 6.2 mm)", 2.8, ORANGE, True)
    draw_line(pg, (46, 130.5), fs(-25, L.SKID_Z_GROUND + 35 * math.tan(t15)), ORANGE, 0.22)
    txt(pg, *fs(355, L.SKID_Z_GROUND - 6), "水平硬地 (Z = -72)", 2.8, GREY)

    draw_rect(pg, *fs(0, L.Z_TOP), L.LENGTH * sc, L.PLATE_T * sc, NAVY, 0.35, SOFT)
    draw_poly(pg, [fs(x, L.Z_TOP + z) for x, z in L.SPINE_WALL_PTS + [L.SPINE_WALL_PTS[0]]], NAVY, 0.35, fill="DCE8EE")
    draw_poly(pg, [fs(x, L.Z_BOT - d) for x, d in L.KEEL_PTS + [L.KEEL_PTS[0]]], TEAL, 0.4, fill=PALE)
    draw_rect(pg, *fs(L.KEEL_SKID_X0, L.KEEL_Z_BOT), 200 * sc, 3.0 * sc, ORANGE, 0.25, WOOD_C)
    draw_poly(pg, [fs(x, L.Z_TOP + z) for x, z in L.FIN_PTS + [L.FIN_PTS[0]]], NAVY, 0.3, fill=SOFT)
    draw_poly(pg, [fs(x, L.Z_TOP + z) for x, z in L.CREST_PTS + [L.CREST_PTS[0]]], ORANGE, 0.35, fill=WARM)
    draw_rect(pg, *fs(L.ESC_X - 29, L.Z_TOP + 16), 58 * sc, 16 * sc, NAVY, 0.25, "D97B7B")
    draw_rect(pg, *fs(L.BAT_DEFAULT_X - 50, L.Z_TOP + 3), 100 * sc, 3 * sc, ORANGE, 0.2, WOOD_C)
    draw_rect(pg, *fs(L.BAT_DEFAULT_X - 53, L.Z_TOP + 3 + L.BAT_H), L.BAT_LEN * sc, L.BAT_H * sc, NAVY, 0.3, "1E6A73")
    draw_rect(pg, *fs(L.RX_X - 24, L.Z_TOP + 15), 48 * sc, 15 * sc, NAVY, 0.25, "4E7D9A")
    draw_rect(pg, *fs(-3, 45.5), 3 * sc, 50 * sc, ORANGE, 0.3, WOOD_C)
    draw_rect(pg, *fs(0, 20), 65 * sc, 20 * sc, ORANGE, 0.3, WOOD_C)
    draw_rect(pg, *fs(-31, L.MOTOR_Z + 14), 28 * sc, 28 * sc, NAVY, 0.3, "F08A3C")
    draw_line(pg, fs(L.PROP_X, L.MOTOR_Z - L.PROP_R), fs(L.PROP_X, L.MOTOR_Z + L.PROP_R), NAVY, 1.0)
    cgx, cgz = summary["cg_x"], summary["cg_z"]
    draw_line(pg, fs(-62, L.MOTOR_Z + 22 * math.tan(math.radians(3.3))), fs(cgx + 30, cgz - 30 * math.tan(math.radians(3.3))), RED, 0.35, "[5 2] 0")
    cx, cz = fs(cgx, cgz)
    pg.draw_circle(pt(cx, cz), 2.5 * PT, color=rgb(RED), width=0.45 * PT, fill=rgb(WHITE))

    txt(pg, *fs(-60, 108), "6040 桨盘 Ø152.4", 3.0, NAVY, True)
    txt(pg, *fs(15, 58), "电调(X32) + 3S 2200 电池(X135) 全在翼上", 3.0, TEAL, True)
    txt(pg, *fs(235, 36), "iA6B 接收机", 2.9, NAVY, True)
    txt(pg, *fs(350, 88), "翼尖垂尾 78 mm 高", 3.0, NAVY, True)
    txt(pg, *fs(395, 52), "背鳍 K (45 mm)", 2.9, ORANGE, True)
    txt(pg, *fs(70, -45), "固定手抛龙骨(抓这里抛！)", 3.0, TEAL, True)
    txt(pg, *fs(70, -82), "椴木耐磨条 200×5.5 mm", 2.9, ORANGE, True)
    txt(pg, cx - 22, cz - 14, f"立体 CG (X{cgx:.0f}, Z+{cgz:.0f})", 2.85, RED, True)
    draw_line(pg, (cx - 4, cz - 12), (cx - 1, cz - 2.5), RED, 0.22)

    draw_rect(pg, 12, 142, 134, 52, WARM, 0, WARM)
    txt(pg, 17, 149, "前座木盒 & 3° 上拉角垫片做法", 3.9, ORANGE, True)
    m_notes = [
        "1. 防火墙 50×50×3 椴木片立在 X0（下沿齐平翼底 Z-4.5，上沿 Z+45.5）。",
        "2. 两片 65×20 椴木侧片粘在防火墙后两侧，紧贴机背舱壁内侧与主翼面。",
        "3. 左右斜碳杆前端在 (X5, Y±25.5) 直接顶住并热熔胶+纤维带绑死在侧片旁。",
        "4. 电机中心距防火墙上沿 21.5 mm（即 Z=+24 mm），中心开 Ø10 让轴孔。",
        f"5. 电机轴高出垂向重心 {summary['thrust_dz']:.1f} mm，在电机十字座【下面两颗螺丝】后",
        f"   各垫约 1.5 mm（2–3 片 M3 垫片），使电机前端略上仰 ~{summary['up_thrust_deg']:.1f}°，加油门不压头！",
    ]
    for i, t in enumerate(m_notes):
        txt(pg, 17, 156 + i * 5.8, t, 2.95, NAVY)

    draw_rect(pg, 151, 142, 134, 52, SOFT, 0, SOFT)
    txt(pg, 156, 149, "升降副翼 45° 斜切胶带铰链（替代 1.5 mm 方缝）", 3.9, TEAL, True)
    bx, by = 160, 166
    draw_poly(pg, [(bx, by), (bx + 36, by), (bx + 36, by + 7), (bx, by + 7), (bx, by)], NAVY, 0.35, fill=WHITE)
    draw_poly(pg, [(bx + 36.5, by), (bx + 76, by), (bx + 76, by + 7), (bx + 43.5, by + 7), (bx + 36.5, by)], NAVY, 0.35, fill=PALE)
    draw_line(pg, (bx + 26, by - 0.6), (bx + 48, by - 0.6), ORANGE, 1.1)
    txt(pg, bx + 20, by - 3, "20 mm 纤维胶带贴顶面(零漏风)", 2.8, ORANGE, True)
    txt(pg, bx + 38, by + 12, "底面削 45° V 槽 → 双向 ≥ ±35° 不卡死", 2.8, TEAL, True)
    h_notes = [
        "· v0.2 方边 1.5 mm 缝在下打舵 15.7° 就顶死；改斜切彻底解决。",
        "· 上打舵满行程时在底面 V 槽内再贴一条纤维胶带双面防撕。",
        "· 不必使用小合页（5 mm PP 板开槽插合页反而容易撕裂）。",
    ]
    for i, t in enumerate(h_notes):
        txt(pg, 156, 181.5 + i * 4.5, t, 2.8, NAVY)
    footer(pg)

    # ---------------- PAGE 3: Aero Stability, Balance & Battery Travel ----------------
    pg = doc.new_page(width=297 * PT, height=210 * PT)
    setup_fonts(pg)
    heading(pg, 3, 5, "气动稳定性复算与全机质量账本",
            "全部电子件沿用你们实称数据；电池可在 X123–160 无干涉滑动 37 mm，覆盖不同尾部配重与飞手手感。")

    txt(pg, 14, 37.5, "一、v0.3 质量与重心账本（默认电池中心 X135）", 3.85, NAVY, True)
    cw = [66, 20, 20, 20, 24]
    hdr = ("部件名称", "质量 g", "中心 X", "高度 Z", "依据")
    y0 = 41.5
    rh = 5.95
    draw_rect(pg, 14, y0, sum(cw), 6.8, None, 0, NAVY)
    xx = 14
    for v, w in zip(hdr, cw):
        txt(pg, xx + 1.5, y0 + 4.8, v, 2.75, WHITE, True, max_w=w - 2.5)
        xx += w
    for idx, r in enumerate(L.ROWS):
        ry = y0 + 6.8 + idx * rh
        bg = SOFT if idx % 2 else WHITE
        draw_rect(pg, 14, ry, sum(cw), rh, None, 0, bg)
        vals = (r["name"], f"{r['g']:.2f}", f"{r['x']:.1f}", f"{r['z']:+.1f}", r["source"])
        xx = 14
        for ci, (v, w) in enumerate(zip(vals, cw)):
            txt(pg, xx + 1.5, ry + 4.2, v, 2.6, NAVY, ci == 0 and r["code"] == "bat", max_w=w - 2.2)
            xx += w
    ry_tot = y0 + 6.8 + len(L.ROWS) * rh
    draw_rect(pg, 14, ry_tot, sum(cw), 7.0, None, 0, PALE)
    tot_vals = ("整机合计（零配重）", f"{summary['auw_g']:.1f}", f"X{summary['cg_x']:.1f}", f"Z+{summary['cg_z']:.1f}", f"静裕度 {summary['static_margin_pct']:.1f}%")
    xx = 14
    for v, w in zip(tot_vals, cw):
        txt(pg, xx + 1.5, ry_tot + 5.0, v, 2.75, TEAL, True, max_w=w - 2)
        xx += w
    draw_rect(pg, 14, y0, sum(cw), (ry_tot + 7.0) - y0, GREY, 0.25)

    rx, ry = 171, 37.5
    txt(pg, rx, ry, "二、电池滑动配平与尾部增重裕量", 3.85, NAVY, True)
    bcw = [34, 26, 26, 28]
    bhdr = ("装机情形", "电池 X123", "默认 X135", "电池 X160")
    draw_rect(pg, rx, ry + 4.5, sum(bcw), 7.5, None, 0, NAVY)
    xx = rx
    for v, w in zip(bhdr, bcw):
        txt(pg, xx + 1.5, ry + 9.7, v, 2.75, WHITE, True)
        xx += w
    for ri, (label_t, te) in enumerate([("标准装机", 0.0), ("尾端 +10 g", 10.0), ("尾端 +20 g", 20.0)]):
        rry = ry + 12.0 + ri * 7.8
        draw_rect(pg, rx, rry, sum(bcw), 7.8, None, 0, SOFT if ri % 2 else WHITE)
        vals = [label_t] + [f"X{L.balance(bx, tail_extra=te)[1]:.1f}" for bx in (123, 135, 160)]
        xx = rx
        for ci, (v, w) in enumerate(zip(vals, bcw)):
            txt(pg, xx + 1.5, rry + 5.3, v, 2.8, TEAL if ci == 2 and ri == 0 else NAVY, ci == 0)
            xx += w
    draw_rect(pg, rx, ry + 4.5, sum(bcw), 7.5 + 3 * 7.8, GREY, 0.25)
    txt(pg, rx, ry + 41.5, "· 首飞推荐把重心调在 X165–170（静裕度 7–8.5% MAC）。", 2.9, TEAL, True)
    txt(pg, rx, ry + 47.5, "· 电池每前移 10 mm，整机重心前移 3.1 mm，轻松吸收 +15 g 尾重。", 2.85, NAVY)

    txt(pg, rx, 97, "三、航向稳定性与飞行速度评估", 3.85, NAVY, True)
    aero_lines = [
        f"· 两片 78 mm 翼尖 + 45 mm 背鳍 K 侧面积 = {ds['fins_area_cm2']:.1f} cm²。",
        f"· 垂尾容积系数 Vv = {ds['vv_fins']:.4f}；扣除机身侧投影后净 Vv = {ds['vv_net']:.4f}。",
        "  （v0.2 仅 0.0214 偏弱；v0.3 提升 50%，进入飞翼稳定区间。）",
        f"· 翼载 {summary['wing_loading']:.1f} g/dm²（展弦比 {m['ar']:.2f}），估算巡航 22–26 km/h。",
        "· 若以后换 3S 1300 mAh（~105 g）电池，全重降至 ~470 g，翼载",
        "  18.0 g/dm²，滑翔更慢更温和（电池往前挪 15 mm 即可配平）。",
    ]
    for i, t in enumerate(aero_lines):
        txt(pg, rx, 104 + i * 6.0, t, 2.85, NAVY)

    draw_rect(pg, rx, 146, 114, 46, WARM, 0, WARM)
    draw_rect(pg, rx, 146, 2.0, 46, RED, 0, RED)
    txt(pg, rx + 6, 154, "重要安全红线：拆动力件禁止直接手抛！", 3.3, RED, True)
    warn_lines = [
        f"· 只拆桨和电机 → 重心后移至 X{summary['cg_no_motor']:.1f}",
        f"· 再拆电调 → 重心后移至 X{summary['cg_no_power']:.1f}（已超过中性点 X{summary['np_x']:.1f}！）",
        "· 断电试重心或静态滑翔必须用等重惰性配重块替代电机。",
        "· 6040 桨占翼展 20%，首飞手抛给 60–70% 油门即可，",
        "  切忌一离手推满油门防止反扭滚转。",
    ]
    for i, t in enumerate(warn_lines):
        txt(pg, rx + 6, 161.5 + i * 5.6, t, 2.75, NAVY)
    footer(pg)

    # ---------------- PAGE 4: Single-Board PP Nesting + Wood + Carbon Cut List ----------------
    pg = doc.new_page(width=297 * PT, height=210 * PT)
    setup_fonts(pg)
    heading(pg, 4, 5, "单张魔术板排样    /    椴木片与碳杆下料表",
            "1 张 900×500×5 mm 魔术板切完全部 12 件泡沫（最小间距 6.0 mm）；2 根 1 m 碳杆各余 26.8 mm；3 片椴木（已购 10 片）。")

    bx, by, bsc = 14.0, 36.0, 0.21
    draw_rect(pg, bx, by, 900 * bsc, 500 * bsc, NAVY, 0.35, WHITE)
    for k, poly in pieces.items():
        fill_c = SOFT if k == "W" else (WARM if k in ("K0", "K") else (PALE if k.startswith("F") else "E7EEF3"))
        draw_poly(pg, [(bx + u * bsc, by + v * bsc) for u, v in poly.exterior.coords], NAVY, 0.25, fill=fill_c)
        c = poly.centroid
        txt(pg, bx + c.x * bsc, by + c.y * bsc + 1.2, k, 2.8 if k != "W" else 4.2, TEAL if k == "W" else NAVY, True, align=0.5)
    txt(pg, bx, by + 110, "900 × 500 × 5 mm 单张板排样缩略图（1:1 切割请印 DD01-v03-A4-tiles.pdf 或 DD01-v03-900x500.pdf）", 2.9, GREY)

    px, py = 208, 39
    txt(pg, px, py, "泡沫板件清单（12 件）", 3.7, TEAL, True)
    plist = [
        ("W", "主翼 760×475（含两片升降副翼）"),
        ("F1/F2", "左右翼尖垂尾 205×78 ×2"),
        ("K", "尾部中央三角背鳍 130×45"),
        ("S1/S2", "机背设备舱侧壁 325×42 ×2"),
        ("H / C", "前活动盖 205×54 / 后斜盖 127×54"),
        ("K0", "机腹固定手抛龙骨 346×66.5"),
        ("G1/G2", "龙骨防侧倾三角加强 150×20 ×2"),
        ("T1", "74×42 胶水相容性试片（先切先测）"),
    ]
    for i, (code, desc) in enumerate(plist):
        txt(pg, px, py + 6.5 + i * 11.8, code, 3.0, ORANGE, True)
        txt(pg, px, py + 11.2 + i * 11.8, desc, 2.7, NAVY, max_w=76)

    wy = 154
    txt(pg, 14, wy, "椴木片下料（用已购 10 片中的 3 片，每片 100×50 mm，留 ≥1 mm 锯缝）", 3.5, TEAL, True)
    wsc = 0.56
    for si, sheet in enumerate(L.WOOD_SLOTS):
        sx = 14 + si * 62
        sy = wy + 4
        draw_rect(pg, sx, sy, 100 * wsc, 50 * wsc, NAVY, 0.3, WHITE)
        for name, x, y, w, h in sheet:
            draw_rect(pg, sx + x * wsc, sy + y * wsc, w * wsc, h * wsc, ORANGE, 0.25, WOOD_C)
            short_n = name.replace("前座侧传力片", "侧片").replace("电池受压底板", "电池底板").replace("腹底耐磨条", "耐磨条").replace("前座防火墙", "防火墙").replace("杆端搭片", "搭片")
            txt(pg, sx + (x + w / 2) * wsc, sy + (y + h / 2) * wsc + 1.0, short_n, 2.25, NAVY, True, max_w=w * wsc - 1, align=0.5)
        txt(pg, sx + 50 * wsc, sy + 50 * wsc + 4.5, f"木片 #{si + 1}", 2.7, GREY, True, align=0.5)

    cx0, cy0 = 204, 154
    txt(pg, cx0, cy0, "碳杆下料（仅需 2 根 × 1 m × Ø3 mm）", 3.5, TEAL, True)
    for ri, (label_r, seg1, seg2) in enumerate([
        ("碳杆 1", "上主碳杆 580", "左斜杆 389"),
        ("碳杆 2", "下主碳杆 580", "右斜杆 389"),
    ]):
        ry = cy0 + 6 + ri * 14
        txt(pg, cx0, ry + 3.5, label_r, 2.8, NAVY, True)
        bx_r = cx0 + 14
        draw_rect(pg, bx_r, ry, 68, 5.2, GREY, 0.2, SOFT)
        draw_rect(pg, bx_r, ry, 68 * 0.58, 5.2, NAVY, 0.2, BLUE)
        draw_rect(pg, bx_r + 68 * 0.585, ry, 68 * 0.389, 5.2, NAVY, 0.2, TEAL)
        txt(pg, bx_r + 19, ry + 3.7, seg1, 2.4, WHITE, True, align=0.5)
        txt(pg, bx_r + 53, ry + 3.7, seg2, 2.4, WHITE, True, align=0.5)
    txt(pg, cx0, cy0 + 35, f"每根用 {summary['carbon_per_rod_mm']:.1f} mm + 4 mm 切缝，余 {summary['carbon_spare_mm']:.1f} mm。", 2.8, GREY)
    footer(pg)

    # ---------------- PAGE 5: Build Sequence, FS-i6X Elevon Setup & Preflight ----------------
    pg = doc.new_page(width=297 * PT, height=210 * PT)
    setup_fonts(pg)
    heading(pg, 5, 5, "装机步骤、富斯 FS-i6X 混控与首飞检查",
            "与 SU-27 独立保存模型位（Model 2），换机必重新核对舵向、混控与失控保护。")

    left_steps = [
        ("一、结构制作顺序（由成人操作刀具与热熔胶）", TEAL, True),
        ("1. 先切试片 T1：测试泡沫胶与热熔胶在 PP 魔术板和椴木上的粘接强度。", NAVY, False),
        ("2. 切板转印：按 1:1 纸样切出全部 12 件；蓝虚线与橙虚线扎点连线。", NAVY, False),
        ("3. 埋/贴主碳杆：上表面与下表面 X295 各粘一根 580 mm 碳杆，纤维胶带压牢。", NAVY, False),
        ("4. 装机腹龙骨与斜碳杆：沿翼底中线粘 K0 龙骨 + 两侧 G1/G2 三角加强，", NAVY, False),
        ("   龙骨底边粘 2 条 100×5.5 椴木耐磨条并用纤维胶带从前到后包住；", NAVY, False),
        ("   翼底贴两根 389 mm 斜碳杆，后端用 24×16 椴木搭片与下主碳杆粘牢。", NAVY, False),
        ("5. 装前座木盒：50×50 防火墙 + 两片 65×20 侧片粘成 U 型座，紧贴机背", NAVY, False),
        ("   侧壁 S1/S2 与主翼，让斜碳杆前端直接顶死侧片后用热熔胶填角加固。", NAVY, False),
        ("6. 装机背舱与垂尾：粘电池受压木底板（留穿绑带槽），粘 S1/S2、后斜盖 C、", NAVY, False),
        ("   翼尖 F1/F2（严格 90° 垂直对称）及背鳍 K；前盖 H 开 4 条散热缝并用磁铁固定。", NAVY, False),
        ("7. 做 45° 舵面：沿橙线切开升降副翼，底面削 45° V 槽，顶面贴 20 mm 纤维胶带。", NAVY, False),
        ("8. 装舵机与电机：MG90S 装在 (X318, Y±202)，先通电回中再装摆臂；", NAVY, False),
        ("   电机十字座【下面两颗螺丝】垫 1.5 mm 垫片（~3° 上拉角）。", NAVY, False),
    ]
    y = 40
    for s, c, b in left_steps:
        txt(pg, 14, y, s, 3.6 if b else 2.95, c, b, max_w=134)
        y += 7.2 if b else 5.8

    right_steps = [
        ("二、富斯 FS-i6X + iA6B 接线与飞翼混控（全程拆桨！）", TEAL, True),
        ("· 通道接线：CH1 = 左升降副翼，CH2 = 右升降副翼，CH3 = 30A 电调。", NAVY, False),
        ("· 独立模型位：在 FS-i6X 选 Model 2，命名 DD01（绝不覆盖 SU-27！）。", NAVY, False),
        ("· 开启 Elevon 混控：Functions setup → Elevon → State: On，", NAVY, False),
        ("  初始 CH1 = 50%–60%，CH2 = 50%–60%（飞翼灵敏，切忌开 100%）。", NAVY, False),
        ("· 核对舵向（从机尾向前看）：", ORANGE, True),
        ("  - 拉杆（抬头）：左右舵面【同时向上】偏转；", NAVY, False),
        ("  - 推杆（低头）：左右舵面【同时向下】偏转；", NAVY, False),
        ("  - 右副翼：右舵面【向上】，左舵面【向下】。", NAVY, False),
        ("  方向不对时先调 Reverse，再对调 CH1/CH2 插口。", GREY, False),
        ("· 永久上反配平（飞翼必设！）：中立位时两片升降副翼后缘同时", RED, True),
        ("  微微向上翘起 3–4 mm（约 4°–5°），否则平飞会一直低头。", RED, False),
        ("· 设失控保护 Failsafe：CH3 = -100%（丢信号立刻停桨）。", NAVY, False),
    ]
    y = 40
    for s, c, b in right_steps:
        txt(pg, 155, y, s, 3.6 if b else 2.95, c, b, max_w=130)
        y += 7.2 if b else 5.8

    draw_rect(pg, 12, 134, 273, 59, WARM, 0, WARM)
    draw_rect(pg, 12, 134, 2.2, 59, ORANGE, 0, ORANGE)
    txt(pg, 18, 142, "三、装桨与首飞前的 5 条停止条件（少一条都不要飞）", 3.9, ORANGE, True)
    stops = [
        "1. 【称重与托重心】整机装齐电池、绑带、舱盖后，手指托在翼下 X165–170 处必须水平或机头微沉（绝不能晚于 X178）。",
        "2. 【纸圆盘复核】拆桨状态下用 Ø152 mm 纸圆盘套在电机轴上，检查机腹落地水平与低头 10°–15° 均不擦地、不刮机头。",
        "3. 【转向与拉力】装好 6040 桨后，成人从机腹龙骨稳固抓握，轻推 20% 油门确认向前拉、无剧烈震动（反了就对调任意两根电机线）。",
        "4. 【手抛姿势】成人抓固定机腹龙骨，给 60–70% 油门，迎风平直略微上仰（~10°）有力推出，切忌满油门猛推防反扭滚转。",
        "5. 【物料与轮换】与 SU-27 共用接收机/电调时，每次换机必须检查 Model 编号并重新核对舵向；建议先做 A4 纸模翼尖对照再裁整板。",
    ]
    for i, t in enumerate(stops):
        txt(pg, 18, 150.5 + i * 8.2, t, 3.0, NAVY, max_w=263)
    footer(pg)

    out_pdf = OUT / "DD01-v03-guide.pdf"
    doc.save(out_pdf, garbage=4, deflate=True, no_new_id=True)
    with fitz.open(out_pdf) as d:
        assert len(d) == 5
        for i in range(5):
            d[i].get_pixmap(matrix=fitz.Matrix(2.2, 2.2)).save(VIEWS / f"p{i + 1}.png")
    return out_pdf


def main():
    summary, pieces = L.run_checks(recompute_vlm=False)
    master = build_master_board(pieces)
    tiles = build_a4_tiles(master, pieces)
    guide = build_guide(summary, pieces)
    # Render master board preview PNG
    with fitz.open(master) as d:
        d[0].get_pixmap(matrix=fitz.Matrix(0.7, 0.7)).save(VIEWS / "board-map.png")
    print("Generated:", master.name, tiles.name, guide.name, "+ 6 PNG previews")


if __name__ == "__main__":
    main()
