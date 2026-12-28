// R7. One installation record per permanent station. Keep cut sizes distinct
// from axis-aligned mesh bounds (sloping panels, moving parts and bundles).
export const site='https://nju-felix.github.io/father-son-rc/'
export const book=site+'DD01-v04-fit.pdf'
export const rodBook=site+'DD01-v04-rods.pdf'
export const woodBook=site+'DD01-R7-wood-A4.pdf'
export const closeups=[
 {title:'碳杆接头特写',url:site+'closeups/#carbon',
  ids:'UL UR VL VR YL YR JL JR QL QR RT RB'.split(' '),steps:['2.4','2.5','5.3','5.4','5.5']},
 {title:'防火墙特写',url:site+'closeups/#firewall',
  ids:'can mount P0 PL PR UL UR VL VR ESC'.split(' '),steps:['4.1','4.5','7.1','7.2','9.1']}
]
export const cards={}
function group(ids,page,steps,basis,size,mount,check){
 for(const id of ids.split(' ')){
  if(cards[id])throw Error('重复安装卡 '+id)
  cards[id]={page,steps:steps.split(' '),basis,size,mount,check}
 }
}
const plan='设计',mock='占位',trial='试件',piece='随件'
group('can',2,'4.5 9.1 9.3',mock,'Ø28 × 24','轴心 Y0、Z22。用原配螺钉锁固定端，三相引线向舱内。','拆桨，核实螺钉有效伸入量，不能触及绕组。')
group('P0',2,'4.5 7.2',plan,'50 × 50 × 3','背面贴 A 的 50×5 端面用泡沫胶，接 P、U 木端用 AB。','轴心距顶 22、两侧各 25。按支架转孔，避开翼板、木端和线。')
group('mount',2,'4.5 9.1',mock,'Ø30 × 3','安装架贴 P0 前侧，用匹配穿板件、垫片和防松件锁紧。','实量孔距、螺母与线束突出量。X8 前方空间要够。')
group('PROP',2,'11.3',mock,'6040 · Ø152.4','纸盘中心 X−42、Y0、Z22。真实桨留到动力检查另行确认。','随轴心试纸盘，量低头、侧倾及软地净空。地检拆桨。')
group('head',2,'9.1',piece,'端盖 Ø24 × 2 示意','随电机保留。端盖与桨夹同轴，不另制、不粘、不拆。','确认手转无擦碰，端盖不当作安装支承。')
group('hub',2,'9.1 11.3',mock,'Ø10 × 8','桨夹位于端盖前，按原厂夹持方式匹配电机轴。','实测轴径、夹持长度与桨孔。不得按示意选购或钻孔。')
group('nut',2,'9.1 11.3',mock,'Ø10 × 4','桨帽位于桨前，按实际桨夹说明核对垫片与螺纹方向。','核实锁紧余量和同轴度。地检移开桨与松散件。')
group('PL PR',2,'7.1 7.2 7.5',plan,'60 × 19 × 3','立在翼顶 D21–24。窄边贴 A、外面贴舱壁用泡沫胶，前端接 P0 用 AB。','前齐 X0。右侧片上沿与前托台之间净高约 7−h。')
group('UL UR',3,'5.3 7.1',plan,'45 × 16 × 3','翼底 D9–25，泡沫胶贴 A。AB 接前墙、同侧斜杆和 V。','前端 X0，后端 X45。试靠斜杆端面，无翘角。')
group('VL VR',3,'5.4',plan,'60 × 27 × 3','翼底 D10–37，AB 贴同侧 U 和斜杆，悬空处不填胶。','比 U 向后伸 15，避开腹脊补片。盖下不垫胶带。')
group('YL YR',3,'2.4 2.5 5.4',plan,'Ø3 · 轴距 390.49','轴端 (X45,D20) 至 (X313,D304)。泡沫胶贴翼底，杆贴木用 AB。','毛坯约 401。两端按 U、J 实物平修，盖片贴实再粘。')
group('JL JR',3,'5.3 5.4',plan,'11.5 × 30 × 3','D292–322。泡沫胶贴翼底，后边靠 RB，前抵斜杆，AB 接木盖。','后边 X324.5。先量杆径和垫块实厚，不能垫起 Q。')
group('QL QR',3,'5.4',plan,'26 × 30 × 3','D292–322。AB 同时贴 J、斜杆末段和下横杆。','比 J 向前伸 8、向后伸 6.5。三处先干贴，不能垫带。')
group('RT RB',3,'2.4 5.3 5.5',plan,'Ø3 × 652 整根','上下轴线 X326 对正，各沿接触线用泡沫胶。下杆接木盖用 AB。','不挖槽。两端 D326。贴带避开木盖和跨杆线束。')
group('A',1,'1.2 1.4 1.5',plan,'840 × 484 × 5 外框','窄端中点定 X0，先标两面中线、X326、X464 和 X484。','含固定后缘至 X525。翼尖另向后伸 20。定位用 P1，裁板用 F1。')
group('FL FR',5,'8.3',plan,'225 × 94 × 5 外框','长斜边朝前。D415–420，泡沫胶只贴 205×5 底边，跨 A 和固定后缘。','X525–545 悬伸。外表面齐翼边，两片直立对称。')
group('K',5,'8.3',plan,'151 × 50 × 5 外框','缓坡朝前。泡沫胶贴底面 151×5，跨 A 和 T0，沿中线直立。','顶点 X488。底面不垫补强带，X525 收尾。')
group('EL ER',5,'8.1 8.2 8.5',plan,'309 × 61 × 5','仅舵面底退 5 至 X469。上棱 X464 顶面贴 20 宽纤维带，两边各搭 10。','D69–378，内外端各留 1。整条铰线无胶液，活动无卡滞。')
group('TL TR',5,'5.1 5.2 8.3',plan,'41 × 41 × 5','X484 端面泡沫胶平接 A。上下短带试位 D385–405，留出翼尖根部。','内边 D379。距舵端 1，外边 D420 齐翼。')
group('T0',5,'5.1 5.2',plan,'136 × 41 × 5','前端 136×5 用泡沫胶平接 A。补强短带试位 D23–43，避开 K。','Y±68，左右各离舵端 1。与两端固定后缘齐尾。')
group('B0',3,'6.1 6.2',plan,'314 × 68.5 × 5 外框','上窄面 314×5 用泡沫胶贴 A 翼底，短坡朝前，平底 X6–206。','后尖 X314 至 RB 前缘 10.5。直角块校正，不扭曲。')
group('GL GR',3,'6.3',plan,'185 × 24 × 5 外框','长边贴翼底，内面靠 B0，同批泡沫胶薄涂。短边 X30–175 朝下。','合宽 15，距前承座内边各 1.5。两件镜像。')
group('B1',3,'6.4',plan,'200 × 24 × 5','上面中间 200×5 用泡沫胶接 B0 平底。下接 D0、D1。','X6–206，两侧各伸出腹脊 9.5，平压固化。')
group('D0 D1',3,'6.5',plan,'100 × 22 × 3','X106 端面对接用 AB，固化后大面用泡沫胶贴 B1 底部。','沿中线，两侧各露出 B1 的 1。接缝平齐，最低 Z−79。')
group('C',4,'4.4 10.5',plan,'斜长 56.73 × 58 × 5','横跨两壁，内面两侧各 5 贴斜边。可拆先试带，确认封盖才用泡沫胶。','内面水平投影 37、高差 43。先检修接收机和插头，勿粘住 H。')
group('SL SR',4,'4.4 7.5',plan,'312 × 43 × 5 外框','底边 312×5 贴 A，内面贴 P 用泡沫胶。直端齐 X0，用 48 内撑。','出线试位 X280，距底 14.5。用带护套插头试穿，禁止照点钻。')
group('H',6,'10.1 10.2 10.3',plan,'275 × 58 × 5','四窗端向前。左上贴合页，右下装磁铁。前后两站 X60、230。','底 Z45.5。六窗净空，留意后窗与报警器。磁吸只锁盖。')
group('W0 W1',7,'4.2 7.3 7.4',plan,'75 × 38 × 3','X145 端面薄涂 AB 对接。实测两带能独立承力后，泡沫胶贴翼顶。','全长 150，左右各余 5。距电调仅 4，禁止压住绑带。')
group('BAT',7,'4.2 10.4 11.2',mock,'106 × 35 × 27','防滑垫加两道可拆带。用等重假块从 X137 试摆，壳体两端为中心 ±53。','试最前、最后、抽换、合盖和走线。电池中心与整机重心分开记录。')
group('XT60',7,'4.2 10.4',mock,'30 × 16 × 10','主头接电调，握壳插拔。可提起的试位 Y−7，勿与平衡头混接。','示例上下各余 1.5。带热缩、护套与实际弯线试合盖，不压电芯。')
group('ESC',2,'4.1 9.1 9.3',mock,'58 × 26 × 16','X8–66，防滑垫配可拆带。三相向前，主电源向电池，三芯沿左壁至 CH3。','前隙 8 减安装件突出量，后隙 4。散热片、线弯和插拔区留空。')
group('RX',8,'4.3 9.2 10.5',mock,'48 × 27 × 15','端口朝前。薄魔术贴试位 X254–286、Y±8，加保险带。避开天线。','插头暂至 X231。查斜盖后端间隙和拔插路径，再决定封盖。')
group('seatL seatR',5,'2.1 8.4',trial,'前脚 8×6，整片 8×18','前底分两脚，留 6 宽线口。木层用 AB，脚底贴 PP 用泡沫胶。','前 X331–339，后 X363–371。先量耳距耳高，复核前螺钉不入线口。')
group('servoL servoR',5,'4.3 8.4 9.5',mock,'23 × 12 × 22','机壳中心 X351、D223.5。两耳螺钉锁木座，机壳不粘。','机壳与前后座名义各余 0.5。实测耳孔、插头、螺长和离翼高度。')
group('armL armR',5,'8.4 9.5',mock,'轴心示意 X357','拆桨并隔离电机三相，空载回中，断电后装臂、锁中心螺钉。','按花键与实际孔距配臂，中立接近垂直拉杆。检查全行程。')
group('hornL hornR',5,'8.5 9.5',mock,'底边 X470–484','舵角和背板夹紧舵面，D223.5 对准同侧拉杆。先试抗拔。','X475 为连接点示意。底孔按实物转印，避开倒角和铰链带。')
group('linkL linkR',5,'8.5 9.5',mock,'孔间水平投影 118','摆臂与舵角之间用钢丝及快调器机械连接。防脱且可转动。','量实际两孔距、线径、弯头和调节余量。勿按 118 直接截断。')
group('HF HR',6,'3.4 10.2',trial,'合页展开 25×11','上叶贴 H 顶面，泡沫胶需先试。平贴区沿 X 宽 11，伸入盖内至 11.3。','先摆上叶与短带，轴孔免胶。距蓝线仅 0.7，按实物加宽留白。')
group('HFb HRb',6,'3.4 10.2',trial,'同一合页下叶','下叶贴 SL 外侧 Y−29。泡沫胶只涂实际平贴处，短带避开轴。','扣掉盖厚及轴偏置后约 11×6.3 贴合。先在试片上做剥离检查。')
group('HFp HRp',6,'10.1 10.2',piece,'销 Ø1 × 11.3 示意','同一副合页的转轴，随件保留，前后轴心 Y−30.2、Z51.7。','两轴沿 X 共线，孔与节间免胶。开到 90° 无卡滞再锁盖。')
group('BF BR',6,'2.3 3.5 10.3',trial,'台 16×14，背 20×14','双 10×10 直角撑贴台底和背板。木接木用 AB，贴右壁用泡沫胶。','每站实测吸合总厚 h，台面 Z45.5−h。前台与右侧片试留 7−h。')
group('MF MR',6,'3.5 10.3',trial,'Ø10 × 2 待量','盖底距右边 12，背面用兼容泡沫胶试贴 PP，跨带压住两端。','先标吸合面，配对测厚。开关 20 次无起皮，脱落立即收好。')
group('MFb MRb',6,'3.5 10.3',trial,'Ø10 × 2 待量','台面 Y+17。背面用相容 AB 胶贴木，包带翻下压台板两侧。','核对极性与圆心。吸合面不粘死，不靠磁铁固定电池。')
group('padMF padMR padMFb padMRb',6,'3.5 10.3',piece,'每面 0.35 等效','模型把每对胶与包带合厚 0.7 分摊显示。实物包带试宽 8，不另切垫圈。','前后分别量包好后整对厚度，不重复叠加。避开贴壁面、气窗。')
group('strap00 strap01 strap02 strap10 strap11 strap12',7,'4.2 7.3 10.4',trial,'带宽 10 试摆','三段画法代表一道闭合带。总共两道，在 X120、166 绕假块及托板试合。','按实际周长和搭扣量长度。不能独立锚固、垫高木板或压线就停。')
group('heat0 heat1 heat2 heat3 heat4 heat5',2,'9.1',piece,'每片 4 × 24 × 1.5 示意','电调自带散热区，X14 起间距 9。按实物保留，不另做木片。','散热面至 Z20 为模型值。绑带、胶和电线都不要挡散热。')
group('pin0 pin1 pin2 pin3 pin4 pin5',8,'9.2 9.4 9.5',piece,'三针列 · 间距示意','端面朝机头。按接收机丝印核 S、+、−，握壳断电插拔，禁止涂胶。','CH1 右、CH2 左、CH3 电调为试接。CH4–6 预留。拆桨验证混控。')
group('BB',7,'4.2 9.2 10.4',mock,'板 38 × 22 × 1.5','绝缘后以 5 宽可拆带限位，蜂鸣孔向上。带子避开按键、焊点和显示窗。','元件顶 Z42，合盖余 3.5。实量带插头尺寸，检查后窗与声孔。')
group('BBtray',7,'4.2 9.2',trial,'38 × 23.5 × 3','底面 Z26，沿 38 长边 AB 胶直角接背板。两片绝缘垫前沿距板头 4、23。','垫片各 11×17×1。假块后端到托板留量随电池位置而变。')
group('BBrail',7,'4.2 9.2',trial,'38 × 16 × 3','背板贴 41 内壁，薄魔术贴合厚试取 1.5，保险带两端各向外伸 8。','背板下边与托板下边齐。先验抗剥离和拆装，不压住出线。')
group('BBlead',8,'9.2 10.4',mock,'四孔头 10×12×6','仅接 3S 平衡头。两夹 X130、176，左偏 20，夹间留可解松弯。','示例路径 156，按绳实量。核对负极与逐节抽头，不按线色盲插。')

