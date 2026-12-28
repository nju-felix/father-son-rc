// Reference the embedded PNGs directly, even when opened from a local HTML file.
const urls={}
export function readArt(data){
 const end=20+new DataView(data.buffer).getUint32(12,true)
 const doc=JSON.parse(new TextDecoder().decode(data.subarray(20,end)))
 const sources=doc.images.map(({bufferView,mimeType})=>{
  const {byteOffset,byteLength}=doc.bufferViews[bufferView]
  return URL.createObjectURL(new Blob([data.subarray(end+8+byteOffset,end+8+byteOffset+byteLength)],{type:mimeType}))
 })
 for(const [key,{image}] of Object.entries(doc.extras.dd01.livery))urls[key]=sources[image]
}
function figure(key,w,h,transform){
 return '<image class="art" href="'+urls[key]+'" width="'+w+'" height="'+h+'" transform="'+transform+'"/>'
}
export function boardArt(belly=false){
 return figure(belly?'bottom':'top',840,484,'translate(45.7 45) scale(.415)')
}
export function pieceArt(id,x,y,w,h){
 if(id==='A')return figure('top',w,h,'translate('+x+' '+y+')')
 if(id==='H')return figure('lid',h,w,'matrix(0 -1 1 0 '+x+' '+(y+h)+')')
 if(id==='EL'||id==='ER')return figure('elev'+id[1],w,h,'translate('+x+' '+y+')')
 const key={SL:'wallL',SR:'wallR',FL:'tipLout',FR:'tipRout',K:'crestL'}[id]
 if(!key)return ''
 return figure(key,id.startsWith('S')?275:w,h,'translate('+x+' '+(y+h)+') scale(1 -1)')
}

// Camera and captions are shared by links sent from desktop and mobile.
const artViews={
 all:['整机','白底配蓝橙双线。拖动模型看翼尖内外侧，点下方部位看近景。'],
 top:['翼顶','A · 两枚 76 mm 方幅机徽，中心 X250、距中线左右各 161。小机长和纸飞机在横杆后面。'],
 left:['左翼','纸燕小机长 · 左右从机尾朝机头看。图案避开横杆、舵机座和拉杆。',[342,-165,3],[.001,1,0],152],
 right:['右翼','折纸小飞机 · 不在走线、贴带和舵缝区上色。',[342,165,3],[.001,1,0],152],
 lid:['舱盖','H · 32 mm 方幅小机徽。左边 10 mm 和六道通风口留白。',[138,0,49],[0,1,.001],157],
 wallL:['左舱壁','SL · 鲨鱼嘴朝机头。顶边避开合页，底边留 8 mm。',[136,-29,24],[0,.04,1],158],
 wallR:['右舱壁','SR · 机头在右，DD-01 字样正读。',[136,29,24],[0,.04,-1],158],
 tip:['翼尖','FL / FR · 蓝橙斜纹和黄星，底边 8 mm 留白。',[430,-418,48],[0,.05,1],135],
 bottom:['翼底','深色双带配橙条，避开横杆和接头。升降副翼只薄涂，不贴厚纸。']
}
export function artControls(api){
 const el=document.getElementById('paintQuick'),open=document.getElementById('paintOpen')
 const tabs=el.querySelector('div'),note=el.querySelector('p')
 let key=''
 function set(next){
  key=next
  el.hidden=!key
  open.textContent=key?'收起涂装':'涂装特写'
  open.setAttribute('aria-expanded',!!key)
  if(key){
   note.textContent=artViews[key][1]
   for(const b of tabs.children)b.classList.toggle('on',b.dataset.face===key)
  }
 }
 function aim(){
  const row=artViews[key]
  if(row?.[2])api.frame(row[2],row[3],row[4])
 }
 function show(id){
  if(!Object.hasOwn(artViews,id))id='all'
  api.start(id==='bottom'?2:id==='top'?1:0)
  set(id);aim()
 }
 tabs.innerHTML=Object.entries(artViews).map(([k,[title]])=>'<button data-face="'+k+'">'+title+'</button>').join('')
 tabs.onclick=e=>{if(e.target.dataset.face)show(e.target.dataset.face)}
 open.onclick=()=>key?api.start(0):show('all')
 return {show,aim,close:()=>set(''),get hash(){return key?'livery-'+key:''}}
}
