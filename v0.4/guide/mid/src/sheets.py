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
assert round(data['cg'],1)==190.3 and round(data['mass'],1)==582.9
blue='185ba5';ice='dceafa';pale='e1f5ef';pink='ffebd9';sand='fff4de'
fonts=[]
for n in ['Regular','Bold']:
 f=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+n+'.ttc',fontNumber=2)
 o=subset.Options();o.retain_gids=True;s=subset.Subsetter(options=o);s.populate(text=Path(__file__).read_text()+'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')
 s.subset(f);buf=BytesIO();f.save(buf);fonts.append(fitz.Font(fontbuffer=buf.getvalue()))
def page(i,title,tag):
 global p
 p=d.new_page(width=210*pt,height=297*pt)
 for j,font in enumerate(fonts):p.insert_font(fontname=['reg','bld'][j],fontbuffer=font.buffer)
 T(12,14,'DD01     纸燕 840    /    十步版选装    ·    M143',4.1,teal,1)
 T(198,14,'地面试装    /    mm        0%d    /    04'%i,3.7,sub,1,80,1)
 T(12,26,title,7.5,ink,1)
 T(12,34,tag,3.85,sub)
 L(12,277,198,277,gray)
 T(12,285,'实际大小 100% 打印   ·   关闭适应纸张   ·   量右侧标尺再用',3.65,sub)
 L(146,284,196,284)
 for k in range(11):L(146+5*k,284,146+5*k,284-(2 if k%2 else 3))
 M(171,289,'50 mm',3.2,ink)
def dash(x,y,w,h,c=blue):
 p.draw_rect(rect(x,y,w,h),dashes='[5 3] 0',color=rgb(c),width=.34*pt)
def arrow(x,y,a,b,c=red):
 import math
 u,v=a-x,b-y;v0=math.hypot(u,v);u/=v0;v/=v0
 L(x,y,a,b,c,.56);P([(a,b),(a-2.7*u+1.3*v,b-2.7*v-1.3*u),(a-2.7*u-1.3*v,b-2.7*v+1.3*u)],c,c)
def caption(y,s):
 T(12,y,s,4.85,teal,1)
page(1,'电池移到舱盖中段，先试摆','只改第 7、9 步的电池固定，第 10 步重新称重。保留已粘好的防火墙和底板。')
B(12,41,186,24,pale)
T(16,50,'主翼、腹脊、左右舱壁    新增电池绑带孔 0 个',5,teal,1)
T(16,59,'两根绑带各绕电池和桥板一圈。舵机过线和电机穿线沿用原方案，另行试配。',3.95)
caption(76,'侧视示意   /   鼻端朝左，数字从主翼前端中点往后量')
q=lambda x:19+x*.55
for x,y,z in [(0,87,'X0'),(66,87,'66'),(90,87,'90'),(143,87,'143'),(196,87,'196'),(238,87,'238'),(294,87,'294')]:
 M(q(x),y,z,3.55,sub);L(q(x),89,q(x),93,sub)
