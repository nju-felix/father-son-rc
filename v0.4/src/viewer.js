import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {parts, groups, routes} from './details.js'
const plan=__PLAN__, s=plan.info, $=id=>document.getElementById(id), rad=Math.PI/180
const data=Uint8Array.from(atob(__GLB__),a=>a.charCodeAt(0))
const canvas=$('model'), stage=$('stage')
let scene, craft, body, renderer, camera, orbit, marker, ring, grid, floor, shadow, picker, selected
const meshes=[], state={open:false,mark:false,disk:false,explode:false,xray:false}
let frame=0, index=0, down=null
const views=[
 ['斜俯',[-.93,.92,1.26],[281,28,0],1010,692],
 ['顶视',[.0001,1,0],[263,0,0],1050,740],
 ['腹面',[.0001,-1,0],[263,0,0],1050,740],
 ['侧视',[0,.025,1],[246,25,0],740,420],
 ['正视',[-1,.03,0],[264,8,0],990,440],
 ['前座',[-.3,-1,.57],[20,0,0],252,220],
 ['杆端',[.3,-1,.3],[318,-5,307],135,125],
 ['电装',[0,1,.46],[154,14,0],415,265],
 ['后缘',[1,.76,1.14],[421,0,215],500,312],['走线',[.003,1,.12],[168,12,0],580,600]]
