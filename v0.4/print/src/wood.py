"""R7 wood templates. Read F1 net cuts, add the magnetic shelves, then render the two trial assemblies."""

from pathlib import Path
import csv, io, fitz
from collections import Counter
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools import subset
import make, paint
from paint import Sheet, rect, INK, TEAL, GREY, MINT, AMBER, CREAM, RULE, SKY, BLUE
from shapely.geometry import box
from itertools import combinations

base = Path(__file__).resolve().parents[1]
out = base
with (base / "DD01-v04-cuts.csv").open(encoding="utf-8-sig") as f:
    parts = [(int(t[0][-1]), t[1], *map(float, t[4:8])) for t in csv.reader(f) if t[0].startswith("椴木")]
assert len(parts) == 15 and paint.R6["positions"]["edition"] == "R7"


@lru_cache(None)
def font(b):
    chars = Path(__file__).read_text() + "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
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
stock = Counter()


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


def start(n, title, subtitle):
    a = Sheet(doc)
    a.rec(12, 8, 2, 15, None, fill=TEAL)
    a.t(17, 14, title, 5.85, INK, True)
    a.t(17, 21.8, subtitle, 3.25, GREY)
    a.t(285, 12.8, "DD01   /   纸燕 840     ·     v0.4 R7      /      0%d / 0%d" % (n, 2), 3.2, TEAL, True, 1)
    a.t(285, 21.6, "A4 横向　/　下料 1:1　/　横 × 纵 × 厚（mm）　/　板厚 3 待实测", 3.05, GREY, False, 1)
    a.line(12, 25, 285, 25, RULE)
    a.line(12, 194, 285, 194, RULE)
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


def label(a, x, y, w, h, title, group, color=TEAL):
    a.rec(x, y, w, h, dark, 0.2, fill=CREAM if color == AMBER else MINT if color == TEAL else SKY)
    stock[group, w, h] += 1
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


