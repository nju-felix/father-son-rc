"""R7: two mutually exclusive guillotine layouts, in mm from top left.
A square is reserved for each triangular gusset, never two halves per kerf.
"""

import csv
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "DD01-R7-wood-cuts.csv"
with (ROOT / "DD01-v04-cuts.csv").open(encoding="utf-8-sig") as stream:
    original = {
        r[1]: (int(r[0][-1]), *map(float, r[4:8])) for r in csv.reader(stream) if r[0].startswith("椴木")
    }
assert len(original) == 15
names = {
    "P0": "前防火墙",
    "U": "翼下承座",
    "J": "杆端垫块",
    "W": "电池托板",
    "D": "滑靴耐磨条",
    "P": "上侧片",
    "Q": "后盖片",
    "V": "下盖片",
    "B": "托台背板",
    "T": "磁铁台板",
    "S": "三角撑方坯",
    "M": "舵机整片",
    "F": "舵机前脚",
    "92": "报警器托板",
    "93": "报警器背板",
}


def family(code):
    return code if code in ("P0", "92", "93") else code[0]


sizes = {code: vals[-2:] for code, vals in original.items()}
for prefix, n, dim in [
    ("B", 2, (20, 14)),
    ("T", 2, (16, 14)),
    ("S", 4, (10, 10)),
    ("M", 14, (8, 18)),
    ("F", 12, (8, 6)),
]:
    for i in range(1, n + 1):
        sizes[prefix + str(i)] = dim
sizes.update({"92": (38, 23.5), "93": (38, 16)})
gaps = {"A": 1, "B": 2}


@dataclass(frozen=True)
class Cut:
    board: int
    code: str
    u: float
    v: float
    turn: bool = False

    @property
    def wh(self):
        w, h = sizes[self.code]
        return (h, w) if self.turn else (w, h)


