import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
const $=s=>document.querySelector(s),stage=$('main'),canvas=$('canvas')
const scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.1,8000)
const renderer=new T.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true})
renderer.setClearColor(0xeff5f6);renderer.setPixelRatio(Math.min(2,window.devicePixelRatio))
const ctl=new OrbitControls(cam,canvas);ctl.enableDamping=false;ctl.minZoom=.4;ctl.maxZoom=12
const V=(...v)=>new T.Vector3(...v)
scene.add(new T.HemisphereLight(0xffffff,0xc9e3ee,2))
const light=new T.DirectionalLight(0xfff5e2,1.45);light.position.set(-2,4,3);scene.add(light)
const objects=[]
for(const [group,label,shape,v,c] of __DATA__){
 let geo,pos=V(),quat=new T.Quaternion()
 if(shape==='box'){
  const [x,X,y,Y,z,Z]=v
  geo=new T.BoxGeometry(X-x,Z-z,Y-y);pos=V((X+x)/2,(Z+z)/2,(Y+y)/2)
 }else if(shape==='rod'){
  const [[x,y,z],[X,Y,Z],r]=v,A=V(x,z,y),B=V(X,Z,Y)
  geo=new T.CylinderGeometry(r,r,A.distanceTo(B),32);pos=A.clone().lerp(B,.5)
  quat.setFromUnitVectors(V(0,1,0),B.sub(A).normalize())
 }else if(shape==='disk'){
  const [x,y,z,r]=v;geo=new T.CircleGeometry(r,96);geo.rotateY(Math.PI/2);pos=V(x,z,y)
 }else{
  const [points,h,t]=v
  geo=new T.ExtrudeGeometry(new T.Shape(points.map(([u,w])=>new T.Vector2(u,shape==='xy'?-w:w))),{bevelEnabled:false,depth:t})
  if(shape==='xy'){geo.rotateX(-Math.PI/2);pos.y=h}else pos.z=h
 }
 const disk=shape==='disk'
 const obj=new T.Mesh(geo,new T.MeshStandardMaterial({color:c,roughness:.75,side:T.DoubleSide,transparent:disk,opacity:disk?.24:1,depthWrite:!disk}))
 obj.name=label;obj.position.copy(pos);obj.quaternion.copy(quat)
 obj.add(new T.LineSegments(new T.EdgesGeometry(geo,25),new T.LineBasicMaterial({color:disk?0xda491c:0x173b4a,transparent:true,opacity:disk?.99:.69})))
 obj.userData={group,pos};objects.push(obj);scene.add(obj)
}
const views=[
['整机',[-.62,.72,1],[580,5,0],1260,805,'','保留完整尾锥 · 翼展 900','左翼绿色，右翼蓝色。橙圈是 6 英寸纸圆盘，垂尾暂按直立试摆。'],
['俯视',[0,1,.0001],[580,0,0],1240,990,'','A 在下，B 在上','前舱端板改为 E0，机头到 X105 才开始电池舱。旧 E1 收好。'],
['前舱',[-.12,1,.48],[260,25,0],435,190,'lid','双托盘对照 · 只放等重块','绿色 A 从 X125 起，蓝色 B 从 X251 起。橙色为电调占位。先测 A，再测 A+B，不能据此接通两块电池。'],
['托盘',[-.23,.87,.66],[238,7,0],370,160,'lid dummy cockpit gear','绑带从托板下面穿过','BT1、BT2 都为 100 × 35。每块下面三段 Q 托垫，留出两道 12 宽的绑带通路。'],
['机腹',[0,-1,.0001],[580,0,0],1240,990,'floor','底板隐藏 · 蓝色 G2，橙色 G4','龙骨下的直杆 KR 在 X145–555。G4 穿过两道内壁的尾端，两个槽都先在废料上试。'],
['杆端',[.32,-.96,.38],[1020,-7,85],125,76,'floor duct disk upper fin motor','G2 在上，G4 在下','机腹向上观察，隐藏了通道和上座。两根杆之间的金色 BR 把它们隔开。点零件查看编号。'],
['挂架',[-.25,.46,1],[994,35,93],235,180,'fin disk','先做一侧挂架样件','两片 PY 立在 UP 上，PC 盖斜边。安装孔、散热、推力角和载荷均待实物检查。'],
['侧视',[0,0,1],[580,35,0],1260,350,'','机轴 Z+50 · 机腹 Z−50.5','平放理论净空 24.3 mm。橙色圆盘从侧面看是一条竖线。角度和变形会改变净空。'],
['后视',[1,0,0],[1040,45,0],520,285,'','两轴中心距 190 · 桨径 152.4','固定方向舵。真实桨盘位置要用电机、桨夹和纸圆盘复测。'],
['分解',[-.48,.59,1],[580,5,0],1320,1050,'','各层沿高度方向分开','分解距离仅供认件。点击其他视角还原。']
]
const lift={nose:-95,lid:265,cockpit:100,seat:45,dummy:145,gear:130,fin:190,duct:-172,floor:-275,upper:105,join:-80,motor:105,disk:105,spar:40,servo:45}
let view
const draw=()=>renderer.render(scene,cam)
function resize(){
 const w=stage.clientWidth,h=stage.clientHeight
 renderer.setSize(w,h,false)
 const aspect=w/h,y=Math.max(view[4],view[3]/aspect)/2
 Object.assign(cam,{top:y,bottom:-y,left:-y*aspect,right:y*aspect})
 cam.updateProjectionMatrix();draw()
}
function set(i){
 view=views[i];const [label,axis,target,W,H,hide,title,note]=view
 for(const obj of objects){
  const {group,pos}=obj.userData;obj.position.copy(pos)
  if(label==='分解')obj.position.y+=lift[group]||0
  obj.visible=!hide.split(' ').includes(group)
 }
 $('strong').textContent=title;$('p').textContent=note;$('#name').textContent=''
 ;[...$('nav').children].forEach((btn,j)=>btn.setAttribute('aria-pressed',i===j))
 cam.zoom=1;ctl.target.set(...target);cam.position.copy(ctl.target).addScaledVector(V(...axis).normalize(),2000);ctl.update();resize()
}
views.forEach(([lab],i)=>{const btn=document.createElement('button');btn.textContent=lab;btn.onclick=()=>set(i);$('nav').append(btn)})
let start
canvas.addEventListener('pointerdown',e=>start=[e.clientX,e.clientY])
canvas.addEventListener('pointerup',e=>{
 if(!start||Math.hypot(e.clientX-start[0],e.clientY-start[1])>5)return
 const r=canvas.getBoundingClientRect(),ray=new T.Raycaster()
 ray.setFromCamera({x:(e.clientX-r.x)/r.width*2-1,y:1-2*(e.clientY-r.y)/r.height},cam)
 const hit=ray.intersectObjects(objects.filter(o=>o.visible),false)[0]
 $('#name').textContent=hit?.object.name||''
})
ctl.addEventListener('change',draw);set(0);new ResizeObserver(resize).observe(stage)
