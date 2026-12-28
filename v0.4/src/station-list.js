// Permanent callout numbers. Do not derive them from mesh/export order.
import {alarmIds,alarmNames} from './alarm-spec.js'
import {parts,groups} from './details.js'
import {bonds,forPart} from './bonds.js'

const order=`
can seatL seatR BF
P0 mount PROP nut
head hub PL PR
UL UR VL VR
YL YR JL JR
QL QR RT RB
A FL FR K
EL ER TL TR
T0 B0 GL GR
B1 D0 D1 C
SL SR H BR
W0 W1 BAT XT60
ESC RX servoL servoR
armL armR hornL hornR
linkL linkR HF HR
HFb HRb HFp HRp
MF MR MFb MRb
padMF padMR padMFb padMRb
strap00 strap01 strap02 strap10
strap11 strap12 heat0 heat1
heat2 heat3 heat4 heat5
pin0 pin1 pin2 pin3 pin4 pin5`.trim().split(/\s+/)
export const woods='P0 PL PR UL UR VL VR JL JR QL QR W0 W1 D0 D1 BF BR seatL seatR'.split(' ')
export const seatInfo={
 seatL:{title:'左舵机木座',group:5,material:'椴木试件',refs:['servoL','armL','linkL','A']},
 seatR:{title:'右舵机木座',group:5,material:'椴木试件',refs:['servoR','armR','linkR','A']}
}
const first={A:'T0',can:'motor',seatL:'servoL',seatR:'servoR',BF:'BFwood',BR:'BRwood',
 P0:'P0wood',H:'HF',SL:'SL',SR:'SR',C:'CL',B1:'B1',BAT:'BAT',RX:'RX',ESC:'ESC'}
const labels={can:'电机',seatL:'左舵机木座',seatR:'右舵机木座',BF:'前磁铁托台',BR:'后磁铁托台',PROP:'前桨',
 padMF:'前盖包带层',padMR:'后盖包带层',padMFb:'前台包带层',padMRb:'后台包带层',
 pin0:'右舵机插针',pin1:'左舵机插针',pin2:'电调插针',pin3:'预留针 4',pin4:'预留针 5',pin5:'预留针 6'}
export const stations=order.map((id,i)=>{
 const info=parts[id]||seatInfo[id]
 const anchor=seatInfo[id]?'servo'+id.at(-1):id
 const list=forPart(anchor)
 const joint=first[id]||list.find(b=>b.id===id)?.id||list[0].id
 if(!list.some(b=>b.id===joint))throw Error('Missing joint '+id)
 return {id,num:String(i+1).padStart(2,'0'),title:info.title,short:labels[id]||info.title.replace(' · ',''),anchor,wood:woods.includes(id),info,joint,list}
})
for(const [i,id] of alarmIds.entries()){
 const title=alarmNames[i],wood=i===1||i===2
 stations.push({id,num:String(91+i),title,short:title,anchor:id,wood,alarm:true,
  info:{title,group:4,material:wood?'椴木试件':'低压 BB 响 报警器 平衡头'},joint:'alarm',list:[]})
}
export const byId=Object.fromEntries(stations.map(s=>[s.id,s]))
if(new Set(order).size!==order.length||Object.keys(parts).some(k=>!byId[k])||bonds.some(b=>!stations.some(s=>s.list.includes(b))))throw Error('编号或接头遗漏')
export const sections=[
 ['all','全部零件'],['alarm','低压报警器'],['wood','椴木安装'],['controls','舵机和木座'],
 ...groups.flatMap((g,i)=>i===5?[]:[[String(i),g]])
]
export function filterStations(group,query){
 const word=query.trim().toLowerCase()
 return stations.filter(s=>{
  const {info,id,num,short,title}=s
  if(group==='alarm'&&!s.alarm||group==='wood'&&!s.wood||group==='controls'&&info.group!==5||/^\d+$/.test(group)&&info.group!==+group)return false
  return [id,num,short,title,info.material,groups[info.group],s.wood?'椴木 木板':'',s.joint].some(a=>a.toLowerCase().includes(word))
 })
}
export const woodNotes={
 P0:'50 × 50 × 3，背面齐 X0。上方两处 3 × 19 接 PL、PR，下方两处 16 × 3 接 UL、UR，用环氧 AB。中间 50 × 5 对主翼鼻端用泡沫胶。电机架用螺栓，轴心距顶 22，按实物核孔。',
 P:'60 × 19 × 3 竖装在 X0–60，距中线 21–24。底窄边贴主翼上表面、外侧大面贴同侧舱壁内面，试泡沫胶。3 × 19 前端贴 P0 用 AB。',
 U:'45 × 16 × 3 大面贴翼底，X0–45、距中线 9–25，用泡沫胶。前端对 P0、后端抵斜杆、底面与 V 重叠处用 AB。',
 V:'60 × 27 × 3，X0–60、距中线 10–37。朝翼的一面先试跨 U 和斜杆前段。对木、对碳杆重合处分别薄涂相容的 AB。悬空边不填胶。',
 J:'11.5 × 30 × 3，X313–324.5、距中线 292–322。大面用泡沫胶贴翼底，前端与斜杆、下表面与 Q 用 AB。与 RB 等高，别把胶堆到圆杆边。',
 Q:'26 × 30 × 3，X305–331、距中线 292–322。盖片向翼的一面要同时贴住垫块 J、斜杆 Y 和下横杆 RB。三处只在接触区薄涂 AB，盖下不垫带。',
 W:'75 × 38 × 3 各一块。W0 与 W1 在 X145 用 AB 平接，底大面试泡沫胶贴翼顶。先实测 X120、166 两条绑带的锚固与通道。绑带垫高木片时暂停。',
 D:'100 × 22 × 3 各一条。D0 与 D1 在 X106 用 AB 平接。固化后大面用泡沫胶居中贴 24 宽的 B1 下表面，两侧各露 1，朝地的一面要平。',
 B:'台板 16 × 14、背板 20 × 14、直角边 10 × 10 的三角撑两片，厚度按 3。五条木缝用 AB。贴右舱壁的 20 × 14 背面与 16 × 3 窄边齐平，试泡沫胶。包带后量吸合总厚再定高。'
}
export const mapJump=id=>({P0:'nose',P:'nose',U:'nodes',V:'nodes',J:'nodes',Q:'nodes',W:'long',D:'long',B:'shelf',s:'seat'})[id==='P0'?id:id[0]]
