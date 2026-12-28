// Airframe millimetres. Ranges describe the closed, un-deflected model.
// The placement line may be an axis or a glue edge, not the box centre.
import {stations} from './station-list.js'
import {parts} from './details.js'
const mm=v=>Math.round(v*1000)/1000
export const fmt=v=>String(mm(v)).replace('-','−')
export const lateral=v=>Math.abs(v)<.0005?'中线':(v<0?'左':'右')+fmt(Math.abs(v))
const mid=([a,b])=>mm((a+b)/2)
export const span=pair=>pair.map(fmt).join('～')
export const xspan=pair=>'X'+span(pair)
const names={RT:'上横碳杆',RB:'下横碳杆',YL:'左斜碳杆',YR:'右斜碳杆',H:'活动盖',B0:'腹脊',A:'主翼',BAT:'电池',RX:'接收机',ESC:'电调',BB:'报警器'}
export const panels=[
 ['top','翼顶','机舱、上横杆与舵机','bay RT servoL servoR','机舱居中，先画两条内壁线，再画外壁线。横杆从中线向左右各伸 326。舵机中心在横杆轴线后方 25。'],
 ['bottom','翼底','下横杆和两根斜杆','YL YR RB B0','翻面后飞机右侧在画面左边。两根斜杆各从前座 U 的后边连到后垫块 J 的前边。按实物修端面。'],
 ['cabin','机舱','翼顶电装与接头','ESC BAT BB RX','为看清位置暂隐舱盖。电调与接收机端子都要留出插拔空间。报警器和插头仍待实物试摆。'],
 ['controls','舵机','左右舵机与操纵机构','servoL servoR hornL hornR','舵机以机壳中心定位，输出轴在其后。先试木座和出线口，回中后再定钢丝长度。'],
 ['tail','后缘','后缘、舵口与立片','FL FR EL ER','两翼尖根部 X320–525，尾端再伸 20。活动舵面在 X464 铰接，固定后缘从 X484 平接。'],
 ['lid','舱盖','合页轴与磁吸中心','HFp MF HRp MR','前后两站 X60、230。磁铁中心距中线右 17，距右盖边 12。两处吸合厚度分别实测。'],
 ['foot','接头','翼底前后接头','UL UR QL QR','先摆 U、J 和斜杆，再盖 V、Q。Q 同时跨斜杆、J 和下横杆。'],
 ['nose','机头','动力与前座','P0 can PL PR','X0 在主翼窄端中点，向前为负值。电机与桨盘共用 Z22 轴线。拆桨断电试摆，孔位按实物核准。']
].map(([id,name,title,keys,hint])=>({id,name,title,keys:keys.split(' '),hint}))
const lookup={
 top:'A SL SR RT C',bottom:'RB YL YR B0 B1 D0 D1 GL GR',foot:'UL UR VL VR JL JR QL QR',
 nose:'can head hub PROP nut mount PL PR P0',controls:'servoL servoR seatL seatR linkL linkR hornL hornR armL armR',
 tail:'T0 TL TR FL FR EL ER K',lid:'H BF BR HF HR HFb HRb HFp HRp MF MR MFb MRb padMF padMR padMFb padMRb'
}
export const groupOf=id=>Object.keys(lookup).find(k=>lookup[k].split(' ').includes(id))||'cabin'
export const isBottom=p=>p==='foot'||p==='bottom'
export const getRow=num=>stations.find(s=>s.num===String(num).padStart(2,'0'))
export const accents=['#006d69','#9e4714','#274da2','#853978']
const n=[0,0,0]
const at=(x,y,z=2.5)=>[x,y,z]
export function rectangle([[x,X],[y,Y]],z){
 return [[x,y,z],[X,y,z],[X,Y,z],[x,Y,z],[x,y,z]]
}
export function placementRows(bounds,bat=137,alarmX=215){
 const all={}
 for(const s of stations){
  const k=s.id,side=k.endsWith('L')?-1:1
  const footY=side*223.5
  const seat=k==='seatL'||k==='seatR'
  let box=seat?[[331,371],[footY-9,footY+9],[2.5,17.5]]:bounds[k]
  if(!box)throw Error('缺少定位外廓 '+k)
  box=box.map(range=>range.map(mm))
  const [x,y,z]=box.map(mid),cx=xspan(box[0])
  const axis='X'+fmt(x)+' · '+lateral(y)
  const row=all[k]={id:k,num:s.num,name:names[k]||s.short,box,anchor:[x,y,z],kind:'外廓中心',short:axis,
   note:parts[k]?.note||'',paths:[rectangle(box,z)],group:groupOf(k)}
  const set=(kind,anchor,short,paths,note)=>Object.assign(row,{kind,anchor,short,paths,note:note||row.note})
  const line=(a,b)=>[[a,b]]
  if(k==='A')set('机头中点',n,'X0 · 中线',line(n,[484,0,0]))
  if(k==='P0')set('翼鼻贴合面轴心',[0,0,22],'X0 · Z22',line([0,-25,22],[0,25,22]))
  if(/^R[TB]$/.test(k))set('横杆轴线',[326,0,z],'X326 · 左右各326',line([326,-326,z],[326,326,z]))
  if(/^Y[LR]$/.test(k))set('斜杆轴线中点',[179,side*162,-4],'X45 → X313',
   line([45,side*20,-4],[313,side*304,-4]),'两端从中线往'+(side<0?'左':'右')+'量。前端 X45、偏 20，后端 X313、偏 304。中心线约 390.49。按 U、J 实物修端，不按外廓长度截杆。')
  if(/^S[LR]$/.test(k))set('内壁底边中点',at(156,side*24),'X0～312 · '+lateral(side*24),[rectangle(box,2.5)],'长底边沿 X0–312，内壁距中线 24，外壁 29。两壁净距 48，外宽 58。斜坡从 X275 起。')
  if(k==='B0')set('贴翼边中点',[157,0,-2.5],'X0～314 · 中线',line([0,0,-2.5],[314,0,-2.5]))
  if(k==='C')set('斜坡前端',[275,0,45.5],'X275 → X312',[-29,29].map(v=>[[275,v,45.5],[312,v,2.5]]))
  if(/^F[LR]$/.test(k))set('翼尖贴合线中点',at(422.5,side*417.5),'X320～525',line(at(320,side*417.5),at(525,side*417.5)))
  if(k==='K')set('贴翼边中点',at(449.5,0),'X374～525 · 中线',line(at(374,0),at(525,0)))
  if(/^E[LR]$/.test(k))set('上表面铰线中点',at(464,footY),'X464 · '+lateral(footY),line(at(464,69*side),at(464,378*side)))
  if(/^T[LR0]$/.test(k))set('前边中点',[484,y,0],'X484 · '+lateral(y),line([484,box[1][0],0],[484,box[1][1],0]))
  if(/^servo/.test(k))set('机壳中心',[x,y,z],axis,[rectangle(box,2.5)],'从 X0 向后量 351，再从中线向'+(side===-1?'左':'右')+'量 223.5。机壳前后 X339.5–362.5，输出轴示意 X357。先实量安装耳和线头，机壳不直接涂胶。')
  if(seat)set('前后座中间基准',at(351,footY),'X335 / 367',[
    ...[-9,3].map(v=>rectangle([[331,339],[footY+v,footY+v+6]],2.5)),
    rectangle([[363,371],box[1]],2.5)],
   '木座示例，前座中心 X335、后座 X367。轮廓标实际贴翼的三处足印。前脚中间净宽 6，示例高 9，禁胶。按实测耳距和板厚复核，避免 X334 附近压线。')
  if(k==='B1')row.paths=[rectangle([[6,206],[-2.5,2.5]],-71),rectangle(box,-76)]
  if(/^D[01]$/.test(k))row.paths=[rectangle(box,-76)]
  if(/^G[LR]$/.test(k))row.paths=[rectangle(box,-2.5)]
  if(/^W[01]$/.test(k))row.paths=[rectangle(box,2.5)]
  if(k==='RX')row.paths=[rectangle(box,2.5),rectangle([[254,286],[-8,8]],2.5)]
  if(k==='C')row.paths=[-1,1].map(s=>[[275,s*24,45.5],[275,s*29,45.5],[312,s*29,2.5],[312,s*24,2.5],[275,s*24,45.5]])
  if(k==='P0')row.paths.push([[0,-25,2.5],[0,25,2.5],[0,25,-2.5],[0,-25,-2.5],[0,-25,2.5]])
  if(/^horn/.test(k))set('连杆连接示意',[475,y,17.5],'X475 · '+lateral(y),[rectangle(box,2.5)])
  if(/^link/.test(k))set('连杆中点示意',[416,y,23.75],'X357 → X475',line([357,y,30],[475,y,17.5]))
  if(/^BF$|^BR$/.test(k))set('台面中心',[x,17,40.8],'X'+x+' · 右17',[rectangle([[x-8,x+8],[10,24]],40.8),[[x-10,24,23.8],[x+10,24,23.8],[x+10,24,37.8],[x-10,24,37.8],[x-10,24,23.8]]],'示例台面 Z40.8。先量这对磁铁含胶和包带的总厚 h，台面高度取 Z45.5−h，前后分别定高。')
  if(/^H[FR]p$/.test(k))row.short='X'+x+' · 左30.2'
  if(/^pin/.test(k))row.note+=' 对频后 CH1 右舵机，CH2 左舵机，CH3 电调，CH4–6 预留。'
  if(k==='BAT')row.note='初摆中心 X137，两条绑带中心 X120、166。当前模型电池在 X'+bat+'。行程要逐点复核插头、托架和合盖净空。'
  if(s.alarm){
   const p=alarmX
   if(k==='BB')set('报警板中心示意',[p+19,-8,30.75],'X'+(p+19)+' · 左8',[rectangle([[p,p+38],[-19,3]],30.75)],'固定在左壁的可拆托架上，蜂鸣孔朝上。量插头、机盖、后窗和接收机间隙。')
   if(k==='BBtray')set('托板底面中心',[p+19,-7.75,26],cx,[rectangle([[p,p+38],[-19.5,4]],26)],'托板底面距翼顶 23.5，木板 38 × 23.5 × 3 仅供试做。')
   if(k==='BBrail')set('背板中心',[p+19,-21,34],'X'+p+'～'+(p+38),[rectangle([[p,p+38],[-22.5,-19.5]],34)],'背板长 38，贴固定左壁 SL 内侧。两端保险带各另伸出 8。')
   if(k==='BBlead')set('前线夹中心',[130,-20,38],'X130 / 176 · 左20',line([130,-20,38],[176,-20,38]),'两可解线夹中心在 X130 和 X176，线束中心距翼顶 35.5。虚线连两定位点，余线在夹间留松弯。')
  }
 }
 all.bay={id:'bay',num:'41 / 42',name:'机舱侧壁',kind:'两壁内侧',short:'X0～312 · 内距48',anchor:[156,0,2.5],paths:[...all.SL.paths,...all.SR.paths],note:all.SL.note,group:'top'}
 return all
}
