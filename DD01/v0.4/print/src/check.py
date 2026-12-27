"""Read back final PDF vectors and clipped tiles. Requires no physical printer."""

import csv
from collections import Counter

import fitz
import numpy as np
from shapely.geometry import LineString, box
from shapely.ops import unary_union

from make import BOARDS, CUT, LENGTH, MM, NAVY, OUT, preflight, rgb


def same(c, code):
    return c and max(abs(a - b) for a, b in zip(c, rgb(code))) < 1e-4


def cuts(page):
    return [d for d in page.get_drawings() if same(d.get("color"), CUT)]


def paths(d, uv):
    for typ, *data in d["items"]:
        if typ == "l":
            pts = data
        elif typ == "qu":
            q = data[0]
            pts = [q.ul, q.ur, q.lr, q.ll, q.ul]
        elif typ == "re":
            q = data[0]
            pts = [q.tl, q.tr, q.br, q.bl, q.tl]
        else:
            raise ValueError(typ)
        yield LineString([uv(x, y) for x, y in pts])


def near(actual, target, tol=0.008):
    assert np.allclose(actual, target, atol=tol, rtol=0), (actual, target)


def verify_outline(i, curves):
    model = unary_union([p.boundary for p in BOARDS[i].values()])
    printed = unary_union(curves)
    near(printed.hausdorff_distance(model), 0, 0.009)
    near(printed.length, model.length, 0.055)


def whole():
    with fitz.open(OUT / "DD01-v04-boards.pdf") as d:
        assert len(d) == 2
        for i, p in enumerate(d):
            near(np.array(p.rect) / MM, [0, 0, 900, 500])
            verify_outline(i, [path for q in cuts(p) for path in paths(q, lambda x, y: (x / MM, y / MM))])
            for block in p.get_text("dict")["blocks"]:
                for l in block["lines"]:
                    x, y, u, v = np.array(l["bbox"]) / MM
                    assert x // 180 == u // 180 and y // 250 == v // 250, l


def test_pages(extra, f):
    # f removes the optional precompensation to model the printer's measured contraction.
    def norm(x, y):
        return ((x / MM - 105) * f + 105, (y / MM - 148.5) * f + 148.5)

    with fitz.open(OUT / f"DD01-v04-A4{extra}.pdf") as d:
        assert len(d) == 27
        for p in d:
            near(np.array(p.rect) / MM, [0, 0, 210, 297])
            assert "�" not in p.get_text()
            assert any(
                abs(max(z["rect"].width, z["rect"].height) * f / MM - 50) < 0.005
                and min(z["rect"].width, z["rect"].height) < 0.005
                for z in p.get_drawings()
            )
        near([v * f / MM for v in (cuts(d[0])[0]["rect"].width, cuts(d[0])[0]["rect"].height)], [100, 100])
        for i in range(2):
            clipped = []
            marks = Counter()
            for j in range(10):
                p = d[4 + i * 10 + j]
                r, c = divmod(j, 5)
                u, v = 180 * c, 250 * r
                # The nested Form XObject has a physical 180 x 250 clip. Its PDF origin is bottom-left.
                clip = p.get_xobjects()[2][3]
                near(np.array(clip) / MM, [15, 23.5, 195, 273.5])

                def uv(x, y):
                    X, Y = norm(x, y)
                    return X - 15 + u, Y - 23.5 + v

                for z in p.get_drawings():
                    if same(z["color"], CUT):
                        for curve in paths(z, uv):
                            q = curve.intersection(box(u, v, u + 180, v + 250))
                            if q.length:
                                clipped.append(q)
                    if same(z["fill"], NAVY) and len(z["items"]) == 3:
                        a, b, m, n = np.round(np.array([uv(*z["rect"].tl), uv(*z["rect"].br)]).flatten(), 2)
                        xy = (
                            (a if a == u else m, (b + n) / 2)
                            if n - b > 3
                            else ((a + m) / 2, b if b == v else n)
                        )
                        marks[xy] += 1
            assert len(marks) == 26 and set(marks.values()) == {2}, marks
            verify_outline(i, clipped)

        def rotated(x, y):
            u, v = norm(x, y)
            return 297 - v, u

        wood = cuts(d[24])
        assert len(wood) == 15
        for j, sh in enumerate(BOARDS[2:]):
            for k, p in sh.items():
                x, y = 18 + 136 * (j % 2), 23 + 54 * (j // 2)
                z = wood.pop(0)
                q = unary_union(list(paths(z, lambda u, v: tuple(np.array(rotated(u, v)) - [x, y]))))
                near(q.hausdorff_distance(p.boundary), 0)
        rods = [l for z in cuts(d[25]) for l in paths(z, rotated)]
        for row, span in enumerate([220, 220, 212, 200, LENGTH - 200]):
            top, bottom = sorted(
                [g for g in rods if g.length > 100 and abs(g.centroid.y - (44 + 25 * row)) < 3],
                key=lambda g: g.centroid.y,
            )
            near((top.length + bottom.length) / 2, span)
            near(bottom.centroid.y - top.centroid.y, 3)
        ends = [g for g in rods if g.length < 6]
        near(sorted(g.length for g in ends), [3, 3, 3 * LENGTH / 268, 3 * LENGTH / 268])
        print(extra or "100", "| 27 sheets, 52 pairs of marks, 17 PP, 15 wood, 5 gauge strips OK")


def manual():
    with fitz.open(OUT / "DD01-v04-manual.pdf") as d:
        assert len(d) == 12
        for p in d:
            assert "�" not in p.get_text()
            for b in p.get_text("blocks"):
                x, y, u, v = np.array(b[:4]) / MM
                assert min(x, 210 - u, 297 - v) > 8
                if y < 272:
                    assert v < 274, (p.number, b)
    with (OUT / "DD01-v04-cuts.csv").open(encoding="utf-8-sig") as f:
        records = list(csv.reader(f))[1:]
    assert len(records) == len({x[1] for x in records}) == 36
    print("Manual 12 pp, cut list 36 parts OK")


if __name__ == "__main__":
    preflight()
    whole()
    test_pages("", 1)
    test_pages("-P97", 0.97)
    manual()
