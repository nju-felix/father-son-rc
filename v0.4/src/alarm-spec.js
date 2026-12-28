// R6 study in aircraft mm. The tray, plug and routing are placeholders, not a cut file.
// Coordinates are shared by the GLB exporter, WebGL study and geometric checks.
export const alarmIds=['BB','BBtray','BBrail','BBlead']
export const alarmNames=['低电量报警器','报警器托板','左壁背板与固定','3S 平衡线与插头']
export const modes=['bay','tray','wall','lead','plug','gap']
export const modeNames=['装机','做托架','固定','走线','插头','净空']
export const origin=shifted=>shifted?215:206
export const alarmSite='https://nju-felix.github.io/father-son-rc/#alarm'
// Fold surplus into one loose, flat bend between the releasable guides.
// 156 mm is a demonstrator length along the control polygon, NOT a cut length.
export const sampleLead=156
const distance=pts=>pts.slice(1).reduce((n,p,i)=>n+Math.hypot(...p.map((v,j)=>v-pts[i][j])),0)
function alarmRoute(bat,shifted,h){
 const nose=bat-53,tip=origin(shifted)-10
 const start=[[nose,-13,25],[nose-2,-13,25],[nose-3,-14,27],[nose-3,-17,30],
  [nose-2,-19,33],[nose,-20,36],[nose+4,-20,38],[120,-20,38],[130,-20,38]]
 const end=[[176,-20,38],[181,-20,38],[tip-8,-14,38.5],[tip-4,-12,h+5.5],[tip,-12,h+5.5]]
 const length=distance([...start,...end])
 const bends=[[134,0],[140,.08],[143,.24],[144,.68],[147,.91],[153,1],
  [159,.91],[162,.68],[163,.24],[166,.08],[172,0]]
 let low=0,high=38,points
 for(let i=0;i<16;i++){
  const depth=(low+high)/2
  points=[...start,...bends.map(([x,f])=>[x,-20+f*depth,38]),...end]
  if(distance(points)<sampleLead)low=depth
  else high=depth
 }
 return {points,length,routed:distance(points)}
}
export function alarmFit(bat,shifted,h=33){
 const x=origin(shifted),gap=x-bat-53
 const {length,routed}=alarmRoute(bat,shifted,h)
 const vertical=h-30,leading=gap-10
 // Conservative 3 mm target on either axis; real wiring still needs a dry run.
 return {x,gap,length,routed,vertical,leading,limit:Math.min(159,h>=33?x-56:x-66),lowLimit:x-66}
}
export function alarmParts(bat=137,shifted=true,h=33){
 const x=origin(shifted),pieces=[]
 const add=(id,group,shape,color,coords,name)=>pieces.push({id,group,shape,color,coords,name})
 const box=(id,g,c,D,n)=>add(id,g,'box',c,D,n)
 const wood=0xe4ae65,rail=0xc58044,slate=0x324656,band=0x11a5a1,ivory=0xfff7db
 // Back plate and loaded shelf are removable together. 1.5 mm combined hook/loop.
 box('BBrail','hook',0x336b80,[x,x+38,-24,-22.5,26,42],'薄魔术贴合厚 1.5')
 box('BBrail','back',rail,[x,x+38,-22.5,-19.5,26,42],'背板 38×16×3')
 box('BBtray','shelf',wood,[x,x+38,-19.5,4,26,29],'托板 38×23.5×3')
 for(const s of [-1,1]){
  const X=s<0?x:x+38
  box('BBrail','tabs',band,[X+(s<0?-8:0),X+(s>0?8:0),-24,-23.8,30,40],'端部保险带 · 贴壁')
  box('BBrail','tabs',band,[Math.min(X,X+s*.2),Math.max(X,X+s*.2),-23.8,-19.3,30,40],'端部保险带 · 包边')
  box('BBrail','tabs',band,[X+(s>0?-5:0),X+(s<0?5:0),-19.5,-19.3,30,40],'端部保险带 · 贴木')
 }
 for(const a of [4,23])box('BBtray','pads',0x647e8a,[x+a,x+a+11,-16,1,29,30],'绝缘防滑垫 11×17×1')
 // PCB, two sound apertures, display, button and insulated header.
 const pcb=(c,d,name)=>box('BB','unit',c,d,name)
 pcb(0x007065,[x,x+38,-19,3,30,31.5],'报警板 38×22 占位')
 pcb(0x132d39,[x+6,x+18,-17.5,1.5,31.5,37.5],'数码窗')
 for(let i=0;i<3;i++){
  const a=-16+6*i
  for(const dx of [7,11.6,16.2])pcb(0xff542a,[x+dx,x+dx+.6,a,a+4,37.5,37.7],'数码段')
  for(const y of [a,a+3.5])for(const dx of [7.8,12.4])pcb(0xff542a,[x+dx,x+dx+3.5,y,y+.5,37.5,37.7],'数码段')
 }
 for(const y of [-13.3,-2.7]){
  add('BB','unit','disc',0x202632,[x+31,y,31.5,41.5,5.1],'蜂鸣器')
  add('BB','unit','disc',0x536477,[x+31,y,41.5,41.9,4.3],'蜂鸣器上盖')
  add('BB','unit','disc',0x080e16,[x+31,y,41.9,42,1.55],'出声孔 · 留空')
 }
 pcb(slate,[x+1,x+5,-2,2,31.5,34.5],'设置键座')
 add('BB','unit','disc',0xff7626,[x+3,0,34.5,36.5,1.55],'设置键')
 pcb(0x162e41,[x,x+4,-18,-6,31.5,41.5],'四路插接占位')
 // Removable non-conducting tie, over a protected clear strip (avoid components).
 for(const [Y,Z] of [[[-19.1,3.2],[31.5,31.8]],[[3,3.3],[29,31.5]],[[3.1,4.2],[28.9,29.2]],[[4,4.3],[26,29.1]],[[-6,4.3],[25.7,26]],[[-19.5,-19.1],[31.5,41.5]]]){
  box('BB','tie',band,[x+19.5,x+24.5,...Y,...Z],'绝缘防脱带 5 宽')
 }
 const tip=x-10
 box('BBlead','plug',ivory,[tip,x,-18,-6,h+2.5,h+8.5],'3S 四孔平衡头 · 10×12×6 占位')
 box('BBlead','plug',0xd5c5a4,[tip+2,x-1,-16,-8,h+8.5,h+9],'插头卡筋')
 const colors=[0x242b34,0xf5ae27,0xf9e8be,0xd34025]
 const {points}=alarmRoute(bat,shifted,h)
 for(let i=0;i<4;i++){
  const y=-15.75+2.5*i
  box('BB','unit',0xb38a40,[x-4,x,y-.32,y+.32,h+5.18,h+5.82],'示意接点')
  box('BBlead','plug',colors[i],[tip+.7,tip+1.5,y-.45,y+.45,h+8.5,h+8.7],'线位标记')
  box('BBlead','plug',0x172636,[x-.02,x,y-.79,y+.79,h+4.65,h+6.35],'插孔面标记')
  const path=points.map(([a,b,c],j,pts)=>{
   const f=j<pts.length-4?0:j===pts.length-4?.25:j===pts.length-3?.62:1
   return [a,b+(i-1.5)*2.5*f,c+(i-1.5)*(j<7?1.3:1.06)*Math.sqrt(1-f*f)]
  })
  add('BBlead','wire','wire',colors[i],path,'平衡线 '+(i+1))
 }
 for(const a of [130,176]){
  box('BBlead','guide',band,[a-2,a+2,-24,-23.5,32,41],'可解线夹 · 壁面')
  for(const h of [35.4,40.2])box('BBlead','guide',band,[a-2,a+2,-23.5,-16.7,h,h+.4],'可解线夹 · 横边')
  box('BBlead','guide',band,[a-2,a+2,-17,-16.6,35.8,40.2],'可解线夹 · 开口侧')
 }
 return pieces
}
// Local +X aft, +Y up and +Z left in Three.js. Produce the same vertices for both renderers.
export function alarmGeometry(T,p){
 const v=([x,y,z])=>new T.Vector3(x,z,-y)
 if(p.shape==='wire'){
  const curve=new T.CatmullRomCurve3(p.coords.map(v))
  return new T.TubeGeometry(curve,112,.49,8,false)
 }
 if(p.shape==='disc'){
  const [x,y,z,Z,r]=p.coords
  return new T.CylinderGeometry(r,r,Z-z,32).translate(x,(z+Z)/2,-y)
 }
 const [x,X,y,Y,z,Z]=p.coords
 return new T.BoxGeometry(X-x,Z-z,Y-y).translate((x+X)/2,(z+Z)/2,-(y+Y)/2)
}
