import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import esbuild from '../../../../src/node_modules/esbuild/lib/main.js'
const src=path.dirname(fileURLToPath(import.meta.url)),out=path.dirname(src),common=path.resolve(src,'../../nose/src')
const read=(dir,file)=>fs.readFileSync(path.join(dir,file),'utf8')
const model={...JSON.parse(read(src,'data.json')),steps:JSON.parse(read(src,'steps.json'))}
const {outputFiles}=await esbuild.build({entryPoints:[path.join(common,'nose.js')],write:false,bundle:true,minify:true,format:'esm',nodePaths:[path.join(src,'../../../../src/node_modules')],plugins:[{name:'repair-data',setup(build){build.onLoad({filter:/data\.json$/},()=>({contents:JSON.stringify(model),loader:'json'}))}}],define:{__GLB__:JSON.stringify(fs.readFileSync(path.join(out,'DD01-557.glb')).toString('base64'))}})
const page=read(common,'page.html').replaceAll('可拆机头 N86','双层防火墙').replace('装配与选件','557 g 全备复核').replace('断电试配 · 未试飞','未装报警器 557 g').replace('选购对照 ↓','加固复核 ↓').replace('./DD01-N86-A4.pdf','../cg/DD01-CG187-A4.pdf').replace('A4 图纸与手册','重心图和纸尺').replaceAll('DD01-N86.','DD01-557.').replace(/<section class="full" id="buy">[\s\S]+<\/main>/,`<section class="full" id="buy"><h2>未装报警器实称 557 g，重心仍须实测</h2><p>报警器另重 8.6 g，仅加报警器后估计 565.6 g。最终以固定后的整机复称为准。撞前 536 g，修后净增 21 g。两片木板已粘合，总厚 6 mm，螺栓贯穿两层。这里用原图 50 × 50 板形和示意五金说明装配顺序。孔距、螺栓长度、板材外形、电机站位与实际用胶待核，不能照图钻孔。模型省略桨，称重包含桨及桨夹。</p><div class="url"><a class="ln" href="../cg/#calc">用实测位置换算电池位移 ↗</a><a class="ln" href="../#step-10/cg">翼底托点 ↗</a></div></section><footer>DD01　/　纸燕 840 · 双层粘合实机示意，独立于 N86 方案<a href="#view">回到模型 ↑</a></footer></main>`)
fs.writeFileSync(path.join(out,'index.html'),page.replace('__BUNDLE__',()=>outputFiles[0].text.replace(/[ \t]+$/gm,'')))
