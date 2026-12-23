import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import {airplane,spec} from './model.js';
import {views,details} from './views.js';
const $=s=>document.querySelector(s), stage=$('#stage'),canvas=$('canvas');
const fmt=n=>String(n).padStart(2,'0'),V=(...arr)=>new T.Vector3(...arr);
$('#list').onclick=()=>$('#bom').showModal();
if(canvas.getContext('webgl2',{antialias:true,alpha:true,preserveDrawingBuffer:true})) start();
else $('#fallback').hidden=false;
function start(){
 const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true,preserveDrawingBuffer:true});
 renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.shadowMap.enabled=true;
 renderer.shadowMap.type=T.PCFSoftShadowMap;
 const scene=new T.Scene(), craft=airplane();
 scene.add(craft.root);
 const ambient=new T.HemisphereLight(0xfffcf5,0xd2e4ef,2.02);
 const sun=new T.DirectionalLight(0xfff6ea,2.07);
 sun.position.set(-120,1390,670);sun.target.position.set(590,0,0);sun.castShadow=true;
 Object.assign(sun.shadow.camera,{left:-990,right:990,top:880,bottom:-880,near:10,far:3500});
 sun.shadow.camera.updateProjectionMatrix();
 sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.00015;sun.shadow.normalBias=.48;
 const edgeLight=new T.DirectionalLight(0xc8e8ff,1.16);edgeLight.position.set(1.25,-.75,-1);
 scene.add(ambient,sun,sun.target,edgeLight);
 const ground=new T.Mesh(new T.PlaneGeometry(6000,6000),new T.ShadowMaterial({opacity:.095,color:0x234556}));
 ground.receiveShadow=true;ground.rotation.x=-Math.PI/2;scene.add(ground);
 const camera=new T.OrthographicCamera(-800,800,550,-550,1,13000);
 camera.position.set(0,4000,2000);
 const orbit=new OrbitControls(camera,canvas);orbit.enableDamping=false;orbit.screenSpacePanning=true;
 orbit.zoomSpeed=1.15;orbit.minZoom=.22;orbit.maxZoom=18;orbit.rotateSpeed=.74;
 let view=0,cfg={},selected='',frame=0;
 const keys={paint:'机械龙涂装',labels:'零件标注',hardware:'机载设备',spars:'碳棒加强',open:'移除舱盖',pan:'移除底板',seams:'接缝带',xray:'透视板材',disk:'桨盘范围',wire:'线束示意',wheels:'选装轮架',shadow:'投影'};
 const defaults={paint:true,labels:true,hardware:true,spars:true,open:false,pan:false,seams:false,xray:false,disk:false,wire:false,wheels:false,shadow:true,spread:0,plane:1080};
 function redraw(){
  if(frame)return;
  frame=requestAnimationFrame(()=>{frame=0;draw()});
 }
 function draw(){

  ground.visible=cfg.shadow&&camera.position.y>650&&!cfg.xray&&!views[view][7]&&cfg.spread<.02;
  ground.position.set(570,cfg.wheels?-126:-101,0);
  renderer.render(scene,camera);leaders();
  const mmPerPixel=(camera.right-camera.left)/(camera.zoom*stage.clientWidth);
  const length=[.5,1,2,5,10,20,50,100,200,500,1000,2000].filter(x=>x/mmPerPixel<Math.min(118,stage.clientWidth*.27)).pop()||.5;
  $('#mm').textContent=length+' mm';$('#bar').style.width=length/mmPerPixel+'px';
  $('#mode').textContent=(cfg.paint?'机械龙 05':'A / B / C 分板')+'　·　正交投影';
 }
 orbit.addEventListener('change',redraw);
 function fit(){
  const w=stage.clientWidth,h=stage.clientHeight,aspect=w/h;
  const dir=V(...views[view][2]).normalize(),right=V().crossVectors(camera.up,dir).normalize(),up=V().crossVectors(dir,right);
  let center=V(580,0,0),vw,vh;
  const focus=views[view][7];
  if(focus&&cfg.spread===0){
   center=V(...focus[0]);vw=focus[1];vh=focus[2];
  }else{
   let x0=1e6,x1=-1e6,y0=1e6,y1=-1e6;
   craft.root.updateMatrixWorld(true);const tmp=V();
   craft.root.traverseVisible(m=>{
    if(!m.isMesh)return;
    const v=m.geometry.attributes.position;
    for(let i=0;i<v.count;i++){
     tmp.fromBufferAttribute(v,i).applyMatrix4(m.matrixWorld).sub(center);
     const x=tmp.dot(right),y=tmp.dot(up);
     x0=Math.min(x,x0);x1=Math.max(x,x1);y0=Math.min(y,y0);y1=Math.max(y,y1);
    }
   });
   center.addScaledVector(right,(x0+x1)/2).addScaledVector(up,(y0+y1)/2);
   vw=(x1-x0)*(w<550?1.12:1.18);vh=(y1-y0)*(h<520?1.43:1.25);
  }
  const half=Math.max(vw/aspect,vh)/2;
  Object.assign(camera,{zoom:1,left:-half*aspect,right:half*aspect,top:half,bottom:-half});
  camera.position.copy(center).addScaledVector(dir,4200);camera.updateProjectionMatrix();
  orbit.target.copy(center);orbit.update();redraw();
 }
 function leaders(){
  const w=stage.clientWidth,h=stage.clientHeight;
  $('#pins').style.display=cfg.labels&&cfg.spread===0?'block':'none';
  let paths='';
  const placed=[];
  views[view][6].forEach(([id,txt,x,y,z,tx,ty],i)=>{
   const button=$('#pins').children[i];
   if(!button)return;
   const m=craft.units[id],pt=V(x,y,z).project(camera);
   let a=(pt.x+1)*w*.5,b=(1-pt.y)*h*.5;
   const yes=m.visible&&cfg.labels&&cfg.spread===0&&a>0&&a<w&&b>0&&b<h;
   button.hidden=!yes;
   if(!yes)return;
   const ww=button.offsetWidth/2+5;
   let cx=Math.max(ww,Math.min(w-ww,w*tx/100)),cy=Math.max(30,Math.min(h-65,h*ty/100));
   if(w<600)cy=Math.min(h-78,Math.max(cy,78));
   if(cy<72&&cx<198)cy=81;
   for(const [x0,y0,r] of placed)if(Math.abs(cx-x0)<ww+r&&Math.abs(cy-y0)<34)cy+=35;
   placed.push([cx,cy,ww]);
   button.style.left=cx+'px';button.style.top=cy+'px';
   paths+='<path d="M'+a+' '+b+' L'+cx+' '+cy+'"/><circle cx="'+a+'" cy="'+b+'" r="4"/>';
  });
  $('#links').innerHTML=paths;
 }
 function select(id){
  if(selected)craft.units[selected].traverse(o=>{if(o.isMesh&&o.saved){
   for(const m of [o.material].flat())m.dispose();
   o.material=o.saved;delete o.saved
  }});
  selected=id||'';$('#focus').hidden=!selected;
  if(!selected){redraw();return}
  const unit=craft.units[id];
  const info=details[id]||details[unit.userData.kind]||details[id.replace(/[0-9].*$/,'')];
  $('#focus strong').textContent=info?.[0]||unit.name;
  $('#focus p').textContent=info?.[1]||'对照纸样检查位置。';
  unit.traverse(o=>{
   if(!o.isMesh)return;
   o.saved=o.material;
   const tint=m=>{const q=m.clone();q.emissive?.setHex(0x853b0a);return q};
   o.material=Array.isArray(o.material)?o.material.map(tint):tint(o.material);
  });
  redraw();
 }
 function sync(){
  select(null);craft.update(cfg);
  for(const k in keys){
   const i=$('#'+k);
   i.checked=cfg[k];i.disabled=(['seams','wire','labels'].includes(k)&&cfg.spread>0)||(['wire','disk'].includes(k)&&!cfg.hardware);
  }
  $('#spread').value=cfg.spread*100;$('#spreadNum').textContent=Math.round(cfg.spread*100)+'%';
  $('#plane').value=cfg.plane;$('#sweep').hidden=!(cfg.disk&&cfg.hardware);
  const halfWidth=20-(cfg.plane-1040)*.1;
  $('#space').textContent=cfg.plane+' mm';
  const diff=spec.motorY-spec.diameter/2-halfWidth;
  const relation=Math.abs(diff)<.001?'俯视投影相切':(diff<0?'俯视单侧投影重叠 ':'俯视单侧相差 ')+Math.abs(diff).toFixed(1)+' mm';
  $('#gap').textContent='尾锥半宽 '+halfWidth.toFixed(1)+' mm，'+relation+'。仅移动桨盘作比较，不联动轴长。';
  $('#gap').style.color=diff<=.001?'#bc2910':'#925435';
  redraw();
 }
 function preset(i){
  view=i;cfg={...defaults,...views[i][3]};
  const [tab,name,,,intro,chips,pins]=views[i];
  $('#index').textContent='PROJECT D   /   '+fmt(i+1);
  $('#count').textContent='VIEW '+fmt(i+1)+'   /   12';$('#heading').textContent=name;
  $('#name').textContent=tab+'   ·   PP5 R2';$('#intro').textContent=intro;
  $('.chips').innerHTML=chips.split('|').map(s=>'<span>'+s+'</span>').join('');
  document.querySelectorAll('nav button').forEach((el,j)=>{el.classList.toggle('on',i===j);el.setAttribute('aria-pressed',i===j)});
  $('#pins').replaceChildren();
  for(const [id,label] of pins){
   const b=document.createElement('button');b.textContent=label;b.onclick=()=>select(id);$('#pins').append(b);
  }
  sync();fit();
 }
 views.forEach(([label],i)=>{
  if(i===6)$('nav').append(document.createElement('i'));
  const b=document.createElement('button');b.textContent=label;b.onclick=()=>preset(i);$('nav').append(b);
 });
 for(const [id,name] of Object.entries(keys)){
  const l=document.createElement('label'),el=document.createElement('input');
  el.type='checkbox';el.id=id;
  el.onchange=()=>{cfg[id]=el.checked;sync();if(id==='wheels'||id==='hardware')fit()};
  l.append(el,name);$('#layers').append(l);
 }
 $('#plane').oninput=e=>{cfg.plane=Number(e.target.value);sync()};
 $('#spread').oninput=e=>{
  const spread=Number(e.target.value)/100;
  if(spread>0 && views[view][7])preset(6);
  cfg.spread=spread;sync();fit();
 };
 $('#clear').onclick=()=>select(null);
 $('#home').onclick=fit;$('#reset').onclick=()=>preset(0);
 for(const [id,f] of [['#minus',.8],['#plus',1.25]])$(id).onclick=()=>{
  camera.zoom=T.MathUtils.clamp(camera.zoom*f,.22,18);camera.updateProjectionMatrix();redraw();
 };
 let startPos;
 canvas.addEventListener('pointerdown',e=>{startPos=[e.clientX,e.clientY]});
 canvas.addEventListener('pointerup',e=>{
  if(!startPos||Math.hypot(e.clientX-startPos[0],e.clientY-startPos[1])>5||e.button!==0)return;
  const rect=canvas.getBoundingClientRect(),ray=new T.Raycaster();
  ray.setFromCamera(new T.Vector2((e.clientX-rect.left)/rect.width*2-1,1-2*(e.clientY-rect.top)/rect.height),camera);
  const meshes=[];craft.root.traverseVisible(m=>{if(m.isMesh)meshes.push(m)});
  let obj=ray.intersectObjects(meshes,false)[0]?.object;
  while(obj&&!obj.userData.id)obj=obj.parent;
  select(obj?.userData.id);
 });
 function download(blob,name){
  const url=URL.createObjectURL(blob);const a=document.createElement('a');
  a.href=url;a.download='Su27-PP5-'+name;a.click();setTimeout(()=>URL.revokeObjectURL(url),30000);
 }
 $('#shot').onclick=()=>{draw();canvas.toBlob(blob=>download(blob,fmt(view+1)+'.png'))};
 async function saveGLB(){
  select(null);
  const clone=craft.root.clone();clone.scale.setScalar(.001);
  clone.traverse(o=>{if(o.isLine)o.visible=false});
  return new GLTFExporter().parseAsync(clone,{binary:true,onlyVisible:true,maxTextureSize:2048});
 }
 $('#glb').onclick=async()=>{
  const btn=$('#glb');btn.disabled=true;btn.textContent='导出中…';
  try{download(new Blob([await saveGLB()],{type:'model/gltf-binary'}),fmt(view+1)+'.glb')}
  catch(e){alert('导出未完成，请使用配套 GLB 文件。');console.error(e)}
  finally{btn.disabled=false;btn.textContent='导出 GLB ↓'}
 };
 function size(){renderer.setSize(stage.clientWidth,stage.clientHeight,false);fit()}
 preset(0);size();new ResizeObserver(size).observe(stage);
 // Deterministic stills and sanity checks for the bundled release.
 window.pp5={preset,views,select,saveGLB,draw,craft,camera,
  set(opts,refit=true){Object.assign(cfg,opts);sync();if(refit)fit();draw()}};
}