function init(gltf){
 scene=new T.Scene()
 renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,preserveDrawingBuffer:false})
 renderer.setPixelRatio(Math.min(2,devicePixelRatio))
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
 camera=new T.OrthographicCamera(-1,1,1,-1,1,6000)
 orbit=new OrbitControls(camera,canvas);orbit.addEventListener('change',draw)
 orbit.minZoom=.35;orbit.maxZoom=16;orbit.screenSpacePanning=true
 scene.add(new T.HemisphereLight(0xfaffff,0xd4e3eb,1.75))
 const sun=new T.DirectionalLight(0xfff7e9,2.05)
 sun.position.set(-205,1050,-410);sun.target.position.set(260,0,0);sun.castShadow=true
 sun.shadow.mapSize.set(...(innerWidth<850?[1024,1024]:[2048,2048]))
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
 initAtlas()
 const pointers=new Set()
 canvas.addEventListener('pointerdown',e=>{
  pointers.add(e.pointerId);down=pointers.size===1?[e.clientX,e.clientY]:null
 })
 canvas.addEventListener('pointercancel',e=>{pointers.delete(e.pointerId);down=null})
 canvas.addEventListener('pointermove',e=>{if(down&&Math.hypot(e.clientX-down[0],e.clientY-down[1])>5)down=null})
 canvas.addEventListener('pointerup',e=>{
  pointers.delete(e.pointerId)
  if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>4)return
  down=null
  const r=canvas.getBoundingClientRect()
  picker.setFromCamera({x:2*(e.clientX-r.left)/r.width-1,y:1-2*(e.clientY-r.top)/r.height},camera)
  if (wireMode){
   const h=picker.intersectObjects(wires.children,true)[0]
   if(h){chooseWire(h.object.userData.id);return}
  }
  const hits=picker.intersectObjects(meshes.filter(m=>m.visible&&!m.userData.p.paint),false)
  const hit=hits.find(h=>h.object.material.opacity>.35)||hits[0]
  if(hit)inspect(hit.object.name,false);else if(!wireMode)clearPart()
 })
 new ResizeObserver(resize).observe(stage)
 restoreRoute()
 document.body.dataset.ready='true'
}
function select(m){
 if(selected)selected.material.emissive.setHex(0)
 compareId=''
 selected=m
 if(m)m.material.emissive.setHex(0x812800)
 $('pick').textContent=''
 draw()
}
function draw(){
 if(!renderer||frame)return
 frame=requestAnimationFrame(()=>{
  frame=0
  shadow.visible=camera.position.y>80&&index!==1&&index!==2
  renderer.render(scene,camera)
  renderLeaders()
 })
}
function resize(){
 const w=stage.clientWidth,h=stage.clientHeight
 if(!w||!h||!renderer)return
 renderer.setSize(w,h,false)
 const v=views[index],size=Math.max(v[3]/(w/h),v[4])*(state.explode?1.21:1)*(h<770&&index===0&&w>750?1.15:1)
 const reserve= h<500 ? 140 : 162
 const adjusted=Math.max(size, (v[4]*(state.explode?1.21:1))*h/Math.max(160,h-reserve))
 camera.top=adjusted/2;camera.bottom=-adjusted/2
 camera.right=adjusted*w/h/2;camera.left=-camera.right;camera.updateProjectionMatrix();draw()
}
function view(n,quiet=false){
 if(!renderer)return
 index=n
 solo=false;focusOn=false
 wireMode=n===9
 if(!wireMode){wireId='';$('paths').replaceChildren()}
 if(!quiet){switchTab(wireMode?'wiring':(tabNow==='simulate'?'simulate':'inspect'));select(null)}
  for(let k of Object.keys(state))state[k]=false
 if(n===7||n===9)state.open=true
 if(n===3)state.disk=true
 if(n===5||n===6)state.xray=true
 $('pitch').value=0
 const [title,eye,at]=views[n]
 orbit.target.set(...at)
 camera.position.copy(new T.Vector3(...eye).normalize().multiplyScalar(1800).add(orbit.target))
 camera.zoom=1;camera.lookAt(orbit.target);orbit.update()
 select(null);resize();refresh();if(!quiet)details()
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
   if (wireMode&&group==='hatch')m.visible=false
   if (wireMode&&['bay','fins'].includes(group))fade=true
   if (selected && m!==selected && !p.paint)fade=true
   if (selected===m) {fade=false;m.visible=true}
   if (selected&&solo&&selected!==m)m.visible=false
   if ((selected||fade)&&p.paint)m.visible=false
   const mat=m.material
   mat.transparent=fade;mat.opacity=fade?(selected?.15:.23):1;mat.depthWrite=!fade;m.castShadow=!fade&&!p.paint
   if(m.children[0])m.children[0].material.opacity=fade?.16:.32
 }
 // Nose down positive. The forward bottom edge (X6, Z -79) stays on ground.
 craft.rotation.z=d*rad
 const pivot=new T.Vector3(6,-79,0)
 craft.position.copy(pivot).sub(pivot.clone().applyAxisAngle(new T.Vector3(0,0,1),d*rad))
 marker.visible=state.mark
 marker.children[0].position.set(x,z,0);marker.children[1].position.set(s.neutral,0,0)
 ring.visible=grid.visible=floor.visible=state.disk
 $('route').classList.toggle('on',wireMode)
 document.querySelector('.bottom').classList.toggle('readouts',state.mark||state.explode)
 syncWires(b)
 draw()
}
$('reset').onclick=()=>{
 $('bat').value=s.bat
 for(const k of ['tail','pitch','elev','roll'])$(k).value=0
 switchTab('inspect');$('query').value='';catalog();labels=true;$('labels').classList.add('on');view(0);refresh()
}
$('flat').onclick=()=>{$('elev').value=0;$('roll').value=0;refresh()}
for(let i=0;i<9;i++){
 const el=document.createElement('button');el.textContent=views[i][0];el.onclick=()=>view(i);$('top').append(el)
}
for(const k of Object.keys(state))$(k).onclick=()=>{
 if(wireMode||focusOn)view(0)
 solo=false;focusOn=false
 state[k]=!state[k]
 if(k==='explode'&&state.explode){state.open=false;state.disk=false;$('pitch').value=0}
 if(k==='disk'&&state.disk)state.explode=false
 select(null);resize();refresh();details()
}
for(const k of ['bat','tail','pitch','elev','roll'])$(k).oninput=()=>{
 if(k==='pitch'){state.disk=true;state.explode=false;resize()}
 if(k==='bat'||k==='tail'){state.mark=true;if(k==='bat')state.open=true}
 refresh();if(selected)details()
}
$('download').title='导出初始装配模型，不保存模拟姿态'
$('download').onclick=()=>{
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([data],{type:'model/gltf-binary'}));a.download='DD01-v04.glb';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
$('list').onclick=()=>{
 const rows=plan.ledger.map(r=>r.id==='BAT'?{...r,x:+$('bat').value}:r)
 rows.push({name:'后缘额外增重',g:+$('tail').value,x:475,z:0,source:'当前模拟'})
 document.querySelector('#book tbody').innerHTML=rows.map(r=>'<tr><td>'+r.name+'</td><td>'+r.g.toFixed(2)+'</td><td>'+r.x.toFixed(1)+'</td><td>'+r.z.toFixed(1)+'</td><td>'+r.source+'</td></tr>').join('')
 $('book').showModal()
}
$('close').onclick=()=>$('book').close()
function fallback(e){
 console.warn(e);renderer=null
 $('fallback').src='data:image/png;base64,'+__STILL__
 $('fallback').style.display='block';$('pick').textContent='浏览器无法绘制 3D，显示静态预览。可导出 GLB。'
 document.querySelector('.tools').style.display='none';$('top').style.display='none'
}

