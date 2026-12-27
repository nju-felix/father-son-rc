// Synchronise the route lengths, coordinates and hardware notes in the build supplement.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {routes,parts} from './details.js'
import {methods,fasten} from './fasten.js'
const file='../assembly.md'
let page=fs.readFileSync(file,'utf8')
const link=(id,title=id)=>'['+title+'](https://nju-felix.github.io/father-son-rc/#'+id+')'
const xyz=p=>'X'+p[0]+' Y'+p[1]+' Z'+p[2]
function replace(name,body){
 const start='<!-- '+name+' -->',end='<!-- /'+name+' -->'
 assert(page.includes(start)&&page.includes(end))
 page=page.slice(0,page.indexOf(start)+start.length)+'\n'+body.join('\n')+'\n'+page.slice(page.indexOf(end))
}
const lines=['### 模型路径与固定点','','下表按电池中心 X137 计算。各点表示线束中心，点坐标可放大。折线长度含穿板段，未计插头、实际转弯或检修余量，不能据此裁线。','','| 查看线路 | 约长 mm | 过板 | 固定点 |','|---|---:|---|---|']
for(const r of routes()){
 const length=r.pts.slice(1).reduce((n,p,i)=>n+Math.hypot(...p.map((v,j)=>v-r.pts[i][j])),0)
 const port=r.port?link(r.id+'-0',r.wall+' '+xyz(r.port)):'舱内'
 const ties=r.ties.map((p,i)=>link(r.id+'-'+(i+Number(!!r.port)),xyz(p))).join('<br>')||'电调端约束，电池端留松弯'
 lines.push('| '+link(r.id,r.name)+' | '+Math.round(length)+' | '+port+' | '+ties+' |')
}
replace('paths',lines)
assert.deepEqual(Object.keys(parts).sort(),Object.keys(fasten).sort())
const items=[]
for(const m of methods){
 items.push('### '+m.name,'',m.ids.map(k=>link(k)).join(' · '),'',m.how,'','**检查**　'+m.check,'')
}
replace('methods',items)
fs.writeFileSync(file,page)
