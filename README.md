# 父子造飞机计划 · Project D

一起设计和制作一架可维修的电动遥控固定翼飞机。首架实做采用 Su-27 Twin，FS-01 保留为早期布局研究。

**进度**　90 cm 双发尾推 Su-27 已完成分板排样和 3D 试排，待实物验证。12 月 23 日的 5 笔订单共 21 行商品，含运费 1,300.57 元，其中已付 1,174.57 元、待付 126.00 元。仅统计本批截图，未验收。

[实购明细与核查项](planning/Su-27-Twin-90cm-purchases.md) ｜ [Excel 采购账本](planning/Su-27-Twin-90cm-purchases.xlsx)

## 机械龙 05 · 双发 3D 试装台

[下载离线交互模型](design/Su-27-Twin/Su27-PP5-3D.html?raw=true) ｜ [12 视角 PDF 图册](design/Su-27-Twin/Su27-PP5-atlas.pdf) ｜ [GLB 模型](design/Su-27-Twin/Su27-PP5.glb?raw=true) ｜ [使用说明和模型假设](design/Su-27-Twin/studio/README.md)

[![整机、分解和双尾推预览](design/Su-27-Twin/Su27-PP5-views.jpg)](design/Su-27-Twin/Su27-PP5-atlas.pdf)

下载 HTML 后使用支持 WebGL 2 的浏览器打开。先点「分解」看三张板怎么合拢，再看「电池舱」和「尾推」。设备尺寸和孔位需按实物复核。尾锥与桨盘尚未验证净空。

**可选机头试样**　[原版与圆润版 3D 对照](design/Su-27-Twin/Su27-PP5-nose.html?raw=true) ｜ [采购入口与 1:1 鼻套外形](design/Su-27-Twin/Su27-PP5-nose-guide.pdf) ｜ [材料与试装说明](design/Su-27-Twin/studio/round/README.md)。保留原纸样，试装鼻套后全长约 1200 mm。

**当前图纸 PP5 R2**　900 × 500 × 5 mm 魔术板用三留一。A、B 各切一侧翼身和垂尾，C 切机头与附件。先打印第 1 页复量 100 mm 方框，再切试片。接头承载和尾锥与桨盘的间隙仍需实测。

[排版、尺寸与拼接说明](design/Su-27-Twin/README.md) ｜ [家用 A4 1:1 纸样 · 24 页](design/Su-27-Twin/Su27-PP5-A4.pdf) ｜ [图文店整板 1:1 纸样 · 3 页](design/Su-27-Twin/Su27-PP5-900x500.pdf)

[本周末试装清单](docs/next.md) ｜ [旧版富斯差速接线参考](design/Su-27-Twin/su27-twin-90cm-3d.html) ｜ [双发已购清单与混控指南](planning/Su-27-Twin-90cm-shopping.md) ｜ [历次 Agent 沟通纪要](docs/conversations.md) ｜ [试验记录](docs/log.md)

## 《我和儿子造飞机》第一集

从一起做手抛机，到为双发苏-27 下单备料，父子俩遇到了一道几何题：机身长 116 厘米，一张 90 × 50 厘米的板子，斜着放能装下吗？

[![《我和儿子造飞机》第一集封面，点击打开视频](docs/videos/Project-D.jpg)](docs/videos/Project-D.mp4)

[下载视频（MP4，约 44 MB）](docs/videos/Project-D.mp4?raw=true) ｜ [高清封面](docs/videos/Project-D.jpg) ｜ [中文字幕（SRT）](docs/videos/Project-D.zh.srt?raw=true)

全片 1 分 36 秒，1080p，普通话旁白，画面已含中文字幕。影片根据 2026 年 12 月 23 日备料时的项目记录改编，使用 AI 情景插画和三维模型演示。

**图纸已更新**　片中的 14 页纸样是早期版本。片尾提出的分板问题已有[排样方案](design/Su-27-Twin/README.md)，在家打印请用 [PP5 R2 的 24 页 A4 纸样](design/Su-27-Twin/Su27-PP5-A4.pdf)。

## 机械龙候选涂装

![机械龙候选涂装概念图](docs/dragon.png)

*机械龙是 AI 生成的外观概念图。机身上的 05 是涂装方案编号。当前设计尚未经过实物试飞。*

## 早期 FS-01 资料（不作为双发机采购依据）

1. 在 [南京版 24 周计划](planning/FS-D-Nanjing.xlsx) 的总览填写第一个周六，在“南京询问单”记录场地、教练和适龄要求。
2. 打印 [涂装设计纸](planning/FS-D-paint.pdf)，画出从上方和下方都容易辨认的机翼图案。
3. 查看 [FS-01 总体布局](design/FS-01/FS-01.pdf)，用 [样件采购表](planning/FS-NJ-shopping.xlsx) 比较含运费的整包价格。预算是估算，需核实实际报价。
4. 先制作 300 mm 静态机身样件，测量质量和粘接效果，把过程写进 [试验记录](docs/log.md)。

## 重新生成早期 FS-01 布局图

用 Python 3 在仓库根目录运行以下命令，仅依赖标准库。

```sh
cd design/FS-01
python3 layout.py
```

在 [layout.py](design/FS-01/layout.py) 顶部修改参数，运行后覆盖同目录的 [SVG](design/FS-01/FS-01.svg)。PDF 和 Excel 需另行同步。当前翼展 1200 mm，机身长 930 mm，假设起飞重量 920 g。机身外形是示意，重心只作试算。布局图不可直接用作施工图。

## 试验边界

- 成人负责刀具、焊接、锂电池及动力测试。遥控联调时拆下螺旋桨，孩子先用模拟器。
- 制造前复核翼型、安装角、静稳定裕度、翼梁与接头承载、动力和舵机供电。
- 更换机翼后重新验证配平、结构和操控。确认适用规则及营地空域后，由有经验的固定翼试飞员首飞。

## 版本与归档

- [南京版计划](planning/FS-D-Nanjing.xlsx)是当前基准。旧版 [24 周计划和初期估算](archive/planning/)仅用于追溯，儿童参与安排以南京版为准。
- [早期手抛机资料](archive/FS-00/)包含纸样、垫块 STL 和 OpenSCAD 源码。
- [可编辑涂装图](planning/FS-D-paint.svg)可用 Inkscape 打开。
