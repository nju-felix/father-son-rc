import css from './panel.css'
import {media,samples} from './catalog.js'
import {plan} from './plan.js'
import {workshop} from './workshop.js'

const $=id=>document.getElementById(id)
const chip=k=>'<span><i style="background:'+media[k][1]+'"></i>'+media[k][0]+'</span>'
export function panel(guide,go){
 const rows=plan(guide),stage=$('stage')
 const scroll=guide?$('panelScroll'):document.querySelector('article')
 const explode=$(guide?'btnExplode':'explode')
 const tools=explode.parentElement,oldText=explode.textContent
 const prefix=guide?'#step-':'#'
 const style=document.createElement('style')
 style.textContent=css;document.head.append(style)
 document.body.classList.toggle('zGuide',guide)
 const tool=(id,text,cls='zOnly')=>'<button id="z'+id+'" class="'+(guide?'tool ':'')+cls+'">'+text+'</button>'
 tools.insertAdjacentHTML('afterbegin',tool('Toggle','粘贴',''))
 explode.insertAdjacentHTML('afterend',tool('Flip','翻面')+tool('Locate','定位')+tool('Labels','标注'))
 stage.querySelector('canvas').insertAdjacentHTML('afterend','<svg id="zOverlay" xmlns="http://www.w3.org/2000/svg"></svg><div id="zStamp" class="zOnly"></div>')
 ;(guide?$('cardContent'):$('desc')).insertAdjacentHTML('beforebegin','<div id="zBox"></div>')
 document.body.insertAdjacentHTML('beforeend','<dialog id="zIndex"><div class="zHead"><input id="zFind" type="search" placeholder="搜零件或编号" aria-label="搜索粘贴零件"><select id="zFilter" aria-label="按用胶筛选"><option value="">全部材料</option>'+Object.entries(media).map(([k,v])=>'<option value="'+k+'">'+v[0]+'</option>').join('')+'</select><button id="zClose">关闭</button></div><div class="zResults"></div></dialog>')
 let view,host,active=false,step,row,j,split,flip,locate,labels
 function index(){
  let html=''
  for(const [id,r] of Object.entries(rows)){
   if(r.review)continue
   for(const item of r.items){
    const text=[item.title,...item.keys,item.how].join(' ').toLowerCase()
    if(!text.includes($('zFind').value.trim().toLowerCase()))continue
    if($('zFilter').value&&!item.kinds.includes($('zFilter').value))continue
    html+='<button data-step="'+id+'" data-joint="'+item.id+'">'+id+'　'+item.title+'<small>'+item.kinds.map(chip).join('　')+'</small></button>'
   }
  }
  $('zIndex').querySelector('.zResults').innerHTML=html||'没有匹配的接头，换个关键词或材料。'
  $('zIndex').scrollTop=0
 }
 const browse=()=>{$('zFind').value='';$('zFilter').value='';index();$('zIndex').showModal();$('zClose').focus()}
 $('zFind').oninput=$('zFilter').onchange=index
 $('zClose').onclick=()=>$('zIndex').close()
 $('zIndex').onclick=e=>{
  const b=e.target.closest('[data-joint]')
  if(!b)return
  $('zIndex').close()
  go(b.dataset.step,b.dataset.joint)
 }
 function card(){
  const n=row.items.indexOf(j),count=row.items.length
  const title=!j?'本步免胶':row.review?'复查胶面':samples[j.keys[0]]?'边料试胶':'粘贴与固定'
  $('zBox').innerHTML='<div class="zHead"><span>'+title+(j?'　'+(n+1)+' / '+count:'')+'</span><button id="zBrowse">全部粘贴 ↗</button></div>'+
   (row.note?'<div class="zNote">'+row.note+'</div>':'')+
   (j?'<div class="zChooser">'+(count>1?'<button id="zPrev" aria-label="上一处">‹</button>':'')+
    '<select id="zPick" aria-label="本步接触面">'+row.items.map((q,i)=>'<option value="'+q.id+'" '+(j===q?'selected':'')+'>'+(i+1)+'　'+q.title+'</option>').join('')+'</select>'+
    (count>1?'<button id="zNext" aria-label="下一处">›</button>':'')+'</div>'+
    '<div class="zKinds">'+j.kinds.map(chip).join('　')+(!active?' <button id="zShow">查看胶面</button>':'')+'</div>'+
    '<div class="zHow">'+j.how+'</div>'+
    '<details><summary>怎么看胶面和尺寸</summary>同色标接触范围，透过零件也可见。两面着色不代表必须双面涂胶，细线加宽便于看清。X 从翼鼻向后，D 从中线向外，单位 mm。拆桨断电，成人操作。'+j.kinds.map(k=>'<p>'+media[k][2]+'</p>').join('')+'</details>':'<div class="zHow">点「分解」核对零件，或查全部粘贴位置。</div>')
  $('zBrowse').onclick=browse
  if(!j)return
  const measure=document.createElement('canvas').getContext('2d')
  measure.font='600 13px system-ui, sans-serif'
  if($('zPick').clientWidth<measure.measureText($('zPick').selectedOptions[0].text).width+31){
   const title=document.createElement('div')
   title.className='zName'
   title.textContent=j.title
   $('zBox').querySelector('.zChooser').after(title)
  }
  $('zPick').onchange=e=>open(e.target.value)
  if($('zShow'))$('zShow').onclick=()=>open(j.id)
  if(count>1){
   $('zPrev').onclick=()=>open(row.items[(n+count-1)%count].id)
   $('zNext').onclick=()=>open(row.items[(n+1)%count].id)
  }
 }
 function refresh(){
  if(!active||!view)return
  $('zStamp').textContent=(locate?'整机定位':row.review?'仅复查':split?'分解':'合拢')+' · '+(locate?'红圈示意':'接触面透显')
  $('zLocate').hidden=!!samples[j.keys[0]]
  $('zLocate').textContent=locate?'局部':'定位'
  $('zFlip').classList.toggle('on',flip)
  $('zLabels').classList.toggle('on',labels)
  explode.classList.toggle('on',split&&!locate)
  explode.disabled=false
  explode.textContent=split&&!locate?'合拢':'分解'
  view.show(j,{split,flip,locate,labels})
 }
 function hash(id){
  const h=prefix+step+(id?'/bond/'+id:'')
  if(location.hash!==h)history.replaceState(null,'',h)
 }
 function open(id,auto=false){
  j=row.items.find(x=>x.id===id)||row.items[0]
  if(!j)return
  active=true;labels=true;flip=locate=false
  // The stack overview shows the height and clear cable tunnel before separation.
  split=!(step==='3.8'&&!id)
  document.body.classList.add('zMode')
  $('zToggle').textContent='回本步'
  if(!auto)hash(j.id)
  if(host){host.controls.enabled=false;host.prepare?.()}
  card();refresh();scroll.scrollTop=0
 }
 function close(restore=true){
  if(!active)return
  active=false
  if(host){view.close();host.controls.enabled=true}
  document.body.classList.remove('zMode')
  $('zToggle').textContent='粘贴'
  explode.textContent=oldText;explode.classList.remove('on')
  if(restore){hash();card();if(host)host.restore()}
 }
 $('zToggle').onclick=()=>active?close():j?open(j.id):browse()
 $('zFlip').onclick=()=>{flip=!flip;refresh()}
 $('zLocate').onclick=()=>{locate=!locate;refresh()}
 $('zLabels').onclick=()=>{labels=!labels;refresh()}
 explode.addEventListener('click',e=>{
  if(!active)return
  e.stopImmediatePropagation();split=locate||!split;locate=false;refresh()
 },true)
 return {
  get active(){return active},
  init(options){
   host=options;view=workshop({...host,guide,overlay:$('zOverlay')})
   if(active){host.controls.enabled=false;refresh()}
  },
  step(id,joint){
   close(false)
   step=String(id);row=rows[step];j=row.items[0]
   if(j&&(joint||(!row.review&&!(guide&&step==='1'))))open(joint,true)
   else card()
  },
  close,refresh,
  choose(id){
   const choice=row.items.find(x=>x.id===id)||row.items.find(x=>x.keys.includes(id))
   if(choice&&!active){j=choice;card()}
  },
  open
 }
}
