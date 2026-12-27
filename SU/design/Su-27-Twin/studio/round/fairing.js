// PP5 R2 option. X=0 at the original blunt end, heights relative to the wing midplane.
import * as T from 'three';
import {art} from '../paint.js';
export const stations=[
// X, half-width, top, belly depth, exponent
 [0,20,18,15,2],[30,26,24,19,2.25],[65,32,34,22,2.55],
 [90,37,46,23,2.85],[115,42,58,23,3.45],[140,47,70,23,4],
 [190,51,84,21,3.8],[235,52,87,19,3.6],[290,52,82,15,3.8],
 [350,51,75,9,4],[380,50,73,5,4],[440,49,68,1,4],
 [550,48,59,0,4],[680,47,49,0,4],[760,46,42,0,4],
 [800,38,29,0,3.5],[840,24,10,0,2.7],[875,.2,.12,0,2]
];
export function profile(x){
 if(x<0){
  const d=Math.sqrt(Math.max(0,1-x*x/1600));
  return [20*d,18*d,15*d,2];
 }
 const rows=stations;
 let i=0;
 while(i<rows.length-2&&rows[i+1][0]<x)i++;
 const a=rows[i],b=rows[i+1],prev=rows[i-1]||a,next=rows[i+2]||b;
 const dx=b[0]-a[0],t=(x-a[0])/dx;
 return a.map((f,k)=>{
  const slope=(r,s)=>dx*(s[k]-r[k])/(s[0]-r[0]);
  const m=(b[k]-f)*(f-prev[k])>0?slope(prev,b):0;
  const n=(b[k]-f)*(next[k]-b[k])>0?slope(a,next):0;
  return f+(b[k]-f)*t*t*(3-2*t)+t*(1-t)*((1-t)*m-t*n);
 }).slice(1);
}
const q=(v,n)=>Math.sign(v)*Math.pow(Math.abs(v),2/n);
function point(x,angle){
 const [w,t,b,n]=profile(x);
 return [x,(angle>=0?t:b)*q(Math.sin(angle),n),w*q(Math.cos(angle),n)];
}
function paint(){
 return art(920,280,(c,p,r,t)=>{
  c.translate(40,0);
  r(-40,0,63,280,'#ff6919');r(21,0,5,280,'#f5e1b6');r(26,0,3,280,'#052939');
  for(let i=0;i<2;i++){
   c.save();if(i){c.translate(0,280);c.scale(1,-1)}
   p('#073541','M28 42L136 9L250 23L457 0L240 42L80 83Z');
   p('#ffa330','M38 54Q55 6 140 42L113 45L205 12L56 79Z');
   p('#ffefcc','M34 40L153 6L88 41L182 18L129 47L211 14L389 5L207 36L291 6L78 68Z');
   p('#052a39','M40 40Q65 18 108 37L57 55Z');
   p('#ffc641','M49 39Q72 25 87 37Q78 59 49 39Z');
   p('#001e2b','M64 33L73 46L76 32Z');
   p('#ff6a1a','M48 80L293 20L218 43L546 5L452 23L684 28L380 45L423 24L251 55Z');
   p('#f9e4bf','M95 92L227 42L186 68L391 30L346 54L644 38L518 60L796 34L562 74L296 67L369 41L176 75Z');
   p('#ff6817','M369 89L610 57L496 82L816 80L571 106L611 83Z');
   c.restore();
  }
  const window=new Path2D('M117 140C144 8 360 13 433 140C360 267 144 272 117 140 Z');
  c.fillStyle='#082635';c.fill(window);c.strokeStyle='#ffeab1';c.lineWidth=6;c.stroke(window);
  c.clip(window);const g=c.createLinearGradient(0,45,0,244);
  ['#071624','#155167','#54859a','#173749','#0b2136','#345a77','#061a29'].forEach((x,i)=>g.addColorStop(i/6,x));
  r(70,0,410,280,g);
  p('rgba(205,244,255,.44)','M140 107Q242 43 398 112L258 86Z');
  p('rgba(24,70,95,.5)','M110 160L392 151L262 244Z');
  for(const x of [170,362]){c.lineWidth=6;c.strokeStyle='#112d38';c.stroke(new Path2D('M'+x+' 32q-44 97 0 209'))}
 },2);
}
export function fairing(){
 const top=new T.Group(),painted=new T.MeshStandardMaterial({map:paint(),roughness:.40,metalness:.2,side:T.DoubleSide});
 const foam=new T.MeshStandardMaterial({color:0xef752b,side:T.DoubleSide});
 const inside=new T.MeshStandardMaterial({color:0x173744,side:T.DoubleSide});
 function add(g,geo,mat){
  geo.computeVertexNormals();const m=new T.Mesh(geo,mat);m.castShadow=m.receiveShadow=true;g.add(m);
 }
 const names=['EPP 鼻套','前过渡','随盖拱罩','后段整流罩','下颌'];
 const groups=names.map(n=>{const g=new T.Group();g.name=n;top.add(g);return g});
 function loft(g,x0,x1,half){
  const pts=[],uv=[],tri=[],N=96,M=Math.ceil((x1-x0)/2);
  for(let i=0;i<=M;i++){
   const x=x0+(x1-x0)*i/M;
   for(let j=0;j<=N;j++){
    const angle=Math.PI*j/N*half;
    pts.push(...point(x,angle));uv.push((x+40)/920,1-j/N);
    if(i*j){
     const a=i*(N+1)+j,b=a-N-1;
     if(half>0)tri.push(b-1,a-1,a,b-1,a,b);else tri.push(b-1,a,a-1,b-1,b,a);
    }
   }
  }
  const geo=new T.BufferGeometry();geo.setIndex(tri);
  geo.setAttribute('position',new T.Float32BufferAttribute(pts,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  add(g,geo,half>0||x0<0?painted:inside);
 }
 loft(groups[0],-40,65,1);loft(groups[0],-40,65,-1);
 loft(groups[1],66,139.5,1);loft(groups[2],140.5,379.5,1);
 loft(groups[3],380.5,875,1);loft(groups[4],66,437,-1);
 // The socket is open at X65 with room for the 5 mm tapered N blank.
 const ring=[];
 for(let j=-96;j<96;j++){
  const [,y,z]=point(65,j*Math.PI/96);
  ring.push(new T.Vector2(z,y));
 }
 const lip=x=>10+x*46/240+.45;
 function slot(x){return [[-lip(x),-2.85],[lip(x),-2.85],[lip(x),2.85],[-lip(x),2.85]]}
 const inner=slot(65).map(a=>new T.Vector2(...a));
 const faces=T.ShapeUtils.triangulateShape(ring,[inner]);
 const end=new T.BufferGeometry().setFromPoints([...ring,...inner].map(p=>new T.Vector3(65,p.y,p.x)));
 end.setIndex(faces.flat());add(groups[0],end,foam);
 const wall=new T.BufferGeometry().setFromPoints([0,65].flatMap(x=>slot(x).map(([z,y])=>new T.Vector3(x,y,z))));
 const indices=[0,2,1,0,3,2];
 for(let i=0;i<4;i++){const j=(i+1)%4;indices.push(i,j,j+4,j+4,i+4,i)}
 wall.setIndex(indices);add(groups[0],wall,inside);
 return {top,groups};
}
