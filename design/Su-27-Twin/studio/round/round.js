import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {airplane} from '../model.js';
import {fairing} from './fairing.js';
const $=s=>document.querySelector(s),canvas=$('canvas');
if(!canvas.getContext('webgl2',{alpha:true,antialias:true}))$('#error').hidden=false;
else launch();
function launch(){
 const r=new T.WebGLRenderer({canvas,antialias:true,alpha:true});
 r.setPixelRatio(Math.min(devicePixelRatio,2));
 const scene=new T.Scene(),cam=new T.OrthographicCamera(-500,500,500,-500,1,9000);
 cam.position.set(0,1500,3000);
 const orbit=new OrbitControls(cam,canvas);
 orbit.minZoom=.35;orbit.maxZoom=16;
 const m=airplane(),opt=fairing();
 m.update({spread:0,plane:1080,paint:true,hardware:true,spars:true,seams:false,disk:false,wheels:false,wire:false});
 scene.add(m.root,opt.top);
 const sky=new T.HemisphereLight(0xffffff,0xd5ebf7,1.86);
 const sun=new T.DirectionalLight(0xfff3e0,2.23),rear=new T.DirectionalLight(0xd1edff,1.16);
 sun.position.set(-550,1540,620);rear.position.set(440,-198,-335);
 sun.target.position.set(510,0,0);sun.castShadow=true;
 Object.assign(sun.shadow.camera,{left:-930,right:930,top:780,bottom:-780,near:10,far:3400});
 sun.shadow.camera.updateProjectionMatrix();sun.shadow.mapSize.set(2048,2048);
 sun.shadow.bias=-.00011;sun.shadow.normalBias=.4;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;
 const floor=new T.Mesh(new T.PlaneGeometry(5800,5800),new T.ShadowMaterial({opacity:.093,color:0x1d4752}));
 floor.receiveShadow=true;floor.rotation.x=-Math.PI/2;floor.position.y=-100;
 scene.add(floor,sky,sun,sun.target,rear);
 let mode=2,view=0,pending=false;
 function draw(){floor.visible=cam.position.y>650&&view===0;r.render(scene,cam)}
 function render(){if(!pending){pending=true;requestAnimationFrame(()=>{pending=false;draw()})}}
 orbit.addEventListener('change',render);
 function set(next,v){
  mode=next;view=v;
  if(view===4)mode=3;
  const spread=mode===3;
  opt.groups.forEach((g,i)=>{
   g.visible=mode>=2||mode===1&&i===0;
   g.position.set(...(spread?[[-125,0,0],[-12,83,0],[0,125,0],[15,90,0],[0,-76,0]][i]:[0,0,0]));
  });
  m.units.H.position.y=spread?125:0;
  $('#name').textContent=['原版  /  1160 mm','软套试配  /  1200 mm','曲面罩与鼻套  /  1200 mm','分离示意  /  前端可换'][mode];
  for(const [k,id] of [[mode,'modes'],[view,'views']])document.querySelectorAll('#'+id+' button').forEach((b,i)=>b.setAttribute('aria-pressed',i===k));
  fit();
 }
 function fit(){
  const w=canvas.clientWidth,h=canvas.clientHeight;r.setSize(w,h,false);
  const [xyz,center,vw,vh]=[
   [[-.62,.63,1],[615,26,0],1320,spreadView()?810:674],
   [[-.52,.43,1],[182,23,0],580,290],
   [[0,0,1],[560,29,0],1390,403],
   [[0,1,.0001],[560,0,0],1440,1045],
   [[.95,.55,1],[-109,0,0],232,150]][view];
  const mult=spreadView()&&view===1?1.48:spreadView()&&view!==4?1.14:1;
  const z=mult*Math.max(vh,vw*h/w)*.5;
  Object.assign(cam,{left:-z*w/h,right:z*w/h,top:z,bottom:-z,zoom:1});
  cam.updateProjectionMatrix();orbit.target.set(...center);
  cam.position.copy(orbit.target).addScaledVector(new T.Vector3(...xyz).normalize(),3700);
  orbit.update();render();
 }
 function spreadView(){return mode===3}
 document.querySelectorAll('#modes button').forEach((el,i)=>el.onclick=()=>set(i,view===4?1:view));
 document.querySelectorAll('#views button').forEach((el,i)=>el.onclick=()=>set(mode,i));
 set(2,0);new ResizeObserver(fit).observe($('main'));
 window.prototypeView=(i,j)=>{set(i,j);draw()};
}