// Atlas presentation. Coordinates always describe installed parts, never their exploded offsets.
let tabNow='inspect', labels=true, wireMode=false, wireId='', lastWire='', wires, solo=false, focusOn=false
const dict={}, v3=(x,y,z)=>new T.Vector3(x,z,-y)
const num=x=>String(Math.round(x*100)/100).replace('-','−')
const bits=(arr)=>arr.map(num).join(' × ')
function ranges(k){
 const b=dict[k].geometry.boundingBox
 const offset=k==='BAT'?+$('bat').value-s.bat:0
 return [[b.min.x*1000+offset,b.max.x*1000+offset],[-b.max.z*1000,-b.min.z*1000],[b.min.y*1000,b.max.y*1000]]
}
function center(k){return ranges(k).map(([a,b])=>(a+b)/2)}
function pos(k){
 const m=dict[k], p=m.geometry.boundingBox.getCenter(new T.Vector3())
 return m.localToWorld(p)
}
function switchTab(t){
 tabNow=t
 for(const b of document.querySelectorAll('[data-tab]')){
  b.classList.toggle('on',b.dataset.tab===t);b.setAttribute('aria-pressed',b.dataset.tab===t)
  $(b.dataset.tab).hidden=b.dataset.tab!==t
 }
 $('panel').scrollTop=0
}
function catalog(){
 const query=$('query').value.trim().toLowerCase()
 const entries=Object.values(parts).filter(p=>[p.title,p.material,p.id,groups[p.group],plan.parts[p.id].name].some(a=>a.toLowerCase().includes(query)))
 $('count').textContent=entries.length+' 件'
 $('catalog').innerHTML=entries.length?groups.map((title,i)=>{
  const group=entries.filter(p=>p.group===i)
  if(!group.length)return ''
  return '<details '+(query||i===0?'open':'')+'><summary>'+title+'<small>'+group.length+' 件</small></summary>'+
  group.map(p=>'<button data-part="'+p.id+'"><span class="code">'+p.id+'</span>'+p.title+'<small>'+p.material.split(' · ')[0]+'</small></button>').join('')+'</details>'
 }).join(''):'<p class="helper">没有匹配的零件，试试「接收机」或「翼尖」。</p>'
}
function details(){
 const el=$('detail')
 for(const b of $('catalog').querySelectorAll('[data-part]'))b.classList.toggle('active',b.dataset.part===selected?.name)
 if(!selected){
  el.innerHTML='<div class="title"><h2>纸燕 840　<span>v0.4</span></h2><span>设计尺寸 · mm</span></div>'+
  '<div class="three"><div>主翼翼展<strong>840</strong></div><div>含舵面翼长<strong>525</strong></div><div>翼尖后伸<strong>20</strong></div></div>'+
  '<p class="helper">点选零件查看尺寸和安装位置，向下滑可量两件间距。机头窄端为 X0，朝后为正。从机尾看，Y 向右，Z 从翼板中面向上。</p>'
  return
 }
 const k=selected.name, p=parts[k], bounds=ranges(k), c=center(k)
 const dims=bounds.map(([a,b])=>b-a)
 const w=plan.ledger.find(r=>r.id===(k==='PROP'?'prop':k))
 const connections=routes().filter(r=>[r.from,r.to].includes(k))
 el.innerHTML='<div class="title"><h2><span>'+k+'</span>'+p.title+'</h2><button id="backTo">整机</button></div>'+
  '<div class="size">'+(p.size||bits(dims)).replace(' 占位','')+' <span class="unit">mm · '+p.material+(p.size?.endsWith('占位')&&!p.material.includes('占位')?' · 占位':'')+'</span></div>'+
  '<div class="pair"><button id="focus" class="'+(focusOn?'on':'')+'">'+(focusOn?'全局位置':'局部放大')+'</button><button id="only" class="'+(solo?'on':'')+'">'+(solo?'显示周边':'单独看')+'</button><button id="find">目录</button></div>'+
  '<div class="coords">'+bounds.map(([a,b],i)=>'<div><b>'+['X 向后','Y 向右','Z 向上'][i]+'</b><span>'+num(a)+' 至 '+num(b)+'</span><small>中心 '+num(c[i])+'</small></div>').join('')+'</div>'+
  '<div class="unit">装配外框 · mm　机头 X0 / 中线 Y0 / 翼中面 Z0</div>'+
  '<p class="helper">'+p.note+'</p>'+
  (w?'<p class="unit">'+w.source+'　'+num(w.g)+' g　质心 X'+num(k==='BAT'?c[0]:w.x)+'</p>':'')+
  '<label class="measure">量距至<select id="other"><option value="">选择另一个零件</option>'+
  [...new Set([...p.refs,...Object.keys(parts)])].filter(r=>r!==k).map(r=>'<option value="'+r+'">'+r+' · '+parts[r].title+'</option>').join('')+
  '</select></label><div id="distance" class="unit" aria-live="polite"></div>'+
  '<div class="refs">'+p.refs.map(r=>'<button data-part="'+r+'">'+parts[r].title+'</button>').join('')+'</div>'+
  (connections.length?'<div class="refs">'+connections.map(r=>'<button data-wire="'+r.id+'">查看'+r.name+'</button>').join('')+'</div>':'')+
  '<div class="unit">坐标为舵面回中、未分解时的轴向外框。外框中点不等于质量重心。</div>'
 $('other').value=compareId
 function measure(){
  compareId=$('other').value
  if(!compareId){$('distance').textContent='';draw();return}
  const delta=center(compareId).map((v,i)=>v-c[i])
  $('distance').textContent='外框中点直距 '+num(Math.hypot(...delta))+' mm，装配状态下从 '+k+' 到 '+compareId+' 的偏移量为 '+delta.map((d,i)=>'XYZ'[i]+' '+num(d)).join('，')+' mm。仅供定位，不能当作净距或线长。'
  draw()
 }
 $('other').onchange=()=>{
  if($('other').value){
   solo=false;focusOn=false;state.explode=false;state.open=false;state.disk=false
   $('elev').value=$('roll').value=$('pitch').value=0
   index=0;refresh();resize();aim()
  }
  measure();details()
 }
 measure()
 $('backTo').onclick=()=>view(0)
 $('find').onclick=()=>{$('panel').scrollTop=$('library').offsetTop-$('inspect').offsetTop}
 $('only').onclick=()=>{compareId='';solo=!solo;if(solo)focusOn=true;refresh();aim();details()}
 $('focus').onclick=()=>{compareId='';focusOn=!focusOn;if(!focusOn)solo=false;refresh();aim();details()}
}
function aim(){
 if(!selected)return
 craft.updateMatrixWorld(true)
 const center=pos(selected.name)
 const v=views[index]
 const dir=camera.position.clone().sub(orbit.target).normalize()
 orbit.target.copy(focusOn?center:new T.Vector3(...v[2]))
 camera.position.copy(dir.multiplyScalar(1800).add(orbit.target))
 const diag=1000*selected.geometry.boundingBox.getSize(new T.Vector3()).length()
 camera.zoom=focusOn?T.MathUtils.clamp(Math.min(camera.right*1.68,camera.top*1.32)/Math.max(diag,5),.42,16):1
 camera.updateProjectionMatrix();orbit.update();draw()
}
function inspect(k,zoom=true){
 if(!dict[k])return
 if(zoom||wireMode){
  const range=center(k)
  const mode=range[2]<-1?2:0
  view(mode,true)
  if(['linkL','linkR'].includes(k)){$('elev').value=0;$('roll').value=0}
  if(k!=='H'&&['gear','battery','tray','straps'].includes(parts[k]&&plan.parts[k].group))state.open=true
  if(mode===2){
   camera.position.set(-390,-1480,730).add(orbit.target);orbit.update()
  }
 }
 switchTab('inspect')
 solo=false;focusOn=zoom
 select(dict[k]);refresh();resize()
 if(zoom)aim()
 details()
}
function clearPart(){
 select(null);solo=false;focusOn=false;details();refresh()
}
function chooseWire(id){
 wireId=id
 view(9,true)
 switchTab('wiring')
 wireDetails()
 if(!id)return
 const pts=routes(+$('bat').value).find(r=>r.id===id).pts
 const box=new T.Box3().setFromPoints(pts.map(p=>v3(...p)))
 const dest=box.getCenter(new T.Vector3())
 const size=box.getSize(new T.Vector3()).length()
 camera.zoom=T.MathUtils.clamp(Math.min(camera.right*1.65,camera.top*1.24)/(size+26),1,8)
 orbit.target.copy(dest)
 camera.position.set(450,1650,470).add(dest);camera.updateProjectionMatrix();orbit.update();draw()
}
function wireDetails(){
 const lines=routes(+$('bat').value)
 $('lines').innerHTML=[{id:'',name:'全部线路',color:'#40586a'},...lines].map(p=>
 '<button data-wire="'+p.id+'" class="routeRow '+(p.id===wireId?'active':'')+'"><i class="swatch" style="background:'+p.color+'"></i>'+p.name+'</button>').join('')
 const active=lines.find(r=>r.id===wireId)
 const list=active?[active]:lines
 $('paths').innerHTML=list.map(r=>{
  const span=r.pts.slice(1).reduce((n,p,i)=>n+v3(...p).distanceTo(v3(...r.pts[i])),0)
  const caption='<div class="step" style="--c:'+r.color+'"><strong>'+r.ends+'</strong><small>'+r.note+'</small></div>'
  return caption+(active?'<div class="refs">'+[r.from,r.to].map(k=>'<button data-part="'+k+'">'+parts[k].title+'</button>').join('')+'</div>'+
  '<h3>折线路径约 '+Math.round(span)+' mm</h3><p class="unit">含虚线段。未计接头和弯曲余量，不作裁线长度。</p>'+
  '<table><thead><tr><th>参考点</th><th>X</th><th>Y</th><th>Z</th></tr></thead><tbody class="points">'+r.pts.map((p,j)=>'<tr><td>'+(j===0?'起点':j===r.pts.length-1?'终点':j===r.gap||j===r.gap+1?'待核':j+1)+'</td>'+p.map(x=>'<td>'+num(x)+'</td>').join('')+'</tr>').join('')+'</tbody></table>':'')
 }).join('')+'<div class="note">每条彩线代表一束线，线径放大示意。颜色不代表线序、极性或通道。舱壁和防火墙保留原几何，接口、天线、散热与实际固定仍待实物确认。</div>'
}
function syncWires(b){
 wires.visible=wireMode
 const key=wireId+'-'+b
 if(!wireMode||lastWire===key)return
 lastWire=key
 for(const m of wires.children){m.geometry.dispose();m.material.dispose()}
 wires.clear()
 for(const r of routes(b)){
  const active=!wireId||r.id===wireId
  function add(geom,loc,color=r.color){
   const mat=new T.MeshBasicMaterial({color,transparent:true,opacity:active?1:.19,depthWrite:false,depthTest:false})
   const m=new T.Mesh(geom,mat);m.position.copy(loc);m.renderOrder=active?20:18
   m.userData.id=r.id;wires.add(m);return m
  }
  const points=r.pts.map(a=>v3(...a))
  const thick=wireId?1.45:2.7
  for(let i=0;i<points.length;i++){
   const point=points[i]
   const end=!i||i===points.length-1
   const gap=r.gap===i||r.gap+1===i
   add(new T.SphereGeometry(end?thick*2.05:gap?thick*.48:thick,14,8),point,gap?'#c95511':r.color)
   if(!i)continue
   const start=points[i-1],dir=point.clone().sub(start)
   if(!dir.length())continue
   if(i-1===r.gap){
    const m=new T.Line(new T.BufferGeometry().setFromPoints([start,point]),new T.LineDashedMaterial({color:'#c95511',dashSize:1,gapSize:1,transparent:true,opacity:active?1:.2,depthTest:false,depthWrite:false}))
    m.computeLineDistances();m.renderOrder=21;m.userData.id=r.id;wires.add(m)
   }else{
    const tube=add(new T.CylinderGeometry(thick,thick,dir.length(),12),point.clone().lerp(start,.5))
    tube.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),dir.normalize())
   }
  }
 }
}
function initAtlas(){
 for(const m of meshes){
  if(m.userData.p.paint)continue
  if(!parts[m.name])throw Error('缺少部件说明 '+m.name)
  dict[m.name]=m;m.geometry.computeBoundingBox()
 }
 wires=new T.Group();craft.add(wires)
 $('query').oninput=catalog;catalog()
 $('panel').addEventListener('click',e=>{
  const b=e.target.closest('button')
  if(!b)return
  if(b.hasAttribute('data-part'))inspect(b.dataset.part)
  else if(b.hasAttribute('data-wire'))chooseWire(b.dataset.wire)
 })
 for(const b of document.querySelectorAll('[data-tab]'))b.onclick=()=>{
  const t=b.dataset.tab
  if(t==='wiring'){chooseWire('');return}
  if(wireMode||t==='simulate'){view(0)}
  switchTab(t);if(t==='inspect')details()
 }
 $('route').onclick=()=>wireMode?view(0):chooseWire('')
 $('labels').onclick=()=>{labels=!labels;$('labels').classList.toggle('on',labels);draw()}
 $('fit').onclick=()=>{
  const big=document.body.classList.toggle('large')
  $('fit').classList.toggle('on',big)
  $('fit').setAttribute('aria-label',big?'返回图册':'放大查看区域')
  $('fit').title=big?'返回图册':'放大查看区域'
  resize();if(focusOn)aim()
 }
 window.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.body.classList.contains('large'))$('fit').click()})
 window.addEventListener('hashchange',restoreRoute)
}
function restoreRoute(){
 const hash=location.hash.slice(1)
 if(Object.prototype.hasOwnProperty.call(dict,hash)){inspect(hash);return}
 if(hash==='wires'||routes().some(r=>r.id===hash)){chooseWire(hash==='wires'?'':hash);return}
 view(0)
}
let toastTimer
$('share').onclick=async()=>{
 const hash=wireMode?wireId||'wires':selected?.name||''
 const href=location.href.split('#')[0]+(hash?'#'+hash:'')
 const web=/^https?:/.test(location.protocol)
 try{
  if(!web)throw Error('offline')
  await navigator.clipboard.writeText(href)
  $('toast').textContent=hash?'已复制当前部件或线路链接':'已复制整机链接'
 }catch{
  if(web){window.prompt('复制图册链接',href);return}
  $('toast').textContent='离线文件请直接分享 HTML 文件。'
 }
 clearTimeout(toastTimer);$('toast').hidden=false
 toastTimer=setTimeout(()=>$('toast').hidden=true,2600)
}


