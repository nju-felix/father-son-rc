"""DD01 v0.4 / F1. Print from native CAD coordinates in mm; +v down the page."""

import io
import json
import math
from functools import lru_cache
from itertools import combinations
from pathlib import Path

import fitz
from fontTools import subset
from fontTools.ttLib import TTFont
from shapely.geometry import Polygon, box

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
DATA = json.loads((OUT.parent / "src/plan.json").read_text())
PLAN = DATA["sheets"]
BOARDS = [{k: Polygon(v[0], v[1:]) for k, v in sh.items()} for sh in PLAN]
MM = 72 / 25.4
CUT = "111820"
NAVY = "143449"
GREEN = "006C6B"
RED = "B53D1C"
BLUE = "365D92"
SLATE = "526878"
GREY = "738792"
LIGHT = "B4C4CC"
PALE = "EBF5F3"
CREAM = "FFF2E7"
UP = [4, 1.5]
UNDER = [5, 1.25, 0.85, 1.25]
BEVEL = [1.2, 1.2]
TRIM = [0.45, 1.35]
LENGTH = math.hypot(268, 284)
SLOPE = 284 / 268
VER = "100"


def rgb(c):
    return tuple(n / 255 for n in bytes.fromhex(c)) if c else None


def pos(x, y):
    return fitz.Point(x * MM, y * MM)


def rect(x, y, w, h):
    return fitz.Rect(x * MM, y * MM, (x + w) * MM, (y + h) * MM)


@lru_cache(None)
def font(b):
    chars = Path(__file__).read_text() + "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    f = TTFont(
        "/usr/share/fonts/opentype/noto/NotoSansCJK-" + ("Bold" if b else "Regular") + ".ttc", fontNumber=2
    )
    o = subset.Options()
    o.retain_gids = True
    s = subset.Subsetter(options=o)
    s.populate(text=chars)
    s.subset(f)
    buf = io.BytesIO()
    f.save(buf)
    return fitz.Font(fontbuffer=buf.getvalue())


