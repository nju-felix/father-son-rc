"""DD01 840. All drawing coordinates are physical millimetres on A4."""
from pathlib import Path
from io import BytesIO
from math import hypot, sin, cos, radians
from fontTools.ttLib import TTFont
from fontTools import subset
import fitz, json
root=Path(__file__).resolve().parents[1]
meta=json.loads((root.parent/'src/model_meta.json').read_text())
cg=round(meta['cg_x'])
station=lambda k: sum(pair[0] for pair in meta['parts'][k]['bounds'])/2
rb=station('RB')
r=rb-meta['parts']['RB']['bounds'][0][0]
gap=rb-cg-r
offset=100
assert (cg,rb,r,gap)==(187,326,1.5,137.5)
assert meta['parts']['P0']['bounds'][1][0]==0
assert meta['parts']['B0']['bounds'][1][0]==314
assert 20+(187-45)*284/268 > 120+14
assert meta['parts']['T0']['bounds'][1][0]-cg==338
assert round(5*165.8/557,2)==1.49 and round(557/165.8,2)==3.36
assert round(5*165.8/(557+8.6),2)==1.47
u=72/25.4
def pt(x,y):return x*u,y*u
def col(c):return [int(c[i:i+2],16)/255 for i in [0,2,4]] if c else None
navy='102E40';ink='14374B';slate='416174';teal='006F69';foam='FBFCF7';mist='F0F6F7';cyan='DCF4ED'
gray='BDCFD4';muted='6A8993';orange='CF4B12';warm='FFF0DB';amber='F9BE70';paper='FFFFFF'
blue='1B54A2';ice='E6EFFB';green='168673';dark='073D42';red='AB3210'
fonts=[]
for face in ['Regular','Bold']:
 f=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+face+'.ttc',fontNumber=2)
 opt=subset.Options();opt.retain_gids=True
 sub=subset.Subsetter(options=opt);sub.populate(text=Path(__file__).read_text()+'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')
 sub.subset(f);buf=BytesIO();f.save(buf);fonts.append(fitz.Font(fontbuffer=buf.getvalue()))
def txt(x,y,s,z=4,c=ink,b=0,width=184,align=0):
 w=fonts[b].text_length(s,fontsize=z)
 if w>width:z*=width/w;w=width
 if z<3.06:print('Check small print',s,z)
 assert x-align*w>3 and x+(1-align)*w < p.rect.width/u-3,(s,x,w,align)
 p.insert_text(pt(x-align*w,y),s,fontname=['regular','bold'][b],fontsize=z*u,color=col(c))
def mid(x,y,s,z=4,c=ink,b=1,width=184):txt(x,y,s,z,c,b,width,.5)
def end(x,y,s,z=4,c=ink,b=1,width=184):txt(x,y,s,z,c,b,width,1)
def ln(a,b,x,y,c=ink,w=.34,dash=False):
 p.draw_line(pt(a,b),pt(x,y),color=col(c),width=w*u,dashes='[5 4] 0' if dash else None)
def box(a,b,w,h,f=None,c=None,t=.28):
 p.draw_rect(fitz.Rect(pt(a,b),pt(a+w,b+h)),color=col(c),fill=col(f),width=t*u)
def shape(pts,f=None,c=ink,w=.35):
 p.draw_polyline([pt(*v) for v in pts],color=col(c),width=w*u,fill=col(f),closePath=True)
def circ(x,y,r,f=None,c=None,w=.35):p.draw_circle(pt(x,y),r*u,color=col(c),width=w*u,fill=col(f))
def arrow(x,y,a,b,c=teal,w=.54,both=False,z=2.5):
 dx=a-x;dy=b-y;d=hypot(dx,dy);dx*=z/d;dy*=z/d
 ln(x,y,a,b,c,w)
 for xx,yy,k in [(a,b,1)]+([(x,y,-1)] if both else []):
  shape([(xx,yy),(xx-k*dx-dy*.44,yy-k*dy+dx*.44),(xx-k*dx+dy*.44,yy-k*dy-dx*.44)],c,c,.13)
def mark(x,y):
 circ(x,y,4.2,paper,navy,.45);circ(x,y,3.25,teal)
 ln(x-2.2,y,x+2.2,y,paper,.62);ln(x,y-2.2,x,y+2.2,paper,.62)
