"""R7 wood templates. Read F1 net cuts, add the magnetic shelves, then render the two trial assemblies."""

from pathlib import Path
import csv, io, fitz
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


def start(n, title, subtitle):
    a = Sheet(doc)
    a.rec(12, 8, 2, 15, None, fill=TEAL)
    a.t(17, 14, title, 5.85, INK, True)
    a.t(17, 21.8, subtitle, 3.25, GREY)
    a.t(285, 12.8, "DD01   /   纸燕 840     ·     v0.4 R7      /      0%d   0%d" % (n, 2), 3.2, TEAL, True, 1)
    a.t(285, 21.6, "A4 横向    /    1:1    /    单位 mm    /    椴木层板名义厚 3", 3.05, GREY, False, 1)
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


def label(a, x, y, w, h, l1, l2="", color=TEAL):
    a.rec(x, y, w, h, dark, 0.2, fill=CREAM if color == AMBER else MINT if color == TEAL else SKY)
    a.t(
        x + w / 2,
        y + h / 2 + (-0.95 if l2 else 1.17),
        l1,
        3.5 if w > 15 else 3.0,
        color,
        True,
        0.5,
        limit=w - 1,
    )
    if l2:
        a.t(x + w / 2, y + h / 2 + 4.55, l2, 3.08, INK, False, 0.5, limit=w - 1)


def sheet1():
    a = start(
        1,
        "六张原板  /  主体 15 片 ＋ 磁铁托台 8 片",
        "绿色为 F1 原图，橙色从空白处取。黑线是成品边，虚线是原板边。最小件距 2，先试锯，锯缝过宽就换余料。",
    )
    names = dict(P="上侧片", U="翼下承座", V="下盖片", J="杆端垫块", W="电池托板", Q="后盖片", D="滑靴耐磨条")
    notes = [
        ["05 防火墙", "13、14 承座", "04、44 三角撑", "直角边均为 10", "每格留橙色半片", "P0 暂不钻孔"],
        ["45 前托板", "19 左垫块 JL", "11.5 × 30", "04 前托台背板"],
        ["46 后托板", "20 右垫块 JR", "11.5 × 30", "44 后托台背板"],
        ["38、39 滑靴条", "两段端面对接", "合长 200", "保留原板端边"],
        ["15 左下盖片", "11 左上侧片", "21 左后盖片", "04 前托台台板"],
        ["16 右下盖片", "12 右上侧片", "22 右后盖片", "44 后托台台板"],
    ]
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
                label(a, x, y, w, h, "P0   前防火墙", "50 × 50")
            elif k[0] == "J":
                label(a, x, y, w, h, k)
            else:
                label(a, x, y, w, h, k + "  " + names[k[0]], f"{w:g} × {h:g}")
        if i == 1:
            for u in (52, 64, 76, 88):
                x, y = X + u, Y + 36
                boxes.append(box(u, 36, u + 10, 46))
                a.rec(x, y, 10, 10, GREY, 0.18, [0.8, 0.7])
                a.path([(x, y), (x, y + 10), (x + 10, y + 10)], dark, 0.2, fill="FFE0A8", closed=True)
        if i in (2, 3, 5, 6):
            u, w = (78, 20) if i <= 3 else (63, 16)
            label(a, X + u, Y + 33, w, 14, "背板" if i <= 3 else "台板", f"{w} × 14", AMBER)
            boxes.append(box(u, 33, u + w, 47))
        assert all(box(0, 0, 100, 50).covers(r) for r in boxes)
        assert min(a1.distance(b1) for a1, b1 in combinations(boxes, 2)) >= 2
        count += len(boxes)
        a.t(X + 104, Y + 5.6, f"{i:02d} 板   /   {len(boxes)} 片", 3.85, INK, True)
        for j, note in enumerate(notes[i - 1]):
            col = AMBER if "托台" in note or (i == 1 and j >= 2) else GREY
            a.t(X + 104, Y + 13.5 + 6.45 * j, note, 3.04, col, j == 0, limit=28)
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
            label(a, xx, 43, 8, 18, "跨" if j < 2 else "后", "", TEAL if j < 2 else BLUE)
        for j in range(6):
            label(a, x + 92 + (j % 3) * 12, 43 + 12 * (j // 3), 8, 6, "脚", "", AMBER)
        a.t(x + 11.5, 67.8, "跨片 × 2", 3.22, TEAL, True, 0.5)
        a.t(x + 54, 67.8, "后座 × 5", 3.22, BLUE, True, 0.5)
        a.t(x + 108, 67.8, "前脚 × 6", 3.22, AMBER, True, 0.5)
        a.t(x + 32, 74.8, "8 × 18    共 7 片", 3.5, INK, True, 0.5)
        a.t(x + 108, 74.8, "8 × 6", 3.5, INK, True, 0.5)
    band(12, 81, 132, "每侧怎样叠", "前座端面  /  放大 3 倍")
    for j in range(5):
        y = 95 + j * 9
        if j < 2:
            a.rec(16, y, 54, 9, dark, 0.19, fill=MINT)
        else:
            for x in (16, 52):
                a.rec(x, y, 18, 9, dark, 0.19, fill=CREAM)
    a.t(43, 101.4, "跨片", 3.2, TEAL, True, 0.5)
    a.t(43, 110.4, "跨片", 3.2, TEAL, True, 0.5)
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
    label(a, 156, 95, 38, 23.5, "92  托板", "38 × 23.5", BLUE)
    label(a, 156, 123, 38, 16, "93  背板", "38 × 16", BLUE)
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
    a.rec(12, 148, 273, 20, None, fill=MINT)
    a.t(
        16,
        156.2,
        "分袋点数     主体 15  ＋  两套磁铁托台 8  ＋  两侧舵机座 26  ＋  报警器托架 2  ＝  51 片（示例）",
        4.08,
        TEAL,
        True,
    )
    a.t(
        16,
        163.8,
        "托台每套 1 块台板、1 块背板、2 块直角三角撑。木座前脚中间保持畅通。木层之间用环氧 AB 胶，按说明夹紧固化。",
        3.18,
        INK,
    )
    a.t(12, 177.2, "舵角背板另计", 3.7, AMBER, True)
    a.t(
        42.5,
        177.2,
        "先核对 55、56 号舵角有无配套背板和紧固件。待确认底座、孔距与倒角位置后，再决定是否补做。",
        3.25,
        INK,
    )
    a.t(12, 187, "点标题看 3D", 3.32, TEAL, True)
    a.t(
        42.5,
        187,
        "本页为 R7 试件示例。第 1 页沿用 F1 第 25 页和托台排样。原板名义尺寸 100 × 50，试胶、试锯和备用件未计入。",
        3.1,
        GREY,
    )


sheet1()
sheet2()
doc.set_metadata({"title": "DD01 纸燕 840 · R7 椴木切割图与试件清单", "author": "DD01"})
doc.set_toc([[1, "01 原板 6 张与托台余料", 1], [1, "02 舵机木座与报警器托架试件", 2]])
doc.xref_set_key(doc.pdf_catalog(), "ViewerPreferences", "<</PrintScaling/None/Duplex/Simplex>>")
doc.save(out / "DD01-R7-wood-A4.pdf", deflate=True, garbage=4)
doc.close()
with fitz.open(out / "DD01-R7-wood-A4.pdf") as plates:
    for i, page in enumerate(plates, 1):
        page.get_pixmap(matrix=fitz.Matrix(2, 2)).save(out / f"DD01-R7-wood-{i}.png")
