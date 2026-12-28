import {fitPanel} from './fit.js'
import {byId} from './station-list.js'
// Local teaching views share the aircraft's camera, battery slider and hatch axis.
import * as T from 'three'
import {alarmGeometry,alarmParts,alarmFit,alarmIds,alarmNames,modes,modeNames,origin} from './alarm-spec.js'
const $=s=>document.getElementById(s), V=(x,y,z)=>new T.Vector3(x,z,-y)
const is=(s,...vals)=>vals.includes(s)
const sections={
 bay:['俯看固定舱壁','机头在 X0，往后量。先拆桨、断电，用纸盒代替电池和报警器。贴左壁试摆，避开右边 44 号托台。滑动电池后再转动舱盖，核实换电、拔头和走线空间。'],
 tray:['两片椴木做 L 形托架','余料厚度先量，图按 3 mm。背板 38 × 16 竖放，托板 38 × 23.5 横放，38 沿机身。两片底边齐平，托板的 38 × 3 窄面抵背板内侧。紫色处薄涂相容的环氧 AB 胶，夹成直角至完全固化。倒钝锐边。'],
 wall:['可拆固定 · 木托架贴左壁','背板朝 41 号固定左壁 SL。试用 38 × 16 的薄魔术贴，压合总厚暂按 1.5。先用同批 PP 和木料试背胶抗剥离。前后两端各用 10 宽可揭纤维带，贴背板内侧 5，绕端面后贴到左壁 8 作保险，勿粘舱盖或合页。不能可靠承载就停。'],
 lead:['四芯平衡线 · 全程留在舱内','假设电池前端偏左出线。先绕开橙色 XT60，从左上方越过两道电池绑带，沿左壁穿过两个可解线夹，再向内缓弯至平衡头。夹子中心 X130、176，线中心 Z38，距翼顶 35.5。两夹之间把余线向舱内平放成 U 形，留在绑带上方，不压进带下。用试过的可揭短带固定线夹背面，别盖住开口，线皮不涂胶。'],
 plug:['3S 平衡头 · 独立于接收机','白色四孔头只接兼容 3S 的报警器。核对实物说明和负极标识，再依次核对第 1、2、3 节抽头。图示为四个有效触点，不代表你手里的总针数、颜色或左右顺序。勿错位、反插或接入接收机。'],
 gap:['侧看电池后端 · 先量再粘','以电池壳长 106、高 27，顶面 Z32.5 为例。托板底 Z26，距翼顶 23.5。示例插头底 Z35.5，可越过电池尾端。若实际针排在下方、插头下垂或包胶较厚，按低位提示重排。']
}
const tips={
 tray:'薄绝缘垫 11 × 17 × 1 两片，贴在托板上方，前沿距板头分别 4、23。报警器背面绝缘。预留无元件的 5 宽防脱带位置，跨板包到托板底与背板内侧。托板上表面与盖底相距 16.5，复量元件、胶带、接头和垫层总高。',
 wall:'青色窄带跨过示例电路板的空白区，绝缘隔离后再限位，不能压焊点、蜂鸣孔、按键或显示窗。电路板不灌胶。试拆时先拔电，再解保险带，托住底板分离魔术贴，不直接扯泡沫。',
 lead:'图按每芯外径约 1、中心路径 156 试摆。先用细绳量两端位置，给接插、转弯另留余量，勿照图剪线。弯曲过紧、蹭盖或能甩动就重排。每次调电池都先断电、松夹，重排余线再锁。若确需延长，仅用核对过规格和逐芯线序的 3S 平衡直延长线，另验对插头空间。不可用舵机延长线或 Y 线。',
 plug:'上电由成人操作，主电源断开、拆桨。先确认显示 3 节且单节读数合理，异常立即断开。使用后单独拔下平衡头并保护触点。报警器只能辅助提醒，合盖复听并保留计时器。',
 gap:'3 mm 是试摆目标。拔掉主头和平衡头，打开两个线夹、挪开线束，松两道绑带后先把电池向前移离针脚再抬出。不要斜撬软包电芯。',
 bay:'先装 50 号接收机并试拔插线，再试托架。保留天线与接收机检修空间，反复检查抗剥离、侧向晃动、合盖听音和散热。实物齐全后复称整机、复核重心。'
}
const offsets={shelf:[0,12,-3],pads:[0,12,4],unit:[0,12,16],tie:[0,12,32],hook:[0,-9,0],tabs:[0,-3,0]}
export class Alarm {
 constructor(scene,api){
  this.api=api;this.group=new T.Group();scene.add(this.group)
  this.shifted=true;this.h=33;this.mode='bay';this.active=false;this.apart=false;this.lid=90
  $('alarmModes').innerHTML=modes.map((m,i)=>'<button data-am="'+m+'">'+modeNames[i]+'</button>').join('')
  $('alarmModes').onclick=e=>{if(e.target.dataset.am)this.choose(e.target.dataset.am)}
  $('alarmBack').onclick=api.home
  $('alarmPose').onclick=()=>{this.apart=!this.apart;this.update(true)}
  $('alarmTurn').onclick=()=>{this.flip=!this.flip;api.aim()}
  $('alarmBattery').oninput=e=>{$('bat').value=e.target.value;this.update(false)}
  $('alarmHeight').oninput=e=>{this.h=+e.target.value;this.update(false)}
  $('alarmLid').oninput=e=>{this.lid=+e.target.value;this.update(false)}
  for(const b of document.querySelectorAll('[data-ashift]'))b.onclick=()=>{this.shifted=b.dataset.ashift==='1';this.update(true)}
  for(const b of document.querySelectorAll('[data-ax]'))b.onclick=()=>{$('bat').value=b.dataset.ax;this.update(false)}
 }
 get x(){return origin(this.shifted)}
 get limit(){return alarmFit(this.b,this.shifted,this.h).limit}
 get b(){return +$('bat').value}
 get local(){return is(this.mode,'tray','wall','plug')}
 get hash(){return ['alarm',this.mode,this.shifted?'aft':'ref',this.b,this.apart?'apart':'join',this.lid,this.h].join('-')}
 get lidView(){return is(this.mode,'bay','gap')}
 open(mode='bay',place,bat,pose,lid,height){
  this.active=true
  if(+height>=28&&+height<=33)this.h=+height
  if(place)this.shifted=place!=='ref'
  if(+bat>=125&&+bat<=159)$('bat').value=bat
  this.lid=+lid>=0&&+lid<=90?+lid:90
  $('stage').classList.add('alarmScene')
  $('alarmPanel').hidden=false
  this.choose(mode,pose)
 }
 close(){
  this.active=false;$('stage').classList.remove('alarmScene');$('alarmPanel').hidden=true
 }
 choose(mode,pose){
  this.mode=modes.includes(mode)?mode:'bay'
  this.apart=pose?pose==='apart':this.local
  this.flip=false
  this.update(true)
 }
 update(reframe){
  const {x,b,mode:m,shifted,apart}=this
  const {gap,length,routed,limit,vertical,leading}=alarmFit(b,shifted,this.h)
  const [heading,detail]=sections[m]
  const i=({tray:1,wall:2,lead:3,plug:3,bay:0,gap:0})[m]
  const danger=b>limit
  const warning=gap<0?'托架与电池重叠 '+(-gap)+' mm':gap<3?'托架余量不足 3 mm':vertical<=0&&leading<=0?'平衡头碰电池':danger?'插头余量不足 3 mm':'壳尾至托板 '+gap+' mm'
  $('alarmBadge').textContent=(91+i)+'  '+modeNames[modes.indexOf(m)]+' · '+(this.local?(apart?'分解':'合拢'):'试摆')+'　'+warning
  $('alarmBadge').classList.toggle('alert',danger)
  $('alarmPose').hidden=!this.local
  $('alarmPose').textContent=apart?'合拢':'分开看'
  for(const t of $('alarmModes').children)t.setAttribute('aria-pressed',String(t.dataset.am===m))
  for(const t of document.querySelectorAll('[data-ashift]'))t.setAttribute('aria-pressed',String(+t.dataset.ashift===+shifted))
  $('alarmName').textContent=(91+i)+'  '+alarmNames[i]
  $('alarmFormula').textContent='托板 X'+x+'–'+(x+38)+'　·　插头 X'+(x-10)+'–'+x
  $('alarmControls').hidden=this.local
  $('alarmHeightRow').hidden=m!=='gap'
  $('alarmHeight').value=this.h;$('alarmHeightValue').textContent=this.h+' mm'
  $('alarmLidRow').hidden=!this.lidView
  $('alarmBattery').value=b;$('alarmBatValue').textContent='X'+b
  $('alarmLid').value=this.lid;$('alarmLidValue').textContent=this.lid+'°'
  $('alarmRead').classList.toggle('danger',danger)
  const readings={
   bay:'电池尾 X'+(b+53)+'，托架底距翼面 23.5，合盖后上余 3.5。',
   gap:'电池顶距翼面 30，插头底比它'+(vertical>=0?'高 '+vertical:'低 '+(-vertical))+'。'+(leading>=0?'前后相距 '+leading+'。':'前后投影重叠 '+(-leading)+'。'),
   tray:'背板 38 × 16、托板 38 × 23.5，各厚 3。紫色为木对木 AB 胶面。',
   wall:'SL 内面 → 薄魔术贴 → 背板。青色保险带包两端，距盖 3.5。',
   lead:'直走约 '+Math.round(length)+' mm，示例折线 '+Math.round(routed)+' mm，多出的约 '+Math.round(routed-length)+' mm 在两夹间留成缓弯。',
   plug:'电池四孔平衡头 → 报警器。主插头 XT60 仍接电调。插好后量插头最低点。'
  }
  $('alarmRead').textContent=(danger?'停止 · '+warning+'。':'')+readings[m]+(this.local?'':'按留 3 mm 试算，电池可试 X125–'+limit+'。')
  $('alarmHow').innerHTML='<h3>'+heading+'</h3><p>'+detail+'</p><p>'+tips[m]+'</p>'+
   '<div class="aNote">'+(shifted?'后移 9 mm，高位插头可试 X125–159。若插头底距翼面不足 33，先按 X149 止。托板部分位于第一道后通风窗下，第二道后窗留空。实测温升、气流和听音。':'原位置 X196–244 可避开两道后窗。原整块按低位 X140 止，示例插头抬高后可试到 X150。')+'</div>'+
   '<p class="unit">模型按整套约 48 × 28 × 16 占位。两端包带沿壁各伸出 8，托板下的防脱带另厚约 0.3。数码窗仅示意。插头、报警板、固定材料与线长均待实测，未定下料。线束随电池位置示意重新布线。默认质量未含报警器套件。</p>'
  $('alarmHow').insertAdjacentHTML('beforeend',fitPanel(byId[({tray:'BBtray',wall:'BBrail',plug:'BBlead',lead:'BBlead'})[m]||'BB']))
  this.api.refresh(this.lidView?this.lid:90)
  if(reframe){this.api.aim();$('panel').scrollTop=0}
 }
 offset(g){
  if(!this.active)return [0,0,0]
  if(this.mode==='tray'&&this.apart)return offsets[g]||[0,0,0]
  if(this.mode==='wall'&&this.apart)return g==='wall'?[0,0,0]:g==='hook'?[0,20,9]:g==='tabs'?[0,40,28]:[0,48,0]
  if(this.mode==='plug'&&this.apart&&is(g,'plug','wire'))return [-10,0,0]
  return [0,0,0]
 }
 build(){
  const key=this.b+'-'+this.shifted+'-'+this.h
  if(key===this.key)return
  this.key=key
  this.group.traverse(n=>{n.geometry?.dispose();n.material?.dispose()})
  this.group.clear()
  for(const p of alarmParts(this.b,this.shifted,this.h)){
   const g=alarmGeometry(T,p)
   const mesh=new T.Mesh(g,new T.MeshStandardMaterial({color:p.color,roughness:.65}))
   mesh.name=p.id;mesh.userData=p;this.group.add(mesh)
   if(p.shape==='box'&&is(p.group,'back','shelf','hook','pads','plug')){
    mesh.add(new T.LineSegments(new T.EdgesGeometry(g),new T.LineBasicMaterial({color:0x244452,transparent:true,opacity:.46})))
   }
  }
  const x=this.x
  for(const [g,y] of [['shelf',-19.57],['back',-19.42]]){
   const patch=new T.Mesh(new T.BoxGeometry(38,3,.14),new T.MeshBasicMaterial({color:0xa54cda}))
   patch.geometry.translate(x+19,27.5,-y);patch.userData={group:g,glue:true};this.group.add(patch)
  }
  const wall=new T.Mesh(new T.BoxGeometry(66,43,5),new T.MeshStandardMaterial({color:0xc2e4e1}))
  wall.geometry.translate(x+19,24,26.5);wall.userData={group:'wall'};this.group.add(wall)
 }
 pose(meshes,visible,explode,selected){
  this.group.visible=this.active||visible
  if(!this.group.visible)return
  this.build()
  const {mode:m,active,local,apart}=this
  const danger=this.b>this.limit
  for(const n of this.group.children){
   const {group:g,glue}=n.userData
   n.visible=g==='wall'?active&&m==='wall':glue?active&&m==='tray'&&apart:
    !active||!local|| (m==='plug'?!is(g,'guide','wall'):!is(g,'plug','guide','wire')&&!(m==='tray'&&g==='tabs'))
   n.position.copy(V(...this.offset(g)))
   if(!active&&explode)n.position.y+=55
   if(!active&&selected)n.visible=false
  }
  if(!active)return
  for(const n of meshes){
   const k=n.name
   if(local||n.userData.p.paint){n.visible=false;continue}
   n.visible=['BAT','SL','SR','H','RX','BF','BR','XT60','W0','W1','ESC','MF','MR','MRb','HR','HF','HRb','HFb'].includes(k)||/^(strap|pin)/.test(k)
   if(!n.visible)continue
   const fade=is(k,'H','SL','SR','W0','W1')||m==='gap'&&is(k,'HRb','HR','MR','BR','MRb')
   if(fade){n.material.transparent=true;n.material.opacity=k==='H'?.16:.19;n.material.depthWrite=false}
   if(k==='BAT')n.material.emissive.setHex(danger?0x871800:0)
  }
 }
 anchor(id){
  const x=this.x
  return V(...({BB:[x+30,-8,41],BBtray:[x+18,4,28],BBrail:[x+18,-22,36],BBlead:[150,-19,38]})[id])
 }
 aim(camera,orbit){
  const {x,mode:m,apart}=this
  const [target,eye,width,height]=({
   bay:[[x-17,-2,29],[.36,1,-.78],178,128],
   tray:[[x+19,0,apart?45:34],[.7,.68,-1],96,apart?85:62],
   wall:[[x+19,apart?7:-13,apart?34:28],[-1,1,-.76],apart?119:85,apart?102:72],
   lead:[[157,-1,27],[0,1,-.28],218,114],
   plug:[[x-3,-10,37],[-.75,.77,-.5],73,48],
   gap:[[x-9,0,27],[0,.001,-1],119,72]
  })[m]
  const dir=new T.Vector3(...eye).normalize().multiplyScalar(this.flip?-1800:1800)
  orbit.target.copy(V(...target));camera.position.copy(dir.add(orbit.target))
  camera.zoom=Math.min(camera.right*1.82/width,camera.top*1.27/height,24)
  camera.updateProjectionMatrix();camera.lookAt(orbit.target);orbit.update()
 }
 labels(project,w,h){
  const {x,b}=this
  const sets={
   bay:[['unit','91 低压报警器',x+31,-13,42],['back','93 左壁背板',x+4,-21,41],['shelf','92 横托板',x+30,4,28],['plug','94 平衡头',x-6,-12,this.h+8]],
   tray:[['unit','蜂鸣孔留空',x+31,-3,42],['tie','5 宽防脱带',x+22,-8,32],['shelf','托板 38×23.5',x+31,3,28],['back','背板 38×16',x+36,-19.5,29]],
   wall:[['tabs','两端包带',x+38,-21,38],['hook','魔术贴 1.5',x+3,-23,37],['shelf','托架底 Z26',x+29,2,26],['wall','41 固定左壁',x-10,-25,30]],
   lead:[['guide','线夹 X176',176,-20,40],['guide','线夹 X130',130,-20,40],['plug','四孔平衡头',x-5,-12,39],['wire','电池左前出线',b-53,-13,25]],
   plug:[['unit','四个有效触点',x-2,-12,this.h+5.5],['plug','白色四孔头',x-5,-12,this.h+8],['unit','插座朝机头',x+2,-12,34],['wire','四芯线',x-15,-14,38]],
   gap:[['shelf','托板前缘 X'+x,x,3,28],['plug','插头底 Z'+(this.h+2.5),x-7,-12,this.h+2.5],['unit','托架底 Z26',x+27,3,26],['bat','电池尾 X'+(b+53),b+53,14,25]]
  }
  const pts=sets[this.mode].map(([g,title,...xyz])=>({title,xy:project(V(...xyz).add(V(...this.offset(g))))}))
  return pts.map(({title,xy:[x,y]},i)=>{
   const up=i<2,other=pts[i^1].xy[0],left=Math.abs(x-other)<.01?i%2===0:x<other
   const X=left?67:w-67,Y=up?57:h-97
   if(x<0||y<0||x>w||y>h)return ''
   return '<g><path d="M'+x+' '+y+' L'+X+' '+Y+'" stroke="#315b6d" stroke-width="1.35"/><circle cx="'+x+'" cy="'+y+'" r="3.2" fill="#e5601b" stroke="white"/><rect x="'+(X-59)+'" y="'+(Y-12)+'" width="118" height="24" rx="5" fill="#10394a"/><text x="'+X+'" y="'+(Y+4)+'" font-size="12" text-anchor="middle" fill="white">'+title+'</text></g>'
  }).join('')
 }
}
