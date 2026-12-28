import {fitPanel} from './fit.js'
import {byId,stations,filterStations,sections,seatInfo,woodNotes,mapJump} from './station-list.js'
import {parts} from './details.js'
import {bonds} from './bonds.js'
const $=id=>document.getElementById(id)
const link=(id,body)=>'<button data-station-id="'+id+'">'+body+'</button>'
const bench='https://nju-felix.github.io/father-son-rc/DD01-v04-bench.html#'
const pageSize=4
export const numberList={
 start:0,rows:stations,focus:null,active:()=>false,
 get page(){return this.rows.slice(this.start,this.start+pageSize)},
 init(go,home,activate,redraw){
  const menu=$('numberGroup'),search=$('numberSearch')
  menu.innerHTML=sections.map(([id,label])=>'<option value="'+id+'">'+label+' · '+filterStations(id,'').length+'</option>').join('')
  this.update=(offset=0,scroll=true)=>{
   this.rows=filterStations(menu.value,search.value)
   this.start=Math.max(0,Math.min(offset,Math.floor((this.rows.length-1)/pageSize)*pageSize))
   const visible=this.page
   $('numberPage').textContent=this.rows.length?(1+this.start/pageSize)+' / '+Math.ceil(this.rows.length/pageSize):'0 / 0'
   for(const id of ['numPrev','numNext'])$(id).disabled=this.rows.length<=pageSize
   $('numWood').classList.toggle('on',menu.value==='wood')
   $('numberList').innerHTML=this.rows.map(s=>'<button data-station-id="'+s.id+'" class="'+(visible.includes(s)?'listed ':'')+(s.wood?'wood':'')+'" title="'+s.id+' '+s.title+'"><em>'+s.num+'</em><span>'+s.title+'</span></button>').join('')||'<span>没有匹配项，请切换分组或清空关键词。</span>'
   if(scroll)this.align()
   redraw()
  }
  this.align=()=>{
   const parent=$('numberList'),child=parent.children[this.start]
   if(child)parent.scrollTop=child.offsetTop-parent.offsetTop
  }
  this.filter=(val='all')=>{menu.value=val;search.value='';this.update()}
  menu.onchange=()=>{activate();this.filter(menu.value)}
  search.oninput=()=>{activate();this.update()}
  $('numWood').onclick=()=>{activate();this.filter(menu.value==='wood'?'all':'wood')}
  $('numAll').onclick=()=>{activate();this.filter()}
  $('numPrev').onclick=()=>{activate();this.update(this.start?this.start-pageSize:this.rows.length)}
  $('numNext').onclick=()=>{activate();this.update(this.start+pageSize>=this.rows.length?0:this.start+pageSize)}
  $('numberHome').onclick=home
  $('panel').addEventListener('click',e=>{
   const b=e.target.closest('[data-station-id]')
   if(b)go(b.dataset.stationId,b.dataset.joint)
  })
  this.update()
 },
 focusRow(s){
  if(!this.rows.includes(s))this.filter(s.wood?'wood':'all')
  const start=Math.floor(this.rows.indexOf(s)/pageSize)*pageSize
  if(start!==this.start)this.update(start)
  this.focus=s
 },
 // Only list joints that actually involve this part. Always offer a path to the
 // neighbour's other joints, even if the visible joint is a mechanical fastening.
 info(s,b,dimensions){
  const tail=b.id.at(-1)
  const more=b.seat?['seat'+tail,'link'+tail,'RT']:b.id.startsWith('horn')?['seat'+tail,'arm'+tail]:[]
  const sides=[...new Set([...b.base,...b.lift,...(b.context||[]),...more])]
  const near=sides.filter(k=>k!==s.id&&byId[k])
  const detail=b.id==='motor'?'断电拆桨。05 防火墙 → 06 原装架 → 01 电机（09 端盖属于电机）→ 10 桨夹 → 07 前桨 → 08 桨帽。轴向拉开只为辨认，勿拆电机端盖。按实物核对桨夹及垫片顺序。':s.wood?woodNotes[s.id==='P0'?'P0':s.id[0]]:''
  const extra=s.wood?'<a class="benchJump" target="_blank" rel="noopener" href="'+bench+mapJump(s.id)+'">剖面图 ↗</a>':''
  const sub=s.list.length>1?'<div class="jointPick">'+s.list.map(q=>'<button data-station-id="'+s.id+'" data-joint="'+q.id+'" aria-pressed="'+(q===b)+'">'+q.name+'</button>').join('')+'</div>':''
  const sheet=seatInfo[s.id]?'': '<button data-part="'+s.id+'">坐标与量距</button>'
  const nearby=near.map(k=>link(k,byId[k].num+' '+byId[k].title)).join('')
  return '<div class="stationTitle'+(s.wood?' wood':'')+'"><b>'+s.num+'</b><strong>'+s.title+'</strong><small>'+s.id+'</small>'+extra+'</div>'+
   '<div class="stationDims">'+(seatInfo[s.id]?'耳下双支承 · 试件尺寸待量':(s.info.size||dimensions(s.id)+'（外包）')+' mm　·　'+s.info.material)+'</div>'+
   fitPanel(s)+
   (detail?'<div class="stationNote">'+detail+'</div>':'')+
   (b.id==='motor'?'<div class="jointPick">'+['P0','mount','can','head','hub','PROP','nut'].map(k=>link(k,byId[k].num+' '+byId[k].short)).join('')+'</div>':'')+
   (sub?'<div class="jointLabel">这件与哪里拼接</div>'+sub:'')+
   '<details class="neighbours"><summary>相邻零件与尺寸</summary><div class="refs">'+sheet+nearby+'</div>'+
   near.filter(k=>parts[k]).map(k=>'<div>'+byId[k].num+' '+parts[k].title+'　'+(parts[k].size||dimensions(k))+' mm</div>').join('')+'</details>'
 }
}
export function resolveStation(id){
 return Object.prototype.hasOwnProperty.call(byId,id)?byId[id]:stations.find(s=>s.num===id)
}
export function representative(b){
 const key=b.seat?'seat'+b.id.at(-1):b.kit?b.base[0]:b.id==='motor'?'can':b.id
 return byId[key]||byId[b.lift[0]]||byId[b.base[0]]
}
export function jointFor(s,id){
 return s.list.find(b=>b.id===id)||bonds.find(b=>b.id===s.joint)
}
