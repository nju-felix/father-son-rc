"""One inventory row per finished part. Dimensions in mm, u/v from upper left of stock."""

import csv

from shapely.geometry import box

from make import BOARDS, DATA, LENGTH, OUT

notes = {
    "A": "机头在上。先转印正反定位，两个舵口各 311 × 20",
    "E": "铰边在上，底面退 5 倒角 45°。左右端隙各 1",
    "T": "前边在 X484，后端至 X525",
    "F": "前端在左，最长边朝下贴翼，外端后伸 20",
    "S": "左端朝前，长边贴翼顶。内宽 48，斜坡起于 X275",
    "G": "长边贴翼底，贴住 B0 侧面，X10–195",
    "K": "左端朝前。长边贴中线 X374–525，尖顶 X488",
    "H": "先开 6 个 4 × 32 窗，四窗端朝前，可拆装",
    "C": "58 横跨舱壁，另一边沿坡，净长约 56.73",
    "B0": "平底 200 接 B1，长边贴中线 X0–314",
    "B1": "X6–206，夹在 B0 和木滑靴间",
    "D0": "前半段 X6–106，居中贴 B1 底面",
    "D1": "后半段 X106–206，居中贴 B1 底面",
    "W0": "前托板 X70–145，先核绑带锚固",
    "W1": "后托板 X145–220，先核绑带锚固",
    "P0": "轴心居中距顶 22，按电机支架核孔，不预钻",
    "P": "前侧片竖装 X0–60，距中线 21–24",
    "U": "翼下承座 X0–45，距中线 9–25",
    "V": "U 和斜杆下盖片 X0–60，距中线 10–37",
    "J": "垫块 X313–324.5，距中线 292–322",
    "Q": "后盖片 X305–331，距中线 292–322",
}


def write():
    with (OUT / "DD01-v04-cuts.csv").open("w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(
            "原料,零件号,模型名称,数量,左上u_mm,左上v_mm,外框横向或杆中心长_mm,外框纵向_mm,图纸页或拼格,工序提示,实测净重_g,完成".split(
                ","
            )
        )
        for i, sh in enumerate(BOARDS):
            stock = f"PP 板 {i + 1}" if i < 2 else f"椴木 {i - 1}"
            for id_, p in sh.items():
                x, y, u, v = p.bounds
                tile = (
                    " ".join(
                        "AB"[i] + str(j + 1)
                        for j in range(10)
                        for r, c in [divmod(j, 5)]
                        if p.intersection(box(c * 180, r * 250, c * 180 + 180, r * 250 + 250)).area > 0
                    )
                    if i < 2
                    else "第25页"
                )
                wr.writerow(
                    [
                        stock,
                        id_,
                        DATA["parts"][id_]["name"],
                        1,
                        x,
                        y,
                        round(u - x, 3),
                        round(v - y, 3),
                        tile,
                        notes[id_ if id_ in notes else id_[0]],
                        "",
                        "",
                    ]
                )
        for i, k in enumerate(["RT", "RB", "YL", "YR"]):
            note = "两端平切，X326 上下对正" if i < 2 else "先留约 401 毛坯，两端平行斜切，按 U 与 J 实配"
            wr.writerow(
                [
                    "碳杆 " + str(min(i + 1, 3)),
                    k,
                    DATA["parts"][k]["name"],
                    1,
                    "",
                    "",
                    652 if i < 2 else round(LENGTH, 3),
                    "",
                    "第26–27页",
                    note,
                    "",
                    "",
                ]
            )


if __name__ == "__main__":
    write()