def sheet1():
    a = start(
        1,
        "六张原板  /  主体 15 片 ＋ 磁铁托台 8 片",
        "每板 100 × 50 × 3。绿色为主体，橙色为托台。三角撑每格留半片，前后托台各用 2 片。黑线为净边，最小件距 2。",
    )
    names = dict(P="上侧片", U="翼下承座", V="下盖片", J="杆端垫块", W="电池托板", Q="后盖片", D="滑靴耐磨条")
    nums = {v["id"]: v["number"] for v in paint.R6["positions"]["items"]}
    notes = {
        2: [
            "45 前电池托板",
            "19 左垫块 JL",
            dimensions(11.5, 30),
            "04 前托台背板",
            dimensions(20, 14),
            "长边沿机身",
        ],
        3: [
            "46 后电池托板",
            "20 右垫块 JR",
            dimensions(11.5, 30),
            "44 后托台背板",
            dimensions(20, 14),
            "长边沿机身",
        ],
        4: ["38、39 滑靴条", "保留原板端边", "两段端面对接", "合长 200"],
        5: ["15 左下盖片", "11 左上侧片", "21 左后盖片", "04 前托台台板", dimensions(16, 14), "长边沿机身"],
        6: ["16 右下盖片", "12 右上侧片", "22 右后盖片", "44 后托台台板", dimensions(16, 14), "长边沿机身"],
    }
    count = 0
    for i in range(1, 7):
        X = 12 + 141 * ((i - 1) % 2)
        Y = 29 + 56 * ((i - 1) // 2)
        a.rec(X, Y, 100, 50, GREY, 0.2, [0.8, 0.8], fill="FAFBFC")
        boxes = []
        for j, k, u, v, w, h in parts:
            if i != j:
                continue
            x, y = X + u, Y + v
            boxes.append(box(u, v, u + w, v + h))
            if k == "P0":
                label(a, x, y, w, h, "05  P0  前防火墙", "P0")
                a.t(x + 25, y + 38, "孔位按实物转印", 3.1, GREY, False, 0.5)
                a.t(x + 25, y + 44, "下料时不钻孔", 3.1, GREY, True, 0.5)
            elif k[0] == "J":
                label(a, x, y, w, h, k, "J")
                measure(a, x + w, y, h, "30", 4.25, True, TEAL)
            else:
                label(a, x, y, w, h, nums[k] + "  " + k + "  " + names[k[0]], k[0])
        if i == 1:
            for u in (52, 64, 76, 88):
                x, y = X + u, Y + 36
                boxes.append(box(u, 36, u + 10, 46))
                a.rec(x, y, 10, 10, GREY, 0.18, [0.8, 0.7])
                a.path([(x, y), (x, y + 10), (x + 10, y + 10)], dark, 0.2, fill="FFE0A8", closed=True)
                stock["tri", 10, 10] += 1
                a.t(x + 2.92, y + 8.33, "留", 2.85, AMBER, True, 0.5)
                measure(a, x, y + 10, 10, "10", 2.42)
            bracket_detail(a, X, Y)
        if i in (2, 3, 5, 6):
            u, w = (78, 20) if i <= 3 else (63, 16)
            kind = "背板" if i <= 3 else "台板"
            title = ("04 " if i in (2, 5) else "44 ") + kind
            label(a, X + u, Y + 33, w, 14, title, kind, AMBER)
            measure(a, X + u, Y + 47, w, str(w), 3.35)
            measure(a, X + u + w, Y + 33, 14, "14", 3.35, True)
            boxes.append(box(u, 33, u + w, 47))
        assert all(box(0, 0, 100, 50).covers(r) for r in boxes)
        assert min(a1.distance(b1) for a1, b1 in combinations(boxes, 2)) >= 2
        count += len(boxes)
        a.t(X + 104, Y + 5.6, f"{i:02d} 板   /   {len(boxes)} 片", 3.85, INK, True)
        for j, note in enumerate(notes.get(i, [])):
            col = AMBER if i != 4 and j >= 3 else GREY
            a.t(X + 104, Y + 13.5 + 6.45 * j, note, 3.04, col, j == 0 or (i != 4 and j in (3, 4)), limit=28)
        link(a, X + 102, Y, 30, 49, "build-2-2" if i < 4 else "build-2-3")
    assert count == 23


def sheet2():
    a = start(
        2,
        "先量实物  /  舵机木座 26 片 ＋ 报警器托架 2 片",
        "按木厚 3、舵机耳下高 14、报警器板 38 × 22 试排。以下 28 片另用余料，实际层数可能变化。只按确认后的尺寸切。",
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
            label(a, xx, 43, 8, 18, "跨" if j < 2 else "后", "整片", TEAL if j < 2 else BLUE)
        for j in range(6):
            label(a, x + 92 + (j % 3) * 12, 43 + 12 * (j // 3), 8, 6, "脚", "前脚", AMBER)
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
    label(a, 156, 95, 38, 23.5, "92  报警器托板", "BBtray", BLUE)
    label(a, 156, 123, 38, 16, "93  报警器背板", "BBrail", BLUE)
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
        "台板": "04、44  磁铁台板",
        "背板": "04、44  托台背板",
        "tri": "04、44  三角撑（直角边）",
        "整片": "02、03  跨片 4 ＋ 后座 10",
        "前脚": "02、03  舵机前脚",
        "BBtray": "92  报警器托板",
        "BBrail": "93  报警器背板",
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
        tone = AMBER if key in ("台板", "背板", "tri") else TEAL if j < 8 else BLUE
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


sheet1()
sheet2()
doc.set_metadata({"title": "DD01 纸燕 840 · R7 椴木切割图 · 逐片尺寸与清单", "author": "DD01"})
doc.set_toc([[1, "01 原板 6 张与托台余料", 1], [1, "02 舵机木座与报警器托架试件", 2]])
doc.xref_set_key(doc.pdf_catalog(), "ViewerPreferences", "<</PrintScaling/None/Duplex/Simplex>>")
doc.save(out / "DD01-R7-wood-A4.pdf", deflate=True, garbage=4)
doc.close()
with fitz.open(out / "DD01-R7-wood-A4.pdf") as plates:
    for i, page in enumerate(plates, 1):
        page.get_pixmap(matrix=fitz.Matrix(2, 2)).save(out / f"DD01-R7-wood-{i}.png")