def layouts():
    A = [
        Cut(1, "P0", 0, 0),
        Cut(1, "UR", 51, 0),
        Cut(1, "UL", 51, 17),
        Cut(1, "B1", 51, 34),
        Cut(1, "B2", 72, 34),
        Cut(2, "W0", 0, 0),
        Cut(2, "92", 76, 0, True),
        Cut(3, "W1", 0, 0),
        Cut(3, "M10", 76, 0, True),
        Cut(4, "93", 0, 0),
        Cut(4, "JL", 0, 17),
        Cut(4, "JR", 12.5, 17),
        Cut(4, "T1", 25, 17, True),
        Cut(4, "T2", 25, 34, True),
        Cut(4, "PL", 40, 0),
        Cut(4, "PR", 40, 20),
    ]
    A.extend(Cut(2, "M" + str(i + 1), 19 * i, 39, True) for i in range(5))
    for i in range(4):
        A.extend(
            [
                Cut(3, "M" + str(i + 6), 19 * i, 39, True),
                Cut(3, "M" + str(i + 11), 76 + 9 * (i % 2), 9 + 19 * (i // 2)),
                Cut(3, "F" + str(i + 1), 94, 9 + 9 * i, True),
                Cut(4, "S" + str(i + 1), 40 + 11 * i, 40),
            ]
        )
    for i, side in enumerate("LR"):
        A.extend(
            [Cut(5 + i, "V" + side, 0, 0), Cut(5 + i, "Q" + side, 61, 0, True), Cut(5 + i, "D" + str(i), 0, 28)]
        )
        A.extend(Cut(5 + i, "F" + str(i * 4 + 5 + j), 92, 7 * j) for j in range(4))

    # Preserve the 23 blanks from the previous sheet in plan B.
    B = [Cut(board, k, u, v) for k, (board, u, v, w, h) in original.items()]
    B.extend(Cut(1, "S" + str(i + 1), 52 + i * 12, 36) for i in range(4))
    for i in range(2):
        B.extend([Cut(2 + i, "B" + str(i + 1), 78, 33), Cut(5 + i, "T" + str(i + 1), 63, 33)])
        B.extend(Cut(2 + i, "F" + str(6 * i + j + 1), 10 * j, 40) for j in range(6))
    B.extend([Cut(7, "92", 0, 0), Cut(7, "93", 0, 25.5)])
    B.extend(Cut(7, "M" + str(j + 1), 40 + 10 * (j % 6), 20 * (j // 6)) for j in range(12))
    B.extend([Cut(7, "M13", 40, 40, True), Cut(7, "M14", 60, 40, True)])
    return {"A": A, "B": B}


plans = layouts()


def board_parts(plan, i):
    return [cut for cut in plans[plan] if cut.board == i]


def split(items, gap):
    """Recursively find a full-width or full-height saw pass between two sets."""
    if len(items) == 1:
        return True
    for d in range(2):
        start = lambda item: (item.u, item.v)[d]
        ordered = sorted(items, key=start)
        end = 0
        for j, it in enumerate(ordered[:-1], 1):
            end = max(end, start(it) + it.wh[d])
            if start(ordered[j]) - end >= gap and split(ordered[:j], gap) and split(ordered[j:], gap):
                return True
    return False


def validate():
    assert sum(w * h for w, h in sizes.values()) == 27311
    for plan, counts in [("A", [5, 7, 14, 11, 7, 7]), ("B", [7, 9, 9, 2, 4, 4, 16])]:
        assert Counter(c.code for c in plans[plan]) == Counter(sizes.keys())
        assert len(plans[plan]) == 51
        for i, n in enumerate(counts, 1):
            items = board_parts(plan, i)
            assert len(items) == n
            for a in items:
                assert 0 <= a.u <= 100 - a.wh[0] and 0 <= a.v <= 50 - a.wh[1], a
            for a, b in combinations(items, 2):
                distance = max(
                    a.u - b.u - b.wh[0], b.u - a.u - a.wh[0], a.v - b.v - b.wh[1], b.v - a.v - a.wh[1]
                )
                assert distance >= gaps[plan], (a, b, distance)
            assert split(items, gaps[plan]), (plan, i)
        assert any(not split(board_parts(plan, i), gaps[plan] + 0.01) for i in range(1, len(counts) + 1))


def deferred_shelves():
    """C uses six fresh blanks. Only the W0/92 split needs a finer tool."""
    pieces = [
        Cut(1, "P0", 0, 0),
        Cut(1, "UR", 52, 0),
        Cut(1, "UL", 52, 18),
        Cut(2, "W0", 0, 0),
        Cut(2, "92", 76.5, 0, True),
        Cut(3, "W1", 0, 0),
        Cut(3, "JL", 77, 0),
        Cut(3, "M6", 90.5, 0),
        Cut(3, "M7", 90.5, 20),
        Cut(4, "D0", 0, 0),
        Cut(4, "D1", 0, 24),
        Cut(5, "93", 62, 32),
        Cut(6, "JR", 62, 32, True),
    ]
    for i in range(5):
        pieces.extend(
            [
                Cut(1, f"F{i + 1}", 52 + 10 * i, 36),
                Cut(1, f"F{i + 6}", 52 + 10 * i, 44),
                Cut(2, f"M{i + 1}", 20 * i, 40, True),
                Cut(3, f"M{i + 8}", 20 * i, 40, True),
            ]
        )
    for i, side in enumerate("LR"):
        pieces.extend(
            [
                Cut(i + 5, "V" + side, 0, 0),
                Cut(i + 5, "P" + side, 0, 29),
                Cut(i + 5, "Q" + side, 62, 0),
                Cut(i + 5, f"M{i + 13}", 90, 0),
                Cut(i + 5, f"F{i + 11}", 90, 20),
            ]
        )
    wanted = {k for k in sizes if family(k) not in ("B", "T", "S")}
    assert len(wanted) == len(pieces) == 43 and {c.code for c in pieces} == wanted
    assert sum(w * h for w, h in (c.wh for c in pieces)) == 25903
    for i, count in enumerate([13, 7, 9, 2, 6, 6], 1):
        items = [c for c in pieces if c.board == i]
        assert len(items) == count
        for c in items:
            assert 0 <= c.u <= 100 - c.wh[0] and 0 <= c.v <= 50 - c.wh[1]
        if i == 2:
            pair = [c for c in items if c.code in ("W0", "92")]
            lower = [c for c in items if c not in pair]
            assert len(pair) == 2 and split(pair, 1.5) and split(lower, 2)
            assert min(c.v for c in lower) - max(c.v + c.wh[1] for c in pair) >= 2
        else:
            assert split(items, 2)
    return pieces


def write_table():
    with CSV.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            [
                "方案_二选一",
                "每道预留_mm",
                "板号",
                "图纸页",
                "代码",
                "名称",
                "左上角向右u_mm",
                "左上角向下v_mm",
                "图上横_mm",
                "图上纵_mm",
                "名义厚_mm",
                "转90度",
                "原净宽_mm",
                "原净高_mm",
                "提示",
            ]
        )
        for plan, items in plans.items():
            for c in sorted(items, key=lambda a: (a.board, a.v, a.u)):
                group = family(c.code)
                note = {
                    "S": "方坯对角锯，留标记半片，两直角边各10",
                    "F": "试件，先量耳高和插头",
                    "M": "试件，先量耳高和板厚",
                    "92": "试配实物",
                    "93": "试配实物",
                    "P0": "用满板宽，不预钻",
                    "D": "用满板长",
                }.get(group, "")
                writer.writerow(
                    [
                        plan,
                        gaps[plan],
                        c.board,
                        1 if plan == "A" else (3 if c.board <= 6 else 4),
                        c.code,
                        names[group],
                        c.u,
                        c.v,
                        *c.wh,
                        3,
                        "是" if c.turn else "否",
                        *sizes[c.code],
                        note,
                    ]
                )


if __name__ == "__main__":
    validate()
    write_table()
