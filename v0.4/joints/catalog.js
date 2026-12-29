// Assembly coordinates in mm in both GLBs: [aft, up, left]. A patch belongs to
// both named parts and follows each owner's displacement when the joint opens.
export const media={
 foam:['泡沫胶','#ff650d','PP 接口先试相容性。按标签薄涂、晾置或压合，夹正至完全固化。'],
 ab:['环氧 AB 胶','#8932e8','木对木或木对碳杆。按标签配比混匀，薄涂重合处，夹平至完全固化。'],
 tape:['纤维胶带','#009b89','贴裸材。结构胶完全固化后再补强，压实两端，先试剥离与折弯。'],
 tab:['可揭胶带','#cb3274','先试反复揭贴，保留折耳。封盖后逐条检查翘边。'],
 hook:['背胶魔术贴','#196fe0','背胶贴物体，勾毛面相扣。承力另靠绑带，保持可拆。'],
 mask:['美纹纸','#ad7800','先试纸背与泡沫胶、胶面与机壳的附着力。不封轴、线和散热口。'],
 dry:['免胶固定','#485d72','灰色为试配或机械固定。不要给活动件、插头、紧固孔涂结构胶。']
}
const flat=(x,X,y,z,Z)=>[[x,y,z],[X,y,z],[X,y,Z],[x,y,Z]]
const end=(x,y,Y,z,Z)=>[[x,y,z],[x,Y,z],[x,Y,Z],[x,y,Z]]
const side=(x,X,y,Y,z)=>[[x,y,z],[X,y,z],[X,Y,z],[x,Y,z]]
const face=(a,b,p,kind='foam')=>({a,b,p,kind})
const upper=[.28,1,1.12], lower=[.28,-1,1.12]
const mirror=[['L',1,'左'],['R',-1,'右']]
const lift=(keys,delta)=>Object.fromEntries(keys.split(' ').map(k=>[k,delta]))
const seq=(c,n,l)=>Array.from({length:l},(_,j)=>c+(n+j))
export const samples={samplePP:[40,5,24],sampleWood:[40,3,24],matePP:[40,5,24],mateWood:[40,3,24]}

