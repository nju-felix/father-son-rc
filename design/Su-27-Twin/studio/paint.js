// Draw the livery once at real panel coordinates, including the movable surfaces.
import * as T from 'three';
const orange='#ff611a',ivory='#fff3d4',gold='#f9b84f',ink='#072c38';
export function art(w,h,draw,scale=2){
 const el=document.createElement('canvas');el.width=w*scale;el.height=h*scale;
 const c=el.getContext('2d');c.scale(scale,scale);
 const rect=(x,y,a,b,color)=>{c.fillStyle=color;c.fillRect(x,y,a,b)};
 const path=(color,d)=>{c.fillStyle=color;c.fill(new Path2D(d))};
 const txt=(t,x,y,size,color=ivory)=>{c.font='italic 1000 '+size+'px Arial,sans-serif';c.fillStyle=color;c.fillText(t,x,y)};
 const grad=c.createLinearGradient(0,0,w*.7,h);
 for(const [at,col] of [[0,'#045965'],[.28,'#00988a'],[.56,'#005461'],[.72,'#007971'],[1,'#033b48']])grad.addColorStop(at,col);
 rect(0,0,w,h,grad);
 draw(c,path,rect,txt);const texture=new T.CanvasTexture(el);
 texture.colorSpace=T.SRGBColorSpace;texture.anisotropy=8; return texture;
}
function scales(c,x,y,w,h,r){
 c.save();c.beginPath();c.rect(x,y,w,h);c.clip();c.lineWidth=.75;
 for(let i=0;i<=w/r+1;i++)for(let j=0;j<h/(r*1.65)+1;j++){
  c.beginPath();c.arc(x+i*r,y+(j*1.65+i%2*.825)*r,r,-1,1);c.strokeStyle='rgba(198,241,198,.26)';c.stroke();
 }
 c.restore();
}
function eye(c,path,rect,txt){
 path(ink,'M0 0L118 5L136 22L75 15L35 23L4 11Z');
 path(orange,'M18 5Q73 0 125 7L90 8L134 28Q87 11 52 13Z');
 path(gold,'M33 7Q46 23 62 8Z');path('#0c2630','M45 7L49 15L51 7Z');
 path(ivory,'M14 9Q23 20 57 17L37 23L76 20L46 30L25 27Z');
 path(orange,'M35 26L128 15L77 27L126 23L38 35Z');
}
export const skin=()=>art(1160,900,(c,p,r,t)=>{
 for(const s of [1,-1]){
 c.save();c.translate(0,450);c.scale(1,s);
 scales(c,150,0,855,430,13);
 p(ink,'M272 67L760 450L880 450L880 334L515 119L315 54Z');
 p('#049887','M300 50L702 212L742 304Z');
 p(orange,'M300 59Q605 115 788 390L752 318L832 406L676 152L548 142L624 204L488 107Z');
 p(ivory,'M330 64Q519 110 776 400L718 319L790 360L675 247L742 285L571 164L655 230L475 104L560 168Z');
 p(orange,'M394 78Q521 144 693 337L633 284L675 361L614 275L635 322L513 154Z');
 p(ivory,'M364 80L535 179L682 381L616 316L575 230L585 272L486 145Z');
 p(ink,'M446 133L691 439L693 399L548 191Z');
 p(gold,'M465 142L701 441L690 414L520 193Z');
 r(638,406,243,6,ivory);r(638,416,243,60,orange);
 p(orange,'M803 123L942 338H1088V320L1010 313L916 262Z');
 p(ivory,'M852 151L992 311L960 242L1061 316L1055 327L965 291Z');
 r(880,310,200,4,ivory);r(880,319,200,32,orange);
 p(ink,'M177 39L512 64L698 92L620 93L388 91Z');
 p(ivory,'M80 12L432 64L378 69L615 104L350 81L404 75Z');
 p(orange,'M81 8L443 58L393 67L271 46Z');
 r(410,5,608,2,gold);r(1040,0,150,21,ink);
 for(let x=990;x<=1020;x+=9)p('#b2e8d9',`M${x} 46l5 0 8 24h-5Z`);
 eye(c,p,r,t);
 c.restore();
 }
 r(0,434,17,32,orange);
 c.save();c.translate(719,382);c.rotate(-Math.PI/2);t('05',0,0,49,ink);t('05',-2,-2,49);c.restore();
 c.save();c.translate(719,522);c.rotate(Math.PI/2);t('05',0,0,49,ink);t('05',-2,-2,49);c.restore();
},1.75);
export const tail=(flip)=>art(270,168,(c,p,r,t)=>{
 scales(c,0,0,270,168,8);
 p(ink,'M0 168L199 20L275 10V140L20 168Z');
 p(orange,'M0 168L198 0H270V14L202 16L68 129L270 94V120L92 158Z');
 p(ivory,'M0 168L195 19L270 13V19L199 26L67 132L270 106V113Z');
 p(ink,'M109 117L187 36L270 24V94Z');
 c.save();c.transform(flip?-1:1,flip?.14:-.14,0,1,flip?252:157,flip?96:109);
 t('05',0,0,73,orange);t('05',-2,-3,73);c.restore();
 r(133,149,121,2,gold);c.save();if(flip){c.translate(395,0);c.scale(-1,1)}t('PROJECT    /    D',146,145,11);c.restore();
},4);
export const cockpit=()=>art(620,52,(c,p,r,t)=>{
 scales(c,0,0,620,52,7);
 p('#061c2c','M0 0H244L163 36L65 41L0 16Z');
 p('#377188','M5 1H170L64 14Z');
 p(ivory,'M0 23L64 42L159 35L270 0L211 26L388 14L156 47H65Z');
 p(orange,'M0 28L65 47L169 42L283 23L215 39L557 19L387 44L416 34L175 51H68Z');
 r(0,0,620,2,ink);r(45,0,5,35,ink);
},3);
export const glass=()=>art(240,68,(c,p,r,t)=>{
 const g=c.createLinearGradient(0,0,0,68);
 ['#031625','#244459','#69889b','#15334c','#142334','#071b30'].forEach((x,i)=>g.addColorStop(i/5,x));
 r(0,0,240,68,g);r(44,0,5,68,ink);r(226,0,14,68,ink);r(2,0,4,68,ink);
 p('#83b4c4','M50 22L208 20L86 26Z');
 r(222,0,2,68,gold);
},4);
export const roof=()=>art(381,68,(c,p,r,t)=>{
 scales(c,0,0,381,68,9);
 for(let i=0;i<2;i++){c.save(); if(i){c.translate(0,68);c.scale(1,-1)}
 p(orange,'M0 0H300L122 21L165 11L0 26Z');p(ivory,'M31 0L354 0L224 13L254 7Z');c.restore()}
 r(0,31,381,6,ink);r(0,33,381,2,gold);
},3);

// High contrast lower markings for orientation. Keep all lettering on top.
export const belly=()=>art(1160,900,(c,p,r,t)=>{
 r(0,0,1160,900,ivory);
 for(const s of [1,-1]){
  c.save();c.translate(0,450);c.scale(1,s);
  p(ink,'M0 0H1160V58H751L559 93L757 450H628L408 134Z');
  p(orange,'M0 0H400L740 450H668L356 80L15 12Z');
  r(550,349,560,40,ink);r(550,394,560,80,orange);
  r(840,263,250,30,ink);r(840,300,250,40,orange);
  r(550,150,430,8,orange);
  c.restore();
 }
},1);