B(q(0),119,q(312)-19,3,bg,ink);B(q(0),93,q(275)-19,2.35,pale,teal)
B(17,94,2,28,wood,ink);B(q(8),110,58*.55,9,ink)
M(q(37),116,'电调',3.85,wh)
B(q(78),108,5.5,11,'c6a9ec',vio)
B(q(90),100,106*.55,14.85,ice,blue);M(q(143),109,'电池假块',4.1,blue)
B(q(93),115.5,55,1.8,wood,red)
for a,b in [(93,113),(127,159),(173,193)]:B(q(a),117.3,(b-a)*.55,1.7,wood,red)
for a in (120,166):B(q(a-5),99,5.5,18.9,orang,red)
B(q(246),110,48*.55,9,teal);B(q(238),112,8*.55,2,teal);M(q(270),116,'接收机',3.7,wh)
L(q(66),123,q(66),128,red);L(q(90),123,q(90),128,red);L(q(66),126,q(90),126,red)
M(q(78),133,'壳体间距 24',3.65,red)
L(q(196),123,q(196),128,teal);L(q(238),123,q(238),128,teal);L(q(196),126,q(238),126,teal)
M(q(217),133,'到针脚 42',3.65,teal)
T(12,142,'两处间距都没有扣除接头、弯线和固定件。紫色软垫 F0 可省，不能用木块顶住电芯。',3.85,sub)
caption(155,'为什么不直接放在机翼中后部？')
for i,row in enumerate([['配置','电池中心','估算重心','估算静裕度','装配判断'],['原十步版','X129','X187.4','7.4%','电调至电池约 10'],['M143 含桥架','X143','X190.3','6.7%','增加约 12.8 g，先试装'],['原机只移电池','X180','X202.2','3.7%','原前带已套不到电池'],['原机只移电池','X200','X208.0','2.3%','与接收机位置重叠'],['原机只移电池','X240','X219.7','−0.6%','已越过粗估中性点']]):
 y=161+i*10
 B(12,y,186,10,ink if not i else pale if i==2 else bg if i%2 else 'f7f9fa')
 for x,name in zip([15,51,80,109,140],row):T(x,y+6.65,name,3.75,wh if not i else teal if i==2 else ink,int(i in [0,2]),56)
T(12,229,'同批电池实称 165.8 g。106 × 35 × 27 为占位，先量手上电池和出线。',3.95)
T(12,236,'总重暂估 582.9 g。按裸翼中性点 X217.3、平均气动弦 406.34 比较，不能据此放飞。',3.8,sub)
B(12,243,186,29,pink)
T(16,252,'先断电、拆桨，用等尺寸等质量的假块检查固定和撞击路径。',4.15,red,1)
T(16,260,'惯性仍会让电池向前冲。要防整座脱胶、带子滑脱、螺丝刺入和线束夹伤。',3.9)
T(16,267,'本页间距不代表碰撞安全距离。电池受撞有疑虑时先停用、勿充电。',3.9)
page(2,'做一块能从下面穿带的桥板','W0 至 W3 共 4 片，厚 3。先找两张足尺 100 × 50 椴木板或同尺寸余料。橙色是锯缝示例。')
for j,blocks in enumerate([[(0,100,'W0  桥板')],[(0,20,'W1'),(21,32,'W2'),(54,20,'W3')]]):
 y=43+58*j
 B(13,y,100,50,'f6f9fa',sub)
 B(13,y+35,100,1,orang)
 for a,l,n in blocks:
  B(13+a,y,l,35,sand,ink)
  M(13+a+l/2,y+15,n,4.05)
  M(13+a+l/2,y+23,f'{l} × 35',3.48,sub)
  if j:B(13+a+l,y,1,35,orang)
 M(63,y+45,'余料     /     先顺长边取宽 35',3.65,sub)
 T(121,y+5,['第 1 张   /   1:1','第 2 张   /   1:1'][j],4.5,teal,1)
 for k,t in enumerate([['保留原长 100，先量再锯。','木纹尽量沿长边，不能有裂层。','打磨两条长边及端角，','带子滑过时不能挂丝。','不足 100 不要用断片拼接。'],['依次取长 20、32、20。','每刀从新边重新量。','锯路按 1 画在废料侧。','先夹紧试锯，勿沿尺寸线中切。','实测锯缝不同，重画余料线。']][j]):
  T(121,y+14+k*7.5,t,3.78,sub,0,77)
caption(163,'W0 翻到底面   /   机头在左，同样按 1:1 检查')
for a in (0,20,34,66,80,100):
 M(13+a,172,str(a),3.5,sub)
 L(13+a,173,13+a,176,sub)
