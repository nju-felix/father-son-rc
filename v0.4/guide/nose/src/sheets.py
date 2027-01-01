from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
import fitz
pt=72/25.4
def mm(x,y):return (x*pt,y*pt)
def rect(x,y,w,h):return fitz.Rect(mm(x,y),mm(x+w,y+h))
def rgb(s):return [int(s[i:i+2],16)/255 for i in (0,2,4)] if s else None
ink='143447';sub='425d6b';teal='00756c';bg='e8f1f2';wood='f9d498';orang='fa7826';red='a63b14';vio='713fa5';gray='abc1c7';wh='ffffff'
def B(x,y,w,h,fill=None,pen=None,z=.25):p.draw_rect(rect(x,y,w,h),color=rgb(pen),fill=rgb(fill),width=z*pt)
def L(x,y,x1,y1,c=ink,w=.32):p.draw_line(mm(x,y),mm(x1,y1),color=rgb(c),width=w*pt)
def T(x,y,s,z=4.2,c=ink,b=0,maxw=186,anchor=0):
 w=fonts[b].text_length(s,fontsize=z)
 if w>maxw:z*=maxw/w;w=maxw
 if z<3.2:print('small',s,z)
 p.insert_text(mm(x-anchor*w,y),s,fontname=['reg','bld'][b],fontsize=z*pt,color=rgb(c))
def M(x,y,s,z=4.2,c=ink,b=1):T(x,y,s,z,c,b,185,.5)
def P(pts,c=orang,k=red):p.draw_polyline([mm(x,y) for x,y in pts],color=rgb(k),width=.26*pt,fill=rgb(c),closePath=True)
d=fitz.open()
from io import BytesIO
import json
root=Path(__file__).resolve().parent.parent
data=json.loads((root/'src/data.json').read_text())
blue='185ba5';ice='dceafa';pale='e1f5ef';pink='ffebd9';sand='fff4de'
fonts=[]
for n in ['Regular','Bold']:
 f=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+n+'.ttc',fontNumber=2)
 o=subset.Options();o.retain_gids=True;s=subset.Subsetter(options=o);s.populate(text=Path(__file__).read_text()+'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.×−~±°Ø +/()%')
 s.subset(f);buf=BytesIO();f.save(buf);fonts.append(fitz.Font(fontbuffer=buf.getvalue()))
def page(i,title,tag):
 global p
 p=d.new_page(width=210*pt,height=297*pt)
 for j,font in enumerate(fonts):p.insert_font(fontname=['reg','bld'][j],fontbuffer=font.buffer)
 T(12,14,'DD01     纸燕 840    /    可拆机头    ·    N86',4.1,teal,1)
 T(198,14,'地面试装    /    mm        0%d    /    05'%i,3.7,sub,1,80,1)
 T(12,26,title,7.5,ink,1)
 T(12,34,tag,3.85,sub)
 L(12,277,198,277,gray)
 T(12,285,'实际大小 100% 打印   ·   关闭适应纸张   ·   量右侧标尺再用',3.65,sub)
 L(146,284,196,284)
 for k in range(11):L(146+5*k,284,146+5*k,284-(2 if k%2 else 3))
 M(171,289,'50 mm',3.2,ink)
import os
pics=Path(os.environ.get('N86_IMGS','/tmp/dd01-n86'))
def fig(i,x,y,w,h):
 p.insert_image(rect(x,y,w,h),filename=str(pics/('v%d.png'%i)))
def C(x,y,r,fill=None,stroke=ink,th=.23):
 p.draw_circle(mm(x,y),r*pt,color=rgb(stroke),fill=rgb(fill),width=th*pt)
def heading(y,s):T(12,y,s,4.9,teal,1)
def lines(y,arr,x=12,w=186,step=7.2,z=3.95,c=ink):
 for i,s in enumerate(arr):T(x,y+i*step,s,z,c,maxw=w)
def note(y,s):
 B(12,y,186,12,pink);T(15,y+7.7,s,3.8,red,1,180)
def axis(x,y,l):L(x-l,y,x+l,y,teal,.16);L(x,y-l,x,y+l,teal,.16)
def dashed(x,y,x1,y1):
 p.draw_line(mm(x,y),mm(x1,y1),color=rgb(gray),width=.2*pt,dashes='[4 3] 0')
