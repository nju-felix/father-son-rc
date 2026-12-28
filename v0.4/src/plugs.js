// The teaching models use local, exaggerated units, separate from the airframe in mm.
import * as T from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {channels} from './details.js'

const $=id=>document.getElementById(id)
const shell=0x293747, gold=0xffc24d, blue=0x175076, mint=0x039e91
const servo=[0xff7a16,0xe33136,0x79391e], esc=[0xffffff,0xe33136,0x171d26]
const vec=(...a)=>new T.Vector3(...a)
function piece(g,geometry,color,x,y,z){
 const m=new T.Mesh(geometry,new T.MeshStandardMaterial({color,roughness:.53}))
 m.position.set(x,y,z)
 g.add(m)
 return m
}
function box(g,c,x,y,z,w,h,d){
 return piece(g,new T.BoxGeometry(w,h,d),c,x,y,z)
}
function cable(g,c,r,...points){
 const path=new T.CatmullRomCurve3(points.map(p=>vec(...p)))
 return piece(g,new T.TubeGeometry(path,36,r,12,false),c,0,0,0)
}
function label(g,text,x,y,z,size=1.45,fill='#123b50'){
 const canvas=document.createElement('canvas'),c=canvas.getContext('2d')
 const font='bold 54px sans-serif'
 c.font=font
 canvas.width=Math.ceil(c.measureText(text).width)+32
 canvas.height=78
 c.fillStyle=fill;c.fillRect(0,0,canvas.width,78)
 c.font=font;c.fillStyle='#fff';c.fillText(text,16,58)
 const map=new T.CanvasTexture(canvas)
 map.colorSpace=T.SRGBColorSpace
 const sprite=new T.Sprite(new T.SpriteMaterial({map,transparent:true,depthTest:false,depthWrite:false}))
 sprite.renderOrder=9
 sprite.scale.set(size*canvas.width/78,size,1)
 sprite.position.set(x,y,z);g.add(sprite)
}
// Three open bores along +X. The gold pins fit inside them.
function socket(g,colors){
 box(g,shell,-3.75,0,0,2,6.4,2.6)
 for(let i=0;i<4;i++)box(g,shell,-1.375,3-2*i,0,2.75,.4,2.6)
 for(const z of [-1,1])box(g,shell,-1.375,0,z,2.75,6.4,.6)
 colors.forEach((c,i)=>{
  const y=2-2*i
  box(g,0x0c1423,-2.68,y,0,.15,1.55,1.4)
  for(const dy of [-.55,.55])box(g,gold,-1.46,y+dy,0,2.45,.13,1.19)
  for(const z of [-.62,.62])box(g,gold,-1.46,y,z,2.45,1.22,.14)
  box(g,c,-3.75,y,1.316,1.2,.74,.05)
  cable(g,c,.54,[-4.7,y,0],[-6,y,0],[-8,.93*y,.15],[-10,.8*y,.15])
 })
}
function extension(g,slide){
 socket(slide,servo)
 // Cut away the near wall of the guard, leaving the contacts visible.
 box(g,shell,4,0,0,2,7.4,3.6)
 box(g,shell,1.35,0,-1.6,3.3,7.4,.4)
 for(const y of [-3.5,3.5])box(g,shell,1.35,y,0,3.3,.4,3.6)
 servo.forEach((c,i)=>{
  const y=2-2*i
  box(g,gold,1.78,y,0,2.45,.55,.55)
  cable(g,c,.54,[5,y,0],[7,y,0],[9,.94*y,0],[12,.8*y,0])
 })
 label(g,'舵机原线 · 三孔',-7,5.3,0,1.92)
 label(g,'直延长线 · 三针',6.9,5.3,0,1.92,'#006e69')
 label(g,'S',-14,1.65,0,1.47,'#a9460b')
 label(g,'+',-14,0,0,1.47,'#ba232a')
 label(g,'−',-14,-1.65,0,1.47,'#63311d')
 const face=new T.Group()
 for(const [i,txt] of ['S  信号','+  电源','−  负极'].entries())label(face,txt,-3,2-2*i,-4,1.25,['#aa4612','#b62024','#63311d'][i])
 face.visible=false;g.add(face)
 return {camera:[.56,.18,1],width:32,height:16,move:t=>slide.position.x=-3+6*t,
  face:on=>{
   g.children.forEach(o=>o.visible=o===slide||!on)
   face.visible=on
  }}
}
function receiver(g,slide,n){
 // Look at the socket face. Individual lower PWM columns run vertically.
 const xs=[-9,-6,-3,0,3,6,9]
 box(g,shell,0,1,-4,22.8,11.8,6)
 box(g,blue,0,6.93,-4,22, .08,5.6)
 for(const x of [-11.15,11.15])box(g,shell,x,1,.55,.5,11.8,3.1)
 for(const y of [-4.65,3.86,6.65])box(g,shell,0,y,.55,22,.5,3.1)
 for(const [i,x] of xs.entries()){
  const active=i===n-1
  if(active)box(g,mint,x,0,-.94,2.9,7.1,.14)
  for(const y of [2,0,-2])box(g,gold,x,y,.9,.58,.58,3.8)
  label(g,i===6?'B/V':'CH'+(i+1),x,-5.99,1.5,1.43,active?'#007a70':'#355467')
 }
 for(const x of [-5.55,5.55]){
  box(g,0x101e2a,x,5.23,.45,10.6,2.1,2.8)
  for(const d of [-2,0,2])box(g,gold,x+d,5.23,1.9,.55,.55,.16)
  label(g,x<0?'i-BUS  SERVO':'i-BUS  SENS',x,8,0,1.42,'#536879')
 }
 for(const [i,k] of ['S','+','−'].entries())label(g,k,-12.8,2-2*i,1.6,1.55)
 socket(slide,n===3?esc:servo)
 slide.rotation.y=Math.PI/2
 slide.position.x=xs[n-1]
 return {camera:[-.44,.21,1],width:32,height:21,face:on=>slide.visible=!on,move:t=>slide.position.z=7-7.5*t}
}
function spares(g){
 // Both forks are set aside. Only show cable families, not pinout or gender.
 for(const [y,colors,r,c] of [[4,servo,.24,shell],[-4,[0xe33136,0x192333],.36,0xffb221]]){
  box(g,c,-10,y,0,3,2.5,2.3)
  for(const sign of [-1,1])box(g,c,10,y+sign*1.95,0,3,2.5,2.3)
  colors.forEach((color,i)=>{
   const a=(i-(colors.length-1)/2)*.78
   cable(g,color,r,[-8.5,y+a,0],[-5,y+a,0],[-1,y+a,0])
   for(const sign of [-1,1])cable(g,color,r,[-1,y+a,0],[1,y+a+sign*.6,.25*sign],[5,y+a+sign*1.9,0],[8.5,y+a+sign*1.95,0])
  })
  box(g,0x465363,-1,y,0,2,2.8,1.9)
 }
 label(g,'舵机 Y 线   × 3',-6.5,7.1,0,1.8)
 label(g,'XT60 并联线   × 1',-5.4,-.85,0,1.8,'#964519')
 return {width:29,height:19,camera:[.18,.16,1]}
}
function linkage(g){
 // One example only. Z bend through the horn and a swivel adjuster on the arm.
 box(g,blue,-9,-1,0,6,5.7,3.6)
 box(g,shell,-8,2,0,2,.8,2)
 box(g,0xfdfefe,-8,2.65,1.65,1.5,.52,4.9)
 piece(g,new T.CylinderGeometry(.38,.38,.45),shell,-8,3.02,0)
 box(g,gold,-8,3.64,3.3,1.7,1.48,1.52)
 piece(g,new T.CylinderGeometry(.34,.34,.65),shell,-8,4.62,3.3)
 box(g,0xf4f8f8,9,-1,3.3,8,1.2,5.6)
 box(g,0xe77439,7,-1.83,3.3,3.2,.44,2.6)
 box(g,0xe77439,7,-.12,3.3,3.2,.54,2.6)
 box(g,0xe77439,7,2.2,3.3,1.6,4.45,.49)
 for(const x of [6,8])piece(g,new T.CylinderGeometry(.18,.18,2.55),shell,x,-.9,3.3)
 cable(g,0x607c8c,.17,[-10,3.6,3.3],[-8,3.6,3.3],[0,3.6,3.3],[6.65,3.6,3.3],[6.95,3.6,3.25],[7,3.6,2.68],[7.1,3.6,2.48],[8.65,3.6,2.48])
 label(g,'摆臂 + 快调器',-8,6.35,3,1.64)
 label(g,'Z 弯穿舵角',7,6.35,3,1.64,'#a84513')
 label(g,'钢丝',-.25,4.94,3,1.55)
 label(g,'MG90S',-9,-5.3,0,1.66)
 label(g,'舵面 + 背板',9,-3.6,3,1.66)
 return {width:31,height:17.5,camera:[.22,.52,1]}
}