B(13,176,100,35,wh,ink)
for a,l,n in [(0,20,'W1'),(34,32,'W2'),(80,20,'W3')]:
 B(13+a,176,l,35,'eee5fc',vio)
 M(13+a+l/2,195,n,4.1,vio)
for a in (20,66):
 M(20+a,191,'留空',3.6,red);M(20+a,198,'14',3.7,red)
for k,t in enumerate(['紫区薄涂环氧 AB 胶。','三块垫木上面贴 W0 底面。','对齐两侧，夹平并按说明固化。','两个 14 × 3 通道不要进胶。','三块朝翼面的底面暂不涂胶。']):
 T(121,180+7.2*k,t,3.76,sub,0,77)
caption(222,'穿带剖面   /   从机尾看向机头，两根各穿一圈')
B(21,228,58,5,bg,teal);B(21,233,5,43,bg,ink);B(74,233,5,43,bg,ink)
B(26,275.4,48,.6,ink)
B(32.5,270,35,3,wood,red);B(37.5,268.5,25,1.5,sub);B(32.5,241.5,35,27,ice,blue)
B(42,237.5,16,3,orang,red)
for a,b,c,e in [(31,274,69,274),(69,274,69,240.5),(69,240.5,31,240.5),(31,240.5,31,274)]:L(a,b,c,e,orang,1.55)
arrow(42,274,54,274);arrow(69,262,69,251);arrow(66,240.5,59,240.5)
M(50,254,'电池',4,blue);M(50,262,'35 × 27',3.5,blue);M(28,236.8,'左',3.2);M(72,236.8,'右',3.2)
for i,t in enumerate(['T1、T2 各用一根 200 × 10 试穿，扣件留在顶面。','薄尾左进右出，绕右侧向上，跨过电池回到左端。','V0 毛面居中贴 W0 顶面，勾面在电池底部。','净高 43 − 架 6 − 贴 1.5 − 电池 27 − 扣 4 = 4.5。','带和扣厚度待量。扣合后不能压凹电芯或顶盖。','翼顶以上穿带。穿不动就停，勿挖翼面。']):
 T(85,232+i*7.55,t,3.8,ink if i!=5 else red,int(i==5),112)
def plan(start,end,top):
 y=lambda x:top+x-start
 B(76,y(start),58,end-start,'f6fafb')
 for a in [76,129]:
  B(a,y(start),5,end-start,bg,ink,.18)
 L(105,y(start),105,y(end),teal,.22)
 for a in [190,210]:
  for u in (68,142):
   L(u-3,y(a),u+3,y(a),teal)
   L(u,y(a)-3,u,y(a)+3,teal)
  T(64,y(a)+1.3,'X'+str(a),3.4,teal,1,20,1)
  T(146,y(a)+1.3,'X'+str(a),3.4,teal,1)
 for a in range(start,end+1,10):
  if a in (190,210):continue
  L(74,y(a),76,y(a),ink,.2)
  if (a%20==0 and a!=200):T(73,y(a)+1.2,str(a),3.2,sub,0,9,1)
 if start==0:
  B(80,y(0)-3,50,3,wood,red)
  for x in [81,126]:B(x,y(0),3,60,wood,ink)
  B(92,y(8),26,58,ink);M(105,y(20),'ESC',4,wh)
  M(105,y(27),'电调',3.9,wh)
  B(97,y(36),16,30,'ffdc6a',red)
  M(105,y(53),'XT60',3.4,red)
  B(88,y(78),34,10,'e8e0ff',vio);M(96,y(84.3),'F0',3.5,vio)
  B(119,y(67),8,14,teal)
  L(105,y(66),105,y(90),red,1.25)
  L(117,y(90),123,y(81),teal,1)
  for a,b in [(93,113),(127,159),(173,193)]:
   B(87.5,y(a),35,b-a,pale,teal)
   if a!=127:M(105,y((a+b)*.5+1.3),{93:'W1',173:'W3'}[a],3.85,teal)
  for a,k in [(120,'T1'),(166,'T2')]:
   B(85.8,y(a-5),38.4,10,pink,orang)
   M(105,y(a+1.2),k+'   X'+str(a),3.5,red)
  B(87.5,y(93),35,100,None,ink)
 else:
  B(87.5,y(190),35,3,pale,teal)
  L(87.5,y(193),122.5,y(193))
 dash(87.5,y(max(start,90)),35,196-max(start,90))
 # Left BEC lead route, schematic only.
 L(84,y(max(66,start)),84,y(min(210,end)),orang,.75)
 if start==0:
  L(84,y(66),92,y(62),orang,.75)
  L(76,y(0),134,y(0),red,.44)
  L(76,y(143),134,y(143),blue,.22)
  P([(105,y(139.5)),(108.5,y(143)),(105,y(146.5)),(101.5,y(143))],blue,blue)
  B(92,y(147),26,7,pale)
  M(105,y(152),'W2   X143',3.5,teal)
 else:
  L(84,y(210),84,y(216),orang,.75);L(84,y(216),103,y(238),orang,.75)
  B(91.5,y(246),27,48,teal)
  for a in range(6):B(95+a*3.5,y(238),1.8,8,wood,ink)
  M(105,y(261),'RX',4.6,wh);M(105,y(269),'接收机',4.0,wh)
  L(76,y(275),134,y(275),ink,.32)
  for x in [76,129]:dash(x,y(274),5,12,vio)
  L(76,y(312),134,y(312),sub,.35)