def circitem(x,y,wooden=False):
 if wooden:
  C(x,y,17,'f0c584','92642d')
  for i in range(4):
   import math
   ang=math.pi/4+math.pi/2*i
   P([(x+u*math.cos(ang)-v*math.sin(ang),y+u*math.sin(ang)+v*math.cos(ang)) for u,v in [(11,-2.3),(18,-2.3),(18,2.3),(11,2.3)]],wh,wh)
 else:
  P([(x+u,y+v)for u,v in [(-3.8,-17),(3.8,-17),(3.8,-3.8),(17,-3.8),(17,3.8),(3.8,3.8),(3.8,17),(-3.8,17),(-3.8,3.8),(-17,3.8),(-17,-3.8),(-3.8,-3.8)]],bg,sub)
  for dx,dy in [(14.5,0),(-14.5,0),(0,14.5),(0,-14.5)]:C(x+dx,y+dy,1,wh)
 C(x,y,3.2,wh)
 for dx,dy in [(9.5,0),(-9.5,0),(0,8),(0,-8)]:C(x+dx,y+dy,1.35,teal,teal)
 if not wooden:
  for s in [-1,1]:
   L(x+9.5*s,y,x+9.5*s,y+17,red,.2);L(x,y+8*s,x+21,y+8*s,red,.2)
  L(x-9.5,y+16.5,x+9.5,y+16.5,red,.2);L(x+20.5,y-8,x+20.5,y+8,red,.2)
  T(x+11,y+17.4,'19',3.5,red,1);T(x+21.6,y+1,'16',3.5,red,1)
page(1,'撞后换机头，先分清四颗拆装螺栓','DD01 v0.4 十步版改装试样   /   保留主翼和四根碳杆   /   模型仅演示地面试配，不代表通过抗撞测试')
fig(0,12,39,186,98)
heading(145,'浅色板连电机一起拆下，深色底座留在飞机上')
lines(153,['断电、卸桨、开盖，拔开三相线。托住浅色 N1，只拆最外侧四颗青色 D2，向前取下整组。','照片里四颗螺母仍留在破板上，机主确认木材撕裂。先查断口和金属架，破损旧 P0 停用。'])
L(12,166,198,166,gray)
circitem(34,188,True)
T(65,177,'图 1 和图 2 是同一款木圆座，建议先不买',4.55,ink,1)
lines(185,['图中像是从木座背面用短钉锁入电机固定端。先向商家要装机图、','板厚、外径、孔距与缺口尺寸。缺口需要相配的机身支撑及可靠固定。','它不能直接接替这套双板，也不能只粘在残木或泡沫端面上。'],65,132)
L(12,209,198,209,gray)
circitem(32,230)
T(65,219,'图 3 是塑料十字架，暂不替换原配金属架',4.55,ink,1)
lines(227,['中心让轴，内四孔接电机，横 19、竖 16 是对应两孔的中心距。','外四孔另与木板机械连接。量外孔距、孔径、厚度及螺钉头支承面，','核实塑料的耐温、载荷和紧固要求。缺数据就留用合格的金属架。'],65,132)
T(12,254,'两张选件小图只认位置，不能描孔。原金属十字架若翘曲、开裂或孔位拉长，换同规格完好件。',3.65,sub)
note(260,'先看第 2 页纸样，再量原架。疑似掉桨要另查电机轴、桨、夹头与锁紧件，修前板不能解决掉桨。')
page(2,'六片木件的 1∶1 纸样','迎面看机头，图左是机右 +Y。两板顶边都朝上。黑实线是成品外边，中心十字为轴线基准。')
for x,key,desc in [(14,'N1','可换电机板'),(110,'N0','固定底座')]:
 T(x,44,key+'    '+desc+'    86 × 50 × 3',4.05,ink,1)
 B(x,49,86,50,wh,ink,.22)
 for u in [8,78]:
  for v in [11,33]:
   C(x+u,49+v,1.6,None,teal);axis(x+u,49+v,2.8)
 dashed(x+43,49,x+43,99);dashed(x,71,x+86,71);axis(x+43,71,4)
 M(x+43,55,'顶边   /   Z44',3.25,sub)
 M(x+43,89,'中间照真件描孔',3.6,red)
 M(x+43,95,'机右在图左',3.3,sub)
 L(x+8,46.8,x+78,46.8,teal,.18)
 for xx in (x+8,x+78):L(xx,45.8,xx,48,teal,.18)
 T(x,105,'轴心距左边 43，距顶 22、距底 28。',3.7,sub)
