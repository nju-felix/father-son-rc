# DD01 纸燕 840 · v0.4 侧翻电池舱与装机补充

**[R6 低电量报警器 · 可旋转试装图](https://nju-felix.github.io/father-son-rc/#alarm)**　[做托架](https://nju-felix.github.io/father-son-rc/#alarm-tray) · [固定在左壁](https://nju-felix.github.io/father-son-rc/#alarm-wall) · [平衡线](https://nju-felix.github.io/father-son-rc/#alarm-lead) · [辨认插头](https://nju-felix.github.io/father-son-rc/#alarm-plug) · [电池最后、合盖看净空](https://nju-felix.github.io/father-son-rc/#alarm-gap-aft-159-join-0-33)

选装时按[左壁托架试装顺序](README.md#alarm-r6)操作，先核实接收机插拔空间。平衡线留舱内，在 X130、176 的可解线夹之间留松弯。调电池前断开主头和平衡头、打开线夹，再松绑带。

**[R4 接线图与实测表](wiring.md)**　[直延长线对插](https://nju-felix.github.io/father-son-rc/#plug-extension) · [接收机针脚](https://nju-felix.github.io/father-son-rc/#plug-rx) · [分叉线辨认](https://nju-felix.github.io/father-son-rc/#plug-spare) · [钢丝快调](https://nju-felix.github.io/father-son-rc/#plug-link)

**[粘贴特写](https://nju-felix.github.io/father-son-rc/#bond-T0)**　[67 项胶接、贴带与机械固定对照](bonding.md)。在粘贴特写里，橙色标泡沫胶，紫色标环氧 AB 胶，青色标纤维胶带，灰色标免胶固定。

[模拟开合](https://nju-felix.github.io/father-son-rc/#hatch) · [看五条线路](https://nju-felix.github.io/father-son-rc/#wires) · [查零件固定](https://nju-felix.github.io/father-son-rc/#mounts) · [F1 手册与切割图](print/README.md) · [小件称量记录](../docs/log.md#v04-hatch-mass)

**板子已裁好，先别粘死斜后盖 C。** 先断电、拆桨，摆好电调、接收机、舵机和等尺寸电池假块，再拿实际插头试穿余料。电池主插头从打开的 H 舱口插拔，主电源线和平衡头都留在舱内。舱盖上不加线孔，六个通风口保持通畅。

这是 F1 手册第 9 页的试装补充。保留已裁轮廓。电装及两套托台保留 R2 坐标，按 R3 用胶、R4 接线，使用更新的[54 项质量表](DD01-v04-mass.csv)。橙圈、虚线和线夹仅供试摆，未从板件扣孔。尺寸用 mm，X 从主翼窄端中心或 H 前端向后量，Y 从中线向右量（站在机尾面向机头），Z 从主翼中面向上量。翼面高度为 Z2.5。

## 一　先找出线位置

| [电调后移与主线](https://nju-felix.github.io/father-son-rc/#power) | [XT60 上提](https://nju-felix.github.io/father-son-rc/#power-0) | [接收机插头朝前](https://nju-felix.github.io/father-son-rc/#control-2) |
|---|---|---|
| ![主电源](views/power.png) | ![主插头](views/plug.png) | ![插头位置](views/receiver.png) |

电调 X8–66，距托板 W0 前沿 4。将接收机平放在 X246–294，插针朝机头，插头试占到 X231。后端距斜盖竖直约 5.9。先试插三组线，核对实物通道和极性，再试扣斜盖。

| 部位 | 在板上怎么找 | 怎么处理 |
|---|---|---|
| [电池 → 电调](https://nju-felix.github.io/father-son-rc/#power) | 电池初摆 X137。前端出线，从右侧抬高回到 XT60，接头在第一道绑带前 X74–104、偏左 7、Z34–44 | 不穿板。插合占位暂按 30×16×10，上下各余 1.5。左壁用可解束带限位。先松带，握壳拔开并移开插头，再取电池。平衡头仅接匹配的 3S 报警器，闲置时单独绝缘。压线、压电芯或妨碍散热就重排。 |
| [电调 → 接收机](https://nju-felix.github.io/father-son-rc/#control) | 沿左壁 SL 内面，约在 X94、192 贴住 | 无需穿板。绑带外侧仅剩 4 mm，先用实物试线夹厚度，不够就向上换位。 |
| [左舵机过 SL](https://nju-felix.github.io/father-son-rc/#leadL-0) · [右舵机过 SR](https://nju-felix.github.io/father-son-rc/#leadR-0) | 在两片侧壁上各从**底边最后端向机头量 32，再从底边向上量 14.5**。对应 X280、Z17 | 各需一处带护边的通路。位于固定斜后盖下，避开活动舱盖与接缝。孔形、开口尺寸待量插头。主翼不钻孔。 |
| [电机 → 电调](https://nju-felix.github.io/father-son-rc/#phase-0) | P0 中面试摆点 X−1.5、Y+17、Z34，即从上边往下 10、右边往内 8 | 背面到电调 8 mm。若同处螺母凸出 5–7，只余 1–3。先叠放实际十字架、螺栓头、螺母、垫片和线束，检查孔边、支承面及旋转外壳。冲突时重排前舱，暂停开孔。 |

**怎样定孔**　量包含卡扣在内的插头最大宽和高、护边占位和需要的转弯空间。先在同厚废板做小样，修圆四角，加软护边，让完整插头能通过且不刮线。再检查开口四周有足够完整板材、不会削弱接缝。校好左右方向后才转印到正式板。由成人操作，电池离开工作台。不得剪掉插头硬穿、用舱盖压线或把电线夹在胶缝里。

## 二　把两条舵机线从翼面送进舱

| [过侧壁](https://nju-felix.github.io/father-son-rc/#leadL-0) | [贴线](https://nju-felix.github.io/father-son-rc/#leadL-2) | [跨过上横杆](https://nju-felix.github.io/father-son-rc/#leadL-5) |
|---|---|---|
| ![SL 试摆位置](views/port.png) | ![胶带两端贴在翼面](views/tape.png) | ![线束加软套越过横杆](views/cross.png) |

1. 左右舵机分别放在 X351、离中线 223.5 附近，摆臂朝连杆方向。先把通往接收机的三孔头从翼面向内穿过对应舱壁，接收机端留缓弯，别让插针承受拉力。左右分别接独立通道，按实机验证混控。
2. 翼面外侧用试过能无损揭下的短纤维胶带横跨线束护套，若伤板改用线夹，胶带两端压在干净的翼面上。先用同材余料试粘。每侧试贴 3 处，全部位于横杆前方。前木脚间的[左线口](https://nju-felix.github.io/father-son-rc/#leadL-4)和[右线口](https://nju-felix.github.io/father-son-rc/#leadR-4)只穿线，不压带。
3. 在 X326、离中线约 200 的跨杆位置，加一小段柔软绝缘护套。线从 RT 上方通过。碳杆顶 Z5.5，模型线中心 Z9，两者差 3.5，仍须扣除实际线径、护套与包带厚度。**不锯杆、不开槽穿杆。** 留松弯，护套和线束均不可拉紧压在杆上。
4. 用细绳走一次实物路线，另留两端松弯、插拔和检修余量。原线若短，使用线序、插头和载流能力匹配的舵机延长线，连接处防脱并留在可检修的位置。对插处可先试在翼面 X306.5、距中线 131，见[左](https://nju-felix.github.io/father-son-rc/#leadL-6)与[右](https://nju-felix.github.io/father-son-rc/#leadR-6)。不要把余线绕在碳杆或拉杆上。
5. 拆桨检查左右全行程、回中、混控四角、失控停机和地面遥控距离。确认线不会拉紧、磨损或被运动件勾住，固定件不松脱，再确定斜后盖 C 的安装。出现异常先断电。

<!-- paths -->
### 模型路径与固定点

**R7 舵机走线**　取消 X334 第四条短带。两侧在 X326、D200 越杆后从前座前方转弯，沿 D223.5、Z8.5 进入 6 宽线口。核实实线、护套与螺钉间隙。见[局部图 08](https://nju-felix.github.io/father-son-rc/DD01-v04-fit.pdf#page=8)。

下表按电池中心 X137 计算。各点表示线束中心，点坐标可放大。折线长度含穿板段，主电源含 XT60 内部 30 mm 占位。未计实际弯折、插拔或检修余量，不能据此裁线。

| 查看线路 | 约长 mm | 过板 | 固定点 |
|---|---:|---|---|
| [电机三相线](https://nju-felix.github.io/father-son-rc/#phase) | 59 | [P0 X-1.5 Y17 Z34](https://nju-felix.github.io/father-son-rc/#phase-0) | [X10 Y22 Z30](https://nju-felix.github.io/father-son-rc/#phase-1) |
| [电池主电源](https://nju-felix.github.io/father-son-rc/#power) | 132 | 舱内 | 电调端约束，电池端留松弯 |
| [电调控制线](https://nju-felix.github.io/father-son-rc/#control) | 194 | 舱内 | [X94 Y-22 Z13](https://nju-felix.github.io/father-son-rc/#control-0)<br>[X192 Y-22 Z13](https://nju-felix.github.io/father-son-rc/#control-1) |
| [左舵机线](https://nju-felix.github.io/father-son-rc/#leadL) | 315 | [SL X280 Y-26.5 Z17](https://nju-felix.github.io/father-son-rc/#leadL-0) | [X288 Y-52 Z4.5](https://nju-felix.github.io/father-son-rc/#leadL-1)<br>[X300 Y-105 Z4.5](https://nju-felix.github.io/father-son-rc/#leadL-2)<br>[X313 Y-157 Z4.5](https://nju-felix.github.io/father-son-rc/#leadL-3) |
| [右舵机线](https://nju-felix.github.io/father-son-rc/#leadR) | 306 | [SR X280 Y26.5 Z17](https://nju-felix.github.io/father-son-rc/#leadR-0) | [X288 Y52 Z4.5](https://nju-felix.github.io/father-son-rc/#leadR-1)<br>[X300 Y105 Z4.5](https://nju-felix.github.io/father-son-rc/#leadR-2)<br>[X313 Y157 Z4.5](https://nju-felix.github.io/father-son-rc/#leadR-3) |
<!-- /paths -->

## 三　装左合页、右加强磁吸

> **一共两套托台，均贴在右舱壁 SR 内侧。** [前 BF](https://nju-felix.github.io/father-son-rc/#hatch-MF-0) 在 X60，[后 BR](https://nju-felix.github.io/father-son-rc/#hatch-MR-0) 在 X230。每套 1 片台板、1 片竖背板、2 片三角撑，共 8 片木件。每套配一对磁铁，盖上 1 颗、台上 1 颗。左壁安装两只合页。名义贴壁面积由 48 增至每套 328 mm²，须用余料验证剥离强度。

| [全舱开合](https://nju-felix.github.io/father-son-rc/#hatch) | [前合页](https://nju-felix.github.io/father-son-rc/#hatch-HF-90) | [前磁铁合拢](https://nju-felix.github.io/father-son-rc/#hatch-MF-0) |
|---|---|---|
| ![翻盖](views/hatch.png) | ![合页上下叶](views/hinge.png) | ![盖磁铁与托台](views/magnets.png) |

H 长 275、宽 58、厚 5，四窗端朝前。合盖时底面 Z45.5，顶面 Z50.5。从前端向后量 **60 和 230**，在这两条横线上分别装左合页（或全长 20 mm 纤维胶带铰链）和右加强磁吸。两条线相隔 170，后排距 H 后端 45。

| 零件 | 数量与尺寸 | 合盖定位 |
|---|---|---|
| [前合页](https://nju-felix.github.io/father-son-rc/#hatch-HF) · [后合页](https://nju-felix.github.io/father-son-rc/#hatch-HR) | 2 只，展开 25 × 11，11 沿轴（或改全长 20 mm 纤维胶带） | 上叶贴 H 左侧顶面，下叶贴 SL 外侧（有效贴高约 6.3 mm）。轴线沿 X，暂取 Y−30.2、Z51.7。确认胶适用后先试泡沫胶粘合页，固化再跨贴纤维带。若剥离，另做全长 20 mm 纤维胶带转角试件，合格再用。 |
| [前磁吸](https://nju-felix.github.io/father-son-rc/#hatch-MF-0) · [后磁吸](https://nju-felix.github.io/father-son-rc/#hatch-MR-0) | 4 颗 Ø10 × 2 | 圆心距 H 右边 12，即 Y+17。先标极性。盖下试泡沫胶，台上用适配镀层的环氧 AB 胶。背面涂胶，固化后分别跨贴纤维胶带防脱。分开量每对磁铁、胶层与包带吸合后的总厚 h。在翻盖页分别调前后厚度。演示 h=4.7，等效接触面 Z43.15。 |
| [前 BF](https://nju-felix.github.io/father-son-rc/#BF) · [后 BR](https://nju-felix.github.io/father-son-rc/#BR) | 3 厚椴木，16×14 平台＋20×14 背板＋双 10×10 三角撑 | 背板 X50–70、220–240。用各自实测 h 从 SR 上沿向下量至台面，Z=45.5−h。前背板底距 PR 约 7−h。示例台面 Z40.8、底 Z23.8、前余 2.3。先夹住合盖，不能碰 PR、顶盖或靠压弯板件吸合。 |

[前托台四片分解](https://nju-felix.github.io/father-son-rc/#bond-BFwood) · [后托台四片分解](https://nju-felix.github.io/father-son-rc/#bond-BRwood) · [第 10.3 步](https://nju-felix.github.io/father-son-rc/#steps-10-3)

1. **环氧 AB 胶拼木件**　台板下面靠壁的 16 × 3 贴背板顶端，背板居中。两片撑的直角边各贴台板底、背板内面。夹直至完全固化，背面无溢胶。
2. **分面粘磁铁**　确认两面分别适配。台上用环氧 AB 胶，盖下试泡沫胶。先标极性，只涂背面，分开放至完全固化，纤维胶带跨贴防脱。舱内不要留下松动的小磁铁。
3. **泡沫胶贴右壁**　合测前后每对磁铁总厚，夹住试合。清理贴壁面，按胶说明把背板外面及台板窄边共 328 mm² 贴 SR，定位至完全固化。上下盖独立，两颗磁铁不得互粘。反复开合 20 次，检查盖边、台板根部和磁铁包带。

先用余料搭一个直角，按 5 mm 盖厚试合页。下叶贴到舱壁的有效高度在模型中仅约 **6.3 mm**。检查背衬与包带能否抗剥离，轴节留空。再做托台剥离试件，连同双三角撑一起试，重新核对插头空间。确认磁铁极性，分别胶接并包覆防脱。防止小磁铁被儿童误吞，远离电池端子。合盖要靠舱壁承托，盖不翘、线不受压、磁铁不脱出。磁铁只扣舱盖，电池另用两道独立绑带。未通过抗振检查时增加独立保险扣。

## 四　各部件的固定方法

点编号可在手机模型里定位。下面是试装方法，实际孔位、胶种、螺钉长度和舵机耳座按器材复核。先在余料上试胶，按胶厂要求完全固化后做剥离、抗拔和弯扭检查。不得用热熔胶把线束、活动轴、电池或需要拆卸的电装封死。

<!-- methods -->
### 上下横杆与主翼

[RT](https://nju-felix.github.io/father-son-rc/#RT) · [RB](https://nju-felix.github.io/father-son-rc/#RB)

X326 上下对齐。先把同批碳杆与 PP 余料做胶接试件，泡沫胶通过碳杆与 PP 试件后沿杆连续薄涂，固化后按试件结果加跨杆纤维胶带。避开木盖和过线位置。

**检查**　核对全长没有脱空，做弯曲、扭转和剥离检查。上横杆保持完整，舵机线从上方跨过。

### 翼底斜杆

[YL](https://nju-felix.github.io/father-son-rc/#YL) · [YR](https://nju-felix.github.io/father-son-rc/#YR)

先干摆。沿翼底用泡沫胶，杆端抵 U、J 用适配木材和复材的环氧 AB 胶。V、Q 用 AB 胶跨接两端，按实物锯口修配。

**检查**　盖片要同时接触圆杆和垫块。先验证木片、杆与 PP 的组合试件，不能只靠端面点胶。

### 前防火墙与侧片

[P0](https://nju-felix.github.io/father-son-rc/#P0) · [PL](https://nju-felix.github.io/father-son-rc/#PL) · [PR](https://nju-felix.github.io/father-son-rc/#PR)

P0 背面贴合 X0。PL、PR 接防火墙和舱壁，翼下由 U、V 分担载荷。先试同材角接头。P0 对四个木端用环氧 AB 胶，对翼鼻用泡沫胶。两侧片贴翼顶与舱壁也用试过的泡沫胶，分面薄涂夹正。

**检查**　先在纸样上叠放支架、线束和紧固件。孔位跟实物走，不能为过线削弱螺孔边缘、墙根或接头。

### 电机与安装架

[mount](https://nju-felix.github.io/father-son-rc/#mount) · [can](https://nju-felix.github.io/father-son-rc/#can) · [head](https://nju-felix.github.io/father-son-rc/#head)

用匹配螺钉把电机固定端锁到原装十字架，支架再用匹配的穿板螺栓、垫片与防松螺母固定在 P0 木板上。端盖随原厂总成。

**检查**　核实孔距、牙型、螺钉伸入深度和背面净空。不得顶到绕组、电调或线束，勿用胶把电机粘在泡沫上。

### 桨夹、前桨与桨帽

[hub](https://nju-felix.github.io/father-son-rc/#hub) · [PROP](https://nju-felix.github.io/father-son-rc/#PROP) · [nut](https://nju-felix.github.io/father-son-rc/#nut)

桨夹按实际电机轴选配，按厂家规定的方向、垫片与锁紧方式夹紧前桨。桨帽仅是外形占位。

**检查**　试装和调舵全程拆桨。核对轴、夹、桨孔和旋向，合规固定试台才做动力验证。

### 电池与两道绑带

[BAT](https://nju-felix.github.io/father-son-rc/#BAT) · [W0](https://nju-felix.github.io/father-son-rc/#W0) · [W1](https://nju-felix.github.io/father-son-rc/#W1) · [strap00](https://nju-felix.github.io/father-son-rc/#strap00) · [strap01](https://nju-felix.github.io/father-son-rc/#strap01) · [strap02](https://nju-felix.github.io/father-son-rc/#strap02) · [strap10](https://nju-felix.github.io/father-son-rc/#strap10) · [strap11](https://nju-felix.github.io/father-son-rc/#strap11) · [strap12](https://nju-felix.github.io/father-son-rc/#strap12)

先验证两道绑带能独立绕过托板和电池。木端面用环氧 AB 胶对接，固化后用泡沫胶薄粘木底至主翼。留空绑带通路，电池和带子不涂胶。托板与电池间用防滑垫，带扣与引线错开。

**检查**　用等重假块检查前后左右都不滑。若绑带垫起托板，先改锚固试件。舱盖磁铁只扣盖，禁止挤压电芯。

### 舵机可拆安装

[servoL](https://nju-felix.github.io/father-son-rc/#servoL) · [servoR](https://nju-felix.github.io/father-son-rc/#servoR)

按安装耳实测值试做前后双支承，木片用环氧 AB 胶叠粘。先试钻、试上螺钉，再拆下舵机。木贴 PP 抗拔合格后用泡沫胶薄粘木座底面，舵机两耳用配套螺钉锁在木座上，保留拆卸空间。

**检查**　整机是占位，02、03 号显示局部试件。前脚中间穿线，不在 X334 贴带。实测耳距、托座厚度和螺钉长度，复核抬高后的连杆角度。不得只拧入 5 mm 泡沫或只靠魔术贴。

### 舵机摆臂

[armL](https://nju-felix.github.io/father-son-rc/#armL) · [armR](https://nju-felix.github.io/father-son-rc/#armR)

先拆桨回中，摆臂对准花键，用舵机配套中心螺钉锁紧。

**检查**　检查回中、齿隙与两端行程，摆臂扫过区域不得有电线。

### 舵角

[hornL](https://nju-felix.github.io/father-son-rc/#hornL) · [hornR](https://nju-felix.github.io/father-son-rc/#hornR)

按实物舵角和对侧背板夹持舵面，使用套件紧固件。先做薄板抗拔试件。

**检查**　背板分散压力，避免压塌泡沫。孔位和连接点按实物试摆，不能凭模型钻孔。

### 钢丝连杆

[linkL](https://nju-felix.github.io/father-son-rc/#linkL) · [linkR](https://nju-felix.github.io/father-son-rc/#linkR)

舵机臂和舵角之间用适配弯头、快调器及防脱件连接。中立状态试好两端再定长。

**检查**　手动检查全程无干涉。拆桨通电复核回中和极限，偏转画面会隐藏中立连杆。

### 电调与散热

[ESC](https://nju-felix.github.io/father-son-rc/#ESC) · [heat0](https://nju-felix.github.io/father-son-rc/#heat0) · [heat1](https://nju-felix.github.io/father-son-rc/#heat1) · [heat2](https://nju-felix.github.io/father-son-rc/#heat2) · [heat3](https://nju-felix.github.io/father-son-rc/#heat3) · [heat4](https://nju-felix.github.io/father-son-rc/#heat4) · [heat5](https://nju-felix.github.io/father-son-rc/#heat5)

电调移到 X8–66，先用实物叠放 P0 与 M3，防滑垫加可拆束带固定。三个电机端子分别绝缘。控制线从左后侧绕开托板，主线从后端向上引。

**检查**　避开螺母和桨盘。不要包住散热面或在前四道通风口下堆插头。

### 可移开的主插头

[XT60](https://nju-felix.github.io/father-son-rc/#XT60)

前绑带之前、偏左 7。插头从电池上方提起后才能插拔。用可解开的轻束带在左壁限位，保持插头可取出。

**检查**　外廓假设 30×16×10，顶底各仅余 1.5。实测包括热缩套、线弯与限位件，不能压电芯或盖板。不够就改排。

### 接收机与插接位

[RX](https://nju-felix.github.io/father-son-rc/#RX) · [pin0](https://nju-felix.github.io/father-son-rc/#pin0) · [pin1](https://nju-felix.github.io/father-son-rc/#pin1) · [pin2](https://nju-felix.github.io/father-son-rc/#pin2) · [pin3](https://nju-felix.github.io/father-son-rc/#pin3) · [pin4](https://nju-felix.github.io/father-son-rc/#pin4) · [pin5](https://nju-felix.github.io/father-son-rc/#pin5)

接收机 X246–294，水平插针朝机头。薄魔术贴配可拆保险带。插接占位最前 X231。先试插三组线，确认插拔和走线，再临时扣上斜盖 C。

**检查**　后端上方竖直约余 5.9，要扣除固定材料。天线避开碳杆与动力线。按实物核极性，试接 CH1 右舵机、CH2 左舵机、CH3 电调。原线短才延长，握壳插合，接缝包带防脱。

### 舱盖与合页上叶

[H](https://nju-felix.github.io/father-son-rc/#H) · [HF](https://nju-felix.github.io/father-son-rc/#HF) · [HR](https://nju-felix.github.io/father-son-rc/#HR)

先对齐两根轴，使盖完全贴平。上叶贴在 H 左侧顶面，合页塑料与 PP 试件合格后用泡沫胶薄粘，固化后短纤维胶带跨贴叶片。孔、轴不涂胶。若塑料合页试件易剥离，另试全长 20 mm 纤维胶带绕盖边，盖厚 5 会占用带宽。

**检查**　先在废板做转角试件。用实际合页复查 90° 折装及展开角度，轴节留空。

### 合页下叶和轴销

[HFb](https://nju-felix.github.io/father-son-rc/#HFb) · [HRb](https://nju-felix.github.io/father-son-rc/#HRb) · [HFp](https://nju-felix.github.io/father-son-rc/#HFp) · [HRp](https://nju-felix.github.io/father-son-rc/#HRp)

下叶下段用已验证的泡沫胶贴 SL 外面。先校两轴同直线，固化后纤维胶带跨下叶，留空转轴。因 5 mm 盖厚使下叶可贴高度仅约 6.3 mm，如试件抗剥离不足，先做同厚胶带转角试件，反复弯折合格后再改。

**检查**　不得让胶渗进轴节或把盖边粘在下叶上。反复开合检查是否起皮、窜轴。

### 两对磁铁与防脱带

[MF](https://nju-felix.github.io/father-son-rc/#MF) · [MR](https://nju-felix.github.io/father-son-rc/#MR) · [MFb](https://nju-felix.github.io/father-son-rc/#MFb) · [MRb](https://nju-felix.github.io/father-son-rc/#MRb) · [padMF](https://nju-felix.github.io/father-son-rc/#padMF) · [padMFb](https://nju-felix.github.io/father-son-rc/#padMFb) · [padMR](https://nju-felix.github.io/father-son-rc/#padMR) · [padMRb](https://nju-felix.github.io/father-son-rc/#padMRb)

先标极性并确认胶适配镀层。MF、MR 背面用试过的泡沫胶贴盖下，MFb、MRb 背面用环氧 AB 胶贴木台。完全固化后用纤维胶带兜包防脱，保护镀层。青白层是胶与带的等效厚度，勿另加垫片。

**检查**　前后分开量吸合总厚。磁铁只扣盖，电池另用双带。小磁铁由成人保管，远离儿童和电池端子。

### 两套托台 · 前 BF / 后 BR

[BF](https://nju-felix.github.io/father-son-rc/#BF) · [BR](https://nju-felix.github.io/father-son-rc/#BR)

每套台板 16×14、竖背板 20×14 和两个直角边 10 的三角撑，木厚按 3。环氧 AB 胶薄涂背板上端重合面和两片撑的直角边，夹成直角。固化后用已通过木贴 PP 试件的泡沫胶将背板大面及台板边共 328 mm² 贴右壁。

**检查**　分别从右壁顶向下量实测 h。示例 h=4.7，台面 Z40.8、底 Z23.8。仅前台与 PR 上下重叠，余 2.3。两套木料约 2.17 g。先用独立试件检验抗剥离。

### 左右舱壁与斜盖

[SL](https://nju-felix.github.io/father-son-rc/#SL) · [SR](https://nju-felix.github.io/father-son-rc/#SR) · [C](https://nju-felix.github.io/father-son-rc/#C)

用 48 mm 宽的临时垫块校正左右壁，底边与翼、前段内面与 PL/PR 均用试过的泡沫胶。先试出线和检修，再决定是否用泡沫胶贴 C 两条斜边，H 单独活动。

**检查**　SL 和 SR 的穿线位置先试纸样和护边，避开斜盖接缝。不得把走线粘在活动舱盖上。

### 主翼与三块固定后缘

[A](https://nju-felix.github.io/father-son-rc/#A) · [TL](https://nju-felix.github.io/father-son-rc/#TL) · [T0](https://nju-felix.github.io/father-son-rc/#T0) · [TR](https://nju-felix.github.io/father-son-rc/#TR)

在平板上对齐 X484 接缝，试件通过后泡沫胶薄涂平接、平压固化。可在余料验证上下两面短纤维胶带跨缝补强，纤维垂直接缝。

**检查**　后缘对齐 X525，给翼尖和折片留出贴合面，任何胶带都不能封住舵端 1 mm 间隙。

### 活动舵面

[EL](https://nju-felix.github.io/father-son-rc/#EL) · [ER](https://nju-felix.github.io/father-son-rc/#ER)

仅舵面前缘底面退 5 mm 削斜，保留上棱。用试件验证过的 20 mm 纤维胶带在顶面沿 X464 居中作铰链。

**检查**　两端各留 1 mm。反复弯折检查无卡滞、起皮和裂纹，不能粘死。舱盖小合页不用于这里。

### 翼尖立板与中央折片

[FL](https://nju-felix.github.io/father-son-rc/#FL) · [FR](https://nju-felix.github.io/father-son-rc/#FR) · [K](https://nju-felix.github.io/father-son-rc/#K)

用直角靠模校正。翼尖沿外侧立起跨过 TL、TR 接缝，K 沿中线跨过 T0。用泡沫胶薄涂底边后对称固定到完全固化。

**检查**　确认左右角度一致，接缝不翘，薄板根部不会因侧向轻载剥离。

### 木垫块与盖片

[UL](https://nju-felix.github.io/father-son-rc/#UL) · [UR](https://nju-felix.github.io/father-son-rc/#UR) · [VL](https://nju-felix.github.io/father-son-rc/#VL) · [VR](https://nju-felix.github.io/father-son-rc/#VR) · [JL](https://nju-felix.github.io/father-son-rc/#JL) · [JR](https://nju-felix.github.io/father-son-rc/#JR) · [QL](https://nju-felix.github.io/father-son-rc/#QL) · [QR](https://nju-felix.github.io/father-son-rc/#QR)

U、J 和 Ø3 斜杆同层，各用泡沫胶贴翼底。木件之间及木对杆用相容的环氧 AB 胶。V 压住 U 与杆前端，Q 同时覆盖斜杆后端、J 和下横杆。试合接触面后压合固化。

**检查**　核对实际木厚与杆径，不能靠加厚胶层填补架空。加载后检查剥离、松动和回弹。

### 腹脊和木滑靴

[B0](https://nju-felix.github.io/father-son-rc/#B0) · [B1](https://nju-felix.github.io/father-son-rc/#B1) · [GL](https://nju-felix.github.io/father-son-rc/#GL) · [GR](https://nju-felix.github.io/father-son-rc/#GR) · [D0](https://nju-felix.github.io/father-son-rc/#D0) · [D1](https://nju-felix.github.io/father-son-rc/#D1)

泡沫胶薄粘 B0 顶边至翼底中线。GL、GR 各粘腹脊与翼底。B1 居中粘腹脊平底。D0、D1 木端用环氧 AB 胶平接，大面用泡沫胶粘 B1 底。

**检查**　保持滑靴平直，检查落地受力方向的接缝，不得与前座、横杆接头相撞。

<!-- /methods -->

## 五　称重与验证边界

- **已称**　四颗磁铁共 3.6 g。合页秤显 0 g，需多只合称后折算。标称 5 g 的一块配重实称 4.9 g，未安排装机。
- **估算**　电池中心 X137、未配重时约 594.0 g，重心 X186.9。含木托台约 2.17 g 和四颗磁铁实称 3.6 g。实称整套时替换对应项。若要对照纸样原试摆线 X186.4，可把电池中心先试到 X135 左右。断电合盖，按完整装机状态复称。
- **模型校核**　舱盖 0–90° 每度取样，电池中心 X125–159 每毫米检查五条示意线束。只允许在 P0、SL、SR 候选通路过板。实物导线弯曲半径、插头、护套、胶层、紧固件和形变仍待试装。[校核条件](review/README.md)
- **下一步**　记录插头外廓、废板试孔、绑带与端子净空、合页折装及抗振结果，填回[试验记录](../docs/log.md)。本次未实飞。成人负责刀具、电气与动力。不能直接拆去动力件手抛，不能手持带桨试车。