class Art:
    def __init__(self, d, w=297, h=210):
        self.page = d.new_page(width=w * MM, height=h * MM)
        for b in (False, True):
            self.page.insert_font(fontname="nb" if b else "nr", fontbuffer=font(b).buffer)

    def text(self, x, y, t, size=3.4, c=NAVY, b=False, align=0, limit=0, rotate=0):
        t = str(t)
        f = font(b)
        assert all(f.has_glyph(ord(z)) for z in t), t
        w = f.text_length(t, fontsize=size)
        if limit and w > limit:
            size *= limit / w
            w = limit
        if rotate:
            y += w * align
        else:
            x -= w * align
        self.page.insert_text(
            pos(x, y), t, fontname="nb" if b else "nr", fontsize=size * MM, color=rgb(c), rotate=rotate
        )

    def path(self, ps, c=NAVY, l=0.2, dash=None, fill=None, closed=False):
        self.page.draw_polyline(
            [pos(*p) for p in ps],
            color=rgb(c),
            width=l * MM,
            dashes="[" + " ".join(str(z * MM) for z in dash) + "] 0" if dash else None,
            fill=rgb(fill),
            closePath=closed,
        )

    def line(self, x, y, X, Y, c=NAVY, l=0.2, dash=None):
        self.path([(x, y), (X, Y)], c, l, dash)

    def rec(self, x, y, w, h, c=NAVY, l=0.2, dash=None, fill=None):
        self.path([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c, l, dash, fill, True)

    def dot(self, x, y, r=1, c=RED, l=0.2, solid=False):
        self.page.draw_circle(pos(x, y), r * MM, color=rgb(c), width=l * MM, fill=rgb(c) if solid else None)

    def cross(self, x, y, r=2, c=RED):
        self.line(x - r, y, x + r, y, c)
        self.line(x, y - r, x, y + r, c)

    def pin(self, x, y):
        self.cross(x, y, 2.3, BLUE)
        self.dot(x, y, 1.2, BLUE)

    def poly(self, p, x=0, y=0, k=1):
        for ring in [p.exterior, *p.interiors]:
            self.path([(x + u * k, y + v * k) for u, v in ring.coords], CUT, 0.3)

    def ruler(self, x, y, n=50):
        self.line(x, y, x + n, y, NAVY, 0.22)
        for m in range(0, n + 1, 10):
            self.line(x + m, y, x + m, y - (2.6 if m in [0, n] else 1.3), NAVY, 0.22)

    def title(self, i, name):
        self.text(15, 15, i, 4, GREEN, True)
        self.text(47, 15, name, 5.2, NAVY, True)
        self.text(282, 15, "DD01   /   v0.4     F1   ·   " + VER, 3.5, GREEN, True, 1)
        self.line(15, 19, 282, 19, LIGHT)

    def small(self, i):
        self.line(15, 191, 282, 191, LIGHT)
        self.text(
            15,
            197,
            "单面实际大小打印   /   右侧复量 50 mm     ·     单位 mm     ·     纸张横放阅读     /     "
            + VER
            + "    "
            + str(i)
            + " / 27",
            3.3,
            SLATE,
        )
        self.ruler(230, 197)

    def head(self, n, name):
        self.text(15, 17, "DD01    /    纸燕 840      +      v0.4    F1    ·    " + VER, 3.9, GREEN, True)
        self.text(195, 17, f"A4    /    mm       {n:02}    /    27", 3.65, SLATE, True, 1)
        self.line(15, 21, 195, 21, LIGHT)
        self.text(15, 32, name, 6, NAVY, True)
        self.line(15, 275, 195, 275, LIGHT)
        self.text(
            15, 282, "单面   /   实际大小 100%   /   关闭适配      " + VER + "   ·   复量 50 mm", 3.3, SLATE
        )
        self.ruler(145, 282)


def save(d, name, title, bookmarks=None):
    d.set_metadata({"title": title, "author": "DD01 / 纸燕 840"})
    d.xref_set_key(d.pdf_catalog(), "ViewerPreferences", "<</PrintScaling /None /Duplex /Simplex>>")
    if bookmarks:
        d.set_toc(bookmarks)
    d.save(OUT / name, garbage=4, deflate=True, clean=True)
    d.close()


def preflight():
    assert [len(s) for s in PLAN] == [1, 16, 3, 2, 2, 2, 3, 3]
    for i, sh in enumerate(BOARDS):
        stock = box(0, 0, 900, 500) if i < 2 else box(0, 0, 100, 50)
        assert all(p.is_valid and stock.covers(p) for p in sh.values())
        assert all(a.distance(b) >= 2 for a, b in combinations(sh.values(), 2))
    assert abs(LENGTH - DATA["info"]["rod"]) < 1e-6
    assert len(BOARDS[1]["H"].interiors) == 6


def masters():
    d = fitz.open()
    a = Art(d, 900, 500)
    t = a.text
    a.poly(BOARDS[0]["A"])
    t(86, 58, "A   /   主翼   1 件", 8, NAVY, True, 0.5)
    t(86, 74, "840 × 484    ·    机头朝上，从顶面看", 4.5, SLATE, False, 0.5)
    t(86, 89, "虚线只定位，整张主翼不开槽。", 4.2, BLUE, True, 0.5)
    a.ruler(36, 118, 100)
    t(86, 128, "100 mm", 4, NAVY, True, 0.5)
    t(814, 54, "机头宽 80   /   两肩 X320", 5.2, NAVY, True, 0.5)
    t(814, 71, "两舵口各 311 × 20", 4.6, SLATE, False, 0.5)
    t(814, 87, "X0 起向后量，Y0 在中线", 4.6, SLATE, False, 0.5)
    a.line(450, 8, 450, 492, BLUE, 0.17, UNDER)
    for v in (8, 322, 334, 382):
        a.pin(450, v)
    t(458, 19, "X0", 3.5, NAVY, True, 0.5)
    for s, l in [(-1, "L"), (1, "R")]:
        t(450 + 39 * s, 33, "U" + l + " 翼下", 3.7, BLUE, True, 0.5)
        a.line(450 + 19 * s, 31, 450 + 32 * s, 31, BLUE, 0.16)
        t(450 + 42 * s, 100, "S" + l + " 翼上", 3.75, GREEN, True, 0.5)
        a.line(450 + 27 * s, 98, 450 + 33 * s, 98, GREEN, 0.16)
        t(450 + 42 * s, 262, "舱壁内距中线 24", 3.3, GREEN, False, 0.5)
    t(442, 113, "W0", 4, GREEN, True, 0.5)
    t(442, 192, "W1", 4, GREEN, True, 0.5)
    t(442, 141, "电池", 3.6, RED, True, 0.5)
    t(459, 141, "X137", 3.6, RED, True, 0.5)
    a.line(431, 145, 469, 145, RED, 0.16, BEVEL)
    for v in [78, 153]:
        a.rec(431, v, 38, 75, GREEN, 0.19, UP)
    t(443, 281, "B0 翼下", 4, BLUE, True, 1)
    t(443, 302, "中线", 4, NAVY, True, 1)
    a.rec(447.5, 382, 5, 110, GREEN, 0.19, UP)
    t(440, 420, "K 从 X374 起", 4.2, GREEN, True, 1)
    t(440, 484, "X484  接 T0", 4.2, GREEN, True, 1)
    a.line(124, 334, 776, 334, GREEN, 0.22, UP)
    for s, l, cn in [(-1, "L", "左"), (1, "R", "右")]:
        x = lambda y: 450 + s * y

        def loc(y, X, w, h, under=False):
            a.rec(min(x(y), x(y + w)), 8 + X, w, h, BLUE if under else GREEN, 0.18, UNDER if under else UP)

        loc(24, 0, 5, 312)
        loc(9, 0, 16, 45, True)
        loc(292, 313, 30, 11.5, True)
        loc(415, 320, 5, 164)
        a.line(x(20), 53, x(304), 321, BLUE, 0.2, UNDER)
        for u, v in [(20, 53), (304, 321), (326, 334), (223.5, 359), (100, 194.4)]:
            a.pin(x(u), v)
        a.line(x(58), 194.4, x(142), 194.4, RED, 0.19, UNDER)
        t(x(116), 189, "CG  X186.4   试摆参照", 4, RED, True, 0.5)
        t(x(174), 230, "Y" + l + "  翼下斜杆", 4.3, BLUE, True, 0.5)
        t(x(242), 304, "J" + l + "   X313–324.5", 4.2, BLUE, True, 0.5)
        t(x(147), 346, "RT / RB    X326", 4.3, GREEN, True, 0.5)
        t(x(249), 362, "舵机 " + l + "   ·   X351", 4.2, GREEN, True, 0.5)
        t(x(152), 394, l + "    /    " + cn + "半翼", 6, NAVY, True, 0.5)
        t(x(393), 414, "F" + l + " 直立", 4.1, GREEN, True, 0.5)
        t(x(397), 484, "接 T" + l, 4.1, GREEN, True, 0.5)
        loc(217.5, 339.5, 12, 23)
        a.line(x(223.5), 370.5, x(223.5), 472, GREEN, 0.18, UNDER)
        a.line(x(69), 462, x(378), 462, GREEN, 0.18, UP)
        t(x(190), 452, "X464  铰链边   ·   接 E" + l, 4.3, GREEN, True, 0.5)
    a = Art(d, 900, 500)
    t = a.text
    for k, p in BOARDS[1].items():
        a.poly(p)
        x, y, r, b = p.bounds
        u = (x + r) / 2
        v = (y + b) / 2
        if k[0] == "E":
            a.line(x, y + 5, r, y + 5, RED, 0.21, BEVEL)
            a.cross(u, y + 11, 2.3, GREEN)
            t(x + 62, y + 13, "铰链边   /   背面退 5 倒角", 3.8, RED, True, 0.5)
            t(u - 26 * (k == "EL"), y + 32, k + "   升降副翼   309 × 61", 5.2, NAVY, True, 0.5)
            t(
                u - 26 * (k == "EL"),
                y + 44,
                "顶面朝上    /    舵角中心距前边 11，先定位",
                3.9,
                SLATE,
                False,
                0.5,
            )
            for j, m in enumerate(["外端", "内端"][:: 1 if k == "EL" else -1]):
                t([x + 14, r - 14][j], y + 34, m, 4, GREEN, True, 0.5)
        elif k[0] == "T":
            t(u - 25 * (k == "T0"), y + 18, k, 5, NAVY, True, 0.5)
            t(u - 25 * (k == "T0"), y + 28, "136 × 41" if k == "T0" else "41 × 41", 4, SLATE, False, 0.5)
        elif k[0] == "F":
            a.line(r - 20, y, r - 20, y + 40, BLUE, 0.2, UNDER)
            t(r - 10, y + 23, "20", 4, BLUE, True, 0.5)
            t(x + 118 + 30 * (k == "FR"), y + 17, k + "   翼尖板   225 × 94", 5.2, NAVY, True, 0.5)
            t(x + 118 + 30 * (k == "FR"), y + 31, "上长边贴翼面   /   左端朝前", 4, GREEN, True, 0.5)
            t(x + 149, y + 51, "翼板止于 X525", 4, BLUE, False, 0.5)
        elif k == "B0":
            t(x + 119, y + 23, "B0    中央腹脊   314 × 68.5", 5.2, NAVY, True, 0.5)
            t(x + 119, y + 39, "上边贴翼底   /   左端朝前", 4, GREEN, True, 0.5)
            t(x + 105, y + 59, "平边 200   接 B1", 4, GREEN, True, 0.5)
        elif k[0] == "S":
            a.line(x + 275, y, x + 275, b, GREEN, 0.18, UP)
            t(u - 14, y + 19, k + "   舱壁   312 × 43", 5.1, NAVY, True, 0.5)
            t(u - 14, y + 31, "上边贴主翼   /   左端朝前", 4, GREEN, True, 0.5)
        elif k == "K":
            t(u + 12, y + 14, "K   三角折片   151 × 50", 4.3, NAVY, True, 0.5)
            t(u + 24, y + 26, "左端朝前", 3.8, GREEN, True, 0.5)
        elif k == "H":
            t(u - 8, y + 25, "H    活动盖    275 × 58", 5, NAVY, True, 0.5)
            t(u - 8, y + 39, "左端朝前    /    先挖 6 个 4 × 32 通风口", 4.1, GREEN, True, 0.5)
        elif k == "C":
            t(u, y + 27, "C  斜盖", 4.4, NAVY, True, 0.5)
            t(u, y + 37, "56.73 × 58", 3.9, SLATE, False, 0.5)
        else:
            t(
                u,
                v + 1.8,
                k + ("    滑靴托底    200 × 24" if k == "B1" else "    腹脊补片    185 × 24"),
                4.6,
                NAVY,
                True,
                0.5,
            )
    t(820, 267, "两个 G 件", 4.5, GREEN, True, 0.5)
    t(820, 278, "长边贴翼底", 4, GREEN, False, 0.5)
    t(450, 382, "板 2    /    留整块余料，先取小样试胶", 6, SLATE, True, 0.5)
    save(d, "DD01-v04-boards.pdf", "纸燕 840 · 900 × 500 整板 1:1")


def scissors(a, x, y, vert=False):
    def p(u, v):
        return (x + v, y - u) if vert else (x + u, y + v)

    for sign in [-1, 1]:
        a.dot(*p(-2.2, sign * 1.08), 0.87, RED, 0.26)
        a.line(*p(-1.4, sign * 0.76), *p(3, -sign * 1.65), RED, 0.28)


def hatch(a, x, y, vert=False):
    for i in (-2, 0, 2):
        if vert:
            a.line(x - 1.15, y + i - 1, x + 1.15, y + i + 1, GREEN, 0.2)
        else:
            a.line(x + i - 1, y - 1.15, x + i + 1, y + 1.15, GREEN, 0.2)


def diamond(a, x, y, s=1, v=True, depth=2):
    ps = [(x, y - 2), (x + s * 2, y), (x, y + 2)] if v else [(x - 2, y), (x, y + s * depth), (x + 2, y)]
    a.path(ps, NAVY, 0.12, None, NAVY, True)


def index(a):
    a.head(1, "先印这一页，横竖都量准再继续")
    t = a.text
    a.rec(15, 44, 100, 100, CUT, 0.24)
    t(65, 88, "100 × 100", 7, NAVY, True, 0.5)
    t(65, 100, "毫米校准框", 4.6, GREEN, True, 0.5)
    t(65, 112, "按线中心量，两边都要合格", 3.8, SLATE, False, 0.5)
    t(123, 50, "打印机设置", 4.6, GREEN, True)
    for i, l in enumerate(
        [
            "A4 竖向、单面、每张纸 1 页",
            "实际大小 100%，居中打印",
            "关掉适应纸张、无边距放大",
            "关掉双面、多合一和海报分割",
            "保留自然白边，先不要剪纸",
        ]
    ):
        t(123, 62 + i * 8.5, l, 3.7, NAVY)
    t(123, 113, "横 ______ mm    竖 ______ mm", 3.8, NAVY, True)
    t(123, 127, "两边都在 99.5–100.5 mm", 4.1, RED, True)
    t(123, 137, "范围内，再印第 2–27 页。", 3.9, RED, True)
    a.rec(15, 153, 180, 23, None, 0, fill=CREAM)
    t(
        20,
        162,
        "100  原尺寸版" if VER == "100" else "P97  仅限原版双向都印成 97 mm 的同一台打印机和同一设置",
        4.05,
        RED,
        True,
    )
    t(
        20,
        171,
        "若两边都只有 97 mm，先查自动缩放。仍为 97 才试 P97。两轴不同请换设置或打印机。"
        if VER == "100"
        else "本文件内已放大 100 / 97，打印框仍选 100%。不要再次补偿，不要和原尺寸版混拼。",
        3.64,
        SLATE,
        limit=169,
    )
    t(15, 189, "按页取用    /    只拼第 5–24 页", 4.7, GREEN, True)
    for j, (id_, v) in enumerate(
        [
            ("02–04", "裁边图解、两张整板索引，留在手边对照。"),
            ("05–14   A", "主翼 A。A1–A5 在上排，A6–A10 在下排。"),
            ("15–24   B", "附板 16 件。B1–B5 在上排，B6–B10 在下排。"),
            ("25", "六片椴木，15 件。先实量木厚、锯缝和方正度。"),
            ("26", "四根成品碳杆。仅拼本页的 M 量规和 Y 量规。"),
            ("27", "前后接头与舵面截面。第 25–27 页横放阅读。"),
        ]
    ):
        y = 202 + 11.3 * j
        a.line(15, y + 3, 195, y + 3, LIGHT, 0.17)
        t(15, y, id_, 4, NAVY, True)
        t(57, y, v, 3.75, NAVY)
    t(15, 269, "每组独立拼成 900 × 500。切板前再量全图，刀具由成人操作。", 3.8, RED, True)


def instructions(a):
    a.head(2, "剪白边，看剪刀。对接缝，看菱形。")
    t = a.text
    t(15, 43, "字头朝上，纸面不翻。剪完仍可看框内拼页号。页号与零件号分开读。", 3.9)
    for j, (x, y) in enumerate([(20, 58), (67, 58), (20, 116), (67, 116)]):
        last = j % 2
        low = j // 2
        if not last:
            a.rec(x + 36, y, 4, 45, None, 0, fill=PALE)
        if not low:
            a.rec(x, y + 45, 36, 4, None, 0, fill=PALE)
        for xx, yy, X, Y, cut in [
            (x, y, x + 36, y, 1),
            (x, y, x, y + 45, 1),
            (x + 36, y, x + 36, y + 45, last),
            (x, y + 45, x + 36, y + 45, low),
        ]:
            a.line(xx, yy, X, Y, RED if cut else GREEN, 0.25, BEVEL if cut else TRIM)
        scissors(a, x + 18, y - 3)
        scissors(a, x - 3, y + 21, True)
        if last:
            scissors(a, x + 39, y + 21, True)
        else:
            hatch(a, x + 38, y + 18, True)
        if low:
            scissors(a, x + 18, y + 48)
        else:
            hatch(a, x + 18, y + 47)
        t(x + 18, y + 21, ["A1", "A5", "A6", "A10"][j], 5.8, NAVY, True, 0.5)
        t(x + 18, y + 31, ["剪上左", "剪上左右", "剪上左下", "剪四边"][j], 3.45, NAVY, True, 0.5)
    for j, (tit, lines) in enumerate(
        [
            (
                "1    每页都剪上边、左边",
                [
                    "上排留底边。第 1–4 列留右边。",
                    "第 5 列再剪右边。下排再剪底边。",
                    "斜纹白边垫到相邻页下方。",
                ],
            ),
            (
                "2    从左向右，拼成两行",
                ["把 A2 的左边放到 A1 的右点线。", "两枚半菱形合成整菱形，", "两处都要闭合，图线应连续。"],
            ),
            (
                "3    下排盖上排，背面贴牢",
                ["A6 对 A1，A7 对 A2，依次检查。", "纸样图案边对边，不要叠压。", "B 组同法，A 和 B 不相连。"],
            ),
        ]
    ):
        y = 62 + 37 * j
        t(111, y, tit, 4.2, GREEN, True)
        for k, l in enumerate(lines):
            t(111, y + 9 + 7 * k, l, 3.65, NAVY)
    a.line(15, 171, 195, 171, LIGHT)
    a.rec(16, 181, 26, 22, SLATE, 0.22, TRIM)
    a.rec(42, 181, 26, 22, SLATE, 0.22, TRIM)
    for y in [186, 198]:
        for s in [-1, 1]:
            diamond(a, 42, y, s)
    t(29, 194, "A1", 4, NAVY, True, 0.5)
    t(55, 194, "A2", 4, NAVY, True, 0.5)
    t(76, 189, "一格净宽 180，高 250。先量格子，再量整图。", 3.8, NAVY, True, limit=119)
    t(76, 200, "角上十字找框线。边缘小黑三角只用来拼纸。", 3.7, SLATE)
    for j, (dash, col, name) in enumerate(
        [
            (None, CUT, "黑实线    沿中心描轮廓，切板时保留成品净尺寸。"),
            (UP, GREEN, "长虚线    翼面上方的贴装位置，轻描，不开槽。"),
            (UNDER, BLUE, "点划线    翼下杆件或基准线，对照文字转印到背面。"),
            (BEVEL, RED, "短虚线    仅 EL、ER 背面退 5 倒角，保留上棱。"),
        ]
    ):
        y = 219 + 11 * j
        a.line(16, y, 51, y, col, 0.3 if j == 0 else 0.22, dash)
        t(58, y + 1.3, name, 3.7, NAVY)
    t(15, 268, "圆十字只转印中心。舵角、舵机和电机孔均待实物核对。", 3.9, RED, True)


def overview(a, i):
    a.head(3 + i, ["A 组   /   一片主翼，先标两面再裁", "B 组   /   十六件，先开窗再切外轮廓"][i])
    t = a.text
    t(
        15,
        42,
        [
            "第 5–14 页     ·     机头朝上     /     顶面看，左 L 右 R",
            "第 15–24 页     ·     上排放舵面，舱盖在左下角",
        ][i],
        3.95,
        GREEN,
        True,
    )
    a.rec(15, 51, 180, 100, SLATE, 0.23)
    for p in BOARDS[i].values():
        a.poly(p, 15, 51, 0.2)
    for m in range(1, 5):
        a.line(15 + m * 36, 51, 15 + m * 36, 151, BLUE, 0.18, BEVEL)
    a.line(15, 101, 195, 101, BLUE, 0.18, BEVEL)
    for k in range(10):
        x = 15 + (k % 5) * 36
        y = 51 + 50 * (k // 5)
        y += 32 if k >= 5 else 14
        a.rec(x + 1, y + 1, 11, 7, None, 0, fill=PALE)
        t(x + 6.5, y + 6, "AB"[i] + str(k + 1), 3.5, GREEN, True, 0.5)
    t(15, 161, "缩略图只看位置。整图 900 × 500，横排 5 × 180，竖排 2 × 250。", 3.7, SLATE)
    rows = [
        [
            ("01    定位", "主翼尖端平边宽 80，上下各留 8，左右各留 30。机头中点为 X0。"),
            ("02    量长", "翼根中心总长 484，外缘宽 840。两道前斜边应等长。"),
            ("03    转印", "先抄中线、X326、舱壁和舵机。翼下按第 27 页核对承座和斜杆。"),
            ("04    裁口", "先开两处 311 × 20 的舵口。不要把中间和翼尖的固定段一刀切平。"),
            ("05    接尾", "X484 接 T0、TL、TR。X464 接两片 E。拼好后主翼总长为 525。"),
        ],
        [
            ("01    先挖", "H 的 6 个通风口各 4 × 32。先挖孔，后切 H，避免压断窄边。"),
            ("02    分组", "EL、ER 配 T0、TL、TR。贴上左右编号，后缘共 5 件。"),
            ("03    立片", "FL、FR 和 K 直立在顶面。SL、SR 配 H、C，共 7 件。"),
            ("04    腹部", "B0、B1 和 GL、GR 共 4 件。腹脊装在底面，平边接滑靴。"),
            ("05    留料", "最下缘距板顶 311。余料先试胶，长条暂不切碎。"),
        ],
    ][i]
    for j, (n, m) in enumerate(rows):
        y = 179 + j * 16.2
        t(15, y, n, 3.9, GREEN, True)
        t(43, y, m, 3.68, NAVY, limit=152)
        a.line(15, y + 5, 195, y + 5, LIGHT)
    t(15, 267, "两组纸样不可翻面对贴。剪完每件先写编号，再拿掉纸。", 3.9, RED, True)


def tile(a, base, i, k, num):
    r, c = divmod(k, 5)
    x = 15
    y = 23.5
    ident = lambda n: "AB"[i] + str(n + 1)
    t = a.text
    a.page.show_pdf_page(
        rect(x, y, 180, 250), base, i, clip=rect(c * 180, r * 250, 180, 250), keep_proportion=False
    )
    # Keep an ID and map *inside* each panel after the cutting margins have been removed.
    tags = [
        [
            (80, 167),
            (232, 50),
            (489, 160),
            (636, 50),
            (783, 167),
            (70, 377),
            (282, 411),
            (485, 402),
            (564, 411),
            (798, 377),
        ],
        [
            (13, 154),
            (249, 157),
            (484, 162),
            (635, 165),
            (834, 99),
            (63, 425),
            (243, 425),
            (423, 425),
            (603, 425),
            (783, 425),
        ],
    ]
    xx, yy = tags[i][k]
    assert c * 180 + 3 < xx <= (c + 1) * 180 - 48 and r * 250 + 3 < yy < (r + 1) * 250 - 19
    X, Y = x + xx - c * 180, y + yy - r * 250
    t(X, Y + 5, "拼页 " + ident(k), 4.45, SLATE, True)
    for h in range(10):
        a.rec(X + 23 + 4.3 * (h % 5), Y + 2.9 * (h // 5), 4, 2.5, GREY, 0.16, fill=SLATE if h == k else None)
    t(X, Y + 12, "F1   " + VER + f"   /   第 {r + 1} 行   第 {c + 1} 列", 3.12, SLATE, False, 0, 44)
    for p, q in [(x, y), (x + 180, y), (x, y + 250), (x + 180, y + 250)]:
        a.cross(p, q, 2.15, NAVY)
    for b, h in [(0, 0), (1, 0), (0, 1), (1, 1)]:
        cut = not b or (c == 4 if h else r == 1)
        dx, dy = (0, 250) if h else (180, 0)
        xx = x + 180 * b * h
        yy = y + 250 * b * (1 - h)
        a.line(xx, yy, xx + dx, yy + dy, RED if cut else GREEN, 0.2, BEVEL if cut else TRIM)
        if c + b not in [0, 5] if h else r + b == 1:
            for z in [45, 205] if h else [37, 143]:
                diamond(
                    a, xx + (0 if h else z), yy + (z if h else 0), 1 - 2 * b, h, 0.74 if i and not h else 2
                )
        if h:
            xx = xx + (4.1 if b else -2.3)
            for offset in (90, 203):
                if cut:
                    scissors(a, xx - 1, offset + 13, True)
                else:
                    hatch(a, xx - 1, offset + 16, True)
                t(
                    xx,
                    offset,
                    "剪右边" if cut and b else "剪左边" if cut else "留边  压在 " + ident(k + 1) + " 下方",
                    3.05,
                    RED if cut else GREEN,
                    True,
                    0.5,
                    rotate=90,
                )
    t(15, 18, ident(k), 5.5, GREEN, True)
    t(31, 18, ("主翼" if i == 0 else "附板") + f"    第 {r + 1} 行   第 {c + 1} 列", 3.3, NAVY, True)
    scissors(a, 79, 16.6)
    t(85, 18, "剪上边", 3.4, RED, True)
    for j in range(10):
        a.rec(107 + 5 * (j % 5), 13.6 + 3.2 * (j // 5), 4.7, 2.8, GREEN, 0.16, fill=GREEN if j == k else None)
    t(195, 18, f"DD01   F1   /   {VER}     ·     {num:02} / 27", 3.25, NAVY, True, 1)
    if r:
        scissors(a, 19, 281)
        t(25, 282.3, "剪底边", 3.2, RED, True)
    else:
        hatch(a, 19, 281)
        t(25, 282.3, "留边  压在 " + ident(k + 5) + " 下方", 3.2, GREEN, True)
    neighbors = [
        ident(k + dn) if yes else "外" for dn, yes in [(-1, c > 0), (1, c < 4), (-5, r > 0), (5, r < 1)]
    ]
    t(89, 282.3, "   ".join(h + n for h, n in zip("左右上下", neighbors)), 3.1, SLATE, True, 0.5, 62)
    t(140, 282.3, "50 mm", 3.15, NAVY, True, 1)
    a.ruler(145, 281.5)


def plywood(a):
    a.title("25 / 27", "椴木层板   /   6 片原料   ·   15 件净形")
    t = a.text
    for j, sh in enumerate(BOARDS[2:]):
        x = 18 + (j % 2) * 136
        y = 23 + (j // 2) * 54
        a.rec(x, y, 100, 50, SLATE, 0.19, TRIM, fill="FBF8F0")
        for k, p in sh.items():
            a.poly(p, x, y)
            u, v, r, b = p.bounds
            cx = x + (u + r) / 2
            cy = y + (v + b) / 2
            if k == "P0":
                a.line(x, y + 44, x + 50, y + 44, BLUE, 0.18, UNDER)
                a.line(x + 25, y + 13, x + 25, y + 31, BLUE, 0.18, UNDER)
                a.pin(x + 25, y + 22)
                t(cx, y + 9, "P0   50 × 50", 3.65, NAVY, True, 0.5)
                t(cx, y + 37, "轴心距上 22", 3.1, RED, True, 0.5)
                t(x + 4, y + 42, "Z0", 2.9, BLUE)
            elif k[0] == "J":
                t(cx, cy + 1.4, k, 3.6, NAVY, True, 0.5)
            else:
                t(cx, cy - 1, k, 4, NAVY, True, 0.5)
                t(cx, cy + 4.4, f"{r - u:g} × {b - v:g}", 3.05, NAVY, False, 0.5)
        t(x + 105, y + 7, "木 " + str(j + 1), 4.05, GREEN, True)
        for n, s in enumerate(
            [
                ["P0 暂", "不钻孔"],
                ["JL", "11.5 × 30"],
                ["JR", "11.5 × 30"],
                ["两端用", "原板边"],
                ["左组", "留锯缝"],
                ["右组", "留锯缝"],
            ][j]
        ):
            t(x + 105, y + 17 + 7 * n, s, 3.05, SLATE, True)
    t(
        18,
        187,
        "点框 100 × 50，木厚暂按 3。黑线为净边，锯缝全留在废料侧。最窄空隙 2，锯缝超宽就分板重排。",
        3.5,
        RED,
        True,
    )
    a.small(25)


def gauge(a):
    a.title("26 / 27", "碳杆量规    /    M 拼 3 条，Y 拼 2 条")
    t = a.text
    t(
        15,
        27,
        "先沿灰点框分条。只剪后条左端的双十字线，压到前条同号双十字。M 量规用两次，Y 量规先比右杆。",
        3.5,
        SLATE,
    )
    for i, (start, stop) in enumerate([(0, 220), (220, 440), (440, 652), (0, 200), (200, LENGTH)]):
        x = 38
        y = 44 + 25 * i
        w = stop - start
        ang = i >= 3
        label = ["M1", "M2", "M3", "Y1", "Y2"][i]
        t(15, y + 1.5, label, 4.6, GREEN, True)
        a.rec(x - 10, y - 11, w + 20, 22, GREY, 0.18, TRIM)
        a.line(x, y, x + w, y, BLUE, 0.16, UNDER)
        for s, xx, dist in [(0, x, start), (1, x + w, stop)]:
            if dist in [0, 652, LENGTH]:
                e = SLOPE * 1.5 if ang else 0
                a.line(xx + e, y - 1.5, xx - e, y + 1.5, CUT, 0.27)
                a.cross(xx, y, 1, RED)
            else:
                for u in (-7, 7):
                    a.cross(xx, y + u, 2.1, BLUE)
                a.line(xx, y - 11, xx, y + 11, GREEN if s else RED, 0.18, TRIM if s else BEVEL)
            t(
                xx + (6 if not s else -6),
                y - 4.6,
                f"{dist:g}" if dist != LENGTH else "390.49",
                3.3,
                NAVY,
                True,
                s,
            )
        for h in (-1.5, 1.5):
            a.line(
                x - (h * SLOPE if ang and start == 0 else 0),
                y + h,
                x + w - (h * SLOPE if ang and stop == LENGTH else 0),
                y + h,
                CUT,
                0.25,
            )
        t(
            x + w / 2,
            y + 7.5,
            label
            + "    /    "
            + ("YR    前端在左，后端在右，端面平行" if ang else "RT  和  RB    /    平端、各长 652"),
            3.4,
            NAVY,
            True,
            0.5,
        )
        if start:
            scissors(a, x - 5, y, True)
        if i in (0, 1, 3):
            hatch(a, x + w + 5, y, True)
    t(
        15,
        163,
        "M    3 mm 实心杆，量规零点至末端 652。先试锯测损耗，整根连续，不在拼纸处截断。",
        3.5,
        GREEN,
        True,
    )
    t(
        15,
        173,
        "Y    每根先留约 401 毛坯。端面与杆轴夹角约 43.34°，两端平行，中心距 390.49，长向总包络约 393.67。",
        3.45,
        NAVY,
    )
    t(
        15,
        183,
        "右杆按图，左杆镜像。圆杆也可绕自身长轴翻转半圈。两件都按第 27 页和实物垫块试靠后再磨。",
        3.45,
        RED,
        True,
    )
    a.small(26)


def detail(a):
    t = a.text
    a.title("27 / 27", "节点核对  /  1:1 俯视透印   ·   本页不切板")
    t(
        13,
        27,
        "机头朝上，仍按顶面看左右。下图穿过主翼看翼下接头。蓝框先装，橙框最后覆盖。翻面作业时纸样也翻面。",
        3.35,
        SLATE,
    )

    def mark(xx, yy, w, h, txt="", late=False):
        a.rec(xx, yy, w, h, RED if late else BLUE, 0.23, BEVEL if late else UP)
        if txt:
            t(xx + w / 2, yy + h / 2 + 1, txt, 3, NAVY, True, 0.5)

    t(62, 38, "A    前座  /  X0 至 X60", 4, GREEN, True, 0.5)
    a.line(22, 49, 102, 49, CUT, 0.3)
    a.line(62, 43, 62, 120, SLATE, 0.2, UNDER)
    t(62, 46, "X0", 3, SLATE, True, 0.5)
    for s, l in [(-1, "L"), (1, "R")]:
        x = lambda n: 62 + s * n
        mark(min(x(9), x(25)), 49, 16, 45, "U" + l)
        mark(min(x(10), x(37)), 49, 27, 60, "", True)
        t(x(31), 72, "V" + l, 3.1, RED, True, 0.5)
        t(x(42), 44, l, 3.8, NAVY, True, 0.5)
        for d in [-1, 1]:
            w = 1.5 * LENGTH / 268
            a.line(x(20 + w * d), 94, x(20 + w * d + SLOPE * 24), 118, CUT, 0.23)
        a.line(x(20), 94, x(20 + SLOPE * 24), 118, BLUE, 0.18, UNDER)
        a.line(x(20 - w), 94, x(20 + w), 94, CUT, 0.24)
        a.cross(x(20), 94, 1, RED)
    t(62, 126, "斜杆前端  X45 / |Y|20", 3.5, GREEN, True, 0.5)
    for i, (x, s, l) in enumerate([(164, -1, "L"), (241, 1, "R")]):
        t(x, 38, ("B    左后接头" if i == 0 else "C    右后接头"), 4, GREEN, True, 0.5)
        # centres at the point where the diagonal touches J
        y = 83
        for d in [-1, 1]:
            z = d * 1.5 * LENGTH / 268
            a.line(x + s * z, y, x + s * (z - 26 * SLOPE), y - 26, CUT, 0.23)
        a.line(x, y, x - s * 26 * SLOPE, y - 26, BLUE, 0.18, UNDER)
        a.line(x - 1.5 * LENGTH / 268, y, x + 1.5 * LENGTH / 268, y, CUT, 0.28)
        mark(x + min(-12 * s, 18 * s), y, 30, 11.5, "J" + l)
        mark(x + min(-12 * s, 18 * s), y - 8, 30, 26, "", True)
        a.line(x - 34 * s, y + 13, x + 22 * s, y + 13, NAVY, 0.23, UNDER)
        for dy in [-1.5, 1.5]:
            a.line(x - 34 * s, y + 13 + dy, x + 22 * s, y + 13 + dy, CUT, 0.23)
        a.line(x + 22 * s, y + 11.5, x + 22 * s, y + 14.5, CUT, 0.24)
        t(x, y + 26, "Q" + l + "  跨斜杆、J 与 RB", 3.2, RED, True, 0.5)
        t(x, y + 34, "X313 / |Y|304", 3.2, NAVY, True, 0.5)
        t(x, y + 41, "RB 中心 X326", 3, GREEN, False, 0.5)
        t(x + 10 * s, 64, "Y" + l, 3.2, BLUE, True, 0.5)
    a.line(13, 132, 284, 132, LIGHT)
    t(14, 142, "D    升降副翼截面   /   侧视，机头向左", 3.8, GREEN, True)
    a.rec(16, 154, 35, 5, NAVY, 0.22, fill=PALE)
    a.path([(51, 154), (112, 154), (112, 159), (56, 159), (51, 154)], CUT, 0.27, fill=CREAM)
    a.line(41, 153.6, 61, 153.6, GREEN, 0.5)
    a.dot(51, 154, 0.66, RED, 0.22, True)
    a.line(56, 159, 56, 163, RED, 0.18)
    t(16, 151, "固定翼", 3.1, NAVY)
    t(72, 151, "上面贴带", 3.1, GREEN)
    t(16, 171, "顶面铰线 X464，底面从 X469 起，倒角 45°。", 3.25, NAVY)
    t(16, 180, "两端各让 1 mm。不要把固定翼也削成斜面。", 3.25, NAVY)
    t(145, 142, "E    端面截切   /   与主翼横杆平行", 3.8, GREEN, True)
    t(145, 152, "U、J、V、Q 按左、右配套。先在底面摆好 U 和 J。", 3.2, NAVY)
    t(145, 161, "左右斜杆在板上成镜像，端面均沿固定 X 截平。", 3.2, NAVY)
    t(145, 170, "盖片贴在杆下侧，不能挤进翼板与杆之间。", 3.2, NAVY)
    t(145, 179, "前端承压面不小于斜杆端面。若出现点顶或悬空，停工修配。", 3.2, RED, True)
    a.small(27)


def generate():
    global VER
    preflight()
    masters()
    for VER in ["100", "P97"]:
        d = fitz.open()
        for fn in [index, instructions]:
            fn(Art(d, 210, 297))
        for i in range(2):
            overview(Art(d, 210, 297), i)
        toc = [[1, "01  双向校准", 1], [1, "02  拼图图解", 2], [1, "03  主翼总图", 3], [1, "04  附板总图", 4]]
        with fitz.open(OUT / "DD01-v04-boards.pdf") as base:
            for i in range(2):
                toc.append([1, ("板 1 · 主翼 A" if i == 0 else "板 2 · 附件 B"), len(d) + 1])
                for k in range(10):
                    n = len(d) + 1
                    tile(Art(d, 210, 297), base, i, k, n)
                    toc.append([2, "AB"[i] + str(k + 1), n])
            plywood(Art(d))
            gauge(Art(d))
            detail(Art(d))
            toc.extend([[1, "25  椴木", 25], [1, "26  碳杆", 26], [1, "27  接头详图", 27]])
            d = fitz.open(stream=d.tobytes(garbage=4, deflate=True), filetype="pdf")
        out = fitz.open()
        f = 1 if VER == "100" else 100 / 97
        for i in range(len(d)):
            p = out.new_page(width=210 * MM, height=297 * MM)
            p.show_pdf_page(
                rect(105 * (1 - f), 148.5 * (1 - f), 210 * f, 297 * f),
                d,
                i,
                rotate=90 if i >= 24 else 0,
                keep_proportion=False,
            )
        save(
            out,
            "DD01-v04-A4" + ("" if VER == "100" else "-P97") + ".pdf",
            "纸燕 840 · 拼接模板 F1 · " + VER,
            toc,
        )
        d.close()


if __name__ == "__main__":
    generate()