def num(x,y,n):
 circ(x,y,3.7,teal);mid(x,y+1.39,n,3.8,paper)
pdf=fitz.open()
def page(no,title,sub):
 global p
 W,H=(297,210) if no==3 else (210,297)
 p=pdf.new_page(width=W*u,height=H*u)
 for i,fnt in enumerate(fonts):p.insert_font(fontname=['regular','bold'][i],fontbuffer=fnt.buffer)
 txt(12,13,'DD01   /   纸燕 840     ·     v0.4  十步版',3.9,teal,1)
 end(W-12,13,'未装报警器 557 g      /      单位 mm       0%d   /   03'%no,3.65,slate)
 ln(12,16,W-12,16,gray)
 txt(12,27.7,title,7.45,navy,1, W-24)
 txt(12,36,sub,4.05,slate,0,W-24)
 if no<3:
  ln(12,279,198,279,gray)
  txt(12,286,'地面初调参考   /   未验证首飞范围',3.65,teal,1)
  end(198,286,'第 1、2 页为示意图   ·   仅第 3 页可作 1∶1 纸尺',3.6,slate)
page(1,'主翼前端往后 187 mm，托住两个绿点','机头朝上，俯视透过主翼看翼底。橙线是前后平衡的参考位置，两个绿点才是手托的位置。')
box(10,42,190,148,mist)
s=.202
X=lambda y:105+y*s
Y=lambda x:66+x*s
o=Y(0);g=Y(cg);b=Y(rb);t=Y(525)
# Wing, two elevons, folded tips, keel and underside structure. PP outline excludes the motor and fin extensions.
shape([(X(y),Y(x)) for x,y in [(0,-40),(0,40),(320,420),(525,420),(525,-420),(320,-420)]],foam,ink,.52)
for k in [-1,1]:
 def side(points):return [(X(k*y),Y(x)) for x,y in points]
 shape(side([(464,69),(464,378),(525,378),(525,69)]),'D8ECE7',muted)
 shape(side([(320,420),(340,406),(525,406),(545,418),(545,420)]),navy,navy)
 shape(side([(345,418),(365,411),(406,411),(391,418)]),amber,None)
 shape(side([(12,51),(310,405),(314,389),(45,73)]),cyan,None)
 ln(X(k*20),Y(45),X(k*304),Y(313),slate,.86)
 for xs,xe,ys,ye in [(0,60,10,37),(305,331,292,322)]:
  shape(side([(xs,ys),(xe,ys),(xe,ye),(xs,ye)]),amber,slate,.19)
 # elevon and thin indication of the servo linkage
 box(X(k*209)-2.5,Y(348),5,4.4,ink)
 ln(X(k*223.5),Y(363),X(k*223.5),Y(478),muted,.35)
 circ(X(k*223.5),Y(478),.9,orange)
 mid(X(k*216),Y(510),'EL  左舵面' if k<0 else 'ER  右舵面',3.3,slate)
box(X(-12),Y(6),24*s,200*s,'C9E0E0',muted)
ln(105,66,105,Y(314),teal,.9)
ln(105,Y(-45),105,t,muted,.27,True)
# P0 and front puller
box(X(-25),Y(-6),50*s,6*s,amber,orange,.3)
box(X(-14),Y(-35),28*s,29*s,navy)
ln(X(-76),Y(-45),X(76),Y(-45),muted,1.2)
circ(105,Y(-45),1.5,ink)
mid(105,51,'机头',4.6,navy)
txt(126,56,'电机、桨都在零点前方',3.55,slate)
ln(124,55,111,59,muted)
ln(X(-40),o,X(40),o,orange,.8)
ln(113.3,o,126,o,orange,.4)
txt(128,67.4,'X0  主翼窄端',4.25,red,1)
ln(25,o,96,o,orange,.34,True)
ln(25,g,185,g,orange,.38,True)
arrow(27,o,27,g,orange,.6,True)
txt(32,85,'187',8.2,red,1);txt(32,92,'从零点往后',3.8,red,1)
ln(X(-326),b,X(326),b,navy,1.22)
ln(X(326),b,186,b,blue,.3,True)
arrow(183,g,183,b,blue,.57,True)
box(156,108,24,17,ice)
end(178.8,116.8,'139',7.6,blue);end(178.8,123,'从杆心往前',3.74,blue)
ln(X(-262),g,X(262),g,orange,1.15)
for k in (-1,1):
 x=X(k*100)
 ln(x,g,x,g+12,teal,.29)
 arrow(105+k*.5,g+10,x,g+10,teal,.37,True,1.75)
 mid((x+105)/2,g+8.1,'100',3.55,teal)
 mark(x,g)
