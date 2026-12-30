import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import data from './data.json'
const $=id=>document.getElementById(id),meta=data.parts
function button(holder,name,cb){
 const b=document.createElement('button')
 b.innerText=name;b.onclick=cb;$(holder).appendChild(b);return b
}
const steps=[
 ['定位','先试放整套，再动手',['拔电池、拆桨。以主翼前端中点为 X0，假块中心先对 X143，电池前端对 X90。','主翼、腹脊都不挖孔，舱壁不切电池带口。两条带从舱内桥板下面通过。已有旧口不扩大。','检查电池外形、线根、舱内净宽 48 和净高 43。先用纸垫模拟托架高度。'],'BAT ESC RX SL SR','用相同质量和尺寸的惰性假块。两侧木片、电机穿线与螺母须按你的实物核实。','机舱'],
 ['做架','三块垫木，留两道空隙',['按 PDF 第 2 页下料，棱角磨圆。W0 翻面，从前端量到 0、34、80 画垫木前边。','W1、W2、W3 按图在 W0 底面用环氧 AB 胶薄贴。紫色示意木接头，绿色为贴翼区。','先试穿，临时固定整套试称。重心和合盖都通过后，三个底面用同材试过的泡沫胶粘翼顶裸 PP，按说明完全固化。'],'W0 W1 W2 W3 V0','两道净空 14 × 3，绝不能溢胶堵死。用同材试件验证抗拔、剥离和扭转。','胶面'],
 ['穿带','绑带包住桥板和电池',['V0 毛面贴桥顶 X98–188，勾面在假块底。T1、T2 的薄尾分别从左向右穿过 W0 下的通道。','尾端沿右侧向上，绕过电池顶部，和左端在上面扣合。扣件不穿带道，不将两条接成一条。','试穿 200 × 10 带，量厚度、可闭合长度及搭接。两道可独立松开，轻拉不滑、无勒痕。'],'T1 T2 W0 BAT','绑带在翼面以上、桥板以下。拒用扎带直接勒软包。若带宽、扣头、厚度不合，停下改试件。','穿带'],
 ['走线','预留缓冲与插拔空间',['电池前端 X90，电调后端 X66。24 是外壳间距，非防撞指标。','主线从软垫上方柔弯至 XT60，平衡头绝缘收在右侧，电调控制线沿左侧。电机三相线用你已有的左侧孔，磨圆护边，不重钻。不得贴热源、压线或遮住通风。','F0 可不装。若使用，须能固定、隔热源、无硬棱，距电池 2。线根高度不合时撤掉，严禁挤压线根。'],'F0 wirePower BAL XT60 wireESC RX','检查盖下净空、舵机线、换电时能否握住插头外壳。3S 电池不直接连接收机。','走线'],
 ['复核','合盖，检查锚固与重心',['盖下净高按 43；桥架 6、贴合层 1.5、假块 27、带扣 4，理论余 4.5。合盖不顶不夹，另量实际厚度。','断电，拆桨并补回等效质量。装齐后按下方方法称重。用假块验证双带和锚点不滑、不掀、不压坏翼面，支点平稳再读数。','M143 暂估 X190.3，比十步版校正值后移 2.9。先依据实测调整，复验结构与控制。'],'H BAT W0 T1 RX','未验证可飞重心、抗撞和固定强度。发现电池鼓包、破损或异常发热，停用且不充电。','整机']
]
const cams=['机舱','俯视','分解','胶面','穿带','走线','合盖','整机']
const mainIds='BAT W0 W1 W2 W3 V0 T1 T2 F0 ESC XT60 wirePower BAL RX SL SR H wireESC'.split(' ')
const tray='BAT W0 W1 W2 W3 V0 T1 T2'.split(' '),gear='ESC XT60 wirePower BAL RX wireESC wirePhase'.split(' ')
let mode='机舱',step=0,sel='',scene,cam,ctrl,render,stage=$('stage'),objects={},glue=[],marker,started=false
const convert=([x,y,z])=>new T.Vector3(x,z,-y)
for(const id of [...new Set([...mainIds,...Object.keys(meta)])]){
 const opt=document.createElement('option');opt.value=id;opt.textContent=id+'　'+meta[id].name;$('parts').append(opt)
}
function setinfo(id){
 sel=id;$('parts').value=id;const p=meta[id]
 $('info').innerHTML='<p><span class="part">'+p.dim+'</span></p><p class="small">'+(p.how||('沿用原十步版第 '+p.step+' 步。'))+'</p><div class="note">模型外廓 mm　'+['X','Y','Z'].map((axis,n)=>axis+' '+p.bounds[0][n]+'…'+p.bounds[1][n]).join('　')+'</div>'
 for(const b of $('chips').children)b.setAttribute('aria-pressed',b.dataset.id===id)
 if(!started)return
 for(const [key,obj] of Object.entries(objects))obj.material.emissive.set(key===id?0x432004:0)
 draw()
}
const pins={
  机舱:[['ESC','电调',.16,.25],['BAT','电池',.5,.25],['RX','接收机',.83,.29],['F0','软垫',.24,.75],['T2','后带',.68,.76]],
  俯视:[['P0','防火墙',.16,.25],['T1','前带',.48,.25],['RX','接收机',.83,.25],['XT60','主插头',.23,.75],['BAT','电池',.61,.75]],
  分解:[['T1','前带',.16,.21],['T2','后带',.84,.24],['BAT','电池',.15,.46],['V0','贴合层',.84,.56],['W0','桥板',.17,.77]],
  胶面:[['W0','桥板',.75,.22],['W1','前垫',.15,.72],['W2','中垫',.47,.78],['W3','后垫',.82,.79]],
  穿带:[['T1','前带',.15,.23],['T2','后带',.84,.25],['W0','桥板',.16,.77]],
  走线:[['wirePower','主线',.17,.26],['BAL','平衡头',.48,.23],['RX','接收机',.83,.27],['wireESC','电调控制线',.43,.76]],
  合盖:[['H','舱盖',.47,.25],['SL','左舱壁',.55,.74]],
  整机:[['motor','电机',.16,.31],['BAT','电池',.5,.22],['servoR','右舵机',.82,.27],['servoL','左舵机',.24,.78],['RX','接收机',.69,.79]]
}
let labels=true, lastPins=''
$('labels').onclick=()=>{labels=!labels;$('labels').setAttribute('aria-pressed',labels);draw()}
function paintPins(){
 const wrap=$('pins'),w=stage.clientWidth,h=stage.clientHeight
 wrap.hidden=!labels
 if(!labels)return
 if(lastPins!==mode){
   lastPins=mode
   wrap.innerHTML='<svg aria-hidden="true">'+pins[mode].map(()=>'<g><line stroke="#25606e" stroke-width="1.25"/><circle r="3.5" fill="#006b65" stroke="white" stroke-width="1.5"/></g>').join('')+'</svg>'
   for(const [id,title,u,v] of pins[mode]){
     const b=button('pins',id+' '+title,()=>part(id))
     b.style.left=(100*u)+'%';b.style.top=(100*v)+'%'
   }
 }
 for(const [i,[id,,u,v]] of pins[mode].entries()){
   const m=objects[id],btn=wrap.children[i+1],g=wrap.firstChild.children[i]
   let center=meta[id].center
   if(id==='wireESC')center=[143,-21,10]
   if(id==='wirePower')center=[78,0,29]
   if(id==='T1'||id==='T2')center=[center[0],0,41]
   const p=convert(center).add(m.position).project(cam)
   btn.hidden=!m.visible||Math.abs(p.x)>1||Math.abs(p.y)>1
   g.style.display=btn.hidden?'none':''
   if(btn.hidden)continue
   btn.className=id===sel?'current':''
   const x=w*(1+p.x)/2,y=h*(1-p.y)/2,l=g.children[0],dot=g.children[1]
   l.setAttribute('x1',x);l.setAttribute('y1',y);l.setAttribute('x2',w*u);l.setAttribute('y2',h*v)
   dot.setAttribute('cx',x);dot.setAttribute('cy',y)
 }
}
function draw(){
 if(!started)return
 render.render(scene,cam)
 paintPins()
 let m=objects[sel];const hit=m?.visible
 stage.classList.remove('picked')
 if(hit){
   let n=convert(meta[sel].center).add(m.position).project(cam)
   if(Math.abs(n.x)<.98&&Math.abs(n.y)<.96&&n.z<1&&n.z>-1){
    stage.style.setProperty('--x',((n.x+1)*50)+'%');stage.style.setProperty('--y',((1-n.y)*50)+'%');stage.classList.add('picked')
   }
 }
}
let span=392
function size(){
 if(!started)return
 let w=stage.clientWidth,h=stage.clientHeight
 render.setSize(w,h,false)
 let half=Math.max(span*h/w,mode==='整机'?810:mode==='分解'?198:mode==='穿带'?92:mode==='胶面'?99:140)/2
 cam.top=half;cam.bottom=-half;cam.right=half*w/h;cam.left=-cam.right;cam.updateProjectionMatrix();draw()
}
function look(target,dir,s){
 span=s;cam.zoom=1;cam.position.copy(new T.Vector3(...dir).normalize().multiplyScalar(1200).add(target))
 ctrl.target.copy(target);ctrl.update();size()
}
function view(v){
 mode=v
 for(const b of $('cams').children)b.setAttribute('aria-pressed',b.innerText===v)
 $('lens').textContent=({整机:'橙色横线为估算重心 · 无桨',胶面:'紫色 AB 胶  /  绿色泡沫胶',穿带:'从机尾看 · 两条带各自闭合',俯视:'机头朝左 · 舱盖已隐藏',分解:'向上分解 · 实装按坐标',走线:'红色主线 · 青色平衡线 · 黄橙色控制线'})[v]||'单指旋转 · 双指缩放'
 if(!started)return
 const open=['合盖','整机'].includes(v)
 for(const [id,m] of Object.entries(objects)){
   const p=meta[id];let opacity=1
   m.position.set(0,0,0);m.visible=true
   if(v==='胶面')m.visible=/^W[0-3]$/.test(id)
   else if(v==='分解'||v==='穿带')m.visible=tray.includes(id)
   else if(v==='走线')m.visible=gear.includes(id)||['P0','PL','PR','BAT','F0','SL','SR','wireSL','wireSR'].includes(id)
   else if(v!=='整机')m.visible=mainIds.includes(id)||['P0','PL','PR','A','C','motor','wirePhase','hingeH','latch0','latch1'].includes(id)
   if(!open&&(p.group==='hatch'||id==='C'))m.visible=false
   if(v==='分解'||v==='胶面')m.position.copy(convert(p.explode))
   if(['SL','SR'].includes(id)&&!open)opacity=.18
   if(id==='A'&&v!=='整机')opacity=.44
   if(v==='整机'&&['H','C','SL','SR'].includes(id))opacity=.18
   if(v==='穿带'&&id==='BAT')opacity=.40
   m.material.opacity=opacity;m.material.depthWrite=opacity>.95;m.children[0].material.opacity=opacity<.5?.13:.36
 }
 glue.forEach(m=>m.visible=v==='胶面')
 marker.visible=v==='整机'
 let [focus,dir,s]=({整机:[[250,0,0],[.48,1,.94],1070],俯视:[[148,0,20],[0,1,.001],388],分解:[[143,0,73],[.51,.39,1],205],胶面:[[143,0,12],[.45,.67,1],152],穿带:[[140,0,21],[1,.12,.22],114],走线:[[144,0,14],[.04,.93,.56],339],合盖:[[130,0,14],[.13,.54,1],388]})[v]||[[139,0,18],[.24,.85,1],379]
 look(convert(focus),dir,s)
}
function part(id,zoom=false){
 if(!started){setinfo(id);return}
 if(!objects[id].visible){
   if(id==='H')view('合盖')
   else view(mainIds.includes(id)?'机舱':'整机')
 }
 setinfo(id)
 if(zoom){
   let p=meta[id],c=convert(p.center).add(objects[id].position)
   look(c,[.26,p.center[2]<0?-.9:.95,.8],Math.max(115,convert(p.bounds[1]).distanceTo(convert(p.bounds[0]))*1.6))
 }
}
$('parts').onchange=()=>part($('parts').value,true)
function show(n,scroll=false){
 step=n
 const [name,title,rows,ids,warn,v]=steps[n]
 $('title').textContent=title;$('tasks').innerHTML=rows.map(s=>'<li>'+s+'</li>').join('')
 $('chips').replaceChildren()
 for(const id of ids.split(' '))button('chips',id+' '+meta[id].name.split('（')[0],()=>{part(id,true);stage.scrollIntoView({block:'nearest'})}).dataset.id=id
 $('warning').textContent=warn
 Array.from($('steps').children).forEach((b,i)=>b.setAttribute('aria-pressed',n===i))
 $('prev').disabled=n===0;$('next').textContent=n===4?'回到定位':'下一步'
 view(v);setinfo(ids.split(' ')[0]);if(scroll&&innerWidth<=940)$('cams').scrollIntoView({block:'start'})
}
for(const c of cams)button('cams',c,()=>view(c))
steps.forEach(([s],i)=>button('steps','0'+(i+1),()=>show(i,true)).innerHTML='<small>0'+(i+1)+'</small>'+s)
$('prev').onclick=()=>show(Math.max(0,step-1),true);$('next').onclick=()=>show((step+1)%5,true)
show(0)
function compare(){
 const x=Number($('x').value),cg=(data.base_moment+165.8*(x-129))/data.base
 $('xread').textContent='X'+x
 $('out').textContent='重心 X'+cg.toFixed(1)+'　静裕度约 '+((217.3-cg)*100/406.34).toFixed(1)+'%'
 $('why').textContent=(x+53>=238?'电池已侵入接收机插针位置。':x+53>206?'后方接头、线弯和绑带都需要重排。':'原机外壳至电调约 '+(x-119)+' mm。')+' 此处只比力矩，滑块不表示可装或可飞范围。'
}
$('x').oninput=compare
for(const val of [129,143,180,200,240])button('presets','X'+val,()=>{$('x').value=val;compare()})
compare()
for(const [k,label] of ['前支点 X (mm)','后支点 X (mm)','前秤净重 (g)','后秤净重 (g)'].entries()){
 $('fields').insertAdjacentHTML('beforeend','<label>'+label+'<input type="number" min="0" inputmode="decimal" step="any" id="f'+k+'"></label>')
}
$('fields').oninput=()=>{
 let [a,b,f,r]=[0,1,2,3].map(i=>$('f'+i).valueAsNumber)
 $('cg').textContent=[a,b,f,r].every(Number.isFinite)&&b>a&&a>=0&&b<=525&&f>0&&r>0?'总重 '+(f+r).toFixed(1)+' g　实测重心 X'+((a*f+b*r)/(f+r)).toFixed(1):'前 X 应小于后 X，两秤净重须大于零。'
}
function fail(){ $('fallback').innerHTML='此设备未能加载 3D。<a href="DD01-M143-A4.pdf">查看四页图解</a>' }
try{
 scene=new T.Scene();cam=new T.OrthographicCamera(-1,1,1,-1,.5,3600)
 render=new T.WebGLRenderer({canvas:$('gl'),alpha:true,antialias:true});render.setPixelRatio(Math.min(2,devicePixelRatio))
 ctrl=new OrbitControls(cam,$('gl'));ctrl.addEventListener('change',draw)
 scene.add(new T.HemisphereLight(0xfffdf3,0xc6dcff,2.1))
 let lamp=new T.DirectionalLight(0xffffff,1.8);lamp.position.set(-240,670,350);scene.add(lamp)
 let g=new T.Group();scene.add(g)
 new GLTFLoader().parse(Uint8Array.from(atob(__GLB__),c=>c.charCodeAt(0)).buffer,'',model=>{
  model.scene.traverse(item=>{
   if(!item.isMesh)return
   const p=meta[item.name],geom=item.geometry.clone().scale(1000,1000,1000)
   geom.computeVertexNormals()
   let obj=new T.Mesh(geom,new T.MeshStandardMaterial({color:p.color,side:T.DoubleSide,transparent:true,roughness:.78}))
   obj.add(new T.LineSegments(new T.EdgesGeometry(geom,27),new T.LineBasicMaterial({color:0x1c3844,transparent:true,opacity:.32})))
   g.add(obj);objects[item.name]=obj
  })
  if(Object.keys(objects).length!==Object.keys(meta).length)throw Error('模型零件与索引不一致')
  marker=new T.Mesh(new T.BoxGeometry(5,3,480),new T.MeshBasicMaterial({color:0xff6921,transparent:true,opacity:.95,depthTest:false}))
  marker.position.set(data.cg,4,0);marker.renderOrder=10;scene.add(marker)
  for(let [x,a] of [[103,20],[143,32],[183,20]]){
   for(let [z,c] of [[11.58,0x8248c6],[8.40,0x008c76],[2.51,0x008c76]]){
    let m=new T.Mesh(new T.BoxGeometry(a,.14,35),new T.MeshBasicMaterial({color:c}))
    m.position.set(x,z,0);glue.push(m);scene.add(m)
   }
  }
  $('fallback').hidden=true;started=true;view(mode);setinfo(sel);new ResizeObserver(size).observe(stage)
  const ray=new T.Raycaster();let press
  $('gl').onpointerdown=e=>{press=[e.clientX,e.clientY]}
  $('gl').onclick=e=>{
    if(!press||Math.hypot(press[0]-e.clientX,press[1]-e.clientY)>5)return
    const r=stage.getBoundingClientRect()
    ray.setFromCamera(new T.Vector2((e.clientX-r.left)/r.width*2-1,1-2*(e.clientY-r.top)/r.height),cam)
    const obj=ray.intersectObjects(Object.values(objects).filter(o=>o.visible&&o.material.opacity>.3),false)[0]?.object
    if(obj)part(Object.keys(objects).find(id=>objects[id]===obj))
  }
 },fail)
}catch(err){fail()}
