// Step-by-step assembly alongside the existing 3D atlas. The full checklist shares the same ticks.
import {jobs,bins,partName,detailTitle} from './guide-data.js'
import {lessons,minutes,effort} from './steps.js'
import {checked,canSave,setCheck} from './checklist.js'
import {illustration} from './guide-plates.js'
import {byId} from './station-list.js'
import {woodLinks} from './fit.js'
const $=id=>document.getElementById(id)
const pad=n=>String(n).padStart(2,'0')
const pending=()=>jobs.find(j=>!checked(j.key))
const notesKey=j=>'DD01.v04.notes.'+j.key
const indexOf=j=>jobs.indexOf(j)
const done=()=>jobs.filter(j=>checked(j.key)).length
const orderOf=j=>indexOf(j)+1
const caption=j=>j.key+'　'+j.title
const groups=()=>bins.map(b=>'<div class="pieceRow"><b>'+b.title+'</b><div>'+b.ids.map(id=>'<button data-picture="'+id+'">'+id+' '+partName(id)+'</button>').join('')+'</div></div>').join('')
const external=j=>j.links.map(([name,link])=>'<a href="'+link+'" target="_blank" rel="noopener">'+name+' ↗</a>').join('')
function taskText(j){
 if(j.key==='1.1')return ['把最大的 A 主翼单独平放，窄端朝前。','按图把剩下的 16 件分成后缘、立片、机舱、机腹四组。','用铅笔写纸签，贴在不涂胶的位置。固定后缘 T 和活动舵面 E 分开摆。']
 if(j.key==='3.2')return ['先对照已有试片，满足下面的条件并已通过就直接记录。缺哪组再补哪组。',j.work]
 if(j.key==='9.5')return ['拆桨。电机三相线断开，分别绝缘。先不装摆臂。','按图解设好遥控器、对频和飞翼混控，油门最低并锁定。确认只用合适的 BEC 给接收机供电。','先开发射机，再接电池让舵机回中。拔电池，再关发射机。','断电装摆臂、锁中心螺钉。Z 弯穿舵角，直端穿快调器，锁紧防脱。按同样的无桨上电顺序复测。']
 if(j.key==='9.2')return [j.work,'装报警器时，先按「托架下料」做假件，核实净空和实物插头朝向。确认托架牢固才装到固定左壁，用可解线夹收好平衡线，换电前先拔线。']
 return j.work.split('。').filter(Boolean).map(s=>s+'。')
}
function refPanel(j,ready){
 const many=j.key==='1.1'||j.key==='1.5'
 return '<section class="gDetails"><h3>'+(many?'认零件 · 点开看 3D':'安装细节 · 点开看 3D')+'</h3>'+
 (ready?(many?groups():'<div class="detailLinks">'+j.refs.map(id=>'<button data-learn="'+id+'">'+detailTitle(id)+' <span>›</span></button>').join('')+'</div>'):'<p>此设备未能绘制 3D。请在支持 WebGL 的浏览器打开，也可继续按文字和图解操作。</p>')+
 (j.links.length?'<div class="detailLinks extra">'+external(j)+'</div>':'')+'</section>'
}
function card(j,ready){
 const now=checked(j.key),here=pending()
 const preview=here&&indexOf(here)<indexOf(j)&&!now
 const start=j.key==='1.1'
 const state=now?'已完成':preview?'预览':'第 '+orderOf(j)+' / '+jobs.length+' 步'
 return '<div class="gTitle"><div>'+state+'　·　约 '+j.time+' 分钟</div><h2 tabindex="-1">'+caption(j)+'</h2></div>'+
  (start?'<div class="started">✓　PP 板已试胶　　✓　板件已裁好</div>':'')+
  '<div class="gGoal"><b>目标</b>'+j.goal+'</div>'+woodLinks(j.key)+
  (preview?'<button class="goPending" data-job="'+here.hash+'">前面还有未完成的步骤　·　回到 '+here.key+' ›</button>':'')+
  (j.hint?'<p class="gHint">'+j.hint+'</p>':'')+
  '<div class="readyKit"><b>准备</b>'+j.kit+'</div>'+
  (j.chapter>=2&&j.chapter<=10?'<p class="gSafe">成人操作刀锯和电气。加工、接线时断电拆桨。尺寸单位 mm。</p>':'')+
  '<section class="how"><h3>怎么做</h3><ol>'+taskText(j).map(line=>'<li>'+line+'</li>').join('')+'</ol></section>'+
  refPanel(j,ready)+
  '<div class="gPass '+(j.hold?'stop':'')+'"><b>'+(j.hold?'通过再继续':'做完核对')+'</b>'+j.pass+
  (j.hold&&!now&&!preview?'<label><input type="checkbox" id="confirmHold"> 我已核实上面的条件</label>':'')+'</div>'+
  '<details class="gNotes"><summary>记录实测值或问题 <span id="noteStatus"></span></summary><textarea maxlength="1800" rows="4" id="noteField" aria-label="本步记录" placeholder="例如重量、试片状态、需要调整的尺寸"></textarea></details>'+
  '<p class="gStorage"></p>'+
  '<p class="gSafe">用时为估计，另留等待完全固化和返工的时间。F1 手册第 '+lessons[j.chapter-1].manual+' 页。</p>'+
  (now?'<button data-undo>撤销本步完成标记</button>':'')+
  (j.key==='11.5'&&now&&!here?'<div class="gGoal">已完成地面检查清单。请留存记录和照片，待复核后再决定是否试飞。</div>':'')
}
function foot(j){
 const n=indexOf(j),now=checked(j.key),earlier=pending()&&indexOf(pending())<n
 const action=j.hold&&!now&&!earlier?'核对条件 ↓':now?(n===jobs.length-1?'查看进度':'下一步　›'):earlier?'继续 '+pending().key:n===jobs.length-1?'完成地面记录':'完成并继续　›'
 return '<button id="gBack" '+(!n?'disabled':'')+'>上一步</button><button id="gAdvance">'+action+'</button>'+
 (n+1<jobs.length?'<button id="gPreview" data-job="'+jobs[n+1].hash+'">预览下步</button>':'<button data-menu>目录</button>')
}
function menu(j){
 const first=pending()
 return '<p>已试胶、已裁板　·　共 '+lessons.length+' 章，'+jobs.length+' 步</p><p>预计动手约 '+Math.floor(effort/60)+' 小时 '+effort%60+' 分钟，另留固化、试验和返工时间。今天先做 1.1–1.3，约 35 分钟。</p>'+
  (first?'<button class="doNext" data-job="'+first.hash+'">继续 • '+caption(first)+'　›</button>':'<p>已完成地面检查目录。未验证项目仍需复核。</p>')+
  lessons.map((ch,i)=>{
   const children=jobs.filter(t=>t.chapter===i+1)
   return '<details '+(i+1===j.chapter?'open':'')+'><summary>'+pad(i+1)+'　'+ch.title+'<small>'+children.filter(t=>checked(t.key)).length+'/5</small></summary><p>'+ch.goal+'　约 '+minutes(ch)+' 分钟</p>'+
    children.map(t=>'<button data-job="'+t.hash+'" '+(t===j?'aria-current="step"':'')+'><span>'+(checked(t.key)?'✓ ':'')+caption(t)+'</span><small>'+t.time+' 分</small></button>').join('')+'</details>'
  }).join('')+'<p>浏览和预览不会打勾。进度和记录只保存在本浏览器，请另外保留测量原件。</p>'
}
export function makeGuide(api){
 let job,active=false,detail=false,scroll=0,fromDetail='',storageOK=true
 const stage=$('buildPlate'),panel=$('buildStep'),bar=$('buildBar'),body=$('buildBody'),footer=$('buildFoot'),dialog=$('buildMenu')
 const showMemory=()=>{
  body.querySelector('.gStorage').textContent=canSave()&&storageOK?'进度和记录只保存在此浏览器，换设备不会同步。':'此浏览器不能保存，请另记进度和实测数据。'
 }
 function mode(a,d=false){
  active=a;detail=d
  panel.hidden=!a
  document.body.classList.toggle('guided',a)
  document.body.classList.toggle('guideDetail',d)
  $('guideOpen').textContent=d?'‹ 回 '+job.key:a?'回整机':'跟着做'
  $('share').textContent=a?'复制这步':'复制链接'
  if(!a){stage.hidden=true;stage.innerHTML=''}
  if(dialog.open)dialog.close()
  if($('tasks').open)$('tasks').close()
  if($('plugs').open)$('plugs').close()
  $('plugClose').textContent=d?'回 '+job.key:'回模型'
  if(document.body.classList.contains('large'))$('fit').click()
 }
 function show(j,back=false){
  job=j;mode(true)
  bar.innerHTML='<button data-menu>目录</button><div><b>'+pad(j.chapter)+'　'+lessons[j.chapter-1].title+'</b><progress value="'+done()+'" max="'+jobs.length+'" aria-label="已完成步骤"></progress></div><span>'+done()+' / '+jobs.length+'</span><button id="gRefs">细节图 ↓</button>'
  $('gRefs').onclick=()=>{body.querySelector('.gDetails').scrollIntoView({block:'start'})}
  body.innerHTML=card(j,api.ready())
  footer.innerHTML=foot(j)
  $('gBack').onclick=()=>go(jobs[indexOf(j)-1])
  $('gAdvance').onclick=()=>{
   if(checked(j.key)){
    if(j===jobs.at(-1))openMenu()
    else go(jobs[indexOf(j)+1])
    return
   }
   if(pending()!==j){go(pending());return}
   const hold=$('confirmHold')
   if(hold&&!hold.checked){hold.focus();hold.scrollIntoView({block:'center'});return}
   setCheck(j.key,true)
   go(pending()||jobs.at(-1))
  }
  if($('confirmHold'))$('confirmHold').onchange=e=>{
   $('gAdvance').textContent=e.target.checked?(j===jobs.at(-1)?'完成地面记录':'完成并继续　›'):'核对条件 ↓'
  }
  const notes=$('noteField')
  try{notes.value=localStorage.getItem(notesKey(j))||''}catch{storageOK=false}
  if(notes.value)$('noteStatus').textContent='已记录'
  notes.oninput=()=>{
   try{localStorage.setItem(notesKey(j),notes.value);$('noteStatus').textContent='已保存'}
   catch{storageOK=false;showMemory();$('noteStatus').textContent='未保存'}
  }
  showMemory()
  const pic=illustration(j.scene)
  stage.hidden=!pic
  stage.innerHTML=pic
  if(api.ready())api.scene(pic?'whole':j.scene)
  body.querySelector('h2').focus({preventScroll:true})
  body.scrollTop=back?scroll:0
 }
 function openMenu(){
  $('menuList').innerHTML=menu(job)
  dialog.showModal();$('menuList').scrollTop=0
 }
 function go(j,replace=true){
  if(!j)return
  history[replace?'replaceState':'pushState'](null,'','#'+j.hash)
  show(j)
 }
 function start(hash='build'){
  go(jobs.find(j=>j.hash===hash)||pending()||jobs.at(-1),false)
 }
 function exit(){
  mode(false)
  history.replaceState(null,'','#map')
  if(api.ready())api.normal()
 }
 function inspect(scene){
  if(!api.ready())return
  scroll=body.scrollTop
  fromDetail=job.hash
  mode(false,true)
  history.pushState(null,'','#'+job.hash+'--'+scene)
  api.scene(scene)
 }
 function route(hash){
  if(!/^build(?:-|$)/.test(hash)){
   if(active||detail)mode(false)
   return false
  }
  const [key,target]=hash.split('--')
  const j=jobs.find(t=>t.hash===key)||pending()||jobs.at(-1)
  if(target&&api.ready()&&(j.refs.includes(target)||/^part-\d{2}$/.test(target))){
   job=j;mode(false,true);api.scene(target);return true
  }
  show(j,detail&&fromDetail===j.hash)
  return true
 }
 function click(e){
  if(e.target.dataset.flipPlate){stage.innerHTML=illustration(e.target.dataset.flipPlate);return}
  const b=e.target.closest('[data-learn],[data-job],[data-menu],[data-undo],[data-picture]')
  if(!b)return
  if(b.hasAttribute('data-menu'))openMenu()
  else if(b.hasAttribute('data-undo')){setCheck(job.key,false);show(job)}
  else if(b.dataset.job)go(jobs.find(t=>t.hash===b.dataset.job))
  else if(b.dataset.picture)inspect('part-'+byId[b.dataset.picture].num)
  else if(b.dataset.learn)inspect(b.dataset.learn)
 }
 for(const parent of [stage,panel,dialog])parent.addEventListener('click',click)
 stage.onkeydown=e=>{if(e.target.matches('g[data-picture]')&&['Enter',' '].includes(e.key)){e.preventDefault();click(e)}}
 $('plugs').addEventListener('close',()=>{
  if(detail&&location.hash.includes('--plug-'))$('guideOpen').click()
 })
 $('menuClose').onclick=()=>dialog.close()
 $('guideOpen').onclick=()=>{
  if(detail){
   history.replaceState(null,'','#'+job.hash)
   show(job,fromDetail===job.hash)
  }else if(active)exit()
  else start()
 }
 return {get active(){return active},get detail(){return detail},get hash(){return job.hash},start,route,exit}
}
