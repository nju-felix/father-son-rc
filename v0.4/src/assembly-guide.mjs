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
const lines=['### 模型路径与固定点','','**R7 舵机走线**　取消 X334 第四条短带。两侧在 X326、D200 越杆后从前座前方转弯，沿 D223.5、Z8.5 进入 6 宽线口。核实实线、护套与螺钉间隙。见[局部图 08](https://nju-felix.github.io/father-son-rc/DD01-v04-fit.pdf#page=8)。','','下表按电池中心 X137 计算。各点表示线束中心，点坐标可放大。折线长度含穿板段，主电源含 XT60 内部 30 mm 占位。未计实际弯折、插拔或检修余量，不能据此裁线。','','| 查看线路 | 约长 mm | 过板 | 固定点 |','|---|---:|---|---|']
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

// A searchable non-WebGL reference sharing all text with the viewer.
import {bonds,families,primary,applyNote,rules} from './bonds.js'
const guide=['# DD01 v0.4 R3 · 粘贴与装配特写','',
 '在「粘贴」页筛选泡沫胶、环氧 AB 胶、纤维胶带或免胶固定。每个特写下方可以跳到相关工序。','',
 '| [木托台拼接](https://nju-felix.github.io/father-son-rc/#bond-BFwood) | [台上磁铁](https://nju-felix.github.io/father-son-rc/#bond-MFb) | [盖下磁铁](https://nju-felix.github.io/father-son-rc/#bond-MF) | [右壁试粘](https://nju-felix.github.io/father-son-rc/#bond-BF) |',
 '|---|---|---|---|','| ![木件分解](views/bond-BFwood.png) | ![磁铁包带](views/bond-MFb.png) | ![盖下胶面](views/bond-MF.png) | ![托台与舱壁](views/bond-BF.png) |','',
 '从已裁好的 PP 件开始。点接头名称进入手机 3D。「分开看」显示相贴的两件，「合拢」看对位，「看贴带」显示胶带走向，「翻面」看另一面，「定位」回到整机看位置。编号供检索，装配先后按制作步骤。','',
 '| [分开看 T0](https://nju-felix.github.io/father-son-rc/#bond-T0) | [跨缝补强](https://nju-felix.github.io/father-son-rc/#bond-T0-tape) | [舵面铰链](https://nju-felix.github.io/father-son-rc/#bond-EL) | [后盖片](https://nju-felix.github.io/father-son-rc/#bond-QL) |',
 '|---|---|---|---|','| ![胶接](views/bond-T0.png) | ![贴带](views/bond-tape.png) | ![铰链](views/bond-EL.png) | ![木片和碳杆](views/bond-QL.png) |','',
 '**R5 木座试件**　[02 左](https://nju-felix.github.io/father-son-rc/#part-02) · [03 右](https://nju-felix.github.io/father-son-rc/#part-03)。叠片用环氧 AB 胶，脚底对主翼用试验通过的泡沫胶，机壳、耳片、摆臂免胶。各段尺寸按实物复核。','',
 '**注意**　[BF、BR 已升级为 20×14 竖背板＋双 10×10 三角撑加强托台（贴壁 328 mm²）](../docs/log.md#v04-r3)。舵机木座、绑带锚点、紧固件和过线口仍需按实物复核。尺寸用 mm。','',
 ...rules.map((s,i)=>(i+1)+'. '+s),'','[采购原始记录](https://github.com/nju-felix/father-son-rc/blob/main/planning/Su-27-Twin-90cm-purchases.md) · [装舱与走线](assembly.md) · [F1 图纸及手册](print/README.md)','','## 目录','']
for(const [i,title] of families.entries()){
 const group=bonds.filter(b=>b.group===i)
 guide.push('- ['+title+'](#g'+i+')　'+group.length+' 处')
}
for(const [i,title] of families.entries()){
 guide.push('','<a id="g'+i+'"></a>','','## '+title,'')
 for(const b of bonds.filter(b=>b.group===i)){
  const labels=[...b.base,...b.lift].map(k=>link(k))
  guide.push('### '+link('bond-'+b.id,b.name)+'　·　'+primary(b),'',labels.join(' · ')+(b.bands.length?'　｜　'+link('bond-'+b.id+'-tape','看贴带'):'')+(b.wire?'　｜　'+link(b.wire,'看线路'):''),'',
   '- **用胶**　'+applyNote(b),'- **对位**　'+b.how,'- **用带**　'+b.tape,'- **检查**　'+b.check,'')
 }
}
fs.writeFileSync('../bonding.md',guide.join('\n').replace(/\n{3,}/g,'\n\n'))
