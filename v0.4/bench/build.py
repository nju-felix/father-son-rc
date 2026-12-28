"""Build the illustrated DD01 workshop insert from the R4 aircraft drawings."""
from pathlib import Path
import sys, shutil, base64, json
import fitz
from playwright.sync_api import sync_playwright

here=Path(__file__).resolve().parent
site='https://nju-felix.github.io/father-son-rc/#'
fs='https://www.flysky-eu.com/manuals/fs-i6x.pdf'
fly='https://www.flysky-cn.com/ia6b-canshu'
hw='https://www.hobbywing.com/en/uploads/file/20250930/64b726be7a56c9f415385f77683cdc46.pdf'
neutral='https://www.horizonhobby.com/on/demandware.static/Sites-horizon-us-Site/Sites-horizon-master/default/Manuals/EFL4350-Manual-EN.pdf#page=9'
rod='https://www.horizonhobby.com/on/demandware.static/Sites-horizon-us-Site/Sites-horizon-master/default/Manuals/JRP9241-manual.pdf#page=67'
ink='#153549'; teal='#006e68'; sea='#deefeb'; mid='#436174'; bg='#f1f6f7'; paper='#fff'
wood='#fbd59b'; edge='#955c20'; pp='#bee2ed'; blue='#1c6284'; carbon='#314655'
ab='#9042bc'; foam='#d6581e'; red='#a33718'; green='#007d70'; ivory='#fff3de'
chapters=[]
def t(x,y,a,z=19,c=ink,m='middle',w=600):
    return f'<text x="{x}" y="{y}" font-size="{z}" font-weight="{w}" text-anchor="{m}" fill="{c}">{a}</text>'
