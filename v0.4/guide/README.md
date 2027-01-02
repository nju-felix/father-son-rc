# DD01 纸燕 840 · 10 步交互 3D 装机教学（极简实战版）

**[实机双层防火墙 · 3D 分层复核](https://nju-felix.github.io/father-son-rc/guide/repair/)**　[实装清单](repair/DD01-557.csv) · [重心定位与换算](https://nju-felix.github.io/father-son-rc/guide/cg/)。两层粘合共 6 mm，十字架螺栓贯穿两层。未装报警器实称 557 g，加入 8.6 g 报警器后估计 565.6 g。机主反馈修后纵向平衡点约在 X187，待按最终配置复测。

**[备选机头 N86 · 手机分解与拆换](https://nju-felix.github.io/father-son-rc/guide/nose/)**　[选购与试装说明](nose/README.md) · [A4 六片纸样与手册](nose/DD01-N86-A4.pdf) · [整机 GLB](nose/DD01-N86.glb?raw=true)。替换第 5 步的破损 P0，保留原翼和碳杆。仅地面试配，实测原架、端面和重心前不钻内孔或试飞。

**[第 10 步 · 重心测量与电池调整](https://nju-felix.github.io/father-son-rc/guide/cg/)**　[直接看翼底托点](https://nju-felix.github.io/father-son-rc/guide/#step-10/cg) · [3 页 A4 图解与定位纸尺](cg/DD01-CG187-A4.pdf)。从主翼窄端中点向后量 187 mm。X187 是地面初调参考，机主反馈平衡点在这条线附近。

**[第 9 步 · 中文 FS-i6X 调舵教程](https://nju-felix.github.io/father-son-rc/guide/servo-cn/)**　[四向演示与舵向判断](https://nju-felix.github.io/father-son-rc/guide/servo-cn/#p6) · [按键练习](https://nju-felix.github.io/father-son-rc/guide/servo-cn/#p8) · [14 页 A4 图解和记录表](servo-cn/DD01-FSi6X-CN.pdf)。适用两只侧卧 MG90S，先拆桨、隔离电机。已调好升降的实机先保留原设置。

**[M143 中舱电池试装 · 交互 3D](https://nju-felix.github.io/father-son-rc/guide/mid/)**　[四页 A4 定位、下料与穿带](mid/DD01-M143-A4.pdf) · [选装说明和复核](mid/README.md)。试摆电池中心 X143，桥板双带，不开电池绑带孔。与原版 X129 穿壁带二选一，暂不放飞。

- **[第 2 步 · 木片图纸](https://nju-felix.github.io/father-son-rc/guide/#step-2)**　[整数切割图](DD01-wood-integer-layout.png) · [打磨图](DD01-wood-integer-sanding.png) · [A4 两页 PDF](DD01-wood-integer-A4.pdf)。点图放大，拖动看细节，关闭回到原来的 3D 视角。用 PDF 第 1 页按 100% 实际大小打印，核对 50 mm 标尺。第 2 页是放大说明。侧片 PL、PR 在第 8 刀单独取高 20 mm。图上整数是毛坯尺寸，试配后按模型复核 P、Q、J 的修边。
- **手机直接打开（在线交互 3D 教学）**：https://nju-felix.github.io/father-son-rc/guide/
- **方式 A 舵机安装 3D 教学视频（iPhone 竖屏 MP4）**：https://nju-felix.github.io/father-son-rc/guide/DD01-servo-method-a.mp4 （[仓库源文件](DD01-servo-method-a.mp4?raw=true)，720×1280 H.264 Main L3.1 `yuv420p` + `faststart`，iPhone Safari / 微信 / 相册原生播放）
- **3D 实体模型直接下载**：[DD01-Final.glb](DD01-Final.glb?raw=true)（119 KB，含 70 个实体部件，已同步方式 A 侧卧平贴舵机，支持手机/电脑任意 GLB 查看器与 Blender 打开）
- **离线网页**：[index.html](index.html?raw=true) 内置 Three.js 与 3D 模型。离线查看木片图纸时，把上方的两张 PNG 和 PDF 按原名保存在网页同一目录。

## 看粘贴位置

[防火墙 P0 双胶分区](https://nju-felix.github.io/father-son-rc/guide/#step-5/bond/P0) · [左后盖 QL 三处跨接](https://nju-felix.github.io/father-son-rc/guide/#step-3/bond/QL) · [舱壁底边留口](https://nju-felix.github.io/father-son-rc/guide/#step-7/bond/SL) · [舵机包纸底面](https://nju-felix.github.io/father-son-rc/guide/#step-9/bond/servoL) · [全部接头与工法](contacts.md)

第 1 步只在边料试胶。第 2 步免胶，先干拼核孔位。第 3–10 步进入时直接看局部。用左右箭头或下拉框换接头，点「合拢 / 分解」核对两件，点「翻面」看背面，点「定位」找整机位置。「回本步」恢复逐步装机，点「粘贴」再次打开。「全部粘贴」可按编号、名称或材料查找。地址栏可复制当前接头的链接。

橙色为泡沫胶，紫色为环氧 AB 胶，青色为纤维胶带。可揭带、美纹纸、魔术贴和免胶紧固另列。颜色透过遮挡显示，分解间距仅为方便观察。网页包含交互标注，单独下载的 GLB 保留实体。粘接前断电拆桨，按胶瓶说明试片并等完全固化。

## 原版 X129 用料与安装

1. **零重裁泡沫**：100% 沿用已裁好的 17 件 F1 PP 魔术板轮廓。
2. **仅切 11 块核心承力 3 mm 椴木件**（3 张 `100×50` 木片搞定，彻底砍掉磁铁托台、电池木托、滑靴木条、双耳舵机木座与报警器架）：`P0`、`PL/PR`、`UL/UR`、`VL/VR`、`JL/JR`、`QL/QR`。
3. **电池绑带不绕滑靴底、主翼不开孔**：仓底贴背胶魔术贴 ＋ 2 道普通 200 mm 魔术绑带从左右舱壁 `SL`/`SR` 底边 `X120`、`X166` 扁口锚固（口上方外侧贴 20 mm 纤维胶带防撕裂），不磨地、不勒弯腹脊，仓内净高多出 3 mm 给 XT60。
4. **方式 A 舵机侧卧平贴（零木座、零开孔、可无损拆换）**：`MG90S` 宽面朝下侧卧于 `X359`（输出轴朝翼尖、竖直单臂对准 `|Y|223.5` 舵角连杆），先缠 1 圈美纹纸胶带作保护隔离层，泡沫胶直贴裸翼，固化后顺前后方向（沿 X 轴、避开转轴）跨压 `55×20 mm` 纤维胶带。
5. **1 分钟极简胶带翻盖**：左侧整条 `275×20 mm` 纤维胶带当柔性铰链，右侧透明胶带打底 ＋ 2 条带折耳可揭胶带封口；斜后盖 `C` 用 2 条可揭胶带固定不胶死。
6. **10 步渐进式 3D 联动教学**：点到哪一步，3D 模型自动逐步拼装、高亮本步新装部件、镜头自动推近最佳观察角，支持一键「分解」「透视」「开盖」「重心（修后未装报警器实称 557 g，参考线 X187）」「全机」与进度自动勾选保存。

## 本地复现

```sh
OPENBLAS_NUM_THREADS=1 python3 v0.4/guide/src/build_model.py
node v0.4/guide/src/bundle.mjs
python3 v0.4/joints/check_views.py
python3 v0.4/guide/src/render_servo_video.py
```