ln(105,g,105,g+12,teal,.29)
box(96.4,91.5,17.2,7.1,warm)
mid(105,97,'X187',4.65,red)
box(79,b-8.4,52,6.8,foam)
mid(105,b-3.5,'RB  下横碳杆中心  X326',4.05,navy)
box(93,b+6,24,6,foam)
box(85,b+14.5,40,7,foam)
mid(105,b+10.6,'机身中线',3.65,teal)
mid(105,b+19.5,'两托点间距 200',4.6,navy)
mid(105,t+7.5,'机尾   ·   T0 固定后缘 X525',3.8,slate)
mid(50,149,'左翼',4.8,teal);mid(160,149,'右翼',4.8,teal)
box(12,195,186,15,cyan)
mid(105,204.9,'在翼底沿横线从中线向左、向右各量 100，贴两小片美纹纸画十字。',4.3,teal,1,178)
txt(12,221,'放大看零点  /  侧视，机头在左',5.15,navy,1)
# Side cross-section of the firewall (rear face) and PP origin.
box(12,225,75,38,mist)
box(48,244,35,4,foam,slate)
box(45,229,3,20,amber,ink)
box(42,229,3,20,'E99747',ink)
box(25,234,14,10,navy);box(39,232,3,14,slate);ln(19,238.5,25,238.5,navy,1.8)
box(48,248,29,2.5,'D7B38E',muted)
box(48,239,29,5,'F6CF99',muted)
ln(48,227,48,256,orange,.7,True);circ(48,244,1.1,orange)
mid(32,240.2,'电机',3.1,paper)
mid(63,247.2,'主翼 A',3.23,ink)
arrow(52,235,78,235,teal,.44)
mid(66,232.8,'往机尾',3.5,teal)
mid(48,260,'X0',4.3,red)
txt(93,232,'① 找主翼 PP 窄前端正中，记作 X0。',4.1,ink,1,104)
txt(93,240,'沿中线往后量 187。双层墙共 6，位置示意。',3.9,ink,0,104)
txt(93,248,'② 机舱挡尺时，改从下横碳杆量。',4.1,ink,1,104)
txt(93,256,'从杆中心向前 139，或从 T0 后边向前 338。',3.85,ink,0,104)
box(12,266,186,9.5,warm)
mid(105,272.4,'加厚的防火墙、前移的底板和桨尖都不作零点。量直线，别顺着斜边量。',3.85,red)
page(2,'先找实际平衡点，再移动电池','先保持电池不动，找到能托平的刻度。再按下面的方向调电池，别把两种移动弄反。')
box(12,42,186,22,warm)
txt(16,50.1,'全程断电，拔开 XT60 和报警器。',4.5,red,1)
txt(16,58,'电池按飞行位置绑牢，合盖、收线。若拆掉桨等零件，须在原位置固定等重假件，恢复全备状态。',3.75,ink,0,177)
def instruction(y,i,title,body):
 num(16,y-1.5,str(i));txt(23,y,title,4.45,ink,1);txt(23,y+7,body,3.9,slate,0,173)