def r(x,y,w,h,c,stroke='none',sw=1.8,rr=3,dash=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{stroke}" stroke-width="{sw}" rx="{rr}" stroke-dasharray="{dash or "none"}"/>'
def l(x,y,u,v,c=mid,w=2,dashed=''):
    return f'<path d="M{x} {y} L{u} {v}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dashed or "none"}"/>'
def path(d,c='none',s=ink,w=2):
    return f'<path d="{d}" fill="{c}" stroke="{s}" stroke-width="{w}" stroke-linejoin="round"/>'
def circle(x,y,d,c,s='none',sw=2):
    return f'<circle cx="{x}" cy="{y}" r="{d}" fill="{c}" stroke="{s}" stroke-width="{sw}"/>'
def arrow(x,y,u,v,c=teal,w=3):
    from math import atan2,cos,sin
    a=atan2(v-y,u-x)
    return l(x,y,u,v,c,w)+path(f'M{u-12*cos(a-.47)} {v-12*sin(a-.47)} L{u} {v} L{u-12*cos(a+.47)} {v-12*sin(a+.47)}',s=c,w=w)
def svg(h,b,title):
    return f'<figure><svg viewBox="0 0 750 {h}" role="img" aria-label="{title}" xmlns="http://www.w3.org/2000/svg"><title>{title}</title>{b}</svg></figure>'
def pill(x,y,w,label,c=teal):
    return r(x,y,w,32,c,rr=6)+t(x+w/2,y+23,label,18,paper)
def txt(title,body):
    return '<div class="row"><b>'+title+'</b><span>'+body+'</span></div>'
def box(s,warning=False):
    return '<aside class="'+('warn' if warning else '')+'">'+s+'</aside>'
def sub(s):
    return '<h2>'+s+'</h2>'
def links(*pairs):
    return '<div class="jump">'+''.join(f'<a href="{url if url.startswith(("http","#")) else site+url}">{name} ↗</a>' for url,name in pairs)+'</div>'
def page(key,name,desc,body,*sources):
    n=len(chapters)+1
    part='电装与操纵' if n<=4 else '椴木安装'
    tag='机身不通电' if n in (1,2) else '成人操作 · 拆桨' if n in (3,4) else '单位 mm · 示意图'
    chapters.append((key,name,f"""<section id="{key}"><header><strong>DD01　纸燕 840</strong><span>v0.4 R4　 /　 {part}</span><em>{n:02}</em></header>
    <h1>{name}</h1><div class="intro">{desc}</div><article>{body}</article>
    <footer>{links(*sources)}<div class="base"><a href="#pilot">遥控器　01</a>　<a href="#map">木件总图　05</a><span>{tag}</span><b>{n:02}　/　11</b></div></footer></section>"""))

# Key positions and LCD content redrawn from the FS-i6X manual, sections 2.2 and 5.10.
s=path('M245 74V35H505V74','none',mid,9)+r(346,14,58,52,ink,rr=9)
s+=path('M148 114 L178 59 H328 L342 48 H408 L422 59 H572 L602 114 V378 L577 402 H173 L148 378 Z','#213e50',ink,3)
for x in (188,225,525,562):
    s+=circle(x,83,11,mid,'#c0d5df')+l(x,85,x-3,50,'#7998a9',7)
for x,y in [(241,213),(509,169)]:
    s+=circle(x,169,76,'#496374',ink,3)+circle(x,169,62,'#172f40','#87a1ac',2)
    s+=l(x-58,169,x+58,169,'#506877')+l(x,111,x,227,'#506877')
    s+=circle(x,y,18,wood if x==241 else '#62ded0',paper,2)+circle(x,y,9,ink)
    s+=r(x-35,249,70,11,'#90acbc')+r(x-8,245,16,19,paper)
for x in (329,412):
    s+=r(x,138,11,62,'#90acbc')+r(x-4,161,19,16,paper)
s+=r(292,278,166,106,'#d1ebcf',ink,3,6)+t(375,312,'FS-i6X',24)+t(375,341,'DD01',19,teal)+t(375,365,'AFHDS 2A',16)
for x,name,yy in ((223,'UP',289),(223,'DOWN',325),(524,'OK',289),(524,'CANCEL',325)):
    s+=r(x-35,yy-13,70,26,'#79ded1' if x==524 else paper,rr=5)+t(x,yy+6,name,16)
s+=circle(223,370,15,'#fed096')+r(507,354,34,32,mid,paper)+r(510,356,28,11,wood)
for y,a,b in [(295,'向上 / 加','进入 / 换行'),(331,'向下 / 减','长按保存'),(377,'对码键','电源')]:
    s+=t(126,y,a,19,mid,'end')+t(623,y,b,19,mid,'start')+l(134,y-6,181,y-6,teal)+l(566,y-6,617,y-6,teal)
s+=t(72,140,'左手油门',20,edge)+t(72,172,'拉到底',22,edge)+arrow(70,188,70,236,edge)
s+=t(675,140,'右手操纵',20,teal)+t(675,172,'先松手',22,teal)+t(675,202,'自然居中',18,teal)
s+=t(375,101,'Mode 2',20,paper)
page('pilot','先认按键，再选飞机模型','适用富斯 FS-i6X ＋ iA6B ＋ 两只 MG90S。暂不接飞机电池，只开遥控器。',
 svg(424,s,'FS-i6X 正面按键与左右摇杆示意')+
 txt('1　确认手型','按左手油门 Mode 2 说明。左杆上下能停住，右杆上下左右松手回中。若油门在右手，先查 Sticks mode 和实际摇杆，别只改软件。')+
 txt('2　正常开机','左杆拉到底。打开右下电源，若出现开关警告，按提示复位各开关，正常开机不用按 BIND。主画面长按 OK，进入菜单。')+
 txt('3　选空模型','选 System setup → Model select。用 UP / DOWN 找未用的模型位，长按 CANCEL 保存。可用 Model name 命名 DD01，保留其他飞机的设置。')+
 txt('4　选固定翼','System setup → Type select，选固定翼或飞机／滑翔机图标。长按 CANCEL 保存。RX setup → RF standard 核对 AFHDS 2A。')+
 box('<b>记住按键位置</b>　屏幕左侧两键选项或改数值，右上 OK 短按确认或换行，右下 CANCEL 长按到返回上级才保存。画面为示意，固件文字可能不同。'),
 (fs+'#page=8','富斯按键图'),(fs+'#page=22','模型类型'),(fly,'iA6B 规格'))

s=r(16,12,310,260,'#d9ece3',ink,4,13)+r(31,26,280,50,ink)+t(171,59,'Functions setup',25,paper)
for j,name in enumerate(['Display','Subtrim','Mixes','Elevon','V tail']):
    y=103+j*36
    if j==3:s+=r(34,y-26,274,34,teal)
    s+=t(54,y,('▶  ' if j==3 else '    ')+name,22,paper if j==3 else ink,'start')
s+=arrow(342,137,407,137)+t(375,117,'OK',21,teal)
s+=r(424,12,310,260,'#d9ece3',ink,4,13)+r(439,26,280,50,ink)+t(579,59,'Elevon',25,paper)
for i,(a,b) in enumerate([('▶ Elevon','On'),('Ch1','50%'),('Ch2','50%')]):
    s+=t(455,111+i*40,a,24,ink,'start')+t(693,111+i*40,b,24,teal,'end')
s+=l(448,207,710,207,mid)+t(578,244,'长按 CANCEL 保存',21,teal)
s+=t(171,304,'按名称找，省略了其他项',17,mid)+t(579,304,'台架观察用 · 舵机先空载',17,mid)
page('mix','开启 Elevon 飞翼混控','右杆上下控制俯仰，左右控制滚转。两只舵机各占一条通道，由遥控器把两个动作组合起来。',
 svg(323,s,'飞翼混控选择与参数设置')+
 txt('1　调零','主画面把右杆旁的上下微调和下方的左右微调拨到屏幕中心标记。进入 Functions setup → Subtrim，短按 OK 选择 Ch1、Ch2，用 UP / DOWN 分别调到中心，再长按 CANCEL。')+
 txt('2　进菜单','回到功能设置，用 DOWN 找 Elevon（升降副翼），短按 OK。先保持自定义 Mixes 和 V tail 关闭，避免重复混控。')+
 txt('3　逐行设','第一行用 UP / DOWN 切到 On。短按 OK 到 Ch1，调 50%。再短按 OK 到 Ch2，调 50%。长按 CANCEL 保存。再次进入确认三项没有变。')+
 txt('4　看输出','飞机仍断电。进入 Functions setup → Display，只轻推右杆。上下、左右任一动作都应使 Ch1 和 Ch2 两条输出变化，松手回中，Ch3 保持最低。用 CANCEL 退出。')+
 box('<b>Display 里不要长按 OK。</b> 这会启动全通道自动扫动。50% / 50% 取自手册示例，只用来空载看动作，不能当作首飞舵量。',True)+
 box('若找不到 Elevon，先查固定翼机型。若仅一路通道动，先重查 On 和保存结果。确认两路都正常后才接接收机。油门锁未验证时勿依赖开关，三相线始终断开。'),
 (fs+'#page=19','富斯混控示例'),(fs+'#page=17','通道显示与微调'),(fs+'#page=16','通道反向'))

# Wiring diagram shows the three active columns only.
s=r(12,144,142,79,ink,rr=12)+t(83,177,'3S 电池',23,paper)+t(83,204,'最后接',18,wood)
s+=l(154,176,240,176,'#d5453b',6)+l(154,191,240,191,ink,6)+r(175,166,44,34,'#ffc54b',edge,2,4)+l(198,166,198,200,edge)+t(196,147,'XT60',17,edge)
s+=r(240,132,160,105,'#2e546b',ink,2,8)+t(320,164,'30A V2',23,paper)+t(320,192,'电调',19,paper)+t(320,220,'BEC  5 V',18,'#9ef0df')
for i in range(3):
    x=270+i*47
    s+=l(x,132,x,85,ink,6)+r(x-8,67,16,26,red,rr=4)
s+=t(316,29,'电机三相拔开',18,red)+t(316,54,'每根分别绝缘',18,red)
s+=r(482,115,180,141,ink,rr=10)
for j,tag in enumerate(['1','2','3']):
    x=522+50*j
    s+=t(x,142,'CH'+tag,17,paper)
    for i,col in enumerate(['#ff9c3d' if j!=2 else paper,'#ed5959','#9d6144' if j!=2 else '#152735']):
        s+=circle(x,165+32*i,9,col,'#f1e9cb',1.3)
for i,m in enumerate(['S','+','−']):s+=t(678,171+i*32,m,19,teal,'start')+t(707,171+i*32,['信号','正','负'][i],16,teal,'start')
s+=r(428,12,129,59,teal,rr=7)+t(492,38,'右舵机',19,paper)+t(492,59,'MG90S',16,paper)
s+=r(588,12,145,59,teal,rr=7)+t(661,38,'左舵机',19,paper)+t(661,59,'MG90S',16,paper)
s+=path('M492 71 V89 H522 V112 M660 71 V89 H572 V112',s=teal,w=5)
s+=path('M400 189 H436 V295 H622 V256',s=blue,w=6)+t(551,282,'iA6B',20,ink)+t(530,322,'电调三芯插头插 CH3',19,blue)
s+=t(182,267,'电池只接电调主头',19,red)+t(182,296,'不接接收机或舵机',19,red)
page('power','用电调供电，让舵机自行回中','回中就是让舵机收到中位指令，自己转到对应位置。电调内置的 BEC 负责降压供电。',
 svg(340,s,'电池经电调的 BEC 向接收机和两路舵机供电，三相线断开')+
 txt('1　先断电','成人操作。拆桨，断开电机三根线，端头分别包好绝缘。把两只舵机固定在桌上，轴周围留空。不装摆臂，不接钢丝。')+
 txt('2　按列插','本机试接右 CH1、左 CH2、电调三芯 CH3。每个插头沿一列三针插入。对实物 S / + / −。舵机常见橙 / 红 / 棕，电调白 / 红 / 黑。不用 Y 线，不另接电源。')+
 txt('3　再上电','先开遥控器，选 DD01，油门最低，确认油门锁保持最低输出。松开右杆，核准主头、极性和 5 V BEC 后才接电池。确认接收机已连接，RX setup → Output mode 选 PWM，关闭 PPM。')+
 txt('4　看回中','轻动右杆再松手，重复三次。两个输出轴每次都要回到同一位置。已在中位时上电可能不动。先拔电池，再关遥控器。禁止用手强拧轴。')+
 box('<b>若没有响应</b>　先断开电池查插头、通道与供电。套装通常已对码。确需重对时，拆桨并隔离电机，两端关机。把对码短接头插 B/VCC，用 CH3 的 BEC 给接收机供电。按住 BIND 开遥控器，完成对码后先断接收机电，再拔短接头。按第 3 步正常重启。',True),
 ('plug-rx3','3D 插头'),(fs+'#page=12','对码'),(fs+'#page=27','PWM'),(hw,'好盈电调'))

s=r(24,128,703,32,pp,blue)+r(77,69,144,59,blue,ink,2,6)+t(111,111,'舵机',17,paper)
s+=r(147,46,19,54,wood,edge,2,5)+circle(157,95,10,ink)+circle(157,46,7,ink)
s+=l(157,46,595,46,carbon,6)+r(143,34,28,23,'#ffc768',edge)+path('M179 46 V67 H157',s=teal,w=3)
s+=path('M575 128 L589 46 L602 46 L626 128Z',wood,edge,2)+circle(595,46,6,ink)+l(570,127,570,161,teal,5)
s+=t(208,25,'快调器',17,edge)+t(381,28,'同侧钢丝拉杆',19)+t(601,27,'舵角',18,edge)+t(266,80,'≈ 90°',18,teal)
s+=t(395,151,'主翼',18,blue)+t(650,151,'活动舵面',17,blue)
s+=t(375,190,'侧视示意 · 先调摆臂，再调钢丝长度。高度按实物。',17,mid)
arm=svg(203,s,'回中后装摆臂，摆臂与拉杆接近直角')
di=''
# Tail view. The moving areas are deliberately exaggerated.
for i,(label,left,right) in enumerate([('后拉 · 抬头',1,1),('前推 · 低头',-1,-1),('向右 · 右滚',-1,1),('向左 · 左滚',1,-1)]):
    x=i*186+4
    di+=r(x,5,179,177,bg,rr=8)+t(x+89,33,label,19)
    di+=circle(x+89,69,25,paper,'#c7dade')
    a,b=[(0,16),(0,-16),(16,0),(-16,0)][i]
    di+=arrow(x+89-a*.68,69-b*.68,x+89+a,69+b,teal,3)
    di+=l(x+10,127,x+169,127,mid,2,'4 4')+path(f'M{x+73} 126 l16 11 l16 -11',s=mid,w=4)
    for j,d in enumerate((left,right)):
        u=x+13+j*91
        col=teal if d>0 else red
        di+=l(u,127-16*d,u+58,127-16*d,col,7)+arrow(u+29,127+11*d,u+29,127-23*d,col,3)
        di+=t(u+29,170,('左','右')[j]+('上' if d>0 else '下'),17,col)
page('throw','断电装摆臂，再做四个动作','右杆松手后能反复回到中位，就断开飞机电池。若装摆臂时碰转了轴，卸下摆臂再回中。',
 arm+txt('1　装摆臂','摆臂套到轴齿上，选最接近与拉杆垂直的一齿，锁配套中心螺钉。快调器要能转动且有防脱件。左右分别连接，不交叉。')+
 txt('2　调钢丝','先让两片舵面与固定后缘齐平作台架基准。弯端穿舵角，直端穿快调器，调好长度锁紧，轻拉检查。不要照 118 mm 水平投影直接裁。')+
 sub('仍然拆桨、隔离电机。从机尾往机头看')+
 svg(189,di,'右杆四个方向和左右舵面后缘动作')+
 txt('3　从小到大','按第 3 页再上电。先小幅做四个动作，每次都松手。方向对后再慢试四角。若顶死、持续嗡鸣、抖动或接收机重启，立刻断电。')+
 txt('4　若方向错','后拉时哪边向下，断开电池后就在 Functions setup → Reverse 切换该路 Nor / Rev，长按 CANCEL 保存。若升降正确但滚转相反，断电互换 CH1、CH2 两只舵机插位并重贴标签。每改一次都复测。')+
 box('<b>禁止翻插头或反调 CH3 来改舵向。</b> 电机三相保持断开。齐平和混控百分比只供地面检查。实飞反翘量、限位、失控停机、重心和动力仍待验证。',True),
 ('plug-link','3D 快调器'),(neutral,'中位与连杆'),(rod,'摆臂角度'),('steps-11','地面检查'))

# Use the same XY convention on both plans to prevent left/right reversal.
# Reuse the actual GLB texture, keeping wood and dimension lines in front.
def uri(data,kind='png'):
    return f'data:image/{kind};base64,'+base64.b64encode(data).decode()
def paint_layer(under):
    glb=(here.parent/'DD01-v04.glb').read_bytes()
    end=20+int.from_bytes(glb[12:16],'little')
    doc=json.loads(glb[20:end])
    face=doc['extras']['dd01']['livery']['bottom' if under else 'top']
    view=doc['bufferViews'][doc['images'][face['image']]['bufferView']]
    start=end+8+view['byteOffset']
    data=uri(glb[start:start+view['byteLength']])
    return f'<image x="102" y="38" width="546" height="314.6" opacity=".46" href="{data}"/>'

def plan(under):
    b=''
    def xy(x,y):
        return (375+.65*y,38+.65*x)
    def rectxy(x,y,length,width):
        return r(*xy(x,y),width*.65,length*.65,wood,edge,1.5,0)
    b+=path('M349 38 H401 L648 246 V379 H102 V246 Z','#e4f2f5',blue,2)
    b+=paint_layer(under)
    for sign in (-1,1):
        u=375+sign*145.275
        b+=r(375+(68 if sign==1 else -378)*.65,340,310*.65,39,'#d0e4e8',blue,1,1)
        if under:
            b+=l(*xy(45,20*sign),*xy(313,304*sign),carbon,3)
            b+=rectxy(0,10 if sign>0 else -37,60,27)+rectxy(305,292 if sign>0 else -322,26,30)
        else:
            b+=l(u,266,u,349,mid,2,'4 4')
            b+=r(u-12,252,24,27,ivory,edge,2,2,'4 2')
            b+=rectxy(0,21 if sign>0 else -24,60,3)
    b+=l(102,250,648,250,carbon,2)
    b+=l(375,20,375,392,mid,1.5,'5 5')
    if under:
        for x in [6,106]:b+=rectxy(x,-11,100,22)
        notes=[(14,65,'UL ＋ VL',354,57),(736,65,'UR ＋ VR',396,57),(14,118,'D0 前滑靴',367,86),(736,145,'D1 后滑靴',382,147),(14,227,'JL ＋ QL',176,243),(736,227,'JR ＋ QR',574,243)]
        b+=t(375,309,'翼底透视   /   左右同上图',21,blue)
        b+=r(305,237,140,26,paper,rr=5)+t(375,256,'RB 下横杆',16,mid)
    else:
        b+=rectxy(-3,-25,4,50)
        for x in [70,145]:b+=rectxy(x,-19,75,38)
        for x in [60,230]:b+=rectxy(x-8,10,16,14)
        notes=[(14,44,'P0 防火墙',358,36),(14,87,'PL 左侧片',360,62),(736,44,'PR 右侧片',390,56),(736,88,'BF 前托台',391,77),(14,135,'W0 前托板',362,109),(14,181,'W1 后托板',362,156),(736,181,'BR 后托台',391,188),(14,309,'左舵机座',230,270),(736,309,'右舵机座',520,270)]
        b+=r(304,237,142,26,paper,rr=5)+t(375,256,'RT 上横杆',16,mid)+r(343,275,64,30,'#e4f2f5')+t(375,297,'翼顶',21,blue)
    for x,y,name,u,v in notes:
        left=x<375
        z=x+(117 if left else -117)
        b+=l(z,y-6,u,v,edge,1.7)+circle(u,v,3.3,edge)
        target={'P':'nose','W':'long','D':'long','B':'shelf','左':'seat','右':'seat'}.get(name[0],'nodes')
        b+=f'<a href="#{target}">'+t(x,y,name,19,teal,'start' if left else 'end')+'</a>'
    b+=t(375,21,'机头  X0',17,teal)
    return svg(394,b,'翼底木件位置' if under else '翼顶木件位置')
page('map','木件总图 · 先分翼顶和翼底','站在机尾朝机头看。L 为飞机左侧，R 为右侧。两图都把机头放在上面，X 从主翼鼻端向后量。',
 plan(False)+plan(True)+
 box('<b>15 件主木件 ＋ 8 件托台用料。</b> 另有左右各一套舵机座，虚线框为试位。点绿色名称看安装图。第 6 页看下料，第 7–11 页分组看。图上木件略放大，勿按图裁切。'),
 ('#cut','六板排样'),('#nodes','翼底'),('#nose','机头'),('#long','托板和滑靴'),('#seat','舵机座'),('#shelf','托台'))

sys.path.insert(0,str(here.parent/'review'))
from plates import cutlist
sheets=cutlist()
s=''
for i,sh in enumerate(sheets):
    x=10+376*(i%2);y=48+226*(i//2);a=3.46
    s+=t(x,y-13,'0'+str(i+1)+'  /  '+['前座与四片直角撑','前托板与前台背板','后托板与后台背板','两片滑靴耐磨条','左侧三件与前台板','右侧三件与后台板'][i],19,ink,'start')
    s+=r(x,y,100*a,50*a,paper,mid,2,0)
    for k,u,v,w,h,extra in sh:
        xx=x+u*a;yy=y+v*a
        s+=r(xx,yy,w*a,h*a,sea if extra else wood,teal if extra else edge,1.5,0)
        if k=='撑':
            s+=l(xx,yy+h*a,xx+w*a,yy,teal,2,'3 2')+t(xx+10,yy+14,'撑',11,teal)
        else:
            s+=t(xx+w*a/2,yy+h*a/2+(0 if w>=40 else 6),k,19,teal if extra else ink)
            if w>=40:s+=t(xx+w*a/2,yy+h*a/2+19,f'{w:g}×{h:g}',15,edge)
page('cut','六张椴木板怎么分','每张名义 100 × 50 × 3。先实测长度、宽度、厚度和锯缝。黄色为原有 15 件，绿色为两套磁铁托台的 8 件。',
 svg(684,s,'六张椴木板的零件排样')+
 txt('小件尺寸','JL、JR 各 11.5 × 30。QL、QR 各 26 × 30。背板 20 × 14、台板 16 × 14 各两片。每块 10 × 10 方坯沿对角线取一片直角撑，共四片。')+
 txt('先保留余料','两套舵机木座按实物另配。原料边缘若不方正，或实际锯缝吃掉排样间隙，先重排。原第 25 页只含黄色件，绿色件不要重复切。')+
 box('成人夹稳切割并防尘。下料后标朝向、去毛刺、称重，先拿余料做胶接与抗拔试验。排样示意不可当成 1∶1 纸样。'),
 ('https://github.com/nju-felix/father-son-rc/blob/DD01/v0.4/print/DD01-v04-A4.pdf','原套图第 25 页'),('steps-2','下料'),('steps-3','试胶'))

# Joint overlays. All lengths are measured on the wing base, X points right.
s=pill(9,10,168,'前端  U ＋ V')+t(211,33,'右翼翼底展开看　·　左侧镜像',18,mid,'start')
s+=r(44,44,669,231,'#e6f3f7',blue,2,1)
s+=r(79,142,360,128,wood,edge,2,1)+t(237,209,'U　45 × 16',21)
s+=path('M439 165 L539 59 L556 75 L439 199 Z',carbon,carbon,1)+l(439,165,439,199,ab,5)
s+=r(79,46,480,216,'none',ab,3,0,'9 6')+t(95,105,'V　60 × 27　覆盖虚线框',19,ab,'start')
s+=l(439,115,439,278,mid,1.4,'5 4')+t(602,90,'Y 斜杆',18,carbon)+t(79,302,'X0',17)+t(439,302,'X45',17)+t(559,302,'X60',17)
s+=t(659,218,'朝外翼 ↑',17,blue)+t(659,250,'向中线 ↓',17,blue)
s+=pill(9,327,168,'后端  J ＋ Q')+t(211,350,'Q 需要同时贴三处',18,mid,'start')
s+=r(46,387,649,197,'#e6f3f7',blue,2,1)
# 6 pixels per mm. Local origin X305 = 288, y292 = 575.
s+=r(336,395,69,180,wood,edge,2,1)+t(370,508,'J',23,ink)
s+=l(414,369,414,595,carbon,18)+path('M240 591 L336 490 V516 L253 604 Z',carbon,carbon,1)
s+=l(336,491,336,515,ab,5)+r(288,395,156,180,'none',ab,3,0,'9 5')
s+=t(259,434,'Q  26 × 30',19,ab,'end')+arrow(230,447,287,457,ab,2)
s+=t(214,535,'Y 斜杆末段',18,carbon,'end')+arrow(225,531,291,547,carbon,2)
s+=t(503,421,'RB 下横杆',18,carbon,'start')+arrow(490,414,423,430,carbon,2)
s+=t(504,466,'X326 为横杆轴线',18,mid,'start')+t(504,539,'J　11.5 × 30',18,edge,'start')
s+=t(295,613,'X305',16)+t(449,613,'X331',16)
page('nodes','翼底的四组碳杆接头','左、右各一前一后。图中机头朝左，先装实色件，最后把盖片贴到紫色虚线框。装配顺序对应第 5.3–5.4 步。',
 svg(624,s,'斜碳杆前端和后端的木件搭接')+
 txt('1　先贴翼底','在 X326 贴 RB。U 占 X0–45，距中线 9–25。J 占 X313–324.5，距中线 292–322。U、J 的大面与杆身接触 PP 处用通过试件的泡沫胶。')+
 txt('2　再装斜杆','斜杆两端贴在 U 后端、J 前端，轴心分别距中线 20、304。端面试合后薄涂环氧 AB，杆身贴翼用泡沫胶。木与杆名义同高 3。')+
 txt('3　最后封盖','V 距中线 10–37，跨 U 和斜杆前段。Q 距中线 292–322，跨 J、斜杆与 RB。盖片朝翼的一面只在实际重合面及杆接触线薄涂 AB。不能悬空、夹带或灌胶填缝。'),
 ('bond-UL','UL'),('bond-UR','UR'),('bond-VL','VL'),('bond-VR','VR'),('bond-JL','JL'),('bond-JR','JR'),('bond-QL','QL'),('bond-QR','QR'))

# P0 back face viewed from the tail, centreline at y=196, Z44 is the top.
s=pill(10,8,272,'从机尾看向 P0 背面')
s+=r(26,66,340,340,wood,edge,2,1)+l(196,55,196,416,edge,1.5,'5 5')
s+=circle(196,215.6,9,paper,ink,2)+l(173,215.6,219,215.6,ink)+l(196,193,196,238,ink)
s+=t(196,99,'50 × 50',22,edge)+t(196,166,'轴心距顶 22',18)+t(196,264,'P0',22,edge)
s+=r(26,348.2,340,34,foam,rr=0)+t(196,372,'A 鼻端  50 × 5',18,paper)
for x in (32.8,338.8):s+=r(x,219,20.4,129.2,ab,rr=0)
for x in (26,257.2):s+=r(x,382.2,108.8,20.4,ab,rr=0)
s+=t(77,317,'PL',19,ab)+t(315,317,'PR',19,ab)+t(81,433,'UL',18,ab)+t(312,433,'UR',18,ab)
s+=pill(403,8,243,'右侧放大 · 横剖面')+r(437,348,296,40,pp,blue,2,0)+t(535,376,'A 主翼',20,blue)
s+=r(615,196,24,152,wood,edge,2,0)+r(639,65,40,283,pp,blue,2,0)
s+=l(615,348,639,348,foam,6)+l(639,196,639,348,foam,5)
s+=r(519,388,128,24,wood,edge,2,0)+r(527,412,206,24,wood,edge,2,0)+l(519,388,647,388,foam,5)+l(527,412,647,412,ab,5)
s+=t(599,257,'PR 竖放',19,edge,'end')+t(610,118,'SR 右舱壁',18,blue,'end')+arrow(563,130,639,130,blue,2)
s+=t(488,405,'UR',18,edge)+t(488,433,'VR',18,edge)+t(498,313,'中线方向 ←',17,mid)
s+=pill(42,464,277,'橙色  木对 PP · 泡沫胶',foam)+pill(355,464,354,'紫色  四块木件端面 · 环氧 AB',ab)
page('nose','防火墙怎么和机翼连成一体','P0 厚度按 3 估算。背面顶住主翼鼻端 X0，正面装电机架。先拿实物试摆，确认净空后再钻孔、上胶。',
 svg(519,s,'防火墙背面的四个木端面和 PP 端面，右侧片、承座与下盖的层次')+
 txt('1　干摆校正','PL、PR 各 60 × 19，长边沿 X0–60。片厚占距中线 21–24。用 48 宽临时垫块给两舱壁定位。验上方 P、下方 U 四个木端面都齐 X0。')+
 txt('2　先贴侧片','PL、PR 的 60 × 3 底边贴翼顶，60 × 19 外侧大面在立舱壁时贴对应壁内面。两处都是木对 PP，分开用经试验合格的泡沫胶。')+
 txt('3　再合 P0','背面橙色区贴主翼鼻端。紫色区对上方两处 3 × 19、下方两处 16 × 3 木端面，用环氧 AB。胶分面薄涂，用直角块校正，固化前勿加载。')+
 box('<b>电机靠螺栓固定。</b> 用真实十字架转印孔位，轴心标记不是钻孔指示。穿板螺栓配垫片与防松件。防火墙背后至电调仅 8，若紧固件凸出 5–7，只余 1–3。线束不能受挤。',True),
 ('bond-P0','主翼接缝'),('bond-P0wood','四个端面'),('bond-PSL','左舱壁'),('bond-PSR','右舱壁'),('bond-motor','电机架'))

s=pill(9,10,292,'翼顶俯视  /  W0、W1')+t(728,34,'机头在左 ←',18,mid,'end')
s+=r(54,80,642,207,bg,blue,2)+r(54,80,642,16,pp,blue)+r(54,271,642,16,pp,blue)
for i in range(2):
    x=105+270*i
    s+=r(x,115,270,137,wood,edge,2,1)
    u=[187,550][i]
    s+=t(u,176,'W'+str(i),24,edge)+t(u,204,'75 × 38',19,edge)
for x in [285,450.6]:
    s+=r(x-18,102,36,163,green,rr=0)+t(x,300+18,'X'+str(round((x-105)/3.6+70)),17,teal)
s+=l(375,115,375,252,ab,5)+t(105,66,'X70',18)+t(375,66,'X145 对接',19,ab)+t(645,66,'X220',18)
s+=t(714,176,'净宽',16,blue)+t(714,200,'48',18,blue)
s+=pill(9,338,273,'腹部侧视  /  D0、D1')+t(736,361,'绿色为绑带位置，锚点待测',17,teal,'end')
s+=path('M54 394 H535 L477 460 H78Z',pp,blue,2)+t(275,430,'B0  腹脊',19,blue)
s+=r(78,460,399,20,pp,blue,2,1)+t(278,476,'B1  托底',15,blue)
for i in range(2):
    s+=r(78+200*i,480,200,19,wood,edge,2,1)+t(178+200*i,529,'D'+str(i)+'　100 × 22',18,edge)
s+=l(278,480,278,500,ab,5)+l(78,480,478,480,foam,4)+t(278,562,'X106 端面平接',18,ab)
s+=r(622,389,20,71,pp,blue)+r(554,460,156,27,pp,blue)+r(560.5,487,143,20,wood,edge)+l(561,487,703,487,foam,4)
s+=t(632,534,'居中贴在底面',17,edge)+t(632,562,'两侧各余 1',17,mid)
page('long','两组长条木片别拿反','上面宽 38 的是电池托板，下面宽 22 的是耐磨滑靴。两组都先对齐木端面，固化后再贴到 PP 上。',
 svg(580,s,'电池托板、两道绑带与滑靴耐磨条分层示意')+
 txt('W　电池托板','试摆两道独立绑带，中心 X120、166。确认锚固可靠且托板能贴平后，在 X145 对接 38 × 3 木端面，用 AB。底部两片大面用泡沫胶贴翼顶，左右各留 5，避开绑带通道。')+
 txt('D　耐磨条','B1 是 200 × 24 的 PP 板，先对中贴在 B0 平底。D0 占 X6–106，D1 占 X106–206。用 AB 平接 22 × 3 端面，再用泡沫胶贴 B1 下表面。平尺查接缝，不能有迎风台阶。')+
 box('<b>先拿等重假块试绑。</b> 如果绑带垫高托板、锚点承力不明或带扣压到电芯，先暂停。电池本身不粘死，磁铁只锁舱盖。'),
 ('bond-Wjoin','托板端面'),('bond-W0','W0'),('bond-W1','W1'),('bond-Djoin','滑靴端面'),('bond-D0','D0'),('bond-D1','D1'))

s=pill(12,9,275,'看舵机侧面 · 先量耳高')
s+=r(54,344,640,41,pp,blue,2,1)+t(375,372,'5 mm PP 主翼',20,blue)
s+=r(245,123,260,184,blue,ink,2,5)+r(224,96,299,36,blue,ink)+r(380,72,94,25,ink)
s+=r(413,43,27,32,wood,edge)+t(376,206,'MG90S',25,paper)+t(376,241,'机壳留空',20,paper)
for x in [165,505]:
    s+=r(x,156,80,23,'#326f86',ink,2,0)
    s+=r(x,179,80,162,wood,edge,2,0)+l(x,342,x+80,342,foam,6)
    s+=r(x+34,147,12,97,mid,ink,2,1)+r(x+20,134,40,15,mid,ink)
    for i in range(6):s+=l(x+30,190+9*i,x+50,185+9*i,ink,2)
    s+=t(x+40,296,'木座',18,edge)
s+=t(120,79,'耳螺钉',19)+arrow(127,89,193,130,mid,2)+t(124,164,'安装耳',18,blue,'end')+arrow(129,168,163,168,blue,2)
s+=t(521,61,'输出轴',18,edge)+arrow(473,56,442,56,edge,2)
s+=l(588,179,687,179,mid,1.5,'4 4')+l(505,307,687,307,mid,1.5,'4 4')
s+=arrow(636,244,636,180,teal,2)+arrow(636,244,636,307,teal,2)+t(655,248,'H',22,teal,'start')
s+=t(375,332,'底面留净空',17,teal)+t(376,414,'橙线为木座与主翼的贴合面。支承高度仅作示意。',17,foam)
s+=pill(12,441,180,'翼顶俯视定位')
s+=l(78,490,78,616,carbon,11)+t(78,644,'RT · X326',17,mid)
s+=r(167,516,183,77,blue,ink)+r(141,536,26,35,wood,edge)+r(350,536,26,35,wood,edge)
s+=t(260,563,'中心 X351',20,paper)+l(313,505,313,584,wood,10)+l(313,507,674,507,ink,5)
s+=circle(313,507,8,ink)+circle(674,507,9,edge)+r(642,543,70,64,pp,blue)+path('M657 543 L672 508 H676 L693 543 Z',wood,edge,2)+circle(674,507,6,ink)
s+=t(519,540,'同侧拉杆向后',17)+t(678,640,'舵面',17,blue)+t(487,607,'距机身中线 223.5',19,teal)
page('seat','两只舵机，木座按实物定高','这是耳下双支承的试装示意。左右各一套，未定下料尺寸，不计入 23 件。实际木片数量、底面积和孔位要做试件。',
 svg(655,s,'MG90S 安装耳、螺钉和垫座的剖面与顶视位置')+
 txt('1　量三处','量两耳孔中心距、机壳尺寸、耳下表面到机壳底的高度 H。放平翼面时支承高度要容得下 H 和出线空间。单片 3 mm 木板可能不够高。')+
 txt('2　先做样件','试出支承面积和螺钉咬入深度。若木片需叠层，木对木用 AB。先在离机木座上试导孔、螺钉和抗拔。螺钉尖不能穿出木座，更不能只咬 PP。')+
 txt('3　可拆固定','木座底面用试过的泡沫胶贴翼顶，完全固化后锁耳螺钉。机壳不涂胶。先检查线口、摆臂全行程与托座晃动，再回中装拉杆。'),
 ('bond-servoL','左侧位置'),('bond-servoR','右侧位置'),('plug-link','钢丝连接'),('#power','回中步骤'))

s=pill(10,8,282,'每个托台由四片木件组成')
s+=t(561,32,'剖面 · 从机尾朝前看',19,teal)
s+=r(30,237,300,210,wood,edge,2,0)+t(180,411,'背板 20 × 14',18,edge)
s+=r(60,158,240,45,wood,edge,2,0)+t(180,187,'台板 16 × 14',19,edge)
s+=r(106,115,148,39,mid,ink)+t(180,141,'台上磁铁',18,paper)
s+=l(60,235,300,235,ab,5)
for x in [60,255]:
    s+=r(x,237,45,150,ivory,edge,2,0)+l(x,238,x+45,238,ab,5)
s+=arrow(181,206,181,232,teal,2)+t(180,295,'前撑 / 后撑',17,teal)+t(180,327,'各厚 3',18,teal)
s+=t(180,477,'背板前后各伸 2',18,mid)
s+=r(630,117,64,358,pp,blue,2,0)+t(661,302,'SR',18,blue)
s+=r(374,55,320,62,pp,blue,2,0)+t(532,92,'活动盖 H',20,blue)
s+=r(462,117,120,27,mid,ink,2,1)+r(462,150,120,26,mid,ink,2,1)
s+=l(452,146,588,146,green,3)+l(452,149,588,149,green,3)
s+=r(414,176,216,42,wood,edge,2,0)+r(588,218,42,210,wood,edge,2,0)
s+=path('M438 218 H588 V368 Z',wood,edge,2)+path('M438 218 H588 V368',s=ab,w=5)
s+=l(630,176,630,428,foam,6)+l(588,219,630,219,ab,5)+t(522,204,'台板',18,edge)
s+=t(536,258,'撑',19,edge)+t(609,374,'背',18,edge)
s+=arrow(414,303,491,275,mid,2)+t(395,333,'直角边各 10',17,mid,'start')
s+=arrow(406,147,406,119,teal,2)+arrow(406,147,406,175,teal,2)+t(387,155,'h',20,teal)
s+=r(588,460,42,39,wood,edge,2,0)+t(551,486,'PR',18,edge)
s+=t(446,399,'前台底部要留缝',18,red)+arrow(490,410,593,445,red,2)
s+=t(384,536,'右舱壁俯视　／　前 BF 与后 BR 在同一侧，左边留给合页',18,teal)
s+=r(42,572,663,22,pp,blue)+t(54,622,'X0',17)+t(683,622,'X312',17)
for x,a in [(170,'BF  X60'),(531,'BR  X230')]:
    s+=r(x-21,549,42,24,wood,edge)+circle(x,560,8,mid)+t(x,622,a,18,ink)
page('shelf','两套磁铁托台，都贴右内壁','前 BF 中心 X60，后 BR 中心 X230。两套木件相同，高度按各自磁铁实测。台面磁铁圆心距中线向右 17。',
 svg(638,s,'前后两套木托台的四件构成、剖面和安装位置')+
 txt('1　拼木件','台板 16 边沿机身。背板顶边居中抵台底，两个三角撑在台板前后端，直角边贴台底和背板内面。五处木缝薄涂 AB，夹成直角，靠墙两面齐平。')+
 txt('2　定高度','先标相吸面。台上磁铁背面用 AB，盖下磁铁背面试用泡沫胶。固化后分别包带防脱，量两颗吸合总厚 h，含胶和带。从右壁顶边往下量 h，就是台面。')+
 txt('3　贴右壁','背板 20 × 14 外面和台板 16 × 3 窄边一起用泡沫胶贴壁。木厚 3 时前台底到 PR 约余 7 − h。例 h = 4.7，余 2.3。后台避开接收机和舵线。试开合 20 次。松动即停，磁铁远离儿童。'),
 ('bond-BFwood','前台分解'),('bond-BRwood','后台分解'),('hatch-MF-0','试前台高度'),('hatch-MR-0','试后台高度'))

assert len(chapters)==11
assert sum(len(row) for row in sheets)==23
assert sum(extra for row in sheets for _,_,_,_,_,extra in row)==8
output=here/'DD01-v04-bench'
badge=uri((here.parent/'livery/dd01-logo-badge.jpg').read_bytes(),'jpeg')
nav=f'<nav><label for="chapter"><img src="{badge}" width="33" height="33" style="display:block;border-radius:50%;margin-right:6px" alt="DD-01"></label><select id="chapter">'+''.join(f'<option value="{key}">{i:02}　{name}</option>' for i,(key,name,_) in enumerate(chapters,1))+'</select><button onclick="window.print()">打印</button></nav>'
doc="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DD01 · 纸燕 840　舵机回中、飞翼混控和木件安装</title><style>"""+(here/'bench.css').read_text()+'</style><body>'+nav+''.join(s for k,n,s in chapters)+"""
<script>
const picker=document.getElementById('chapter')
picker.onchange=()=>{
 const name=picker.value
 if(location.hash==='#'+name)document.getElementById(name).scrollIntoView()
 else location.hash=name
}
for(const fig of document.querySelectorAll('figure')){
 const toggle=document.createElement('button')
 toggle.type='button'
 toggle.className='magnify'
 toggle.textContent='放大看图'
 const pan=document.createElement('div')
 pan.append(fig.querySelector('svg'))
 fig.append(pan,toggle)
 toggle.onclick=()=>{
  const zoomed=fig.classList.toggle('zoom')
  toggle.textContent=zoomed?'还原图幅':'放大看图'
  pan.scrollLeft=zoomed?(pan.scrollWidth-pan.clientWidth)/2:0
  if(zoomed)fig.scrollIntoView({block:'start'})
 }
}
const observer=new IntersectionObserver(entries=>{for(const e of entries)if(e.isIntersecting)picker.value=e.target.id},{rootMargin:'-18% 0px -78% 0px'})
for(const sec of document.querySelectorAll('section'))observer.observe(sec)
</script></body></html>"""
output.with_suffix('.html').write_text(doc)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    p=b.new_page(viewport=dict(width=390,height=844))
    p.set_content(doc)
    p.evaluate("document.fonts.ready")
    for w in (320,390,768,1150):
        p.set_viewport_size(dict(width=w,height=800))
        assert p.evaluate("document.body.scrollWidth<=innerWidth")
    assert p.evaluate("Array.from(document.querySelectorAll('a[href^=\"#\"]')).every(a=>document.getElementById(a.getAttribute('href').slice(1)))")
    p.emulate_media(media='print')
    sizes=p.evaluate("""()=>[...document.querySelectorAll('section')].map(el=>{
     const space=()=>el.querySelector('footer').getBoundingClientRect().top-el.querySelector('article').getBoundingClientRect().bottom
     for(let i=0;space()<8 && i<10;i++){
      el.style.setProperty('--size',(19-.32*i)+'px')
      el.style.setProperty('--gap',(12-.55*i)+'px')
      el.style.setProperty('--pic',(100-2*i)+'%')
     }
     return [el.id,Math.round(space()),getComputedStyle(el).getPropertyValue('--pic')]
    })""")
    print(sizes)
    p.pdf(path=output.with_suffix('.pdf'),prefer_css_page_size=True,print_background=True,tagged=True,outline=True)
    b.close()
with fitz.open(output.with_suffix('.pdf')) as pdf:
    assert len(pdf)==len(chapters),len(pdf)
    for i,pg in enumerate(pdf):
        assert len(pg.get_links())>=3 and 'DD01' in pg.get_text()
        if len(sys.argv)>1:
            dest=Path(sys.argv[1])
            pg.get_pixmap(matrix=fitz.Matrix(1.12,1.12)).save(dest/f'pg{i+1}.png')
    print(len(pdf),'pages',sum(len(p.get_links()) for p in pdf),'links')
assert min(gap for k,gap,v in sizes)>=5
