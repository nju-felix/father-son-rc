import {lessons,start,minutes,effort,total,references} from './steps.js'
import {linkText} from './step-links.js'
import {woodLinks} from './fit.js'

const $=id=>document.getElementById(id)
const storage='DD01.v04.build.1'
const pad=n=>String(n).padStart(2,'0')
let chapter=0,step=0,scroll=0,done=new Set(),saved=true
try{done=new Set(JSON.parse(localStorage.getItem(storage)||'[]'))}catch{saved=false}

export const checked=key=>done.has(key)
export const canSave=()=>saved
export function setCheck(key,on){
 if(on)done.add(key);else done.delete(key)
 try{localStorage.setItem(storage,JSON.stringify([...done]))}catch{saved=false}
 progress()
}
function count(i){
 return lessons[i-1].items.filter((_,k)=>done.has(i+'.'+(k+1))).length
}
function progress(){
 $('taskProgress').value=done.size
 $('taskCount').textContent=done.size+' / '+total
 if($('taskStorage'))$('taskStorage').textContent=saved?'勾选进度仅保存在此浏览器，换设备不会同步。':'当前浏览器不支持保存，关闭后勾选记录会丢失。'
}
function labels(kit){
 return [['foam','泡沫胶'],['ab','环氧 AB 胶'],['tape','纤维胶带']].filter(([,t])=>kit.includes(t)).map(([k,t])=>'<span class="toolLabel '+k+'">'+t+'</span>').join('')
}
const heading=(i,ch)=>pad(i)+'　'+ch.title
function content(i){
 if(!i)return '<div class="taskIntro"><strong>PP 板已试胶、已裁好，从清点开始</strong><p><button class="primary" data-guided="build">跟着做 · 继续未完成的一步 ›</button></p><p>'+lessons.length+' 个大步骤，每章 5 步。预计动手约 '+Math.round(effort/60)+' 小时，不含固化、试验等待与返工。</p></div>'+
  lessons.map((ch,j)=>'<button class="chapter" data-chapter="'+(j+1)+'"><i>'+pad(j+1)+'</i><b>'+ch.title+'</b><small>'+count(j+1)+' / '+ch.items.length+'　›</small></button>').join('')+
  '<div class="taskTips">'+start.map(s=>'<p>'+s+'</p>').join('')+'</div>'
 const ch=lessons[i-1]
 return '<h2>'+heading(i,ch)+'</h2><p class="taskMeta">5 个小步骤 · 约 '+minutes(ch)+' 分钟 · F1 手册第 '+ch.manual+' 页</p><p>'+ch.goal+'</p>'+
 ch.items.map((s,j)=>{
  const k=i+'.'+(j+1)
  return '<article id="job'+(j+1)+'"><label><input type="checkbox" data-check="'+k+'" '+(done.has(k)?'checked':'')+'><b>'+k+'　'+s.title+'</b><small>约 '+s.time+' 分</small></label>'+woodLinks(k)+
   '<div class="toolLabels">'+labels(s.kit)+'</div><p class="taskKit"><b>准备　</b>'+s.kit+'</p><p>'+s.work+'</p><div class="'+(s.hold?'taskGate':'taskPass')+'"><b>'+(s.hold?'通过再继续':'检查')+'　</b>'+s.pass+'</div>'+
   '<div class="taskRefs"><button data-guided="build-'+i+'-'+(j+1)+'">跟做这一步 ›</button>'+s.links.map(id=>'<button data-atlas="'+id+'" data-step="'+(j+1)+'">'+linkText(id)+' ↗</button>').join('')+'</div></article>'
 }).join('')+'<div class="taskFoot"><button data-chapter="'+(i-1)+'">'+(i===1?'目录':'上一章')+'</button><button class="primary" data-chapter="'+(i===lessons.length?0:i+1)+'">'+(i===lessons.length?'回目录':'下一章')+'</button></div>'
}
function show(i=0,j=0,resume=false){
 chapter=lessons[i-1]?i:0
 step=j>=1&&j<=5?j:0
 $('taskSelect').value=chapter
 $('taskBody').innerHTML=content(chapter)+'<div class="taskRefs sources">'+Object.entries(references).map(([k,u])=>'<a href="'+u+'" target="_blank" rel="noopener">'+k+' ↗</a>').join('')+'</div><small id="taskStorage"></small>'
 progress()
 if(!$('tasks').open)$('tasks').showModal()
 $('taskBody').scrollTop=resume?scroll:0
 if(!resume&&chapter&&step)$('job'+step).scrollIntoView({block:'start'})
}
function dismiss(){
 scroll=$('taskBody').scrollTop
 $('tasks').close()
 $('stepsOpen').textContent=chapter?'回清单':'清单'
}
export function stepsRoute(hash){
 const m=/^steps(?:-(\d{1,2})(?:-([1-5]))?)?$/.exec(hash)
 if(!m){if($('tasks').open)dismiss();return false}
 show(Number(m[1])||0,Number(m[2])||0)
 return true
}
export function initSteps(openAtlas){
 $('taskProgress').max=total
 $('taskSelect').innerHTML='<option value="0">目录 · '+lessons.length+' 章</option>'+lessons.map((ch,i)=>'<option value="'+(i+1)+'">'+heading(i+1,ch)+'</option>').join('')
 $('taskSelect').onchange=e=>show(+e.target.value)
 $('taskHome').onclick=()=>show(0)
 $('stepsOpen').onclick=()=>show(chapter,step,true)
 $('tasks').oncancel=e=>{e.preventDefault();dismiss()}
 $('taskClose').onclick=dismiss
 $('taskBody').onchange=e=>{
  const k=e.target.dataset.check
  if(!k)return
  setCheck(k,e.target.checked)
 }
 $('taskBody').onclick=e=>{
  const b=e.target.closest('button')
  if(!b)return
  if(b.dataset.guided){dismiss();openAtlas(b.dataset.guided);return}
  if(b.dataset.chapter!==undefined)show(+b.dataset.chapter)
  if(b.dataset.atlas){
   step=+b.dataset.step
   dismiss()
   openAtlas(b.dataset.atlas)
  }
 }
}
