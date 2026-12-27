import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {skin,belly,tail,cockpit,glass,roof,art} from './paint.js';
export const spec=__PP5__;
const V=(...p)=>new T.Vector3(...p), rad=Math.PI/180;
const ink=0x162632, carbon=0x1f333e,steel=0xa5b7bc,gold=0xe9a13a,orange=0xff601b,teal=0x05776e;
const boardColor={A:0x96dcd2,B:0x9dbceb,C:0xffcc87};
export function airplane(){
 const root=new T.Group();root.name='Project D • Su-27 Twin • R2';
 const units={},panels=[],parts={},paints=new Map();
 function mat(color,metalness=0,roughness=.58,extra={}){
  return new T.MeshStandardMaterial({color,metalness,roughness,...extra});
 }
 const materialCache=new Map();
 function basic(color){
  if(typeof color!=='number')return color;
  if(!materialCache.has(color))materialCache.set(color,mat(color,[gold,steel].includes(color)?.52:.08,.43));
  return materialCache.get(color);
 }
 function group(parent,name,xyz=[0,0,0]){
  const g=new T.Group();g.name=name;g.position.set(...xyz);parent.add(g);return g;
 }
 function unit(id,title,shift,kind='base',xyz){
  const g=group(root,id+' '+title,xyz);units[id]=g;
  g.userData={id,kind,base:g.position.toArray(),shift};return g;
 }
 function mesh(g,geo,color,xyz=[0,0,0],name=''){
  const m=new T.Mesh(geo,Array.isArray(color)?color:basic(color));m.name=name||g.name;
  m.position.set(...xyz);m.castShadow=m.receiveShadow=true;g.add(m);return m;
 }
 function box(g,center,dims,color,r=0,name){
  const geo=r?new RoundedBoxGeometry(...dims,2,r):new T.BoxGeometry(...dims);
  return mesh(g,geo,color,center,name);
 }
 function rod(g,a,b,r,color,rb=r,n=14){
  const dir=V(...b).sub(V(...a)),pt=V(...a).lerp(V(...b),.5);
  const m=mesh(g,new T.CylinderGeometry(rb,r,dir.length(),n),color,pt.toArray());
  m.quaternion.setFromUnitVectors(V(0,1,0),dir.normalize());return m;
 }
 function wire(g,ps,r,color){
  const curve=new T.CatmullRomCurve3(ps.map(p=>V(...p)),false,'centripetal');
  return mesh(g,new T.TubeGeometry(curve,Math.max(14,ps.length*4),r,7),color);
 }
 function panel(g,name,pts,plane,start,uv,texture,code='C',solid=teal,back=null){
  // The 2D flat coordinates become either X,Z (top) or X,Y (standing).
  const vert=plane==='V';
  const shape=new T.Shape(pts.map(([a,b])=>new T.Vector2(a,vert?b:-b)));
  const geo=new T.ExtrudeGeometry(shape,{depth:5,bevelEnabled:false,steps:1});
  if(!geo.groups[0].count)throw new Error(name+" missing panel caps");
  if(!vert)geo.rotateX(-Math.PI/2);
  const pos=geo.attributes.position;
  for(let i=0;i<pos.count;i++){
   const [u,v]=uv(pos.getX(i),vert?pos.getY(i):pos.getZ(i));geo.attributes.uv.setXY(i,u,1-v);
  }
  if(texture&&!paints.has(texture))paints.set(texture,mat(0xffffff,.12,.38,{map:texture}));
  const front=texture?paints.get(texture):basic(solid);
  const paint=[front,basic(0x174452)],bare=[basic(boardColor[code]),basic(0xf4f1e9)];
  if(back){
   // ExtrudeGeometry emits back cap first, then front cap and sides.
   const cap=geo.groups[0].count/2;
   geo.groups[0].count=cap;geo.groups[0].materialIndex=2;
   geo.addGroup(cap,cap,0);
   if(!paints.has(back))paints.set(back,mat(0xffffff,.1,.44,{map:back}));
   paint.push(paints.get(back));bare.push(bare[0]);
  }
  const m=mesh(g,geo,paint,vert?[0,0,start]:[0,start,0],name);
  const edge=new T.LineSegments(new T.EdgesGeometry(geo,25),new T.LineBasicMaterial({color:0x173747,transparent:true,opacity:.62}));
  m.add(edge);edge.name='outline';panels.push({m,paint,bare,code});parts[name]=m;
  return m;
 }
 function rect(a,b,w,h){return [[a,b],[a+w,b],[a+w,b+h],[a,b+h]]}
 const plan=skin(),lower=belly(),finFront=tail(false),finBack=tail(true),planUV=(x,z)=>[x/spec.length,.5+z/spec.span];
 const nose=unit('N','机头',[-155,0,0]);
 panel(nose,'N',spec.nose,'H',-2.5,planUV,plan,'C',teal,lower);
 const spineTex=cockpit(),lidTex=glass(),kTex=roof();
 // End plates are between the two walls. The roof rotates about its bottom front edge.
 for(const [id,x,h,dx] of [['E1',140,52,-92],['E2',755,25,86]]){
  const g=unit(id,'座舱端板',[dx,64,0],'shell');
  panel(g,id,rect(-29,2.5,58,h),'V',-x-5,()=>[0,0],null,'C',0x08434e);
  g.rotation.y=-Math.PI/2;
 }
 const lid=unit('H','活动盖',[0,258,0],'lid');
 panel(lid,'H',rect(140,-34,240,68),'H',54.5,(x,z)=>[(x-140)/240,z/68+.5],lidTex);
 const k=unit('K','后盖',[0,174,0],'roof',[380,54.5,0]);k.rotation.z=-Math.atan2(27,380);
 panel(k,'K',rect(0,-34,381,68),'H',0,(x,z)=>[x/381,.5+z/68],kTex);
 const seam=unit('J','J0 / J1 拼接带',[0,20,0],'joint');
 const tape=mat(0xffbe46,0,.6,{transparent:true,opacity:.64,depthWrite:false});
 function stripe(g,a,b,width,y,col){
  const len=Math.hypot(b[0]-a[0],b[1]-a[1]);
  const m=box(g,[(a[0]+b[0])/2,y,(a[1]+b[1])/2],[len,.21,width],col);
  m.rotation.y=-Math.atan2(b[1]-a[1],b[0]-a[0]);return m;
 }
 for(const y of [2.69,-2.69]){
  stripe(seam,[455,0],[1140,0],20,y,tape);
  for(const s of [1,-1]){
   const pts=spec.joint.map(([x,z])=>[x,s*z]);
   for(let i=0;i<pts.length-1;i++)stripe(seam,pts[i],pts[i+1],20,y,tape);
  }
 }
 const spar=unit('G1','跨中线主杆',[0,50,0],'spar');
 rod(spar,[680,4,-400],[680,4,400],1.5,carbon);
 for(const s of [1,-1]){
  const side=s>0?'A':'B',n=s>0?1:2;
  const wing=unit(side,'W 翼身',[36,0,125*s]);
  for(const [key,id] of [['wing','W'],['ail','AIL'],['elev','ELE']])
   panel(wing,id+'-'+side,spec[key].map(([x,z])=>[x,s*z]),'H',-2.5,planUV,plan,side,teal,lower);
  for(const [x,z,X,Z] of spec.axes)stripe(wing,[x,z*s],[X,Z*s],2.1,2.64,ink);
  const fin=unit('F'+n,'垂尾',[75,157,s*125],'fin',[740,2.5,125*s]);
  fin.rotation.x=s*8*rad;

  for(const [key,id] of [['fin','F'],['rudder','RUD']])
   panel(fin,id+'-'+side,spec[key].map(([x,y])=>[x,168-y]),'V',-2.5,(x,y)=>[x/270,1-y/168],finFront,side,teal,finBack);
  box(fin,[207,84,0],[1.7,168,5.25],ink);
  const wall=unit('S'+n,'座舱侧壁',[0,89,105*s],'shell');
  panel(wall,'S'+n,spec.wall.map(([x,v])=>[x+140,54.5-v]),'V',31.5*s-2.5,
    (x,y)=>[(x-140)/620,(54.5-y)/52],spineTex);
  const duct=unit('D'+n,'进气道侧壁',[0,-73,58*s],'duct');
  for(let j=0;j<2;j++){
   const mid=(j?116.5:73.5)*s;
   panel(duct,'D'+(j+2*n-1),rect(410,-45.5,630,43),'V',mid-2.5,()=>[0,0],null,'C',0x0c5661);
   const z=mid+(j?2.6:-2.6)*s;
   box(duct,[725,-35,z],[628,5,.2],orange);
   for(let i=0;i<6;i++)box(duct,[456+12*i,-19,z],[5,19,.24],ink).rotation.z=-.38;
  }
  const pan=unit('P'+n,'进气道底板',[0,-163,s*98],'floor');
  panel(pan,'D'+(n+4),rect(410,95*s-24,630,48),'H',-50.5,()=>[0,0],null,'C',0x103844);
  box(pan,[725,-50.65,95*s],[628,.25,19],0x486573);
  const longeron=unit('G2'+side,'纵向杆',[0,-27,46*s],'spar');
  rod(longeron,[330,-4,85*s],[1040,-4,85*s],1.5,carbon);
  const g3=unit('G3'+side,'平尾杆',[36,28,125*s],'spar');
  const [[x,z],[X,Z]]=spec.guides[2];
  rod(g3,[x,4,s*z],[X,4,s*Z],1.5,carbon);
 }
 function sticker(g,xyz,w,h,bg,text,sz=17,fg='#ffffff'){
  const tex=art(w*4,h*4,(c,p,r,t)=>{r(0,0,w*4,h*4,bg);t(text,4,2*h+sz*.35,sz,fg)},2);
  const m=mesh(g,new T.PlaneGeometry(w,h),mat(0xffffff,0,.5,{map:tex,side:T.DoubleSide}),xyz);
  m.rotation.x=-Math.PI/2;return m;
 }
 const radio=unit('RX','iA6B 接收机',[10,118,-20],'gear');
 box(radio,[334,10,0],[48,15,27],ink,1.8);
 sticker(radio,[338,17.6,0],34,21,'#163444','iA6B',40);
 for(let i=-2;i<=3;i++)for(let j=0;j<3;j++)box(radio,[308,6+j*4,i*3.5],[7,1,1],gold);
 for(let i of [-1,1])wire(radio,[[355,9,i*7],[370,12,i*15],[406,9,i*22],[488,6,i*20]],.75,ink);
 const bat=unit('BAT','格氏 3S 2200',[0,134,0],'gear');
 box(bat,[216,17,0],[106,27,35],0x232832,3);
 box(bat,[216,3,0],[99,1,29],ink);
 for(let i=0;i<3;i++)box(bat,[216,8.5+i*8.7,0],[104,6,35.7],0x455262,2.4);
 sticker(bat,[216,30.65,0],73,30,'#1f3341','2200',72);
 sticker(bat,[216,30.78,11],65,6,'#b6ed50','3S    11.1V    30C',20,'#183331');
 for(let x of [176,256]){box(bat,[x,17.7,0],[10,29.6,38.5],0x13191f,1);box(bat,[x,33,0],[11,2,12],0x70787b,.5)}
 for(let i of [-1,1]){
  wire(bat,[[269,15,6*i],[278,15,7*i],[284,20,4*i],[291,21,4*i]],1.7,i>0?0xd53325:ink);
  box(bat,[294,21,i*3.8],[10,8,8],0xffbc21,1.2);
  rod(bat,[298,21,i*3.8],[300,21,i*3.8],2,gold);
 }
 const loom=unit('LOOM','示意路径',[0,34,0],'wire');
 for(const s of [1,-1]){
  for(let i of [-1,1])wire(loom,[[300,21,i*3.8],[324,25,15*s+i*2],[383,12,22*s+i*2],[403,-15,s*66+i*2],[435,-21,s*95+i*3]],1.35,i>0?0xd92d26:ink);
  const esc=unit('ESC'+s,'好盈 30A V2',[0,-108,s*24],'esc');
  box(esc,[467,-25,s*95],[58,16,26],ink,2);
  sticker(esc,[467,-33.1,s*95],54,23,'#bd2420','30A   V2',36).rotation.x=Math.PI/2;
  for(let j=-1;j<2;j++){
   const z=s*95+6*j;
   rod(esc,[501,-24,z],[514,-24,z],2.1,gold);
   rod(esc,[496,-24,z],[501,-24,z],1.4,ink);
   wire(loom,[[514,-24,z],[563,-25,z],[750,-28,z],[980,-28,z],[1036,-21,z]],1.35,[0xe03b26,ink,0xffbd42][j+1]);
  }
 }
 // MG90S, arm, steel link and horn in local panel coordinates.
 function servo(g,end){
  box(g,[0,11.6,0],[23,23,12],0x203348,1.3);
  box(g,[0,16.6,0],[32,2,12],ink,.5);
  for(let x of [-13.5,13.5])rod(g,[x,17.6,0],[x,18.5,0],1.35,steel);
  rod(g,[5,22,0],[5,25,0],5.65,ink);rod(g,[5,25,0],[5,27,0],2.55,gold);
  box(g,[5,27.7,5],[4,1.6,15],0xe1eeec,.65);
  rod(g,[5,28,0],[5,29,0],1.55,steel);
  box(g,[end,1,10],[15,2,9],0xe5e9ec,.8);
  box(g,[end,9,10],[5,16,2],0xe5e9ec,1);
  rod(g,[5,28,10],[end,15,10],.76,steel);
  rod(g,[end-3,15.5,10],[end+2,14.9,10],1.65,gold);
 }
 function blade(g,s,sign){
  // Twisted mirrored blade sections, no implied pitch calibration.
  const pos=[],idx=[],n=12;
  const stations=[[4,3,0],[10,4,0],[22,7,1],[43,8.3,2],[60,7.8,2],[71,5.4,0],[75,3,-1],[76.2,.25,-3]];
  stations.forEach(([r,w,offset],i)=>{
   const angle=s*(.82-r*.007);
   for(let j=0;j<n;j++){
    const a=2*Math.PI*j/n,u=w*Math.cos(a),v=(1.65-r*.015)*Math.sin(a);
    pos.push(Math.sin(angle)*u+v*Math.cos(angle),sign*r,sign*(Math.cos(angle)*u-v*Math.sin(angle)+s*offset));
    const k=i*n+j,l=i*n+(j+1)%n;
    if(i)idx.push(k-n,k,l,k-n,l,l-n);
   }
  });
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
  geo.setIndex(idx);geo.computeVertexNormals();
  mesh(g,geo,mat(0x1e2b35,.12,.42,{side:T.DoubleSide}));
 }
 for(const s of [1,-1]){
  const n=s>0?1:2;
  const a=unit('AL'+n,'副翼 MG90S',[36,45,125*s],'servo',[714,2.5,275*s]);
  const e=unit('EL'+n,'升降 MG90S',[36,45,125*s],'servo',[908,2.5,204*s]);
  a.scale.z=e.scale.z=s;servo(a,75);servo(e,57);
  const r=unit('RU'+n,'方向 MG90S',[75,157,s*183],'servo',[740,2.5,125*s]);
  r.rotation.x=s*8*rad;
  const mount=group(r,'方向拉杆',[139,62,s*2.5]);mount.rotation.x=s*Math.PI/2;
  servo(mount,93);
  const drive=unit('M'+n,'A2208 1800KV',[178,-16,s*96],'motor',[1040,-24,s*spec.motorY]);
  box(drive,[1.5,0,0],[3,40,40],0xc48a54,.55,'椴木座占位');
  for(let a of [-.785,.785])box(drive,[4,0,0],[2,39,6],steel,.6).rotation.x=a;
  for(const y of [-12,12])for(const z of [-12,12])rod(drive,[5,y,z],[7,y,z],1.85,ink);
  rod(drive,[4,0,0],[10,0,0],11,steel,11,32);
  rod(drive,[10,0,0],[18,0,0],12,ink,12,32);
  for(let i=0;i<12;i++){
   const a=i*Math.PI/6;
   rod(drive,[10,11.8*Math.sin(a),11.8*Math.cos(a)],[16,11.8*Math.sin(a),11.8*Math.cos(a)],1.5,0xb35420);
   box(drive,[26,14.1*Math.sin(a),14.1*Math.cos(a)],[8,2.5,.5],ink).rotation.x=-a;
  }
  rod(drive,[15,0,0],[31,0,0],14.2,gold,14.2,40);
  rod(drive,[31,0,0],[34,0,0],14.2,orange,9,40);
  rod(drive,[34,0,0],[40,0,0],5.2,steel);
  const prop=unit('PR'+n,'6040 '+(s===1?'A':'B'),[214,-16,96*s],'prop',[1080,-24,s*spec.motorY]);
  rod(prop,[-3.8,0,0],[3.8,0,0],8,ink);rod(prop,[3.8,0,0],[10,0,0],6,steel,2,10);
  prop.rotation.x=s*.56;blade(prop,s,-1);blade(prop,s,1);
  const disk=unit('DISC'+n,'桨盘',[214,-16,96*s],'disk',[1080,-24,s*spec.motorY]);
  const radius=spec.diameter/2;
  const circle=mesh(disk,new T.CircleGeometry(radius,80),mat(orange,0,.42,{side:T.DoubleSide,transparent:true,opacity:.19,depthWrite:false}));
  circle.rotation.y=Math.PI/2;circle.castShadow=false;
  mesh(disk,new T.TorusGeometry(radius,.8,8,96),orange).rotation.y=Math.PI/2;
 }
 const gear=unit('WHEELS','可选钢丝起落架',[0,-180,0],'wheels');
 for(const [x,z,baseZ] of [[258,0,0],[634,171,135],[634,-171,-135]]){
  box(gear,[x,-4.5,baseZ],[35,4,24],0xbb8958);
  rod(gear,[x,-6,baseZ],[x+22,-103,z],1.9,steel);
  rod(gear,[x+22,-103,z-10],[x+22,-103,z+10],2,steel);
  mesh(gear,new T.TorusGeometry(16,6,12,32),ink,[x+22,-103,z]);
  rod(gear,[x+22,-103,z-4],[x+22,-103,z+4],11,steel,11,32);
 }
 function update(cfg){
  for(const {m,paint,bare} of panels){
   m.material=cfg.paint?paint:bare;
   if(cfg.xray){
    if(!m.ghost)m.ghost=bare.map(x=>{const t=x.clone();t.transparent=true;t.opacity=.23;t.depthWrite=false;t.side=T.DoubleSide;return t});
    m.material=m.ghost;
   }
   m.castShadow=!cfg.xray;
  }
  for(const [id,g] of Object.entries(units)){
   const {base,shift,kind}=g.userData;
   g.position.fromArray(base).addScaledVector(V(...shift),cfg.spread);
   g.visible=true;
   if(kind==='lid'||kind==='roof')g.visible=!cfg.open;
   if(kind==='floor')g.visible=!cfg.pan;
   if(kind==='joint')g.visible=cfg.seams && cfg.spread<.04;
   if(kind==='wire')g.visible=cfg.wire && cfg.spread<.04;
   if(kind==='wheels'||kind==='disk')g.visible=cfg[kind];
   if(['servo','motor','gear','esc','prop','wire','disk'].includes(kind))g.visible&&=cfg.hardware;
   if(kind==='spar')g.visible=cfg.spars;
   if(kind==='disk'||kind==='prop')g.position.x+=cfg.plane-1080;
  }
  root.updateMatrixWorld(true);
 }
 return {root,units,update,panels,parts};
}