// Add cutting and dry-fit jobs to the installation steps listed on each wood card.
const baseWood='P0 PL PR UL UR VL VR JL JR QL QR D0 D1 W0 W1 BF BR'
const trialWood='seatL seatR BBtray BBrail'
const sawSteps=['2.1','2.2','2.3']
const woodSheets=[
 {name:'A 六张切齐',ids:baseWood+' '+trialWood,extra:[...sawSteps,'3.3','4.1','4.3']},
 {name:'核尺勿重复切',ids:trialWood,extra:['4.3']},
 {name:'B 前六张',ids:baseWood+' seatL seatR',extra:[...sawSteps,'3.3','4.1']},
 {name:'B 第七张与试锯',ids:trialWood,extra:[...sawSteps,'4.3']}
].map(({name,ids,extra},i)=>{
 const page=i+1,parts=ids.split(' ')
 return {title:'木板切割图 '+page+' · '+name,parts,
  steps:new Set([...extra,...parts.flatMap(id=>cards[id].steps)]),
  url:woodBook+'#page='+page,image:site+'DD01-R7-wood-'+page+'.png'}
})
// Temporary stock option. The in-flight assembly still shows the complete R7 cover.
woodSheets.unshift({
 title:'木图 C · 暂缓磁吸盖 43 片', parts:(baseWood+' '+trialWood).split(' ').filter(k=>k!=='BF'&&k!=='BR'),
 steps:new Set(sawSteps),url:site+'DD01-R7-wood-C.pdf',image:site+'DD01-R7-wood-C.png'
})
export const woodForStep=key=>woodSheets.filter(sheet=>sheet.steps.has(key))
// Mobile PDF viewers may ignore page fragments. Offer the exact single-page image too.
export function woodLinks(key){
 return woodForStep(key).map(s=>'<div class="woodLinks"><a href="'+s.url+'" target="_blank" rel="noopener">'+s.title+' ↗</a>'+
  '<a href="'+s.image+'" target="_blank" rel="noopener" aria-label="查看单页图，'+s.title+'">单页图 ↗</a></div>').join('')
}

