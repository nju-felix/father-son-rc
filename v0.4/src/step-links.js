import {bonds} from './bonds.js'
import {parts,routes} from './details.js'
export function linkText(id){
 const bb={'alarm':'报警器试位','alarm-tray':'托架下料','alarm-wall':'贴左壁','alarm-lead':'平衡线','alarm-plug':'四孔头','alarm-gap':'报警器净空'}
 if(bb[id])return bb[id]
 const plug={extension:'延长线对插',rx:'三针接法',rx1:'CH1 右舵机',rx2:'CH2 左舵机',rx3:'CH3 电调',spare:'两种分叉线',link:'钢丝拉杆'}
 if(id.startsWith('plug-')&&plug[id.slice(5)])return plug[id.slice(5)]
 if(parts[id])return id+' '+parts[id].title
 if(id.startsWith('bond-')){
  const [,key,mode]=id.split('-')
  const joint=bonds.find(b=>b.id===key)
  if(joint)return joint.name+(mode==='tape'?' · 贴带':'')
 }
 if(id==='hatch')return '翻盖模拟'
 if(id.startsWith('hatch-')){
  const [,k]=id.split('-')
  if(parts[k])return parts[k].title+' · 开合'
 }
 const [key,n]=id.split('-')
 const r=routes().find(t=>t.id===key)
 if(r){
  const points=[...(r.port?['过板']:[]),...r.ties.map((_,i)=>'固定 '+(i+1)),...(r.seatPort?['木座线口']:[]),...(r.cross?['跨杆']:[]),...(r.joinAt?['可选接头']:[]),...(r.focus?[r.via||'前向插口']:[])]
  if(n===undefined||points[n])return r.name+(n===undefined?'':' · '+points[n])
 }
 throw Error('未知工序链接 '+id)
}
