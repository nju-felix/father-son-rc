import {fitPanel,book} from './fit.js'
import {placementRows,panels,accents,fmt,span,lateral,getRow,isBottom} from './placement-data.js'
import {stations,byId} from './station-list.js'
const $=id=>document.getElementById(id)
const btn=(id,s)=>'<button data-put="'+id+'">'+s+'</button>'
const stationTitle=id=>byId[id].num+'　'+byId[id].title
const axes=(a,b,c)=>'<div class="placeAxes"><div>X 向后<b>'+a+'</b></div><div>Y 向右<b>'+b+'</b></div><div>Z 向上<b>'+c+'</b></div></div>'
const label=(text,x,y)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle" fill="#18394b" stroke="white" stroke-width="4" paint-order="stroke" font-size="12" font-weight="bold">'+text+'</text>'
const path=(points,color,dash=false)=>'<polyline points="'+points.join(' ')+'" fill="none" stroke="'+color+'" stroke-width="'+(dash?1.35:2.4)+'" stroke-linecap="round" stroke-linejoin="round" '+(dash?'stroke-dasharray="5 4"':'')+'/>'
const dot=([x,y],c)=>'<circle cx="'+x+'" cy="'+y+'" r="5" fill="'+c+'" stroke="#fff" stroke-width="2"/>'
export function makePlacement(api){
 const panel=$('placePanel'),tags=$('placeLabels'),selector=$('placeSelect')
 let active=false,focus=null,group,rows,slant=false,zoom=false
 const jump=id=>open(id==='bay'?'41':byId[id]?.num||id)
 $('placeOpen').onclick=()=>open('top')
 $('placeTabs').innerHTML=panels.map(p=>btn(p.id,p.name)).join('')
 selector.innerHTML='<option value="">按编号查 94 个零件…</option>'+stations.map(s=>'<option value="'+s.num+'">'+stationTitle(s.id)+'　'+s.id+'</option>').join('')
 selector.onchange=()=>open(selector.value||group.id)
 const step=d=>open(String(1+((+focus?.num||0)+d+93)%94))
 const handle=e=>{
  const b=e.target.closest('button')
  if(!b)return
  if(b.dataset.put)jump(b.dataset.put)
  if(b.dataset.installPart)api.detail(b.dataset.installPart,focus?.num||group.id)
  if(b.id==='placeExit')api.home()
  if(b.id==='placeAngle'){slant=!slant;aim()}
  if(b.id==='placeZoom'){zoom=!zoom;aim()}
  if(b.id==='placeFit'){slant=false;zoom=false;aim()}
  if(b.id==='placePrev')step(-1)
  if(b.id==='placeNext')step(1)
 }
 for(const el of [panel,tags,$('placeTools')])el.onclick=handle
 function hide(){
  active=false;panel.hidden=true;document.body.classList.remove('placing')
  tags.replaceChildren()
 }
 function open(key){
  if(active)hide()
  const id=getRow(key)?.id
  rows=api.rows(placementRows)
  focus=rows[id]||null
  group=panels.find(p=>p.id===(focus?.group||key))||panels[0]
  api.base(isBottom(group.id))
  active=true;slant=zoom=false
  panel.hidden=false;document.body.classList.add('placing')
  selector.value=focus?.num||''
  for(const b of $('placeTabs').children)b.setAttribute('aria-pressed',b.dataset.put===group.id)
  const keys=focus?[id]:group.keys
  const other=stations.filter(s=>rows[s.id].group===group.id&&!keys.includes(s.id))
  const jumpRow=r=>'<button data-put="'+r.id+'"><span>'+r.num+' · '+r.name+'</span><b>'+r.short+' ›</b></button>'
  $('placeRead').innerHTML=(focus?
   '<div class="placeName"><button id="placePrev" aria-label="上一件">‹</button><b>'+stationTitle(id)+'</b><button id="placeNext" aria-label="下一件">›</button></div>'+
   '<div class="placeSmall">'+focus.kind+'　·　'+id+'　/　mm</div>'+axes(...focus.anchor.map(fmt))+
   '<div class="placeActions"><button data-install-part="'+id+'">看安装细节 ›</button>'+btn(group.id,'回'+group.name+'定位')+'</div>'+
   fitPanel(byId[focus.id])+
   '<p>'+focus.note+'</p><b>模型外廓 · mm</b>'+axes(...focus.box.map(span))+
   '<p class="placeSmall">放大局部显示 ΔX、ΔY 外廓投影，含突出物。孔位、切口、支座高度按手里实物复量。</p>':
   '<h3>'+group.title+'</h3><div class="placeRows">'+keys.map(k=>jumpRow(rows[k])).join('')+'</div><p>'+group.hint+'</p>')+
   '<a class="fitBook" href="'+book+'" target="_blank" rel="noopener">R7 安装图册 · 8 张图和 94 件明细 ↗</a>'+
   '<div class="placeSmall">从主翼窄端中点 X0 向后量，距中线左负右正。翼板中面 Z0，上表面 Z2.5。图上尺寸为设计值，单位 mm。'+(isBottom(group.id)?'腹面朝上时按飞机自身左右认件。':'')+'</div>'+
   '<div class="placeMore">'+other.map(s=>btn(s.id,stationTitle(s.id))).join('')+'</div>'+
   '<a href="https://nju-felix.github.io/father-son-rc/DD01-v04-paint-A4.pdf#page=5" target="_blank" rel="noopener">电池托板 1:1 · 拼接图第 5 页 ↗</a><br>'+
   '<a href="https://nju-felix.github.io/father-son-rc/DD01-v04-positions.csv" download>下载 94 件默认位置表 ↓</a>'
  tags.innerHTML=(focus?[focus]:keys.map(k=>rows[k])).map((r,i)=>
   '<button data-put="'+r.id+'" style="--accent:'+accents[i]+'"><b>'+r.num+' '+r.name+'</b><span>'+r.short+'</span></button>').join('')
  panel.scrollTop=0
  api.refresh();aim()
 }
 function aim(){
  if(!active)return
  const detail=zoom&&focus
  const [x,y,z]=detail?focus.anchor:[250,0,0]
  const [w,h]=detail?focus.box.slice(0,2).reverse().map(([a,b])=>Math.max(90,(b-a)*1.4+40)):
   [914,650]
  const frame=({nose:[35,0,0,245,280],cabin:[151,0,20,225,393],lid:[138,0,22,214,330],
   controls:[412,0,6,616,280],tail:[427,0,0,924,330],foot:[166,0,0,706,430]})[group.id]
  const box=zoom&&!detail&&frame?frame:[x,y,z,w,h]
  $('placeZoom').hidden=!focus&&!frame
  $('placeZoom').textContent=zoom?'全机定位':'放大局部'
  $('placeAngle').textContent=slant?'回正视':'斜看'
  api.aim(box,isBottom(group.id),slant)
 }
 function render(project,w,h){
  const P=v=>project(api.vector(...v)).map(Math.round)
  const ids=focus?[focus.id]:group.keys
  const pts=ids.map((id,i)=>({r:rows[id],i,p:P(rows[id].anchor)}))
  let svg=''
  if(!zoom){
   const origin=P([0,0,0])
   svg+=path([origin,P([525,0,0])],'#315470',true)+dot(origin,'#16344b')+label('X0',origin[0]-17,origin[1]-7)
  }
  if(focus&&!zoom){
   const [x,y,z]=focus.anchor
   const from=P([x,0,z]),to=P(focus.anchor)
   svg+=path([P([0,0,z]),from,to],'#ca5419',true)
   if(Math.abs(y)>75)svg+=label(lateral(y),(from[0]+to[0])/2,(from[1]+to[1])/2-8)
   if(Math.abs(x)>30)svg+=label('X'+fmt(x),from[0]+(from[0]<to[0]?-28:28),from[1]+4)
  }
  // Dimension the actual XY envelope while the part is enlarged. Keep the
  // endpoints attached to the geometry if the camera has been orbited.
  if(zoom&&focus&&!slant){
   const [[x0,x1],[y0,y1]]=focus.box,z=focus.anchor[2]
   const dim=(p,q,t,offset)=>{
    const dx=q[0]-p[0],dy=q[1]-p[1],len=Math.hypot(dx,dy)
    if(len<12)return
    const n=[-dy/len,dx/len],shift=(a,v)=>a.map((c,i)=>c+n[i]*v)
    const a=shift(p,offset),b=shift(q,offset),c='#af4a13'
    const mid=shift([(a[0]+b[0])/2,(a[1]+b[1])/2],Math.sign(offset)*11)
    if(mid[0]<33||mid[0]>w-33||mid[1]<53||mid[1]>h-50)return
    svg+=path([p,a,b,q],c,true)+path([a,b],c)+dot(a,c)+dot(b,c)+label(t,mid[0],mid[1]+4)
   }
   const d=isBottom(group.id)?-1:1
   const v=d>0?y1:y0
   dim(P([x0,v,z]),P([x1,v,z]),'ΔX '+fmt(x1-x0),-14)
   dim(P([x1,y0,z]),P([x1,y1,z]),'ΔY '+fmt(y1-y0),d*14)
  }
  // Keep each marker tied to its real point while the four labels stay outside the model.
  pts.sort((a,b)=>a.p[1]-b.p[1])
  if(group.id==='bottom'&&!focus){
   const center=p=>Number(['RB','B0'].includes(p.r.id))
   pts.sort((a,b)=>center(a)-center(b))
  }
  for(let j=0;j<pts.length;j+=2){
   pts.slice(j,j+2).sort((a,b)=>a.p[0]-b.p[0]).forEach(({r,p,i},k)=>{
    const el=tags.children[i],c=accents[i],a=k?w-el.offsetWidth-9:9,b=j?h-el.offsetHeight-51:8
    el.style.transform='translate('+a+'px,'+b+'px)'
    const x=a+el.offsetWidth/2,y=j?b:b+el.offsetHeight
    for(const line of r.paths)svg+=path(line.map(P),c,r.id==='BBlead')
    svg+=path([[x,y],[x,y+(j?-7:7)],p],c,true)+dot(p,c)
   })
  }
  return svg
 }
 return {open,jump,hide,aim,render,get active(){return active},get hash(){return 'place-'+(focus?.num||group.id)},
  get cabin(){return group.id==='cabin'||['BF','BR','PL','PR'].includes(focus?.id)}}
}
