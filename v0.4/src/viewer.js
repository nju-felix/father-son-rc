import {makePlacement} from './placement.js'
let placement,placeBack=''
import {numberList,resolveStation,representative,jointFor} from './stations.js'
import {Alarm} from './alarm.js'
import {alarmIds} from './alarm-spec.js'
import {byId} from './station-list.js'
import {buildSeat,seatLabels,seatControls,seatAim,seatState} from './seat.js'
import {showPlug} from './plugs.js'
import {makeGuide} from './guided.js'
import {lessons} from './steps.js'
import {initSteps,stepsRoute} from './checklist.js'
import {bonds,families,forPart,rules,primary,applyNote,adhesive,names,tapeArea} from './bonds.js'
import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {parts, groups, routes} from './details.js'
import {methods, fasten} from './fasten.js'
const plan=__PLAN__, s=plan.info, $=id=>document.getElementById(id), rad=Math.PI/180
const data=Uint8Array.from(atob(__GLB__),a=>a.charCodeAt(0))
import {readArt,artControls} from './livery-web.js'
readArt(data)
let painted=true
const art=artControls({
 start(i){
  if(!painted)$('paintToggle').click()
  switchTab('inspect');view(i)
 },frame:frameArea
})
$('paintToggle').onclick=()=>{
 if(art.hash)view(0)
 painted=!painted
 document.body.classList.toggle('plain',!painted)
 $('paintToggle').textContent=painted?'隐藏涂装':'显示涂装'
 $('paintToggle').setAttribute('aria-pressed',painted)
 draw()
}
const canvas=$('model'), stage=$('stage')
let scene, craft, body, renderer, camera, orbit, marker, ring, grid, floor, shadow, picker, selected
const meshes=[], state={mark:false,disk:false,explode:false,xray:false}
let lidAxis, lidAngle=0, motion=0, station='all', spot=-1
let frame=0, index=0, down=null
const views=[
 ['斜俯',[-.93,.92,1.26],[281,28,0],1010,692],
 ['顶视',[.0001,1,0],[263,0,0],1050,740],
 ['腹面',[.0001,-1,0],[263,0,0],1050,740],
 ['侧视',[0,.025,1],[246,25,0],740,420],
 ['正视',[-1,.03,0],[264,8,0],990,440],
 ['前座',[-.3,-1,.57],[20,0,0],252,220],
 ['杆端',[.3,-1,.3],[318,-5,307],135,125],
 ['电装',[0,1,-.49],[154,14,0],415,265],
 ['后缘',[1,.76,1.14],[421,0,215],500,312],['走线',[.003,1,.12],[168,12,0],580,600],
 ['翻盖',[-.48,1.05,-1.19],[136,43,0],370,237]]