export function catalog(guide){
 const db={}
 function add(id,title,how,dir,moves,faces,context='',pad=0){
  const keys=[...new Set([...faces.flatMap(f=>[f.a,f.b]),...context.split(' '),...Object.keys(moves)].filter(Boolean))]
  const kinds=[...new Set(faces.map(f=>f.kind))]
  db[id]={id,title,how,dir,moves,faces,keys,kinds,pad}
 }
 for(const [k,label,kind] of [['PP','PP 废片','foam'],['Wood','椴木边料','ab']]){
  const a='sample'+k,b='mate'+k
  add(a,label+' ↔ '+label,'只在同材边料上试胶。另试'+(k==='PP'?'木贴 PP、杆贴 PP、胶带贴 PP':'木贴碳杆')+'。完全固化后试剥、试扭，整片脱胶就停。图示搭接范围仅作演示。',upper,lift(b,[0,15,0]),[face(a,b,flat(-16,16,0,-10,10),kind)],'',5)
 }
 for(const [id,d,w,label] of [['T0',0,136,'中央'],['TL',399.5,41,'左'],['TR',-399.5,41,'右']]){
  add(id,'A 主翼 ↔ '+id+' '+label+'固定后缘','只刷 X484 竖直端面 '+w+'×5，'+(d?'D379–420':'左右各 68')+'。用长尺挡齐 X525，压平等固化。活动舵面先拿走。',[1,.65,.21],lift(id,[w*.38,0,0]),[face('A',id,end(484,-2.5,2.5,d-w/2,d+w/2))],'',w*.15)
 }
 for(const h of [1,-1]){
  const k=h>0?'RT':'RB'
  add(k,'A 主翼 ↔ '+k+(h>0?' 上':' 下')+'横碳杆','X326，两端到中线各 326。沿圆杆贴翼的接触线薄涂全长，保持顺直。'+(h>0?'与下横杆正对，等固化再贴带。':'J、Q 接头下方不要垫胶带。'),[1,h,.14],lift(k,[0,h*85,0]),[face('A',k,flat(325,327,h*2.5,-326,326))])
 }
 for(const [k,s,cn] of mirror){
  const u='U'+k,j='J'+k,v='V'+k,q='Q'+k,y='Y'+k
  const bed=(code,label,X,x,D,d)=>add(code,'A 翼底 ↔ '+code+' '+cn+label,'X'+X+'–'+x+'，D'+D+'–'+d+'。'+(code===u?'45×16 大面贴裸 PP，前端齐翼鼻。':'11.5×30 大面贴裸 PP，后沿贴靠 RB 前切线，不顶弯杆。')+'下表面留给木盖。',lower,lift(code,[0,-(x-X>30?24:19),0]),[face('A',code,flat(X,x,-2.5,D*s,d*s))],code===u?'':'RB',5)
  bed(u,'前承座',0,45,9,25)
  bed(j,'后垫块',313,324.5,292,322)
  const line=(x,X,h)=>[x,X,X,x].map((a,b)=>[a,h,(20+(a-45)*284/268+(b<2?-.9:.9))*s])
  add(y,'A 翼底 ↔ '+y+' '+cn+'斜杆','X45 / D20 到 X313 / D304，沿杆身贴翼的长线薄刷。两端与木块的切面另用 AB 胶。',[.85,-1,-.8*s],lift(y,[0,-64,0]),[face('A',y,line(45,313,-2.5))],u+' '+j)
  for(const [loc,block,x,d,b] of [['前',u,45,20,1],['后',j,313,304,-1]]){
   const ellipse=Array.from({length:32},(_,i)=>[x,-4+1.5*Math.cos(i*Math.PI/16),s*(d+1.5*Math.hypot(268,284)/268*Math.sin(i*Math.PI/16))])
   add(y+(b>0?'Fore':'Aft'),block+' 木端 ↔ '+y+' '+cn+'斜杆'+loc+'端','X'+x+'、D'+d+'。先修平斜切端，再薄涂木与碳杆真正相接的椭圆端面。不要用厚胶填缝。',[.95*b,-.56,-s*b],lift(y,[b*9,0,0]),[face(block,y,ellipse,'ab')],'',5)
  }
  add(v,u+' 前承座、'+y+' 斜杆 ↔ '+v+' '+cn+'前盖','盖片朝翼面。X0–45、D10–25 贴木，X45–60 贴斜杆下侧。只涂重合面和接触线，悬空边留白。',lower,lift(v,[0,-39,0]),[face(u,v,flat(0,45,-5.5,10*s,25*s),'ab'),face(y,v,line(45,60,-5.5),'ab')],'',9)
  add(q,j+' 垫块、'+y+' 斜杆、RB ↔ '+q+' '+cn+'后盖','盖片 X305–331、D292–322。薄涂垫块底面、斜杆末段与横杆下侧三处，齐平压紧。木盖下不垫带。',[.56,-1,.82],lift(q,[0,-40,0]),[face(j,q,flat(313,324.5,-5.5,292*s,322*s),'ab'),face(y,q,line(305,313,-5.5),'ab'),face('RB',q,flat(325.3,326.7,-5.5,292*s,322*s),'ab')],'',7)
 }
 const rtAt=guide?[260,110,-110,-260]:[110,-110]
 const bands=rtAt.map((d,i)=>'tapeRT'+i)
 const bandFaces=rtAt.flatMap((d,i)=>{
  const k=guide?bands[i]:null
  return [[guide?315:316,323.5,2.5],[323.5,328.5,5.5],[328.5,guide?337:336,2.5]].map(([x,X,h])=>face(h===2.5?'A':'RT',k,flat(x,X,h,d-10,d+10),'tape'))
 })
 add('RTtape','A 翼顶、RT 杆背 ↔ 纤维压带','胶硬透后，20 宽纤维带横跨杆背，两端落在裸 PP。'+(guide?'图示左右 D110、260 四条，长度按包覆实量。':'图示两个截面位置，压带控制在 X316–336 内。')+'避开 D200 越线处。',[1,.8,.25],guide?lift(bands.join(' '),[0,62,0]):{},bandFaces,'A RT')
 for(const [k,s,cn] of mirror){
  const p='P'+k
  add(p,'A 翼顶 ↔ '+p+' '+cn+'木侧片','先立木侧片。X0–60、D21–24，60×3 底边贴翼顶裸 PP。前端齐 X0，直角尺扶正。外侧大面留给舱壁。',[.28,.94,s],lift(p,[0,19,0]),[face('A',p,flat(0,60,2.5,21*s,24*s))],'',12)
 }
 const nose=face('A','P0',end(0,-2.5,2.5,-25,25))
 const wood=mirror.flatMap(([k,s])=>[face('P'+k,'P0',end(0,2.5,21.5,21*s,24*s),'ab'),face('U'+k,'P0',end(0,-5.5,-2.5,9*s,25*s),'ab')])
 const wall=(id,title,how,faces)=>add(id,title,how,[1,.20,.23],{P0:[-19,0,72]},faces,'A PL PR UL UR',18)
 wall('P0','P0 防火墙背面 ↔ A 翼鼻、两 P、两 U','先立 PL、PR。橙色横条 50×5 对翼鼻，紫色上两条 3×19 对 PL、PR，下两条 16×3 对 UL、UR。五处齐 X0，分面薄涂，孔槽留空。',[nose,...wood])
 wall('P0wood','P0 防火墙 ↔ PL、PR、UL、UR 木端','背面上方两处 3×19，下方两处 16×3，四个木端齐 X0。先检查孔、垫圈和线束净空，AB 胶不要流到翼鼻。',wood)
 wall('P0wing','P0 防火墙 ↔ A 主翼鼻端','只薄涂背面横向 50×5 与机头中段重合处。下沿低于翼底 3.5。与四个木端同时对中夹正，电机架不粘。',[nose])
 add('B0','A 翼底 ↔ B0 腹脊','B0 的 314×5 长窄边沿翼底中线 X0–314。短坡朝前，直角靠模扶正。与 RB 之间留约 10.5。',lower,{B0:[0,-53,0]},[face('A','B0',flat(0,314,-2.5,-2.5,2.5))],'',37)
 for(const [k,s,cn] of mirror){
  const g='G'+k
  add(g,'B0 腹脊 ↔ '+g+' '+cn+'补片大面','X10–195 长边在上，向下 24。只涂内侧梯形重合面，同时贴紧翼底。左右一起试合。',[.24,-.69,s],lift(g,[0,0,62*s]),[face('B0',g,[[10,-2.5,2.5*s],[195,-2.5,2.5*s],[175,-26.5,2.5*s],[30,-26.5,2.5*s]])],'',21)
  add(g+'wing','A 翼底 ↔ '+g+' '+cn+'补片顶边','185×5 窄边贴翼底 X10–195、D2.5–7.5。紧靠 B0，和大面同时粘合。',[.24,-1,s],lift(g,[0,-40,0]),[face('A',g,flat(10,195,-2.5,2.5*s,7.5*s))],'B0',23)
 }
 add('B1','B0 腹脊 ↔ B1 滑靴','X6–206，B0 的 200×5 平底只贴 B1 朝上正中的窄条。左右对称压平。',lower,{B1:[0,-47,0]},[face('B0','B1',flat(6,206,-71,-2.5,2.5))],'',23)
 const skid=guide?'skidTape':'skid'
 add('skid','B1 滑靴接地面 ↔ 双层纤维带','胶完全固化后，X6–206 居中顺贴 200×20，左右各露 2。第二层压在第一层上，模型按两层整体分解。',lower,lift(skid,[0,-40,0]),[face('B1',skid,flat(6,206,-76,-10,10),'tape')])
 for(const [k,s,cn] of mirror){
  const w='S'+k,p='P'+k,gaps=guide?[[0,114],[126,160],[172,312]]:[[0,312]]
  add(w,'A 翼顶 ↔ '+w+' '+cn+'舱壁底边','X0–312，D24–29，内净宽 48。'+(guide?'跳过 X114–126、160–172 两个穿带口，口内无胶。':'连续贴满 312×5 长边。')+'前段内壁同时贴木侧片。',[.14,.9,s],lift(w,[0,46,0]),gaps.map(([x,X])=>face('A',w,flat(x,X,2.5,24*s,29*s))),p,30)
  add('PS'+k,p+' 木侧片 ↔ '+w+' '+cn+'舱壁内面','X0–60、D24。木侧片朝外的 60×19 大面贴舱壁前段内侧，试好电调和线束再粘。',[.25,.86,s],lift(w,[0,0,61*s]),[face(p,w,side(0,60,2.5,21.5,24*s))],'',16)
  if(guide){
   const pads=[0,1].map(i=>'patchS'+k+i)
   add('patch'+k,w+' '+cn+'外壁 ↔ 两块防撕纤维带','固化后在 X120、166 的扁口正上方各贴约 20×20。下边不越过口顶，不包进带路。须用实际绑带做抗撕试件。',[.1,.65,s],lift(pads.join(' '),[0,0,47*s]),[120,166].map((x,i)=>face(w,pads[i],side(x-10,x+10,5.6,25,29*s),'tape')),'',11)
  }
  const f='F'+k,t='T'+k,e='E'+k,h=(guide?'hingeE':'tape')+k
  add(f,'A 主翼、'+t+' 后缘 ↔ '+f+' '+cn+'翼尖','D415–420。只刷 X320–525 的 205×5 底边，外面齐 D420。末端悬伸 20 留白。',[.18,.84,s],lift(f,[0,55,0]),[face('A',f,flat(320,484,2.5,415*s,420*s)),face(t,f,flat(484,525,2.5,415*s,420*s))],'',39)
  add(e,'A 主翼 ↔ '+e+' '+cn+'升降副翼','只在顶面贴 309×20，沿 X464，D69–378。A 与舵面各搭 10。两头各留 1，45° 倒角和底缝不抹胶。',[1,1,.08],lift(h,[0,63,0]),[face('A',h,flat(454,464,2.5,69*s,378*s),'tape'),face(e,h,flat(464,474,2.5,69*s,378*s),'tape')],'',23)
 }
 add('K','A 主翼、T0 后缘 ↔ K 中央折片','沿中线 X374–525，151×5 底边跨过 X484 拼缝。底下露出裸 PP，保持竖直。',upper,{K:[0,44,0]},[face('A','K',flat(374,484,2.5,-2.5,2.5)),face('T0','K',flat(484,525,2.5,-2.5,2.5))],'',23)
 const mat=guide?'velcro':'hook'
 const beltFree=guide?[[72,114],[126,160],[172,208]]:[[70,220]]
 add('hook','A 仓底 ↔ 魔术贴毛面',guide?'X72–208 居中，宽 25。先试绑带和厚度，X114–126、160–172 避开带路，不把背胶粘死在带上。':'X70–220，宽 25，软毛面朝上。先试穿带口，背胶不封孔。',upper,lift(mat,[0,40,0]),beltFree.map(([x,X])=>face('A',mat,flat(x,X,2.5,-12.5,12.5),'hook')),'',8)
 add('BAT','仓底毛面 ↔ 电池底勾面','先用等重假块。电池中心 X129 试位，勾面只贴电池底，保留前后调节。'+(guide?'绑带穿舱壁底口，先确认锚固可靠。':'绑带按 5.1 试绕。')+'双带独立闭合，断电轻检。',upper,{BAT:[0,40,0]},beltFree.map(([x,X])=>face(mat,'BAT',flat(Math.max(76,x),Math.min(182,X),guide?3.5:4,-12.5,12.5),'hook')),'A',15)
 add('RX','A 后舱底 ↔ RX 接收机底面','外壳 X246–294，中心线左右各 13.5 为试贴范围。薄魔术贴配保险带，针脚向前留空。先查插拔和斜盖净空。',upper,{RX:[0,35,0]},[face('A','RX',flat(246,294,2.5,-13.5,13.5),'hook')],'',10)
 for(const [k,s,cn] of mirror){
  const d=s*223.5,servo='servo'+k,wrap='wrapS'+k,tape='tapeS'+k
  if(guide){
   add(wrap,'MG90S '+cn+'舵机 ↔ 美纹纸包层','仅包住固定壳下段并覆盖底面。先试拆，避开轴、出线和散热口。纸层随舵机拆换。',[.5,.7,s],lift(servo,[0,22,0]),[face(wrap,servo,flat(347.5,370.5,3,d-6,d+6),'mask'),...[-6,6].map(t=>face(wrap,servo,side(347.5,370.5,3,13.5,d+t),'mask'))],'',9)
   add(servo,'A 翼顶 ↔ '+cn+'舵机包纸底面','中心 X359、D223.5。图示底面约 24.4×13.6。泡沫胶只涂包纸底和翼顶重合区。先验证纸层抗剥、抗扭，机壳与轴不灌胶。',[.3,.86,s],lift(wrap+' '+servo,[0,19,0]),[face('A',wrap,flat(346.8,371.2,2.5,d-6.8,d+6.8))],'',10)
   add(tape,'A 翼顶 ↔ '+cn+'舵机两侧压带','仅示意两处落脚，X348–368、D205.5–216.7 与 230.3–241.5。20 宽带绕固定壳体，避开轴、臂和引线。若会挡行程，停下改装。',[.8,.85,s*.28],lift(tape,[0,43,0]),[[-18,-6.8],[6.8,18]].map(([a,b])=>face('A',tape,flat(348,368,2.5,d+a,d+b),'tape')),wrap+' '+servo,10)
  }else{
   const m=seq('M',s>0?1:8,7),f=seq('F',s>0?1:7,6)
   const gaps={},front=[],back=[]
   for(let j=0;j<6;j++){
    const z=d+(j<3?-6:6),l=j%3
    gaps[f[j]]=[0,l*6,0]
    front.push(face(f[j],l<2?f[j+1]:m[0],flat(339,347,5.5+3*l,z-3,z+3),'ab'))
   }
   gaps[m[0]]=[0,18,0];gaps[m[1]]=[0,24,0]
   front.push(face(m[0],m[1],flat(339,347,14.5,d-9,d+9),'ab'))
   add('post'+k,cn+'前脚 '+f[0]+'–'+f[5]+' ↔ 横片 '+m[0]+'、'+m[1],'两脚各叠 3 片 8×6，顶跨两片 8×18。只粘木层间重合面，中央 6×9 线口留空，导孔后钻。',[1,.47,.48],gaps,front,'',8)
   const stack={}
   for(let j=2;j<6;j++){
    stack[m[j+1]]=[0,(j-1)*6,0]
    back.push(face(m[j],m[j+1],flat(371,379,5.5+(j-2)*3,d-9,d+9),'ab'))
   }
   add('rear'+k,cn+'后座 '+m[2]+'–'+m[6]+' 木片逐层对贴','5 片 8×18，4 层木对木接缝，8 沿 X。薄涂压平，先不贴飞机。叠高按实测耳下高度复核。',[1,.5,.5],stack,back,'',9)
   add('feet'+k,'A 翼顶 ↔ '+cn+'座脚 '+[f[0],f[3],m[2]].join('、'),'取下舵机。X339–347 两脚各 8×6，X371–379 后座 8×18。只刷三块脚底。壳底、引线口、导孔不涂胶。',[.54,.86,s],lift([...m,...f].join(' '),[0,23,0]),[face('A',f[0],flat(339,347,2.5,d-9,d-3)),face('A',f[3],flat(339,347,2.5,d+3,d+9)),face('A',m[2],flat(371,379,2.5,d-9,d+9))],'RT',12)
  }
  const wire=(guide?'wireS':'wire_lead')+k
  const pts=guide?[[295,110]]:[[313,157],[300,105],[288,52]]
  add('wire'+k,'A 翼顶 ↔ '+cn+'舵机线固定带','图示试贴中心 '+pts.map(([x,z])=>'X'+x+'/D'+z).join('、')+'。先用短带轻压线皮，越 RT 加软套，接头留活。不要用液体胶封线。',[.95,1,-.28*s],lift(wire,[0,22,0]),pts.map(([x,z])=>face('A',wire,flat(x-8,x+8,2.5,z*s-4,z*s+4),'tape')),'RT',guide?27:14)
 }
 const hinge=guide?'hingeH':'hinge',a=guide?19:21.5,b=guide?40.5:38
 add('hinge','H 平盖左边 ↔ SL 左舱壁','275×20 纤维带沿外缝包角。顶面搭 '+(29-a)+'，绕过 5 厚盖边，壁上搭 '+(45.5-b)+'。避开散热窗，先做折弯试件。',[.16,.88,1],lift(hinge,[0,76,6]),[face('H',hinge,flat(0,275,50.5,a,29),'tape'),face('H',hinge,side(0,275,45.5,50.5,29),'tape'),face('SL',hinge,side(0,275,b,45.5,29),'tape')],'',19)
 for(const [i,x] of [60,230].entries()){
  const t=(guide?'latch':'tab')+i,w=guide?8:7
  add('tab'+i,'H 平盖 ↔ SR 右壁 · '+(i?'后':'前')+'折耳','中心 X'+x+'，示意宽 '+2*w+'。盖面和壁外先贴透明底膜，跨缝贴可揭带，末端回折 5 留手捏。不要封死。',[.37,.76,-1],lift(t,[0,38,-3]),[face('H',t,flat(x-w,x+w,50.5,-29,guide?-17:-20),'tab'),face('SR',t,side(x-w,x+w,guide?38:32,45.5,-29),'tab')],'',16)
 }
 for(const [k,s,cn] of mirror){
  const t=guide?'tapeC'+k:'rear'
  const strip=guide?side(284,302,18,32,29*s):[[277,38,29*s],[304,6.6,29*s],[311,12.6,29*s],[284,44,29*s]]
  // Clip the strip at the sloping seam, so each half belongs to the right part.
  const clip=(poly,lo,hi)=>{
   for(const [lim,sign] of [[lo,1],[hi,-1]]){
    const dist=([x,h])=>sign*(h+(x-275)*43/37-45.5-lim)
    poly=poly.flatMap((p,i)=>{
     const q=poly[(i+1)%poly.length],a=dist(p),b=dist(q),out=a>=0?[p]:[]
     if(a*b<0)out.push(p.map((v,j)=>v+(q[j]-v)*a/(a-b)))
     return out
    })
   }
   return poly
  }
  add('C'+k,'C 斜盖 ↔ S'+k+' '+cn+'壁斜边','沿 X275–312 斜缝外侧跨贴可揭带。只贴实际压到两件的位置。避开线口，和 H 分开，试取盖、插拔后再扣好。',[.33,.45,s],lift(t,[0,34,6*s]),[face('S'+k,t,clip(strip,-100,0),'tab'),face('C',t,clip(strip,0,5*Math.hypot(37,43)/37),'tab')],'',16)
 }
 if(guide){
  const screws=[-10.5,10.5].flatMap(z=>[11.5,32.5].map(h=>face('P0','motor',end(-3,h-1.6,h+1.6,z-1.6,z+1.6),'dry')))
  add('motor','P0 前面 ↔ 电机十字架','灰色仅指示穿板位置，孔距按实物转印。原配短钉固定电机，外圈穿板件配平垫与防松螺母。机组整体示意，不能胶粘。',[-.83,.42,1],{motor:[-32,0,0]},screws,'',24)
  add('ESC','A 前舱 ↔ 电调','X8–66 为外壳试位。防滑垫配可拆束带，先验锚点。扣除螺母伸出量，留散热面、接头和手工具空间。',upper,{ESC:[0,28,0]},[face('A','ESC',flat(8,66,2.5,-13,13),'dry')],'P0',12)
 }else{
  const cx=[120,166].flatMap(x=>[-20,20].flatMap(z=>[1,-1].flatMap(h=>
   [[-8,8,-3,-1],[-8,8,1,3],[-8,-6,-1,1],[6,8,-1,1]].map(([l,r,b,t])=>face('A',null,flat(x+l,x+r,h*2.5,z+b,z+t),'tape')))))
  add('strap','A 两面 ↔ 带口护带','仅示意四个带口周围的贴带区。X120、166，左右 D20。按实际带尾在边料上试穿，口周两面贴纤维带防勒，切开通道，勿封口。',upper,{},cx,'',18)
 }
 return db
}
