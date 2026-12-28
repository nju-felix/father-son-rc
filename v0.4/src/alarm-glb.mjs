// Append four named assemblies without touching the original hinge hierarchy or animation.
import * as T from '../../src/node_modules/three/build/three.module.js'
import {alarmParts,alarmGeometry,alarmIds,alarmNames,alarmSite} from './alarm-spec.js'
import assert from 'node:assert/strict'
export function alarmBinary(root,old){
 const keys=['nodes','meshes','bufferViews','accessors','materials']
 const scene=root.scenes[root.scene??0],prev=root.extras?.dd01?.alarm?.base
 if(prev){
  for(const k of keys)root[k].length=prev[k]
  for(const n of root.nodes)if(n.children)n.children=n.children.filter(i=>i<prev.nodes)
  scene.nodes.length=prev.scene
  old=old.subarray(0,prev.binary)
 }
 const base=Object.fromEntries(keys.map(k=>[k,root[k].length]))
 Object.assign(base,{scene:scene.nodes.length,binary:old.length})
 assert.equal(old.length%4,0)
 const chunks=[old],colors=new Map()
 let offset=old.length
 function accessor(a,index=false){
  const data=Buffer.from(a.buffer,a.byteOffset,a.byteLength)
  const view=root.bufferViews.push({buffer:0,byteOffset:offset,byteLength:data.length,target:index?34963:34962})-1
  chunks.push(data);offset+=data.length
  if(offset%4){chunks.push(Buffer.alloc(4-offset%4));offset+=4-offset%4}
  const record={bufferView:view,componentType:index?5123:5126,count:a.length/(index?1:3),type:index?'SCALAR':'VEC3'}
  if(!index){
   const box=new T.Box3().setFromArray(a)
   record.min=box.min.toArray();record.max=box.max.toArray()
  }
  return root.accessors.push(record)-1
 }
 const parts=alarmParts()
 for(const [i,id] of alarmIds.entries()){
  const primitives=[]
  for(const part of parts.filter(p=>p.id===id)){
   const c=part.color,g=alarmGeometry(T,part).scale(.001,.001,.001)
   if(!colors.has(c))colors.set(c,root.materials.push({name:'R6_'+c.toString(16),pbrMetallicRoughness:{
    baseColorFactor:[...new T.Color(c).toArray(),1],metallicFactor:0,roughnessFactor:.7}})-1)
   const attributes={POSITION:accessor(g.attributes.position.array),NORMAL:accessor(g.attributes.normal.array)}
   assert(g.index.array instanceof Uint16Array)
   primitives.push({attributes,indices:accessor(g.index.array,true),material:colors.get(c),extras:{label:part.name}})
   g.dispose()
  }
  const mesh=root.meshes.push({name:id,primitives})-1
  scene.nodes.push(root.nodes.push({name:id,mesh,extras:{dd01Number:String(91+i),label:alarmNames[i],dd01Install:alarmSite.replace('#alarm','#part-'+(91+i))}})-1)
 }
 root.buffers[0].byteLength=offset
 const header=Buffer.alloc(8)
 header.writeUInt32LE(offset);header.writeUInt32LE(0x004e4942,4)
 return {binary:Buffer.concat([header,...chunks]),alarm:{base,link:alarmSite,
  note:'试摆尺寸，未称重。默认托板 X215–253，背板贴左壁。3S 平衡头按实物负极与逐节丝印核对，不接收机。高位插头底 Z35.5 待量。'}}
}