views.push(['粘贴',[-1,1,1],[0,0,0],418,320])
let bondNow=null,bondPose='apart',patches,flipped=false
function init(gltf){
 scene=new T.Scene()
 renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,preserveDrawingBuffer:false})
 renderer.setPixelRatio(Math.min(2,devicePixelRatio))
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
 camera=new T.OrthographicCamera(-1,1,1,-1,1,6000)
 orbit=new OrbitControls(camera,canvas);orbit.addEventListener('change',draw)
 orbit.minZoom=.35;orbit.maxZoom=24;orbit.screenSpacePanning=true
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
 lidAxis=body.getObjectByName('LidPivot')
 if(!lidAxis)throw Error('缺少舱盖轴')
 const solids=[]
 // The HTML rebuilds the four embedded alarm assemblies from the same
 // primitives so the battery, loose lead and separated components can move.
 for(const id of alarmIds)body.getObjectByName(id)?.removeFromParent()
 body.traverse(m=>{if(m.isMesh)solids.push(m)})
 for(const m of solids){
  let k=m.name
  if(m.userData.finish){
   m.material=m.material.clone()
   m.material.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy())
   m.material.depthWrite=false
   m.material.polygonOffset=true;m.material.polygonOffsetFactor=-1
   m.material.polygonOffsetUnits=-1
   continue
  }
  // GLB readers see the nominal harness. The web view draws adjustable paths.
  if(k.startsWith('wire_')){m.visible=false;continue}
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
  if(bondNow||alarm.active||guide.active)return
  const r=canvas.getBoundingClientRect()
  picker.setFromCamera({x:2*(e.clientX-r.left)/r.width-1,y:1-2*(e.clientY-r.top)/r.height},camera)
  if (wireMode){
   const h=picker.intersectObjects(wires.children,true)[0]
   if(h){chooseWire(h.object.userData.id);return}
  }
  const hits=picker.intersectObjects(meshes.filter(m=>m.visible&&!m.userData.p.paint),false)
  const hit=hits.find(h=>h.object.material.opacity>.35)||hits[0]
  const foot=seatSample?.visible&&mapShown()&&picker.intersectObjects(seatSample.children,true).find(h=>h.object.isMesh)
  const bb=alarm.group.visible&&picker.intersectObjects(alarm.group.children.filter(m=>m.visible),false)[0]
  if(placement.active){
   const id=bb&&(!hit||bb.distance<hit.distance)?bb.object.name:
    foot&&(!hit||foot.distance<hit.distance)?foot.object.parent.name:hit?.object.name
   if(id)placement.jump(id)
   return
  }
  if(bb&&(!hit||bb.distance<hit.distance))openStation(bb.object.name)
  else if(foot&&(!hit||foot.distance<hit.distance))openStation(foot.object.parent.name)
  else if(hit&&mapShown())openStation(hit.object.name)
  else if(hit)inspect(hit.object.name,false);else if(!wireMode)clearPart()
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
  shadow.visible=!alarm?.active&&!bondNow&&camera.position.y>80&&index!==1&&index!==2
  if(seatSample)seatSample.visible=mapShown()&&!state.explode&&!state.mark
  for(const m of meshes)for(const child of m.children)if(child.userData.finish){
   child.visible=painted
   child.material.opacity=m.material.opacity**1.4
  }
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
 camera.right=adjusted*w/h/2;camera.left=-camera.right;camera.updateProjectionMatrix();if(bondNow)aimBond();if(alarm?.active)alarm.api.aim();placement?.aim();art.aim();draw()
}
function view(n,quiet=false){
 if(placement?.active)placement.hide()
 if(art.hash)art.close()
 placeBack=''
 $('numberHome').textContent=$('alarmBack').textContent='回整机'
 if(!renderer)return
 haltMotion()
 if(alarm?.active){alarm.close();for(const m of meshes)m.material.emissive.setHex(0)}
 if(bondNow){for(const m of meshes)m.material.emissive.setHex(0);bondNow=null;clearPatches();stage.classList.remove('bondScene')}
 index=n;station='all';spot=-1
 solo=false;focusOn=false
 wireMode=n===9
 if(!wireMode){wireId='';$('paths').replaceChildren()}
 if(!quiet){switchTab(wireMode?'wiring':(tabNow==='simulate'?'simulate':'inspect'));select(null)}
  for(let k of Object.keys(state))state[k]=false
 lidAngle=(n===7||n===9)?90:0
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
 if(placement?.active)e=r=0
 const mag=$('magMass').checked?0:-3.6
 const ag=+$('alarmG').value,ax=(alarm?.x??215)+19
 $('alarmMass').textContent=ag+' g · X'+ax
 let total=s.mass+g+mag+ag,x=(s.x*s.mass+165.8*(b-s.bat)+475*g+145*mag+ag*ax)/total,z=(s.z*s.mass+mag*43.15+ag*34)/total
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
 const alarmLink=$('numberIndex').querySelector('.alarmJump')
 const warn=alarm&&b>alarm.limit
 alarmLink.textContent=warn?'91–94　报警器余量不足，先退至 X'+alarm.limit+' ›':'91–94　低压报警器 · 托架与平衡线　›'
 alarmLink.style.color=warn?'#b43a19':''
 if(warn)$('advice').textContent='电池尾部余量不足，当前报警器试位建议先退至 X'+alarm.limit+' 以内，再核实平衡头和线束。'
 if(!renderer)return
 setCover(state.explode?0:lidAngle)
 for(const k in state)$(k).classList.toggle('on',state[k])
 Array.from($('top').children).forEach((btn,i)=>btn.classList.toggle('on',i===index))
 for(const m of meshes){
   const p=m.userData.p, group=p.group
   const [dx,dy,dz]=state.explode?p.move:[0,0,0]
   m.position.copy(m.userData.base).add(new T.Vector3(dx+(m.name==='BAT'?b-s.bat:0),dz,-dy).multiplyScalar(.001))
   m.rotation.z=0
   m.scale.y=1
   if(index===10)placeLatch(m)
   if(group.startsWith('elev')){
     const a=(e+(group==='elevR'?r:-r))*rad
     m.rotation.z=a
     m.position.x+=.464*(1-Math.cos(a))+.0025*Math.sin(a)
     m.position.y+=.0025*(1-Math.cos(a))-.464*Math.sin(a)
   }
   m.visible=!(group==='link'&&(e||r||state.explode))
   let fade=state.xray&&(['wing','fins','bay','keel','hatch','elevL','elevR'].includes(group)||m.name==='VL'||m.name==='VR'||m.name==='QL'||m.name==='QR')
   if (wireMode&&['bay','fins','hatch','latch'].includes(group))fade=true
   if (index===10 && station.startsWith('M') && ['bay','gear','battery','hatch'].includes(group) && !p.paint && parts[m.name].group!==7)fade=true
   if (selected && m!==selected && !p.paint)fade=true
   if (index===10 && station.startsWith('M')){
    if(m.name.startsWith('padM'))fade=false
    if(['SL','PL','C'].includes(m.name))m.visible=false
   }
   if (selected===m) {fade=false;m.visible=true}
   if (selected&&solo&&selected!==m)m.visible=false
   if ((selected||fade)&&p.paint)m.visible=false
   const mat=m.material
   mat.transparent=fade;mat.opacity=fade?(selected?.15:.23):1;mat.depthWrite=!fade;m.castShadow=!fade&&!p.paint
   for(const edge of m.children)if(edge.isLineSegments)edge.material.opacity=fade?.16:.32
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
 if(bondNow)poseParts()
 alarm?.pose(meshes,!bondNow&&(wireMode?!wireId:true),state.explode,selected)
 if(placement?.active&&placement.cabin){
  for(const m of meshes)if(m.userData.p.group==='hatch'||m.name==='C')m.visible=false
 }
 draw()
}
$('reset').onclick=()=>{
 if(guide.active||guide.detail)guide.exit()
 if(!painted)$('paintToggle').click()
 savedMap=null
 if(numberList.filter)numberList.filter()
 $('magMass').checked=true;$('alarmG').value=0;if(alarm){alarm.shifted=true;alarm.h=33}resetStacks();$('bat').value=s.bat
 for(const k of ['tail','pitch','elev','roll'])$(k).value=0
 switchTab('inspect');$('query').value='';catalog();labels=true;$('labels').classList.add('on');view(0);refresh()
}
$('flat').onclick=()=>{$('elev').value=0;$('roll').value=0;refresh()}
for(let i=0;i<9;i++){
 const el=document.createElement('button');el.textContent=views[i][0];el.onclick=()=>view(i);$('top').append(el)
}
for(const k of Object.keys(state))$(k).onclick=()=>{
 if(wireMode||focusOn||index===10)view(0)
 solo=false;focusOn=false
 state[k]=!state[k]
 if(k==='explode'&&state.explode){haltMotion();lidAngle=0;state.disk=false;$('pitch').value=0}
 if(k==='disk'&&state.disk)state.explode=false
 select(null);resize();refresh();details()
}
for(const k of ['bat','tail','pitch','elev','roll'])$(k).oninput=()=>{
 if(k==='pitch'){state.disk=true;state.explode=false;resize()}
 if(k==='bat'||k==='tail'){state.mark=true;if(k==='bat'){haltMotion();state.explode=false;lidAngle=90}}
 refresh();if(selected)details()
}
$('magMass').onchange=refresh
$('alarmG').oninput=refresh
$('download').title='导出含翻盖动画的 GLB，默认合盖，不保存试摆值'
$('download').onclick=()=>{
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([data],{type:'model/gltf-binary'}));a.download='DD01-v04.glb';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
$('list').onclick=()=>{
 const rows=plan.ledger.map(r=>r.id==='BAT'?{...r,x:+$('bat').value}:r)
 if(+$('alarmG').value)rows.push({name:'报警器套件',g:+$('alarmG').value,x:alarm.x+19,z:34,source:'试算增重'})
 if(!$('magMass').checked)for(let i=rows.length-1;i>=0;i--)if(/^M[FR]b?$/.test(rows[i].id))rows.splice(i,1)
 rows.push({name:'后缘额外增重',g:+$('tail').value,x:475,z:0,source:'当前模拟'})
 document.querySelector('#book tbody').innerHTML=rows.map(r=>'<tr><td>'+r.name+'</td><td>'+r.g.toFixed(2)+'</td><td>'+r.x.toFixed(1)+'</td><td>'+r.z.toFixed(1)+'</td><td>'+r.source+'</td></tr>').join('')
 $('book').showModal()
}
$('close').onclick=()=>$('book').close()
function fallback(e){
 if(!guide.route(location.hash.slice(1)))stepsRoute(location.hash.slice(1))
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
let savedMap=null,seatSample,alarm
function mapShown(){
 return !selected&&!bondNow&&tabNow==='inspect'&&index<=4
}
function enableNumbers(){
 if(!mapShown()){switchTab('inspect');view(0)}
 labels=true;$('labels').classList.add('on')
}
function openStation(id,joint,pose){
 const item=resolveStation(id)
 if(!item)return
 if(mapShown())savedMap={index,camera:camera.position.clone(),target:orbit.target.clone(),zoom:camera.zoom,
  state:{...state},angle:lidAngle,group:$('numberGroup').value,query:$('numberSearch').value,start:numberList.start}
 if(document.body.classList.contains('large'))$('fit').click()
 numberList.focusRow(item)
 if(item.alarm){openAlarm(['bay','tray','wall','lead'][alarmIds.indexOf(item.id)]);return}
 showBond(jointFor(item,joint).id,pose||"apart",false,item)
}
function openAlarm(...args){
 if(document.body.classList.contains('large'))$('fit').click()
 view(11,true);switchTab('alarmPanel')
 alarm.open(...args)
}
function homeStation(){
 if(placeBack){const key=placeBack;savedMap=null;placement.open(key);return}
 if(document.body.classList.contains('large'))$('fit').click()
 const old=savedMap
 switchTab('inspect')
 view(old?.index||0)
 if(old){
  orbit.target.copy(old.target);camera.position.copy(old.camera);camera.zoom=old.zoom
  Object.assign(state,old.state);lidAngle=old.angle
  $('numberGroup').value=old.group;$('numberSearch').value=old.query
  numberList.update(old.start,false)
  orbit.update();resize()
 }
 savedMap=null
 enableNumbers()
 refresh();details()
 $('numberIndex').hidden=false
 numberList.align()
 $('panel').scrollTop=0
}
function switchTab(t){
 if(t!=='inspect'&&art.hash)art.close()
 tabNow=t
 for(const b of document.querySelectorAll('[data-tab]')){
  b.classList.toggle('on',b.dataset.tab===t);b.setAttribute('aria-pressed',b.dataset.tab===t)
  $(b.dataset.tab).hidden=b.dataset.tab!==t
 }
 $('panel').scrollTop=0
}
function catalog(){
 const query=$('query').value.trim().toLowerCase()
 const entries=Object.values(parts).filter(p=>[p.title,p.material,p.id,groups[p.group],fasten[p.id].name,plan.parts[p.id].name].some(a=>a.toLowerCase().includes(query)))
 $('count').textContent=entries.length+' 件'
 $('catalog').innerHTML=entries.length?groups.map((title,i)=>{
  const group=entries.filter(p=>p.group===i)
  if(!group.length)return ''
  return '<details '+(query||i===0?'open':'')+'><summary>'+title+'<small>'+group.length+' 件</small></summary>'+
  group.map(p=>'<button data-part="'+p.id+'"><span class="code">'+p.id+'</span>'+p.title+'<small>'+p.material.split(' · ')[0]+'</small></button>').join('')+'</details>'
 }).join(''):'<p class="helper">没有匹配的零件，试试「接收机」或「翼尖」。</p>'
}
function bondLinks(k){
 const list=forPart(k)
 return '<div class="jointLinks"><b>粘贴与装配特写</b>'+bondButtons(list)+'</div>'
}
function details(){
 $('numberIndex').hidden=!mapShown()
 const el=$('detail')
 for(const b of $('catalog').querySelectorAll('[data-part]'))b.classList.toggle('active',b.dataset.part===selected?.name)
 if(!selected){
  el.innerHTML='<div class="title"><h2>纸燕 840　<span>v0.4</span></h2><span>设计尺寸 · mm</span></div>'+
  '<div class="three"><div>主翼翼展<strong>840</strong></div><div>含舵面翼长<strong>525</strong></div><div>翼尖后伸<strong>20</strong></div></div>'+
  '<div class="plugJumps"><button data-scene="plug-extension">舵机线怎么接？</button><button data-scene="plug-rx">认接收机插针</button><button data-scene="plug-link">接拉杆</button></div>'+
  '<div class="assemblyLinks"><button data-scene="power">电调与 XT60</button><button data-scene="control-2">接收机朝向</button><button data-scene="hatch-MF-0">调托台高度</button></div>'+
  '<div class="links"><button class="jump bondJump" data-bond="T0">按胶选接头</button><button class="jump" data-jump="hatch">侧翻电池舱</button><button data-jump="mounts">怎么固定</button><button data-wire="">进出线</button></div>'+
  '<p class="helper">点选零件查看固定方式、尺寸和量距。机头窄端为 X0，朝后为正。从机尾看，Y 向右，Z 从翼板中面向上。</p>'
  return
 }
 const k=selected.name, p=parts[k], bounds=ranges(k), c=center(k)
 const dims=bounds.map(([a,b])=>b-a)
 const w=plan.ledger.find(r=>r.id===(k==='PROP'?'prop':k))
 const connections=routes().filter(r=>[r.from,r.to,r.wall,r.via].includes(k)||k==='can'&&r.id==='phase')
 el.innerHTML='<div class="title"><h2><span>'+k+'</span>'+p.title+'</h2><button id="backTo">整机</button></div>'+
  '<div class="size">'+(p.size||bits(dims)).replace(' 占位','')+' <span class="unit">mm · '+p.material+(p.size?.endsWith('占位')&&!p.material.includes('占位')?' · 占位':'')+'</span></div>'+
  '<div class="numQuick"><button data-station-id="'+k+'">'+byId[k].num+' 安装分解与用胶 ›</button></div>'+
  '<div class="pair"><button id="focus" class="'+(focusOn?'on':'')+'">'+(focusOn?'全局位置':'局部放大')+'</button><button id="only" class="'+(solo?'on':'')+'">'+(solo?'显示周边':'单独看')+'</button><button id="find">目录</button></div>'+
  '<div class="coords">'+bounds.map(([a,b],i)=>'<div><b>'+['X 向后','Y 向右','Z 向上'][i]+'</b><span>'+num(a)+' 至 '+num(b)+'</span><small>中心 '+num(c[i])+'</small></div>').join('')+'</div>'+
  '<div class="unit">合盖外框 · mm　机头 X0 / 中线 Y0 / 翼中面 Z0</div>'+
  (k==='H'||p.group===7?'<div class="refs"><button class="jump" data-jump="hatch" data-target="'+k+'">模拟开合</button></div>':'')+
  '<p class="helper">'+p.note+'</p>'+
  (w?'<p class="unit">'+w.source+'　'+num(w.g)+' g　质心 X'+num(k==='BAT'?c[0]:w.x)+'</p>':'')+
  bondLinks(k)+renderFix(fasten[k])+
  '<label class="measure">量距至<select id="other"><option value="">选择另一个零件</option>'+
  [...new Set([...p.refs,...Object.keys(parts)])].filter(r=>r!==k).map(r=>'<option value="'+r+'">'+r+' · '+parts[r].title+'</option>').join('')+
  '</select></label><div id="distance" class="unit" aria-live="polite"></div>'+
  '<div class="refs">'+p.refs.map(r=>'<button data-part="'+r+'">'+parts[r].title+'</button>').join('')+'</div>'+
  (/^(servo|arm|link|horn)[LR]$/.test(k)?'<div class="plugJumps"><button data-scene="plug-extension">接延长线</button><button data-scene="plug-rx'+(k.endsWith('R')?1:2)+'">插接收机</button><button data-scene="plug-link">接钢丝</button></div>':'')+
  (/^(pin|RX|ESC)/.test(k)?'<div class="plugJumps"><button data-scene="plug-rx'+(k==='ESC'?3:/^pin[0-2]$/.test(k)?1+Number(k[3]):1)+'">看三针插法和极性</button></div>':'')+
  (k==='RX'?'<div class="refs"><button data-scene="control-2">看前向插口</button></div>':'')+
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
   solo=false;focusOn=false;haltMotion();state.explode=false;lidAngle=0;state.disk=false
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
  const mode=range[2]<-1?2:parts[k].group===7||k==='H'?7:0
  view(mode,true)
  if(['linkL','linkR'].includes(k)){$('elev').value=0;$('roll').value=0}
  if(['gear','battery','tray','straps'].includes(plan.parts[k].group))lidAngle=90
  if(mode===7){
   lidAngle=0
   const eye=k.startsWith('H')?[.48,.72,1]:[.54,.45,-1]
   camera.position.copy(new T.Vector3(...eye).normalize().multiplyScalar(1800).add(orbit.target))
   orbit.update()
  }
  if(mode===2){
   camera.position.set(-390,-1480,730).add(orbit.target);orbit.update()
  }
 }
 haltMotion()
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
 if(id==='power'){frameArea([79,0,26],[-.06,1,.56],74);return}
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
 $('bayFit').hidden=wireId!=='power'
 if(wireId==='power'){
  const b=+$('bat').value
  $('wireBat').value=b
  $('wireX').textContent='X'+b+' mm'
  $('wireGap').textContent='电调至电池外壳 '+(b-119)+' mm  ·  托板前间隔 4 mm'
 }
 const warning='<b>开孔前</b>　先用废板试穿实物插头，计入护套和弯曲空间，核对边距与受力接头。圆滑护边，不能用裸切口磨线。若空间不足先改路径。'
 $('portHelp').innerHTML=active?'':'<div class="note">电池主线和电调控制线留在舱内。两条舵机线各穿一侧壁，电机线另走前座。橙圈只是过板中心建议，F1 图纸和模型均保留原板，孔形、孔径待实测。</div><p class="helper">'+warning+'</p>'
 $('paths').innerHTML=(active?[active]:lines).map(r=>{
  const span=r.pts.slice(1).reduce((n,p,i)=>n+v3(...p).distanceTo(v3(...r.pts[i])),0)
  let lengthNote=''
  if(r.joinAt){
   const mid=r.pts.findIndex(p=>p.every((v,k)=>v===r.ties[1][k]))
   const front=[...r.pts.slice(0,mid+1),r.joinAt]
   const rx=front.slice(1).reduce((n,p,i)=>n+v3(...p).distanceTo(v3(...front[i])),0)
   lengthNote='<div class="note"><b>用细绳比一比 · 约 '+Math.round(span)+' mm</b><br>舵机 → '+Math.round(span-rx)+' mm → 可选接头 → '+Math.round(rx)+' mm → 接收机。<br>另留插拔和缓弯。原线够长就直插，图中黑壳和防脱带仅供延长时试摆。</div>'
  }
  const caption='<div class="step" style="--c:'+r.color+'"><strong>'+r.ends+'</strong><small>'+r.note+'</small></div>'
  if(!active)return caption
  const marks=pointList(r)
  const zoom=marks.length?'<div class="refs" id="spots"><button data-spot="-1" class="on">全线</button>'+
     marks.map((q,j)=>'<button data-spot="'+j+'">'+q.label+'</button>').join('')+'</div><div id="spotRead">'+(r.port?r.wall+' 候选点　'+pointText(r.port)+' mm':'点固定编号查看位置')+'</div>':''
  const ch=({leadR:1,leadL:2,control:3})[r.id]
  const jump=ch?'<button data-scene="plug-rx'+ch+'">插 CH'+ch+' ›</button>':'<button data-scene="plug-spare">XT60 和并联线 ›</button>'
  return zoom+'<div class="plugJumps">'+(r.joinAt?'<button data-scene="plug-extension">演示延长线对插 ›</button>':'')+jump+'</div>'+lengthNote+caption+'<div class="fixblock"><h3>线束固定</h3>'+r.fix+'</div>'+
  (r.port?'<p class="helper">'+warning+' 线束标记不代表开孔尺寸。</p>':'')+
  links([r.from,...(r.via?[r.via]:[]),r.to,...(r.wall?[r.wall]:[])])+
  '<h3>折线路径约 '+Math.round(span)+' mm</h3><p class="unit">含虚线过板或插头内段。另留弯折、护套和插拔余量，不作裁线长度。固线点以线束中心标记。</p>'+
  '<table><thead><tr><th>参考点</th><th>X</th><th>Y</th><th>Z</th></tr></thead><tbody class="points">'+r.pts.map((p,j)=>{
    const n=r.ties.findIndex(t=>t.every((v,l)=>Math.abs(v-p[l])<.001))
    return '<tr><td>'+(j===0?'起点':j===r.pts.length-1?'终点':n>=0?'固定 '+(n+1):j===r.gap||j===r.gap+1?'待核':j+1)+'</td>'+p.map(x=>'<td>'+num(x)+'</td>').join('')+'</tr>'
  }).join('')+'</tbody></table>'
 }).join('')+'<div class="note">线径放大示意。颜色只区分用途，实际极性、线序、通道以设备标识为准。XT60 和接收机插头仅作占位。天线待核，平衡头另见 94 号试摆。固定带避开翻盖、绑带、舵臂和通风口。</div>'
}
function syncWires(b){
 wires.visible=(alarm?.active&&!alarm.local)||wireMode||((index===7||index===10||index===0)&&!selected&&!state.explode)
 const key=(wireMode?'overlay':'solid')+wireId+'-'+b
 if(!wires.visible||lastWire===key)return
 lastWire=key
 for(const m of wires.children){m.geometry.dispose();m.material.dispose()}
 wires.clear()
 for(const r of routes(b)){
  const active=!wireId||r.id===wireId
  function add(geom,loc,color=r.color){
   const mat=new T.MeshBasicMaterial({color,transparent:true,opacity:active?1:.25,depthWrite:!wireMode,depthTest:!wireMode})
   const m=new T.Mesh(geom,mat);m.position.copy(loc);m.renderOrder=active?20:18
   m.userData.id=r.id;wires.add(m);return m
  }
  // Illustrate the tape bridging each cable, with both ends on the foam.
  // These overlays have no manufacturing dimensions or mass.
  if(r.joinAt&&wireId===r.id){
   // Optional connector and retention strap, centred between tie points 2 and 3.
   const [x,y,z]=r.joinAt,s=Math.sign(y)
   const axis=v3(13,52*s,0).normalize()
   for(const [offset,length,width,height,tint] of [[-6,12,9,4,'#263746'],[6,12,9,4,'#40586a'],[0,4,9.4,4.4,'#008e89']]){
    const casing=add(new T.BoxGeometry(width,height,length),v3(x,y,z+.2).addScaledVector(axis,offset),tint)
    casing.quaternion.setFromUnitVectors(new T.Vector3(0,0,1),axis)
    casing.renderOrder=offset?23:24
   }
  }
  if(r.cross&&wireId===r.id){
   for(const [x,y,z] of r.ties){
    const w=x>326?5.8:9
    const section=new T.Shape()
    section.moveTo(-w,0)
    for(const [u,v] of [[-4,0],[-2,3.7],[2,3.7],[4,0],[w,0],[w,.22],[4.12,.22],[2.12,3.92],[-2.12,3.92],[-4.12,.22],[-w,.22]])section.lineTo(u,v)
    const strap=add(new T.ExtrudeGeometry(section,{depth:5,bevelEnabled:false}),v3(x,y+2.5,z-2),'#008e89')
    strap.material.opacity=.68;strap.material.depthTest=true;strap.renderOrder=22
   }
  }
  const points=r.pts.map(a=>v3(...a))
  const thick=wireId||!wireMode?r.radius:2.35
  for(let i=0;i<points.length;i++){
   const point=points[i]
   const end=!i||i===points.length-1
   const gap=r.gap===i||r.gap+1===i
   if(wireMode||(!end&&!gap&&r.inside!==i&&r.inside!==i-1))add(new T.SphereGeometry(end?thick*2.05:gap?thick*.48:thick,14,8),point,gap?'#c95511':r.color)
   if(!i)continue
   const start=points[i-1],dir=point.clone().sub(start)
   if(!dir.length())continue
   if(i-1===r.inside)continue
   if(i-1===r.gap){
    if(!wireMode)continue
    const m=new T.Line(new T.BufferGeometry().setFromPoints([start,point]),new T.LineDashedMaterial({color:'#c95511',dashSize:1,gapSize:1,transparent:true,opacity:active?1:.2,depthTest:false,depthWrite:false}))
    m.computeLineDistances();m.renderOrder=21;m.userData.id=r.id;wires.add(m)
   }else{
    const tube=add(new T.CylinderGeometry(thick,thick,dir.length(),12),point.clone().lerp(start,.5))
    const axis=dir.clone().normalize()
    tube.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),axis)
    if(r.cross&&wireId===r.id){
     const crossing=v3(...r.cross)
     if(start.equals(crossing)||point.equals(crossing)){
      const offset=start.equals(crossing)?5:-5
      const sleeve=add(new T.CylinderGeometry(2.15,2.15,10,16),crossing.addScaledVector(axis,offset),'#79cbd4')
      sleeve.quaternion.copy(tube.quaternion);sleeve.material.opacity=.66;sleeve.renderOrder=21
     }
    }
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
 initBonds()
 alarm=new Alarm(craft,{home:homeStation,refresh:angle=>{lidAngle=angle;refresh()},aim:()=>{alarm.aim(camera,orbit);draw()}})
 $('alarmFit').onclick=()=>$('fit').click()
 // Keep the educational mock-ups separate from the mass model and the GLB.
 seatSample=new T.Group();craft.add(seatSample)
 for(const side of ['L','R']){
  const sample=new T.Group();sample.name='seat'+side
  buildSeat(sample,{id:'servo'+side},false,true)
  seatSample.add(sample)
 }
 $('overlay').addEventListener('click',e=>{
  const id=e.target.closest('[data-install]')?.dataset.install
  if(id&&!guide.active)openStation(id)
 })
 placement=makePlacement({
  vector:v3,
  home(){savedMap=null;homeStation()},
  base(under){switchTab('inspect');view(under?2:1,true)},
  detail(id,key){
   placement.hide();openStation(id)
   placeBack=key
   $('numberHome').textContent=$('alarmBack').textContent='回定位'
  },
  rows(make){
   const boxes=Object.fromEntries(Object.keys(dict).map(id=>[id,ranges(id)]))
   alarm.build()
   for(const id of alarmIds){
    const box=new T.Box3()
    for(const m of alarm.group.children)if(m.name===id){
     m.geometry.computeBoundingBox();box.union(m.geometry.boundingBox)
    }
    const {min:a,max:b}=box
    boxes[id]=[[a.x,b.x],[-b.z,-a.z],[a.y,b.y]]
   }
   return make(boxes,+$('bat').value,alarm.x)
  },
  refresh,
  aim([x,y,z,w,h],under,tilt){
   const d=under?-1:1
   const eye=tilt?new T.Vector3(-.57,d,.57):new T.Vector3(.0001*d,d,0)
   orbit.target.copy(v3(x,y,z))
   camera.position.copy(orbit.target).add(eye.normalize().multiplyScalar(1800))
   const room=Math.max(.42,1-175/stage.clientHeight)
   camera.zoom=T.MathUtils.clamp(Math.min(camera.right*1.94/w,camera.top*2*room/h)*(tilt?.88:1),.35,24)
   camera.updateProjectionMatrix();orbit.update();draw()
  }
 })
 numberList.init(openStation,homeStation,enableNumbers,draw)
 initAssembly()
 $('panel').addEventListener('click',e=>{
  const b=e.target.closest('button')
  if(!b)return
  if(b.dataset.stationId)return
  if(b.dataset.scene)restoreRoute(b.dataset.scene)
  else if(b.dataset.bond)showBond(b.dataset.bond)
  else if(b.dataset.jump==='hatch'){
   const k=b.dataset.target||''
   const target=parts[k]?.group===7?(k[0]==='H'?'H':'M')+k[1]:'all'
   hatchView(target)
  }else if(b.dataset.jump==='mounts')openMethods()
  else if(b.hasAttribute('data-spot'))zoomSpot(+b.dataset.spot)
  else if(b.hasAttribute('data-part'))inspect(b.dataset.part)
  else if(b.hasAttribute('data-wire'))chooseWire(b.dataset.wire)
 })
 for(const b of document.querySelectorAll('[data-tab]'))b.onclick=()=>{
  const t=b.dataset.tab
  if(t==='bonding'){showBond($('bondSelect').value);return}
  if(bondNow||alarm.active)view(0,true)
  if(t==='wiring'){chooseWire('');return}
  if(t==='hatch'){hatchView();return}
  if(t==='mounts'){openMethods();return}
  if(index===10)view(0)
  if(wireMode||t==='simulate'){view(0)}
  switchTab(t);if(t==='inspect')details()
 }
 $('wireBat').oninput=()=>{
  $('bat').value=$('wireBat').value
  const which=spot
  refresh();wireDetails()
  if(which>=0)zoomSpot(which)
 }
 $('route').onclick=()=>wireMode?view(0):chooseWire('')
 $('labels').onclick=()=>{
  if(art.hash){art.close();labels=false}
  labels=!labels;$('labels').classList.toggle('on',labels);draw()
 }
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
function restoreRoute(override,inGuide=false){
 const hash=typeof override==='string'?override:location.hash.slice(1)
 if(!inGuide&&(!guide.detail||typeof override!=='string'||hash.startsWith('build'))&&guide.route(hash))return
 if(hash.startsWith('steps'))view(0)
 if($('plugs').open&&!hash.startsWith('plug-'))$('plugs').close()
 if(stepsRoute(hash))return
 const [mode,stationNo,joint,poseKey,step]=hash.split('-')
 if(mode==='livery'){art.show(stationNo);return}
 if(mode==='place'){placement.open(stationNo);return}
 if(['balance','throws','clearance'].includes(mode)){
  switchTab('simulate')
  view(mode==='clearance'?3:mode==='throws'?8:1)
  if(mode!=='throws')state[mode==='clearance'?'disk':'mark']=true
  refresh()
  if(!guide.active&&mode!=='balance'){
   const row=$(mode==='throws'?'elev':'pitch')
   $('panel').scrollTop=row.getBoundingClientRect().top-$('panel').getBoundingClientRect().top-96
  }
  return
 }
 if(mode==='alarm'){openAlarm(...hash.split('-').slice(1));return}
 if(mode==='part'&&resolveStation(stationNo)){
  openStation(stationNo,joint,poseKey)
  if(bondNow?.seat){
   const tab=[...$('seatControls').querySelectorAll('[data-seat-step]')].find(t=>t.dataset.seatStep===(step||joint))
   if(tab){tab.click();if(poseKey)setPose(poseKey)}
   const cut=[...$('seatControls').querySelectorAll('[data-cut]')].find(t=>t.dataset.cut===(step||joint))
   if(cut){cut.click();if(poseKey)setPose(poseKey)}
  }
  return
 }
 if(mode==='map'){
  savedMap=null;homeStation()
  numberList.filter(stationNo==='wood'?'wood':'all')
  if(/^\d+$/.test(joint))numberList.update(4*Math.max(0,+joint-1))
  return
 }
 if(/^plug-(extension|rx[123]?|spare|link)$/.test(hash)){
  haltMotion();showPlug(hash.slice(5),restoreRoute);return
 }
 if(Object.prototype.hasOwnProperty.call(dict,hash)){inspect(hash);return}
 const door=/^hatch(?:-(all|HF|HR|MF|MR))?(?:-(\d{1,2}))?$/.exec(hash)
 if(door){hatchView(door[1]||'all',door[2]===undefined?68:+door[2]);return}
 const [,id,pose]=hash.split('-')
 if(hash==='bond'||hash.startsWith('bond-')){showBond(id,pose);return}
 if(hash==='mounts'){openMethods();return}
 if(hash==='wires'){chooseWire('');return}
 const [wire,point]=hash.split('-')
 if(routes().some(r=>r.id===wire)){
  chooseWire(wire)
  if(/^\d+$/.test(point))zoomSpot(+point)
  return
 }
 view(0)
}
let toastTimer
$('share').onclick=async()=>{
 const hash=art.hash?art.hash:placement?.active?placement.hash:guide.active?guide.hash:alarm.active?alarm.hash:bondNow?'part-'+numberList.focus.num+'-'+bondNow.id+'-'+bondPose+(bondNow.seat?'-'+(seatState.cut||seatState.stage):''):mapShown()&&['all','wood'].includes($('numberGroup').value)&&!$('numberSearch').value?'map-'+$('numberGroup').value+'-'+(1+numberList.start/4):tabNow==='hatch'?'hatch-'+station+'-'+Math.round(lidAngle):tabNow==='mounts'?'mounts':wireMode?wireId?wireId+(spot>=0?'-'+spot:''):'wires':selected?.name||''
 const href=location.href.split('#')[0]+(hash?'#'+hash:'')
 const web=/^https?:/.test(location.protocol)
 try{
  if(!web)throw Error('offline')
  await navigator.clipboard.writeText(href)
  $('toast').textContent=hash?'已复制当前视图链接':'已复制整机链接'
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
 ['ESC','XT60','BAT','RX'],
 ['ER','hornR','servoR','TR'],
 ['can','ESC','BAT','RX','servoL','servoR'],
 ['HFp','HRp','BF','BR']
]
const short={XT60:'插头',HFp:'前合页',HRp:'后合页',BF:'前托台',BR:'后托台',HF:'上叶',HR:'上叶',HFb:'下叶',HRb:'下叶',MF:'盖磁铁',MR:'盖磁铁',MFb:'台磁铁',MRb:'台磁铁',can:'电机',PROP:'前桨',P0:'前座',servoL:'左舵机',servoR:'右舵机',ER:'右舵面',EL:'左舵面',H:'舱盖',B0:'腹脊',BAT:'电池',RX:'接收机',ESC:'电调',FL:'左翼尖',FR:'右翼尖',K:'折片',D1:'滑靴'}
let prevTags='', compareId=''
function renderLeaders(){
 const map=mapShown()
 $('numberIndex').hidden=!map
 const W=stage.clientWidth,H=stage.clientHeight,small=W<650,tiny=H<400
 const svg=$('overlay'), layer=$('tags')
 if(placement?.active){layer.replaceChildren();prevTags='';svg.innerHTML=placement.render(project,W,H);return}
 if((art.hash||!labels)&&!bondNow&&!alarm.active){svg.innerHTML='';layer.innerHTML='';prevTags='';return}
 function project(v){const q=v.clone().project(camera);return [(q.x+1)*W/2,(1-q.y)*H/2]}
 if(alarm.active){layer.replaceChildren();prevTags='';svg.innerHTML=alarm.labels(project,W,H);return}
 if(bondNow){layer.replaceChildren();prevTags='';svg.innerHTML=bondLabels(project,W,H);return}
 let html=''
 const activeRoute=wireMode&&routes(+$('bat').value).find(r=>r.id===wireId)
 let ids=activeRoute?[activeRoute.from,activeRoute.to,...(activeRoute.via?[activeRoute.via]:[])]:selected?[selected.name,compareId].filter(Boolean):
    (tabNow==='hatch'&&station!=='all'?station[0]==='H'?[station,station+'b']:[station,station+'b','B'+station[1]]:lidAngle>25&&index===0?['can','BAT','RX','FL','FR','ER']:callouts[index])
 if(map)ids=numberList.page.map(p=>p.id)
 if(guide.active&&tabNow==='simulate')ids=[]
 if(wireMode&&spot>=0)ids=[]
 if(small||tiny)ids=ids.slice(0,4)
 const items=ids.filter(k=>byId[k]?.alarm||dict[byId[k]?.anchor||k]?.visible||(map&&k.startsWith('link'))).map((k,i)=>{
   const anchor=byId[k]?.alarm?alarm.anchor(k):activeRoute&&i<2?craft.localToWorld(v3(...(i===0?activeRoute.pts[0]:activeRoute.pts[activeRoute.pts.length-1]))):pos(byId[k]?.anchor||k)
   if(seatSample?.visible&&k.startsWith('seat'))anchor.x-=16
   const [x,y]=project(anchor)
   return {k,x,y}
 }).filter(a=>a.x>=0&&a.x<=W&&a.y>0&&a.y<=H)
 const idsKey=(map?'map:':'')+items.map(a=>a.k).join('/')+'-'+!!selected+'-'+wireId
 if(prevTags!==idsKey){
  layer.replaceChildren()
  for(const {k} of items){
   const b=document.createElement('button')
   const station=byId[k]
   b.className=selected?'active':map?'pinNumber'+(station.wood?' wood':''):''
   b.innerHTML='<em>'+k+'</em>'+(selected?parts[k].title:short[k]||station.title)
   if(!selected&&station){
    b.innerHTML='<em>'+station.num+'</em><span>'+station.short+'</span>'
    b.dataset.number=station.num
    b.title=station.title+' · 安装与用胶'
    b.onclick=()=>openStation(k)
   }else b.onclick=()=>{if(document.body.classList.contains('large'))$('fit').click();inspect(k)}
   layer.append(b)
  }
  prevTags=idsKey
 }
 items.forEach((a,j)=>a.button=layer.children[j])
 const topY=Math.max(...Array.from($('top').children,b=>b.offsetHeight+b.offsetTop))+$('top').offsetTop+9
 const bottomY=guide.active?H-44:document.querySelector('.tools').offsetTop-40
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
 if(tabNow==='hatch'&&station==='all'&&items.length===4){
  const groupY=c=>items.filter(i=>i.k[0]===c).reduce((n,i)=>n+i.y,0)
  const upper=groupY('H')<groupY('B')?'H':'B'
  items.sort((a,b)=>Number(b.k[0]===upper)-Number(a.k[0]===upper))
 }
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
   const col=map&&byId[k].wood?'#9a5a16':k===compareId?'#087c83':selected?'#c64c19':activeRoute?.color||'#116d73'
   html+=line([[x,y],[x+(end[0]-x)*.56,end[1]+(isTop?9:-9)],end],col,1.2,'opacity=".8"')
   html+='<circle cx="'+x+'" cy="'+y+'" r="4" fill="'+col+'" stroke="#fff" stroke-width="1.7"/>'
  })
 }
 if(index===10&&station.startsWith('M')){
  const h=+$('stack'+station[1]).value
  const caption='台面 Z'+num(45.5-h)+(station==='MF'?' · 距 PR '+num(7-h):' · BR 后台')
  const width=154
  html+='<g transform="translate(10,'+(bottomY-30)+')"><rect width="'+width+'" height="24" rx="5" fill="#0e4052"/><text x="77" y="16" text-anchor="middle" font-size="12" fill="white">'+caption+'</text></g>'
 }
 if(wireMode)html+=wireMarkers(project,W,H)
 svg.innerHTML=html
}
function renderFix(method){
 return '<div class="fixblock"><h3>固定 · '+method.name+'</h3>'+method.how+'<span class="checkit">检查　'+method.check+'</span></div>'
}
function links(ids){
 return '<div class="refs">'+ids.map(k=>'<button data-part="'+k+'">'+k+' '+parts[k].title+'</button>').join('')+'</div>'
}
function openMethods(){
 view(0,true)
 switchTab('mounts')
}
function haltMotion(){
 cancelAnimationFrame(motion)
 motion=0
 $('cycle').textContent='演示开合'
}
function frameMagnets(dir){
 const upper=pos(station), lower=pos(station+'b')
 const radius=21+upper.distanceTo(lower)*.54
 const c=upper.lerp(lower,.5);c.y-=6
 frameArea([c.x,-c.z,c.y],dir,radius)
}
function setCover(degrees){
 const prior=lidAngle
 lidAngle=T.MathUtils.clamp(degrees,0,90)
 lidAxis.rotation.x=lidAngle*rad
 if(station.startsWith('M')&&tabNow==='hatch'&&prior!==lidAngle){
  frameMagnets(camera.position.clone().sub(orbit.target).toArray())
 }
 const angle=Math.round(lidAngle)
 $('lid').value=angle
 $('angleNow').textContent=angle+'°'
 $('open').textContent=angle>0?'合舱':'开舱'
 $('open').classList.toggle('on',angle>0)
 for(const el of document.querySelectorAll('[data-angle]'))el.classList.toggle('on',+el.dataset.angle===angle)
 draw()
}
function animateCover(frames){
 haltMotion()
 if(matchMedia('(prefers-reduced-motion: reduce)').matches&&frames.length===1){setCover(frames[0]);return}
 $('cycle').textContent='停止'
 let start=performance.now(),from=lidAngle
 function tick(now){
  const to=frames[0],ms=to===from?380:Math.max(240,Math.abs(to-from)*14)
  const t=T.MathUtils.clamp((now-start)/ms,0,1)
  setCover(from+(to-from)*t*t*(3-2*t))
  if(t>=1){frames.shift();start=now;from=to}
  if(frames.length)motion=requestAnimationFrame(tick)
  else haltMotion()
 }
 motion=requestAnimationFrame(tick)
}
function frameArea(target,dir,radius){
 orbit.target.copy(v3(...target))
 camera.position.copy(new T.Vector3(...dir).normalize().multiplyScalar(1800).add(orbit.target))
 camera.zoom=T.MathUtils.clamp(Math.min(camera.right*.81,camera.top*.61)/radius,.42,24)
 camera.updateProjectionMatrix();orbit.update();draw()
}
function hatchView(zone='all',angle=68){
 view(10,true)
 switchTab('hatch')
 station=zone
 setCover(angle)
 for(const el of $('stations').children){
  el.classList.toggle('on',el.dataset.station===zone)
  el.setAttribute('aria-pressed',el.dataset.station===zone)
 }
 const x=zone[1]==='F'?60:230
 const id=zone[1]
 let text,refs
 if(zone==='all'){
  text='左侧合页带盖转动，右侧两套托台共用 8 件木料，盖下两颗磁铁随盖离开托台。点选上方四个位置查看局部，拖动滑杆可停在任意角度。'
  refs=['H','SL','SR']
 }else if(zone[0]==='H'){
  text='X'+x+' · 合页展开 25 × 11。11 沿轴，两片叶各占约 12.5。轴心 Y−30.2、Z51.7。叶厚 0.8、轴销 Ø1 和孔形暂定。'
  refs=[zone,zone+'b',zone+'p']
  frameArea([x,-29,49],[.52,.65,1.1],15)
 }else{
  text='X'+x+' · 两磁铁 Ø10 × 2，圆心距盖右边 12。吸合时两层包带相接。每套 1 台板、1 背板、2 三角撑。贴壁共 328 mm²，先用独立试件测试剥离。'
  refs=[zone,zone+'b','B'+id]
  frameMagnets([-.74,.32,1.36])
 }
 $('stationInfo').innerHTML='<p class="helper">'+text+'</p>'+links(refs)+bondButtons(bonds.filter(b=>refs.includes(b.id)))
 $('hardware').innerHTML= zone==='all'?
 '<h3>左侧 · 合页 25 × 11（或改胶带铰链）</h3>'+links(['HF','HR'])+'<h3>右侧 · 磁铁 Ø10 × 2</h3>'+links(['MF','MR','MFb','MRb'])+'<h3>加强托台 · 20×14 背板＋双三角撑</h3>'+links(['BF','BR']):
 renderFix(fasten[zone])+renderFix(fasten[zone[0]==='H'?zone+'b':'B'+id])
 refresh()
}
// The model stores actual 2 mm discs plus equivalent films on their inside faces.
// Scale about the top film plane, in local millimetres before the lid rotates.
function placeLatch(m){
 const match=/^(B|M|padM)(F|R)(b?)$/.exec(m.name)
 if(!match)return
 const [,part,side,lower]=match
 const h=+$('stack'+side).value
 if(part==='padM'){
  const ratio=(h-4)/(s.stack-4)
  m.visible=ratio>0
  m.scale.y=ratio||1
  m.position.y+=.0435*(1-ratio)
 }else if(part==='B'||lower)m.position.y+=(s.stack-h)*.001
}
function readStacks(){
 for(const side of ['F','R']){
  const h=+$('stack'+side).value
  $('out'+side).textContent='h '+num(h)+'  ·  台面 Z'+num(45.5-h)
 }
 const h=+$('stackF').value
 $('gapPR').textContent='前台底 Z'+num(28.5-h)+'  ·  距 PR '+num(7-h)+' mm'
 $('gapPR').classList.toggle('tight',7-h<2)
}
function resetStacks(){
 for(const side of ['F','R'])$('stack'+side).value=s.stack
 readStacks()
}
function initAssembly(){
 resetStacks()
 for(const side of ['F','R'])$('stack'+side).oninput=()=>{
  readStacks()
  if(station!=='M'+side){const y=$('panel').scrollTop;hatchView('M'+side,lidAngle);$('panel').scrollTop=y}
  else refresh()
 }
 $('resetStacks').onclick=()=>{resetStacks();refresh()}
 for(const id in dict)if(!fasten[id])throw Error('缺少固定方法 '+id)
 $('methodList').innerHTML=methods.map(m=>'<details><summary>'+m.name+'</summary>'+renderFix(m)+bondButtons(bonds.filter(b=>b.lift.some(k=>m.ids.includes(k))||m.ids.includes(b.id)))+links(m.ids)+'</details>').join('')
 $('lid').oninput=e=>{haltMotion();setCover(+e.target.value)}
 for(const el of document.querySelectorAll('[data-angle]'))el.onclick=()=>animateCover([+el.dataset.angle])
 for(const el of $('stations').children)el.onclick=()=>hatchView(el.dataset.station,lidAngle)
 $('cycle').onclick=()=>motion?haltMotion():animateCover([0,90,90,0])
 $('open').onclick=()=>{
  if(selected||state.explode){hatchView('all',0)}
  animateCover([lidAngle>0?0:90])
 }
}
function pointList(route){
 return [...(route.port?[{point:route.port,label:route.wall+' 过线'}]:[]),...route.ties.map((point,i)=>({point,label:'固定 '+(i+1)})),...(route.seatPort?[{point:route.seatPort,label:'木座线口'}]:[]),...(route.cross?[{point:route.cross,label:'跨杆'}]:[]),...(route.joinAt?[{point:route.joinAt,label:'可选接头'}]:[]),...(route.focus?[{point:route.focus,label:route.via||'接收机插口'}]:[])]
}
const pointText=p=>'X'+num(p[0])+'　Y'+num(p[1])+'　Z'+num(p[2])
function zoomSpot(i){
 if(i<0){chooseWire(wireId);return}
 const route=routes(+$('bat').value).find(r=>r.id===wireId)
 const item=pointList(route)[i]
 if(!item)return
 spot=i
 const onWing=route.cross&&i>0
 const sign=route.id==='leadR'?-1:1
 const eye=route.id==='phase'?[-1,.62,-.68]:onWing?(i>=4?[-1,1.23,-.6*sign]:[.48,.63,sign]):[.38,.9,sign]
 if(item.point===route.focus){
  if(route.id==='control')frameArea([249,0,12],[-.55,1.05,1.15],52)
  else frameArea([83,0,30],[.12,1,.58],46)
 }else frameArea(item.point,eye,onWing?18:route.id==='phase'?32:42)
 for(const button of $('spots').children)button.classList.toggle('on',+button.dataset.spot===i)
 $('spotRead').textContent=item.label+'　'+pointText(item.point)+' mm'+
  (route.seatPort&&item.point===route.seatPort?'　此处只穿线，不贴带。实量净口、插头和螺钉余量。':'')
}
function wireMarkers(project,w,h){
 let html=''
 for(const route of routes(+$('bat').value)){
  if(wireId&&wireId!==route.id)continue
  for(const [idx,mark] of pointList(route).entries()){
   const [x,y]=project(craft.localToWorld(v3(...mark.point)))
   if(x<0||x>w||y<0||y>h)continue
   const focus=spot===idx, isPort=mark.point===route.port
   if(spot>=0&&!focus)continue
   html+='<g transform="translate('+x+','+y+')" stroke-linejoin="round">'
   if(mark.point===route.focus){
    if(focus){
     const label=route.id==='control'?'朝机头插接 · X231':'XT60 · X74–104'
     const left=Math.max(81,Math.min(w-81,x-20))
     html+='<path d="M0 0 L'+(left-x)+' '+(94-y)+'" fill="none" stroke="#0e4052" stroke-width="1.5"/><circle r="3" fill="#f58748" stroke="#fff"/><g transform="translate('+(left-x)+','+(80-y)+')"><rect x="-77" y="-14" width="154" height="28" rx="5" fill="#103447"/><text y="4" text-anchor="middle" font-size="12" fill="white">'+label+'</text></g>'
    }
    html+='</g>';continue
   }
   if(mark.point===route.joinAt&&!focus)html+='<circle r="6" fill="#17344a" stroke="#fff" stroke-width="2"/>'
   else if(isPort)html+='<circle r="9" fill="none" stroke="white" stroke-width="4.4"/><circle r="9" stroke="#bc4314" stroke-width="2.6" fill="none"/><circle r="2" fill="#bc4314"/>'
   else if(!focus)html+='<rect x="-6" y="-3.2" width="12" height="6.4" rx="1" fill="#065a60" stroke="white" stroke-width="1.5" transform="rotate(-20)"/>'
   if(focus){
    const txt=mark.label+' · '+pointText(mark.point)
    html+='<path d="M0 -12V-40" stroke="#1a4351" stroke-width="1.4"/><rect x="-118" y="-67" width="236" height="27" rx="5" fill="#103447"/><text y="-49" font-size="12" fill="white" text-anchor="middle">'+txt+'</text>'
   }
   html+='</g>'
  }
 }
 return html
}

const guide=makeGuide({
 ready:()=>!!renderer,
 scene:id=>{restoreRoute(id,true);resize()},
 normal:()=>{savedMap=null;switchTab('inspect');view(0);resize()}
})
initSteps(hash=>{
 if(hash.startsWith('build'))guide.start(hash)
 else if(renderer)restoreRoute(hash)
 else $('stepsOpen').click()
})
refresh()
new GLTFLoader().parseAsync(data.buffer,'').then(init).catch(fallback)

// Contact overlays use the installed airframe, not new physical parts.
function bondButtons(list){
 return '<div class="refs">'+list.map(b=>'<button data-bond="'+b.id+'" data-mat="'+adhesive(b)+'">'+b.name+' · '+(b.seat?'木座试胶':b.id==='RX'?'魔术贴':names[adhesive(b)])+' ›</button>').join('')+'</div>'
}
let supply='all',shown=bonds
function changeSupply(key){
 supply=key
 shown=bonds.filter(b=>key==='all'||(key==='ab'&&b.seat)||(key==='tape'?tapeArea(b):adhesive(b)===key))
 $('supplyPick').innerHTML=Object.entries({all:'全部',...names}).map(([k,v])=>
  '<button data-supply="'+k+'" aria-pressed="'+(supply===k)+'">'+v+'</button>').join('')
 $('bondSelect').innerHTML=families.map((name,g)=>{
  const options=shown.filter(b=>b.group===g).map(b=>'<option value="'+b.id+'">'+b.name+' · '+(b.lift[0]||b.base[0])+'</option>').join('')
  return options?'<optgroup label="'+name+'">'+options+'</optgroup>':''
 }).join('')
}
function pickSupply(key){
 changeSupply(key)
 showBond((shown.includes(bondNow)?bondNow:shown[0]).id,key==='tape'?'tape':undefined,true)
}
function supplyLinks(b){
 const roles=b.kit||/^B[FR]$/.test(b.id)||/^M[FR]b?$/.test(b.id)
 if(!roles)return ''
 const t=b.id[1],base='B'+t,m='M'+t
 const chain=[[base+'wood','拼木件'],[m+'b','台上磁铁'],[m,'盖下磁铁'],[base,'贴右壁']]
 return '<div class="kitLinks">'+chain.map(([id,name],i)=>'<button data-bond="'+id+'" aria-pressed="'+(id===b.id)+'">'+(i+1)+' '+name+'</button>').join('')+'</div>'
}
function initBonds(){
 patches=new T.Group();craft.add(patches)
 changeSupply('all')
 $('supplyPick').onclick=e=>{const k=e.target.closest('button')?.dataset.supply;if(k)pickSupply(k)}
 $('bondRules').innerHTML+=rules.map(s=>'<p>'+s+'</p>').join('')
 $('bondSelect').onchange=e=>showBond(e.target.value,undefined,true)
 for(const [id,n] of [['prevBond',-1],['nextBond',1]]){
  $(id).onclick=()=>showBond(shown[(shown.indexOf(bondNow)+n+shown.length)%shown.length].id,undefined,true)
 }
 for(const b of document.querySelectorAll('[data-pose]'))b.onclick=()=>setPose(b.dataset.pose)
 $('flipBond').onclick=()=>{flipped=!flipped;aimBond()}
}
function showBond(id,pose,filtered=false,choice=null){
 view(11,true)
 switchTab('bonding')
 const b=bondNow=bonds.find(b=>b.id===id)||bonds[0]
 const chosen=choice||representative(b)
 numberList.focusRow(chosen)
 $('partInfo').innerHTML=numberList.info(chosen,b,k=>bits(ranges(k).map(([a,z])=>z-a)))
 $('bonding').classList.toggle('numbered',!!choice)
 $('seatControls').hidden=!b.seat
 if(b.seat)seatControls($('seatControls'),b,step=>{
  if(step==='join'){flipped=false;setPose('join')}
  else if(step||bondPose==='locate')setPose('apart')
  else setPose(bondPose)
 })
 flipped=false
 stage.classList.add('bondScene')
 if(!filtered&&supply!=='all')changeSupply('all')
 if(filtered&&supply==='tape')pose='tape'
 $('bondSelect').value=b.id
 $('bondCount').textContent=families[b.group]+' · '+(shown.indexOf(b)+1)+' / '+shown.length
 $('bondRules').open=false
 const related=bonds.filter(q=>q!==b&&q.group===b.group)
 const jobs=lessons.flatMap((ch,i)=>ch.items.flatMap((step,j)=>step.links.some(t=>t.split('-').slice(0,2).join('-')==='bond-'+id)?
  ['<button data-scene="steps-'+(i+1)+'-'+(j+1)+'">'+(i+1)+'.'+(j+1)+' '+step.title+' ›</button>']:[]))
 $('relatedBonds').innerHTML='<h3>同组特写</h3>'+bondButtons(related)
 const partIds=[...b.base,...b.lift]
 const caption=ids=>ids.map(k=>k+' '+parts[k].title).join('、')
 const wire=b.wire?'<div class="refs"><button data-wire="'+b.wire+'">查看走线与固定点 ›</button></div>':''
 const row=(key,label,txt)=>'<div class="bondStep '+key+'"><b>'+label+'</b><div>'+txt+'</div></div>'
 const who=/^M[FR]b?$/.test(b.id)?[caption([b.id]),caption(b.base)]:b.kit?[b.base[0]+' 台板、背板','两片三角撑']:b.seat?['另制木座','A 主翼']:b.id==='BAT'?['电池与两道绑带','W0、W1 托板']:b.id==='motor'?['电机与安装架','P0 前座']:b.id==='RX'||b.id==='ESC'?[caption(b.lift.slice(0,1)),caption(b.base)]:[caption(b.lift),caption(b.base)]
 $('bondCard').dataset.material=adhesive(b)
 $('bondCard').innerHTML=supplyLinks(b)+'<div class="bondPair"><strong>'+primary(b)+'</strong>'+who[0]+'　↔　'+who[1]+'</div>'+
  (b.trial?'<div class="trial">托台抗剥离未验证。只做余料试件，正式件暂缓粘接。</div>':'')+
  row('g','用胶',applyNote(b))+row('p','对位',b.how)+row('t','用带',b.tape)+row('c','检查',b.check)+wire+
  '<div class="refs">'+jobs.join('')+'</div>'+
  '<div class="unit">接触面标记不表示涂胶厚度或双面必涂。先试胶，按产品说明晾置、压合和固化。单位 mm。</div>'+links(partIds)
 setPose(pose||(!b.glue.length&&b.bands.length?'tape':'apart'))
 $('panel').scrollTop=0
}
function setPose(next){
 const b=bondNow
 const hasTape=b.bands.length>0
 bondPose=['join','apart','locate',...(hasTape?['tape']:[])].includes(next)?next:'apart'
 for(const el of document.querySelectorAll('[data-pose]')){
  el.hidden=el.dataset.pose==='tape'&&!hasTape
  el.classList.toggle('on',el.dataset.pose===bondPose)
  el.setAttribute('aria-pressed',el.dataset.pose===bondPose)
 }
 const tape=bondPose==='tape', locate=bondPose==='locate'
 const description=locate?'整机位置':b.seat&&bondPose==='join'&&seatState.cut?(seatState.cut==='depth'?'螺钉透视 · mm':'前座线口 · mm'):tape?(b.group===0?'纤维胶带 · 上下两面':b.id==='RX'?'魔术贴':'纤维胶带'):b.seat?'木座试件 · 免胶锁耳':b.glue.length||b.kit?names[adhesive(b)]:b.bands.length?'免液体胶':'机械固定'
 const shade=locate?'steel':tape?(b.id==='RX'?'steel':'teal'):b.seat||(!b.glue.length&&!b.kit)?'steel':adhesive(b)==='ab'?'violet':'amber'
 $('bondKey').innerHTML='<b class="'+shade+'">'+description+'</b><span>'+b.name+'</span>'
 refresh()
 aimBond()
}
function clearPatches(){
 for(const m of patches.children){m.geometry.dispose();m.material.dispose()}
 patches.clear()
}
function patchMesh(p,tape,offset){
 const mat=new T.MeshBasicMaterial({color:tape?(bondNow.id==='RX'?0x465f75:0x008e89):adhesive(bondNow)==='ab'?0x8b40dd:0xff641e,transparent:true,opacity:tape?.78:.86,side:T.DoubleSide,depthTest:false,depthWrite:false})
 mat.forceSinglePass=true
 if(tape&&bondNow.group===0)mat.depthTest=true
 let m
 if(p.holes){
  const plane=p.p[0][1]===p.p[2][1]?2:1
  const poly=new T.Shape(p.p.map(q=>new T.Vector2(q[0],q[plane])))
  for(const q of p.holes){
   const hole=new T.Path()
   hole.absarc(q[0],q[plane],.68,0,2*Math.PI,true)
   poly.holes.push(hole)
  }
  m=new T.Mesh(new T.ShapeGeometry(poly),mat)
  if(plane===1){m.rotation.x=-Math.PI/2;m.position.y=p.p[0][2]}
  else m.position.z=-p.p[0][1]
 }else if(p.p){
  const g=new T.BufferGeometry().setFromPoints(p.p.map(q=>v3(...q)))
  g.setIndex([0,1,2,0,2,3])
  m=new T.Mesh(g,mat)
 }else if(p.at){
  m=new T.Mesh(new T.CircleGeometry(p.r,48),mat)
  m.rotation.x=-Math.PI/2;m.position.copy(v3(...p.at))
 }else{
  const a=v3(...p.a),b=v3(...p.b),axis=b.clone().sub(a)
  m=new T.Mesh(new T.CylinderGeometry(p.r,p.r,axis.length(),24),mat)
  m.position.copy(a.lerp(b,.5))
  m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),axis.normalize())
 }
 m.position.add(offset)
 m.renderOrder=32;patches.add(m)
}
// Draw a separate workshop copy so the flight model and its mass stay unchanged.
function drawShelf(b,apart){
 const {pieces,seams}=b.kit
 const offsets=pieces.map(p=>apart?v3(...p.move):new T.Vector3())
 for(const [i,p] of pieces.entries()){
  const [lo,hi]=p.span
  const g=new T.ExtrudeGeometry(new T.Shape(p.section.map(([y,z])=>new T.Vector2(y,z))),{depth:hi-lo,bevelEnabled:false})
  g.rotateY(Math.PI/2);g.translate(lo,0,0)
  const part=new T.Mesh(g,new T.MeshStandardMaterial({color:[0xf4cd88,0xd6a369,0xeab777,0xeab777][i],roughness:.88}))
  part.position.copy(offsets[i]);patches.add(part)
  const lines=new T.LineSegments(new T.EdgesGeometry(g),new T.LineBasicMaterial({color:0x795336}))
  lines.position.copy(offsets[i]);patches.add(lines)
 }
 for(const s of seams){
  patchMesh(s.face,false,offsets[s.a])
  if(apart)patchMesh(s.face,false,offsets[s.b])
 }
}
function shelfLabels(b,project,w,h){
 return b.kit.pieces.map((p,i)=>{
  const pt=v3(...p.pin)
  if(bondPose==='apart')pt.add(v3(...p.move))
  const [x,y]=project(pt)
  if(x<0||x>w||y<0||y>h)return ''
  const far=i===3?2:i===2?3:1-i
  const other=b.kit.pieces[far],ref=v3(...other.pin)
  if(bondPose==='apart')ref.add(v3(...other.move))
  const diff=x-project(ref)[0],left=Math.abs(diff)<.01?i<far:diff<0,X=left?62:w-62,Y=i<2?58:h-109
  return '<g><path d="M'+x+' '+y+' L'+X+' '+Y+'" stroke="#215166" stroke-width="1.5"/><circle cx="'+x+'" cy="'+y+'" r="3" stroke="white" fill="#154054"/><rect x="'+(X-53)+'" y="'+(Y-12)+'" width="106" height="24" rx="5" fill="#11394d"/><text x="'+X+'" y="'+(Y+4)+'" font-size="12" text-anchor="middle" fill="white">'+p.name+'</text></g>'
 }).join('')
}
// Added offsets only illustrate assembly order. Never dismantle the motor.
const motorGap={mount:12,can:24,head:34,hub:45,PROP:56,nut:69}
function motorLabels(project,w,h){
 const ids=['nut','PROP','hub','head','can','mount','P0']
 const names=['桨帽','前桨','桨夹','端盖','电机','电机架','防火墙']
 const spots=ids.map((id,i)=>({id,title:byId[id].num+' '+names[i],pt:project(pos(id))})).sort((a,b)=>a.pt[0]-b.pt[0])
 return spots.map(({id,title,pt:[x,y]},i)=>{
  if(x<0||x>w||y<0||y>h)return ''
  const X=(i+1)/8*w
  const Y=i%2===0?56:h-92
  const fill=numberList.focus.id===id?'#a94b06':'#103447'
  return '<g data-install="'+id+'"><path d="M'+x+' '+y+' L'+X+' '+Y+'" stroke="#15485b" stroke-width="1.1"/><circle cx="'+x+'" cy="'+y+'" r="3" fill="'+fill+'" stroke="white"/><rect x="'+(X-36)+'" y="'+(Y-12)+'" width="72" height="24" rx="5" fill="'+fill+'"/><text x="'+X+'" y="'+(Y+4)+'" fill="white" text-anchor="middle" font-size="12">'+title+'</text></g>'
 }).join('')
}
function poseParts(){
 const b=bondNow,apart=bondPose==='apart',locate=bondPose==='locate'
 const move=v3(...b.delta)
 clearPatches()
 for(const m of meshes){
  m.material.emissive.setHex(0)
  const moving=b.lift.includes(m.name)
  const part=moving||b.base.includes(m.name)
  m.visible=locate||(!b.kit&&(part||!!b.context?.includes(m.name)))
  if(apart&&moving){
   if(b.id==='motor')m.position.x-=motorGap[m.name]*.001
   else{
    m.position.addScaledVector(move,.001)
    // Separate the two straps from the pack, but leave each continuous loop intact.
    if(m.name.startsWith('strap'))m.position.y+=.013
    if(m.name.startsWith('link'))m.position.y+=.009
    if(m.name.startsWith('padM'))m.position.y+=Math.sign(move.y)*.003
   }
  }
  if(m.visible&&!part&&!locate){m.material.transparent=true;m.material.opacity=.31;m.material.depthWrite=false}
  if(m.visible&&part&&locate)m.material.emissive.setHex(0x873a07)
  if(!locate&&part&&m.name===numberList.focus.id&&m.name!=='A')m.material.emissive.setHex(0x381805)
 }
 if(locate)return
 if(b.seat){
  for(const m of meshes)m.visible=false
  buildSeat(patches,b,apart)
  return
 }
 if(b.kit){drawShelf(b,apart);return}
 const tape=bondPose==='tape'
 for(const p of tape?b.bands:b.glue){
  patchMesh(p,tape,new T.Vector3())
  if(tape&&b.group===0){
   const [a,,c]=p.p,z=a[2]+Math.sign(a[2])*.07
   for(const dy of [4,10,16]){
    patchMesh({p:[[a[0],a[1]+dy,z],[c[0],a[1]+dy,z],[c[0],a[1]+dy+.45,z],[a[0],a[1]+dy+.45,z]]},true,new T.Vector3())
    patches.children.at(-1).material.color.setHex(0x8efcdf)
   }
  }
  if(apart)patchMesh(p,false,move)
 }
}
function aimBond(){
 if(!bondNow)return
 const b=bondNow,locate=bondPose==='locate'
 if(b.seat&&!locate){seatAim(camera,orbit,b,bondPose==='apart',flipped);draw();return}
 const motor=b.id==='motor'&&!locate
 const c=v3(...b.at)
 if(motor)c.x=bondPose==='apart'?-53:-19
 else if(bondPose==='apart')c.addScaledVector(v3(...b.delta),.5)
 const dir=locate?new T.Vector3(-.7,b.eye[2]<0?-1:1,.88):motor?v3(-.43,-1,.56):v3(...b.eye)
 if(flipped)dir.negate()
 if(locate)c.set(256,0,0)
 orbit.target.copy(c)
 camera.position.copy(dir.normalize().multiplyScalar(1800).add(c))
 camera.zoom=motor?Math.min(camera.right*.84/82,camera.top*.63/80):
  Math.min(camera.right*(locate?.92:.79),camera.top*(locate?.72:.63))/(locate?500:b.radius)
 camera.updateProjectionMatrix();camera.lookAt(c);orbit.update();draw()
}
function bondLabels(project,w,h){
 const b=bondNow,a=v3(...b.at),d=v3(...b.delta)
 const [x,y]=project(a)
 if(bondPose==='locate')return '<circle cx="'+x+'" cy="'+y+'" r="15" fill="#ff892b60" stroke="#c5510b" stroke-width="3"/>'
 if(b.seat)return seatLabels(project,w,h,b)
 if(b.id==='motor'&&bondPose==='apart')return motorLabels(project,w,h)
 if(b.kit)return shelfLabels(b,project,w,h)
 const apart=bondPose==='apart'
 const anchor=(ids,moved)=>{
  const id=ids.includes(numberList.focus.id)?numberList.focus.id:ids[0]
  const m=dict[id],p=pos(m.name),q=a.clone()
  if(apart&&moved)q.add(d)
  // Keep leaders near the joint even if the host wing is much larger than the viewport.
  const diff=p.sub(q).clampLength(0,b.radius*.27)
  const [u,v]=project(q.add(diff))
  const s=byId[id]
  const title=ids.length>1&&ids.length<=4&&!ids[1].startsWith('pad')&&!ids.includes(numberList.focus.id)?
    ids.map(k=>byId[k].num+' '+k).join(' / '):s.num+' '+s.short+(s.wood?' · '+s.info.size.replace(/ /g,''):'')
  return {u,v,id,title}
 }
 const ends=[anchor(b.base,false),anchor(b.lift,true)].sort((p,q)=>p.v-q.v)
 return ends.map(({u,v,id,title},i)=>{
  if(u<0||u>w||v<0||v>h)return ''
  const ww=Math.min(w-28,Math.max(96,[...title].reduce((v,c)=>v+(c.charCodeAt(0)>255?12:7),18))),xx=Math.max(ww/2+10,Math.min(w-ww/2-10,u<w*.5?w*.25:w*.75)),yy=i?h-106:56
  const s=i?-1:1
  return '<g'+(title.includes(' / ')?'':' data-install="'+id+'"')+'><path d="M'+u+' '+v+' L'+xx+' '+(yy+20*s)+' V'+yy+'" fill="none" stroke="#175369" stroke-width="1.4"/><circle cx="'+u+'" cy="'+v+'" r="3.6" fill="#164254" stroke="white" stroke-width="1.5"/><rect x="'+(xx-ww/2)+'" y="'+(yy-13)+'" width="'+ww+'" height="26" rx="5" fill="#103447"/><text x="'+xx+'" y="'+(yy+4)+'" font-size="12" text-anchor="middle" fill="white">'+title+'</text></g>'
 }).join('')
}