const topics={extension:'直延长线',rx:'接收机',spare:'两种分叉线',link:'钢丝拉杆'}
const pages={
 extension:{
  title:'舵机线短了，怎么接长？',
  caption:'舵机三孔 → 延长线三针 ｜ 延长线三孔 → 接收机',
  steps:[
   '断开电池，拆桨。先量左右原线，够长就直插。短的那侧从 4 根直延长线里取 1 根 30 cm 的，一头三针，一头三孔。图中剖开了护壳方便看针。',
   '让舵机原线的三孔对准延长线护壳里的三针。逐根核对信号、电源正、负。两边都是棕红橙时，棕对棕、红对红、橙对橙。橙为信号 S，红为 +，棕为 −。不同色先查脚位，不确定就别通电。',
   '握两边塑壳平直推到底，别压弯针。这批不防反插。用防脱扣或短带跨缝包住两壳，轻拉壳检查。留缓弯，余线宽松折回固定，避开舵臂。',
   '延长线剩下的三孔端从同侧翼面穿过有护边的侧壁，插到接收机。先从机尾往前看，右接 CH1，左接 CH2。接缝留在易检修处，不塞进孔里。'
  ],jumps:[['plug-rx','另一端插哪里？'],['leadL-6','左翼接头位置'],['leadR-6','右翼接头位置']]
 },
 spare:{
  title:'两条分叉线都先收起来',
  caption:'按分叉和线数辨认，插壳与长度仅示意。',
  steps:[
   '上面是三芯舵机 Y 线，一头分两路，库存 3 根。两路拿到同一个信号，无法独立做升降副翼混控。这架飞机只用两条独立通道。',
   '下面是粗红黑线、黄色双极头的 XT60 并联线，2 母 1 公、10 cm，库存 1 根。本机只装一块 3S 和一只电调，不并联。',
   '核实插头规格与正负极匹配后，电池主头只接电调主电源。平衡头仅接匹配的报警器，闲置时独立绝缘。两者都不能接接收机。电机三相线只对接电调三相输出。'
  ],jumps:[['power-0','看 XT60 主头'],['phase','看三相线'],['plug-extension','辨认直延长线']]
 },
 link:{
  title:'舵机怎么带动后面的舵面？',
  caption:'示例为摆臂端快调、舵角端 Z 弯，按实物配件核对。',
  steps:[
   '这根是钢丝拉杆。每边一根，只连同侧。舵机轴上是摆臂，活动舵面上是舵角，背面用背板夹住。',
   '先拆桨，电机三相断开并各自绝缘。按接收机页让舵机回中，断电。摆臂尽量与拉杆成直角，锁紧轴心螺钉。舵面放在设计中立位。',
   '若套件与图一致，快调器装在摆臂孔中，底部按套件防脱，保留转动。钢丝 Z 弯穿同侧舵角孔，直端穿过快调器，调长短，锁紧顶丝，轻拉确认不滑脱。',
   'X357 到 X475 的 118 mm 只是投影。预留弯头和调节量，试配后再裁。手动查干涉，再拆桨通电查四角，不卡死、不扫线、无持续嗡鸣。'
  ],jumps:[['linkL','左侧拉杆'],['linkR','右侧拉杆'],['bond-hornL','舵角固定'],['plug-rx','看回中检查']]
 }
}
function rxPage(n){
 const ch=channels[n-1]
 return {
  title:'CH'+n+'　'+ch.name+' · '+ch.color,
  caption:'从机头看插针，标签朝上。只演示选中这一路。',
  steps:[
   n===3?'好盈天行者 30A V2 的三芯油门线接 CH3。按实物确认白信号、红 +5 V、黑负。由这一只电调的 BEC 给接收机和两舵机供电。单独的编程线不接，不叠加电源。沿左壁走线约 194 mm。若原线不够，先核线径、负载与压降，不能凭插头能插上就拿舵机线延长供电。':
    '从机尾朝机头分左右。'+(n===1?'右舵机原线或延长线的三孔端插 PPM/CH1。确认接收机使用 PWM 输出，关闭 PPM。':'左舵机原线或延长线的三孔端插 CH2。与右侧分开走，不用 Y 线。'),
   '每个插头占同一竖列三针，沿针方向推入。图上从上到下为 S 信号、+ 正、− 负。认准实物丝印和说明书，不能横跨三列、错一针或靠翻插头反向。颜色仅举例。',
   '本机试接 CH1 右、CH2 左、CH3 油门。CH4–6、B/VCC（对频后）、上方 i-BUS 两口留空。3S 不能直供接收机。先核 FS-i6X 模型的通道输出，开启飞翼混控 Elevon。',
   '成人拆桨，断开电机三相，各端单独绝缘。固定机体，先开发射机，油门最低并锁定，确认供电再接电池。回中后先拔电池再装拉杆，断电改线。',
   '复测时向后拉升降摇杆，两舵同上，推杆同下。打右滚右上左下，左滚相反。四角都要顺畅。方向不对就停，查混控、通道和反向设置，全部重测。先断电池再关遥控。'
  ],jumps:[['leadR','右舵机线'],['leadL','左舵机线'],['control','电调线'],['plug-link','怎么接拉杆？']]
 }
}
let front=false,render,orbit,cam,scene,group,spec,mode,channel,frame
function draw(){render.render(scene,cam)}
function fit(){
 const {clientWidth:w,clientHeight:h}=$('plugStage')
 if(!w||!h||!spec)return
 render.setSize(w,h,false)
 const s=Math.max(spec.width/w,spec.height/h)*.515
 cam.left=-w*s;cam.right=w*s;cam.bottom=-h*s;cam.top=h*s
 cam.updateProjectionMatrix()
 draw()
}
function reset(){
 front=false
 spec.face?.(false)
 cam.position.copy(vec(...spec.camera).normalize().multiplyScalar(65))
 cam.zoom=1
 orbit.target.set(0,0,0);orbit.update();fit()
}
function setup(go){
 const dialog=$('plugs')
 render=new T.WebGLRenderer({canvas:$('plugCanvas'),antialias:true,alpha:true})
 render.setPixelRatio(Math.min(window.devicePixelRatio||1,2))
 scene=new T.Scene()
 cam=new T.OrthographicCamera(-1,1,1,-1,.1,150)
 orbit=new OrbitControls(cam,render.domElement)
 orbit.enablePan=false;orbit.minZoom=.5;orbit.maxZoom=4
 orbit.addEventListener('change',draw)
 scene.add(new T.HemisphereLight(0xffffff,0xe6f2ff,1.85))
 const sun=new T.DirectionalLight(0xfff9ed,2.3)
 sun.position.set(6,10,7);scene.add(sun)
 new ResizeObserver(fit).observe($('plugStage'))
 $('plugTabs').innerHTML=Object.entries(topics).map(([k,v])=>'<button data-mode="'+k+'">'+v+'</button>').join('')
 $('plugChannels').innerHTML=channels.map(c=>'<button data-channel="'+c.num+'">CH'+c.num+' '+(c.num===3?'电调':c.name)+'</button>').join('')
 dialog.onclick=e=>{
  const b=e.target.closest('button')
  if(!b)return
  const d=b.dataset
  if(d.mode)showPlug(d.mode,go)
  if(d.channel)showPlug('rx'+d.channel,go)
  if(d.route){dialog.close();go(d.route)}
 }
 $('plugReset').onclick=reset
 $('plugFace').onclick=()=>{
  cancelAnimationFrame(frame)
  move(0)
  front=true
  spec.face(true)
  const rx=mode==='rx'
  orbit.target.set(rx?0:-3,0,rx?0:-1.25)
  cam.position.copy(orbit.target).add(rx?vec(0,0,65):vec(65,0,0))
  cam.zoom=rx?1.04:1.94
  orbit.update();fit()
 }
 $('plugClose').onclick=()=>dialog.close()
 dialog.onclose=()=>cancelAnimationFrame(frame)
 $('plugCopy').onclick=async()=>{
  const url=location.href.split('#')[0]+'#plug-'+mode+(mode==='rx'?channel:'')
  try{await navigator.clipboard.writeText(url);$('plugCopy').textContent='已复制'}
  catch{window.prompt('复制这个视图链接',url)}
 }
 $('plugSlide').oninput=()=>{cancelAnimationFrame(frame);move(+$('plugSlide').value)}
 $('plugAct').onclick=()=>{
  cancelAnimationFrame(frame)
  const start=performance.now(),a=+$('plugSlide').value,b=a===100?0:100
  function tick(now){
   const t=Math.min((now-start)/780,1)
   move(Math.round(a+(b-a)*t*t*(3-2*t)))
   if(t<1)frame=requestAnimationFrame(tick)
  }
  if(matchMedia('(prefers-reduced-motion: reduce)').matches)move(b)
  else frame=requestAnimationFrame(tick)
 }
}
function move(v){
 if(front)reset()
 $('plugSlide').value=v
 $('plugAct').textContent=v===100?'拔开':'插到底'
 spec.move(v/100);draw()
}
export function showPlug(id,go){
 if(!render)setup(go)
 cancelAnimationFrame(frame)
 if(group){
  scene.remove(group)
  group.traverse(o=>{
   if(o.isMesh)o.geometry.dispose()
   o.material?.map?.dispose();o.material?.dispose()
  })
 }
 mode=id.startsWith('rx')?'rx':id
 channel=Number(id[2])||1
 const rx=mode==='rx',p=rx?rxPage(channel):pages[mode]
 group=new T.Group();scene.add(group)
 const slide=new T.Group();group.add(slide)
 spec=({extension,rx:receiver,spare:spares,link:linkage})[mode](group,slide,channel)
 $('plugCopy').textContent='复制链接'
 for(const b of $('plugTabs').children)b.setAttribute('aria-pressed',b.dataset.mode===mode)
 $('plugChannels').hidden=!rx
 for(const b of $('plugChannels').children)b.setAttribute('aria-pressed',+b.dataset.channel===channel)
 $('plugMotion').hidden=!spec.move
 $('plugFace').hidden=!spec.move
 $('plugFace').textContent=rx?'看插针正面':'看三孔端面'
 $('plugCaption').textContent=p.caption
 $('plugNotes').innerHTML='<h2>'+p.title+'</h2><div class="plugJumps">'+p.jumps.map(([route,name])=>'<button data-route="'+route+'">'+name+' ›</button>').join('')+'</div><ol>'+p.steps.map(line=>'<li>'+line+'</li>').join('')+'</ol>'
 if(!$('plugs').open)$('plugs').showModal()
 $('plugNotes').scrollTop=0
 reset()
 if(spec.move)move(0)
}
