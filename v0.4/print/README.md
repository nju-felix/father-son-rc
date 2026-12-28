# DD01 纸燕 840 · v0.4 制作图纸 F1

## R7 · 先选需要打印的几页

- **切椴木**　[木板切割图 · 两页 A4](DD01-R7-wood-A4.pdf) · [六张原板](DD01-R7-wood-1.png) · [木座和报警器试件](DD01-R7-wood-2.png) · [3D 核料](https://nju-felix.github.io/father-son-rc/#build-2-1)。[核对用料和锯缝](#wood-r7)。

- **看碳杆接头和防火墙**　[R7 高清图与两页 A4 打印版](../closeups/README.md) · [手机放大看](https://nju-felix.github.io/father-son-rc/closeups/)。图示用于理解胶面，不按图量孔。P0 下沿比 UL、UR 底面低 0.5 mm。

- **只切碳杆**　[下载 3 页专用图](DD01-v04-rods.pdf)。第 1 页的条形图只说明分料。第 2、3 页保留 F1 的 26、27 页原图与原页码。A4 单面、实际大小 100%、自动横竖，先用钢尺量 50 mm 校尺。横杆 M1–M3 在 220、440 处重合，斜杆 Y1–Y2 在 200 处重合。十字是拼纸标记，整杆不可分段。复量 652 和 390.49。两根斜杆各取 401 毛坯，按实物修端。[图解和分料表](../README.md#一米碳杆怎么分)
- **查某件怎么装**　[安装图册 21 页](DD01-v04-fit.pdf)。第 1 页校准，第 2–8 页依次是机头、翼底、舱壁、操纵机构、舱盖、托板和接线。只量注明 1:1 的局部。第 9–20 页包含 94 个编号，点编号看三维位置，点步骤跟做。第 21 页是碳杆分料说明。
- **已经裁好主翼**　首选下方 P1。轮廓不变。旧图的 X334、距中线 212 取消贴带。两侧线束在 X326、距中线 200 越过上横杆，前座中间留 6 宽的试穿口，先试过线。不要切碳杆开槽。
- **工作台边做边查**　[12 页清单](../DD01-v04-steps.pdf)和[网页进度](https://nju-felix.github.io/father-son-rc/#build)按同一套 55 步编号。R7 是 F1 手册的装配补充。后续增加的舵机木座和报警器托架先量配件，再用余料做试件。

在 v0.4/src 运行 `node build.mjs` 和 `python3 steps_pdf.py` 后，到 print/src 运行 `python3 paint.py`、`python3 fit_book.py`、`python3 check_paint.py`，再运行 `python3 ../../src/check_fit.py`。保留 F1 第 26、27 页供程序提取、比对。

<a id="wood-r7"></a>

### R7 木板切割图

[在线 PDF](https://nju-felix.github.io/father-son-rc/DD01-R7-wood-A4.pdf) 按 A4 横向、单面、实际大小 100% 打印，关闭适应页面，先量右下角 50 mm 标尺。PNG 只供查阅。所有尺寸单位为 mm，椴木层板名义厚 3，实厚待量。

1. [六张原板](https://nju-felix.github.io/father-son-rc/DD01-R7-wood-1.png)　绿色 15 片完全沿用 F1 第 25 页，橙色 8 片为两套磁铁托台。先用边料量锯缝，沿黑线废料侧锯。最小件距 2，锯缝不足时改用余料。切完 1–3 号板的 7 片主体，保留余料。第 2.3 步在 1 号板切四个三角撑，在 2、3 号板各取一块背板，在 5、6 号板各取一块台板。四个小方格各留橙色半片。
2. [舵机座与报警器托架](https://nju-felix.github.io/father-son-rc/DD01-R7-wood-2.png)　另取余料。每侧舵机座示例 13 片，先量实际舵机、耳孔、耳下高、板厚和插头。左下端面图放大 3 倍，不能当切割轮廓。选装报警器时先核实板宽、插针和线弯，再做托板、背板。51 片是含这些示例的合计，未含试锯、试胶、备件和可能需要的舵角背板。

在 v0.4/print/src 运行 `python3 wood.py`，读取 F1 下料表并输出 PDF 和两张单页图，使用 Noto Sans CJK SC。运行 `python3 ../../src/check_fit.py` 核对纸张、净尺寸、单页图和各章链接。

### 如何更新两页安装特写

在 v0.4/print/src 运行 `python3 closeups.py`。依赖本目录 requirements.txt、Noto Sans CJK SC 和 Poppler 的 pdftoppm。程序读取 R7 GLB 的装配坐标，核对斜杆轴距、胶面和下沿高差。closeup-views 中的 9 幅无字三维图源自 [3441173 的 PDF](https://github.com/nju-felix/father-son-rc/tree/3441173/DD01/v0.4/closeups)，按原页顺序提取。文字、二维码和剖面由程序排版，两张 300 dpi PNG 从同一 PDF 导出。运行 `python3 ../../src/check_fit.py` 复查链接与打印尺寸。

<a id="paint-p1"></a>

## P1 · 在裁好的板上画图和定位

[打印 A4 单面版 · 32 页](https://nju-felix.github.io/father-son-rc/DD01-v04-paint-A4.pdf)　[查看翼顶和翼底整幅图](https://nju-felix.github.io/father-son-rc/DD01-v04-paint-map.pdf)　[旋转对照 3D](https://nju-felix.github.io/father-son-rc/#livery)　[看安装位置](https://nju-felix.github.io/father-son-rc/#place)

P1 以 F1 已裁好的板件为底。只剪纸，不再裁板。P1 的 T、B 两组分别表示翼顶、翼底，和 F1 的两张原料排样不能混拼。仓库也保留了 [A4 文件](DD01-v04-paint-A4.pdf)和[两页 870 × 530 mm 总图](DD01-v04-paint-map.pdf)。

| A4 页码 | 纸样与用法 |
|---|---|
| [1](https://nju-felix.github.io/father-son-rc/DD01-v04-paint-A4.pdf#page=1) | 先印一页。A4，单面、自动横竖、实际大小 100%，关闭适配、缩小和无边距放大。量黑框中心距，横竖都在 99.5–100.5 mm 内再继续。换方向复量 50 mm 标尺。 |
| 2–3 | 看正反面、色块、色号、图案中心和外框。第 2 页是缩略图，勿在这一页量尺寸。 |
| 4–6 | 翼顶粘接表、[电池托板 1:1](https://nju-felix.github.io/father-son-rc/DD01-v04-paint-A4.pdf#page=5)、翼底接头、舵机木座试摆与走线坐标。 |
| 7–16 | T01–T05 由左到右，T06–T10 依次在下面。机头向上。T03 有电调、托板和舱壁，T08 有接收机后段、横杆和 K。 |
| 17–26 | B01–B05 在上，B06–B10 在下。绕机身中线翻到翼底，机头仍向上，画面左边是飞机右侧。不再镜像打印。 |
| 27–31 | H 舱盖，SL、SR 直段和斜尾，K 两面，FL、FR 内外面。第 29 页两块斜尾的绿线各对准第 28 页红线 X275，保留 6 mm 搭边。 |
| [32](https://nju-felix.github.io/father-son-rc/DD01-v04-paint-A4.pdf#page=32) | 两种大小的机徽和六幅卡通原尺寸单页。跨页处可直接用单页重复描，纸框和小虚线不转印。 |

1. **先拼纸。** 在纸背写好页号。沿左、上红线剪，保留绿虚线外的 6 mm 重复图。新页红边压前页绿线，半菱形合拢，十字、轮廓和图案同时对齐，背面贴带。每格 174 × 265 mm。两组各拼五列两行。复量翼展 840、A 中线 484、含后缘 525 mm。任一误差超过 1 mm，先查打印比例与搭接。
2. **先定位、称净重。** 按 [1.4](https://nju-felix.github.io/father-son-rc/#build-1-4) 转印中线和接触边。X 从 A 的窄端中点向后，D 从中线向对应翼尖量。第 5、6 页的局部图机头向左。绿色标接触面，粉斜纹要遮，紫虚线标胶带试位，蓝虚线标中线或可拆件试位，棕点划线是盖片投影。按 [1.5](https://nju-felix.github.io/father-son-rc/#build-1-5) 称净件，记下上色前重量。
3. **先试摆托板。** W0、W1 各 75 × 38，木厚按 3 mm 试算。两片从 X70 铺到 X220，X145 对接，左右各 19。舱壁净宽 48，木板每侧余 5，距电调后端仅 4。绑带示意中心 X120、166。按 [4.2](https://nju-felix.github.io/father-son-rc/#build-4-2) 试两道带、假块和插头，先验证能锁紧、抽换、不垫高，再按 [7.3](https://nju-felix.github.io/father-son-rc/#build-7-3) 和 [7.4](https://nju-felix.github.io/father-son-rc/#build-7-4) 合板并贴翼。安装框不能直接当涂胶范围或钻孔样板。
4. **最后遮蔽和转印。** 空白保留 PP 本色。按实物扩大胶、带和过线留白。H 盖左边全长至少留 10，X60、230 处的合页上叶模型伸到距边 11.3，蓝线从 12 起。若实物更宽，让出蓝线。先在余料试笔和低粘胶带，再轻描彩色与卡通实线。干透揭带，复称两侧，检查接触面与舵缝。刀具、电装和小磁铁由成人操作。

### 如何复核 P1

在 `v0.4/print/src` 运行 `python3 paint.py` 和 `python3 check_paint.py`。依赖 PyMuPDF、Shapely、fontTools、NumPy 和 Noto Sans CJK。脚本从当前 GLB 读取 13 个贴图面和 94 件位置表，沿用 F1 板件基准。测试对比总图、分图、搭边和安装框。色差、打印尺寸、胶带粘性和配件间隙仍需实测。

## F1 · 原始下料与制作手册

**已裁完 PP 轮廓**　从[清点 17 件](https://nju-felix.github.io/father-son-rc/#steps-1-1)开始。[打印逐章清单](../DD01-v04-steps.pdf)与[在线目录](../steps.md)对应原手册页码。清单没有切割模板，不用重新裁板。

**第 9 页装舱前**　先看[侧翻盖、过线和 22 组固定说明](../assembly.md)及[交互模型](https://nju-felix.github.io/father-son-rc/#hatch)。板件轮廓不变。[R3 操作图第 2–4 页](../review/DD01-v04-workshop.pdf)列出两套磁铁托台的 8 件木料和电装试摆。托台用椴木余料试做，不在原 36 件中。SL、SR 和 P0 没有预切孔。斜后盖 C 固化前，先检查舵机插头能穿过侧壁并保留检修空间。

**从[原尺寸 A4 第 1 页](DD01-v04-A4.pdf)开始。** 单面、A4 竖向、实际大小 100%，关闭适配和无边距放大。量校准框的黑线中心距，横竖均为 99.5–100.5 mm 才继续。拼好再量主翼宽 840、长 484，建议各差不超过 1 mm。装好三块固定后缘后长 525，翼尖立板另后伸 20。

| 文件 | 用法 |
|---|---|
| [A4 拼接图纸 · 原尺寸版](DD01-v04-A4.pdf?raw=true) | 27 页。只拼第 5–24 页。每板 5 列 2 行，每格 180 × 250。 |
| [制作手册](DD01-v04-manual.pdf?raw=true) | 12 页。含下料顺序、接头层次、舱内定位、操纵面、地面检查和记录单。手册图示仅作说明。 |
| [逐件下料表](DD01-v04-cuts.csv) | 36 行可填写重量与状态。u、v 为各自原料左上角起算的横、纵坐标，异形件标外框尺寸。 |
| [900 × 500 整板图](DD01-v04-boards.pdf?raw=true) | 大幅输出用，2 页，仅含 PP 件。木件、杆件和接头见 A4 第 25–27 页。 |
| [A4 拼接图纸 · P97 备用版](DD01-v04-A4-P97.pdf?raw=true) | 只有原版关闭自动缩放后两轴仍把 100 印成 97，才在同一设备、同一设置下试印本版第 1 页。文件已预放大 100/97，打印仍选实际大小。不要二次放大或混拼。 |
| [v0.4 方案](../README.md) · [离线 3D](../DD01-v04-3D.html?raw=true) | 配合开舱、翼下、接头和分解视角检查安装。 |

## 在工作台上

1. 第 2 页看裁边，第 3–4 页看整图。剪刀边沿框剪掉，斜纹边留着垫到邻页下方。每缝两对半菱形合拢，图案边对边。先成行再合排。只用同一套 DD01 F1 纸样。
2. 第 5–14 页为 A1–A10，拼板 1 主翼。第 15–24 页为 B1–B10，拼板 2 的 16 件。两组分别拼到 900 × 500。页号旁有“拼页”字样。零件 B1 是滑靴托底，在拼页 B8 和 B9。
3. 第 25–27 页横放。6 片 100 × 50 椴木切出 15 件。3 根足 1 m 的 Ø3 实心杆计划取 4 件。RT、RB 各 652，YL、YR 各取约 401 毛坯，按中心距 390.49 和木座端面修配。厚 3 和杆长均待实测。
4. 先用边角料试胶和做接头。黑实线是净轮廓，虚线定位，舵面只削背面。先核实实际木厚、接头、绑带锚固、螺钉和桨隙。电机孔按实物支架定位。成人操作刀具、碳杆和电气。

本版仅供制作与地面试装。库存、打印机误差、胶接强度、整机重心和操控均需实物记录。不能拆掉动力件直接手抛，也不能手持带桨试车。

## 从 v0.4 模型重新生成

共同数据源为 [plan.json](../src/plan.json) 和 [模型视图](../views/)。轮廓和开窗直接取该数据，安装线及装配图按本版 [design.py](../src/design.py) 定义。后续设计改动时同步复核安装图及文字。Python 3.12，依赖为 PyMuPDF、fontTools、Shapely、NumPy、Playwright，另需 Chromium 和 Noto Sans CJK SC 的 Regular、Bold 字体集合。

在本目录运行

~~~sh
python3 -m pip install -r src/requirements.txt
python3 src/make.py
python3 src/manual.py
python3 src/cuts.py
python3 src/check.py
~~~

检查脚本从最终 PDF 回读校准框和逐页标尺，按 20 个剪裁窗口还原两张板的矢量轮廓，核对每版 52 对拼接标记、6 个窗、15 个木件和 5 条量规。P97 以双轴均缩至 97% 模拟。检查文件不等于完成实物试印或飞行验证。
