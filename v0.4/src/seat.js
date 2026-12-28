// Teaching overlay only. Local X runs aft, Y is height above the wing,
// Z is lateral. Box centres are converted to installed coordinates in mm.
import * as T from 'three'
const V=(x,y,z)=>new T.Vector3(x,y,z)
const ink=0x244253,wood=0xeabc75,edge=0x97602d,ab=0x9a47cb,foam=0xf0712c,blue=0x16658b
const defaults={H:14,D:28,t:3,L:6}
const settings={L:{...defaults},R:{...defaults}}
export const seatState={stage:'all',labels:[],cut:'',centre:0,radius:40,profile:false}
const stages=[['all','总分解'],['stack','① 叠木片'],['foot','② 贴主翼'],['ear','③ 锁安装耳'],['arm','④ 装摆臂']]
const fmt=n=>String(Math.round(n*100)/100)
const side=b=>b.id.endsWith('R')?'R':'L'

export function seatSpec({H,D,t,L}){
 const n=Math.ceil((H+1)/t-1e-9),h=n*t,legs=Math.ceil(9/t-1e-9),bridge=n-legs
 const edgeSpace=Math.min(D/2-12,20-D/2)
 return {H,D,t,L,n,h,legs,bridge,edgeSpace,clearance:h-H,bite:L-2}
}
function explain(s,key){
 const {n,t,h,H,D,legs,bridge,bite,edgeSpace}=s
 const stage=seatState.stage
 const notes={
  all:'断电拆桨。先量两耳孔中心距 D、耳下到壳底 H、木厚 t 与螺钉头下长度 L。前座靠机头，底部留过线口，后座为整叠。先做余料样件。',
  stack:'先在余料上放样。8 沿机身，18 横跨机身，前后内距 24。木对木各重合面薄涂环氧 AB 胶，夹平至完全固化。前座下层两侧各留一脚，中间空 6，顶部整片跨接。不要把胶挤进通道。',
  foot:'先试插头能否穿过前座。穿不过就停，别把线封在里面。离机转印耳孔、试导孔和试锁，取下舵机再粘。木座朝下的橙色足印与翼顶裸 PP 用试验合格的泡沫胶。夹平固化，两座同高。用余料试剥离、抗拔和侧推，失败就停。',
  ear:'确认预钻孔与两耳对正。木座与主翼完全固化后两耳各用一枚配套螺钉锁在木座上，勿压裂耳片。机壳不粘，不把螺钉拧到 PP 里。',
  arm:'先不装摆臂。拆桨并隔离电机三相，空载通电回中，再断电。摆臂和拉杆接近直角，锁中心螺钉，快调器能转且防脱。复查四向、混控四角、回中与出线。'
 }
 const warning=bite>=bridge*t?'前螺钉会触及过线口！保持断电，改用匹配的短螺钉或重新设计。':edgeSpace<2?'孔心过于靠边，先重画支承并做试件。':'孔边余料、耳厚、线径和螺纹抗拔均待实测。此处不判定强度合格。'
 return '<p>'+notes[stage]+'</p>'+
  '<div class="seatMath"><strong>'+key+' 侧 · 一套试件</strong>　高 '+fmt(h)+' mm，壳底余 '+fmt(h-H)+' mm<br>'+
  '前座　底脚 8×6×'+t+' 各 '+legs+' 片，跨片 8×18×'+t+' 共 '+bridge+' 片<br>后座　8×18×'+t+' 共 '+n+' 片<br>'+
  '线口净宽 6，高 '+fmt(legs*t)+'。耳孔中心距 '+D+'，孔心至最近木边 '+fmt(edgeSpace)+'。按耳厚 2 估算，螺钉入木 '+fmt(bite)+'，前座跨片总厚 '+fmt(bridge*t)+'。</div>'+
  '<div class="seatAlert">'+(seatState.cut==='depth'?'螺钉尖到线口上沿的余量按跨片总厚减入木深度计算，未计公差、沉头与压缩。':seatState.cut==='port'?'从机头向后看前座，后座暂隐藏。三芯线只作示意，实测插头和护套。':'')+warning+'</div>'
}
export function seatControls(root,b,redraw){
 const k=side(b),opts=settings[k]
 seatState.stage='all';seatState.profile=false;seatState.cut=''
 root.innerHTML='<div class="seatTabs">'+stages.map(([id,label])=>'<button data-seat-step="'+id+'">'+label+'</button>').join('')+'</div>'+
  '<div class="seatLegend"><span>木对木 · AB 胶</span><span>木对翼 · 泡沫胶</span><span>两耳 · 螺钉</span></div>'+
  '<div class="seatAdjust"><button data-cut="depth">螺钉透视</button><button data-cut="port">看过线口</button><button id="seatSide">看正侧面</button><button id="seatEdit">调整示例尺寸</button></div>'+
  '<div id="seatMeasures" hidden><p>用量尺比对，输入仅在当前页面试算，左右分别保留。全部为 mm。</p>'+
  [['D','耳孔距',26,32,.1],['H','耳下高',13,18,.1],['t','板厚',2.5,4,.1],['L','螺长',4,10,.5]].map(([name,title,min,max,step])=>
  '<label>'+title+' '+name+'<input type="range" data-size="'+name+'" min="'+min+'" max="'+max+'" step="'+step+'" value="'+opts[name]+'"><output>'+opts[name]+'</output></label>').join('')+
  '<button id="seatDefault">恢复本侧示例值</button></div>'+
  '<div id="seatGuide"></div><div class="unit">示例按机壳 23×12、座内距 24、每边外扩 8 试摆。叠高向上取整到整层，壳底预留至少 1。量不到的尺寸不要猜。前座 X331–339，后座 X363–371，舵机中心 X351、距中线 223.5。R7 从两脚中间穿线，取消 X334 贴带。先验穿插头、弯线和跨杆间隙。装后复称，复核重心和连杆高度。</div>'+
  '<div class="refs"><button data-scene="plug-link">拉杆特写</button><button data-wire="lead'+k+'">核对这侧原线</button><a class="benchJump" target="_blank" rel="noopener" href="https://nju-felix.github.io/father-son-rc/DD01-v04-bench.html#seat">量法图 ↗</a></div>'
 const update=()=>{
  for(const el of root.querySelectorAll('[data-seat-step]'))el.setAttribute('aria-pressed',String(seatState.stage===el.dataset.seatStep))
  for(const el of root.querySelectorAll('[data-cut]'))el.setAttribute('aria-pressed',String(seatState.cut===el.dataset.cut))
  root.querySelector('#seatGuide').innerHTML=explain(seatSpec(opts),k==='L'?'左':'右')
  root.querySelector('#seatSide').textContent=seatState.profile?'看斜面':'看正侧面'
 }
 root.onclick=e=>{
  const btn=e.target.closest('button')
  if(!btn)return
  if(btn.id==='seatEdit'){
   const f=root.querySelector('#seatMeasures')
   f.hidden=!f.hidden;btn.textContent=f.hidden?'调整示例尺寸':'收起尺寸'
   return
  }
  if(btn.dataset.cut){
   const which=seatState.cut=btn.dataset.cut
   seatState.profile=which==='depth'
   seatState.stage=which==='depth'?'ear':'foot'
   update();redraw('join');return
  }
  if(btn.dataset.seatStep){
   seatState.stage=btn.dataset.seatStep
   seatState.profile=false;seatState.cut=''
  }
  else if(btn.id==='seatSide'){seatState.cut='';seatState.profile=!seatState.profile}
  else if(btn.id==='seatDefault'){
   Object.assign(opts,defaults)
   for(const v of root.querySelectorAll('[data-size]'))v.nextSibling.textContent=v.value=opts[v.dataset.size]
  }else return
  update();redraw(!!btn.dataset.seatStep)
 }
 root.oninput=e=>{
  const v=e.target
  if(!v.dataset.size)return
  opts[v.dataset.size]=+v.value
  v.nextSibling.textContent=v.value
  update();redraw(false)
 }
 update()
}

