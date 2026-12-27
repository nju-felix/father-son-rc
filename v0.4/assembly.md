# DD01 纸燕 840 · v0.4 侧翻电池舱与装机补充

**[粘贴特写](https://nju-felix.github.io/father-son-rc/#bond-T0)**　[64 处胶接、贴带与机械固定对照](bonding.md)。橙色标两件相贴的范围，青色标胶带或魔术贴。

[模拟开合](https://nju-felix.github.io/father-son-rc/#hatch) · [看五条线路](https://nju-felix.github.io/father-son-rc/#wires) · [查零件固定](https://nju-felix.github.io/father-son-rc/#mounts) · [F1 手册与切割图](print/README.md) · [小件称量记录](../docs/log.md#v04-hatch-mass)

**板子已裁好，先别粘死斜后盖 C。** 先断电、拆桨，摆好电调、接收机、舵机和等尺寸电池假块，再拿实际插头试穿余料。电池主插头从打开的 H 舱口插拔，主电源线和平衡头都留在舱内。舱盖上不加线孔，六个通风口保持通畅。

这是 F1 手册第 9 页的试装补充。原图纸、已裁的板件轮廓和 48 项基准质量表继续有效。橙圈、虚线和线夹仅供试摆，未从板件扣孔。尺寸用 mm，X 从主翼窄端中心或 H 前端向后量，Y 从中线向右量（站在机尾面向机头），Z 从主翼中面向上量。翼面高度为 Z2.5。

## 一　先找出线位置

| 部位 | 在板上怎么找 | 怎么处理 |
|---|---|---|
| [电池 → 电调](https://nju-felix.github.io/father-son-rc/#power) | 电调在前，电池初摆中心 X137 | 无需穿板。试着移动电池、插拔接头、合上舱盖。主插头不能塞到磁铁、托台或绑带下面。平衡头单独绝缘收好。 |
| [电调 → 接收机](https://nju-felix.github.io/father-son-rc/#control) | 沿左壁 SL 内面，约在 X94、192 贴住 | 无需穿板。绑带外侧仅剩 4 mm，先用实物试线夹厚度，不够就向上换位。 |
| [左舵机过 SL](https://nju-felix.github.io/father-son-rc/#leadL-0) · [右舵机过 SR](https://nju-felix.github.io/father-son-rc/#leadR-0) | 在两片侧壁上各从**底边最后端向机头量 32，再从底边向上量 14.5**。对应 X280、Z17 | 各需一处带护边的通路。位于固定斜后盖下，避开活动舱盖与接缝。孔形、开口尺寸待量插头。主翼不钻孔。 |
| [电机 → 电调](https://nju-felix.github.io/father-son-rc/#phase-0) | P0 中面试摆点 X−1.5、Y+17、Z34，即从上边往下 10、右边往内 8 | 需另找安全通路。背面到电调仅 2 mm。先叠放实际十字架、螺栓头、螺母、垫片和线束，检查孔边、支承面及旋转外壳。冲突时重排前舱，暂停开孔。 |

**怎样定孔**　量包含卡扣在内的插头最大宽和高、护边占位和需要的转弯空间。先在同厚废板做小样，修圆四角，加软护边，让完整插头能通过且不刮线。再检查开口四周有足够完整板材、不会削弱接缝。校好左右方向后才转印到正式板。由成人操作，电池离开工作台。不得剪掉插头硬穿、用舱盖压线或把电线夹在胶缝里。

## 二　把两条舵机线从翼面送进舱

| [过侧壁](https://nju-felix.github.io/father-son-rc/#leadL-0) | [贴线](https://nju-felix.github.io/father-son-rc/#leadL-2) | [跨过上横杆](https://nju-felix.github.io/father-son-rc/#leadL-5) |
|---|---|---|
| ![SL 试摆位置](views/port.png) | ![胶带两端贴在翼面](views/tape.png) | ![线束加软套越过横杆](views/cross.png) |

1. 左右舵机分别放在 X351、离中线 223.5 附近，摆臂朝连杆方向。先把插头从翼面向内穿过对应舱壁，接收机端留缓弯，别让插针承受拉力。左右分别接独立通道，按实机验证混控。
2. 翼面外侧用短条、可揭且对该 PP 有粘力的胶带横跨线束，胶带两端压在干净的翼面上。先用同材余料试粘。每侧试贴 4 处，前 3 处在碳杆前方，最后 1 处在碳杆和舵机之间。最后一处空间小，按实物挪开舵机耳座，别把胶粘到摆臂上。
3. 在 X326、离中线约 200 的跨杆位置，加一小段柔软绝缘护套。线从 RT 上方通过。碳杆顶 Z5.5，模型线中心 Z9，两者差 3.5，仍须扣除实际线径、护套与包带厚度。**不锯杆、不开槽穿杆。** 胶带贴在护套两侧的翼面上，勿拉紧线束压在杆上。
4. 用细绳走一次实物路线，另留两端松弯、插拔和检修余量。原线若短，使用线序、插头和载流能力匹配的舵机延长线，连接处防脱并留在可检修的位置。先确认延长后的插头能放进舱。不要把余线绕在碳杆或拉杆上。
5. 拆桨检查左右全行程、回中、混控四角、失控停机和地面遥控距离。确认线不会拉紧、磨损或被运动件勾住，固定件不松脱，再确定斜后盖 C 的安装。出现异常先断电。

<!-- paths -->
### 模型路径与固定点

下表按电池中心 X137 计算。各点表示线束中心，点坐标可放大。折线长度含穿板段，未计插头、实际转弯或检修余量，不能据此裁线。

| 查看线路 | 约长 mm | 过板 | 固定点 |
|---|---:|---|---|
| [电机三相线](https://nju-felix.github.io/father-son-rc/#phase) | 45 | [P0 X-1.5 Y17 Z34](https://nju-felix.github.io/father-son-rc/#phase-0) | [X10 Y22 Z30](https://nju-felix.github.io/father-son-rc/#phase-1) |
| [电池主电源](https://nju-felix.github.io/father-son-rc/#power) | 35 | 舱内 | 电调端约束，电池端留松弯 |
| [电调控制线](https://nju-felix.github.io/father-son-rc/#control) | 223 | 舱内 | [X94 Y-22 Z13](https://nju-felix.github.io/father-son-rc/#control-0)<br>[X192 Y-22 Z13](https://nju-felix.github.io/father-son-rc/#control-1) |
| [左舵机线](https://nju-felix.github.io/father-son-rc/#leadL) | 242 | [SL X280 Y-26.5 Z17](https://nju-felix.github.io/father-son-rc/#leadL-0) | [X288 Y-52 Z4.5](https://nju-felix.github.io/father-son-rc/#leadL-1)<br>[X300 Y-105 Z4.5](https://nju-felix.github.io/father-son-rc/#leadL-2)<br>[X313 Y-157 Z4.5](https://nju-felix.github.io/father-son-rc/#leadL-3)<br>[X334 Y-212 Z4.5](https://nju-felix.github.io/father-son-rc/#leadL-4) |
| [右舵机线](https://nju-felix.github.io/father-son-rc/#leadR) | 242 | [SR X280 Y26.5 Z17](https://nju-felix.github.io/father-son-rc/#leadR-0) | [X288 Y52 Z4.5](https://nju-felix.github.io/father-son-rc/#leadR-1)<br>[X300 Y105 Z4.5](https://nju-felix.github.io/father-son-rc/#leadR-2)<br>[X313 Y157 Z4.5](https://nju-felix.github.io/father-son-rc/#leadR-3)<br>[X334 Y212 Z4.5](https://nju-felix.github.io/father-son-rc/#leadR-4) |
<!-- /paths -->

## 三　装左合页、右磁吸

> **先别把前后托台 BF、BR 粘到正式舱壁。** 下图保留原悬臂托台。薄边胶缝可能被磁铁反复撬开，先用余料做[背板与双三角撑的对照试验](../docs/log.md#v04-magnet-support)。本节托台胶接步骤暂用于试件。

| [全舱开合](https://nju-felix.github.io/father-son-rc/#hatch) | [前合页](https://nju-felix.github.io/father-son-rc/#hatch-HF-90) | [前磁铁合拢](https://nju-felix.github.io/father-son-rc/#hatch-MF-0) |
|---|---|---|
| ![翻盖](views/hatch.png) | ![合页上下叶](views/hinge.png) | ![盖磁铁与托台](views/magnets.png) |

H 长 275、宽 58、厚 5，四窗端朝前。合盖时底面 Z45.5，顶面 Z50.5。从前端向后量 **60 和 230**，在这两条横线上分别试放左合页和右磁铁。两条线相隔 170，后排距 H 后端 45。

| 零件 | 数量与尺寸 | 合盖定位 |
|---|---|---|
| [前合页](https://nju-felix.github.io/father-son-rc/#hatch-HF) · [后合页](https://nju-felix.github.io/father-son-rc/#hatch-HR) | 2 只，展开 25 × 11，11 沿轴 | 上叶贴 H 左侧顶面，下叶贴 SL 外侧。轴线沿 X，暂取 Y−30.2、Z51.7。两轴同直线。叶厚 0.8、轴销 Ø1 和孔形为模型假设。 |
| [前磁吸](https://nju-felix.github.io/father-son-rc/#hatch-MF-0) · [后磁吸](https://nju-felix.github.io/father-son-rc/#hatch-MR-0) | 4 颗，Ø10 × 2，两两相吸 | 圆心距 H 右边 12，即 Y+17。上磁铁中心 Z44.5，下磁铁中心 Z42.5，接触面 Z43.5。橙、蓝仅用于区分上下。 |
| [前托台 BF](https://nju-felix.github.io/father-son-rc/#BF) · [后托台 BR](https://nju-felix.github.io/father-son-rc/#BR) | 另取椴木余料 2 片，16 × 14，厚度暂按 3 | X52–68、222–238，从 SR 内壁向内伸 14（Y+10 至 +24）。台面 Z41.5，比舱口低 4，未计胶层和包覆。先量两磁铁实际叠厚和防脱层，再修台面高度。 |

先用余料搭一个直角，按 5 mm 盖厚试合页。下叶贴到舱壁的有效高度在模型中仅约 **6.3 mm**。检查背衬与包带能否抗剥离，轴节留空。再做托台剥离试件，必要时加三角撑，重新核对插头空间。确认磁铁极性，分别胶接并包覆防脱。防止小磁铁被儿童误吞，远离电池端子。合盖要靠舱壁承托，盖不翘、线不受压、磁铁不脱出。磁铁只扣舱盖，电池另用两道独立绑带。未通过抗振检查时增加独立保险扣。

## 四　各部件的固定方法

点编号可在手机模型里定位。下面是试装方法，实际孔位、胶种、螺钉长度和舵机耳座按器材复核。先在余料上试胶，按胶厂要求完全固化后做剥离、抗拔和弯扭检查。不得用热熔胶把线束、活动轴、电池或需要拆卸的电装封死。

<!-- methods -->
### 上下横杆与主翼

[RT](https://nju-felix.github.io/father-son-rc/#RT) · [RB](https://nju-felix.github.io/father-son-rc/#RB)

X326 上下对齐。先把同批碳杆与 PP 余料做胶接试件，验证后沿杆连续贴合，按试件结果加跨杆包带。不要靠零星热熔胶点固定。

**检查**　核对全长没有脱空，做弯曲、扭转和剥离检查。上横杆保持完整，舵机线从上方跨过。

### 翼底斜杆

[YL](https://nju-felix.github.io/father-son-rc/#YL) · [YR](https://nju-felix.github.io/father-son-rc/#YR)

先在翼底干摆。前端抵 U，后端抵 J，沿翼底胶接。V、Q 分别跨接两端，按实物锯口修配。

**检查**　盖片要同时接触圆杆和垫块。先验证木片、杆与 PP 的组合试件，不能只靠端面点胶。

### 前防火墙与侧片

[P0](https://nju-felix.github.io/father-son-rc/#P0) · [PL](https://nju-felix.github.io/father-son-rc/#PL) · [PR](https://nju-felix.github.io/father-son-rc/#PR)

P0 背面贴合 X0。PL、PR 接防火墙和舱壁，翼下由 U、V 分担载荷。先做同材角接头试件，验证后用夹具校正胶合。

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

两段托板对接，先验证两道独立闭合绑带能绕过托板和电池，再将托板贴牢在主翼。托板与电池间用防滑垫，带扣与引线错开。

**检查**　用等重假块检查前后左右都不滑。若绑带垫起托板，先改锚固试件。舱盖磁铁只扣盖，禁止挤压电芯。

### 舵机可拆安装

[servoL](https://nju-felix.github.io/father-son-rc/#servoL) · [servoR](https://nju-felix.github.io/father-son-rc/#servoR)

先按实物安装耳做薄木托座，扩大与翼面粘接的面积。托座试件合格后再胶接，舵机两耳用配套螺钉锁在木座上，保留拆卸空间。

**检查**　模型只示意机壳。实测耳距、托座厚度和螺钉长度，复核抬高后的连杆角度。不得只拧入 5 mm 泡沫或只靠魔术贴。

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

在前舱底用可拆束带和防滑垫固定电调，先做锚点试件。散热面朝通风口，不用胶或泡棉包住。散热片随电调。

**检查**　固定端分担导线拉力，远离转动件。实测电调、螺母与盖下空间，不压接头。

### 接收机与插接位

[RX](https://nju-felix.github.io/father-son-rc/#RX) · [pin0](https://nju-felix.github.io/father-son-rc/#pin0) · [pin1](https://nju-felix.github.io/father-son-rc/#pin1) · [pin2](https://nju-felix.github.io/father-son-rc/#pin2) · [pin3](https://nju-felix.github.io/father-son-rc/#pin3) · [pin4](https://nju-felix.github.io/father-son-rc/#pin4) · [pin5](https://nju-felix.github.io/father-son-rc/#pin5)

用薄魔术贴配可拆保险带固定在后舱底。插头对准实机标识插到底，线束另行固定，天线按厂家说明展开。

**检查**　插接位只示意占用空间。避开碳杆、动力线和磁吸接缝，盖合时不得折压插头，装好后做地面距离检查。

### 舱盖与合页上叶

[H](https://nju-felix.github.io/father-son-rc/#H) · [HF](https://nju-felix.github.io/father-son-rc/#HF) · [HR](https://nju-felix.github.io/father-son-rc/#HR)

先对齐两根轴，使盖完全贴平。上叶试贴在 H 左侧顶面，验证塑料和 PP 的粘接后用包带压住叶片平面。轴节留空，盖子保持可掀。

**检查**　先在废板做转角试件。用实际合页复查 90° 折装及展开角度，必要时加薄垫片调轴。

### 合页下叶和轴销

[HFb](https://nju-felix.github.io/father-son-rc/#HFb) · [HRb](https://nju-felix.github.io/father-son-rc/#HRb) · [HFp](https://nju-felix.github.io/father-son-rc/#HFp) · [HRp](https://nju-felix.github.io/father-son-rc/#HRp)

下叶贴在 SL 外面，轴销保留原件。先校两轴同直线，局部加背衬分散剥离力，包带只盖叶片。

**检查**　5 mm 盖厚会减少粘接面。不得让胶渗进轴节或把盖边粘在下叶上。反复开合检查是否起皮、窜轴。

### 磁吸锁扣

[MF](https://nju-felix.github.io/father-son-rc/#MF) · [MR](https://nju-felix.github.io/father-son-rc/#MR) · [MFb](https://nju-felix.github.io/father-son-rc/#MFb) · [MRb](https://nju-felix.github.io/father-son-rc/#MRb)

托台待验证，暂只做余料试件。逐对标出互吸面。盖下与托台各固定一颗，用适配胶和绝缘防脱覆盖层包住磁铁，等固化后再试吸。

**检查**　补偿胶层和覆盖厚度。拉开检查磁铁不会脱落，抗振不足时加独立保险扣。磁铁远离电池端子与儿童。

### 右舱壁托台

[BF](https://nju-felix.github.io/father-son-rc/#BF) · [BR](https://nju-felix.github.io/father-son-rc/#BR)

正式件暂缓胶接。用椴木余料做试件，长边沿 X，靠 SR 内面。以两磁铁和胶层的实际叠厚调低台面，用直角靠模夹持胶接。

**检查**　木片薄边与 PP 要做抗剥离试件，必要时在台下加三角撑再核净空。不得在 5 mm 壁顶挖 Ø10 孔。

### 左右舱壁与斜盖

[SL](https://nju-felix.github.io/father-son-rc/#SL) · [SR](https://nju-felix.github.io/father-son-rc/#SR) · [C](https://nju-felix.github.io/father-son-rc/#C)

用 48 mm 宽的临时垫块校正左右壁，沿底边与主翼胶接。先试插头和出线，再固定斜盖 C，H 单独活动。

**检查**　SL 和 SR 的穿线位置先试纸样和护边，避开斜盖接缝。不得把走线粘在活动舱盖上。

### 主翼与三块固定后缘

[A](https://nju-felix.github.io/father-son-rc/#A) · [TL](https://nju-felix.github.io/father-son-rc/#TL) · [T0](https://nju-felix.github.io/father-son-rc/#T0) · [TR](https://nju-felix.github.io/father-son-rc/#TR)

在平板上对齐 X484 接缝，试胶通过后薄胶平接、平压固化。可在余料验证上下两面短纤维胶带跨缝补强，纤维垂直接缝。

**检查**　后缘对齐 X525，给翼尖和折片留出贴合面，任何胶带都不能封住舵端 1 mm 间隙。

### 活动舵面

[EL](https://nju-felix.github.io/father-son-rc/#EL) · [ER](https://nju-felix.github.io/father-son-rc/#ER)

仅舵面前缘底面退 5 mm 削斜，保留上棱。用试件验证过的 20 mm 胶带在顶面沿 X464 居中作铰链。

**检查**　两端各留 1 mm。反复弯折检查无卡滞、起皮和裂纹，不能粘死。舱盖小合页不用于这里。

### 翼尖立板与中央折片

[FL](https://nju-felix.github.io/father-son-rc/#FL) · [FR](https://nju-felix.github.io/father-son-rc/#FR) · [K](https://nju-felix.github.io/father-son-rc/#K)

用直角靠模校正。翼尖沿外侧立起跨过 TL、TR 接缝，K 沿中线跨过 T0。薄胶贴合底边后对称固定到完全固化。

**检查**　确认左右角度一致，接缝不翘，薄板根部不会因侧向轻载剥离。

### 木垫块与盖片

[UL](https://nju-felix.github.io/father-son-rc/#UL) · [UR](https://nju-felix.github.io/father-son-rc/#UR) · [VL](https://nju-felix.github.io/father-son-rc/#VL) · [VR](https://nju-felix.github.io/father-son-rc/#VR) · [JL](https://nju-felix.github.io/father-son-rc/#JL) · [JR](https://nju-felix.github.io/father-son-rc/#JR) · [QL](https://nju-felix.github.io/father-son-rc/#QL) · [QR](https://nju-felix.github.io/father-son-rc/#QR)

U、J 和 Ø3 斜杆同层。V 压住 U 与杆前端，Q 同时覆盖斜杆后端、J 和下横杆。试合接触面后压合固化。

**检查**　核对实际木厚与杆径，不能靠加厚胶层填补架空。加载后检查剥离、松动和回弹。

### 腹脊和木滑靴

[B0](https://nju-felix.github.io/father-son-rc/#B0) · [B1](https://nju-felix.github.io/father-son-rc/#B1) · [GL](https://nju-felix.github.io/father-son-rc/#GL) · [GR](https://nju-felix.github.io/father-son-rc/#GR) · [D0](https://nju-felix.github.io/father-son-rc/#D0) · [D1](https://nju-felix.github.io/father-son-rc/#D1)

B0 沿翼底中线竖直胶接，GL、GR 分贴两侧加强。B1 居中贴于腹脊平底，D0、D1 在下方前后平接。

**检查**　保持滑靴平直，检查落地受力方向的接缝，不得与前座、横杆接头相撞。

<!-- /methods -->

## 五　称重与验证边界

- **已称**　四颗磁铁共 3.6 g。合页秤显 0 g，需多只合称后折算。标称 5 g 的一块配重实称 4.9 g，未安排装机。
- **估算**　电池中心 X137 时，原 48 项约 588.3 g、重心 X186.4。仅加四颗磁铁约 591.9 g、X186.2。托台、合页、胶、线夹、护套、舵机座等新增重量待核。称整套时不要重复计入磁铁或原预算。完工后断电、合盖、按实际装机状态复称重心。
- **模型校核**　按 1° 步长检查 0° 至 90° 的舱盖运动和电池外廓。电池中心在 X125、137、159 时，五条中心线除 P0、SL、SR 的预留过板段外未发现穿过实体的情况。插头、真实导线及弯曲半径、软护套、胶层、背衬和紧固件尚未做实物干涉检查。线径、胶带宽度和护套只为看清走法。
- **下一步**　记录插头外廓、废板试孔、绑带与端子净空、合页折装及抗振结果，填回[试验记录](../docs/log.md)。本次未实飞。成人负责刀具、电气与动力。不能直接拆去动力件手抛，不能手持带桨试车。