lines(114,['两板四个外孔同位。距各自侧边 8，距顶 11、33。孔心横距 70，竖距 22。量实物再配钻 Ø3.2。','将十字架中心对准十字线，恢复原出线方向。在 N1 标外四孔。N0 用同中心描螺母、垫片避让范围。','内孔、过线窗不预印钻点。先按第 3、4 页核余料，再垫废板钻，倒钝孔口，禁止随意扩大孔。'])
for x,k in [(14,'L'),(57,'R')]:
 B(x,145,34,41,wh,ink,.22)
 B(x+.2,167,33.6,18.8,'f1e6ff')
 M(x+17,152,'N2'+k,4.2)
 M(x+17,159,'34 × 41 × 3',3.55)
 M(x+17,174,'搭接 34 × 19',3.5,vio)
 M(x+17,181,'外侧贴原侧片',3.3,vio)
 T(x,141,'侧片  '+('左' if k=='L' else '右'),3.95,ink,1)
 L(x,189,x+34,189,gray,.2);T(x,194,'底边贴翼顶',3.6,sub)
for x,k in [(103,'L'),(137,'R')]:
 T(x,141,'N3'+k+'   上角撑',3.8,ink,1)
 P([(x,145),(x+20,145),(x,157)],'fff2d6',ink)
 M(x+10,163,'20 × 12 × 3',3.48)
L(194,145,194,195,ink)
for i in range(11):L(194,145+i*5,194-(3 if not i%2 else 2),145+i*5)
T(173,171,'50 mm',3.75,ink,1)
lines(174,['一左一右翻面使用。','直角贴两块木板的内角。','短边贴 N0，长边贴 N2。'],102,75,7,3.7)
heading(206,'排料方法    /    三张 100 × 50 × 3 椴木层板，锯缝暂按 1')
for i,x in enumerate([12,76,140]):
 B(x,211,55,27.5,bg,gray)
 if i<2:
  B(x,211,47.3,27.5,wood,ink,.18)
  M(x+23.65,226,['N1','N0'][i]+'   86 × 50',3.75)
  P([(x+47.85,211),(x+54.45,211),(x+47.85,222)],'faa64b',ink)
 else:
  for j,k in enumerate(['L','R']):
   B(x+j*19.25,211,18.7,22.55,'efc486',ink,.18);M(x+j*19.25+9.35,224,'N2'+k,3.8)
 M(x+27.5,245,['板一   余料切左角撑','板二   余料切右角撑','板三   先取 41 高'][i],3.6)
lines(253,['下方排料小图已缩小。锯缝留废料侧，前两张各余 13 宽，沿 50 方向取 20，横取 12。','三块大料的实余量待核。50 宽用原厂边，缺角、分层或宽度不足就换料。三角料先夹稳再锯。','上方六件同页，无需拼接。横纵标尺均量到 50 才能拿纸样对机身。误差超 0.5 请重印。'],z=3.78)
page(3,'固定底座，靠哪几块木头传力','从机尾看向机头，机右为右。主翼前端中央为 X0，向尾为正。翼板厚度中面 Z0，向上为正。')
fig(3,12,38,186,95)
T(12,141,'紫色   木与木用环氧 AB 胶',4.2,vio,1);T(99,141,'绿色   裸 PP 接触处用已试泡沫胶',4.2,teal,1)
heading(152,'N0 的背面接触区    /    只标接触面，非钻模')
x,y=60,159
B(x-43,y,86,50,'ffefd5',ink)
B(x-40,y+41.5,80,5,teal)
for s in [-1,1]:
 def stripe(a,b,lo,hi,c):
  B(x+min(s*a,s*b),y+44-hi,b-a,hi-lo,c)
 stripe(21,24,2.5,21.5,vio);stripe(18,21,2.5,43.5,vio);stripe(6,18,40.5,43.5,vio)
 stripe(9,25,-5.5,-2.5,vio);stripe(24,29,2.5,44,teal)
 for h in (11,33):C(x+s*35,y+h,1.6,wh)
