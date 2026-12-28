import {paint} from './livery-glb.mjs'
import {exportPositions} from './placement-export.mjs'
import {alarmBinary} from './alarm-glb.mjs'
import fs from 'node:fs'
import {stations,byId} from './station-list.js'
import {bonds,materials,forPart,primary,rules,applyNote,adhesive} from './bonds.js'
import {parts,channels,routes} from './details.js'
import assert from 'node:assert/strict'
const site='https://nju-felix.github.io/father-son-rc/#bond-'
export function installBondData(file){
 const old=fs.readFileSync(file)
 const end=20+old.readUInt32LE(12),root=JSON.parse(old.subarray(20,end))
 const link=num=>site.replace('#bond-','#part-')+num
 const ids=new Set()
 for(const b of bonds){
  assert(!ids.has(b.id)&&materials[b.kind]&&b.how&&b.tape&&b.check)
  ids.add(b.id)
  for(const k of [...b.base,...b.lift,...(b.context||[])])assert(parts[k],k)
  if(!b.seat&&!b.kit)assert.equal(Boolean(b.glue.length),b.kind!=='none',b.id)
 }
 const nodes=new Set()
 for(const n of root.nodes){
  if(!parts[n.name])continue
  nodes.add(n.name)
  const contacts=forPart(n.name).map(b=>b.id)
  assert(contacts.length,n.name)
  n.extras={...n.extras,dd01Contacts:contacts,dd01Link:site+contacts[0],dd01Number:byId[n.name].num,dd01Install:link(byId[n.name].num)}
 }
 assert.equal(nodes.size,Object.keys(parts).length)
 const {binary:base,alarm}=alarmBinary(root,old.subarray(end+8))
 root.extras={...root.extras,dd01:{alarm,positions:exportPositions(root),
  numberIndex:stations.map(({num,id,title,joint,wood,list})=>({num,id,title,wood,joint,contacts:list.map(b=>b.id),link:link(num)})),
  seatPrototype:'02、03 为在线及离线 HTML 的可调安装试件，未计入 GLB 占位实体、质量与重心。R7 取消 X334 贴带。按实物复量线口与弯曲余量。',
  wiring:{
  channels, order:'S / + / −，按实物丝印核对。拆桨，断电插拔。颜色仅举例，左右由本机混控确定。',
  leads:routes().map(({id,ends,fix,joinAt,pts,ties,cross,seatPort,radius})=>({id,ends,fix,joinAt,pts,ties,cross,seatPort,radius})),
  extension:'舵机三孔 → 30 cm 直延长线带针端，另一端三孔 → 同侧独立 PWM 通道。原线够长直插，不接 Y 线或 XT60 并联线。',
  tutorial:site.replace('#bond-','#plug-extension')
 },rules,materials,contacts:bonds.map(b=>({
  id:b.id,title:b.name,method:primary(b),fixed:b.base,moving:b.lift,material:b.kind,
  supply:adhesive(b),instruction:applyNote(b),how:b.how,tape:b.tape,check:b.check,link:site+b.id,workshopExploded:b.kit
 }))}}
 const record=new Map(root.extras.dd01.positions.items.map(r=>[r.id,r]))
 for(const n of root.nodes){
  const rec=record.get(n.name)
  if(rec)n.extras={...n.extras,dd01Fit:rec.fit,dd01Datum:rec.datum,dd01Point:rec.point}
 }
 const binary=paint(root,base)
 let j=JSON.stringify(root)
 j+=' '.repeat((4-Buffer.byteLength(j)%4)%4)
 const out=Buffer.concat([old.subarray(0,20),Buffer.from(j),binary])
 out.writeUInt32LE(out.length,8);out.writeUInt32LE(Buffer.byteLength(j),12)
 if(!old.equals(out))fs.writeFileSync(file,out)
}
