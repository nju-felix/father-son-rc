import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
const d=__GEO__, $=q=>document.querySelector(q),stage=$('main'),canvas=$('canvas')
const scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.1,8000)
const r=new T.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true})
r.setClearColor(0xe8f0f3);r.setPixelRatio(Math.min(2,devicePixelRatio));r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap
const ctl=new OrbitControls(cam,canvas);ctl.minZoom=.4;ctl.maxZoom=8
const v=(...a)=>new T.Vector3(...a)
scene.add(new T.HemisphereLight(0xfaffff,0xd1e5fc,1.64))
const sun=new T.DirectionalLight(0xfff6e6,1.93);sun.position.set(-130,800,-480)
sun.target.position.set(220,0,0);scene.add(sun.target,sun)
sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-580,right:580,top:580,bottom:-580,near:20,far:2000});sun.shadow.normalBias=.6;sun.shadow.bias=-.0001
const ground=new T.Mesh(new T.PlaneGeometry(4500,4500),new T.ShadowMaterial({opacity:.095}));ground.rotation.x=-Math.PI/2;ground.position.y=-65;ground.receiveShadow=true;scene.add(ground)
const all=[],white=0xf9fbff,petrol=0x12425b,ink=0x102f43,aqua=0x04998e,yolk=0xffac10,orange=0xf16a2b,carbon=0x243943
function add(g,n,geo,c,p=v(),edge=true){
 const mat=c.isMaterial?c:new T.MeshStandardMaterial({color:c,roughness:.7,side:T.DoubleSide})
 const o=new T.Mesh(geo,mat);o.position.copy(p);o.name=n;o.userData={g,p:p.clone()};all.push(o);scene.add(o)
 o.castShadow=!mat.transparent;o.receiveShadow=true
 if(edge)o.add(new T.LineSegments(new T.EdgesGeometry(geo,30),new T.LineBasicMaterial({color:0x173954,transparent:true,opacity:.52})))
 return o
}
function panel(g,n,xy,h,t,c,side=false,edge=true){
 const geo=new T.ExtrudeGeometry(new T.Shape(xy.map(([a,b])=>new T.Vector2(a,side?b:-b))),{depth:t,bevelEnabled:false})
 if(!side)geo.rotateX(-Math.PI/2)
 return add(g,n,geo,c,side?v(0,0,h):v(0,h,0),edge)
}
function block(g,n,x,y,z,l,w,h,c){return add(g,n,new T.BoxGeometry(l,h,w),c,v(x,z,y))}
function rod(g,n,a,b,t,c){
 const A=v(...a),B=v(...b),o=add(g,n,new T.CylinderGeometry(t,t,A.distanceTo(B),36),c,A.clone().lerp(B,.5))
 o.quaternion.setFromUnitVectors(v(0,1,0),B.sub(A).normalize());return o
}
panel('wing','W   /   一整片主翼',[[0,-30],[280,-330],[480,-330],[480,-307],[425,-307],[425,-55],[480,-55],[480,55],[425,55],[425,307],[480,307],[480,330],[280,330],[0,30]],-2.5,5,white)
const controls=[]
for(const s of [1,-1]){
 const k=s===1?'左':'右',n=s===1?1:2
 const e=panel('wing',k+'升降副翼',[[0,55*s],[0,307*s],[55,307*s],[55,55*s]],-2.5,5,0xc4dbe1)
 e.position.x=e.userData.p.x=425;controls.push(e)
 const paint=(p,c)=>panel('graphic','折纸纹样',p.map(([a,b])=>[a,b*s]),2.56,.06,c,false,false)
 paint([[0,30],[280,330],[310,330],[113,117]],yolk)
 paint([[116,115],[315,330],[392,330]],petrol)
 paint([[136,125],[399,330],[414,330]],aqua)
 paint([[107,88],[413,308],[175,118]],0xe2edf1)
 paint([[410,55],[410,307],[423,307],[423,55]],petrol)
 paint([[411,311],[423,311],[423,327],[411,327]],yolk)
 panel('tips','F'+n+'   /   '+k+'上折翼尖',d.fin.map(([x,z])=>[x,z+2.5]),s*327.5-2.5,5,petrol,true)
 for(const t of [324.85,330.15]){
  const Y=t*s-.08
  panel('tips','翼尖识别色',[[340,67.5],[400,67.5],[341,2.5],[280,2.5]],Y,.16,yolk,true,false)
  panel('tips','翼尖识别色',[[412,67.5],[425,67.5],[366,2.5],[353,2.5]],Y,.16,aqua,true,false)
 }
 panel('side','S'+n+'   /   舱壁',d.wall.map(([x,z])=>[x,z+2.5]),s*27.5-2.5,5,white,true)
 // trapezoidal end trim at centre
 const hood=new T.ExtrudeGeometry(new T.Shape([[0,60.5],[30*s,44.5],[32.35*s,48.9],[0,66.17]].map(([y,h])=>new T.Vector2(-y,h))),{depth:268,bevelEnabled:false})
 hood.rotateY(Math.PI/2);add('roof','C'+n+'   /   折脊盖',hood,s>0?yolk:0xffc750)
 block('gear',k+' MG90S  /  17 g',277,s*180,13.5,23,12,22,ink)
 block('gear',k+' 舵臂占位',281,s*186,26,4,17,2,orange)
 rod('link',k+' 推杆示意',[281,26,s*193],[438,18,s*193],1,carbon)
 block('link',k+' 舵角示意',438,s*193,11,7,2,17,yolk)
 rod('spar','斜向碳杆  /  Ø3',[45,-4,s*45],[277,-4,s*270],1.5,carbon)
}
panel('tips','K   /   折脊后端小背鳍',d.keel.map(([x,z])=>[x,z+2.5]),-2.5,5,yolk,true)
for(const h of [-4,4])rod('spar','横向碳杆  /  Ø3 × 620',[304,h,-310],[304,h,310],1.5,carbon)
block('drive','前座板  /  木片占位',-1.5,0,22.5,3,60,50,0xd89854)
rod('drive','A2208  /  47 g',[-33,22.5,0],[-3,22.5,0],14,carbon)
rod('drive','电机外壳',[-31,22.5,0],[-10,22.5,0],14.25,orange)
rod('drive','轴与桨夹占位',[-48,22.5,0],[-33,22.5,0],3,ink)
const disc=new T.CircleGeometry(76.2,96);disc.rotateY(Math.PI/2)
add('disc','Ø152.4  /  纸圆盘包络',disc,new T.MeshBasicMaterial({color:orange,opacity:.23,transparent:true,depthWrite:false,side:T.DoubleSide}),v(-43,22.5,0))
for(const s of [1,-1]){
 const profile=[[2,3],[9,3],[26,7],[47,7.6],[63,6],[75.6,3],[76.2,0],[75,-2.7],[61,-4],[31,-6],[9,-3],[2,-3]]
 const B=new T.ExtrudeGeometry(new T.Shape(profile.map(([a,b])=>new T.Vector2(-s*a,s*b))),{depth:2.5,bevelEnabled:false})
 B.rotateY(Math.PI/2)
 const o=add('drive','6040 前拉桨示意',B,ink,v(-44.25,22.5,0));o.rotation.x=.27
}
rod('drive','桨夹占位',[-51,22.5,0],[-45,22.5,0],7,yolk)
block('gear','30A 电调  /  38.1 g',44,0,10.5,58,26,16,orange)
block('gear','iA6B  /  15 g',244,0,10,48,27,15,petrol)
block('bat','3S 2200  /  165.8 g',145,0,21,106,35,27,aqua)
for(const x of [115,175])block('bat','绑带位置',x,0,35.5,10,38,2,ink)
block('gear','电池托垫占位',145,0,5,130,42,5,0xffd993)
const dot=rod('cg','整机估算重心 X',[0,76,-95],[0,76,95],1.6,orange)
add('cg','重心投影标志',new T.SphereGeometry(6,24,16),orange,v(0,76,0))
function mark(x,y,w,h,draw){
 const can=document.createElement('canvas');can.width=800;can.height=800*h/w;let a=can.getContext('2d')
 a.scale(800/w,800/w);draw(a)
 const tx=new T.CanvasTexture(can);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4
 const geo=new T.PlaneGeometry(w,h);geo.rotateX(-Math.PI/2);geo.rotateY(-Math.PI/2)
 add('graphic','DD–01   /   蛋蛋的签名区',geo,new T.MeshBasicMaterial({map:tx,transparent:true,depthWrite:false}),v(x,2.85,y),false)
}
mark(364,-119,126,54.6,a=>{a.fillStyle='#12354b';a.font='italic 900 40px sans-serif';a.textAlign='center';a.fillText('DD–01',75,41);a.fillStyle='#00847f';a.font='bold 10px monospace';a.fillText('P A P E R   W I N G',75,58)})
mark(363,152,70,70,a=>{a.fillStyle='#10364a';a.beginPath();a.arc(35,35,34,0,7);a.fill();a.fillStyle='#fff';a.beginPath();a.ellipse(35,35,20,26,.3,0,7);a.fill();a.fillStyle='#ffad07';a.beginPath();a.arc(34,40,12,0,7);a.fill()})
panel('paper','纸样主翼',[[0,-30],[280,-330],[480,-330],[480,330],[280,330],[0,30]],-.35,.7,white)
for(const sign of [1,-1]){
 panel('paper','上折翼尖',d.fin,sign*329.5-.35,.7,white,true)
 panel('paper','纸折痕',[[0,0],[480,0],[480,-32],[0,-32]],sign*.4-.35,.7,white,true)
 panel('paper','机头折面',[[0,0],[0,30*sign],[280,330*sign],[47,32*sign]],.4,.6,0xe9f1f8)
}
const views=[
 ['整机',[-.82,.82,1],[315,33,0],827,630,'disc cg','蛋蛋的纸燕','前拉电机占位，折脊藏电装。两片上折翼尖保留原作的白纸轮廓。'],
 ['俯视',[0,1,.00001],[216,0,0],650,788,'disc cg','660 × 480 mm   /   主翼一整片','机头朝左。两个深色长条标出升降副翼的铰链区域，各用一只舵机。'],
 ['开舱',[-.25,1,.48],[148,22,0],480,285,'roof link cg disc','从机头往后看','橙色是电调，青绿是电池，深蓝是接收机。拖动下方滑块比较电池位置。尚未设计通风孔和束线。'],
 ['重心',[0,1,.00001],[213,0,0],635,465,'roof link disc','橙线标出整机估算重心','移动电池 10 mm，预计整机重心移动约 3.3 mm。显示值未经过滑翔验证。'],
 ['机腹',[0,-1,.0001],[216,0,0],650,788,'disc cg','两根斜杆和一根下横杆','上横杆在机背。横杆上下分层，斜杆在横杆前方结束。实际抗扭与连接要另做试件。'],
 ['侧视',[0,0,1],[213,17,0],655,234,'cg','橙圈标示 6 英寸桨盘','下缘比翼板底面低约 51 mm。腹降有打桨风险，解决前不做动力飞行。'],
 ['抬头',[1,.61,.001],[245,20,0],785,445,'cg disc link','升降副翼一起上偏','从机尾往前看，两边的后缘一起抬起。这里演示操纵方向，未给出飞行舵量。'],
 ['右滚',[1,.61,.001],[245,20,0],785,445,'cg disc link','右侧上偏，左侧下偏','从机尾往前看。左右舵机需要两个独立接收通道和升降副翼混控。'],
 ['分解',[-.72,.62,1],[300,90,0],980,826,'cg disc','从下到上看结构','加强杆、主翼、侧壁、电装、折脊盖分层展示。各层间距仅用于辨认零件。'],
 ['纸样',[-.65,.75,1],[310,18,0],844,680,'','从蛋蛋的折纸出发','配套纸样的简化轮廓。保留斜前缘、直后缘、下折纸脊和上折翼尖。滑块仅作用于电动版。']
]
const lift={roof:210,drive:40,bat:135,gear:88,side:35,tips:60,spar:-80,link:88}
let curr=0
function draw(){r.render(scene,cam)}
function resize(){
 const w=stage.clientWidth,h=stage.clientHeight;r.setSize(w,h,false)
 const a=w/h,dy=Math.max(views[curr][4],views[curr][3]/a)/2
 Object.assign(cam,{top:dy,bottom:-dy,left:-dy*a,right:dy*a});cam.updateProjectionMatrix();draw()
}
function place(){
 const delta=Number($('input').value)-145,x=d.cg+delta*165.8/d.mass
 for(const o of all){
  const {g,p}=o.userData;o.position.copy(p)
  if(curr===8)o.position.y+=lift[g]||0
  if(g==='cg')o.position.x=x
  if(g==='bat')o.position.x+=delta
  o.visible=curr===9?g==='paper':g!=='paper'&&!views[curr][5].split(' ').includes(g)
 }
 $('output').textContent='X'+(145+delta)+'  ·  重心 X'+x.toFixed(1)
 draw()
}
function set(i){
 curr=i;const [n,axis,target,W,H,hide,ttl,txt]=views[i]
 ground.visible=i===0||i===2||i===9
 controls[0].rotation.z=i===6?.25:i===7?-.25:0
 controls[1].rotation.z=i===6||i===7?.25:0
 $('strong').textContent=ttl;$('p').textContent=txt;$('#pick').textContent=''
 document.querySelectorAll('button').forEach((b,j)=>b.className=i===j?'active':'')
 cam.zoom=1;ctl.target.set(...target);cam.position.copy(ctl.target).addScaledVector(v(...axis).normalize(),2000);ctl.update();place();resize()
}
views.forEach(([name],i)=>{let b=document.createElement('button');b.textContent=name;b.onclick=()=>set(i);$('nav').append(b)})
let start
canvas.onpointerdown=e=>start=[e.clientX,e.clientY]
canvas.onpointerup=e=>{
 if(!start||Math.hypot(e.clientX-start[0],e.clientY-start[1])>4)return
 const rc=canvas.getBoundingClientRect(),ray=new T.Raycaster()
 ray.setFromCamera({x:(e.clientX-rc.x)*2/rc.width-1,y:1-(e.clientY-rc.y)*2/rc.height},cam)
 $('#pick').textContent=ray.intersectObjects(all.filter(o=>o.visible),false)[0]?.object.name||''
}
$('input').oninput=place;ctl.addEventListener('change',draw);set(0);new ResizeObserver(resize).observe(stage)
