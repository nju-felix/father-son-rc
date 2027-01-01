import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import data from './data.json'
const $=id=>document.getElementById(id),meta=data.parts
function button(holder,name,cb){
 const b=document.createElement('button')
 b.innerText=name;b.onclick=cb;$(holder).appendChild(b);return b
}
const repair=data.repair
const steps=data.steps||[
['分层','先看懂哪四颗能拆','拆换','N1 D2 N0 M1',['从机头往后依次是电机、金属十字架、浅色可换板 N1、深色固定底座 N0。','两层木板干贴。拆机头只卸最外侧的四颗青色螺栓 D2。中间四颗 D1 继续把电机架锁在 N1 上。','模型省略螺旋桨。拖动滑块看前板进出，切换「分解」看电机与螺丝。'],'先断电拆桨。滑块演示时隐藏已拔开的线束，真实拆装要从舱内逐根送线。'],
['检查','先查旧机身的木片','机身','PL PR UL UR VL VR',['取下电池，隔离撞伤的电池和桨夹。清掉松散残片，保留完好的木侧片、底板和碳杆连接板。','以主翼窄端定 X0。用直尺横靠机身端面，检查前移的最底板有没有凸出。核对原轴心高度及推力角。','量 PL、PR 内净距（图为 42），两边各贴 3 厚纸样试装，再量电调两侧余量。检查上盖能开合。'],'木纤维撕掉、分层、侧片松动、碳杆接头损伤或端面不齐，先停。不可用厚胶填平或擅自切短。'],
['下料','用三张余板做六件','分解','N0 N1 N2L N3L',['先按 100% 打印 A4 第 2 页，校正横竖标尺。两张各切 86 × 50，余料各出一个 20 × 12 直角撑。第三张切两片 34 × 41。','两板贴合，标好朝上和机右。先拿纸样核实两边套筒能伸入，再夹紧垫废板配钻四个外孔。','用真十字架描 N1 外孔。用实物量出轴尾、短钉头和电线的避让范围，再画 N0 的四个螺母避让孔。'],'外孔和孔间余料要逐项核实。内孔、线窗不能按示例直接钻。若孔相切、剩薄边、木板翘曲或孔边起毛分层，停下改图。'],
['胶面','把力分给两边的长木片','胶面','N2L N2R N3L N3R N0',['先全套干装。移开电装，用环氧 AB 胶把 N2 下段外侧贴在原 PL、PR 内侧，每边搭接 34 × 19。底边碰 PP 处用已试过的泡沫胶。','将 N0 背面贴到健全、同平面的木端和 N2 前端，木对木用 AB 胶。接触 PP 的地方用试过的泡沫胶。','上角撑水平放，20 边粘侧片，12 边粘底座，顶面齐平。按胶说明夹持、完全固化。'],'N0 正面与 N1 全面无胶，孔、线、螺纹和风道留白。胶带只临时定位，不能包住两板的拆缝。'],
['电机','分清三套螺钉','分解','D0 M1 D1 N1 D2 D3',['用原厂短螺钉 D0 从十字架背后拧到电机固定端。量深度，旋转外壳不能蹭线、蹭钉。','先给三相线编号，逐根穿过 N1，再用 D1 穿过十字架外孔及 N1，背面平垫加防松螺母。实测背面凸出量，确认 N0 套入后两板平贴。','D2 才是快拆用的外圈螺栓。先空装检查前后平垫、螺母、露丝与工具空间，穿线后再交叉紧固。'],'螺钉长度仅试算。不能用长 M3 穿进电机。木面压陷、螺纹未穿过锁紧圈或需硬拧才能贴合，都要返工。'],
['接线','一根一根穿，接头留在舱内','走线','W1 W2 W3 W4 ESC',['拆桨，电池离机。三对插头按原顺序标 A、B、C。先用护边和包好绝缘的最大插头试穿两板，不能靠挤。','已穿过 N1 的线，从前往后经机右线窗逐根穿过 N0。对齐四孔，检查板缝无夹线，再装 D2 和 D3。','三对分别套牢绝缘，走电调上方，固定在可触及处。线束避开电机转壳、螺纹、散热面与舱盖，留出拔插余量。'],'机右是从机尾看向机头时的右边。站在机头迎面看，线窗在你左手边。弯曲半径和线根朝向必须实物试穿。'],
['验收','拆一次，复称，再决定','整机','A BAT ESC H',['拆卸时先拔电池、卸桨，开盖解线夹，握绝缘套断开三相线。托住前板，交叉松四颗 D2，边向前抽边逐一送线。','检查孔边、木片与胶缝，装回后检查无松动。称齐全飞行配置，拆桨时补等效质量。翼底 X187、Y±100 两点轻托，测真实平衡位置。','检查撞后电池、电调、轴和桨夹，复核舵量、回中、失控保护。机尾看右打右上左下，拉杆两边同上。'],'X187 只作地面初调参考。未验证承载、振动、飞行配平或耐撞。掉桨原因未查清前不做带桨试车或飞行。']
]
const modes=repair?['分解','合装','胶面','走线','正面','机身','整机']:['拆换','合装','分解','胶面','走线','正面','机身','整机']
let scene,cam,renderer,ctrl,mode='拆换',num=0,ready=false,sel='N1',labels=true,W,H,span,amount=.9
const nodes={},contacts=[],pins=[],stage=$('stage'),vec=([x,y,z])=>new T.Vector3(x,z,-y),ids=Object.keys(meta)
const vis={
 '拆换':['M0 N1 N0','D2 D1 D3'],
 '合装':['M0 N1 H','D2 N0 A'],
 '分解':['M0 M1 N1 N0','M2 D1 D2 N2L'],
 '胶面':['N0 N3L N3R N2R','N2L PL PR'],
 '走线':['M0 W3 W4','N1 ESC XT60'],
 '正面':['M1 N1 D2','D1 D0'],
 '机身':['PR SR','UL PL SL'],
 '整机':['M0 H RT FR','A servoL K EL']
}
const anchor={N0:[-1,33,42],N1:[-5,31,42],M1:[-7,11,33],D2:[-8,-35,11],D3:[2,-35,11],D0:[-5,0,14],D1:[-10,-12.5,9.5],N2L:[14,-20,12],N2R:[14,20,28],M2:[-45,0,22],M0:[-29,0,33],H:[31,0,48],A:[38,-54,2.5],PL:[27,-23,10],PR:[27,23,14],SR:[55,26,31],SL:[54,-26,28],W1:[4,13,20],W2:[12,8,29],W3:[10,7,34],W4:[23,4,34],ESC:[48,-11,14],XT60:[51,-5,32]}
const nick={M0:'电机',M1:'金属十字架',M2:'电机轴',N0:'固定底座',N1:'可换板',D0:'短钉',D1:'锁架螺栓',D2:'拆装螺栓',D3:'后螺母',N2L:'左加长片',N2R:'右加长片',N3L:'左角撑',N3R:'右角撑',H:'舱盖',A:'主翼',PL:'左原侧片',PR:'右原侧片',UL:'原承座',SL:'左舱壁',SR:'右舱壁',W1:'黑相线',W2:'黄相线',W3:'红相线',W4:'三对插头',ESC:'电调',XT60:'主插头',RT:'上碳杆',FR:'折翼尖',servoL:'左舵机',EL:'左舵面',K:'尾鳍'}
if(repair){
 Object.assign(vis,{
 '合装':['M0 P0F H','D1 P0R A'],
 '分解':['M0 M1 P0F P0R','M2 D1 D4 D5'],
 '胶面':['P0F P0R PR','UL UR PL'],
 '走线':['M0 W3 W4','P0F ESC XT60'],
 '正面':['M1 P0F','D1 D0']})
 Object.assign(anchor,{P0F:[-5,19,41],P0R:[-2,-24,40],D4:[.3,12.5,9.5],D5:[2,-12.5,9.5],D1:[-9,-12.5,9.5]})
 Object.assign(nick,{UR:'右承座',UL:'左承座',P0F:'前层',P0R:'后层',D1:'穿板螺栓',D4:'平垫',D5:'螺母'})
}
for(const id of [...data.newids,...ids.filter(i=>!data.newids.includes(i))]){
 const opt=document.createElement('option');opt.value=id;opt.textContent=id+'　'+meta[id].name;$('parts').append(opt)
}
function select(id,zoom=false){
 sel=id;let p=meta[id];$('parts').value=id
 $('partName').textContent=id+'　'+p.name
 $('extent').textContent='装合位置　'+['X','Y','Z'].map((k,i)=>k+p.bounds[0][i]+' ~ '+p.bounds[1][i]).join('　')+' mm'+(p.mass?'　约 '+p.mass.toFixed(2)+' g':'')
 $('dim').textContent=p.dim;$('how').textContent=p.how
 for(const b of $('chips').children)b.classList.toggle('active',b.textContent===id)
 if(!ready)return
 if(zoom){
   if(/^W[1-4]$|^ESC$|^XT60$/.test(id))view('走线')
   else if(!data.newids.includes(id))view('整机')
   else if(!nodes[id].visible||nodes[id].material.opacity<.6)view('分解')
   const obj=nodes[id],d=Math.max(...p.bounds[0].map((x,i)=>p.bounds[1][i]-x))
   look(vec(p.center).add(obj.position),[-.84,.72,1.2],Math.max(d*1.9,72))
 }
 highlight()
}
function highlight(){
 if(!ready)return
 for(const [id,o] of Object.entries(nodes)){
   o.material.emissive.setHex(id===sel?0x442407:0)
   o.children[0].material.color.setHex(id===sel?0xb35a09:0x263c49)
   o.children[0].material.opacity=(id===sel?.78:.30)*o.material.opacity
 }
 draw()
}
function draw(){
 if(!ready||!W||!H)return
 renderer.render(scene,cam);let lines=''
 for(const row of [0,1]){
   const pts=pins.filter(a=>a.row===row).map(a=>{
    let xyz=(mode==='整机'&&a.id==='A')?[190,-125,2.5]:(mode==='合装'&&a.id==='N0')?[-1,-43,6]:anchor[a.id]||meta[a.id].center
    const pt=vec(xyz).add(nodes[a.id].position).project(cam)
    a.x=(pt.x+1)*W/2;a.y=(1-pt.y)*H/2;return a
   }).sort((a,b)=>a.x-b.x)
   pts.forEach((a,i)=>{
     const x=(i+.5)*W/pts.length,y=row?H-12-a.b.offsetHeight:12
     a.b.style.left=Math.max(1,Math.min(W-a.b.offsetWidth-1,x-a.b.offsetWidth/2))+'px';a.b.style.top=y+'px'
     a.b.classList.toggle('on',sel===a.id)
     const color=sel===a.id?'#cc611a':'#327477',u=row?y:y+a.b.offsetHeight
     if(a.x<0||a.x>W||a.y<0||a.y>H){a.b.style.visibility='hidden';return}
     a.b.style.visibility='visible'
     lines+='<polyline points="'+x+','+u+' '+x+','+(u+(row?-9:9))+' '+a.x+','+a.y+'" stroke="'+color+'" fill="none" stroke-width="1.2"/><circle cx="'+a.x+'" cy="'+a.y+'" r="3.8" fill="'+color+'" stroke="#fff" stroke-width="1.6"/>'
   })
 }
 $('lines').innerHTML=lines
}
function makePins(){
 pins.length=0;$('pins').replaceChildren();$('labels').classList.toggle('active',labels)
 if(!labels)return
 vis[mode].forEach((s,row)=>{
  let arr=s.split(' ').filter(k=>nodes[k].visible)
  const limit=W<365?2:W<610?3:W<820?4:6
  if(arr.length>limit)arr=arr.filter((k,i)=>!i||i===arr.length-1||k===sel||i<limit-1).slice(0,limit)
  arr.forEach(id=>{let b=button('pins','',()=>select(id));b.innerHTML='<b>'+id+'</b>'+nick[id];pins.push({b,id,row})})
 })
}
function size(){
 if(!ready)return
 W=stage.clientWidth;H=stage.clientHeight;renderer.setSize(W,H,false)
 const half=Math.max(span/2.95,span*H/(2*W))
 cam.top=half;cam.bottom=-half;cam.right=half*W/H;cam.left=-cam.right;cam.updateProjectionMatrix();makePins();draw()
}
function look(target,dir,s){
 span=s;cam.zoom=1;cam.position.copy(new T.Vector3(...dir).normalize().multiplyScalar(1500).add(target))
 ctrl.target.copy(target);ctrl.update();size()
}
function pose(){
 let a=amount
 for(const [k,o] of Object.entries(nodes)){
    const p=meta[k],n=data.newids.includes(k),wire=/^W[1-4]$/.test(k),orig='A PL PR UL UR VL VR SL SR H ESC XT60 B0 GL GR'.split(' ').includes(k)
    o.position.set(0,0,0);o.visible=mode==='整机'||n||orig
    let alpha=1
    if(mode==='拆换'){
      if(p.group==='module')o.position.x=-67*Math.max((a-.18)/.82,0)
      if(k==='D2')o.position.x=-67*Math.max((a-.18)/.82,0)-20*Math.min(a/.18,1)
      if(k==='D3')o.position.x=32*Math.min(a/.18,1)
      if(a&&wire)o.visible=false
      if(k==='SL'||k==='SR'||k==='H')alpha=.22
    }
    if(mode==='分解'){
      o.visible=n&&!wire;o.position.copy(vec(p.explode).multiplyScalar(a))
    }
    if(mode==='胶面'){
      o.visible='PL PR A UL UR P0F P0R N0 N2L N2R N3L N3R'.split(' ').includes(k)
      if(n)o.position.copy(vec(p.explode).multiplyScalar(a))
      if(k.startsWith('N2'))o.position.copy(vec([0,0,23*a]))
      if(k.startsWith('N3'))o.position.copy(vec([0,0,35*a]))
      if(k==='A')alpha=.2
    }
    if(mode==='正面')o.visible=['P0F','D2','N1','M1','D0','D1'].includes(k)
    if(mode==='机身')o.visible=orig&&!['H','ESC','XT60'].includes(k)
    if(mode==='走线'){
      o.visible=n||['ESC','XT60','wirePower','PL','PR'].includes(k)
      if(!wire&&!['ESC','XT60','wirePower','M0','M2','M3C'].includes(k))alpha=.16
    }
    o.material.opacity=alpha;o.material.transparent=alpha<1;o.material.depthWrite=alpha===1
    o.renderOrder=alpha<1?3:0
 }
 for(let [o,p] of contacts){o.visible=mode==='胶面';o.position.copy(vec(p.center)).add(nodes[p.parent].position)}
 makePins();highlight()
}
function view(m){
 mode=m
 for(let b of $('views').children)b.classList.toggle('active',b.textContent===m)
 $('info').innerHTML={'合装':'前拉布局 · 桨已拆下 · 拖动旋转，双指缩放，点编号看装法','拆换':'浅木色整组向前取下　·　断电拔线后只拆最外四颗青色螺栓','分解':'由左至右看装配关系 · 螺钉按组展示 · 省略电线','胶面':'<span id="gluekey">紫色　木与木用环氧 AB 胶　<i>绿色　PP 接触处用已试泡沫胶</i></span>','走线':'机尾视角 · 从右侧穿线，插头在电调上方 · 线弯仅示意','机身':'拆掉受损的 P0 · 检查端面和碳杆连接件 · 上盖及电装已隐藏','整机':'保留原主翼及四根碳杆 · 点击零件或在下方选择器定位','正面':'迎面看机头，左手侧是机右 · 内四孔按实物描点，切勿照图钻孔'}[m]
 if(!ready)return
 const cams={
  '拆换':[[-32,0,13],[-.68,.66,1.17],222,.93],
  '合装':[[5,0,13],[-1.5,.66,1.05],186,0],
  '分解':[[-70,0,22],[-.64,.64,1.34],282,1],
  '胶面':[[0,0,32],[1,.85,1.1],220,1],
  '走线':[[10,0,21],[.42,1.5,1.16],150,0],
  '正面':[[-5,0,19],[-1,0,0],130,0],
  '机身':[[18,0,10],[-1.48,.72,1],175,0],
  '整机':[[285,0,0],[-1,1.45,1.1],1330,0]
 }
 if(repair){
  cams['分解']=[[-59,0,22],[-.47,.46,1.32],255,1]
  cams['胶面']=[[-10,0,16],[.94,.64,1.18],183,1]
  cams['正面']=[[-5,0,19],[-1,0,0],118,0]
  if(m==='分解')$('info').textContent='分层示意 · 两片木板已粘合，检修时不分开 · 孔位待量'
  if(m==='机身')$('info').textContent='隐藏机头组件，核对旧木端与碳杆连接件'
  if(m==='胶面')$('info').textContent='紫色为木对木，绿色为木对 PP，胶种需实物核对'
 }
 let [target,dir,s,a]=cams[m];amount=a;$('spread').value=Math.round(a*100)
 pose();look(vec(target),dir,s)
}
const toView=()=>{if(innerWidth<=790)$('view').scrollIntoView()}
function step(i,scroll=true){
 num=i;let [name,title,mode,keys,tasks,caution]=steps[i]
 $('number').textContent='装配指南　0'+(i+1)+' / 0'+steps.length;$('title').textContent=title;$('chips').replaceChildren()
 const ks=keys.split(' ')
 for(let id of ks)button('chips',id,()=>{select(id,true);toView()})
 $('do').innerHTML=tasks.map(s=>'<li>'+s+'</li>').join('');$('caution').textContent=caution
 $('prev').disabled=!i;$('next').disabled=i===steps.length-1
 ;[...$('list').children].forEach((b,j)=>b.classList.toggle('active',j===i))
 view(mode);select(ks[0]);if(scroll)toView()
}
steps.forEach((s,i)=>button('list',s[0],()=>step(i)))
modes.forEach(m=>button('views',m,()=>view(m)))
$('next').onclick=()=>step(num+1);$('prev').onclick=()=>step(num-1)
$('parts').onchange=()=>select($('parts').value,true)
$('labels').onclick=()=>{if(!ready)return;labels=!labels;makePins();draw()}
$('reset').onclick=()=>{labels=true;view(mode)}
function spread(a){
 if(!ready)return
 if(!['拆换','胶面','分解'].includes(mode))view(repair?'分解':'拆换')
 amount=a;$('spread').value=a*100;pose()
}
$('spread').oninput=e=>spread(+e.target.value/100)
$('closed').onclick=()=>spread(0);$('open').onclick=()=>spread(1)
if(!repair){
const mark=(x,y,r)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="#183447"/>'
const holes=mark(0,0,9)+mark(19,0,3.4)+mark(-19,0,3.4)+mark(0,16,3.4)+mark(0,-16,3.4)
const plus='<path d="M-10 -46H10V-16Q10 -10 16 -10H46V10H16Q10 10 10 16V46H-10V16Q-10 10 -16 10H-46V-10H-16Q-10 -10 -10 -16Z" stroke="#607b86" stroke-width="1.4"/>'+holes+mark(0,-38,2.5)+mark(0,38,2.5)+mark(-38,0,2.5)+mark(38,0,2.5)
$('orig').innerHTML='<g transform="translate(110 57)"><rect x="-80" y="-47" width="160" height="94" rx="2" fill="#f3ca89" stroke="#b0864d"/>'+[1,-1].map(s=>mark(s*65,23,4)+mark(s*65,-23,4)).join('')+'<g transform="rotate(45)" fill="#b2c0c7">'+plus+'</g></g>'
$('wood').innerHTML='<g transform="translate(110 57) rotate(45)"><circle r="48" fill="#f6d6a2" stroke="#b88759"/>'+[0,90,180,270].map(r=>'<rect x="34" y="-6" width="17" height="12" transform="rotate('+r+')" fill="#f2f6f6"/>').join('')+'<g transform="rotate(-45)">'+holes+'</g></g>'
$('nylon').innerHTML='<g transform="translate(98 57)" fill="white">'+plus+'<path d="M-19 0V47H19V0 M0 -16H61V16H0" fill="none" stroke="#cb6220" stroke-width="1.3"/><g font-size="12" fill="#984214" font-weight="bold"><text x="26" y="50">19 mm</text><text x="65" y="4">16 mm</text></g></g>'
for(let k of ['nylon','orig','wood'])$(k+'Btn').onclick=()=>{step(4,false);select(k==='wood'?'N1':'M1');$('view').scrollIntoView()}
}
step(0,false)
function fail(e){console.error(e);$('notice').innerHTML='此浏览器未能启动三维显示。<a href="'+(repair?'../cg/DD01-CG187-A4.pdf':'./DD01-N86-A4.pdf')+'">打开图解</a>'}
try{
 renderer=new T.WebGLRenderer({canvas:$('gl'),antialias:true,alpha:true,preserveDrawingBuffer:true})
 renderer.setPixelRatio(Math.min(devicePixelRatio,2))
 scene=new T.Scene();cam=new T.OrthographicCamera(-1,1,1,-1,.5,4000)
 ctrl=new OrbitControls(cam,$('gl'));ctrl.enablePan=true;ctrl.minZoom=.2;ctrl.maxZoom=36;ctrl.addEventListener('change',draw)
 scene.add(new T.HemisphereLight(0xfffdf9,0xd9e8ff,1.87))
 let sun=new T.DirectionalLight(0xfff4de,2.06);sun.position.set(-2,4,3);scene.add(sun)
 let rim=new T.DirectionalLight(0xeef6ff,1.21);rim.position.set(3,1,-4);scene.add(rim)
 new GLTFLoader().parse(Uint8Array.from(atob(__GLB__),c=>c.charCodeAt(0)).buffer,'',model=>{
  model.scene.traverse(item=>{
   if(!item.isMesh)return
   const p=meta[item.name],geom=item.geometry.clone().scale(1000,1000,1000)
   let smooth=geom.toNonIndexed();smooth.computeVertexNormals()
   let obj=new T.Mesh(smooth,new T.MeshStandardMaterial({color:p.color,side:T.DoubleSide,roughness:.71}))
   obj.add(new T.LineSegments(new T.EdgesGeometry(geom,33),new T.LineBasicMaterial({transparent:true,opacity:.25})))
   scene.add(obj);nodes[item.name]=obj
  })
  for(const p of data.glues){
    const [x,y,z]=p.size,obj=new T.Mesh(new T.BoxGeometry(x,z,y),new T.MeshBasicMaterial({color:p.medium==='ab'?0x933bb4:0x009676}))
    contacts.push([obj,p]);scene.add(obj)
  }
  if(repair){
    // Two adjoining faces of the laminated plates. The geometry preserves the holes.
    for(const [k,dx] of [['P0F',.06],['P0R',-.06]]){
      const obj=new T.Mesh(nodes[k].geometry,new T.MeshBasicMaterial({color:0x933bb4}))
      contacts.push([obj,{parent:k,center:[dx,0,0]}]);scene.add(obj)
    }
  }
  if(Object.keys(nodes).length!==ids.length)throw Error('三维零件缺项')
  $('notice').hidden=true;ready=true;step(num,false);new ResizeObserver(size).observe(stage)
  let press
  $('gl').onpointerdown=e=>{press=[e.clientX,e.clientY]}
  $('gl').onclick=e=>{
   if(!press||Math.hypot(press[0]-e.clientX,press[1]-e.clientY)>5)return
   const r=stage.getBoundingClientRect(),ray=new T.Raycaster()
   ray.setFromCamera(new T.Vector2((e.clientX-r.left)/r.width*2-1,1-2*(e.clientY-r.top)/r.height),cam)
   const obj=ray.intersectObjects(Object.values(nodes).filter(o=>o.visible&&o.material.opacity>.25),false)[0]?.object
   if(obj)select(ids.find(id=>nodes[id]===obj))
  }
 },fail)
}catch(err){fail(err)}
