import {catalog,samples,media} from './catalog.js'

const tail='T0 TL TR',rods='RB UL UR JL JR',diagonals='YL YLFore YLAft YR YRFore YRAft'
const caps='VL VR QL QR',nose='P0 PL PR P0wing P0wood',belly='B0 GL GLwing GR GRwing'
const tips='FL FR K',walls='SL SR PSL PSR',lid='hinge tab0 tab1 CL CR'
const guidePlan={
 1:['samplePP sampleWood','仅做试片，先不粘飞机。'],
 2:['','仅下料、钻孔和试锁。不要涂胶。先按实物干拼，标出翼鼻、四个木端与线槽，装机见第 5 步。'],
 3:[[tail,rods,diagonals,caps].join(' ')],
 4:['RT RTtape'],5:[nose],6:[belly+' B1 skid'],
 7:[walls+' patchL patchR hook'],8:[tips+' EL ER'],
 9:['wrapSL servoL tapeSL wrapSR servoR tapeSR motor ESC BAT RX wireL wireR'],
 10:[lid]
}
const litePlan={
 '1.1':['','只清点零件和左右方向。'],
 '1.2':['','只画线，暂不开孔。蓝线定位，橙线试摆。'],
 '1.3':['','遮蔽各接触面。查「全部粘贴」核对留白范围。'],
 '2.1':['samplePP','只用边料试泡沫胶，不粘实机。'],
 '2.2':['sampleWood','只用边料试 AB 胶，不粘实机。'],
 '2.3':['','只量安装耳和紧固件，舵机可拆。'],
 '3.1':['','只切承力木件，四个木端和防火墙先干摆。'],
 '3.2':['','只裁碳杆，斜杆留量。安装见 4.2–4.5。'],
 '3.3':['','先描 P0 背面禁钻区。防火墙到 5.2 才上胶。'],
 '3.4':['','只转印和钻孔，孔槽不得灌胶。'],
 '3.5':['','电机 ↔ 十字架，用原配短钉试锁。'],
 '3.6':['','十字架 ↔ P0，用穿板件、平垫和防松螺母试锁。'],
 '3.7':['','只切试片，插头试穿通过后再叠座。'],
 '3.8':['postL rearL postR rearR'],
 '4.1':[tail], '4.2':[rods], '4.3':[diagonals], '4.4':[caps], '4.5':['RT RTtape'],
 '5.1':['','只用细绳试带路，不涂胶、不先开孔。'],
 '5.2':[nose], '5.3':['strap '+belly], '5.4':['B1 skid'],
 '5.5':[nose+' '+caps,'只复查固化后的接头，不追加胶。',true],
 '6.1':['','先在废片试穿，舱壁过线口留活，加软护边。'],
 '6.2':[walls],'6.3':['EL ER'],'6.4':[tips],
 '6.5':['','只在边料试锁，取下舵机钻木座，不堵导孔。'],
 '6.6':['','只描脚印，检查距 RT 压带的余量。'],
 '6.7':['feetL feetR'],
 '6.8':['feetL feetR','只核对接头，在废 PP 上做抗拔试件。',true],
 '7.1':['','电机 ↔ 十字架，用原配短钉锁固定端。'],
 '7.1a':['','十字架 ↔ P0，用穿板螺栓、平垫、防松螺母。'],
 '7.1b':['','电调 ↔ 前舱，用防滑垫和可拆束带。锚点待验。'],
 '7.2':['hook BAT'],'7.3':['RX'],
 '7.4':['','舵机双耳 ↔ 前后木座，用两颗座钉。壳体不涂胶。'],
 '7.5':['wireL wireR'],
 '7.6':['','只设混控，飞机断电。'],
 '7.7':['','只做无桨回中，三相线分开绝缘。'],
 '7.8':['','舵角 ↔ 舵面 ↔ 背板，对夹锁紧。缺背板或锁件先停。'],
 '7.9':['','摆臂 ↔ 拉杆 ↔ 舵角，用快调器锁紧，关节留活。'],
 '8.1':[lid],'8.2':['','只检查操纵方向和失控保护。'],
 '8.3':['','松开双带调电池位置，再锁紧复称。'],
 '8.4':['','只用纸盘查净空，检查 B1 耐磨带和带路。'],
 '8.5':['','只记录地检结果，未通过先停。']
}
export function plan(guide){
 const db=catalog(guide),rows={}
 for(const [step,[ids,note='',review=false]] of Object.entries(guide?guidePlan:litePlan)){
  rows[step]={items:ids?ids.split(' ').map(id=>db[id]):[],note,review}
 }
 return rows
}
export function validate(guide,steps,keys){
 const rows=plan(guide),seen=new Set()
 if(Object.keys(rows).length!==steps.length)throw Error('步骤数量不符')
 for(const {id} of steps){
  const {items,note}=rows[id]
  if(!items.length&&!note)throw Error('缺少粘贴说明 '+id)
  for(const j of items){
   seen.add(j.id)
   for(const k of j.keys)if(!keys.has(k)&&!samples[k])throw Error('无此零件 '+k)
   for(const f of j.faces)if(!media[f.kind]||f.p.length<3||!f.p.flat().every(Number.isFinite))throw Error('错误胶面 '+j.id)
  }
 }
 if(seen.size!==Object.keys(catalog(guide)).length)throw Error('有胶面没有接入步骤')
 return rows
}
