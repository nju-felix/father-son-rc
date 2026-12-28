"""R7 wood templates. Read F1 net cuts, add the magnetic shelves, then render the two trial assemblies."""

from pathlib import Path
import io, fitz, argparse
from collections import Counter
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools import subset
import make, paint
from paint import Sheet, rect, INK, TEAL, GREY, MINT, AMBER, CREAM, RULE, SKY, BLUE
from wood_nest import sizes, names, family, board_parts, validate, write_table, deferred_shelves

out = Path(__file__).resolve().parents[1]
validate()
assert paint.R6["positions"]["edition"] == "R7"


@lru_cache(None)
def font(b):
    chars = (
        Path(__file__).read_text()
        + "".join(names.values())
        + "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    )
    face = TTFont(
        "/usr/share/fonts/opentype/noto/NotoSansCJK-" + ("Bold" if b else "Regular") + ".ttc", fontNumber=2
    )
    ss = subset.Subsetter(options=subset.Options(retain_gids=True))
    ss.populate(text=chars)
    ss.subset(face)
    buff = io.BytesIO()
    face.save(buff)
    return fitz.Font(fontbuffer=buff.getvalue())


make.font = paint.font = font
doc = fitz.open()
dark = "192E3B"
white = "FFFFFF"

# Count net cut shapes only. Dimension views and assembly drawings never add material.
stock = Counter((family(code), w, h) for code, (w, h) in sizes.items())


def dimensions(w, h, compact=False):
    return ("×" if compact else " × ").join(f"{d:g}" for d in (w, h, 3))


def measure(a, x, y, length, value, offset, vertical=False, color=AMBER):
    """Dimension a short edge. All extension lines stay on the waste side."""

    def pos(d, e):
        return (x + e, y + d) if vertical else (x + d, y + e)

    sign = 1 if offset > 0 else -1
    for d in [0, length]:
        a.line(*pos(d, 0.45 * sign), *pos(d, offset + sign * 0.9), color, 0.14)
        a.line(*pos(d - 0.62, offset + 0.62), *pos(d + 0.62, offset - 0.62), color, 0.23)
    gap = font(True).text_length(value, fontsize=2.85) / 2 + 0.55
    if not vertical:
        # Keep numbers legible where the dimension line crosses the stock outline.
        a.rec(x + length / 2 - gap, y + offset - 1.4, 2 * gap, 2.8, None, fill=white)
    for start, end in [(0, length / 2 - gap), (length / 2 + gap, length)]:
        a.line(*pos(start, offset), *pos(end, offset), color, 0.16)
    a.t(*pos(length / 2, offset + 1.02), value, 2.85, color, True, 0.5, rot=90 if vertical else 0)


def bracket_detail(a, x, y):
    a.t(x + 104, y + 11.8, "三角撑 ×4  放大 2 倍", 3.1, AMBER, True, limit=28)
    a.t(x + 104, y + 17.3, dimensions(10, 10), 3.32, INK, True)
    left, top = x + 110, y + 21
    a.path([(left, top), (left, top + 20), (left + 20, top + 20)], AMBER, 0.3, fill=CREAM, closed=True)
    a.path([(left, top + 17.5), (left + 2.5, top + 17.5), (left + 2.5, top + 20)], AMBER, 0.21)
    a.t(left + 2, top + 14.6, "90°", 2.85, AMBER, True)
    a.t(left + 10.5, top + 5.5, "45°", 2.88, AMBER, True)
    a.path([(left + 9.6, top + 4.5), (left + 6.6, top + 4.5), (left + 0.7, top + 0.55)], AMBER, 0.17)
    measure(a, left, top, 20, "10", -4, True)
    measure(a, left, top + 20, 20, "10", 3)
    a.t(x + 104, y + 49.8, "斜边约 14.14", 3.12, AMBER, True)


def start(n, title, subtitle, pages=4):
    a = Sheet(doc)
    a.rec(12, 8, 2, 15, None, fill=TEAL)
    a.t(17, 14, title, 5.85, INK, True)
    a.t(17, 21.8, subtitle, 3.2, GREY, limit=173)
    a.t(
        285,
        12.8,
        "DD01   /   纸燕 840     ·     v0.4 R7      /      0%d / 0%d" % (n, pages),
        3.2,
        TEAL,
        True,
        1,
    )
    a.t(285, 21.6, "A4 横向　/　下料 1:1　/　横 × 纵 × 厚（mm）　/　板厚 3 待实测", 3.05, GREY, False, 1)
    a.line(12, 25, 285, 25, RULE)
    a.line(12, 194, 285, 194, RULE)
    if pages == 4:
        a.t(
            12,
            200.6,
            "实际大小 100% 打印，关闭适应页面。复量标尺后再下料。成人夹稳板材，锯缝留在废料侧。",
            3.1,
            GREY,
        )
    a.t(231, 200.6, "复量 50", 3.12, TEAL, True, 1)
    a.line(235, 201, 285, 201, INK, 0.22)
    for i in range(6):
        a.line(235 + 10 * i, 201, 235 + 10 * i, 197.5 if i % 5 == 0 else 199, INK, 0.22)
    return a


def link(a, x, y, w, h, dest):
    a.page.insert_link(
        {
            "kind": fitz.LINK_URI,
            "from": rect(x, y, w, h),
            "uri": "https://nju-felix.github.io/father-son-rc/#" + dest,
        }
    )


def label(a, x, y, w, h, title, color=TEAL):
    a.rec(x, y, w, h, dark, 0.2, fill=CREAM if color == AMBER else MINT if color == TEAL else SKY)
    mid = x + w / 2
    if w == 8 and h == 6:
        # Individual 8×6 feet share a thickness callout below each group.
        a.t(mid, y + 4.05, f"{w}×{h}", 2.76, AMBER, True, 0.5)
    elif w < 13:
        a.t(mid, y + 3.8, title, 3.0, color, True, 0.5)
        a.t(
            mid + 1.05,
            y + (h + 4.35) / 2,
            dimensions(w, h, True),
            2.78 if w == 8 else 3.12,
            INK,
            True,
            0.5,
            limit=h - 5.35,
            rot=90,
        )
    else:
        a.t(mid, y + h / 2 - 1.1, title, 3.6 if w > 25 else 3.17, color, True, 0.5, limit=w - 1.4)
        a.t(
            mid,
            y + h / 2 + 4.62,
            dimensions(w, h, w <= 20),
            3.38 if w > 25 else 3.05,
            INK,
            True,
            0.5,
            limit=w - 1.2,
        )


def draw_board(a, plan, i, X, Y, items=None):
    """All outlines and counts are derived from the same coordinates as the CSV."""
    if items is None:
        items = board_parts(plan, i)
    nums = {r["id"]: r["number"] for r in paint.R6["positions"]["items"]}
    a.rec(X, Y, 100, 50, GREY, 0.2, [0.8, 0.8], fill="FAFBFC")
    if plan == "C" and i == 2:
        a.rec(X + 75, Y, 1.5, 38, None, fill="FFB752")
    for item in items:
        k = item.code
        g = family(k)
        w, h = item.wh
        x, y = X + item.u, Y + item.v
        if g == "S":
            a.rec(x, y, 10, 10, GREY, 0.18, [0.8, 0.7])
            a.path([(x, y), (x, y + 10), (x + 10, y + 10)], dark, 0.2, fill="FFE0A8", closed=True)
            a.t(x + 2.9, y + 8.3, "留", 2.84, AMBER, True, 0.5)
            a.t(x + 7.25, y + 3.3, k, 2.6, GREY, True, 0.5)
            measure(a, x, y + 10, 10, "10", 2.42)
        elif g == "M":
            if item.turn:
                a.rec(x, y, w, h, dark, 0.2, fill=SKY)
                a.t(x + 9, y + 3.32, k, 2.8, BLUE, True, 0.5)
                a.t(x + 9, y + 6.85, "18×8×3", 2.72, INK, True, 0.5)
            else:
                label(a, x, y, w, h, k, BLUE)
        elif g == "F":
            a.rec(x, y, w, h, dark, 0.2, fill="EDF2FF")
            a.t(x + w / 2, y + h / 2 + 1.02, k, 2.66, BLUE, True, 0.5, limit=w - 0.5)
        elif g in ("B", "T"):
            label(a, x, y, w, h, k + (" 台板" if g == "T" else " 背板"), AMBER)
            if plan == "B":
                measure(a, x, y + h, w, str(w), 3.35)
                measure(a, x + w, y, h, "14", 3.35, True)
        elif k in ("92", "93"):
            label(a, x, y, w, h, k + (" 托板" if k == "92" else " 背板"), BLUE)
            if h == 38:
                a.t(x + w / 2, y + 29, "报警器 · 转 90°", 2.78, BLUE, True, 0.5, limit=w - 1)
        elif g == "J":
            label(a, x, y, w, h, k)
            if plan == "B":
                measure(a, x + w, y, h, "30", 4.25, True, TEAL)
        else:
            title = nums[k] + " " + k + " " + names[g]
            label(a, x, y, w, h, title)
            if g == "P0":
                a.t(x + 25, y + 37, "用满板宽 50", 3.2, TEAL, True, 0.5)
                a.t(x + 25, y + 44, "核对实物再钻孔", 3, GREY, False, 0.5)
            if g == "Q" and item.turn:
                a.t(x + w / 2, y + 22, "转 90°", 2.88, TEAL, True, 0.5)
    return len(items)


def sheet1():
    a = start(
        1,
        "A   /   6 张切齐 51 片   ·   每道预留 1 mm",
        "仅适用未切足尺板。锯缝加修边余量须 ≤ 1，否则看 B（第 3–4 页）。先读第 4 页试锯方法，A、B 只做一套。",
    )
    notes = [
        ["从左切 P0", "右侧先切两条 U", "下方分 B1、B2", "前后托台背板", "20 × 14 × 3", "先试拼不钻孔"],
        ["先分上排高 38", "再分 W0 和 92", "下排锯 8 宽条", "每 18 一段", "M1–5 共 5 片", "92 装机转 90°"],
        ["先分左宽 75", "左下切 4 片 M", "右列先取 M10", "再分 M 和 F", "F1–4 转 90°", "图上 6 × 8 × 3"],
        ["左宽 39，右 60", "左上先取 93", "T1、T2 转 90°", "右侧先切两条 P", "撑各取 10 方坯", "沿斜边留半片"],
        ["先取整长 D0", "上方左宽 60", "右侧 QL 转 90°", "F5–8 共 4 片", "每片 8 × 6 × 3", "保留原板端边"],
        ["先取整长 D1", "上方左宽 60", "右侧 QR 转 90°", "F9–12 共 4 片", "每片 8 × 6 × 3", "保留原板端边"],
    ]
    for i, lines in enumerate(notes, 1):
        X = 12 + 141 * ((i - 1) % 2)
        Y = 29 + 56 * ((i - 1) // 2)
        n = draw_board(a, "A", i, X, Y)
        a.t(X + 104, Y + 5.6, f"A{i} 板   /   {n} 片", 3.88, TEAL, True)
        for j, line in enumerate(lines):
            a.t(X + 104, Y + 13.5 + j * 6.45, line, 3.08, INK if j < 3 else GREY, j == 0, limit=28)
        link(a, X + 102, Y, 30, 49, "build-2-2" if i <= 3 else "build-2-3")


def sheet3():
    a = start(
        3,
        "B   /   7 张方案   ·   前六张 35 片",
        "每道预留 2 mm。保留原 23 片的位置。电池托板下方各取 6 片前脚，另 16 片接第 4 页。不要再切 A。",
    )
    notes = {
        2: ["45 前电池托板", "19 左垫块 JL", "04 前托台背板", "F1–6 共 6 片", "8 × 6 × 3", "保留托板下料条"],
        3: ["46 后电池托板", "20 右垫块 JR", "44 后托台背板", "F7–12 共 6 片", "8 × 6 × 3", "保留托板下料条"],
        4: ["38、39 滑靴条", "保留原板端边", "两段端面对接", "合长 200"],
        5: ["15 左下盖片", "11 左上侧片", "21 左后盖片", "04 前托台台板", "16 × 14 × 3", "长边沿机身"],
        6: ["16 右下盖片", "12 右上侧片", "22 右后盖片", "44 后托台台板", "16 × 14 × 3", "长边沿机身"],
    }
    for i in range(1, 7):
        X = 12 + 141 * ((i - 1) % 2)
        Y = 29 + 56 * ((i - 1) // 2)
        n = draw_board(a, "B", i, X, Y)
        if i == 1:
            bracket_detail(a, X, Y)
        if i in (2, 3):
            a.t(X + 66.75, Y + 44.2, "8×6×3", 2.8, BLUE, True, 0.5)
        a.t(X + 104, Y + 5.6, f"B{i} 板   /   {n} 片", 3.85, AMBER, True)
        for j, line in enumerate(notes.get(i, [])):
            col = (BLUE if i in (2, 3) else AMBER) if j >= 3 and i != 4 else GREY
            a.t(X + 104, Y + 13.5 + 6.45 * j, line, 3.03, col, j in (0, 3), limit=28)
        link(a, X + 102, Y, 30, 49, "build-2-2" if i < 4 else "build-2-3")


def sheet4():
    a = start(
        4,
        "B7   /   最后 16 片   ＋   两种方案怎么选",
        "左上是 B 的第 7 张板。选 A 就跳过这个轮廓。两套都用 100 × 50 原板，名义厚 3。先量配件再放样。",
    )
    assert draw_board(a, "B", 7, 12, 30) == 16
    a.t(12, 86.4, "B7   先纵分 38 和 60，两列间留 2。", 3.43, AMBER, True)
    a.t(12, 92.8, "左列切报警器两片。右列分 18、18、8 高三排。", 3.13, INK)
    a.t(12, 99.2, "先夹长条，再逐块截短。M13、M14 旋转 90° 使用。", 3.13, INK)
    link(a, 12, 81, 100, 20, "build-9-2")
    a.rec(121, 29, 164, 9, None, fill=INK)
    a.t(125, 35.2, "先试锯，再按每刀实际需要的宽度选图", 3.95, white, True)
    for j, line in enumerate(
        [
            "同厚废料先量原宽，锯一次。原宽减去两段实宽，就是这刀的锯缝。",
            "换位置试 3 次，取最大值，再加每道需要的修边、走偏余量，合计为 g。",
            "例   锯缝 0.7 ＋ 余量 0.2 ＝ 0.9，可选 A。锯缝 1.0 ＋ 0.2 ＝ 1.2，选 B。",
        ]
    ):
        a.t(124, 44.5 + j * 6.2, line, 3.33, INK, j == 1, limit=158)
    for j, (name, msg, color, bg) in enumerate(
        [
            ("g ≤ 1", "A   用 6 张，补 0 张。只按第 1 页切，第 2 页核尺。", TEAL, MINT),
            ("1 < g ≤ 2", "B   用 7 张，缺 1 张。按第 3、4 页切，第 2 页核尺。", AMBER, CREAM),
            ("g > 2", "先换细锯或重排。不要压缩零件尺寸。", INK, SKY),
        ]
    ):
        y = 60 + j * 9.3
        a.rec(121, y, 164, 8.5, None, fill=bg)
        a.t(125, y + 5.95, name, 3.64, color, True)
        a.t(151, y + 5.95, msg, 3.36, color, True)
    a.t(
        124,
        93.8,
        "A5、A6 正好排满 27 ＋ 1 ＋ 22 ＝ 50。若只量到锯缝 1，已经没有修边余量。",
        3.1,
        INK,
        True,
        limit=158,
    )
    a.t(124, 100, "先检查整边方正。P0 用满 50 宽，D0、D1 各用满 100 长。板材不足尺先停。", 3.12, INK)
    for x, title, tone, lines in [
        (
            12,
            "A  /  六张新板的切割顺序",
            TEAL,
            [
                "A1  从左取 50 宽防火墙。右边自上而下按 16、16、14 分条。",
                "A2  先留底部 M 条。上部横向分 75 和 23.5。下部取 5 片 M。",
                "A3  从左取 75 宽料，分 W1 和下排 M。右列先取上方 M10。",
                "余下宽 24 分为 8、8、6 三列。前两列各取 2 片 M，末列 4 片 F。",
                "A4  左列 93 下分两块 J 和两块 T。右侧 P 下四个方坯各留一半。",
                "A5、A6  先取 100 × 22 耐磨条。再分 60、30、8 三列。",
                "两块 Q 按图转排。装机时恢复机身方向长 26、横向宽 30。",
            ],
        ),
        (
            153,
            "B  /  七张方案与旧排样的衔接",
            AMBER,
            [
                "B1  左取 P0，右切 U，最后切四个三角撑。每个方坯只取 1 片。",
                "B2、B3  先分左宽 75。托板下面各留一条，取 F 各 6 片。",
                "若已切旧版，先找两条可用净料，各至少 58 × 6，另留夹持位。",
                "B4  取两条 100 × 22。B5、B6 左宽 60，分 V 和 P，右切 Q 和 T。",
                "B7  按本页左上图取 14 片 M、报警器托板和背板各 1 片。",
                "试锯、试胶、备用件和舵角背板未计入 51 片。余料不足先重排。",
                "板厚或配件改变时先重算叠层，切完分袋称重，再复核重心。",
            ],
        ),
    ]:
        a.rec(x, 106, 132, 9, None, fill=tone)
        a.t(x + 3, 112.2, title, 3.78, white, True)
        for j, line in enumerate(lines):
            a.t(x + 1, 122 + j * 7.55, line, 3.09, INK, j in (0, 5), limit=130)
    a.rec(12, 173.5, 273, 17.5, None, fill=MINT)
    a.t(
        15,
        180.3,
        "读图   /   以每板左上角为零点，向右量 u、向下量 v。黑线是净边，锯缝全部落在留白。两条相邻黑线之间只算一次预留。",
        3.38,
        TEAL,
        True,
    )
    a.t(
        15,
        187.3,
        "锯缝较窄时按净尺寸修边，原板边优先保留。小件夹在垫板上，用挡块控长，成人操作。四片三角撑均为直角边 10、厚 3，斜边约 14.14。",
        3.1,
        INK,
    )


def sheet2():
    a = start(
        2,
        "共用核尺页  /  已计入排样，请勿重复切",
        "M 为 8 × 18 叠片，F 为 8 × 6 前脚。按木厚 3、耳下高 14、报警器 38 × 22 试排，先量实物再切。",
    )

    def band(x, y, w, t, r):
        a.rec(x, y, w, 9, None, fill=INK)
        a.t(x + 3, y + 6.15, t, 3.65, white, True)
        a.t(x + w - 3, y + 6.1, r, 3.05, white, False, 1)

    band(12, 29, 132, "02  左舵机木座", "13 片  /  1:1")
    band(153, 29, 132, "03  右舵机木座", "13 片  /  1:1")
    for x, side in ((12, "02"), (153, "03")):
        link(a, x, 29, 132, 9, f"part-{side}-stack")
        for j in range(7):
            xx = x + 2 + j * 11 + (4 if j >= 2 else 0)
            label(a, xx, 43, 8, 18, "跨" if j < 2 else "后", TEAL if j < 2 else BLUE)
        for j in range(6):
            label(a, x + 92 + (j % 3) * 12, 43 + 12 * (j // 3), 8, 6, "脚", AMBER)
        a.t(x + 11.5, 67.8, "跨片 × 2", 3.22, TEAL, True, 0.5)
        a.t(x + 54, 67.8, "后座 × 5", 3.22, BLUE, True, 0.5)
        a.t(x + 108, 67.8, "前脚 × 6", 3.22, AMBER, True, 0.5)
        a.t(x + 11.5, 74.8, dimensions(8, 18), 3.32, INK, True, 0.5)
        a.t(x + 54, 74.8, dimensions(8, 18), 3.32, INK, True, 0.5)
        measure(a, x + 116, 61, 8, "8", 3.2)
        for yy in (43, 55):
            measure(a, x + 124, yy, 6, "6", 3.4, True)
        a.path([(x + 95, 62), (x + 95, 66.8), (x + 98, 66.8)], AMBER, 0.18)
        a.t(x + 108, 74.8, dimensions(8, 6), 3.5, INK, True, 0.5)
    band(12, 81, 132, "每侧怎样叠", "前座端面  /  放大 3 倍")
    for j in range(5):
        y = 95 + j * 9
        if j < 2:
            a.rec(16, y, 54, 9, dark, 0.19, fill=MINT)
        else:
            for x in (16, 52):
                a.rec(x, y, 18, 9, dark, 0.19, fill=CREAM)
    a.t(43, 101.4, "跨片   8 × 18 × 3", 3.2, TEAL, True, 0.5)
    a.t(43, 110.4, "跨片   8 × 18 × 3", 3.2, TEAL, True, 0.5)
    for x in (25, 61):
        for y in (118.6, 127.6, 136.6):
            a.t(x, y, "8×6×3", 3.05, AMBER, True, 0.5)
    a.t(43, 125.8, "线口", 3.25, GREY, True, 0.5)
    a.t(43, 132, "6 × 9", 3.15, GREY, False, 0.5)
    text = [
        "前座两脚各叠 3 片，",
        "顶上横跨 2 片。",
        "后座用 5 片整片叠齐。",
        "前后座示例高均为 15。",
        "先试穿插头，再试螺钉。",
        "两耳孔按实物转印。",
    ]
    for j, s in enumerate(text):
        a.t(76, 100 + 7.55 * j, s, 3.18, INK, j == 3)
    link(a, 12, 81, 132, 62, "build-8-4")
    band(153, 81, 132, "92、93  报警器托架", "2 片  /  1:1")
    label(a, 156, 95, 38, 23.5, "92  报警器托板", BLUE)
    label(a, 156, 123, 38, 16, "93  报警器背板", BLUE)
    for j, s in enumerate(
        [
            "先量报警器、插针和线弯。",
            "两块 38 长边沿机身布置。",
            "背板竖放，托板平放，底面齐。",
            "托板的 38 × 3 窄边贴背板内侧。",
            "环氧 AB 胶薄涂，夹成直角。",
            "先试电池前后移动，再固定。",
        ]
    ):
        a.t(200, 100 + 7.55 * j, s, 3.24, INK, j in (0, 2))
    link(a, 153, 81, 132, 62, "alarm-tray")
    checklist(a)


def checklist(a):
    # Reuse the dimensions / counts of the actual cut outlines, not a second BOM.
    captions = {
        "P0": "05  防火墙 P0",
        "U": "13、14  翼下承座 U",
        "W": "45、46  电池托板 W",
        "J": "19、20  杆端垫块 J",
        "D": "38、39  滑靴耐磨条 D",
        "V": "15、16  下盖片 V",
        "P": "11、12  上侧片 P",
        "Q": "21、22  后盖片 Q",
        "T": "04、44  T 磁铁台板",
        "B": "04、44  B 托台背板",
        "S": "04、44  S 三角撑（直角边）",
        "M": "02、03  M 跨片4 ＋ 后座10",
        "F": "02、03  F 舵机前脚",
        "92": "92  报警器托板",
        "93": "93  报警器背板",
    }
    rows = {key: (w, h, n) for (key, w, h), n in stock.items()}
    assert rows.keys() == captions.keys() and len(stock) == len(rows) and sum(stock.values()) == 51
    a.rec(12, 147.5, 273, 8, None, fill=MINT)
    a.t(
        15,
        153.12,
        "逐项清点   /   主体 15 ＋ 托台 8 ＋ 舵机座 26 ＋ 报警器 2 ＝ 51 片（含试件）",
        3.65,
        TEAL,
        True,
    )
    a.t(282, 153.1, "每片净尺寸（mm）   /   全机数量", 3.15, TEAL, True, 1)
    for j, (key, caption) in enumerate(captions.items()):
        w, h, n = rows[key]
        x = 12 + (j // 5) * 92.5
        y = 160.5 + (j % 5) * 6.25
        tone = AMBER if key in ("T", "B", "S") else TEAL if j < 8 else BLUE
        a.rec(x + 1, y - 2.7, 2.7, 2.7, tone, 0.22)
        a.t(x + 5.6, y, caption, 3.03, tone, True, limit=43)
        a.t(x + 72.6, y, dimensions(w, h), 3.1, INK, True, 1, limit=23)
        a.t(x + 86.4, y, f"{n} 片", 3.1, INK, False, 1)
        if j % 5 != 4:
            a.line(x + 0.5, y + 1.75, x + 87, y + 1.75, RULE, 0.13)
    a.t(
        12,
        191.7,
        "不含试锯、试胶和备用件。55、56 号舵角先看实物是否配背板，再定孔距与外形，暂不下料。",
        3.03,
        GREY,
    )
    a.t(285, 191.7, "点击标题查看 3D", 3.05, TEAL, True, 1)


def sheet_c():
    pieces = deferred_shelves()
    a = start(
        1,
        "C   /   暂缓磁吸舱盖   ·   6 张切 43 片",
        "主体 15 ＋ 舵机座 26 ＋ 报警器托架 2。前后磁铁托台 8 片暂不切。用 6 张未切的 100 × 50 板，勿再切 A、B。",
        1,
    )
    notes = [
        ["先取 50 宽 P0", "右侧取两条 U", "余下 14 分两排", "F1–10 舵机前脚", "每片 8 × 6 × 3", "每排各 5 片"],
        [
            "先分上排高 38",
            "橙色处仅 1.5",
            "75 ＋ 1.5 ＋ 23.5",
            "92 装机转 90°",
            "底部取 8 宽条",
            "每段 18，共 5 片",
        ],
        ["先分上排高 38", "取 W1，再取 JL", "右列取 M6、M7", "底部 M8–12", "M 片共 14 片", "左右座各用 7 片"],
        ["保留整长 100", "分两条 22 宽料", "不先修短端头", "两条端面对接", "合长 200", "两端保持方正"],
        ["左宽 60，右 38", "左切 VL、PL", "右上取 QL", "旁取 M13、F11", "脚 8 × 6 × 3", "下取报警器背板"],
        ["左宽 60，右 38", "左切 VR、PR", "右上取 QR", "旁取 M14、F12", "脚 8 × 6 × 3", "JR 装机转 90°"],
    ]
    for i, lines in enumerate(notes, 1):
        X, Y = 12 + 141 * ((i - 1) % 2), 29 + 56 * ((i - 1) // 2)
        n = draw_board(a, "C", i, X, Y, [c for c in pieces if c.board == i])
        a.t(X + 104, Y + 5.6, f"C{i} 板   /   {n} 片", 3.88, AMBER if i == 2 else TEAL, True)
        for j, line in enumerate(lines):
            color = AMBER if i == 2 and j in (1, 2) else INK if j < 3 else GREY
            a.t(X + 104, Y + 13.5 + j * 6.45, line, 3.08, color, j == 0 or (i == 2 and j == 1), limit=28)
    a.t(
        12,
        198.45,
        "100% 打印，复量标尺。先用废料试切 3 次，最大切缝加修边余量，C2 橙色处须 ≤ 1.5，其余 ≤ 2。",
        3.06,
        INK,
        True,
        limit=207,
    )
    a.t(
        12,
        203.2,
        "先量板厚、舵机耳高及报警器。按黑线留净料，成人夹紧后分条再截短。W0、W1 电池托板和绑带照常保留。",
        2.93,
        GREY,
        limit=206,
    )
    return pieces


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--defer-shelves", action="store_true", help="only the separate 43-piece C sheet")
if parser.parse_args().defer_shelves:
    pieces = sheet_c()
    path = out / "DD01-R7-wood-C.pdf"
    doc.set_metadata({"title": "DD01 纸燕 840 · R7 暂缓磁吸舱盖 · 6 张 43 片", "author": "DD01"})
    doc.xref_set_key(doc.pdf_catalog(), "ViewerPreferences", "<</PrintScaling/None/Duplex/Simplex>>")
    doc.save(path, deflate=True, garbage=4)
    doc.close()
    with fitz.open(path) as plates:
        page = plates[0]
        mm = 72 / 25.4
        assert abs(page.rect.width / mm - 297) < 0.01 and abs(page.rect.height / mm - 210) < 0.01

        def bounds(c):
            x = 12 + 141 * ((c.board - 1) % 2) + c.u
            y = 29 + 56 * ((c.board - 1) // 2) + c.v
            return (x, y, x + c.wh[0], y + c.wh[1])

        actual = Counter(
            tuple(round(v / mm, 2) for v in d["rect"])
            for d in page.get_drawings()
            if d["fill"] and d["color"] and bytes(round(c * 255) for c in d["color"]).hex() == dark.lower()
        )
        assert actual == Counter(map(bounds, pieces))
        page.get_pixmap(matrix=fitz.Matrix(2, 2)).save(path.with_suffix(".png"))
    raise SystemExit


sheet1()
sheet2()
sheet3()
sheet4()
write_table()
doc.set_metadata({"title": "DD01 纸燕 840 · R7 椴木 51 片 · 六张和七张排样", "author": "DD01"})
doc.set_toc(
    [
        [1, "A 六张切齐 51 片", 1],
        [1, "核尺、木座叠法与清单", 2],
        [1, "B 前六张", 3],
        [1, "B 第七张及两套切割顺序", 4],
    ]
)
doc.xref_set_key(doc.pdf_catalog(), "ViewerPreferences", "<</PrintScaling/None/Duplex/Simplex>>")
doc.save(out / "DD01-R7-wood-A4.pdf", deflate=True, garbage=4)
doc.close()
with fitz.open(out / "DD01-R7-wood-A4.pdf") as plates:
    for i, page in enumerate(plates, 1):
        page.get_pixmap(matrix=fitz.Matrix(2, 2)).save(out / f"DD01-R7-wood-{i}.png")
