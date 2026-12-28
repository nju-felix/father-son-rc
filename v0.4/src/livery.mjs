// One drawing per painted face, all units are millimetres. Keep the original
// JPEGs intact, use SVG viewports for the separate figures on the drawing sheet.
import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
const jpg=id=>'data:image/jpeg;base64,'+fs.readFileSync('../livery/dd01-'+id+'.jpg').toString('base64')
export const badge=jpg('logo-badge')
const art=jpg('cartoon-lineart')
const ink='#11365a',sky='#26a5e0',red='#fa5726',sun='#ffce28'
let count=0
const image=(x,y,w,h,box,src=art)=>{
 const id='crop'+(++count)
 return '<defs><clipPath id="'+id+'"><rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'"/></clipPath></defs><g clip-path="url(#'+id+')"><svg x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" viewBox="'+box+'" overflow="hidden"><image width="'+(src===art?864:1024)+'" height="'+(src===art?1152:1024)+'" xlink:href="'+src+'"/></svg></g>'
}
const logo=(x,y,d)=>image(x,y,d,d,'0 0 1024 1024',badge)
const group=(t,s)=>'<g transform="'+t+'">'+s+'</g>'
const path=(d,c,w=0,color=ink)=>'<path d="'+d+'" fill="'+c+'" stroke-linejoin="round" stroke="'+color+'" stroke-width="'+w+'"/>'
const star=(x,y,r,c=sun)=>group('translate('+x+' '+y+') scale('+r/10+')',path('M0-10 3-3.6 10-3 5 2 6 9 0 6-6 9-5 2-10-3-3-3.6Z',c,1.4))
const title=(x,y,size,s,c=ink)=>'<text x="'+x+'" y="'+y+'" font-family="Noto Sans CJK SC, sans-serif" font-weight="900" font-size="'+size+'" fill="'+c+'">'+s+'</text>'
const pair=s=>[-1,1].map(a=>group('translate(420 0) scale('+a+' 1)',s)).join('')
const top=pair(
 path('M47 14 L398 310 H368 L47 40Z',ink)+
 path('M48 18 L391 307 H370 L48 37Z',sky)+
 path('M48 47 L360 310 H345 L48 60Z',red)+
 path('M54 74 L268 255','none',1.4,ink).replace('<path ','<path stroke-dasharray="7 6" ')+
 star(90,140,13,sky)+star(253,297,10)+star(48,213,6)+star(53,166,8)+
 group('translate(0 -39)',path('M101 203 L51 254 78 252 51 310 119 237 90 240Z',sun,3.4)+
 path('M93 272L73 303 M103 279L92 296','none',3,sun))+
 star(204,300,8,sky)+
 path('M395 347 H377 L290 442 H308Z',sky)+path('M399 361V384 L346 442H324Z',red)+
 star(372,427,12)+star(48,356,8)+star(176,435,7,sky)
)+logo(221,212,76)+logo(543,212,76)+
 image(110,374,54,42,'61 584 354 260')+image(675,374,54,42,'453 839 372 271')+
 image(262,356,97,77,'56 44 370 287')+image(484,357,92,71,'462 596 348 240')
const bottom=pair(path('M61 356 H397 V390 H61Z M61 423H397V440H61Z',ink)+path('M61 398H397V412H61Z',red))
const lid=path('M12 60 H15V237H12Z',sky)+path('M52 60H55V237H52Z',red)+
 logo(17,62,32)+group('translate(22 98) rotate(90)',title(0,0,24,'DD-01'))+
 group('translate(40 179) rotate(90)',title(0,0,11,'蛋蛋小机长'))
const fin=path('M23 77 L78 4 H99L44 77Z M113 77L174 4H188L127 77Z',sky)+
 path('M51 77 L106 4H119L64 77Z M136 77L193 8L202 18L155 77Z',red)+
 star(120,40,30)+star(193,59,12,sky)
const side=right=>(right?group('translate(275 0) scale(-1 1)',shark):shark)+
 title(right?110:80,28,17,'DD-01')+title(right?169:139,27,10,'蛋蛋号')+
 (right?image(26,10,35,24,'467 47 356 255'):image(212,10,35,24,'467 47 356 255'))
const shark=path('M5 19Q23 29 55 14Q40 42 6 30Z',ink,1)+path('M15 30 Q30 33 46 22Q31 36 15 30',red)+
 path('M9 22L16 24 14 28Z M19 24L27 23 24 28Z M30 23L38 21 36 26Z M40 20L48 17 45 22Z M25 32L29 28 33 31Z','#fff')+
 path('M23 11 Q30 10 40 13 Q29 23 23 11Z','#fff',1.6)+path('M27 11 Q28 21 33 12Z',ink,1.4)+
 path('M57 14Q62 19 57 25 M62 15Q66 19 62 24 M67 16Q70 19 67 23','none',1.8)
const rocket=image(86,16,32,22,'32 845 386 277')
// Map UV (u,v) to X,Y,Z in the SAME coordinate system as each parent mesh.
// Pixel y grows aft on the wing and down on the side panels.
export const faces=[
 ['A','top',840,484,top,(u,v)=>[v,u-420,2.64],3],
 ['A','bottom',840,484,bottom,(u,v)=>[v,420-u,-2.64],1.5],
 ['H','lid',58,275,lid,(u,v)=>[v,u-29,50.64],7],
 ...[-1,1].flatMap(sign=>{
  const id=sign<0?'L':'R'
  return [
   ['S'+id,'wall'+id,275,43,side(sign>0),(u,v)=>[sign<0?u:275-u,sign*29.14,45.5-v],7],
   ['E'+id,'elev'+id,309,61,group(sign>0?'':'translate(309 0) scale(-1 1)',
     path('M229 21H248L233 57H214Z',sky)+path('M255 21H265L250 57H240Z',red)),(u,v)=>[464+v,sign*223.5+u-154.5,2.64],3],
   ...[1,-1].flatMap(f=>[
    ['F'+id,'tip'+id+(f>0?'out':'in'),225,94,fin,(u,v)=>[320+u,sign*(417.5+f*2.64),96.5-v],4],
    ['K','crest'+id,151,50,rocket,(u,v)=>[374+u,sign*2.64,52.5-v],6]
   ].slice(0,f>0?2:1))
  ]
 })
]
export function png(w,h,d,scale){
 const doc='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'">'+d+'</svg>'
 return execFileSync('inkscape',['--pipe','--export-type=png','--export-width='+Math.round(w*scale),'--export-filename=-'],{input:doc,maxBuffer:8e6})
}
