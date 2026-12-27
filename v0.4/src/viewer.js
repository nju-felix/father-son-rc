import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
const plan=__PLAN__, s=plan.info, $=id=>document.getElementById(id), rad=Math.PI/180
const data=Uint8Array.from(atob(__GLB__),a=>a.charCodeAt(0))
const canvas=$('model'), stage=$('stage')
let scene, craft, body, renderer, camera, orbit, marker, ring, grid, floor, shadow, picker, selected
const meshes=[], state={open:false,mark:false,disk:false,explode:false,xray:false}
let frame=0, index=0, zoom=1, down=0
const views=[
 ['斜俯',[-.93,.92,1.26],[281,28,0],1010,692],
 ['顶视',[.0001,1,0],[263,0,0],1050,740],
 ['腹面',[.0001,-1,0],[263,0,0],1050,740],
 ['侧视',[0,.025,1],[246,25,0],740,420],
 ['正视',[-1,.03,0],[264,8,0],990,440],
 ['前座',[-.3,-1,.57],[20,0,0],252,220],
 ['杆端',[.3,-1,.3],[318,-5,307],135,125],
 ['电装',[0,1,.46],[154,14,0],415,265],
 ['后缘',[1,.76,1.14],[421,0,215],500,312]]
function init(gltf){
 scene=new T.Scene()
 renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,preserveDrawingBuffer:true})
 renderer.setPixelRatio(Math.min(2,devicePixelRatio))
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
 camera=new T.OrthographicCamera(-1,1,1,-1,1,6000)
 orbit=new OrbitControls(camera,canvas);orbit.addEventListener('change',draw)
 orbit.minZoom=.35;orbit.maxZoom=16;orbit.screenSpacePanning=true
 scene.add(new T.HemisphereLight(0xfaffff,0xd4e3eb,1.75))
 const sun=new T.DirectionalLight(0xfff7e9,2.05)
 sun.position.set(-205,1050,-410);sun.target.position.set(260,0,0);sun.castShadow=true
 sun.shadow.mapSize.set(2048,2048)
 Object.assign(sun.shadow.camera,{left:-800,right:800,top:800,bottom:-800,near:10,far:2900})
 sun.shadow.bias=-.00015;sun.shadow.normalBias=.5;sun.shadow.radius=3
 scene.add(sun,sun.target)
 const fill=new T.DirectionalLight(0xefffff,1.15);fill.position.set(160,-435,658);scene.add(fill)
 craft=new T.Group();scene.add(craft)
 body=gltf.scene; body.scale.setScalar(1000);craft.add(body)
 for(const m of body.children){
  let k=m.name
  if(!m.isMesh||!plan.parts[k])throw Error('零件缺失 '+k)
  m.userData.p=plan.parts[k];m.userData.base=m.position.clone()
  m.material=m.material.clone();m.material.color.set(m.userData.p.color)
  m.castShadow=!m.userData.p.paint;m.receiveShadow=true
  meshes.push(m)
  if(!m.userData.p.paint){
   const edge=new T.LineSegments(new T.EdgesGeometry(m.geometry,26),
      new T.LineBasicMaterial({color:0x254352,transparent:true,opacity:.32}))
   m.add(edge)
  }
 }
 if(meshes.length!==Object.keys(plan.parts).length)throw Error('零件数量不符')
 const flat=(col)=>new T.MeshBasicMaterial({color:col,transparent:true,opacity:.92,depthTest:false})
 marker=new T.Group();craft.add(marker)
 for(const [key,col] of [['cg',0xfb5824],['np',0x008989]]){
  const g=new T.Group();g.name=key;marker.add(g)
  const sphere=new T.Mesh(new T.SphereGeometry(6,24,16),flat(col));g.add(sphere)
  const line=new T.Mesh(new T.CylinderGeometry(1.5,1.5,315,20),flat(col));line.rotation.x=Math.PI/2;g.add(line)
  line.renderOrder=11;sphere.renderOrder=12
 }
 ring=new T.Group();ring.position.set(-42,22,0);craft.add(ring)
 const disk=new T.Mesh(new T.CircleGeometry(76.2,96),new T.MeshBasicMaterial({color:0xf6551c,transparent:true,opacity:.15,side:T.DoubleSide}))
 const rim=new T.Mesh(new T.TorusGeometry(76.2,.72,8,96),new T.MeshBasicMaterial({color:0xe04a1f}))
 disk.rotation.y=rim.rotation.y=Math.PI/2; ring.add(disk,rim)
 grid=new T.GridHelper(1550,31,0x7894a0,0x9daeb5);grid.position.set(230,-79,0)
 grid.material.transparent=true;grid.material.opacity=.55;scene.add(grid)
 floor=new T.Mesh(new T.PlaneGeometry(2200,2200),new T.MeshBasicMaterial({color:0xd6e3e5,side:T.DoubleSide,transparent:true,opacity:.5}))
 floor.rotation.x=-Math.PI/2;floor.position.set(230,-79.1,0);scene.add(floor)
 shadow=new T.Mesh(new T.PlaneGeometry(3600,3600),new T.ShadowMaterial({opacity:.14}))
 shadow.rotation.x=-Math.PI/2;shadow.position.set(230,-79.05,0);shadow.receiveShadow=true;scene.add(shadow)
 picker=new T.Raycaster()
 canvas.addEventListener('pointerdown',e=>{down=[e.clientX,e.clientY]})
 canvas.addEventListener('pointerup',e=>{
  if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>4)return
  const r=canvas.getBoundingClientRect()
  picker.setFromCamera({x:2*(e.clientX-r.left)/r.width-1,y:1-2*(e.clientY-r.top)/r.height},camera)
  const hit=picker.intersectObjects(meshes.filter(m=>m.visible&&!m.userData.p.paint&&m.material.opacity>.35),false)[0]
  select(hit?.object)
 })
 new ResizeObserver(resize).observe(stage)
 view(0)
 document.body.dataset.ready='true'
}
function select(m){
 if(selected)selected.material.emissive.setHex(0)
 selected=m
 if(m)m.material.emissive.setHex(0x71370d)
 $('pick').textContent=m?(m.name+'　'+m.userData.p.name):''
 draw()
}
function draw(){
 if(!renderer||frame)return
 frame=requestAnimationFrame(()=>{
  frame=0
  shadow.visible=camera.position.y>80&&index!==1&&index!==2
  renderer.render(scene,camera)
 })
}
function resize(){
 const w=stage.clientWidth,h=stage.clientHeight
 if(!w||!h||!renderer)return
 renderer.setSize(w,h,false)
 const v=views[index],size=Math.max(v[3]/(w/h),v[4])*(state.explode?1.21:1)*(h<770&&index===0&&w>750?1.15:1)
 camera.top=size/2;camera.bottom=-size/2
 camera.right=size*w/h/2;camera.left=-camera.right;camera.updateProjectionMatrix();draw()
}
function view(n){
 if(!renderer)return
 index=n
 for(let k of Object.keys(state))state[k]=false
 if(n===7)state.open=true
 if(n===3)state.disk=true
 if(n===5||n===6)state.xray=true
 $('pitch').value=0
 const [title,eye,at]=views[n]
 orbit.target.set(...at)
 camera.position.copy(new T.Vector3(...eye).normalize().multiplyScalar(1800).add(orbit.target))
 camera.zoom=1;camera.lookAt(orbit.target);orbit.update()
 select(null);resize();refresh()
}
function refresh(){
 let b=+$('bat').value,g=+$('tail').value,d=+$('pitch').value,e=+$('elev').value,r=+$('roll').value
 let total=s.mass+g,x=(s.x*s.mass+165.8*(b-s.bat)+475*g)/total,z=s.z*s.mass/total
 let ref=b+(186.4-x)*total/165.8
 let gap=24.8*Math.cos(rad*d)-48*Math.sin(rad*d)
 for(const [k,v] of Object.entries({
  mass:total.toFixed(1),cg:'X'+x.toFixed(1),load:(total/s.area).toFixed(2),margin:((s.neutral-x)*100/s.mac).toFixed(1)+'%',
  vb:'X'+b+' mm',vt:g+' g',vp:d+'°',ve:e+'°',vr:r+'°',angles:'左舵 '+(e-r)+'°　右舵 '+(e+r)+'°　/　正值向上，仅作演示',
  gap:(gap<=0?'触地 ':'净空 ')+gap.toFixed(1)+' mm',
  vv:'侧面积矩比 '+(s.side+s.sideSlope*(x-s.x)).toFixed(4)
 }))$(k).textContent=v
 $('gap').style.color=gap<5?'#b43a19':'#007578'
 $('advice').textContent='若试摆到 X186.4，电池需在 X'+ref.toFixed(1)+(ref<125||ref>159?'，超出设计行程。先检查增重。':'。实物需复测重心与走线。')
 $('legend').textContent=state.mark?'橙色 CG X'+x.toFixed(1)+'　青色 NP X'+s.neutral.toFixed(1):state.explode?'分解示意　/　读数按装配状态':'840 × 525 mm　/　双板飞翼'
 if(!renderer)return
 for(const k in state)$(k).classList.toggle('on',state[k])
 Array.from($('top').children).forEach((btn,i)=>btn.classList.toggle('on',i===index))
 for(const m of meshes){
   const p=m.userData.p, group=p.group
   const [dx,dy,dz]=state.explode?p.move:[0,0,0]
   m.position.copy(m.userData.base).add(new T.Vector3(dx+(m.name==='BAT'?b-s.bat:0),dz,-dy).multiplyScalar(.001))
   m.rotation.z=0
   if(group.startsWith('elev')){
     const a=(e+(group==='elevR'?r:-r))*rad
     m.rotation.z=a
     m.position.x+=.464*(1-Math.cos(a))+.0025*Math.sin(a)
     m.position.y+=.0025*(1-Math.cos(a))-.464*Math.sin(a)
   }
   m.visible=!(state.open&&group==='hatch')&&!(group==='link'&&(e||r||state.explode))
   let fade=state.xray&&(['wing','fins','bay','keel','hatch','elevL','elevR'].includes(group)||m.name==='VL'||m.name==='VR'||m.name==='QL'||m.name==='QR')
   if(fade&&p.paint)m.visible=false
   const mat=m.material
   mat.transparent=fade;mat.opacity=fade?.16:1;mat.depthWrite=!fade;m.castShadow=!fade&&!p.paint
   if(m.children[0])m.children[0].material.opacity=fade?.16:.32
 }
 // Nose down positive. The forward bottom edge (X6, Z -79) stays on ground.
 craft.rotation.z=d*rad
 const pivot=new T.Vector3(6,-79,0)
 craft.position.copy(pivot).sub(pivot.clone().applyAxisAngle(new T.Vector3(0,0,1),d*rad))
 marker.visible=state.mark
 marker.children[0].position.set(x,z,0);marker.children[1].position.set(s.neutral,0,0)
 ring.visible=grid.visible=floor.visible=state.disk
 draw()
}
$('reset').onclick=()=>{
 $('bat').value=s.bat
 for(const k of ['tail','pitch','elev','roll'])$(k).value=0
 view(0);refresh()
}
$('flat').onclick=()=>{$('elev').value=0;$('roll').value=0;refresh()}
for(let i=0;i<views.length;i++){
 const el=document.createElement('button');el.textContent=views[i][0];el.onclick=()=>view(i);$('top').append(el)
}
for(const k of Object.keys(state))$(k).onclick=()=>{
 state[k]=!state[k]
 if(k==='explode'&&state.explode){state.open=false;state.disk=false;$('pitch').value=0}
 if(k==='disk'&&state.disk)state.explode=false
 select(null);resize();refresh()
}
for(const k of ['bat','tail','pitch','elev','roll'])$(k).oninput=()=>{
 if(k==='pitch'){state.disk=true;state.explode=false;resize()}
 if(k==='bat'||k==='tail'){state.mark=true;if(k==='bat')state.open=true}
 refresh()
}
$('download').title='导出初始装配模型，不保存模拟姿态'
$('download').onclick=()=>{
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([data],{type:'model/gltf-binary'}));a.download='DD01-v04.glb';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
$('list').onclick=()=>{
 const rows=plan.ledger.map(r=>r.id==='BAT'?{...r,x:+$('bat').value}:r)
 rows.push({name:'后缘额外增重',g:+$('tail').value,x:475,z:0,source:'当前模拟'})
 document.querySelector('tbody').innerHTML=rows.map(r=>'<tr><td>'+r.name+'</td><td>'+r.g.toFixed(2)+'</td><td>'+r.x.toFixed(1)+'</td><td>'+r.z.toFixed(1)+'</td><td>'+r.source+'</td></tr>').join('')
 $('book').showModal()
}
$('close').onclick=()=>$('book').close()
function fallback(e){
 console.warn(e);renderer=null
 $('fallback').src='data:image/png;base64,'+__STILL__
 $('fallback').style.display='block';$('pick').textContent='浏览器无法绘制 3D，显示静态预览。可导出 GLB。'
 document.querySelector('.tools').style.display='none';$('top').style.display='none'
}
refresh()
new GLTFLoader().parseAsync(data.buffer,'').then(init).catch(fallback)
