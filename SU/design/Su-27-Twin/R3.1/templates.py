"""A4 supplements for the original ABC outlines. Verify PDF path dimensions after saving."""
import design as model
from design import layout,locations,wood,rods,R
from paper import *
import csv
model.validate()

def begin(title):
 global p
 p=sheet(d)
 headings.append([1,title,len(d)])
 T(14,16,'SU-27    /    R3.1     +     '+version,3.7,teal,1)
 T(196,16,'A4    /    mm       '+str(len(d))+'   /   6',3.7,gray,1,a=1)
 T(14,27,title,5.5,ink,1)
 L(14,31,196,31,line)
 L(14,273,196,273,line)
 T(14,281,'P97    /    仅用于原来把 100 印成 97 的同一设置。不要再次放大。' if version=='P97' else '100    /    原尺寸版。A4 竖向，实际大小 100%，关闭适配与缩放。',3.4,gray)
 # 50 mm tick bar to check the scale on each sheet
 r=194-50*f
 L(r,279,194,279,ink,.19)
 for i in range(6):
  x=r+10*i*f
  L(x,279-(2 if i in [0,5] else 1),x,279+(2 if i in [0,5] else 1),ink,.19)
 T(r-3,280,'50',3.1,ink,1,a=1)
def note(y,s):
 T(14,y,s,3.65,gray,limit=182)
def caption(y,s):
 T(14,y,s,4,teal,1,182)
def path(x,y,coords,close=True):
 pts=[m(x+a*f,y+b*f) for a,b in coords]
 assert min(min(a/pt,210-a/pt,b/pt,297-b/pt) for a,b in pts)>13
 p.draw_polyline(pts,color=(0,0,0),width=.21*pt,closePath=close)
def shape(n,x,y,label=None,focus=None):
 q=model.D[n]
 path(x,y,list(q.exterior.coords)[:-1])
 assert n not in placed
 placed[n]=len(d)
 _,_,w,h=q.bounds
 cx,cy=focus or (w/2,h/2)
 T(x+f*cx,y+f*cy+1.2,label or n,3.75,ink,1,a=.5)
def slot(x,y):
 path(x,y,[(0,0),(48,0),(48,5),(44,5),(44,10),(48,10),(48,43),(0,43)],False)
 L(x,y,x,y+43*f,teal,.24,'[4 3] 0')
 T(x+21*f,y+24*f,'D1 / D3',3.65,teal,1,a=.5)
def generate():
 begin('先校准，再描龙骨前段')
 if version=='P97':
  note(40,'本文件预放大了 100 / 97 倍。沿用上次同一台打印机、软件和纸张设置，先单印本页。')
 else:
  note(40,'这是未补偿的原尺寸版。用 A4 竖向、单面、实际大小 100% 试印本页，禁止自动适配。')
 path(21,51,[(0,0),(100,0),(100,100),(0,100)])
 T(21+50*f,51+50*f,'100  ×  100',6,teal,1,a=.5)
 T(21+50*f,60+50*f,'量黑线中心距',3.7,gray,a=.5)
 for i,s in enumerate(['横向 ________ mm','竖向 ________ mm','两边各误差 ≤ 0.5 mm','再印第 2–6 页。','只用一个版本。','整套 ABC 无需重打。','每页底部复量 50。']):
  T(133,64+i*12,s,3.55,ink if i<4 else gray,1 if i<2 else 0,63)
 caption(168,'NK   /   只描前端折线，全长用长尺放样')
 note(176,'先画 555 × 25 的长条。左上角对齐，左端高度 12，向后 135 处接到原底边。')
 path(22,187,[(149,0),(0,0),(0,12),(135,25),(149,25)],False)
 for v in [0,25]:
  L(22+149*f,187+v*f,192,187+v*f,teal,.22,'[4 3] 0')
 T(92,197,'NK   /   前端在左',3.5,ink,1,a=.5)
 note(224,'右侧虚线向后延伸，不能在样板末端截断。最后复核总长 555，后段高 25，平底长 420。')
 caption(240,'使用顺序')
 note(248,'第 2–5 页沿黑色轮廓中心裁纸，分件写编号。各页独立，不拼接白边。第 6 页是检查工具。')
 note(256,'板材厚 5。先做 T3 试片与单侧挂架样件。确认几何和胶合后再处理主件，电机座暂不钻孔。')
 note(264,'保留 E1 作备件，保留原尾锥。机头、碳杆和木片定位请看手册第 3–5 页。')
 begin('前舱内壁、端板和胶合试片')
 shape('NB1',23,41,'NB1    /    155 × 52',(79,12))
 shape('NB2',23,105,'NB2    /    155 × 52',(79,12))
 T(69,82,'左端高 52，前 35 后降到 24。直边靠机身。',3.62,gray)
 T(69,146,'两片轮廓相同，分居中线两侧。',3.62,gray)
 shape('E0',23,164,'E0')
 shape('H0',85,160,'H0')
 for j,s in enumerate(['E0    48 × 52','H0    35 × 58','T3    100 × 40','T3 另配木片、碳杆','及胶带边料试粘。']):
  T(135,178+10*j,s,3.6,gray)
 shape('T3',87,225,'T3')
 begin('托垫与机头叠板')
 caption(42,'前托盘 BT1 下方   /   横向宽 44，沿 X 的长度按标注')
 for i,x in enumerate([23,77,142],1):shape('Q'+str(i),x,49,'Q%d   %d'%(i,model.D['Q'+str(i)].bounds[2]))
 caption(109,'后托盘 BT2 下方   /   仅用于后舱对照，不装时整组移除')
 for i,x in enumerate([23,77,142],4):shape('Q'+str(i),x,116,'Q%d   %d'%(i,model.D['Q'+str(i)].bounds[2]))
 caption(176,'NT   /   按原 N 的最前 100 复核')
 shape('NT',23,184,'NT',(60,29.16))
 for j,s in enumerate(['窄端朝向机头。','先和原纸样比对，','肩部按 N 修齐。','托垫数字表示沿','机身方向的长度。']):
  T(138,192+10*j,s,3.6,gray)
 note(259,'Q 件横向宽 44。沿 X 每组三件之间各留 12 的空隙穿绑带，别把缝填掉。')
 for idx in [1,2]:
  begin(('A' if idx==1 else 'B')+' 侧挂架   /   两块撑板和一块斜盖')
  for i,y in enumerate([42,131]):
   n='PY'+str(2*idx-1+i)
   shape(n,29,y,n,(70,24))
   for j,s in enumerate(['直角边 100、77','短直边贴 FW','长直边贴 UP','斜边贴 PC']):
    T(142,y+14+10*j,s,3.53,gray,limit=53)
  shape('PC'+str(idx),29,221,'PC'+str(idx)+'    /    127 × 45')
  T(16,103,'斜边理论长约 126.2。',3.48,gray)
  T(16,192,'斜盖预留余量试修。',3.48,gray)
 begin('检查工具   /   纸桨盘和侧槽定位')
 note(40,'本页印两份。沿外圈裁硬纸，半径 76.2。十字标轴心，不装真桨，不接电池。')
 p.draw_circle(m(105,126),R*f*pt,color=(0,0,0),width=.21*pt)
 L(95,126,115,126,teal,.22);L(105,116,105,136,teal,.22)
 T(105,100,'Ø 152.4',5,teal,1,a=.5)
 T(105,150,'只作静态净空检查',3.8,gray,a=.5)
 slot(17,219)
 T(75,222,'内壁后端局部    /    右侧为机尾',3.95,teal,1)
 for j,s in enumerate(['上边贴翼身，右边贴后端。左侧虚线不切。','由后端往前 4，上边往下 5 到 10。','只改 D1、D3，先在废料练习。','不切掉顶部 5 宽的边，不改 D2、D4。']):
  T(75,232+j*9,s,3.65,ink,limit=119)

