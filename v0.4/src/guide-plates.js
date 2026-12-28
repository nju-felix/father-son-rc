// Draw the actual F1 outlines. The thumbnails deliberately use different scales.
import {boardArt,pieceArt} from './livery-web.js'
import {bins,partName} from './guide-data.js'
const shapes=Object.assign({},...__PLAN__.sheets.slice(0,2))
const path=id=>shapes[id].map(ring=>'M'+ring.map(pt=>pt.join(',')).join(' ')+'Z').join('')
export function inventory(){
 return '<div class="bins">'+bins.map(({title,ids},i)=>'<section class="bin b'+i+'"><span>'+title+'<small>'+ids.length+' 件</small></span>'+
 ids.map(id=>{
  const xs=shapes[id][0].map(p=>p[0]),ys=shapes[id][0].map(p=>p[1])
  const [x,y]=[Math.min(...xs),Math.min(...ys)]
  const w=Math.max(...xs)-x,h=Math.max(...ys)-y
  // Rotate/flip the outlines and art together for a readable face-up thumbnail.
  const turn=/^(S[LR]|F[LR]|K)$/.test(id)?'translate(0 '+(2*y+h)+') scale(1 -1)':''
  return '<button data-picture="'+id+'" aria-label="'+id+' '+partName(id)+'"><svg viewBox="'+[x-2,y-2,w+4,h+4].join(' ')+'" aria-hidden="true"><g transform="'+turn+'"><path fill-rule="evenodd" vector-effect="non-scaling-stroke" d="'+path(id)+'"/>'+pieceArt(id,x,y,w,h)+'</g></svg><b>'+id+'</b><small>'+partName(id)+'</small></button>'
 }).join('')+'</section>').join('')+'</div>'
}
const text=(x,y,s,c='')=>'<text x="'+x+'" y="'+y+'" class="'+c+'">'+s+'</text>'
const stroke=(d,c='')=>'<path d="'+d+'" class="line '+c+'"/>'
const frame=(name,svg)=>'<svg viewBox="0 0 440 296" class="learnDrawing" aria-label="'+name+'" role="img">'+svg+'</svg>'
function plan(marks,belly=false){
 // Transform F1 sheet coordinates into a top view, narrowing by 0.415.
 const X=d=>220+.415*d,Y=x=>45+.415*x
 const dim=(x,y)=>'<circle cx="'+x+'" cy="'+y+'" r="3.4" fill="#dc541c"/>'
 return frame('主翼俯视，窄端向上',
 '<path class="board" transform="translate(33.25 41.68) scale(.415)" d="'+path('A')+'"/>'+
 boardArt(belly)+stroke('M220 36V261','center')+dim(220,45)+dim(220,Y(484))+
 text(220,24,'机头 · X0','hot')+
 text(150,165,belly?'R　右':'L　左')+text(290,165,belly?'L　左':'R　右')+
 (belly?
  stroke('M'+X(-326)+' '+Y(326)+'H'+X(326),'strong')+
  [-1,1].map((v,i)=>{
   const u=X(v*17),a=X(v*307)
   return '<rect x="'+(u-3.32)+'" y="45" width="6.64" height="18.7" class="fixed"/>'+
    '<rect x="'+(a-6.22)+'" y="'+Y(313)+'" width="12.44" height="4.77" class="free"/>'+
    stroke('M'+u+' 57L'+(u+v*48)+' 43 M'+a+' 175V145')+
    text(u+v*62,43,i?'UL':'UR')+text(a,134,i?'JL':'JR')
  }).join('')+
  text(220,211,'RB 翼底横杆 X326')+
  text(220,274,'翼底朝上，按板上已写的左右标记找位置','hot'):
  marks?
  stroke('M'+X(-326)+' '+Y(326)+'H'+X(326),'strong')+text(105,202,'X326 横杆')+
  '<rect class="activeBoard" x="'+X(-19)+'" y="'+Y(70)+'" width="15.77" height="62.25" />'+
  stroke('M208 45V174 M232 45V174')+stroke('M214 75H135 M226 136H350')+
  text(102,79,'X70')+text(385,141,'X220')+text(220,277,'翼顶托板 X70–220   ·   横杆上下对齐'):
  stroke('M203.4 41V30H145 M236.6 41V30H295')+text(109,34,'宽 80')+
  text(220,152,'中心线','tag')+text(220,201,'A　主翼','tag')+
  stroke('M46 251V271 M394 251V271 M46 264H176 M264 264H394')+
  text(220,269,'翼展 840')+text(220,290,'宽后缘 · 固定段到 X484','hot')
 ))
}
function tail(){
 return frame('后缘试拼示意，左右两片活动舵面的前边比固定后缘靠前 20 mm',
  text(220,23,'↑ 机头方向　·　主翼上表面')+
  '<path class="board" d="M18 54H422V157H387V132H266V157H174V132H53V157H18Z"/>'+
  text(220,85,'A　主翼')+text(115,120,'X464','hot')+text(325,120,'X464','hot')+text(220,144,'X484')+
  [[18,157,35,'TL'],[56,132,115,'EL'],[174,157,92,'T0'],[269,132,115,'ER'],[387,157,35,'TR']].map(([x,y,w,id])=>
   '<g data-picture="'+id+'" tabindex="0" role="button" aria-label="查看'+id+'"><rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+(201-y)+'" class="'+(y===157?'fixed':'free')+'"/>'+text(x+w/2,184,id,'white')+'</g>').join('')+
  stroke('M18 208H422','center')+text(220,229,'五块尾端齐 X525')+text(220,257,'青色固定　·　橙色活动　·　仅试拼')+text(220,282,'每片活动舵面两端各留 1 mm','hot'))
}
function bevel(){
 return frame('5 mm 舵面前缘倒角，保留上边，削掉下前角',
  text(220,28,'侧面放大　·　机头在左')+
  '<path class="board" d="M32 95H159V177H32Z"/><path class="fixed" d="M169 95H410V177H251Z"/>'+
  '<path class="offcut" d="M169 95L251 177H169Z"/>'+
  stroke('M169 95L251 177','cut')+
  text(96,140,'A 不削')+text(316,142,'EL / ER','white')+text(199,166,'45°','hot')+
  stroke('M169 95V58H235')+text(310,62,'保留前上棱')+
  stroke('M169 187V214 M251 187V214 M169 205H251')+text(210,232,'底面退 5 mm')+
  text(220,270,'削去虚线三角区，铰链胶带只贴顶面'))
}
const figures={sheet:inventory,axis:()=>plan(false),marks:()=>plan(true),underside:()=>plan(true,true),tail,bevel}
const names={sheet:'对照轮廓找裁件',axis:'找正面和中线',marks:'翼顶定位',underside:'翼底定位',tail:'从机尾看左右',bevel:'倒角 45°'}
export function illustration(key){
 if(!figures[key])return ''
 return '<div class="plateTitle"><b>'+names[key]+'</b>'+(['marks','underside'].includes(key)?'<button data-flip-plate="'+(key==='marks'?'underside':'marks')+'">'+(key==='marks'?'翻到翼底':'翻回翼顶')+'</button>':'')+'<span>'+({sheet:'点编号看零件 · 各自缩放',tail:'点色块看安装 · 非等比'}[key]||'单位 mm · 示意图')+'</span></div>'+figures[key]()
}