def notes(x,y,items,w=52):
 for i,t in enumerate(items):
  T(x,y+i*6.5,t,3.85 if i==0 else 3.53,teal if i==0 else ink,int(i==0),w)
page(3,'舱内定位  1 / 2    ·    机头向上','翼顶俯视 1:1。只描定位线，不沿图挖孔。左右按坐在机内面朝机头判断。第 4 页接在下方。')
plan(0,210,49)
M(78,42,'左 SL',3.65,sub);M(132,42,'右 SR',3.65,sub)
notes(12,50,['从 X0 量起','窄鼻 PP 前端中点。','P0 靠翼的内面为基准。','不要从电机或木板外面量。'])
notes(140,50,['左右都从 Y0 中线量','内壁 24，外壁 29。','W0、假块各向外 17.5。','单侧裸余 6.5。','绑带处单侧约余 4.8。'],57)
notes(12,87,['ESC    X8–66','电调单独固定。','主线从 F0 上方穿过。','XT60 试放 X36–66。','电机线按实物从左侧进。'])
notes(140,94,['BAL    X67–81','平衡头单独绝缘，固定右侧。','留插拔手位，不挡散热槽。','控制线沿左壁避开两带。','净空若不足，先改线位。'],57)
notes(12,128,['F0    X78–88   可省','10 × 34 × 20 软绝缘垫。','离电调 12，离电池 2。','只在能固定且不压线时用。'])
notes(140,141,['蓝虚线    BAT','前 X90，中心 X143，后 X196。','假块朝前出线，侧边等距。','桥板 W0 黑框 X93–193。','毛面 V0 在板顶 X98–188。','90 × 25，前后左右各留 5。'],57)
notes(12,163,['绿色    裸 PP 留胶区','W1 　X93–113','W2 　X127–159','W3 　X173–193','宽均为 35，贴翼顶。'])
notes(140,190,['橙色    穿带通道','T1 中心 X120，空 X113–127。','T2 中心 X166，空 X159–173。','带宽 10，前后各余 2。','引线别卡在木座或带子下。'],57)
notes(12,204,['先不粘死','先用纸样定位，粘前撤掉。','试合盖、测重心再粘。','同材试片通过才用泡沫胶。','留胶处不涂装、不贴纸。'])
M(105,269,'X190–210 为重叠区    ·    将第 4 页的四个十字与本页重合',3.85,teal)
page(4,'舱内定位  2 / 2    ·    接收机与复核','沿 X190 两十字连线裁掉本页上方纸边，重叠 20。核对 X210，固定纸样。请勿切飞机。')
plan(190,312,47)
notes(12,74,['电池尾端 X196','至插针端 42。','至接收机外壳 50。','先插好舵机和电调线，','看接头是否碰电池。'])
notes(140,74,['留出换电通道','开盖先握插头外壳拔开。','松两条带再取出电池。','不能直接拽线或撬电芯。','不要让线头落入桨盘。'],57)
notes(12,108,['RX    X246–294','48 × 27 × 15，居中。','插针朝前，端部到 X238。','右舵 CH1，左舵 CH2，','电调控制线插 CH3。','电池不直接接接收机。'])
notes(140,108,['H    X0–275','盖宽 58，净高按 43 估。','紫框为舵机过线参考。','X280 处看插头、实物孔。','不要照紫框开电池带口。','两侧壁止于 X312。'],57)
notes(12,148,['左侧橙线','电调控制线沿左壁，','到针脚前柔弯。'])
notes(140,148,['左右舵机线','不扯紧，避开活动件。','用可拆胶带分段限位。'],57)
caption(181,'地面验收    /    先按实际配置试装，留一份记录')
for i,t in enumerate(['1    断电、拆桨。用固定假件补回拆下件的质量和力矩，装齐线束和盖。支点选能受力处。','2    两个横向宽支点等高，两秤去皮。保持翼面水平，记录从 X0 到两条支线的距离及净读数。','3    重心 X = (前支点 X × 前读数 + 后支点 X × 后读数) ÷ 总读数。重复三次，另查左右平衡。']):
 T(12,190+7*i,t,3.73,ink)
