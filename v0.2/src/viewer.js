import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js'
const D=__PLAN__,$=s=>document.querySelector(s),can=$('canvas'),stage=$('section')
const scene=new T.Scene(),model=new T.Group(),cam=new T.OrthographicCamera(-1,1,1,-1,1,8000)
scene.add(model)
const renderer=new T.WebGLRenderer({canvas:can,antialias:true,alpha:true,preserveDrawingBuffer:true})
renderer.setPixelRatio(Math.min(devicePixelRatio,2))
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
const orbit=new OrbitControls(cam,can);orbit.minZoom=.45;orbit.maxZoom=7
const V=(x,y,z)=>new T.Vector3(x,z,y)
scene.add(new T.HemisphereLight(0xfffbf1,0xc2dafa,1.82))
const key=new T.DirectionalLight(0xfffbf2,1.75)
key.position.set(-100,850,-460);key.target.position.set(220,0,0)
key.castShadow=true;key.shadow.mapSize.set(2048,2048)
Object.assign(key.shadow.camera,{left:-560,right:560,top:560,bottom:-560,near:10,far:1900})
key.shadow.normalBias=.48;key.shadow.bias=-.00008
scene.add(key,key.target)
const rim=new T.DirectionalLight(0xe5f8ff,.75);rim.position.set(330,230,420);scene.add(rim)
const floor=new T.Mesh(new T.PlaneGeometry(3900,3900),new T.ShadowMaterial({opacity:.13}))
floor.rotation.x=-Math.PI/2;floor.position.y=-82.6;floor.receiveShadow=true;scene.add(floor)
const white=0xf5f6f1,navy=0x103c58,teal=0x008b93,fire=0xf85b24,gold=0xffb633,carbon=0x182937,wood=0xc58d4b,silver=0xaebfc6,smoke=0xd1e1e4
const meshes=[]
function add(k,name,geo,col,pt=[0,0,0],edge=true){
 const mat=col.isMaterial?col:new T.MeshStandardMaterial({color:col,side:T.DoubleSide,metalness:col===silver?.45:.02,roughness:.64})
 const obj=new T.Mesh(geo,mat);obj.position.copy(V(...pt));obj.name=name
 obj.userData={k,orig:obj.position.toArray(),color:mat.color.getHex()}
 if(edge)obj.add(new T.LineSegments(new T.EdgesGeometry(geo,32),new T.LineBasicMaterial({color:0x1a4052,transparent:true,opacity:.48})))
 obj.castShadow=!mat.transparent;obj.receiveShadow=true;model.add(obj);meshes.push(obj);return obj
}
function rect(k,n,x,y,z,l,w,h,c){return add(k,n,new T.BoxGeometry(l,h,w),c,[x,y,z])}
function sheet(k,n,xy,off,t,c,side=false,edge=true){
 const geo=new T.ExtrudeGeometry(new T.Shape(xy.map(([x,y])=>new T.Vector2(x,side?y:-y))),{depth:t,bevelEnabled:false})
 if(!side)geo.rotateX(-Math.PI/2)
 return add(k,n,geo,c,side?[0,off,0]:[0,0,off],edge)
}
function rod(k,n,a,b,r,c){
 const A=V(...a),B=V(...b),obj=add(k,n,new T.CylinderGeometry(r,r,A.distanceTo(B),32),c)
 obj.position.copy(A.clone().lerp(B,.5));obj.userData.orig=obj.position.toArray()
 obj.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),B.sub(A).normalize());return obj
}
// Tapered bevel-cut panel, with distinct inner and outer corner rings
function facet(k,n,outer,inner,c){
 const pts=[...outer,...inner].map(a=>V(...a)),a=[]
 const tri=(i,j,k)=>a.push(...pts[i].toArray(),...pts[j].toArray(),...pts[k].toArray())
 const quad=(i,j,k,l)=>{tri(i,j,k);tri(i,k,l)}
 quad(0,1,2,3);quad(4,7,6,5)
 for(let i=0;i<4;i++){let j=(i+1)%4;quad(i,j,j+4,i+4)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(a,3));g.computeVertexNormals()
 return add(k,n,g,c)
}
sheet('wing','W  /  整板主翼',[[0,-30],[280,-330],[480,-330],[480,-307],[425,-307],[425,-55],[480,-55],[480,55],[425,55],[425,307],[480,307],[480,330],[280,330],[0,30]],-2.5,5,white)
const flaps=[]
for(let s of [-1,1]){
 const q=s>0?'左':'右'
 const fl=sheet('elev',q+'升降副翼',[[0,56*s],[0,306*s],[53.5,306*s],[53.5,56*s]],-2.5,5,smoke)
 fl.position.x=fl.userData.orig[0]=426.5;flaps.push(fl)
 let layer=0
 const paint=(pts,col)=>sheet('paint','纸燕涂装',pts.map(([x,y])=>[x,s*y]),2.54+.06*(layer++),.035,col,false,false)
 paint([[1,30],[280,329],[327,329],[108,108]],navy)
 paint([[1,30],[280,329],[293,329],[70,92]],fire)
 paint([[133,126],[334,329],[351,329]],teal)
 paint([[148,132],[361,329],[374,329]],gold)
 paint([[363,322],[405,322],[405,312]],navy)
 paint([[407,56],[407,306],[424,306],[424,56]],navy)
 paint([[414,56],[414,306],[418,306],[418,56]],teal)
 paint([[370,58],[403,58],[403,62]],fire)
 paint([[135,39],[282,71],[293,80]],smoke)
 sheet('tip',q+'翼尖  /  48 mm',D.fin.map(([x,z])=>[x,z+2.5]),s*327.5-2.5,5,navy,true)
 for(let y of [324.88,330.12]){
  const f=(pts,c)=>sheet('paint','翼尖识别色',pts,s*y-.06,.12,c,true,false)
  f([[280,2.5],[332,50.5],[390,50.5],[338,2.5]],fire)
  f([[347,2.5],[399,50.5],[413,50.5],[361,2.5]],gold)
  f([[380,2.5],[432,50.5],[437,50.5],[385,2.5]],teal)
 }
 sheet('wall',q+'腹舱侧壁',D.wall,s*27.5-2.5,5,white,true)
 sheet('hood',q+'电调罩侧壁',D.hood,s*22.5-2.5,5,navy,true)
 rect('motor',q+'座侧片  /  50 × 15',25,s*23.5,-10,50,3,15,wood)
 rod('spar',q+'斜杆  /  Ø3',[38,s*40,-4],[299,s*270,-4],1.5,carbon)
 rect('joint',q+'杆端搭片  /  24 × 16',296,s*264,-7,24,16,3,wood)
 rect('servo',q+' MG90S  /  17 g',325,s*179,13.5,23,12,22,navy)
 rect('servo',q+'舵机安装座',325,s*179,6,31,14,2,carbon)
 rect('servo',q+'摆臂',329,s*186,26,4,17,2,fire)
 rod('servo',q+'输出轴',[329,s*180,23],[329,s*180,27],3,silver)
 rod('links',q+'连杆占位',[329,s*193,26],[439,s*193,17],.85,silver)
 rect('links',q+'舵角',439,s*193,10,8,2,15,fire)
 for(let y of [83,180,279])rect('hinge',q+'铰链占位',425.75,s*y,2.96,25,11,.65,silver)
 facet('vbelly',q+'腹盖斜面',[[0,30*s,-47.5],[36,7*s,-79.5],[236,7*s,-79.5],[260,30*s,-47.5]],
 [[5,24*s,-47.5],[36,4.5*s,-74.5],[236,4.5*s,-74.5],[255,24*s,-47.5]],teal)
 sheet('paint','侧壁色带',[[0,-31],[0,-47.5],[260,-47.5],[345,-11],[231,-35]],s*30.1-.05,.1,navy,true,false)
 sheet('paint','侧壁色带',[[0,-22],[0,-28],[112,-29]],s*30.1-.05,.1,fire,true,false)
}
sheet('tip','K  /  尾部三角折片',D.crest.map(([x,z])=>[x,z+2.5]),-2.5,5,fire,true)
sheet('hood','短前罩  /  顶部可拆',D.top,-25,50,fire,true)
for(let i=0;i<4;i++){
 let x=32+i*8
 const slot=rect('vent','通风位置示意',x,0,31.65-9*x/80,3.3,30,.42,carbon)
 slot.rotation.z=-.112
}
for(let z of [-4,4])rod('spar',z>0?'上横杆':'下横杆',[304,-310,z],[304,310,z],1.5,carbon)
rect('motor','前座板  /  50 × 50',-1.5,0,7.5,3,50,50,wood)
rect('wall','前端封片',2.5,0,-33,5,50,29,white)
rod('motor','A2208  /  47 g',[-33,0,12.5],[-3,0,12.5],14,carbon)
rod('motor','电机外壳',[-29,0,12.5],[-10,0,12.5],14.25,fire)
rod('prop','轴与桨夹',[-51,0,12.5],[-33,0,12.5],3,silver)
rod('prop','桨帽',[-52,0,12.5],[-45,0,12.5],6,navy)
for(let s of [-1,1]){
 const blade=[[1,2],[7,3],[24,7],[47,8],[65,5],[76.2,0],[74,-3],[42,-6],[24,-6],[6,-3]]
 const geo=new T.ExtrudeGeometry(new T.Shape(blade.map(([a,b])=>new T.Vector2(-s*a,s*b))),{depth:2.5,bevelEnabled:false})
 geo.rotateY(Math.PI/2)
 add('prop','6040  /  外形占位',geo,carbon,[-44.25,0,12.5]).rotation.x=.46
}
const disk=new T.CircleGeometry(76.2,96);disk.rotateY(Math.PI/2)
add('disk','桨盘包络 Ø152.4',disk,new T.MeshBasicMaterial({color:fire,opacity:.21,transparent:true,side:T.DoubleSide,depthWrite:false}),[-43,0,12.5])
const rimG=new T.TorusGeometry(76.2,.9,8,100);rimG.rotateY(Math.PI/2)
add('disk','桨盘边界',rimG,fire,[-43,0,12.5],false)
rect('esc','30A V2  /  38.1 g',41,0,10.5,58,26,16,carbon)
for(let x=21;x<60;x+=5)rect('esc','散热片示意',x,0,19,2,24,1,silver)
rect('receiver','iA6B  /  15 g',259,0,-10,48,27,15,navy)
rect('receiver','接收机端口',277,0,-18,11,24,1,gold)
for(let x of [96,141,186])rect('tray','穿带间隔条',x,0,-5,10,42,5,white)
rect('tray','电池托板  /  100 × 32',141,0,-9,100,32,3,wood)
rect('tray','缓冲层',141,0,-11.5,94,32,2,smoke)
rect('bat','3S 2200  /  106 × 35 × 27 占位',140,0,-26,106,35,27,teal)
for(let x of [120,162]){
 rect('band','绑带底',x,0,-40.5,10,44,2,navy)
 for(let s of [-1,1])rect('band','绑带侧',x,s*21,-23,10,2,35,navy)
 rect('band','绑带顶',x,0,-6.5,10,44,2,navy)
}
for(let x of [36,236]){
 const front=x===36,j=front?0:260,z=front?1:-1
 facet('vbelly',front?'腹盖前收面':'腹盖后收面',[[j,-30,-47.5],[j,30,-47.5],[x,7,-79.5],[x,-7,-79.5]],
 [[j+5*z,-24,-47.5],[j+5*z,24,-47.5],[x,4.5,-74.5],[x,-4.5,-74.5]],fire)
 const pg=new T.ExtrudeGeometry(new T.Shape([[-23,-47.5],[23,-47.5],[3,-73.5],[-3,-73.5]].map(([y,h])=>new T.Vector2(-y,h))),{depth:5,bevelEnabled:false})
 pg.rotateY(Math.PI/2);add('vbelly','腹盖内隔片',pg,white,[x+z*14-2.5,0,0])
}
facet('vbelly','折脊底面',[[36,-7,-79.5],[36,7,-79.5],[236,7,-79.5],[236,-7,-79.5]],[[36,-4.5,-74.5],[36,4.5,-74.5],[236,4.5,-74.5],[236,-4.5,-74.5]],navy)
for(let x of [86,186])rect('vbelly','可更换耐磨木条',x,0,-81,100,8,3,wood)
sheet('back','尾部斜底板',[[260,-47.5],[365,-2.5],[352.3,-2.5],[260,-42.06]],-25,50,smoke,true)
rod('cg','当前重心投影',[0,-140,50],[0,140,50],1.3,fire)
add('cg','重心 X 投影',new T.SphereGeometry(6,24,12),fire,[0,0,50])
function label(x,y,w,h,art) {
 const img=document.createElement('canvas');img.width=1024;img.height=1024*h/w
 const ctx=img.getContext('2d');ctx.scale(1024/w,1024/w);art(ctx)
 const map=new T.CanvasTexture(img);map.colorSpace=T.SRGBColorSpace;map.anisotropy=8
 const geo=new T.PlaneGeometry(w,h);geo.rotateX(-Math.PI/2);geo.rotateY(-Math.PI/2)
 add('paint','纸燕标记',geo,new T.MeshBasicMaterial({map,transparent:true,depthWrite:false,side:T.DoubleSide}),[x,y,2.71],false)
}
label(364,-122,122,50,c=>{
 c.fillStyle='#0f344a';c.font='italic 900 40px sans-serif';c.textAlign='center';c.fillText('DD01',69,36)
 c.fillStyle='#077b82';c.font='bold 10px sans-serif';c.fillText('P A P E R   W I N G',69,52)
})
label(365,114,69,69,c=>{
 c.fillStyle='#10364c';c.beginPath();c.arc(35,35,34,0,Math.PI*2);c.fill()
 c.fillStyle='#faf9ef';c.beginPath();c.moveTo(9,22);c.lineTo(34,30);c.lineTo(61,15);c.lineTo(42,38);c.lineTo(47,57);c.lineTo(32,43);c.lineTo(18,52);c.lineTo(25,37);c.fill()
 c.fillStyle='#ff682e';c.beginPath();c.moveTo(34,30);c.lineTo(61,15);c.lineTo(41,37);c.fill()
})
const views=[
 ['整机',[-.81,.94,1.12],[200,0,0],900,657,'从折纸到飞翼','保留宽直后缘、上折翼尖和小三角折片。电池移到翼下，上方只留短电调罩。拖动可看机腹。'],
 ['俯视',[0,1,.00001],[212,0,0],634,780,'660 × 480 mm','机头朝左。左右升降副翼各有独立舵机。橙色重心线仅表示 X 坐标，未确定首飞重心。'],
 ['腹脊',[-.9,-.65,.9],[216,0,-22],880,578,'折出下方的 V 形','侧板下方两片斜面收向 14 mm 宽的平脊。中央两段窄木条供磨耗试验，单脊没有横向支撑。'],
 ['开舱',[-.25,-1,.42],[162,0,-20],435,282,'电池在下面，电调在上面','隐藏腹盖和近侧舱壁。从下方看，青色为电池，深蓝为接收机。绑带穿过托板与机翼间的空隙。'],
 ['前座',[-.76,-.51,.91],[40,0,-1],275,210,'把前座连到两侧','隐藏桨、近侧壁及舱盖。座板后两片木侧片贴在翼下和舱壁内侧。孔位、通风和螺钉未定。'],
 ['杆端',[0,-1,.00001],[274,247,-4],169,180,'补上斜杆与横杆的间隔','从下方看，斜杆末端移至 X299，木搭片覆盖两根杆。圆杆与平木片的贴合需试做鞍形胶座，先验剥离。'],
 ['桨盘',[0,.00001,1],[190,0,0],674,373,'前桨能离地多少？','橙圈是整副桨旋转包络。以耐磨条前端为支点改变姿态。仅算刚性平地，未计草丛、侧倾或压缩。'],
 ['分解',[-.7,.56,1],[205,0,-53],975,838,'从上到下看装配','从短前罩、主翼、托板与电池，到 V 形腹盖。分离距离为示意。紧固、线束与机构仍待验证。'],
 ['纸模',[-.71,.52,1.06],[229,0,0],872,560,'蛋蛋的纸飞机','按六张照片归纳轮廓。窄端暂作机头，中央下折、尾端局部上折。此处只展示折法，电动版的称重数据不适用于纸模。']
]
sheet('paper','纸模主翼',D.wing,-.45,.9,white)
for(let s of [-1,1]){
 sheet('paper','纸模翼尖',D.fin,s*329-.45,.9,white,true)
 sheet('paper','折纸前缘叠层',[[0,0],[0,30*s],[280,330*s],[42,17*s]],-.95,.48,smoke)
 facet('paper','下折纸脊',[[0,10*s,0],[470,10*s,0],[470,0,-23],[0,0,-23]],[[0,10*s,.8],[470,10*s,.8],[470,0,-22.2],[0,0,-22.2]],white)
}
sheet('paper','尾部小折片',D.crest,-.45,.9,white,true)
const ground=rect('ground','参考平面',220,0,-84.5,700,388,4,0x89a8b2)
model.remove(ground);scene.add(ground)
let index=0,plain=false,cgOn=false
let rows=structuredClone(D.rows)
const batt=$('#bat'),tail=$('#tail'),pitch=$('#pitch')
function cal(){
 const b=+batt.value,t=+tail.value
 let mass=t,moment=t*430
 rows.forEach(r=>{if(r.code==='bat')r.x=b;mass+=r.g;moment+=r.g*r.x})
 return {mass,x:mass?moment/mass:0,b,t}
}
const lift={hood:224,esc:142,motor:74,prop:74,servo:88,links:88,tip:115,spar:-36,joint:-36,wall:-92,back:-92,tray:-125,bat:-186,band:-186,receiver:-175,vbelly:-275}
const draw=()=>renderer.render(scene,cam)
function update(){
 const {mass,x,b,t}=cal(),paper=index===8
 let deg=index===6?+pitch.value:0,theta=deg*Math.PI/180
 model.rotation.z=theta
 model.position.set(36-36*Math.cos(theta)-82.5*Math.sin(theta),-82.5-36*Math.sin(theta)+82.5*Math.cos(theta),0)
 for(let o of meshes){
  const {k,orig,color}=o.userData;o.position.fromArray(orig)
  if(k==='bat')o.position.x+=b-140
  if(k==='cg')o.position.x=x
  if(index===7)o.position.y+=lift[k]||0
  o.visible=paper?k==='paper':k!=='paper'
  if(k==='ground'||k==='disk')o.visible=index===6
  if(k==='cg')o.visible=cgOn&&!paper&&mass>0
  if(k==='joint'){o.material.transparent=index===5;o.material.opacity=index===5?.62:1; o.material.depthWrite=index!==5}
  if(k==='paint')o.visible=!plain&&![3,4,5,7,8].includes(index)
  if(['hood','tip','vbelly','elev'].includes(k))o.material.color.setHex(plain?white:color)
  if(index===3&&(k==='vbelly'||(k==='wall'&&orig[2]>0)))o.visible=false
  if(index===4&&(['hood','vent','prop','vbelly'].includes(k)||(k==='wall'&&orig[2]>0)))o.visible=false
  if((index===7||index===4)&&k==='vent')o.visible=false
 }
 floor.visible=[0,1,4,8].includes(index)
 $('#mass').textContent=paper?'—':mass.toFixed(1);$('#cg').textContent=paper||!mass?'—':'X'+x.toFixed(1)
 $('#load').textContent=paper?'—':(mass/23.28).toFixed(1)
 $('#bx').textContent=b+' mm';$('#tx').textContent='+'+t+' g';$('#px').textContent=deg+'°'
 $('#sum').textContent=mass?mass.toFixed(1)+' g    /    X'+x.toFixed(1)+' mm    /    含尾部 +'+t+' g':'请补充质量'
 const gap=18.8*Math.cos(theta)-79*Math.sin(theta)
 const hint=$('#hint')
 hint.className=index===6||index===5||(!paper&&(x>=194||!mass))?'warn':''
 hint.textContent=paper?'纸模与电动版分别验证。点其他选项返回电动版。':
 index===6?'桨盘最低点距地 '+gap.toFixed(1)+' mm。'+(gap<=0?'包络已触地。':'静态有间隙，仍不能据此批准起降。'):
 index===5?'杆端中心距从 27 缩至 5 mm。图中搭片为占位，不能视为已验证的刚接。':
 !mass?'账本总重为零。':x>=194?'已达到或超过原裸翼中性点估算，检查装机清单。':
 '裸翼参考 X194，当前相差 '+(194-x).toFixed(1)+' mm。未计舱体和推进气流，不能据此判断适飞。'
 $('#point').classList.toggle('on',cgOn);$('#style').classList.toggle('on',plain)
 draw()
}
function resize(){
 const w=stage.clientWidth,h=stage.clientHeight,a=w/h
 renderer.setSize(w,h,false)
 const dy=Math.max(views[index][4],views[index][3]/a)/2
 Object.assign(cam,{top:dy,bottom:-dy,left:-dy*a,right:dy*a});cam.updateProjectionMatrix();draw()
}
function set(i){
 index=i;cgOn=i===1;$('#pick').textContent=''
 const [label,axis,target,w,h,title,desc]=views[i]
 $('h2').textContent=title;$('#desc').textContent=desc;$('#num').textContent='0'+(i+1)+'   /   09     ·    '+label
 $('aside .stats').hidden=i===8;$('#extra').hidden=i===6||i===8;$('#att').hidden=i!==6
 batt.hidden=batt.previousElementSibling.hidden=i===8
 $('#point').hidden=$('#style').hidden=i===8
 $('nav').querySelectorAll('button').forEach((b,j)=>b.classList.toggle('on',i===j))
 cam.zoom=1;orbit.target.copy(V(...target));cam.position.copy(orbit.target).addScaledVector(new T.Vector3(...axis).normalize(),1800)
 orbit.update();update();resize()
}
views.forEach(([n],i)=>{let b=document.createElement('button');b.textContent=n;b.onclick=()=>set(i);$('nav').append(b)})
$('#reset').onclick=()=>set(index);$('#point').onclick=()=>{cgOn=!cgOn;update()};$('#style').onclick=()=>{plain=!plain;update()}
batt.oninput=tail.oninput=pitch.oninput=update
let start
can.onpointerdown=e=>start=[e.clientX,e.clientY]
can.onpointerup=e=>{
 if(!start||Math.hypot(e.clientX-start[0],e.clientY-start[1])>5)return
 const rc=can.getBoundingClientRect(),ray=new T.Raycaster()
 ray.setFromCamera({x:2*(e.clientX-rc.x)/rc.width-1,y:1-2*(e.clientY-rc.y)/rc.height},cam)
 $('#pick').textContent=ray.intersectObjects(meshes.filter(o=>o.visible),false)[0]?.object.name||''
}
function download(blob,name){
 let a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000)
}
function ledger(){
 const body=$('tbody');body.textContent=''
 rows.forEach((r,i)=>{
  let tr=document.createElement('tr')
  function cell(s){let t=document.createElement('td');t.textContent=s;tr.append(t);return t}
  cell(r.name)
  for(const k of ['g','x']){
   let f=document.createElement('input')
   f.type='number';f.value=+r[k].toFixed(3);f.step='any';f.min=k==='g'?0:r.code==='bat'?118:-300;f.max=k==='g'?5000:r.code==='bat'?166:900
   f.required=true;f.setAttribute('aria-label',r.name+k)
   if(k==='x'&&r.code==='bat')f.step=1
   f.oninput=()=>{if(f.checkValidity()){r[k]=+f.value;if(k==='x'&&r.code==='bat')batt.value=f.value;update()}}
   f.onchange=()=>{if(!f.checkValidity())f.value=+r[k].toFixed(3)}
   cell('').append(f)
  }
  cell(r.source);body.append(tr)
 })
}
$('#ledger').onclick=()=>{ledger();$('dialog').showModal()}
$('#close').onclick=()=>$('dialog').close()
$('#defaults').onclick=()=>{rows=structuredClone(D.rows);batt.value=140;tail.value=0;pitch.value=0;update();ledger()}
$('#export').onclick=()=>download(new Blob([JSON.stringify({version:'0.2',units:'mm, g',...cal(),tailX:430,rows},null,2)],{type:'application/json'}),'DD01-v02-mass.json')
async function save(){
 const prev=index,pt=cgOn;set(0)
 const g=new T.Group();g.scale.setScalar(.001);g.name="DD01 · 纸燕 660 v0.2"
 for(let o of meshes.filter(a=>a.visible)){
  let c=o.clone(false);c.userData={};g.add(c)
 }
 set(prev);cgOn=pt;update()
 const data=await new GLTFExporter().parseAsync(g,{binary:true})
 download(new Blob([data],{type:'model/gltf-binary'}),'DD01-v02.glb')
}
$('#save').onclick=save
orbit.addEventListener('change',draw);set(0);new ResizeObserver(resize).observe(stage)