export function fitFor(station){
 const data=cards[station.id]
 if(!data)throw Error('缺少安装数据 '+station.id)
 return {...data,index:9+Math.floor((Number(station.num)-1)/8)}
}
export function fitPanel(s){
 const f=fitFor(s)
 return '<details class="fitCard"><summary>量尺与固定 · '+f.basis+' · 图 '+f.page+'</summary>'+
 '<b>'+s.num+' '+s.title+'　'+f.size+' mm</b><p>'+f.mount+'</p><p class="fitCheck">'+f.check+'</p>'+
 '<div><a href="#place-'+s.num+'">定位 '+s.num+'</a>'+
 f.steps.map(k=>'<a href="#build-'+k.replace('.','-')+'">步骤 '+k+'</a>').join('')+
 (['RT','RB','YL','YR'].includes(s.id)?'<a href="'+rodBook+'" target="_blank" rel="noopener">碳杆下料与量规 ↗</a>':'')+
 [...woodSheets.filter(sht=>sht.parts.includes(s.id)),...closeups.filter(c=>c.ids.includes(s.id))].map(c=>'<a href="'+c.url+'" target="_blank" rel="noopener">'+c.title+' ↗</a>').join('')+
 '<a href="'+book+'#page='+f.page+'" target="_blank" rel="noopener">局部图 '+f.page+' ↗</a>'+
 '<a href="'+book+'#page='+f.index+'" target="_blank" rel="noopener">明细 '+f.index+' ↗</a></div></details>'
}

// Steps without a primary part (counting, proving tools or closing the log)
// still need a drawing. Keep references in one place for print, web and Markdown.
const general={
 '1.1':[1],'1.2':[1],'1.3':[5],'1.4':[1,3,5],'1.5':[1],
 '2.1':[6,7],'2.2':[2,3,7],'2.3':[3,6],'2.4':[21,3],'2.5':[21,3],
 '3.1':[1],'3.2':[5],'3.3':[3],'3.4':[5,6],'3.5':[6],
 '5.2':[5],'6.1':[3],'7.1':[2],'10.1':[6],'11.1':[1],'11.2':[7],'11.4':[8],'11.5':[1]
}
export function pagesFor(key){
 return general[key]||[...new Set(Object.values(cards).filter(c=>c.steps.includes(key)).map(c=>c.page))].sort()
}
export const titles=['','图例和校准','机头与防火墙','翼底与滑靴','舱壁与斜盖','舵机与后缘','合页与磁吸','托板与报警器','插头与走线']
titles[21]='碳杆下料与量规'
