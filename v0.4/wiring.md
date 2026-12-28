# DD01 纸燕 840 · v0.4 R4　舵机、电调与钢丝拉杆

**[R6 低电量报警器 · 可旋转试装图](https://nju-felix.github.io/father-son-rc/#alarm)**　[做托架](https://nju-felix.github.io/father-son-rc/#alarm-tray) · [固定在左壁](https://nju-felix.github.io/father-son-rc/#alarm-wall) · [平衡线](https://nju-felix.github.io/father-son-rc/#alarm-lead) · [辨认插头](https://nju-felix.github.io/father-son-rc/#alarm-plug) · [电池最后、合盖看净空](https://nju-felix.github.io/father-son-rc/#alarm-gap-aft-159-join-0-33)

选装时按[左壁托架试装顺序](README.md#alarm-r6)操作，先核实接收机插拔空间。平衡线留舱内，在 X130、176 的可解线夹之间留松弯。调电池前断开主头和平衡头、打开线夹，再松绑带。

[看三孔和三针怎样插](https://nju-felix.github.io/father-son-rc/#plug-extension) · [找 CH1、CH2、CH3](https://nju-felix.github.io/father-son-rc/#plug-rx) · [辨认两种分叉线](https://nju-felix.github.io/father-son-rc/#plug-spare) · [装钢丝拉杆](https://nju-felix.github.io/father-son-rc/#plug-link) · [回第 9 章](https://nju-felix.github.io/father-son-rc/#steps-9)

**[舵机回中和混控图解](https://nju-felix.github.io/father-son-rc/DD01-v04-bench.html#pilot)** · [点选翼顶和翼底木件](https://nju-felix.github.io/father-son-rc/DD01-v04-bench.html#map) · [A4 图解 11 页](bench/DD01-v04-bench.pdf) · [舵机木座量法](https://nju-felix.github.io/father-son-rc/DD01-v04-bench.html#seat)

**先取下电池、拆桨。** 在桌面放好两只 MG90S、iA6B 和一只好盈天行者 30A V2。站在机尾看机头，给两侧原线的两端贴上「右 1」「左 2」，给电调三芯线贴「油门 3」。本页用这套分配演示，实接前核对发射机模型记忆、接收机丝印和设备说明书。图中壳体、颜色和触点是教学示意。

## 1　从买过的线里挑出直线

| [采购记录](https://github.com/nju-felix/father-son-rc/blob/main/planning/Su-27-Twin-90cm-purchases.md#L20-L40) | 怎么认 | 这架飞机怎么用 |
|---|---|---|
| 30 cm 舵机直延长线 × 4 | 棕红橙三芯并排，只有两端，一端三孔，另一端护壳里有三针 | 两边各量，原线够长就直插。短的那侧试用一根。先核对三芯直通、规格、线序和载流能力 |
| 舵机 Y 线 × 3 | 棕红橙绞线，一分二 | 收起。两只升降副翼要独立控制，Y 线只能把同一信号分给两个舵机 |
| 10 cm XT60 并联线 × 1 | 粗红黑线，2 母 1 公，黄色双极头 | 收起。本机一块 3S、一只电调，不并联电池 |
| 舵角拉杆快调套装 | 30 cm 钢丝、舵角、快调器 | 这是带动舵面的机械件。先核实两边所需件数、端头和防脱件 |

订单中的 30 芯、60 芯是商品规格。接线认三个触点。两种舵机线都不防反插。B6 充电器随附线材还未逐一核实，收在充电用品里。

## 2　怎样接长和穿过侧壁

| [三孔对三针](https://nju-felix.github.io/father-son-rc/#plug-extension) | [到接收机](https://nju-felix.github.io/father-son-rc/#plug-rx) |
|---|---|
| ![舵机原线对插直延长线](views/connect-extension.png) | ![单列三针接法](views/connect-rx.png) |

1. **不延长**时，让舵机原线三孔头从同侧翼面穿入舱内，直接插相应通道。**要延长**时，舵机三孔接直延长线的三针，延长线另一端的三孔接接收机。网页可点「看三孔端面」「看插针正面」，拖动滑块看分合。
2. 看信号 S、电源 + 和负极 −。两边线序确认相同且都是棕红橙时，橙对橙、红对红、棕对棕。若线色不同按功能逐根对照。拿不准就停，断开所有电源、两端拔下后才可用通断档核对延长线是否一一对应。
3. 捏两端塑壳，平直插到底，检查没有漏针、歪针或退出的端子。试用合适的防脱扣或短带跨缝绕住两壳，轻拉壳检查。不给插头灌胶。拆时解开防脱件再握壳拔开。
4. 要送进接收机的三孔头从外往里穿。X280 为过壁试位，距壁底后端向前 32 mm、向上 14.5 mm。用废板试穿，过孔加护边，孔两侧留松弯。接缝不藏在孔中。不要在主翼、碳杆或舱盖上切槽。

| 舵机至接收机 | 原线直达的折线 | 舵机到可选接头 | 接头到接收机 | 过壁与通道 |
|---|---:|---:|---:|---|
| [左翼试位](https://nju-felix.github.io/father-son-rc/#leadL-6) | 315 mm | 105 mm | 210 mm | [SL](https://nju-felix.github.io/father-son-rc/#leadL-0) → [CH2](https://nju-felix.github.io/father-son-rc/#plug-rx2) |
| [右翼试位](https://nju-felix.github.io/father-son-rc/#leadR-6) | 306 mm | 105 mm | 201 mm | [SR](https://nju-felix.github.io/father-son-rc/#leadR-0) → [CH1](https://nju-felix.github.io/father-son-rc/#plug-rx1) |

R7 取消 X334 旧带，改从木座前方转弯穿两脚净口。只在 X288、300、313 试贴。详见[图 08](https://nju-felix.github.io/father-son-rc/DD01-v04-fit.pdf#page=8)。以上按模型路径取整，未计插拔、护套、弯曲及检修余量。用细绳从机壳出线处沿实路量到插头尾端。接头可先放在固定点 2、3 之间，X306.5，距中线 131 mm。图中约 24 × 9 × 4 mm 的黑壳为假设，青带跨缝。若原线够不到该点，沿线找平整、可检修的位置。余线折成宽松 S 形，分段限位，避开摆臂、碳杆、活动盖和天线。不得拉紧或让接头承担线束拉力。

[看翼面接头图](views/extension-location.png) · [各处固定坐标、跨杆护套及进舱方法](assembly.md) · [看所有线路](https://nju-felix.github.io/father-son-rc/#wires)

## 3　把三组插头插到接收机

**先对通道号，再对三针极性。** 模型接收机贴纸朝上，插口朝机头。看插孔时人站在机头一侧，左右舵机的名称仍按机尾视角。下方每个 PWM 通道是同一竖列三针。图示自上而下为 S、+、−，以实物印记为准。不要横插、错开一针或把插头翻过来调舵向。

| 本机试接 | 信号 S | 电源正 + | 负极 − | 走线 |
|---|---|---|---|---|
| CH1 右 MG90S | 橙 | 红 | 棕 | [右舵机线](https://nju-felix.github.io/father-son-rc/#leadR)，PPM/CH1 设为 PWM |
| CH2 左 MG90S | 橙 | 红 | 棕 | [左舵机线](https://nju-felix.github.io/father-son-rc/#leadL)，先抬高再转弯避开电调线 |
| CH3 电调三芯油门线 | 白 | 红，BEC 供电 | 黑 | [左舱壁](https://nju-felix.github.io/father-son-rc/#control)，X94、192 限位，约 194 mm |

- 颜色为常见示例。按实物核实电调版本和 5 V BEC，确认能承受接收机与两舵机同时动作的负载。红黑线通过 CH3 给接收机及两舵机供电，信号线把油门指令送回电调。若线短，先复核线径、插接电流和压降。勿叠加第二个供电源。若有独立编程线，单独收好。
- 对频后 CH4–6、B/VCC、上方 i-BUS SERVO 和 SENS 都留空。**严禁把 3S 电池直接连接收机。** 核实主头和极性匹配后，电池主头只接[电调 XT60](https://nju-felix.github.io/father-son-rc/#power-0)。平衡头仅接匹配的 3S 报警器，闲置时单独绝缘收好。电机三相接头只与电调三相输出配对，逐个核对尺寸、绝缘和应力释放。只调舵机时保持三相分离。

## 4　舵机回中后再接拉杆

| [分叉线留作备用](https://nju-felix.github.io/father-son-rc/#plug-spare) | [钢丝快调示例](https://nju-felix.github.io/father-son-rc/#plug-link) |
|---|---|
| ![Y 线和 XT60 并联线](views/connect-spare.png) | ![摆臂、快调器、钢丝及舵角](views/connect-link.png) |

1. 成人操作。拆桨，电机三相断开并分别绝缘，可靠固定机体。先开发射机，油门最低并锁定。用独立固定翼模型，确认输出通道和 PWM，开 Elevon 飞翼混控，先在通道显示页核对。确认接线与供电后再接电池，让两只舵机空载回中。先拔电池再装摆臂。
2. 摆臂尽量与拉杆成直角，锁好轴心螺钉。左右各连本侧舵面，舵角用背板紧固。按实际套件安装。图示为快调器装在摆臂上，底部防脱且可转动。钢丝 Z 弯穿舵角孔，直端穿快调器。置舵面于设计中立，调长短、锁顶丝并轻拉。X357 到 X475 相差 118 mm，仅为水平投影，试配再裁。
3. 仍然拆桨、隔离电机。重新上电，从机尾看，后拉升降杆两舵同上，前推同下。打右滚右上左下，打左滚左上右下。四角都要顺畅、回中一致，不能顶死、持续嗡鸣、抖动或掉电重启。方向不对就停查通道、混控与反向设置。断电改插后重测全部动作。
4. 先拔电池再关遥控。合盖检查，实称线束及防脱件，替换质量表对应预算，复测装机重心。完成[地面检查](https://nju-felix.github.io/father-son-rc/#steps-11)再评估后续测试。模型通过几何检查不能证明实机电气和飞行安全。

## 查证与实测记录

[FS-i6X 手册的 Elevon 与接收机设置](https://www.flysky-eu.com/en/transmitter/fs-i6x/manual) · [富斯 iA6B 规格](https://www.flysky-cn.com/ia6b-canshu) · [好盈天行者 V2 说明书](https://www.hobbywing.com/en/uploads/file/20250930/64b726be7a56c9f415385f77683cdc46.pdf) · [接口示例](https://docs.trickfirerobotics.com/corvus/remote-control) · [舵机线色参考](https://www.pololu.com/product/3425/faqs)

| 实测项 | 原线可用长度 | 路径含松弯 | 所用延长线及增重 | 插头线序、通道和动作结果 |
|---|---|---|---|---|
| 左舵机 | 待量 | 待量 | 待定 | 待验 |
| 右舵机 | 待量 | 待量 | 待定 | 待验 |
| 电调三芯线 | 待量 | 待量 | 待定 | 待验 |