def verify(file):
 assert set(placed)==set(layout)-{'NK'}
 with fitz.open(file) as pdf:
  assert len(pdf)==6
  for page in pdf:
   assert abs(page.rect.width/pt-210)<.01 and abs(page.rect.height/pt-297)<.01
   for word in page.get_text('words'):
    assert min(word[0]/pt,210-word[2]/pt,word[1]/pt,297-word[3]/pt)>10,word
   paths=[q['rect'] for q in page.get_drawings() if q['color']==(0,0,0)]
   def size(r):return round(r.width/pt/f,2),round(r.height/pt/f,2)
   real=sorted(size(r) for r in paths)
   expected=sorted((round(model.D[n].bounds[2],2),round(model.D[n].bounds[3],2)) for n,pn in placed.items() if pn==page.number+1)
   if page.number==0:expected=[(100,100),(149,25)]
   if page.number==5:expected=[(48,43),(152.4,152.4)]
   assert real==expected,(page.number,real,expected)
   assert not any(a.intersects(b) for i,a in enumerate(paths) for b in paths[i+1:])
   if version=='P97':page.get_pixmap(matrix=fitz.Matrix(.95,.95)).save(str(D/f't{page.number+1}.png'))
 print(file.name,'6 pages, calibrated vector sizes verified.')
for version,f in [('P97',100/97),('100',1)]:
 d=fitz.open();headings=[];placed={}
 generate()
 d.set_metadata({'title':'Su-27 R3.1  /  A4  /  '+version,'author':'Project D'})
 d.set_toc(headings);file=ROOT/('Su27-R31-'+version+'.pdf')
 d.save(file,deflate=True,garbage=4);d.close()
 verify(file)
with (ROOT/'Su27-R31-cuts.csv').open('w',encoding='utf-8-sig',newline='') as out:
 w=csv.writer(out,lineterminator=chr(10))
 w.writerow(['材质','编号','件数','长 mm','宽或高 mm','第4板左上 U','第4板左上 V','增补页','说明'])
 for n,(x,y) in locations.items():
  _,_,l,h=model.D[n].bounds
  w.writerow(['5 mm 魔术板',n,1,round(l,3),round(h,3),x,y,placed.get(n,1),'仅前段为样板，整根画到 555' if n=='NK' else '按轮廓描，长宽为包围框'])
 for n,(qty,l,h,x) in wood.items():
  w.writerow(['3 mm 层板',n,qty,l,h,'','','手册 5','需核实厚度，先不钻孔'])
 for i,row in enumerate(rods,1):
  for n,l,x in row:w.writerow(['直径 3 实心碳杆',n,1,l,'','','','手册 4',f'原杆 {i}，按每根 1000、每刀 2 估算'])