instruction(74,1,'飞机正放，机翼上表面朝天。两处从下方轻托。','左右用等高圆头软垫或指腹，托在两个十字中心。腹脊、滑靴和翼尖都要悬空，手在旁边防跌。')
instruction(94,2,'看固定主翼是否接近水平，别看舱盖斜边。','若一头下沉，先把飞机放下。两托点朝下沉一端同步移 2 mm，快平时改为 1 mm，重新轻托。')
instruction(114,3,'找到水平位置后，量 X，重复三次。','从 X0 量到托点，或用 326 减去托点至 RB 杆心的前后距离。读数反复变时先排查松动。')
txt(12,135,'测完后怎么调？',5.55,navy,1)
end(198,135,'以下均从 X187 两点托起判断    /    机头在左',3.6,slate)
def pose(x,y,ang,direction,title,desc,sug):
 bg,fg=(cyan,teal) if direction==0 else (mist,ink)
 box(x,y,60,63,bg)
 mid(x+30,y+8,title,4.7,fg)
 # Rotate the aircraft about the fixed wing underside, X187.
 q=.091
 theta=radians(ang)
 def pos(a,h):
  dx=(a-187)*q;dy=-h*q
  return x+24+dx*cos(theta)-dy*sin(theta),y+28+dx*sin(theta)+dy*cos(theta)
 def poly(points,c):
  shape([pos(a,b) for a,b in points],c,c,.24)
 ln(x+3,y+28,x+57,y+28,muted,.25,True)
 poly([(0,0),(0,52),(270,52),(312,4),(525,4),(525,-4),(0,-4)],navy)
 poly([(-34,6),(0,6),(0,36),(-34,36)],orange)
 poly([(332,4),(389,95),(515,95),(545,64),(545,4)],teal)
 poly([(76,9),(182,9),(182,43),(76,43)],amber)
 # Pads are projected from both sides. Keel and prop omitted to keep them distinct.
 shape([(x+24,y+28.4),(x+20,y+35),(x+28,y+35)],teal,teal)
 if direction:arrow(x+16-8*direction,y+16,x+16+8*direction,y+16,orange,.7,False,2.5)
 else:mid(x+16,y+18,'保持',3.65,teal)
 mid(x+30,y+43,desc,3.78,slate)
 mid(x+30,y+53,sug,4.4,red if direction else teal)
 mid(x+30,y+59,'每次只移 3–5 mm' if direction else '绑紧后再复测',3.4,slate)
pose(12,140,-9,1,'机头下沉','重心在参考线前','电池往机尾移')
pose(75,140,0,0,'基本水平','重心接近参考线','先不移动')
pose(138,140,9,-1,'机尾下沉','重心在参考线后','电池往机头移')
txt(12,212,'未装报警器时，电池移 5 mm，重心同向移约 1.49 mm',5,teal,1)
txt(12,220,'电池 165.8 g。未装报警器 557 g，重心每修正 1 mm，电池约移 3.36 mm。',3.81,ink,0,186)
txt(12,227,'加报警器 8.6 g 后估计 565.6 g，电池移 5 mm 时重心约移 1.47 mm。装好后重新称量和找平。',3.9)
box(12,233,186,22,warm)
txt(16,241,'空间不够就停。不要硬挤电调和电线，或让任一绑带滑到电池边缘。',4.06,red,1,178)
txt(16,249,'不靠舵面微调掩盖重心问题。检查重心后，拆桨复核舵向。从机尾看，右打应右上左下。',3.78,ink,0,178)
txt(12,266,'平衡点 X（mm）   ① ________     ② ________     ③ ________     电池移动 ________     复测 ________',3.92,slate,1,185)
txt(12,274,'187 是原十步版 X187.4 的毫米取整。你这架的实际位置须测量，未验证可飞范围。',3.69,slate)
page(3,'剪下这把纸尺，直接在翼底标出两个托点','仅剪纸，不切机翼。A4 横向，按 100% 实际大小打印，关闭「适合页面」。先核对右上方横尺和左侧竖尺。')
# A4 transverse U-shaped gauge. Front edge at X187, back at X324.5 contacts RB's front tangent.
m=148.5;top=49;bottom=top+gap;slot=top+131
for i in range(11):
 ln(235+i*5,25,235+i*5,25-(3 if i%2==0 else 1.7),navy,.29)
 ln(18,85+i*5,18+(3 if i%2==0 else 1.7),85+i*5,navy,.29)