// All elements are built at exploded or assembled positions; no scale morphing.
export function buildSeat(group,b,apart,overview=false){
 const key=side(b),sg=key==='L'?1:-1,stage=seatState.stage
 const {H,D,t,L,n,h,legs,bridge,bite}=seatSpec(overview?defaults:settings[key])
 const depth=!overview&&seatState.cut==='depth'&&!apart,port=!overview&&seatState.cut==='port'&&!apart
 const margin=bridge*t-bite
 const all=stage==='all',stack=stage==='stack',foot=stage==='foot',ear=stage==='ear',arm=stage==='arm'
 const withServo=overview||all||ear||arm
 const origin=V(351,2.5,sg*223.5)
 const labels=overview?[]:(seatState.labels=[])
 const point=(x,y,z=0)=>V(x,y,z).add(origin)
 const label=(a,x,y,z=0)=>labels.push([a,point(x,y,z)])
 function mesh(color,g,x,y,z,outline=false){
  const m=new T.Mesh(g,new T.MeshStandardMaterial({color,roughness:.75,side:T.DoubleSide}))
  m.position.copy(point(x,y,z));group.add(m)
  // Reveal the actual embedded screw and the loom through both supports.
  if(depth&&(color===wood||color===blue&&g.type==='ExtrudeGeometry')){
   m.material.transparent=true;m.material.opacity=.24;m.material.depthWrite=false
  }
  if(outline){
   const lines=new T.LineSegments(new T.EdgesGeometry(g,28),new T.LineBasicMaterial({color:color===wood?edge:ink,transparent:true,opacity:.68}))
   lines.position.copy(m.position);group.add(lines)
  }
  return m
 }
 function box(c,x,y,z,a,b,d,e=true){return mesh(c,new T.BoxGeometry(a,b,d),x,y,z,e)}
 function cyl(c,x,y,z,r,H){return mesh(c,new T.CylinderGeometry(r,r,H,28),x,y,z)}
 // Pierced wood laminations and lug, schematic holes only.
 function plate(c,x,y,z,w,d,thick,drill){
  const p=new T.Shape()
  p.moveTo(-w/2,-d/2);p.lineTo(w/2,-d/2);p.lineTo(w/2,d/2);p.lineTo(-w/2,d/2);p.closePath()
  if(drill){
   const a=new T.Path()
   a.absarc(Math.sign(x)*D/2-x,0,.9,0,Math.PI*2,true);p.holes.push(a)
  }
  const g=new T.ExtrudeGeometry(p,{depth:thick,bevelEnabled:false})
  g.rotateX(-Math.PI/2)
  return mesh(c,g,x,y,z,c===wood||c===blue)
 }
 const base=apart?(stack?0:foot?14:all?5:0):0
 const gap=apart?(stack?3.6:all?1:0):0
 const high=h+base+(n-1)*gap
 const motorBase=high-H+(apart?(all?19:ear?16:0):0)
 const earY=motorBase+H
 if(!overview&&!stack){
  box(0xbde4ea,0,-2.5,0,56,5,32)
  const bar=cyl(0x293d4d,-25,1.5,0,1.5,32);bar.rotation.x=Math.PI/2
 }
 for(const sign of [-1,1]){
  if(port&&sign>0)continue
  const x=sign*16
  for(let i=0;i<n;i++){
   const open=sign<0&&i<legs
   const y=base+i*(t+gap),drill=!open&&h-(i+1)*t<bite
   for(const z of open?[-6,6]:[0]){
    plate(wood,x,y,z,8,open?6:18,t,drill)
    if(!overview&&i===0&&!stack){
     box(foam,x,.06,z,8,.12,open?6:18,false)
     if(base)box(foam,x,y-.06,z,8,.12,open?6:18,false)
    }
    if(!overview&&i<n-1&&(all||stack)){
     plate(ab,x,y+t+.01,z,8,open?6:18,.08,drill)
     if(gap)plate(ab,x,y+t+gap-.09,z,8,open?6:18,.08,drill)
    }
   }
  }
 }
 if(withServo){
  if(!overview){
   box(blue,0,motorBase+11,0,23,22,12)
   box(0x193d58,0,motorBase+19,0,23.4,2.4,12.4)
   cyl(0xe3af57,6,motorBase+23.4,0,2.4,2.8)
  }
  const shift=apart&&!arm?10:0
  for(const sign of [-1,1]){
   const x=sign*D/2,y=earY+2+shift
   plate(blue,sign*15.25,earY,0,7.5,11,2,true)
   cyl(sign<0&&margin<=0?0xb51a08:0x506271,x,y-L/2,0,.79,L)
   cyl(0x1b3246,x,y+.65,0,1.74,1.3)
   box(0xb5c4d0,x,y+1.32,0,2.45,.1,.38,false)
   box(0xb5c4d0,x,y+1.32,0,.38,.1,2.45,false)
  }
  if(overview)return
  if(arm||all){
   const lift=apart?(arm?8:4):0
   const ay=motorBase+25+lift
   cyl(0xecf4f4,6,ay,0,3.1,1.8)
   box(0xe7eef0,6,ay,5*sg,3.9,1.8,10)
   cyl(0x172f41,6,ay+1.5+(apart?3:0),0,1.45,1.4)
   cyl(0xf1aa43,6,ay+2,9*sg,1.45,2.5)
   const rod=cyl(0x445664,17,ay+2,9*sg,.6,26);rod.rotation.z=Math.PI/2
  }
 }
 if(foot||(!apart&&withServo)){
  // Local clearance check only. Actual sleeve, plug and bend still have to be measured.
  const level=Math.min(legs*t-2,6)
  for(const [i,c] of [0xd47026,0xd23425,0x633d25].entries()){
   const z=(i-1)*1.2
   const line=new T.CatmullRomCurve3([V(-11.5,level,z),V(-18,level,z),V(-21.8,level,z),V(-22,level,z-sg*7)])
   mesh(c,new T.TubeGeometry(line,24,.52,8,false),0,0,0)
  }
 }
 if(port){
  label('过线口宽 6',-20,legs*t,-3);label('高 '+fmt(legs*t)+' mm',-20,legs*t,3)
  label('8×6 左右各一脚',-20,4.5,-6);label('三芯线 · 试摆',-20,6,1.2)
 }else if(depth){
  label('入木 '+fmt(bite)+' mm',-D/2,h-bite/2);label('耳距 '+D+' mm',D/2,h+2)
  label(margin>0?'距线口余 '+fmt(margin):'碰线口！停装',-D/2,h-bite)
  label('座高 '+fmt(h)+' mm',16,h/2,8)
 }else if(stack){
  label('跨片 8×18 ×'+bridge,-16,high,0);label('后座 8×18 ×'+n,16,high)
  label('脚 8×6 各 '+legs+' 层',-16,base+t/2,6)
  label('板厚 '+t+' mm',16,base+t/2,8)
 }else if(foot){
  label('前座 X331–339',-16,high,-1);label('后座 X363–371',16,high,0)
  label('前脚 8×6  两处',-16,.1,6);label('翼顶 · 泡沫胶',16,.1,5)
 }else if(ear){
  label('安装耳',-D/2,earY,4);label('耳螺钉',D/2,earY+2+(apart?10:0))
  label('穿线口 6 宽',-19,base+3);label('座高 '+fmt(h)+' mm',16,base+h/2,8)
 }else if(arm){
  label('输出轴',6,motorBase+22);label('摆臂与快调器',6,motorBase+27+(apart?8:0),9*sg)
  label('机头侧 · 前座',-16,high/2,5);label('后座 · 向舵面',16,high/2,5)
 }else{
  label('前耳螺钉',-D/2,earY+2+(apart?10:0))
  label('MG90S · 免胶',6,motorBase+14,5)
  label('前座 · 留线口',-16,base+4,5);label('后座 · '+n+' 层',16,base+4,5)
 }
 const top=stack||foot?high:Math.max(motorBase+(arm&&apart?39:all&&apart?35:29),earY+15)
 seatState.centre=point(0,(top-(stack?0:5))/2,0)
 seatState.radius=port?Math.max(17,h*.5+7):depth?30:Math.max(35,top*.5+8)
 if(port)seatState.centre=point(-16,(h-3)/2)
}
export function seatAim(camera,orbit,b,apart,flip){
 const c=seatState.centre
 const sign=b.id==='servoR'?-1:1
 const eye=seatState.cut==='port'&&!apart?V(-1,.03,0):seatState.profile?V(0,.0001,sign):V(-.54,seatState.stage==='foot'?.94:.49,sign)
 if(flip)eye.negate()
 orbit.target.copy(c)
 camera.position.copy(eye.normalize().multiplyScalar(1800).add(c))
 camera.zoom=Math.min(camera.right*.86,camera.top*.61)/seatState.radius
 camera.updateProjectionMatrix();camera.lookAt(c);orbit.update()
}
export function seatLabels(project,w,h){
 const pts=seatState.labels.map(([title,p])=>({title,xy:project(p)}))
 return pts.map(({title,xy:[x,y]},i)=>{
  const up=i<2,other=pts[i^1].xy[0]
  const left=Math.abs(x-other)<.05?i%2===0:x<other
  const X=left?66:w-66,Y=up?56:h-(h<350?97:107)
  if(x<0||y<0||x>w||y>h)return ''
  return '<g><path d="M'+x+' '+y+' L'+X+' '+Y+'" stroke="#275063" stroke-width="1.3"/><circle cx="'+x+'" cy="'+y+'" r="3" stroke="white" fill="#154054"/><rect x="'+(X-58)+'" y="'+(Y-12)+'" width="116" height="24" rx="5" fill="#11394d"/><text x="'+X+'" y="'+(Y+4)+'" font-size="12" text-anchor="middle" fill="white">'+title+'</text></g>'
 }).join('')
}