axis(x,y+22,3)
M(x,y+30,'中线',3.45,sub)
lines(162,['1   先卸电装，试放纸样。直尺靠前端，核实','     PL、PR、UL、UR 和前移底板均未受损。','2   N2 在 X0–34，离中线 18–21。下段外侧','     贴 PL、PR 内侧，底面贴裸 PP 翼顶。','3   N0 后面在 X0，靠 N2 前端和健全原木端。','     检查推力角、原轴心和底板，无错台才粘。','4   角撑水平放，顶 Z43.5。距舱盖下表面 2。'],109,89,7.35,3.67)
heading(222,'先整套干装，再分面上胶')
lines(231,['木头仅轻磨去毛刺，除尘并按胶说明处理。先做同材试片，固化后查剥离、扭转和木材是否分层。','木端、N2 与 N3 贴合面用环氧 AB 胶。N0 碰 PP 的面及 N2 底边按试验过的泡沫胶工艺施工。','夹持时复核方正，按胶说明完全固化。胶带只作临时定位，不让胶挤入孔、线道或 N0、N1 接缝。','原翼不挖孔，不挪碳杆连接板。最下层实际前移量和能否齐平待量，图未计其额外胶面。'],z=3.82)
note(261,'如果机身侧木片也被撕裂、松动或有错台，先修复承力件并重画接触面，不把新木片贴在残皮上。')
page(4,'三组螺钉与三相线，按这个次序装','图上看的是模型孔型。内孔和外孔分开量。所有螺钉规格均需与实物核对，旋入深度以厂家要求为准。')
fig(5,12,40,90,48);fig(4,107,40,91,48)
M(57,94,'迎面看机头，线窗在图左',3.8,sub);M(152,94,'右侧穿线，插头在电调上方',3.8,sub)
heading(105,'01    先装十字架，再把三根线穿过 N1')
lines(113,['D0 原配短钉从 M1 背面拧入电机固定端。核螺纹、孔深、钉头和轴尾。手转不蹭绕组和线根。','N1 用真架外孔转印。模型按 25 × 25 占位，中心窗 Ø26 避开 D0 钉头，N0 中心 Ø10 让轴尾。','先给三相线两端按原顺序编号，逐根从前向后穿 N1，再落下 M1。单个插头比孔大就停。'])
heading(136,'02    只把金属架和浅色板锁在一起')
lines(144,['D1 试算 M3 × 10。螺钉头靠 M1，穿架 2、N1 厚 3，背面加平垫 0.5、防松螺母 3.5，露丝 1。','N0 对应四孔只让位，示例 Ø9。用真实螺母、螺尖和垫片量外廓，再试合两板。孔边不得挤压木片。','示例中 N1 电机孔距中窗边仅约 3.1。若你的外孔距不同或改用别的架，需重算余料，禁止照搬。'])
heading(167,'03    将三相线穿过深色底座，再合板')
lines(175,['两板右侧线窗示例宽 7、高 10，中心 Y+13.5、Z22，端圆半径 3.5。N1 侧窗与中心窗相通。','实测最大绝缘插头和护边厚度。用纸样试穿，板口磨圆并加绝缘护边，避开转壳、角撑和螺钉。','分别插牢、独立绝缘。插头暂放 X17–32，留松弯和可解线夹。电调 X8–66，两侧名义各余 5。'])
heading(198,'04    拆装用最外侧四组螺栓')
lines(206,['D2 试算 M3 × 12，头下长度按 0.5 前垫 + 6 双板 + 0.5 后垫 + 4 自锁螺母 + 1 露丝。','外孔 Y±35、Z11 和 33，中心距舱壁外表 6。套筒外径 10 时余 1，先用纸板试扳手。','从前往后装，舱外扶住 D3，交叉均匀锁紧。螺纹穿透锁紧段，木面不压凹。两板必须无缝贴平。'])
B(12,228,186,26,bg)
T(16,236,'待量记录    原架内孔横 ____  竖 ____    外孔横 ____  竖 ____    厚 ____    轴尾突出 ____',3.95,ink,1,177)
T(16,246,'短钉头高 ____    护套外径 ____    螺母高 ____    垫圈外径 ____    工具外径 ____',3.95,ink,1,177)
note(261,'D1 和 D2 不拧入电机。若锁紧后空转、孔边分层、板缝透光或线被夹，立即拆开，不靠加胶补救。')
page(5,'检修、称重和重心复测','以十步版的 X129 电池试位为背景。原有飞行配置含电池实称 536 g，旧重心未测。所有改后数字为估算。')
fig(1,12,38,91,48);fig(7,107,38,91,48)
M(57,93,'机头前移 3，保持原轴线',3.75,sub);M(152,93,'原翼 840 × 525，涂装只作方位提示',3.75,sub)
heading(103,'需要多少材料？先核余量')
lines(111,['椴木层板 100 × 50 × 3 共三张，暂按单张 9 g 估算。N0 约 7.0 g，N1 约 6.6 g，','两片 N2 约 5.0 g，两片 N3 约 0.43 g。按示例孔型共 19.0 g，减去旧 P0 约 4.3 g。','需新增的外圈五金为 D2 螺栓 4 根、平垫 8 片、D3 防松螺母 4 颗。旧架与 D1 另检，坏件换新。','若外圈五金、胶和护边净增 10 g，整机约 561 g。静态翼载从约 16.8 升至 17.6 g/dm²。'])
heading(143,'实测比试算更重要')
lines(151,['仅举例，若旧机恰在 X187，木件按模型取矩，新增 10 g 取 X−2.5，动力组件暂按 54 g 前移 3，','则重心约 X178.5，前移约 8.5。旧机实际重心未知，此数不能作为电池移动指令或首飞结论。','成人操作，电池不通电。按全备配置，拆桨时在原站位固定等效配重。支撑要稳，腹脊不能碰桌。','以主翼窄端 X0 沿中线向尾量 187，在翼底左右各距中线 100 处作记号，双点对称轻托。','若低头，先量平衡点再小步后移电池。尾沉则反向。每次重新绑紧复测，并确认双带有效和线束不拉紧。','同批电池 165.8 g，若总重 561 g，电池移动 5，重心同向约移 1.5。不可为配平牺牲固定与散热。'],step=7.15,z=3.85)
heading(198,'拆一次，再检查一次')
lines(206,['先断电、卸桨，开盖解线夹，握绝缘套逐个分开。托前板，交叉松四颗 D2，从舱内逐根送线。','更换 N1 时再拆 D1。每次碰撞复查 N0、N2、N3、机身木片、翼面与碳杆接头，发现开裂即停。','查轴跳动、轴承、桨夹和桨，疑损件换新。电池变形、破皮、鼓包或异常发热，隔离停用且勿充电。','先隔离动力，查遥控距离、失控保护与回中。从机尾看，右打右上左下，拉杆两边同上。'],z=3.85)
B(12,234,186,20,bg)
T(16,242,'实测    修后全备 ______ g     平衡 X______     电池中心 X______     左右后缘上翘 ____ / ____',3.95,ink,1,178)
T(16,250,'未解决问题 ____________________________________________________________________',3.8,sub,maxw=178)
note(261,'X187 仅作地面初调。此方案未验证强度、振动、抗撞、配平或飞行稳定性，疑似掉桨原因须另查。')
d.set_metadata(dict(title='DD01 纸燕 840 | N86 可拆机头纸样与装配',subject='A4 1:1 地面试装'))
d.set_toc([[1,t,i+1] for i,t in enumerate(['拆换与选购','六件纸样','固定与胶面','螺钉与走线','复称与检查'])])
pdf=root/'DD01-N86-A4.pdf'
d.save(str(pdf),garbage=4,deflate=True)
d.close()
with fitz.open(pdf) as check:
 assert len(check)==5
 for n,p in enumerate(check):
  assert abs(p.rect.width/pt-210)<.01 and abs(p.rect.height/pt-297)<.01
  assert any(abs(z['rect'].width/pt-50)<.01 and abs(z['rect'].y0/pt-284)<.01 for z in p.get_drawings())
  assert '纸燕' in p.get_text()
  if n==1:
   for w,h in [(86,50),(34,41),(20,12)]:
    assert sum(abs(q['rect'].width/pt-w)<.01 and abs(q['rect'].height/pt-h)<.01 for q in p.get_drawings())==2
  p.get_pixmap().save(str(pics/f'proof{n+1}.png'))
print('Checked A4, scales and six part outlines')
