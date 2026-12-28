import {pagesFor,titles,book,rodBook,closeups,woodForStep} from './fit.js'
// Keep the printed chapter.step identifiers. Each row gives a goal and a default illustration.
// Supplementary links cover jobs which span a pair of parts or more than one reference.
import {lessons} from './steps.js'
import {linkText} from './step-links.js'
import {byId} from './station-list.js'

const guideRows=[
 [
  ['把 17 件 PP 裁件分成 5 组，给每件贴上可揭纸签。','sheet','今天先做 1.1–1.3，约 35 分钟。只编号、画线、试拼，不涂胶，不倒角。'],
  ['给主翼定一个共同的量尺起点，标明上、下和左、右。','axis','站在宽后缘一侧，面朝窄机头。后面每个 X 都从机头中点往后量。'],
  ['把 3 块固定后缘和 2 片活动舵面放对位置，五块尾端齐平。','tail','只试摆，放好后拍一张俯视照。做到这里可以收工，先把散件装回袋子。'],
  ['把上、下横杆、舱壁、托板和翼底垫块位置标在同一套基准线上。','marks','点图上「翻到翼底」看垫块。翼底 U 从 X0 到 45，距中线 9–25。J 从 X313 到 324.5，距中线 292–322。只画线，翻面后不要换左右名。'],
  ['得到裁后净重，留下足够的余料做不同材料的试件。','sheet','按图上 5 组核对。可在本步记录里写下分组重量。整板原重不参与求和。']
 ],[
  ['暂缓磁吸盖选木图 C，先量切缝。含托台再选 A 或 B。','bond-QL','C2 橙线处只有 1.5。看木图 4 的试切方法，切缝要加上修边余量。三套只做一套。'],
  ['核对前三张。C 共 29 片，A 共 26 片，B 共 25 片。','bond-P0wood','W0 和 W1 是电池托板，两块都保留。P0 等 4.5 用实物转印再钻孔。'],
  ['保留两侧舵机木座和报警器托架。C 共 43 片，A 或 B 共 51 片。','bond-QR','选 C 时暂缓 04、44 两套托台的台板、背板和四个三角撑。V、Q 木盖片仍要切。'],
  ['备好两根完整横杆和两段可精修的斜杆毛坯。','bond-RB','先确认锯掉的短端够做试件。成人做好碳粉防护。'],
  ['左右斜杆都能自然抵住 U、J，木盖能压平。','bond-YLFore','只修杆端，不上胶。右侧也逐根试，不照搬左侧长度。']
 ],[
  ['把做过的 PP 试胶结果和两种胶的固化条件记清楚。','bond-T0','PP 试胶已做。先看原试片和记录，已验证的同条件试验不用重做。'],
  ['确认 5 mm 窄边接缝是否需要上下跨带加强。','bond-T0-tape','如果之前已按这两种做法比较，直接复核结果。只试过大面粘贴时，还需补测窄边。'],
  ['分别确认木贴 PP、碳杆贴 PP、木贴木和木贴杆的强度。','bond-VL','PP 对 PP 的试胶结果不能代替这四种接头。'],
  ['在废料上验证舵面能活动，舱盖能打开到 90°。','bevel','只削废条，正式舵面留到 8.1。舱盖另做直角试件。'],
  ['验证磁铁、木托台和假舱壁反复开合后仍然牢固。','bond-BFwood','先核对备用磁铁。只够正式件时先别粘死，试验未通过不要装正式托台。']
 ],[
  ['确认电机安装螺母、电调和三组线能同时放下。','bond-ESC','从这里开始把实物摆到一起。全程拆桨、断电，不固定。'],
  ['找到电池能安全移动、绑紧、拔头和合盖的范围。','alarm-gap','电池用假块。报警器先用纸盒代替，实量接头最低处和线长。后移方案低位先停在 X149，切勿强推到 X159。'],
  ['确认接收机端子朝前，左右舵机线都能接到位。','control-2','用实物插头试空间，预留木座前脚、报警器和两只手拔头的位置。'],
  ['让两根舵机线都能穿过各自舱壁，移动时不磨线。','leadL-0','先在同厚废板上开孔并试穿，再决定正式孔位。'],
  ['按实物确定防火墙的螺栓孔与安全过线路径。','bond-motor','钻孔前取下电机和电子件。打孔、修边后重新干摆。']
 ],[
  ['将 T0、TL、TR 三块固定后缘平接到主翼。','bond-T0','从这一步才开始给飞机上胶。先确认第 3 章相应试件通过、第 4 章通路已核实。'],
  ['依据窄边试验决定是否补强，保留立板落脚区。','bond-T0-tape','若决定不贴，记录依据后继续。贴带需等接缝完全固化。'],
  ['装好翼底横杆 RB 和四个木垫块，使接头等高。','bond-RB','先找翼底。J 的后沿在 X324.5，贴住横杆前侧。'],
  ['让左右斜杆通过四块盖片与前后端木件可靠连接。','bond-QL','先试盖后上胶。贴 PP 用试验通过的泡沫胶，木与杆、木与木用相容 AB 胶。'],
  ['使翼顶 RT 与翼底 RB 对齐，机翼没有扭曲。','bond-RT','等翼底完全固化再翻面。舵机线将从杆上方跨过。']
 ],[
  ['架平主翼，找出 B0 的前端和竖直位置。','bond-B0','干摆。短斜边朝机头，别把滑靴托底 B1 当作腹脊。'],
  ['让 B0 沿机腹中线站直，等胶完全固化。','bond-B0-join'],
  ['两侧补片都要同时贴住腹脊和主翼底面。','bond-GLwing','每片有两个胶面。左右一起扶正，避免单侧把腹脊拉歪。'],
  ['把 B1 居中贴在腹脊底部，为滑靴留一块平面。','bond-B1'],
  ['把两段木滑靴接成平整的耐磨底面。','bond-Djoin','木对木先用 AB 胶。固化后再把木件贴到 PP 托底。']
 ],[
  ['干摆防火墙，四个木端面都能贴实，孔位不干涉。','bond-P0wood'],
  ['把前座固定在中轴上，给电机留下可拆的螺栓孔。','bond-P0','防火墙分别接触 PP 和木头，分开看两处涂胶面。'],
  ['证明两道带都能独立锁住假电池，再接长托板。','bond-Wjoin','绑带锚点需实物验证，先试穿再粘。不能用舱盖磁铁代替绑带。'],
  ['把托板平贴到翼面，保持绑带可拆和电池可调。','bond-W0'],
  ['让两舱壁保持平行和 48 mm 净宽，保留舱顶检修口。','bond-SL','两侧要分别检查壁底和前段内壁。H、C 暂不安装。']
 ],[
  ['只削掉两片活动舵面前下角，保留完整的前上棱。','bevel','先用废条练习，确认上下方向再动正式件。成人用刀。'],
  ['让两片活动舵面绕顶面胶带自由上下转动。','bond-EL','只贴顶面。不要把第 5 章固定接缝的双面贴法用在这里。'],
  ['让两翼尖和中央折片竖直，活动舵面不碰立板。','bond-FL'],
  ['用自测尺寸制作左右木座，舵机能拆卸，螺钉不穿翼。','part-02-stack','第 2 页每侧 13 片是示例，先量耳下高、木厚和插头。摆臂等第 9.5 步回中后再装。'],
  ['试好舵角位置和连杆方向，暂时不截定钢丝。','bond-hornL','先看舵角背板，再看钢丝两端连接。']
 ],[
  ['固定电机和电调，保留主头插拔及散热空间。','bond-motor','从这里到地面验收都不装真桨。'],
  ['装好接收机并确认 CH3 供电、信号和负极。','control-2','选装报警器时先完成接收机检修测试，再按托架、左壁、平衡线的顺序试装。检查盖底、散热和合盖听音。'],
  ['让三相线安全通过防火墙，线束受力不传到插头。','phase-0','只整理走线。后续舵机回中时三相线必须断开并分别绝缘。'],
  ['把右舵机接到 CH1、左舵机接到 CH2，两路线互相独立。','leadR-0','断电插拔。先核对延长线方向和每芯极性，再穿壁、跨杆、固定。'],
  ['完成无桨回中、安装摆臂和连杆，逐一验证四个操纵方向。','bond-servoL','成人先看下方遥控设置和回中图解。断开并分别绝缘电机三相线。回中断电后再拧摆臂。']
 ],[
  ['将两只合页轴对齐，确认舱盖能完整打开。','hatch-HF-90'],
  ['将舱盖左侧固定成转轴，开合顺畅又不脱胶。','bond-HF','塑料合页和整条胶带选一种通过同厚试件的做法。'],
  ['让两个托台分别适配前后磁铁的实际吸合厚度。','bond-BFwood','木图 C 暂缓此项，保留胶面。恢复制作时先验证试件，量总厚，标极性，再贴台板。'],
  ['能安全地拔线、移开电池和重新合盖。','alarm-lead','用假件演练。先移开插头，再解两条绑带。'],
  ['确认还能修插头和接收机，再决定怎样固定 C。','bond-CL','先临时扣住，不要把活动盖 H 粘到 C。']
 ],[
  ['复核结构，得到包含全部新增件的装机重量。','bond-QR','称量包含报警器、托架、舵机木座和新增线材的实际整机，分项避免重复。'],
  ['用两支承实测重心，检查前后位置与左右平衡。','balance','试摆滑杆只作估算。使用等重惰性件复原拆下器材的质量和位置。'],
  ['用纸盘实测滑靴接地、低头和侧倾时的最小净距。','clearance','图中桨盘只示意扫掠范围。保持断电，使用纸盘。'],
  ['在无桨地面条件下验证舵向、回中和失控保护。','throws','仅成人操作。模型的偏转值不能当作实机设定。'],
  ['存好照片、数据和未通过项目，结束这一轮地面检查。','whole','完成清单不代表具备飞行条件。先复核结构和动力测试方案。']
 ]
]
const extra={
 '1.3':'bond-ER','1.4':'place-top place-bottom bond-UL bond-JL bond-SR','2.2':'bond-UR bond-JL bond-W0 bond-W1',
 '2.3':'bond-D0 bond-D1 bond-VL bond-PR bond-QR bond-BFwood bond-BRwood','2.5':'bond-VL bond-VR bond-QL',
 '3.4':'bond-ER','3.5':'bond-BRwood bond-BR bond-MR bond-MRb',
 '4.2':'alarm alarm-lead alarm-plug','4.3':'part-02-port part-03-port alarm-wall',
 '4.5':'bond-P0wood','5.3':'bond-QL bond-QR','5.4':'bond-YLFore bond-YRFore bond-YLAft bond-YRAft',
 '6.1':'bond-B1','7.1':'bond-PL bond-PR bond-UL bond-UR',
 '8.4':'part-02-stack part-02-port part-02-foot part-02-depth part-02-ear part-03-stack part-03-port part-03-foot part-03-depth part-03-ear',
 '9.2':'alarm-plug alarm-gap','9.4':'leadR-5 part-02-port part-03-port',
 '9.5':'part-02-arm part-03-arm plug-rx1 plug-rx2','10.1':'hatch-MF-0 hatch-MR-0',
 '10.4':'alarm-lead','11.1':'bond-BR alarm-wall','11.2':'balance','11.3':'clearance','11.4':'throws'
}
const bench={
 '2.1':'map','2.2':'nose','2.3':'shelf','2.5':'nodes','3.5':'shelf','5.4':'nodes','6.5':'long','7.2':'nose',
 '7.3':'long','8.4':'seat','9.2':'power','9.5':'pilot mix power throw','10.3':'shelf','11.4':'throw'
}
const topics={pilot:'遥控按键',cut:'木件排样',map:'木件总图',shelf:'托台尺寸',nose:'前座木件',long:'托板与滑靴',nodes:'碳杆接头',seat:'木座量法',power:'通电回中',mix:'飞翼混控',throw:'舵向检查'}
const workshop={'3.5':3,'1.2':1,'1.3':1,'1.4':1,'4.1':4,'4.2':4,'4.3':4,'9.1':4,'10.3':3}
const site='https://nju-felix.github.io/father-son-rc/'
export function detailTitle(id){
 const special={'place-top':'翼顶定位','place-bottom':'翼底定位',balance:'试摆重心',clearance:'桨盘净空',throws:'模拟舵向',whole:'整机'}
 if(special[id])return special[id]
 if(id.startsWith('part-')){
  const [,n,k]=id.split('-')
  return (n==='02'?'左座':'右座')+' · '+({stack:'叠片',port:'线口',foot:'贴翼',depth:'螺钉',ear:'锁耳',arm:'摆臂'})[k]
 }
 return linkText(id)
}
export const jobs=lessons.flatMap((ch,c)=>ch.items.map((s,j)=>{
 const key=(c+1)+'.'+(j+1)
 const [goal,scene,hint]=guideRows[c][j]
 const refs=[...new Set([...s.links,...(extra[key]?.split(' ')||[])])]
 const links=(bench[key]?.split(' ')||[]).map(id=>[topics[id],site+'DD01-v04-bench.html#'+id])
 for(const page of pagesFor(key))links.push(['R7 图 '+page+' · '+titles[page],book+'#page='+page])
 if(closeups[0].steps.includes(key))links.push(['碳杆量规 · 3 页',rodBook])
 for(const view of closeups)if(view.steps.includes(key))links.push([view.title,view.url])
 if(key==='1.4')links.push(['涂装与留白 · A4 拼接',site+'DD01-v04-paint-A4.pdf'])
 if(['4.2','7.3','7.4'].includes(key))links.push(['托板原尺寸定位',site+'DD01-v04-paint-A4.pdf#page=5'])
 if(workshop[key])links.push(['操作图 0'+workshop[key],site+'DD01-v04-workshop.pdf#page='+workshop[key]])
 return {...s,chapter:c+1,step:j+1,goal,scene,hint,key,refs,links,hash:'build-'+(c+1)+'-'+(j+1)}
}))
// Printed and Markdown instructions use the same fitting references.
export function installationLinks(job){
 const cuts=woodForStep(job.key).map(s=>[s.title,s.url])
 return cuts.concat(job.links.filter(([,url])=>url.startsWith(book+'#')||url===rodBook||closeups.some(c=>url===c.url)))
}
export const bins=[
 ['主翼','A'],['后缘','TL EL T0 ER TR'],['立片','FL FR K'],['机舱','SL SR H C'],['机腹','B0 B1 GL GR']
].map(([title,s])=>({title,ids:s.split(' ')}))
export const pp= bins.flatMap(b=>b.ids)
export const partName=id=>byId[id].short
