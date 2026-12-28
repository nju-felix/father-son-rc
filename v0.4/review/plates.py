"""DD01 F1 shop drawings in millimetres, rendered at 1000 units per A4 width."""
from html import escape
from pathlib import Path
import csv
from itertools import combinations
from math import hypot
from reportlab.graphics.barcode import qrencoder

SITE='https://nju-felix.github.io/father-son-rc/#'
F1=Path(__file__).resolve().parents[1]/'print'/'DD01-v04-cuts.csv'
ink='#102f46'; mid='#466173'; pale='#f0f5f7'; rule='#cedee3'
teal='#007a70'; mint='#dcf3ed'; blue='#145e9d'; ice='#d9eaf8'
rust='#a93e13'; peach='#fff0df'; gold='#f5c481'; wood='#f7d599'; edge='#825027'
gray='#aac3ce'; white='#fff'; violet='#7433a5'
def put(s): elements.append(s)
def pts(points): return ' '.join(f'{x:g},{y:g}' for x,y in points)
def text(x,y,t,size=19,c=ink,b=400,a='start'):
    put(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" font-weight="{b}" text-anchor="{a}">{escape(str(t))}</text>')
def title(x,y,t,size=24,c=ink): text(x,y,t,size,c,700)
def line(x,y,X,Y,c=rule,w=2,dash=''):
    put(f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash or "none"}"/>')
def rect(x,y,w,h,f,stroke='none',sw=1,r=0):
    put(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{stroke}" stroke-width="{sw}"/>')
def poly(p,f,c='none',w=1.6):
    put(f'<polygon points="{pts(p)}" fill="{f}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>')
def dot(x,y,r,f,c='none',w=1.5):
    put(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{c}" stroke-width="{w}"/>')
def arrow(x,y,X,Y,c=mid,w=2,dbl=False):
    a=(X-x)/hypot(X-x,Y-y); b=(Y-y)/hypot(X-x,Y-y)
    line(x,y,X,Y,c,w)
    def head(x,y,a,b):
        poly([(x,y),(x-10*a+4*b,y-10*b-4*a),(x-10*a-4*b,y-10*b+4*a)],c)
    head(X,Y,a,b)
    if dbl:head(x,y,-a,-b)
def label(x,y,t,c=ink,sz=18):
    text(x,y,t,sz,c,700,'middle')
def link(url):put(f'<a href="{SITE+url}">')
def end():put('</a>')
def qr(x,y,size,route):
    q=qrencoder.QRCode(4,qrencoder.QRErrorCorrectLevel.M);q.addData(SITE+route);q.make()
    n=q.getModuleCount()
    d=''.join(f'M{i} {j}h1v1h-1Z' for i in range(n) for j in range(n) if q.isDark(j,i))
    link(route)
    rect(x,y,size,size,white)
    put(f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="-4 -4 {n+8} {n+8}"><path d="{d}" fill="{ink}"/></svg>')
    end()
def page(i,name,sub,tag,route):
    global elements
    elements=[]
    put('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1414" width="100%">')
    rect(0,0,1000,13,teal)
    title(52,65,'DD01     /     纸燕 840     +     v0.4   F1     /     R4  装配与接线',19,teal)
    title(50,126,name,43)
    text(53,169,sub,19,mid)
    qr(830,28,122,route)
    link(route);label(891,168,tag,teal,16);end()
    line(54,195,946,195,ink,2.5)
    line(54,1345,946,1345)
    text(54,1382,'DD01    /    v0.4 R4     ·     2026.12.28     /     尺寸 mm     ·     示意图请勿按图裁切',16,mid,500)
    text(946,1382,f'图  0{i}   /   04',18,teal,700,'end')
def close():
    put('</svg>')
    return '<main>'+''.join(elements)+'</main>'
def head(y,no,name,tag=''):
    text(54,y,no,23,teal,700)
    title(102,y,name,24)
    if tag:text(946,y,tag,17,mid,500,'end')
def item(x,y,n,name,desc,c=teal):
    dot(x+17,y-6,17,c);label(x+17,y,n,white,16)
    title(x+47,y,name,21)
    for i,t in enumerate(desc): text(x+47,y+32+i*29,t,18,mid)
def note(y,title_,rows,h=None):
    rect(54,y,892,h or 63+29*len(rows),peach)
    rect(54,y,6,h or 63+29*len(rows),rust)
    title(78,y+34,title_,21,rust)
    for i,t in enumerate(rows):text(78,y+66+i*29,t,18,ink)
def overview():
    page(1,'从裁好的板件开始装','保留原来的 17 件魔术板。先核对方向和尺寸，再做接头试件与断电试摆。','手机 55 步','steps')
    head(241,'01','整机俯视，窄端朝前','视线从机尾向机头     /     上表面朝上')
    x=500;y=326;s=.91
    def p(u,v):return x+v*s,y+u*s
    def xy(points):return [p(*a) for a in points]
    def l(u,v,U,V,col,w,d=''):line(*p(u,v),*p(U,V),col,w,d)
    arrow(*p(-53,-420),*p(-53,420),mid,1.7,True)
    for side in (-1,1):l(-62,420*side,303,420*side,rule,1.4,'5 6')
    rect(437,256,126,44,white);label(500,284,'翼展 840',ink,19)
    A=[(0,-40),(0,40),(320,420),(484,420),(484,379),(464,379),(464,68),(484,68),(484,-68),(464,-68),(464,-379),(484,-379),(484,-420),(320,-420)]
    poly(xy(A),pale,ink,2.8)
    l(0,0,525,0,gray,1.5,'5 5')
    poly(xy([(0,-29),(0,29),(275,29),(275,-29)]),mint,teal,2)
    for u in [14,25,36,47,247,258]:l(u,-16,u,16,teal,3)
    poly(xy([(275,-29),(275,29),(312,29),(312,-29)]),gray,mid)
    label(*p(145,0),'H',teal,24);label(*p(302,0),'C')
    for u in [60,230]:
        dot(*p(u,17),5,rust);l(u,-34,u,-24,blue,7)
    l(326,-326,326,326,ink,6)
    for side,k in [(-1,'L'),(1,'R')]:
        l(54,29.54*side,313,304*side,mid,3.2,'9 5')
        l(320,417.5*side,545,417.5*side,ink,5)
        poly(xy([(464,69*side),(464,378*side),(525,378*side),(525,69*side)]),mint,teal,2.5)
        poly(xy([(484,379*side),(484,420*side),(525,420*side),(525,379*side)]),gold,edge,2)
        label(*p(510,399*side),'T'+k,edge,16)
        label(*p(506,224*side),'E'+k+'   升降副翼',teal,20)
        a,b=p(351,223.5*side);rect(a-14,b-7,28,14,blue)
        l(357,223.5*side,475,223.5*side,blue,2.7)
        label(*p(408,291*side),'舵机 '+k,blue,17)
        label(*p(370,355*side),'F'+k,ink,18)
        label(*p(236,186*side),'Y'+k,mid,17)
    poly(xy([(484,-68),(484,68),(525,68),(525,-68)]),gold,edge,2)
    l(374,0,525,0,ink,5)
    label(*p(512,33),'T0',edge,18);label(*p(427,26),'K',ink)
    label(*p(356,0),'X326    上杆 RT / 下杆 RB',ink,18)
    label(*p(179,-87),'A',ink,26);label(*p(179,87),'A',ink,26)
    label(500,315,'机头',teal,18)
    line(405,327,461,327,mid);text(393,333,'X0',19,mid,700,'end')
    title(139,380,'左翼  L',21);title(773,380,'右翼  R',21)
    title(140,435,'左边装合页',18,blue);title(753,435,'右边装磁铁',18,rust)
    arrow(251,430,464,382,blue);arrow(738,430,520,382,rust)
    arrow(923,y,923,y+525*s,mid,1.7,True)
    rect(895,541,55,52,white);label(922,573,'525',ink,18)
    text(122,844,'实线为上表面或可见外缘，虚线 YL / YR 为翼底斜碳杆。两侧翼尖向后伸出 20。',18,mid)
    line(54,861,946,861)
    head(903,'02','按下面的顺序动手','附册按原工序编号逐项勾选')
    item(54,952,'1','清点和标线   ·   第 1 章',['核对 17 件，称净重。X 从机头向后量。','先用纸胶带试拼后缘，不上胶。'])
    item(508,952,'2','下料和试胶   ·   第 2–3 章',['先看图 02 的余料排法，再看图 03。','先做试件，木件与碳杆分别验证。'])
    item(54,1066,'3','断电试摆   ·   第 4 章',['按图 04 摆真插头、惰性假电池。','核准孔位、绑带和线束，再开孔。'])
    item(508,1066,'4','装配和检查   ·   第 5–11 章',['先做翼面、腹脊、前座，再装舵面。','电装和舱盖最后装，复称并测重心。'])
    note(1171,'固定后缘与活动舵面要分开处理',[
        '橙色 T0、TL、TR 从 X484 接到 X525，用试过的泡沫胶平接，固化后可跨贴短纤维带。',
        '绿色 EL、ER 沿 X464 用纤维胶带作铰链，两端各留 1。底面倒角，活动缝保持无胶。',
        '刀锯、胶和电气由成人操作。加工前拆桨、断电、移开电池。'],151)
    return close()

def cutlist():
    sheets=[[] for _ in range(6)]
    with F1.open(encoding='utf-8-sig') as f:
        for row in list(csv.reader(f))[1:]:
            if row[0].startswith('椴木 '):
                sheets[int(row[0][-1])-1].append((row[1],*map(float,row[4:8]),False))
    assert sum(map(len,sheets))==15
    for u in [52,64,76,88]:sheets[0].append(('撑',u,36,10,10,True))
    for n in [1,2]:sheets[n].append(('背',78,33,20,14,True))
    for n in [4,5]:sheets[n].append(('台',63,33,16,14,True))
    for sh in sheets:
        for _,u,v,w,h,_ in sh:assert 0<=u<=100-w and 0<=v<=50-h
        for (_,u,v,w,h,_),(_,a,b,c,d,_) in combinations(sh,2):
            assert hypot(max(u-a-c,a-u-w,0),max(v-b-d,b-v-h,0))>=2
    return sheets

def stock():
    page(2,'用现有木板做两套托台','先量每张木板的长、宽和厚度。下图按 100 × 50 × 3 排样，实物偏差和锯缝另核。','木件胶接','bond-QL')
    head(242,'01','六张椴木层板排样','浅蓝为原有 15 件     /     橙色为新增 8 件')
    for i,sh in enumerate(cutlist()):
        x=54+306*(i%3);y=312+201*(i//3);s=2.79
        title(x,y-16,f'{i+1:02}   '+['四片三角撑','前托台背板','后托台背板','保留原排样','前托台台板','后托台台板'][i],19,ink)
        rect(x,y,100*s,50*s,white,mid,2)
        for k,u,v,w,h,new in sh:
            X=x+u*s;Y=y+v*s;W=w*s;H=h*s
            rect(X,Y,W,H,gold if new else ice,edge if new else mid,1.4)
            if k=='撑':
                poly([(X,Y),(X+W,Y+H),(X,Y+H)],white,edge,1.3)
            else:label(X+W/2,Y+H/2+6,k,edge if new else ink,16 if w<20 else 18)
    rect(54,676,892,147,pale)
    title(74,709,'从每张板左上角量，向右为 u，向下为 v',20)
    for j,(mat,u,ext) in enumerate([
            ('1 号板','u 52、64、76、88   /   v 36','每格 10 × 10，留一片直角三角撑。'),
            ('2、3 号板','u 78   /   v 33','各取 20 × 14 背板一块。'),
            ('5、6 号板','u 63   /   v 33','各取 16 × 14 台板一块。')]):
        Y=742+j*30
        title(74,Y,mat,18,teal);text(217,Y,u,18);text(560,Y,ext,18)
    text(54,856,'名义最小件距 2。沿废料侧下锯，先试锯一刀。锯缝太宽就另取边料，勿缩小结构件。',18,mid)
    line(54,880,946,880)
    head(921,'02','两种胶和纤维胶带怎么分','先看胶瓶适用材料，再用同批余料验证')
    rows=[
       ('木 ↔ 木','托台四件、P0 与木端面、W0 和 W1','环氧 AB 胶按说明混匀，薄涂重合面，夹正至完全固化。'),
       ('木 ↔ 碳杆','斜杆端与 U、J，V、Q 跨木块和杆','环氧 AB 胶须适配复材与木材。只涂接触线及木件重合面。'),
       ('有一面是 PP','木背板贴 SR、杆贴翼、板件互粘','先试泡沫胶，逐种确认适配。合页只薄粘叶片，避开转轴。'),
       ('磁铁 ↔ 盖或台','盖下为 PP，台板为木材','盖下试泡沫胶，台上用环氧 AB 胶。只涂背面，固化后跨贴纤维带。'),
       ('胶带与紧固件','舵面铰链、跨缝、防脱、可拆件','20 宽纤维胶带先试弯折与剥离。电机用螺栓，电池用双绑带。')]
    for i,(mat,part,glue) in enumerate(rows):
        Y=942+56*i
        rect(54,Y,892,56,pale if i%2==0 else white)
        title(69,Y+35,mat,18,teal)
        text(231,Y+23,part,16,mid);text(231,Y+47,glue,18,ink,500)
    rect(54,1241,892,83,peach)
    title(71,1273,'胶面和贴带区留白。两种胶分面施用，不要混在一起或直接叠涂。',19,rust)
    text(71,1304,'木头、碳杆、磁铁和铰链分别做试片。等到完全固化，再试剥离、弯扭与反复开合。',18)
    return close()

def exploded():
    # Camera above the inside of the bay. u runs aft, v runs into the bay, z up.
    def p(u,v,z):return (263+10*u-7*v,554+3.6*u+4.6*v-10*z)
    def face(pts,c):poly([p(*a) for a in pts],c,edge,1.8)
    def box(a,b,c,d,e,f):
        face([(b,c,e),(b,d,e),(b,d,f),(b,c,f)],'#cb8d46')
        face([(a,d,e),(b,d,e),(b,d,f),(a,d,f)],'#e8ad62')
        face([(a,c,f),(b,c,f),(b,d,f),(a,d,f)],wood)
    for u in [-8,8]:
        for v in [0,14]: line(*p(u,v,12),*p(u,v,0),gray,1.5,'6 5')
    box(-10,10,0,3,-14,0)
    # Two gussets drawn offset into the cabin to show their bonding faces.
    for a in (-8,5):
        b=a+3;c=10;d=c+10
        face([(b,c,0),(b,d,0),(b,c,-10)],'#cc8d48')
        face([(a,d,0),(b,d,0),(b,c,-10),(a,c,-10)],'#f5bc73')
        face([(a,c,0),(b,c,0),(b,d,0),(a,d,0)],'#ffe7bd')
        line(*p(a,c,0),*p(a,c,-10),edge,1.5)
        arrow(*p(a+1.5,9,-2),*p(a+1.5,3.4,-2),teal,2)
    box(-8,8,0,14,12,15)
    # Physical disc radius 5, projected as a polygon.
    from math import cos,sin,pi
    def ring(z):return [p(5*cos(i*pi/36),7+5*sin(i*pi/36),z) for i in range(72)]
    for j in range(10):poly(ring(18+j*.2),blue,blue,1)
    poly(ring(20),'#9acef1',blue,2)
    arrow(111,441,111,514,teal,2.5)
    def call(xx,yy,txt,target,left=False):
        text(xx,yy,txt,17,ink,700,'end' if left else 'start')
        a=xx-6 if not left else xx+6
        line(a,yy-5,*target,mid,1.6);dot(*target,3.6,mid)
    call(348,349,'台上磁铁',p(3,7,20))
    call(377,436,'台板',p(6,5,15))
    call(402,623,'背板',p(9,3,-4))
    label(204,777,'前后各一片三角撑',ink,17);line(248,754,*p(6.5,16,-3),mid,1.6);dot(*p(6.5,16,-3),3.6,mid)
    line(155,754,*p(-6.5,15,-4),mid,1.6);dot(*p(-6.5,15,-4),3.6,mid)

def bracket():
    page(3,'右舱壁的磁铁托台怎么粘','前托台 BF、后托台 BR 结构相同。先在桌上拼好木件，量完磁铁总厚再粘舱壁。','拼托台 3D','bond-BFwood')
    head(241,'01','一套托台，四件木料','台板 16 × 14     /     背板 20 × 14     /     三角撑直角边各 10')
    rect(54,272,420,528,pale)
    title(74,307,'从舱内看  /  分解',19,mid)
    exploded()
    title(508,307,'穿过前撑的剖面  /  合盖',19,mid)
    # Orthographic section at X54 with magnets projected from X60. Z in mm.
    x=534;y=386;s=11.48
    def pos(Y,Z):return x+Y*s,y+(45.5-Z)*s
    def block(a,b,c,d,col,sc=ink):
        rect(*pos(a,d),(b-a)*s,(d-c)*s,col,sc,1.6)
    block(0,29,45.5,50.5,ice,blue)
    block(24,29,13.5,45.5,ice,blue)
    # Nominal t=3, illustrative h=4.7, 0.35 per side including glue/tape.
    block(10,24,37.8,40.8,wood,edge);block(21,24,23.8,37.8,wood,edge)
    block(21,24,13.5,21.5,'#e9d9bd',edge)
    poly([pos(11,37.8),pos(21,37.8),pos(21,27.8)],gold,edge,2)
    for z,col in [(40.8,teal),(43.15,blue)]:
        block(12,22,z,z+2.35,col,white)
    line(*pos(12,45.5),*pos(22,45.5),rust,3.4)
    line(*pos(12,40.8),*pos(22,40.8),violet,3.4)
    line(*pos(24,23.8),*pos(24,40.8),rust,5)
    line(*pos(21,37.8),*pos(21,27.8),violet,3.4)
    line(*pos(11,37.8),*pos(23.8,37.8),violet,3.4)
    label(*pos(7,47.45),'H   盖板',blue,18)
    label(*pos(26.5,34),'SR',blue,18)
    label(*pos(22.5,17),'PR',edge,15)
    label(*pos(17,43.48),'盖下磁铁',white,15);label(*pos(17,41.12),'台上磁铁',white,15)
    label(*pos(16.5,38.8),'台板',edge,16)
    for z in [40.8,45.5]:line(*pos(6,z),*pos(11.5,z),mid,1.4,'5 3')
    arrow(*pos(7,40.8),*pos(7,45.5),mid,1.6,True)
    label(*pos(4,42.65),'h',rust,20)
    text(531,487,'舱内',17,mid)
    text(512,545,'直角边涂 AB 胶',17,violet,700);arrow(645,538,*pos(18.1,37.8),violet)
    text(554,580,'竖背板',17,edge,700);arrow(618,574,*pos(22,29),edge)
    for z in [23.8,21.5]:line(*pos(12,z),*pos(21,z),rust,1.6,'5 3')
    arrow(*pos(13,23.8),*pos(13,21.5),rust,1.7,True)
    title(536,647,'净空约 2.3',18,rust)
    text(532,712,'示例 h = 4.7',16,mid);text(532,738,'磁铁投影到剖面',16,mid)
    line(506,778,533,778,violet,5);text(542,784,'AB 胶拼木',17,violet,700)
    line(651,778,678,778,rust,5);text(687,784,'泡沫胶贴右壁',17,rust,700)
    line(54,820,946,820)
    head(858,'02','先做一套独立试件，再装正式件','机头向后 X60、X230    /    磁铁距盖右边 12')
    item(54,907,'1','环氧 AB 胶拼木件',['台板长边沿机身，底面粘背板上端。','贴壁面齐平，背板前后各多出 2。'])
    item(507,907,'2','装两片三角撑',['靠齐台板前后端。两直角边薄涂 AB 胶，','贴台板底和背板内面，斜边朝下。'])
    item(54,1020,'3','标极性，磁铁只粘背面',['台上用 AB 胶，盖下试泡沫胶。固化再','跨贴纤维胶带，分别量吸合总厚 h。'])
    item(507,1020,'4','从右壁上沿往下量 h',['确认盖平、前背板不碰 PR。泡沫胶','薄涂背板外面和台板窄边，夹正。'])
    note(1114,'实测前托台下方净空，示例 2.3 mm',[
        '可用高度按 45.5 − 21.5 = 24 算。减去 h、台板厚和背板高 14，才是 PR 上方净空。',
        '木厚 3、h 为 4.6–4.8 时约余 2.2–2.4。胶缝和误差还会占空间，请用试件复测。',
        '试件完全固化后开合 20 次，若翘皮、松动或卡滞就停。正式件另做，磁铁远离儿童。'],155)
    link('hatch-MF-0');title(55,1313,'查看舱盖开合动画  →',19,teal);end()
    text(945,1313,'实测   h 前 ______    h 后 ______    前净空 ______',18,mid,500,'end')
    return close()

def bay():
    page(4,'电调、插头和电池先试摆','先用真插头、绑带和等重惰性假块。图中红线是主电源，棕线是控制线，均留在舱内。','电调走线','power')
    head(241,'01','舱内俯视，机头在左','先试电池中心 X137     /     上边是飞机右侧')
    x=74;y=397;s=2.72
    def xx(v):return x+v*s
    def yy(v):return y-v*s
    def box(u,v,a,b,c,stroke=mid):rect(xx(u),yy(b),(v-u)*s,(b-a)*s,c,stroke,1.8)
    box(-3,0,-25,25,gold,edge);box(0,312,24,29,ice,blue);box(0,312,-29,-24,ice,blue)
    box(70,220,-19,19,peach,edge)
    box(8,66,-13,13,'#244966')
    label(xx(37),y+6,'电调 ESC',white,18)
    box(84,190,-17.5,17.5,mint,teal)
    for u in (120,166):box(u-5,u+5,-20,20,teal,teal)
    label(xx(137),y+5,'3S',teal,18)
    label(xx(180),y+5,'电池',teal,17)
    box(246,294,-13.5,13.5,ice,blue)
    for i in range(6):
        v=9-3*i
        box(231 if i<3 else 239,246,v-1.2,v+1.2,gold,edge)
    for u,v,U,V in [(66,-10,69,-22),(69,-22,212,-22),(212,-22,217,-19),(217,-19,218,-9),(218,-9,226,3),(226,3,231,3)]:
        line(xx(u),yy(v),xx(U),yy(V),edge,4)
    for u in [94,192]:dot(xx(u),yy(-22),5,edge)
    box(74,104,-15,1,gold,rust)
    label(xx(89),yy(-7)+6,'XT60',rust,17)
    line(xx(66),yy(-7),xx(74),yy(-7),rust,5)
    route=[(84,10),(81,10),(108,10),(112,6),(112,-3),(108,-7),(104,-7)]
    for (u,v),(U,V) in zip(route,route[1:]):line(xx(u),yy(v),xx(U),yy(V),rust,5)
    line(xx(275),yy(30),xx(275),yy(14),mid,2,'6 5')
    line(xx(275),yy(-14),xx(275),yy(-30),mid,2,'6 5')
    label(xx(270),y+6,'接收机',blue,19)
    label(xx(303),y+5,'C',mid,17)
    for u,t in [(60,'BF'),(230,'BR')]:
        box(u-8,u+8,10,24,gold,edge)
        dot(xx(u),yy(17),s*5,white,rust,2)
        line(xx(u),yy(23),xx(u),yy(35),rust,1.5)
        label(xx(u),yy(37),f'{t}  X{u}',rust,17)
        line(xx(u-3),yy(-29),xx(u+3),yy(-29),blue,9)
    for u,t in [(0,'X0'),(70,'X70'),(137,'X137'),(220,'X220'),(275,'X275'),(312,'X312')]:
        line(xx(u),yy(-30),xx(u),yy(-34),mid,1.7)
        label(xx(u),yy(-42),t,mid,17)
    text(63,295,'P0',18,edge,700);text(399,295,'右舱壁 SR',18,blue,700)
    label(799,yy(37),'插针试朝机头',blue,17);arrow(862,306,758,306,blue)
    text(54,554,'电调 X8–66。接收机 X246–294，插头朝前至 X231。控制线在左壁 X94、192 处固定。',18,mid)
    line(54,579,946,579)
    head(619,'02','两种电调位置，前后余量怎样变化','比较电池前限 X125，假块前缘在 X72')
    # Lengths to scale on the longitudinal axis. M3 projection not a measured size.
    for i,(a,b,cap,detail) in enumerate([(2,60,'原模型','P0 后仅留 2，可能顶螺母'),(8,66,'后移 6 试摆','后端距电池前缘仅 6')]):
        z=652+i*84
        title(54,z+22,cap,19)
        text(54,z+50,detail,16,mid)
        X=lambda v:321+6.15*v
        rect(X(0)-8,z,8,52,gold,edge)
        rect(X(a),z+4,58*6.15,44,'#244966')
        rect(X(72),z+4,27*6.15,44,mint,teal)
        rect(X(0),z+12,7*6.15,28,'#ed8660',rust)
        label(X((a+b)/2),z+33,f'ESC    X{a} – {b}',white,19)
        label(X(85),z+33,'电池    X72 起',teal,17)
        label(X((b+72)/2),z+33,72-b,rust,19)
    text(54,827,'橙块按螺母突出 7 示意。若同处实占 5–7，电调移到 X8 后只剩 1–3，距托板前端 4。',18,mid)
    rect(54,855,892,128,peach)
    title(76,890,'把 XT60 提到第一道绑带前方，别塞进电调和电池的缝隙。',21,rust)
    text(76,925,'插合外廓暂按 30 × 16 × 10。X74–104、偏左 7、Z34–44，上下只余 1.5。用真接头',19)
    text(76,956,'试插拔、合盖和弯折。先松限位带、移开接头再换电。不压电芯、不挡风，不够就改排。',19)
    head(1027,'03','定孔和封舱前再查三项','拆桨、断电，斜盖 C 暂用可揭带')
    for j,(t,txt) in enumerate([
        ('接收机','后端距斜盖竖直约 5.9。加魔术贴后试合盖，确认线头能插拔。'),
        ('舵机线','试接 CH1 右、CH2 左、CH3 电调。原线短才用直延长线，跨杆加护套。'),
        ('开合与固定','0–90° 无夹线。两道带独立固定电池，磁铁只扣盖。铰链带须试弯折。')]):
        y2=1072+j*44
        rect(56,y2-17,19,19,white,teal,2)
        title(91,y2,t,18,teal)
        text(222,y2,txt,18)
    rect(54,1190,892,130,pale)
    title(73,1221,'最后测重心   /   以下是估算，装机后用双秤复测',20,ink)
    text(73,1254,'两套木托台估约 2.17 g、四磁铁实称 3.6 g 均已计入，总计约 594.0 g。整套称重时勿重复加。',18)
    text(73,1285,'电池在 X137，电调与接收机后移后估算 X186.9。X186.4 为旧纸样试摆线，先不配重。',18)
    return close()

if __name__=='__main__':
    import sys
    from playwright.sync_api import sync_playwright
    style='@page{size:A4 portrait;margin:0}body{margin:0;font-family:"Noto Sans CJK SC",sans-serif}main{width:210mm;height:296.95mm;break-after:page}main:last-child{break-after:auto}svg{display:block}'
    markup='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>DD01 v0.4 装配复核图</title><style>'+style+'</style><body>'+''.join(f() for f in (overview,stock,bracket,bay))+'</body></html>'
    import shutil
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
        pg=b.new_page()
        pg.set_content(markup)
        pg.evaluate('document.fonts.ready')
        print('overflow',pg.evaluate("""[...document.querySelectorAll("text")].filter(el=>el.getBBox().x+el.getBBox().width>961||el.getBBox().x<32).map(el=>el.textContent)"""))
        pg.pdf(path=sys.argv[1],print_background=True,prefer_css_page_size=True)
        b.close()
