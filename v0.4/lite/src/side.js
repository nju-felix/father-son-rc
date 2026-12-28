import * as T from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
const $=q=>document.querySelector(q)
const steps=[
['整机','先认朝向，留出活动空间',
 ['机头朝上。左右舵机都放在主翼 A 的上表面，宽侧面朝下，输出轴指向各自翼尖，出线端朝机头。','先拆桨、断电、卸摇臂。把两只实物侧放，量平面、凸台、耳片和线根。试用纸片代替托板，不动主翼。'],
 '先确认两道带都能避开输出轴、线根和两耳。旧 B 版 D223.5 是直立机壳的定位值。'],
['分解','每侧切三个矩形',
 ['02 左托板、03 右托板各 24 × 40 × 3，椴木，沿机身 24。四条垫脚用 PP 余料，各 24 × 9 × 5。托板前后沿略磨圆。','图中绿色的两条垫脚沿内外边贴齐，留出宽 22、高 5 的通道。用通过木贴 PP 试验的泡沫胶粘合，等完全固化。'],
 '先取同批边料验证木贴 PP 与 PP 贴 PP。粘不住、整片揭开、压溃或扭曲都要停。'],
['定位','只在翼顶画两条粘接区',
 ['从 80 宽的鼻边中点沿中线向后量 X359，再向左右各量 D216.5。以此为托板和机壳中心试位，长 24 沿机身、宽 40 沿翼展。','前后边 X347–371，内条 D196.5–205.5、外条 D227.5–236.5。24 × 40 范围留白。试好杆线才取下舵机，将两条 PP 底面用合格泡沫胶贴裸翼。'],
 'RT 横杆轴线 X326，20 宽压带后缘 X336，至托板前边余 11。按实物校准。翼底不改，不打孔。'],
['穿带','扎带只绕托板和机壳',
 ['从机尾向机头，把两根细尼龙扎带的尖端穿过板下通道。向上翻，沿机壳顶部回到后上方锁头。每侧两根，先试 2.5 × 120。','从下看，橙色扎带在木板下面、两条绿色垫脚之间。两带分居安装耳两侧，不穿耳孔。别把线穿进带圈。'],
 '带子不绕主翼，也不勒 PP。沿机身走直，试位 D215.5、224.5。带宽、外壳和耳片不合就重排。'],
['绑紧','侧躺放稳，交替手收紧',
 ['底下用约 20 × 18 的薄舵机双面贴防侧滑，模型厚 0.3。贴实在硬壳平面，避开标签、螺孔和壳缝。两根扎带提供机械约束。','固化后装机，锁头留在后上方，剪平尾巴。画跨壳与托板的对齐记号。断电用手轻试前后、横向和扭转，再用同构试件验证预期载荷。'],
 '壳体滑动、变形、垫条起皮或绑带跳齿都停。不能靠继续勒紧解决。先试一侧，通过再镜像。'],
['走线','从机头侧引出，绕开碳杆',
 ['试位从 X347.5、D208.5 出线，留软弯，套软护套从 X326、D200 跨过横杆。把短纤维带横贴在护套上，两端落裸翼。','依次在 X313 / D157、300 / 105、288 / 52 试固定。X280 过侧壁。右 CH1、左 CH2、电调 CH3。长度不够才用 30 cm 直延长线，接头防脱。'],
 '两舵分通道，禁用 Y 线。按 S、＋、－核针脚。线根不进扎带、不卡壳，插头能抽换，不割主杆。'],
['拉杆','空载回中，再向上装单臂',
 ['拆桨，电机三相线分开绝缘。发射机先开，油门最低并锁定。用电调 BEC 供电，卸臂回中，拔电池再装单臂和中心钉。中立时臂近竖直，与拉杆近垂直。','按实际臂孔沿机身向后对线，试对 D232.5。舵角上孔对 X464，底座试放 X476–490，背板对夹。拉杆按实距做。'],
 '先小行程再全行程，检查回中及混控四角。拉杆不碰板、不蹭带。拉杆接好后重验舵向，拉升双上，右滚右上左下。']
]
let j=4,s=1,labeled=true,shot=false,art,cam,controls,renderer,scene,marks=[],W,H
const objects={},canvas=$('canvas'),stage=$('#stage')
function show(k,intro=false){
 j=k
 document.querySelectorAll('nav button').forEach((b,i)=>b.classList.toggle('on',i===j))
 const [,title,lines,check]=steps[j]
 $('#number').textContent='试装 '+(j+1)+' / 7　·　翼顶　·　尺寸 mm'
 $('h1').textContent=title
 $('#words').innerHTML='<ol>'+lines.map(x=>'<li>'+x+'</li>').join('')+'</ol><div class="test"><b>检查　</b>'+check+'</div>'
 $('#prev').textContent=j?'上一步':'看装好'
 $('#next').textContent=j===steps.length-1?'回整机':'下一步 · '+steps[j+1][0]
 $('#flip').textContent=s>0?'换看右侧':'换看左侧'
 $('#flip').hidden=!j
 if(intro){
  $('#number').textContent='S 方案　·　先看装好，再从整机开始'
  $('h1').textContent='主翼不开孔，双带绕托板'
  $('#words').innerHTML='<p>每侧一片椴木加两条 PP 边料。橙色扎带把侧躺的舵机锁在木板上，两条绿色垫脚把托板粘在翼顶。银灰色单臂回中后再装。</p><div class="test">先拿一只舵机在余料上试。两侧共少切 24 片木件。还需核实细尼龙扎带和薄双面贴，验载前保留 B 版。</div>'
  $('#prev').textContent='看分解'
  $('#next').textContent='从第 1 步开始'
  $('#prev').onclick=()=>go(1)
  $('#next').onclick=()=>go(0)
 }else{
  $('#next').onclick=()=>go((j+1)%steps.length)
  $('#prev').onclick=()=>go(j?j-1:4)
 }
 if(art)frame()
 if(!shot&&!intro)history.replaceState(null,'','#'+(j+1))
}
steps.forEach(([title],i)=>{let b=document.createElement('button');b.textContent=title;b.onclick=()=>show(i);$('nav').appendChild(b)})
const go=k=>{show(k);window.scrollTo(0,0)}
$('#flip').onclick=()=>{s*=-1;show(j,!location.hash)}
$('#labels').onclick=()=>{labeled=!labeled;$('#labels').textContent=labeled?'隐藏标注':'显示标注';draw()}
$('#reset').onclick=()=>show(j,!location.hash)
const initial=()=>Math.min(6,Math.max(0,(parseInt(location.hash.slice(1))||5)-1))
window.onhashchange=()=>show(initial(),!location.hash)
show(initial(),!location.hash)
function frame(){
 if(!art)return
 W=stage.clientWidth;H=stage.clientHeight
 renderer.setSize(W,H,false)
 const side=s>0?'L':'R',tag=s>0?'02':'03',sn=s>0?'51':'52'
 const part='footI footO deck film servo ear tieI tieO',middle=part+' arm wire_lead'
 const fs=[
 [[245,0,0],[0,1,0],920,610,'*',[['02 左托板',359,22,216.5],['03 右托板',359,22,-216.5],['机头 · X0',0,25,0]]],
 [[359,33,216.5],[-.62,.49,1],121,83,part,[[tag+' 托板 24×40',371,16,231],['PP 垫条 ×2',347,5,232],[sn+' MG90S',354,42,224],['双带',364,64,225]]],
 [[349,0,216.5],[0,1,0],102,76,'A RT mask footI footO',[['RT · X326',326,5,207],['内垫条',352,7,201],['外垫条',365,7,232]]],
 [[359,12,216.5],[-.68,-1,.58],86,54,part,[[tag+' 托板底面',369,7.5,208],['外垫条',354,3,232],['内穿两带',352,6.7,215.5]]],
 [[358,13,216.5],[-.83,.72,1.12],86,55,'A '+middle,[[sn+' 舵机',352,22.9,211],['扎带 ×2',367,26,224.5],['轴朝翼尖',353,17,233],[tag+' 托板',368,9,234]]],
 [[291,8,111],[0,1,0],300,165,'A RT RX SL SR '+middle,[['跨杆 D200',326,9,200],['过壁 X280',280,17,26.5],[s>0?'左 CH2':'右 CH1',231,11,-7*s]]],
 [[415,10,223],[0,.065,1],177,56,'A '+middle+' link horn back tape '+(s>0?'EL':'ER'),[['单臂向上',353,25,232.5],['拉杆',419,21,232.5],['上孔对铰线',464,18,232.5]]]
 ]
 let [c,r,w,h,keys,pts]=fs[j]
 const sign=j?s:1,keep=new Set(keys.split(' ').map(n=>objects[n]?n:n+side))
 for(const [name,m] of Object.entries(objects)){
  m.visible=!j||keep.has(name)
  m.position.copy(m.userData.home)
  if(j===1){
   m.position.y+=.001*(name.startsWith('tie')?40:name.startsWith('deck')?8:name.startsWith('film')?15:name.startsWith('foot')?0:24)
  }
 }
 marks=pts.map(([t,x,y,d])=>[t,new T.Vector3(x,y,d*sign)])
 const ratio=W/H,span=Math.max(w/ratio,h)*(shot?1.02:1.07)
 cam.left=-span*ratio/2;cam.right=-cam.left;cam.top=span/2;cam.bottom=-cam.top;cam.zoom=1
 cam.up.set(...(r[1]===1?[-1,0,0]:[0,1,0]))
 controls.target.set(c[0],c[1],c[2]*sign)
 cam.position.copy(controls.target).addScaledVector(new T.Vector3(r[0],r[1],r[2]*sign).normalize(),1500)
 cam.lookAt(controls.target);cam.updateProjectionMatrix();controls.update();draw()
}
function draw(){
 if(!art)return
 renderer.render(scene,cam)
 const ui=$('svg');ui.innerHTML=''
 if(!labeled)return
 const font=shot?23:W<570?11:14,bh=font*1.92
 const pts=marks.map(([t,p])=>{const v=p.clone().project(cam);return [t,(v.x+1)*W/2,(1-v.y)*H/2]}).filter(([,x,y])=>x>=0&&x<W&&y>=0&&y<H)
 const lines=[],boxes=[]
 for(const [t,x,y] of pts){
  const tw=[...t].reduce((n,ch)=>n+(ch.charCodeAt(0)>255?1:.58),1.4)*font
  const lx=x<W/2?7:W-7-tw
  let ly=8,cost=Infinity
  for(let a=7;a<H-bh-5;a+=4){
   const val=Math.abs(a+bh/2-y)+boxes.reduce((v,[i,b,w])=>v+((Math.abs(a-b)<bh+4&&i<lx+tw&&i+w>lx)?1000:0),0)+pts.reduce((v,[,i,b])=>v+((i>lx-10&&i<lx+tw+10&&b>a-12&&b<a+bh+12)?500:0),0)
   if(val<cost){ly=a;cost=val}
  }
  boxes.push([lx,ly,tw])
  lines.push('<path d="M'+x+' '+y+' L'+(lx+tw/2)+' '+(ly+bh/2)+'" stroke="#226960" stroke-width="'+font*.09+'"/><circle cx="'+x+'" cy="'+y+'" r="'+font*.29+'" fill="#ee722e" stroke="white"/>')
 }
 ui.innerHTML=lines.join('')+boxes.map(([x,y,w],i)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+bh+'" rx="5" fill="#10394a"/><text x="'+(x+w*.5)+'" y="'+(y+bh*.5)+'" fill="white" font-size="'+font+'" text-anchor="middle" dominant-baseline="central" font-weight="600">'+pts[i][0]+'</text>').join('')
}
function start(g){
 scene=new T.Scene()
 renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,preserveDrawingBuffer:true})
 renderer.setPixelRatio(Math.min(2,devicePixelRatio))
 cam=new T.OrthographicCamera(-1,1,1,-1,.1,4000)
 controls=new OrbitControls(cam,canvas);controls.minZoom=.35;controls.maxZoom=28
 scene.add(new T.HemisphereLight(0xffffff,0xe4f5ff,1.72))
 for(const p of [[-.7,1,.25,1.7],[.15,-.8,.2,.93]]){
  const sun=new T.DirectionalLight(0xfff8ed,p[3]);sun.position.set(...p.slice(0,3));scene.add(sun)
 }
 art=g.scene;art.scale.setScalar(1000);scene.add(art)
 const paints=[]
 art.traverse(m=>{
  if(!m.isMesh)return
  if(m.userData.paintOn){paints.push(m);return}
  objects[m.name]=m;m.userData.home=m.position.clone()
  if(!m.geometry.attributes.normal)m.geometry.computeVertexNormals()
  if(/^(servo|ear|tie|foot|deck|film|arm|link|mask)/.test(m.name))m.material.color.convertSRGBToLinear()
  if(!m.name.startsWith('wire'))m.add(new T.LineSegments(new T.EdgesGeometry(m.geometry,28),
   new T.LineBasicMaterial({color:0x133749,transparent:true,opacity:.32})))
 })
 for(const m of paints){
  m.material.depthWrite=false;m.material.polygonOffset=true;m.material.polygonOffsetFactor=-1;m.material.polygonOffsetUnits=-1
  objects[m.userData.paintOn].add(m)
 }
 $('#status').hidden=true;controls.addEventListener('change',draw)
 new ResizeObserver(frame).observe(stage);frame()
 window.plate=k=>{shot=true;document.body.classList.add('shot');s=1;show(k)}
 document.body.dataset.ready='yes'
}
new GLTFLoader().parseAsync(Uint8Array.from(atob(__GLB__),x=>x.charCodeAt(0)).buffer,'').then(start).catch(e=>{console.error(e);$('#status').innerHTML='<a href="DD01-S.pdf">当前浏览器无法显示 3D，查看安装图 ↗</a>'})