// Project true 3D anchors each frame. Pin text to a safe margin to keep the airframe clear.
const callouts=[
 ['can','H','FL','ER','FR','servoL'],
 ['can','H','FL','K','FR','ER'],
 ['B0','D1','YL','YR','RB','QL'],
 ['can','H','D1','FL'],
 ['can','B0','FL','FR'],
 ['P0','VL','VR','B0'],
 ['JR','QR','RB','YR'],
 ['ESC','BAT','RX','W1'],
 ['ER','hornR','servoR','TR'],
 ['can','ESC','BAT','RX','servoL','servoR']
]
const short={can:'电机',PROP:'前桨',P0:'前座',servoL:'左舵机',servoR:'右舵机',ER:'右舵面',EL:'左舵面',H:'舱盖',B0:'腹脊',BAT:'电池',RX:'接收机',ESC:'电调',FL:'左翼尖',FR:'右翼尖',K:'折片',D1:'滑靴'}
let prevTags='', compareId=''
function renderLeaders(){
 const W=stage.clientWidth,H=stage.clientHeight,small=W<650,tiny=H<400
 const svg=$('overlay'), layer=$('tags')
 if(!labels){svg.innerHTML='';layer.innerHTML='';prevTags='';return}
 function project(v){const q=v.clone().project(camera);return [(q.x+1)*W/2,(1-q.y)*H/2]}
 let html=''
 const activeRoute=wireMode&&routes(+$('bat').value).find(r=>r.id===wireId)
 let ids=activeRoute?[activeRoute.from,activeRoute.to]:selected?[selected.name,compareId].filter(Boolean):
    (state.open&&index===0?['can','BAT','RX','FL','FR','ER']:callouts[index])
 if(small||tiny)ids=ids.slice(0,4)
 const items=ids.filter(k=>dict[k]?.visible).map((k,i)=>{
   const anchor=activeRoute?craft.localToWorld(v3(...(i===0?activeRoute.pts[0]:activeRoute.pts[activeRoute.pts.length-1]))):pos(k)
   const [x,y]=project(anchor)
   return {k,x,y}
 }).filter(a=>a.x>=0&&a.x<=W&&a.y>0&&a.y<=H)
 const idsKey=items.map(a=>a.k).join('/')+'-'+!!selected+'-'+wireId
 if(prevTags!==idsKey){
  layer.replaceChildren()
  for(const {k} of items){
   const b=document.createElement('button')
   b.className=selected?'active':''
   b.innerHTML='<em>'+k+'</em>'+(selected?parts[k].title:short[k]||parts[k].title)
   b.onclick=()=>{if(document.body.classList.contains('large'))$('fit').click();inspect(k)}
   layer.append(b)
  }
  prevTags=idsKey
 }
 items.forEach((a,j)=>a.button=layer.children[j])
 const topY=Math.max(...Array.from($('top').children,b=>b.offsetHeight+b.offsetTop))+$('top').offsetTop+9
 const bottomY=document.querySelector('.tools').offsetTop-40
 const line=(pts,color,width=1.2,extra='')=>'<polyline points="'+pts.map(v=>v.join(',')).join(' ')+'" fill="none" stroke="'+color+'" stroke-width="'+width+'" '+extra+'/>'
 if(selected){
  if(compareId){
   const a=project(pos(selected.name)),b=project(pos(compareId))
   html+=line([a,b],'#087c83',2.4)
  }
  const bb=selected.geometry.boundingBox
  const corners=Array.from({length:8},(_,i)=>project(selected.localToWorld(new T.Vector3(
    i&1?bb.max.x:bb.min.x,i&4?bb.max.y:bb.min.y,i&2?bb.min.z:bb.max.z))))
  const dimensions=ranges(selected.name).map(([a,b])=>b-a)
  const used=[]
  for(let j=0;j<3;j++){
   const axis=1<<j
   const pairs=corners.flatMap((a,t)=>t&axis?[]:[[a,corners[t+axis]]])
   for(const pair of pairs)html+=line(pair,'#b34e1d',1,'stroke-dasharray="3 3" opacity=".56"')
   const mids=pairs.map(([a,b])=>({x:(a[0]+b[0])/2,y:(a[1]+b[1])/2,len:Math.hypot(a[0]-b[0],a[1]-b[1])})).filter(q=>q.len>55&&q.x>41&&q.x<W-41&&q.y>topY+49&&q.y<bottomY+10)
   mids.sort((a,b)=>Math.hypot(b.x-W/2,b.y-H/2)-Math.hypot(a.x-W/2,a.y-H/2))
   const m=mids.find(q=>!used.some(u=>Math.abs(u.x-q.x)<88&&Math.abs(u.y-q.y)<32))
   if(m){used.push(m);html+='<g transform="translate('+m.x+','+m.y+')"><rect x="-40" y="-11" width="80" height="22" rx="4" fill="#fff5e9" stroke="#f1b58b"/><text fill="#883614" font-size="12" font-weight="bold" text-anchor="middle" y="4">'+'XYZ'[j]+' '+num(dimensions[j])+'</text></g>'}
  }
 }
 const top=[],bottom=[]
 items.sort((a,b)=>a.y-b.y)
 items.forEach((a,j)=>(j<Math.ceil(items.length/2)?top:bottom).push(a))
 for(const [isTop,row] of [[true,top],[false,bottom]]){
  row.sort((a,b)=>a.x-b.x)
  row.forEach(({x,y,k,button},i)=>{
   const w=button.offsetWidth,h=button.offsetHeight
   const fraction=row.length===1?.5:row.length===2?(i?.82:.18):[.14,.5,.86][i]
   const fit=$('fit')
   const clearance=!isTop&&fit.offsetTop<bottomY+h?fit.offsetWidth+14:9
   const left=Math.min(W-w-clearance,Math.max(9,W*fraction-w/2))
   const y0=isTop?topY:bottomY
   button.style.left=left+'px';button.style.top=y0+'px'
   const end=[left+w/2,y0+(isTop?h:0)]
   const col=k===compareId?'#087c83':selected?'#c64c19':activeRoute?.color||'#116d73'
   html+=line([[x,y],[x+(end[0]-x)*.56,end[1]+(isTop?9:-9)],end],col,1.2,'opacity=".8"')
   html+='<circle cx="'+x+'" cy="'+y+'" r="4" fill="'+col+'" stroke="#fff" stroke-width="1.7"/>'
  })
 }
 svg.innerHTML=html
}
refresh()
new GLTFLoader().parseAsync(data.buffer,'').then(init).catch(fallback)
