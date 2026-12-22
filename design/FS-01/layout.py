"""Python 3, standard library. Run python layout.py to regenerate FS-01.svg.
Dimensions in mm. Edit baseline below. Layout study only, not tooling geometry.
"""
from math import tan,radians
from pathlib import Path
from html import escape
span,chord,wing_x=1200,220,240
tail_span,tail_chord,tail_x=480,140,790
fin_root,fin_tip,fin_h=200,100,200
dihedral=3
ail_in,ail_out,ail_depth=200,550,42
elev_depth,rudder_depth=42,55
mass=920
cg_frac=.25
length=tail_x+tail_chord
cg=wing_x+chord*cg_frac
ac=wing_x+chord*.25
arm=tail_x+tail_chord*.25-ac
S=span*chord
Sh=tail_span*tail_chord
Sv=.5*(fin_root+fin_tip)*fin_h
vh=Sh*arm/(S*chord)
macv=2*(fin_root**2+fin_root*fin_tip+fin_tip**2)/(3*(fin_root+fin_tip))
vv=Sv*(length-.75*macv-ac)/(S*span)
h=span/2*tan(radians(dihedral))
assert 0<ail_in<ail_out<=span/2 and wing_x+chord<tail_x and rudder_depth<fin_tip
s=['<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif">']
a=s.append
ink='#163451'; teal='#046d6b'; pale='#e3f2ef'; grey='#506981';orange='#ba4816';blue='#e7eff7'
def label(x,y,v,z=4,c=ink,b=400,align='start'):
 a(f'<text x="{x}" y="{y}" fill="{c}" font-weight="{b}" font-size="{z}" text-anchor="{align}">{escape(str(v))}</text>')
def line(x,y,X,Y,c=ink,w=.33,d='none'):
 a(f'<path d="M{x} {y}L{X} {Y}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{d}"/>')
def rect(x,y,w,h,f=pale,c=ink):
 a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" stroke="{c}" stroke-width=".35" fill="{f}"/>')
def poly(p,f=blue,c=ink):
 a('<polygon points="'+' '.join(f'{x},{y}' for x,y in p)+f'" stroke="{c}" stroke-width=".38" fill="{f}"/>')
def dim(x,y,X,Y,txt):
 line(x,y,X,Y,grey,.24);u,v=(0,1.4) if y==Y else (1.4,0)
 for i,j in [(x,y),(X,Y)]: line(i-u,j-v,i+u,j+v,grey,.3)
 if y==Y: label((x+X)/2,y-1.8,txt,3.6,grey,500,'middle')
 else:label(x-2,(y+Y)/2,txt,3.6,grey,500,'end')
label(14,18,'FS–01    /    父子电动教练机',8,ink,700)
label(405,17,'方案 0.1     •     总体布局研究     /     单位 mm     /     非施工图',4.2,teal,700,'end')
line(14,24,406,24)
label(14,34,'01   俯视',4.6,teal,700)
q=1/6
X=lambda x:34+x*q
Y=lambda y:148+y*q
dim(22,Y(-span/2),22,Y(span/2),span)
dim(X(0),41,X(wing_x),41,wing_x)
dim(X(wing_x),41,X(wing_x+chord),41,chord)
dim(X(wing_x+chord),41,X(length),41,length-wing_x-chord)
def top(x,y,l,w,f): rect(X(x),Y(y),l*q,w*q,f)
poly([(X(xx),Y(yy)) for sign in (-1,1) for xx,yy in ([(0,-26),(80,-54),(420,-54),(length,-12)] if sign==-1 else [(length,12),(420,54),(80,54),(0,26)])])
top(wing_x,-span/2,chord,span,pale)
top(tail_x,-tail_span/2,tail_chord,tail_span,pale)
for k in [-1,1]:
 top(wing_x+chord-ail_depth,ail_in if k==1 else -ail_out,ail_depth,ail_out-ail_in,'#93d2c8')
 top(length-elev_depth,30 if k==1 else -tail_span/2,elev_depth,tail_span/2-30,'#93d2c8')
