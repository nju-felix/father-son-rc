# DD–01 / 纸燕 660

蛋蛋的纸飞机启发的单发电动飞翼概念。先打开 DD01-design.pdf 和 DD01-3D.html。纸样 DD01-paper.pdf 用 A4 横向打印，不能直接切泡沫。DD01-balance.xlsx 用于核对电动版质量。主翼取手捏的窄端向前，按整张板和设备重新定比例，尺寸由本方案设定。未通过实机测试。

源码位于 src。进入该目录，安装 Python 3.11+ 的 shapely 2、numpy、PyMuPDF、fonttools、xlsxwriter。运行 python3 model.py 检查零件与板边、生成几何参数，python3 flat.py 查看四组平面涡格计算，python3 ledger.py 重建称重表。气动计算以无扭转薄平板、小迎角、直尾涡为前提，未模拟舱体、翼尖和推进。结果不能给出稳定飞行的重心区间。

使用 Node.js 安装 three@0.180.0 与 esbuild@0.25.12，再运行 node build.mjs，离线文件输出到 src/out。手册使用预生成插图。用 python3 book.py 重新生成，需要系统 Noto Sans CJK 字体，路径见 printutils.py。如更新模型，可用 Playwright 和 Chromium 运行 qa.py 更新截图。数字为 mm、g。原设计数据与实测质量来源为父子航模项目的 2026-12-27 复称记录。未修改苏-27 项目。