for i,t in enumerate(['前支点 X','后支点 X','前秤 g','后秤 g','合计 g','重心 X']):
 x=12+i*31
 B(x,209,31,9,bg,gray);M(x+15.5,215,t,3.55)
 for k in range(3):B(x,218+8*k,31,8,None,gray)
T(12,250,'粘合固化后用假块试拉前后、侧向、向上。木架不掀，PP 不起皮，带扣不松，盖合无压力。',3.9,teal,1)
T(12,257,'实测偏后先前移假块，必要时去掉 F0，复查余量。X190.3 仅为估算，不能当作已验证的目标。',3.68)
T(12,264,'底板前移量、三角片、胶量、报警器、实际电池出线和带扣厚度均待核。检查不过不装电池飞行。',3.68)
T(12,271,'记录    净宽 ______    净高 ______    扣头上方 ______    机头改动 ________________________',3.75,sub)
d.set_metadata(dict(title='DD01 纸燕 840 | M143 中舱电池桥架与定位',subject='A4 1:1 试装纸样 · 地面复核'))
d.set_toc([[1,t,i+1] for i,t in enumerate(['位置与重心','下料与穿带','定位图前段','定位图后段与验收'])])
pdf=root/'DD01-M143-A4.pdf'
d.save(str(pdf),garbage=4,deflate=True)
d.close()
with fitz.open(pdf) as check:
 assert len(check)==4
 for n,p in enumerate(check):
  assert abs(p.rect.width/pt-210)<.01 and abs(p.rect.height/pt-297)<.01
  assert any(abs(z['rect'].width/pt-50)<.01 and abs(z['rect'].y0/pt-284)<.01 for z in p.get_drawings())
  assert '纸燕' in p.get_text()
  if n==1:assert sum(abs(q['rect'].width/pt-100)<.01 and abs(q['rect'].height/pt-35)<.01 for q in p.get_drawings())==2
  if n==2:assert any(abs(q['rect'].height/pt-106)<.01 and abs(q['rect'].width/pt-35)<.01 for q in p.get_drawings())
 print('Checked A4 pages, 50 mm scales, W0 and battery dimensions.')
