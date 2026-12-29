import {validate} from '../../joints/plan.js'
import fs from 'node:fs'
import path from 'node:path'
import {build} from '../../../src/node_modules/esbuild/lib/main.js'
import {steps,chapters,base,refs} from './lessons.js'
import {views} from './views.js'
process.chdir(import.meta.dirname)
const model=fs.readFileSync('../DD01-Lite.glb')
const gltf=JSON.parse(model.subarray(20,20+model.readUInt32LE(12)).toString())
const keys=new Set(gltf.nodes.map(n=>n.name))
const joints=validate(false,steps,keys)
for(const s of steps){
 if(!views[s.view])throw Error(s.view)
 for(const k of s.parts)if(!keys.has(k))throw Error(k)
}
for(const view of Object.values(views))for(const k of view.parts.split(' '))if(k!=='*'&&!keys.has(k))throw Error(k)
const nodepath=path.resolve('../../../src/node_modules')
const app=await build({absWorkingDir:import.meta.dirname,entryPoints:['viewer.js'],nodePaths:[nodepath],write:false,minify:true,bundle:true,loader:{'.css':'text'},format:'iife',target:'es2020',define:{__GLB__:JSON.stringify(model.toString('base64'))}})
const html=fs.readFileSync('shell.html','utf8').replace('/*APP*/',()=>app.outputFiles[0].text.replace(/[ \t]+$/gm,'').replace(/<\/script/gi,'<\\/script'))
fs.writeFileSync('../index.html',html+'\n<!-- '+fs.readFileSync(nodepath+'/three/LICENSE','utf8')+' -->\n')
const intro='# DD01 纸燕 840 · 修订 B · 双耳木座版\n\n[可选 S 试件 · 单托板双扎带](https://nju-felix.github.io/father-son-rc/lite/side/)　[安装图、1:1 纸样和实作依据](side/README.md)　独立试摆，不与 B 版木座混装。\n\n[手机逐步跟做]('+base+'lite/) · [A4 图解](DD01-Lite-guide.pdf) · [舵机与电机安装](DD01-Lite-mounts.pdf) · [主翼正反面定位图](DD01-Lite-marks.pdf) · [可选 1:1 转印纸样](DD01-Lite-transfer.pdf) · [木片 1:1](DD01-Lite-wood.pdf) · [无桨模型](DD01-Lite.glb) · [质量估算](DD01-Lite-mass.csv)\n\n已裁好 PP 板，从核对开始。8 个阶段、48 步，约 9 小时 15 分，另留涂装、完全固化、返修和验证时间。成人负责刀锯、胶和电气，全程不装桨。X 从主翼窄端中点向后，D 从中线向外，单位 mm。\n\n'
function jointLinks(s){
 const row=joints[s.id]
 return row.items.length?'**'+(row.review?'复查':'粘贴与固定')+'**　'+row.items.map(j=>'['+j.title+']('+base+'lite/#'+s.id+'/bond/'+j.id+')').join(' · '):'**免胶**　'+row.note
}
const md=chapters.map(c=>'## '+c.n+'　'+c.title+' · '+c.time+' 分钟\n\n'+c.goal+'\n\n准备 '+c.kit+'。\n\n'+c.steps.map(s=>'### ['+s.id+'　'+s.title+']('+base+'lite/#'+s.id+') · '+s.min+' 分钟\n\n'+s.action+'\n\n'+jointLinks(s)+'\n\n**检查**　'+s.check+(s.ref?'　['+refs[s.ref][0]+']('+base+refs[s.ref][1]+')':'')).join('\n\n')).join('\n\n')
fs.writeFileSync('../README.md',intro+md+'\n\n'+fs.readFileSync('notes.md','utf8'))