ln(235,25,285,25,navy,.38);mid(260,31,'50 mm',3.75,ink)
ln(18,85,18,135,navy,.38);mid(17,141,'50',3.7,ink);mid(17,146,'mm',3.2,slate)
mid(m,46,'机头方向    /    此边对应 X187',4.15,teal)
shape([(m-120,top),(m-20,top),(m-20,slot),(m+20,slot),(m+20,top),(m+120,top),(m+120,bottom),(m-120,bottom)],paper,navy,.37)
for k in [-1,1]:
 x=m+k*100
 ln(x,top-.75,x,top+6,orange,.4)
 shape([(x,top+.3),(x-2.6,top+5.4),(x+2.6,top+5.4)],orange,orange)
 mid(x,top+11,'点在边上',3.7,red)
 mid(x,top-2.2,'托点',3.6,red)
 mid(m+k*62,top+9,'X187   /   距中线 100',4.5,teal)
 for j in range(1,14):
  ln(x-1.2,top+j*10,x+1.2,top+j*10,gray,.22)
 arrow(x,top+15,x,bottom-13,slate,.32,True,2)
 box(x-9,top+64,18,10,paper)
 mid(x,top+70.5,'137.5',4.2,navy)
mid(m,82,'剪去中槽',4.6,red)
mid(m,90,'40 × 131',4,red)
mid(m,98,'让开腹脊 B0',3.7,slate)
mid(m,105,'和滑靴 B1',3.7,slate)
ln(m,108,m,slot-1,gray,.26,True)
ln(m,slot,m,bottom,teal,.33,True)
def gauge(x,i,title,rows):
 num(x+4,78,i);txt(x+11,79.7,title,4.35,teal,1,53)
 for j,line in enumerate(rows):txt(x,93+8*j,line,3.9,ink,0,62)
gauge(61,'1','印好后先对尺',[
 '横、竖两根标尺都应为 50 mm。',
 '沿深色外框剪开，挖去中槽。',
 '底部 6.5 mm 纸桥保留。',
 '',
 '纸尺两端的橙色尖端相距 200。',
 '橙线与纸边相交处就是托点。',
 '中槽沿机身中线放，两侧等距。',
 '标完两个十字就取下纸尺。'])
gauge(174,'2','把纸尺贴平在翼底',[
 '两箭头朝向机头，字面朝你。',
 '从正上方看，蓝边对齐 RB 前缘，',
 '避开胶珠，别把纸塞进杆底。',
 '',
 '按 Ø3 碳杆中心 X326 设计。',
 '实机杆位、胶厚有差异时，',
 '从 PP 前端复核 187 优先。',
 '不沿前移过的底板起量。'])
mid(m-68,175,'底边到托点 137.5 mm',4.3,blue)
mid(m+68,175,'137.5 + 杆半径 1.5 = 139',4.1,blue)
mid(m,185,'中线',3.4,teal)
ln(m-120,bottom,m+120,bottom,blue,.48)
mid(m,194.1,'整条蓝边贴下横碳杆 RB 的前侧   /   X324.5   /   机尾方向',4.3,blue)
mid(m,201,'仅供原版十步方案辅助定位。若纸桥碰到腹脊或纸张翘起，改用第 1 页的量法。',3.6,slate)
pdf.set_metadata(dict(title='DD01 纸燕 840 · 重心定位、测量与调节',subject='未装报警器 557 g · X187 断电地检参考'))
pdf.set_toc([[1,k,i+1] for i,k in enumerate(['找到两个翼底托点','测平衡与调电池','A4 横向 1∶1 定位纸尺'])])
out=root/'DD01-CG187-A4.pdf'
pdf.save(out,garbage=4,deflate=True)
pdf.close()
with fitz.open(out) as d:
 assert len(d)==3
 for n,p in enumerate(d):
  assert round(p.rect.width/u)==(210 if n!=2 else 297)
  assert '纸燕' in p.get_text() and '187' in p.get_text()
  if n<2:p.get_pixmap(matrix=fitz.Matrix(2.45,2.45)).save(root/('points.png' if n==0 else 'balance.png'))
 # Check the PDF's physical geometry, not just source constants
 rects=[i['rect'] for i in d[-1].get_drawings()]
 wh=lambda w,h:any(abs(a.width/u-w)<.01 and abs(a.height/u-h)<.01 for a in rects)
 assert wh(240,137.5) and wh(50,0) and wh(0,50) and wh(240,0)
 tips=sorted(round(a.x0/u,2) for a in rects if abs(a.height/u-6.75)<.001 and a.width<.01)
 assert tips==[48.5,248.5],tips
 print('Verified 3 A4 pages, transverse spacing',tips[1]-tips[0],'mm, jig depth',gap,'mm.')
