import {fitFor,book} from './fit.js'
// Nominal coordinates are exported with the same rules used by the interactive viewer.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {placementRows} from './placement-data.js'
import {stations} from './station-list.js'

export function exportPositions(root){
 const boxes={}
 for(const s of stations){
  if(s.id.startsWith('seat'))continue
  const node=root.nodes.find(n=>n.name===s.id)
  assert(node&&!node.translation&&!node.rotation&&!node.matrix&&!node.scale,s.id)
  const accessors=root.meshes[node.mesh].primitives.map(p=>root.accessors[p.attributes.POSITION])
  const range=(axis,factor=1000)=>{
   const ends=accessors.flatMap(a=>[a.min[axis]*factor,a.max[axis]*factor])
   return [Math.min(...ends),Math.max(...ends)]
  }
  boxes[s.id]=[range(0),range(2,-1000),range(1)]
 }
 const rows=placementRows(boxes)
 const csv=[['编号','代号','名称','定位基准','X mm','Y mm 左负右正','Z mm 上正','外廓X最小','外廓X最大','外廓Y最小','外廓Y最大','外廓Z最小','外廓Z最大','标记说明','安装备注','尺寸性质','零件规格 mm','装配与固定','间隙和验收','工序','R7局部图','R7明细页','查位置']]
 const result=stations.map(s=>{
  const r=rows[s.id]
  assert([...r.box.flat(),...r.anchor].every(Number.isFinite),s.id)
  const link='https://nju-felix.github.io/father-son-rc/#place-'+s.num
  const fit=fitFor(s)
  csv.push([s.num,s.id,s.title,r.kind,...r.anchor,...r.box.flat(),r.short,r.note,fit.basis,fit.size,fit.mount,fit.check,fit.steps.join(' / '),book+'#page='+fit.page,fit.index,link])
  return {number:s.num,id:s.id,datum:r.kind,point:r.anchor,bounds:r.box,lines:r.paths,name:s.title,note:r.note,fit,link}
 })
 const quote=t=>'"'+String(t).replaceAll('"','""')+'"'
 fs.writeFileSync('../DD01-v04-positions.csv','\uFEFF'+csv.map(row=>row.map(quote).join(',')).join('\n')+'\n')
 return {edition:'R7',book,frame:'mm · X0 主翼鼻端中点，X 向后，Y 向右，Z 从翼板中面向上。合盖、舵面回中、电池 X137、报警器后移示例。外廓与孔位须按实物复核。',items:result}
}
