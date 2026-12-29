import {panel} from '../../joints/panel.js'
import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {base,chapters,steps,refs} from './lessons.js'
import {views} from './views.js'
const $=k=>document.getElementById(k),all=q=>[...document.querySelectorAll(q)]
const path=base+'lite/',key='dd01-lite-b-v2',canvas=document.querySelector('canvas')
const joints=panel(false,(id,joint)=>go(steps.findIndex(s=>s.id===id),joint))
const num=x=>String(x).padStart(2,'0')
let ok=new Set(),i=0,shot=false,mode='step',split=false,marks=true,renderer,camera,scene,controls,art,extra
let objs={},points=[],selected='',v,sw,sh
try{ok=new Set(JSON.parse(localStorage.getItem(key)||'[]').filter(a=>steps.some(s=>s.id===a)))}catch{}
const first=()=>Math.max(0,ok.size===steps.length?steps.length-1:steps.findIndex(s=>!ok.has(s.id)))
all('[data-file]').forEach(a=>{a.href=path+a.dataset.file;a.target='_blank';a.rel='noopener'})
function go(j,joint){
 i=Math.min(Math.max(0,j),steps.length-1)
 history.replaceState(null,'','#'+steps[i].id+(joint?'/bond/'+joint:''))
 show()
}
function show(){
 joints.close(false)
 const s=steps[i],c=chapters[Number(s.id.split('.')[0])-1]
 $('phase').textContent=num(c.n)+' / 08　'+c.title
 $('ct').textContent=c.time+' 分'
 $('progress').textContent=ok.size+' / '+steps.length
 $('bars').innerHTML=c.steps.map(t=>'<button aria-label="'+t.title+'" class="'+(t===s?'current':ok.has(t.id)?'ok':'')+'" data-to="'+steps.indexOf(t)+'"></button>').join('')
 $('kicker').textContent='步骤 '+s.id+'　·　约 '+s.min+' 分钟'+(ok.has(s.id)?'　✓ 已核对':'')
 document.querySelector('h1').textContent=s.title
 $('desc').innerHTML=(i===0?'<p class="heroText">从已裁好的 PP 板开始。先不切木板、不装桨。</p>':'')+'<p>'+s.action+'</p><div class="check"><b>通过再继续</b>'+s.check+'</div>'
 $('tools').innerHTML='<p>'+c.goal+'</p><p>'+c.kit+'</p>'
 $('refs').innerHTML=s.ref?'<a class="tag" href="'+base+refs[s.ref][1]+'" rel="noopener" target="_blank">'+refs[s.ref][0]+' ↗</a>':''
 const bayPages={'5.1':3,'5.3':3,'5.4':3,'6.1':6,'6.2':4,'7.1b':5,'7.2':1,'7.3':6,'7.5':7,'8.1':8,'8.3':9}
 if(['5.1','5.3','5.4','7.2'].includes(s.id)){
  $('refs').innerHTML+='<a class="tag" href="'+path+'DD01-Lite-straps.png" target="_blank" rel="noopener">绑带四孔与穿法 ↗</a><a class="tag" href="'+path+'DD01-Lite-straps.pdf" target="_blank" rel="noopener">A4 孔心定位 · 先试边料 ↗</a>'
 }
 if(bayPages[s.id]){
  $('refs').innerHTML+='<a class="tag" href="'+path+'DD01-Lite-battery.pdf#page='+bayPages[s.id]+'" target="_blank" rel="noopener">电池舱安装图解 · PDF ↗</a>'
  if(['5.1','7.2'].includes(s.id))$('refs').innerHTML+='<a class="tag" href="'+path+'DD01-Lite-battery.pdf#page=10" target="_blank" rel="noopener">1:1 舱底定位纸样 ↗</a>'
 }
 if(s.id==='1.3'){
  const paper=base+'DD01-v04-stickers'
  $('refs').innerHTML+=[['-main.pdf','剪贴 · 单页 17 组'],['.pdf','剪贴 · 全套 5 页'],['-map.png','图案贴在哪里']].map(([file,title])=>'<a class="tag" href="'+paper+file+'" rel="noopener" target="_blank">'+title+' ↗</a>').join('')
  $('desc').innerHTML+='<p>想剪贴就先印单页。A4 单面 100%，量准 50 mm。先试摆，避开结构胶、胶带和走线。舵面只描色。贴完复称，复测重心和左右平衡。</p>'
 }
 if(['1.2','1.3','2.3','3.7','3.8','6.5','6.6','6.7','6.8','7.4','7.8'].includes(s.id)){
  $('desc').insertAdjacentHTML('afterbegin','<a class="tag" style="display:inline-block;margin-bottom:7px" href="./side/">另看 S 试件 · 一片托板绑舵机 ↗</a>')
 }
 $('info').textContent=''
 $('more').innerHTML=''
 if(s.ref==='marks'){
  $('more').innerHTML=(s.id==='7.2'?'<p>背胶粘在物体上，勾和毛面对面。两道独立绑带仍须使用。</p>':'<p>查看第 1.2 步的「翼顶」「翼底」。沿中线向后量 X，再垂直向外量 D。蓝线标位置，橙色只试摆。X129 是电池中心试位，X188.8 是估算重心，先记在纸上。</p>')+
  '<a href="'+path+'DD01-Lite-marks.png" target="_blank" rel="noopener"><img class="pic" alt="放大主翼正反面定位图与粘扣带剖面" src="'+path+'DD01-Lite-marks.png"></a>'+
  (s.id==='7.2'?'':'<a class="tag" href="'+path+'DD01-Lite-transfer.pdf" target="_blank" rel="noopener">可选 1:1 转印纸样 · 每面 10 张 A4 ↗</a>')
 }
 if(s.ref==='mount'||s.ref==='seat'){
  const page=['3.5','3.6','7.1','7.1a','7.1b'].includes(s.id)?'motor':'servo'
  $('more').innerHTML='<div class="check">B 版试装图。螺孔、出线口、耳距、螺钉长度须按实物复核。点「分解」查看各层。</div><a href="'+path+'DD01-Lite-'+page+'.png" target="_blank" rel="noopener"><img class="pic" alt="点开安装图" src="'+path+'DD01-Lite-'+page+'.png"></a>'
 }
 if(s.ref==='seat')$('more').innerHTML+='<a class="tag" href="'+path+'DD01-Lite-seat.png" target="_blank" rel="noopener">木座排料图 · 第 4 张板</a>'
 if(s.ref==='wood')$('more').innerHTML='<a href="'+path+'DD01-Lite-wood.pdf" target="_blank" rel="noopener"><img class="pic" alt="点开原尺寸下料 PDF" src="'+path+'DD01-Lite-wood.png"></a>'
 if(s.id==='8.3')$('more').innerHTML='<p class="kit">估算 574.7 g。电池中心前移 1 mm，整机重心约前移 0.29 mm。选装报警器和新增胶带要跟实机一起称。</p>'
 if(s.id==='8.3'){
  $('more').innerHTML+='<form id="weights"><b>两支承重心计算</b><div>填写去皮后的读数，X 从机头量起。</div>'+['前 X / mm','前秤 / g','后 X / mm','后秤 / g'].map((t,n)=>'<label>'+t+'<input type="number" inputmode="decimal" min="0" step="any" id="w'+n+'"></label>').join('')+'<output id="result">尚未测量</output></form>'
  const calc=()=>{
   let vals=[0,1,2,3].map(j=>$('w'+j).value)
   try{localStorage.setItem(key+'-weights',JSON.stringify(vals))}catch{}
   const [x,m,y,n]=vals.map(Number)
   $('result').textContent=vals.includes('')?'尚未填齐':x<0||x>=y||m<=0||n<=0?'请核对前后位置及秤读数':'合重 '+(m+n).toFixed(1)+' g　实测重心 X'+((x*m+y*n)/(m+n)).toFixed(1)
  }
  try{JSON.parse(localStorage.getItem(key+'-weights')||'[]').forEach((v,n)=>$('w'+n).value=v)}catch{}
  $('weights').oninput=calc;$('weights').onsubmit=e=>e.preventDefault();calc()
 }
 $('prev').disabled=i===0
 $('next').textContent=i===steps.length-1?'看目录':'预览下步'
 $('done').textContent=ok.has(s.id)?'撤销本步完成':i===steps.length-1?'已完成地检记录':'检查通过，继续'
 $('done').classList.toggle('undo',ok.has(s.id))
 all('article details').forEach(d=>d.open=false)
 document.querySelector('article').scrollTop=0
 mode='step';split=false;marks=true;selected=''
 parts()
 if(renderer)compose()
 joints.step(s.id,location.hash.split('/bond/')[1])
}
function nameOf(k){
 const d=objs[k].userData
 const code=/^(A|B[01]|T[0LR]|[EFSGPUVJQ]?[LR]|K|H|C|P0|R[BT]|Y[LR])$/.test(k)?k+' ':''
 return d.num+' '+code+d.title.split(' · ')[0]
}
function parts(){
 $('cards').innerHTML=steps[i].parts.filter(k=>objs[k]).map(k=>'<button data-part="'+k+'">'+nameOf(k)+' ↗</button>').join('')
}
function menu(){
 $('list').innerHTML='<p>修订 B · 双耳木座。旧版勾选记录另存，按实物重新核对。</p>'+chapters.map(c=>'<h2>'+num(c.n)+'　'+c.title+' · '+c.time+' 分</h2><p>'+c.goal+'</p>'+c.steps.map(s=>'<button class="'+(s===steps[i]?'active':'')+'" data-to="'+steps.indexOf(s)+'">'+(ok.has(s.id)?'✓':'○')+'　'+s.id+'　'+s.title+'</button>').join('')).join('')+'<p>地面记录不代表具备飞行条件。</p>'
 $('dialog').showModal()
 $('list').querySelector('.active').scrollIntoView({block:'center'})
}
$('menu').onclick=menu
$('resume').onclick=()=>{$('dialog').close();go(first())}
$('close').onclick=()=>$('dialog').close()
$('next').onclick=()=>i<steps.length-1?go(i+1):menu()
$('prev').onclick=()=>go(i-1)
$('done').onclick=()=>{
 let id=steps[i].id,remove=ok.has(id)
 if(remove)ok.delete(id);else ok.add(id)
 try{localStorage.setItem(key,JSON.stringify([...ok]))}catch{}
 if(remove)show();else if(i===steps.length-1){show();menu()}else go(i+1)
}
document.addEventListener('click',e=>{
 const d=e.target.dataset
 if(d.to!=null){$('dialog').close();go(+d.to)}
 if(d.view){joints.close();mode=d.view;split=false;selected='';$('info').textContent='';compose()}
 if(d.part)focus(d.part)
})
$('explode').onclick=()=>{split=!split;selected='';$('info').textContent='';compose()}
$('label').onclick=()=>{marks=!marks;draw()}
window.onhashchange=()=>{i=fromHash();show()}
function fromHash(){const j=steps.findIndex(s=>'#'+s.id===location.hash.split('/bond/')[0]);return j<0?first():j}
function center(m){return new T.Box3().setFromObject(m).getCenter(new T.Vector3())}
function focus(k){
 joints.close()
 joints.choose(k)
 let m=objs[k];if(!m||!renderer)return
 if(!m.visible||split){mode='full';split=false;compose()}
 selected=k
 // Inspect one actual part, even when hidden under the lid or another layer.
 for(const mesh of Object.values(objs))mesh.visible=mesh===m
 extra.visible=false
 m.updateWorldMatrix(true,false)
 const b=new T.Box3().setFromBufferAttribute(m.geometry.attributes.position).applyMatrix4(m.matrixWorld)
 const sz=b.getSize(new T.Vector3()),p=b.getCenter(new T.Vector3()),title=nameOf(k)
 const round=n=>+n.toFixed(1)
 const dist=b.min.z*b.max.z<=0?0:Math.min(Math.abs(b.min.z),Math.abs(b.max.z))
 const range='X '+round(b.min.x)+'–'+round(b.max.x)+'，D '+round(dist)+'–'+round(Math.max(Math.abs(b.max.z),Math.abs(b.min.z)))
 $('info').textContent=title+'　'+range+' mm。模型外廓（前后 × 左右 × 高）'+[sz.x,sz.z,sz.y].map(round).join(' × ')+' mm。五金占位不能作钻孔模板。点「本步」恢复。'
 $('info').scrollIntoView({block:'nearest'})
 marks=true;points=[[title,...p.toArray()]]
 let w=Math.max(102,sz.length()*1.55)
 frame({dir:[-.56,p.y<0?-.92:.92,1.2],center:p.toArray(),w,h:w*.72})
}
const cam=(k)=>new T.Vector3(...k)
function frame(obj){
 const h=sh,w=sw,ratio=w/h,margin=shot?1.02:Math.max(1.1,1+76/h)
 const span=Math.max(obj.w/ratio,obj.h)*margin*(split?1.16:1)
 camera.left=-span*ratio/2;camera.right=-camera.left
 camera.top=span/2;camera.bottom=-camera.top;camera.zoom=1
 camera.up.copy(cam(obj.up||[0,1,0]))
 controls.target.copy(cam(obj.center))
 camera.position.copy(controls.target).addScaledVector(cam(obj.dir).normalize(),1750)
 camera.updateProjectionMatrix();camera.lookAt(controls.target);controls.update();draw()
}
function offset(n){
 if(!split)return 0
 if(['P0','inner','mount','bolts','washer','lock','can','head','grommet'].includes(n))return 0
 if(/^M[0-9]+$/.test(n)){
  const j=(Number(n.slice(1))-1)%7
  return [10,14,0,3,6,9,12][j]
 }
 if(/^F[0-9]+$/.test(n))return (Number(n.slice(1))-1)%3*3
 if(/^(ear|servo|arm|link)/.test(n))return 22
 if(/^fix/.test(n))return 32
 if(n==='A'||n.startsWith('wire'))return 0
 if(['H','tab0','tab1','hinge','C','rear'].includes(n))return 50
 if(n==='QL'||n==='QR'||n==='VL'||n==='VR'||n==='B1'||n==='skid')return -21
 if(['B0','GL','GR','UL','UR','YL','YR','JL','JR','RB'].includes(n))return -7
 return n==='BAT'?24:11
}
// Mark only blank A. All coordinates refer to the real nose midpoint in mm.
function pencilGrid(){
 const teal=0x00756d,blue=0x2360b8,orange=0xd75c13
 function line(x,d,X,D,side,color=teal,width=3){
  const dx=X-x,dz=D-d
  const mesh=new T.Mesh(new T.BoxGeometry(Math.hypot(dx,dz),.2,width),new T.MeshBasicMaterial({color}))
  mesh.position.set((x+X)/2,2.85*side,(d+D)/2)
  mesh.rotation.y=-Math.atan2(dz,dx)
  extra.add(mesh)
 }
 for(const side of [1,-1]){
  line(0,0,484,0,side)
  line(326,-326,326,326,side,teal,4)
 }
 for(const h of [1,-1]){
   line(0,26.5*h,312,26.5*h,1,blue,5)
   line(0,22.5*h,60,22.5*h,1,0x6e548e,3)
   line(10,5*h,195,5*h,-1,blue,5)
   line(374,2*h,484,2*h,1,blue,1)
   line(45,20*h,313,304*h,-1,blue,3.2)
   line(0,17*h,45,17*h,-1,blue,16)
   line(313,307*h,324.5,307*h,-1,blue,30)
   line(343,223.5*h,375,223.5*h,1,orange,4)
   line(359,207.5*h,359,239.5*h,1,orange,4)
   line(70,12.5*h,220,12.5*h,1,orange,3)
   line(320,417.5*h,484,417.5*h,1,blue,5)
   line(459,69*h,459,378*h,1,blue,10)
 }
}
function compose(){
 if(!renderer)return
 const useMarks=!shot&&steps[i].view==='markTop'
 const name=mode==='step'?steps[i].view:useMarks&&mode==='top'?'markTop':useMarks&&mode==='bottom'?'markBottom':mode
 const bare=name==='markTop'||name==='markBottom'
 for(const node of objs.A.children)if(node.userData.paintOn)node.visible=!bare
 $('explode').disabled=bare
 $('caption').textContent=bare?'主翼 A · '+(name==='markTop'?'正面，左翼在左':'反面，右翼在左')+' · 只画线，勿切板':'装配示意 · 无桨 · 拖动旋转 / 双指缩放'
 if(['motorStack','servoStack'].includes(name))split=true
 v=views[name];points=v.marks
 const parts=v.parts.split(' '),allParts=parts[0]==='*'
 for(const [k,m] of Object.entries(objs)){
  m.visible=allParts||parts.includes(k)
  m.position.copy(m.userData.origin)
  m.position.y+=offset(k)/1000
  if(split)m.position.x+=({head:-46,can:-46,mount:-31,inner:-20,P0:-9,bolts:-43,grommet:-9,washer:1,lock:10}[k]??0)/1000
 }
 for(const child of extra.children){child.geometry.dispose();child.material.dispose()}
 extra.clear();extra.visible=true
 if(bare)pencilGrid()
 if(name==='cg'){
  const line=new T.Mesh(new T.BoxGeometry(2,1,525),new T.MeshBasicMaterial({color:0xe96824,depthTest:false}))
  line.renderOrder=8;line.position.set(188.8,54,0);extra.add(line)
 }
 if(name==='side'){
  let disk=new T.Mesh(new T.CircleGeometry(76.2,64),new T.MeshBasicMaterial({color:0xf58826,transparent:true,opacity:.5,side:T.DoubleSide}))
  disk.rotation.y=Math.PI/2;disk.position.set(-42,22,0);extra.add(disk)
  points=[['纸盘侧边 Ø152.4',-42,-49,0],...v.marks.slice(1)]
  let edge=new T.Mesh(new T.BoxGeometry(3,152.4,2),new T.MeshBasicMaterial({color:0xf48232}))
  edge.position.set(-42,22,0);extra.add(edge)
 }
 for(const b of all('[data-view]'))b.classList.toggle('on',b.dataset.view===mode)
 $('explode').classList.toggle('on',split)
 if(split&&!shot)points=(mode==='step'?steps[i].parts:['P0','VL','QL','K','H','A']).filter(k=>objs[k].visible).slice(0,3).map(k=>[k+' '+objs[k].userData.title.split(' · ')[0],...center(objs[k]).toArray()])
 if(split&&!points.length)points=v.marks
 const motorDetail=split&&['motor','drill','innerFit','motorBack','frame'].includes(name)
 const seatDetail=split&&['blocks','servo','port','seatPlan','feet'].includes(name)
 frame(motorDetail?views.motorStack:seatDetail?views.servoStack:v)
}
function draw(){
 if(!renderer||joints.active)return
 renderer.render(scene,camera)
 $('label').classList.toggle('on',marks)
 $('overlay').innerHTML=''
 if(!marks)return
 const font=shot?22:sw<520?11:14,gap=shot?45:sw<520?26:33
 const boxes=[]
 for(const [txt,x,y,z] of points){
  const pos=cam([x,y,z]).project(camera)
  if(Math.abs(pos.x)>1||Math.abs(pos.y)>1)continue
  const px=(pos.x+1)*sw/2, py=(1-pos.y)*sh/2
  const w=Math.min(sw-20,Math.ceil([...txt].reduce((a,b)=>a+(b.charCodeAt(0)>255?1:.6),0)*font)+font*1.6)
  let left=px<sw*.5, xx=left?10:sw-w-10
  let yy=Math.max(shot?10:21,Math.min(sh-gap-(shot?4:39),py-gap*.8))
  if(Math.abs(xx+w/2-px)<w/2+5)yy=py>sh*.5?Math.max(shot?9:22,py-2.6*gap):Math.min(sh-gap-(shot?3:40),py+1.5*gap)
  for(let j=0;j<6&&boxes.some(b=>Math.abs(yy-b.y)<gap&&xx<b.x+b.w&&xx+w>b.x);j++){
    yy+=gap
    if(yy>sh-gap-(shot?3:38))yy=(shot?10:21)
  }
  boxes.push({x:xx,y:yy,w})
  const cx=xx+w*.5,cy=yy+gap*.41
  $('overlay').innerHTML+='<g><path stroke="#237b7a" stroke-width="'+(shot?2:1.3)+'" fill="none" d="M'+px+' '+py+' L'+cx+' '+cy+'"/><circle cx="'+px+'" cy="'+py+'" r="'+font*.32+'" fill="#ef762a" stroke="white" stroke-width="1.5"/><rect x="'+xx+'" y="'+yy+'" width="'+w+'" height="'+gap*.84+'" rx="6" fill="#10384b" fill-opacity=".95"/><text x="'+cx+'" y="'+cy+'" text-anchor="middle" dominant-baseline="central" font-size="'+font+'" font-weight="600" fill="white">'+txt+'</text></g>'
 }
}
function size(){
 if(!renderer)return
 sw=$('draw').clientWidth;sh=$('draw').clientHeight
 renderer.setSize(sw,sh,false);if(joints.active){joints.refresh();return}
 selected='';$('info').textContent='';compose()
}
function start(gltf){
 scene=new T.Scene()
 renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true,preserveDrawingBuffer:true})
 renderer.setPixelRatio(Math.min(2,window.devicePixelRatio))
 camera=new T.OrthographicCamera(-1,1,1,-1,.1,5100)
 controls=new OrbitControls(camera,canvas);controls.minZoom=.4;controls.maxZoom=25
 controls.addEventListener('change',draw)
 scene.add(new T.HemisphereLight(0xffffff,0xe3ecfa,1.78))
 for(const [x,y,z,p] of [[-500,920,-300,1.85],[-220,-500,370,1.04]]){
  const sun=new T.DirectionalLight(0xfff9e9,p);sun.position.set(x,y,z);scene.add(sun)
 }
 art=gltf.scene;art.scale.setScalar(1000);scene.add(art)
 extra=new T.Group();scene.add(extra)
 const paints=[]
 art.traverse(m=>{
  if(!m.isMesh)return
  if(m.userData.paintOn){paints.push(m);return}
  objs[m.name]=m
  m.userData.origin=m.position.clone()
  m.material=m.material.clone()
  if(!m.geometry.attributes.normal)m.geometry.computeVertexNormals()
  if(!m.name.startsWith('wire')){
    const e=new T.LineSegments(new T.EdgesGeometry(m.geometry,26),new T.LineBasicMaterial({color:0x153347,transparent:true,opacity:.29}))
    m.add(e)
  }
 })
 for(const m of paints){
  m.material.depthWrite=false;m.material.polygonOffset=true;m.material.polygonOffsetFactor=-1;m.material.polygonOffsetUnits=-1
  objs[m.userData.paintOn].add(m)
 }
 joints.init({renderer,canvas,controls,source:k=>objs[k],restore:()=>{
  mode='step';split=false;selected='';marks=true;$('info').textContent='';compose()
 }})
 $('tip').hidden=true
 parts();size()
 new ResizeObserver(size).observe($('draw'))
 let down
 canvas.onpointerdown=e=>{down=[e.clientX,e.clientY]}
 canvas.onpointerup=e=>{
  if(joints.active||!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>5)return
  const rect=canvas.getBoundingClientRect(),ray=new T.Raycaster()
  ray.setFromCamera({x:2*(e.clientX-rect.left)/sw-1,y:1-2*(e.clientY-rect.top)/sh},camera)
  const hit=ray.intersectObjects(Object.values(objs).filter(m=>m.visible),false)[0]
  if(hit)focus(hit.object.name)
 }
 window.plate=(name,apart=false)=>{
  joints.close(false);shot=true;document.body.classList.add('shot');mode=name;split=apart;marks=true;size()
 }
 document.body.dataset.ready='yes'
}
i=fromHash();show()
function fallback(){
 $('tip').innerHTML='此设备未开启 3D。步骤可继续使用。<br><a class="tag" href="'+path+'DD01-Lite-guide.pdf">查看图解 PDF</a>'
 document.querySelector('nav').hidden=true
}
try{new GLTFLoader().parseAsync(Uint8Array.from(atob(__GLB__),x=>x.charCodeAt(0)).buffer,'').then(start).catch(e=>{console.error(e);fallback()})}catch(e){console.error(e);fallback()}
