import fs from 'node:fs'
import assert from 'node:assert/strict'
import {lessons,start,minutes,effort,total,references} from './steps.js'
import {linkText} from './step-links.js'
import {jobs} from './guide-data.js'
import {bonds} from './bonds.js'
const page='https://nju-felix.github.io/father-son-rc/#'
const guide=['# DD01 · 纸燕 840 v0.4 R7 从裁好板到地面检查','',
 '**[打开跟着做 · 从第一项未完成的操作继续]('+page+'build)**　已做 PP 试胶并裁好板件。第一轮约 35 分钟，先点 [1.1 认件]('+page+'build-1-1)、[1.2 定中线]('+page+'build-1-2)、[1.3 试拼]('+page+'build-1-3)。只画线和试摆，暂不上胶。','',
 '[A4 逐章清单](DD01-v04-steps.pdf) · [手机上勾选制作清单]('+page+'steps) · [从第 1.1 步开始]('+page+'steps-1-1) · [粘贴特写](bonding.md) · [接线与钢丝拉杆](wiring.md) · [布线和舱盖](assembly.md) · [试验记录](../docs/log.md)','',
 '**'+lessons.length+' 个大步骤，每章 5 个小步骤，共 '+total+' 步。** 估计动手时间 '+effort+' 分钟，约 '+Math.round(effort/60)+' 小时。手机清单的勾选仅保存在当前浏览器，实际测量请另存试验记录。','',
 ...start.map(s=>'- '+s),'',
 '每步的材料、操作和检查放在一起。点 3D 链接看零件与局部。可在「粘贴」页按用料筛选。胶种以具体接头和实物标签为准。带有“通过再继续”的工序未完成时暂停相关操作。','',
 Object.entries(references).map(([k,url])=>'['+k+']('+url+')').join(' · '),'',
 '## 目录','','| 章节 | 小步骤 | 动手约 | F1 手册页 |','|---|---:|---:|---|']
assert.equal(lessons.length,11)
const visited=new Set()
for(const [i,c] of lessons.entries()){
 assert.equal(c.items.length,5)
 guide.push('| ['+(i+1)+'　'+c.title+'](#chapter-'+(i+1)+') | 5 | '+minutes(c)+' 分 | '+c.manual+' |')
}
for(const [i,c] of lessons.entries()){
 guide.push('','<a id="chapter-'+(i+1)+'"></a>','','## '+(i+1)+'　'+c.title,'',c.goal+'　[打开本章手机清单]('+page+'steps-'+(i+1)+')','')
 for(const [j,s] of c.items.entries()){
  const num=(i+1)+'.'+(j+1)
  const job=jobs.find(t=>t.key===num)
  assert(job.goal&&job.scene)
  assert(s.kit&&s.work&&s.time>0&&s.pass&&s.links.length)
  const links=s.links.map(id=>{if(id.startsWith('bond-'))visited.add(id.split('-')[1]);return '['+linkText(id)+']('+page+id+')'})
  guide.push('### '+num+'　'+s.title+'　·　约 '+s.time+' 分钟','',
  '**[跟做 '+num+']('+page+job.hash+')**　'+job.goal+(job.hint?' '+job.hint:''),'',
  '**准备**　'+s.kit,'',s.work,'',
  (s.hold?'> **通过再继续**':'**检查**')+'　'+s.pass,'',
  '**看 3D**　'+links.join(' · '),'')
  const refs=job.links.filter(([,url])=>url.includes('DD01-v04-fit.pdf')||url.endsWith('DD01-v04-rods.pdf'))
  if(refs.length)guide.push('**尺寸与固定**　'+refs.map(([title,url])=>'['+title+']('+url+')').join(' · '),'')
  for(const [title,url] of job.links){
   if(url.includes('DD01-v04-paint-'))guide.push('**[打印 P1 · '+title+']('+url+')**','')
  }
 }
 guide.push('[返回目录](#目录)')
}
for(const b of bonds)assert(visited.has(b.id),'未串联 '+b.id)
fs.writeFileSync('../steps.md',guide.join('\n')+'\n')