line(X(length-fin_root),148,X(length),148,teal,1.4)
line(27,148,197,148,grey,.25,'3,1')
line(X(cg),Y(-span/2)-2,X(cg),Y(span/2)+2,orange,.44,'2,1')
label(31,134,'机头基准 x = 0',3.6)
line(X(cg),115,124,103,orange,.3)
label(124,101,f'重心试算 x = {cg:g}',3.9,orange,700)
line(X(wing_x+chord-ail_depth/2),72,126,72)
label(128,70,f'副翼 {ail_out-ail_in} × {ail_depth}  /  每侧',3.9)
label(128,77,f'内端距中线 {ail_in}',3.6,grey)
dim(X(tail_x),Y(-tail_span/2)-6,X(length),Y(-tail_span/2)-6,tail_chord)
dim(197,Y(-tail_span/2),197,Y(tail_span/2),"")
label(200,139,tail_span,3.3,grey,500,"middle")
label(129,198,f'升降舵深 {elev_depth}，中央预留 60',3.8)
label(129,205,'检查与方向舵的全行程间隙',3.6,grey)
dim(X(0),260,X(length),260,f'机身总长 {length}')
label(14,272,'机身宽度和轮廓仅供占位，未画出桨、起落架和内部结构。',3.7,grey)
label(14,280,'图中长度按水平投影计算。主翼和尾翼均以矩形近似。',3.7,grey)
line(206,32,206,281,grey,.25)
label(216,34,'02   侧视   /   纵向位置',4.6,teal,700)
U=lambda x:230+x*q
V=lambda z:91-z*q
poly([(U(x),V(y)) for x,y in [(0,-40),(80,0),(wing_x,0),(wing_x+chord,0),(tail_x,-28),(length,-28),(length,-52),(400,-126),(75,-126),(0,-85)]])
poly([(U(length-fin_root),V(-28)),(U(length-fin_tip),V(fin_h-28)),(U(length),V(fin_h-28)),(U(length),V(-28))],pale)
rect(U(length-rudder_depth),V(fin_h-28),rudder_depth*q,fin_h*q,'#93d2c8')
rect(U(wing_x),V(25),chord*q,25*q,pale)
line(U(tail_x),V(-28),U(length),V(-28),teal,.9)
line(U(cg),83,U(cg),115,orange,.4,'2,1')
dim(U(0),121,U(tail_x),121,f'平尾前缘 x = {tail_x}')
label(216,51,f'垂尾根弦 {fin_root}   /   尖弦 {fin_tip}   /   高 {fin_h}',4)
label(216,59,f'方向舵深 {rudder_depth}，图示为估算投影',3.8,grey)
label(216,67,'机翼安装角与翼型未定，侧视仅示位置。',3.8,grey)
label(216,136,'03   正视   /   主翼上反角',4.6,teal,700)
for k in [-1,1]:line(311,157,311+k*span/2*0.15,157-h*.15,teal,1.2)
line(221,157,401,157,grey,.28,'2,1')
label(311,166,f'每侧 {dihedral}°   /   单侧翼尖高出翼根约 {h:.1f} mm   /   此视图单独缩放',3.8,grey,500,'middle')
rect(216,174,190,47,pale,'none')
for j,(title,value) in enumerate([('主翼面积',f'{S/10000:.1f} dm²'),('展弦比',f'{span**2/S:.2f}'),('假设全重',f'{mass} g'),('估算翼载',f'{mass*10000/S:.1f} g/dm²'),('平尾容积系数',f'{vh:.2f}'),('垂尾容积系数',f'{vv:.3f}')]):
 x=222+j%3*62;y=182+22*(j//3)
 label(x,y,title,3.6,teal);label(x,y+9,value,5.2,ink,700)
label(216,232,'04   制作前需要验证',4.6,teal,700)
for j,l in enumerate(['重心先按主翼前缘后 25% 弦长试算。应另算中性点与静稳定裕度，','结合翼型、安装角、尾翼效率和实机平衡结果再定首飞位置。','尾容积按各翼面四分之一平均气动弦估算，未扣除机身遮挡。','先验证翼梁、中央接头、舵面铰链与起落架的承载能力。','根据台架数据选动力，核对电流、供电、散热、桨尖离地间隙。','请有固定翼经验的教练复核设计和装配，并在合规场地首飞。']):
 label(216,242+7.4*j,l,3.75,grey)
a('</svg>')
Path('FS-01.svg').write_text('\n'.join(s),encoding='utf8')
