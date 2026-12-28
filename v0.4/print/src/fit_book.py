"""DD01 R7: native-mm supplementary installation sheets and linked parts index."""
import io
import math
from functools import lru_cache
from pathlib import Path
import fitz
from fontTools import subset
from fontTools.ttLib import TTFont
import make
import paint
from paint import (Sheet, MM, rect, R6, BOUNDS, OUT, INK, TEAL, MINT, AMBER, CREAM,
                   BLUE, SKY, GREY, RULE, PINK, TAPE, DASH, THIN)

FILE=OUT/'DD01-v04-fit.pdf'
SITE='https://nju-felix.github.io/father-son-rc/'
DATA=R6['positions']
ROWS=DATA['items']
assert len(ROWS)==94 and DATA['edition']=='R7'
WOOD='FAE6C6'
WHITE='FFFFFF'
PAPER='F1F6F8'


@lru_cache(None)
def font(b):
    chars=Path(__file__).read_text()+str(ROWS)+Path(paint.__file__).read_text()
    face=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',fontNumber=2)
    ss=subset.Subsetter(options=subset.Options(retain_gids=True))
    ss.populate(text=chars)
    ss.subset(face)
    buf=io.BytesIO()
    face.save(buf)
    return fitz.Font(fontbuffer=buf.getvalue())


class Page(Sheet):
    def __init__(self,d,title,caption,standalone=False):
        super().__init__(d,297,210)
        n=len(d)
        self.t(12,13,'DD01    /    纸燕 840     +     v0.4 R7     /     安装定位',3.55,TEAL,True)
        self.t(285,13,'碳杆专页   /   mm     01   /   03' if standalone else f'A4 横向     /     mm         {n:02}    /    21',3.35,GREY,True,1)
        self.line(12,16,285,16,RULE)
        self.t(12,25,title,6,INK,True)
        self.t(12,32,caption,3.45,GREY,limit=272)
        self.line(12,188,285,188,RULE)
        self.t(12,196,'翼鼻 X0 向后    /    Y 左负右正    /    D 距中线    /    翼板中面 Z0 向上',3.05,GREY)
        self.t(144,196,'看整机 ↗      P1 拼接图 ↗',3.1,TEAL,True)
        self.link(143,190,19,9,SITE+'#place')
        self.link(163,190,32,9,SITE+'DD01-v04-paint-A4.pdf')
        self.t(230,196,'实际大小 100%   /   50',3.12,GREY,True,1)
        self.ruler(235,196)

    def link(self,x,y,w,h,url):
        self.page.insert_link({'kind':fitz.LINK_URI,'from':rect(x,y,w,h),'uri':url})

    def block(self,x,y,w,h,t='',color=TEAL,fill=MINT,dash=None,fs=3.2):
        self.rec(x,y,w,h,color,.27,dash,fill)
        if t:
            self.t(x+w/2,y+h/2+fs*.38,t,fs,color,True,.5,w-1)

    def guide(self,x,y,X,Y,t='',dy=-2):
        self.line(x,y,X,Y,BLUE,.19,THIN)
        if t:
            self.t(x,y+dy,t,3.1,BLUE,True,.5)

    def head(self,x,y,t):
        self.t(x,y,t,3.86,TEAL,True)


def intro(d):
    a=Page(d,'从编号找到安装位置','已裁板先试摆。R7 补充 F1 下料与 P1 双面定位，沿用 840 × 525 方案。图 02–08 只量明确标注为 1:1 的局部，孔位都按实物。')
    a.rec(15,46,100,100,INK,.28)
    for i in range(0,101,5):
        t=4 if i%10==0 else 2
        a.line(15+i,46,15+i,46+t,INK)
        a.line(15,46+i,15+t,46+i,INK)
    a.t(65,67,'100 × 100 mm',6.5,INK,True,.5)
    a.t(65,80,'只印本页试尺，量黑线中心距',3.85,TEAL,True,.5)
    a.t(65,94,'横 ________       竖 ________',3.9,GREY,False,.5)
    a.t(65,108,'两边均在 99.5–100.5 再继续',3.7,INK,True,.5)
    a.t(65,121,'关闭适配、缩小和无边距放大',3.4,GREY,False,.5)
    a.t(65,131,'换纸或方向后复量页脚 50 刻度',3.4,GREY,False,.5)
    a.table(126,41,[17,76,66],['页','要找的部位','动作与复核'],[
      ['02','前墙、木侧片、上下承座、电调','转印轴心和真实接触面'],
      ['03','腹脊、滑靴、斜杆前后接头','分清贴翼、跨接和悬空'],
      ['04','侧壁线口、斜后盖 C、接收机','区分斜长、投影与孔位'],
      ['05','舵机两脚、连杆、翼尖和舵面','留线口、查倒角及干涉'],
      ['06','合页、磁铁、前后托台','两套分开量高，试抗剥离'],
      ['07','电池托板、绑带、报警器试件','试合盖、换电和重心调节'],
      ['08','两翼走线、跨杆与接线','用实物插头试穿，先拆桨'],
      ['09–20','全部 94 件，按整机编号排列','点击编号进 3D，点步骤跟做']
    ],10.75,3.4)
    a.t(126,147,'碳杆下料见第 21 页。托板详见第 14 页和 P1 第 5 页。',3.6,TEAL,True)
    a.note(12,153,133,'量图与备料分开',[
     '绿色示接触区，浅棕为木件，蓝虚线为试摆或轴线。数字单位 mm。',
     '设计值先对料，试件先验证，占位按实物复量，随件不重复采购。'],TEAL)
    a.note(151,153,134,'先做试件，再动正式板',[
     '纸图的孔、轴及插头不作钻模。胶带不能垫进承力接缝。',
     '成人操作刀具、电气和小磁铁。断电拆桨，勿拆动力件直接手抛。'],AMBER)


def nose(d):
    a=Page(d,'机头    /    先在防火墙背面找轴心','图 02     01、05–14、49、79–84     ·     4.1、4.5、7.1、7.2、9.1、9.3、11.3     ·     全部为设计或试摆尺寸。')
    a.head(15,44,'05 背面 1:1    /    从机尾向前看')
    x,y=37,60
    a.block(x,y,50,50,'',AMBER,WOOD)
    a.block(x,y+41.5,50,5,'贴 A   50 × 5',TEAL,MINT,None,2.85)
    for i in [-1,1]:
        a.block(x+25+i*22.5-1.5,y+22.5,3,19)
        a.block(x+25+i*17-8,y+46.5,16,3)
    a.guide(x+25,y-3,x+25,y+54,'Y0')
    a.guide(x-3,y+22,x+53,y+22)
    a.cross(x+25,y+22,2.6,BLUE)
    a.dot(x+25,y+22,1.4,BLUE)
    a.dim(x-6,y,x-6,y+22,'22')
    a.dim(x,y+58,x+50,y+58,'50')
    a.dim(x+58,y,x+58,y+50,'50')
    a.t(62,126,'下缘木端高 3，距墙底还剩 0.5',3.22,AMBER,True,.5)
    a.head(118,44,'机舱前段 1:1    /    翼顶，机头在左')
    a.block(131,61,3,50,'',INK,PAPER)
    a.block(134,57,90,5,'42   SR')
    a.block(134,110,90,5,'41   SL')
    for j in (62,107):
        a.block(134,j,60,3,'',AMBER,WOOD)
    a.block(142,73,58,26,'49  电调   58 × 26',BLUE,SKY,DASH)
    a.block(204,67,20,38,'45',AMBER,WOOD)
    a.dim(142,104,200,104,'58')
    a.t(214,121,'W0 前段',3,AMBER,True,.5)
    for xx,t in [(134,'X0'),(200,'66'),(204,'70')]:
        a.guide(xx,53,xx,71)
        a.t(xx+(0 if xx==134 else (-5 if xx==200 else 5)),51,t,3,BLUE,True,.5)
    a.t(134,121,'X8 起    /    前墙后留 8',3.24,BLUE,True)
    a.note(230,52,55,'前墙接触面',[
     'P 端面 3 × 19。','U 端面 16 × 3。','两侧木端用 AB。','A 端面试泡沫胶。','翼顶距墙顶 41.5。','轴心 Z22。','只转印实物孔。'],BLUE,8)
    a.note(12,136,133,'01   先试 06 支架与电机',[
     '前墙为 50 方板，厚暂取 3。轴心距顶 22、距两侧 25。',
     '夹实物架，画螺孔、垫片外圈及线孔护圈。避开背面各接触区。',
     '装支架先看背后突出量。若伸入 5–7，电调前仅余 1–3。',
     '压线、孔边不足或影响木端时停止。不能按模型孔距开孔。'],TEAL,7.45)
    a.note(151,136,134,'02   散热与桨盘各查一次',[
     '散热模拟区 X12–61，顶 Z20。用可拆带限位，不能包住散热片。',
     '电调与 W0 相距 4。三相沿右前壁，主线向上，控制线沿左壁。',
     '拆桨，断电。纸盘 Ø152.4，中心 X−42、Z22。水平名义最低',
     'Z−54.2，距滑靴底约 24.8。低头、侧倾和软地须重新实测。'],AMBER,7.45)


def belly(d):
    a=Page(d,'翼底    /    先贴窄边，再上盖片','图 03     13–24、34–39     ·     2.5、5.3–5.5、6.1–6.5     ·     两排均为 1:1，机头在左。滑靴按同一条中线翻面，不用在主翼上找 D0 的位置。')
    a.head(12,43,'37   B1 上面    /    中间只贴 B0 的平底')
    for y in [53,96]:
        a.block(16,y,200,24,'',INK,WHITE)
        a.guide(12,y+12,222,y+12)
    a.block(16,62.5,200,5,'34  腹脊   200 × 5   /   左右各余 9.5',TEAL,MINT,None,3.0)
    a.head(12,90,'37   B1 下面    /    先把两段木端用 AB 对平，固化后用泡沫胶贴底')
    for i in [0,1]:
        a.block(16+i*100,97,100,22,['38   D0   100 × 22','39   D1   100 × 22'][i],AMBER,WOOD)
    for x,v in [(16,6),(116,106),(216,206)]:
        a.t(x,50,'X'+str(v),3.35,INK,True,.5)
        a.guide(x,51,x,78)
        a.guide(x,95,x,121)
    a.dim(16,128,116,128,'100')
    a.dim(116,128,216,128,'100')
    a.head(231,51,'滑靴剖面   1:1')
    a.block(253.5,61,5,34)
    a.block(244,95,24,5,'B1',TEAL,MINT,None,2.95)
    a.block(245,100,22,3,'',AMBER,WOOD)
    a.dim(244,112,268,112,'24')
    a.t(256,121,'木条左右各缩 1',3.1,AMBER,True,.5)
    a.t(256,128,'最低 Z−79',3.13,INK,True,.5)
    a.head(12,141,'右翼底接头 1:1    /    向上为外侧，左翼镜像')
    a.block(17,157,45,16,'14   U',AMBER,WOOD)
    a.block(17,145,60,27,'',TEAL,None,DASH)
    a.line(62,162,77,146.1,BLUE,.8)
    a.t(18,182,'V 盖 60 × 27，虚线示边界',3.15,TEAL,True)
    a.block(107,145,11.5,30,'J',AMBER,WOOD)
    a.block(118.5,141,3,38)
    a.block(99,145,26,30,'',TEAL,None,DASH)
    a.line(99,171.48,107,163,BLUE,.8)
    a.t(111,183,'Q 盖 26 × 30',3.13,TEAL,True,.5)
    a.note(151,136,134,'翼底定位详见 P1 第 17–26 页',[
     'U 前齐 X0、D9–25，J 贴 X313–324.5、D292–322。',
     '斜杆中心自 (45,20) 至 (313,304)，括号为 (X,D)。',
     'V、Q 虚线是盖片投影。Q 须贴 J、斜杆、RB 三处。',
     '杆贴 PP 先试泡沫胶，杆贴木和木接木用环氧 AB。'],BLUE,7.35)


def wall(d):
    a=Page(d,'机舱后段    /    斜后盖的展开长度','图 04     40–43、50     ·     4.3、4.4、7.5、10.5     ·     线口是候选中心。量含卡扣的插头和护套，先用同厚余料试穿。')
    a.head(12,43,'左舱壁侧面投影 1:1    /    机头向左，X220 起')
    # Side elevation looking toward aircraft right, aft increasing to the right.
    a.path([(17,61),(72,61),(109,104),(17,104)],INK,.3,fill=PAPER)
    a.block(43,89,48,15,'50  接收机',BLUE,SKY,DASH)
    a.block(28,92.75,15,7.5,'针',BLUE,None,DASH)
    a.line(72,61,109,104,TEAL,.8)
    a.cross(77,89.5,2,AMBER)
    a.guide(77,79,77,104)
    a.line(77,89.5,99,69,AMBER,.25)
    a.t(100,69,'X280',3.4,AMBER,True)
    a.t(100,76,'向上 14.5',3.15,AMBER,True)
    a.guide(72,51,72,61,'X275')
    a.dim(72,113,109,113,'37')
    a.dim(125,61,125,104,'43')
    a.t(17,121,'底边 Z2.5    /    从后尖 X312 向前量 32',3.32,BLUE,True)
    a.head(145,43,'40 号 C 内面 1:1    /    前边在左')
    w=math.hypot(37,43)
    a.block(151,56,w,58,'内面留白',INK,WHITE)
    for y in [56,109]:
        a.block(151,y,w,5,'两侧各 5',TEAL,MINT,None,2.94)
    a.dim(151,51,151+w,51,'沿坡 56.73')
    a.dim(216,56,216,114,'58')
    a.t(151,121,'X275',3.2,TEAL,True)
    a.t(151+w,121,'X312',3.2,TEAL,True,1)
    a.note(224,49,61,'装配截面',[
      '前边靠 H 尾端。','只贴 SL、SR 斜边。','内面从 Z45.5 降到','Z2.5。板厚 5 沿','斜面法线方向量。','外廓到 X315.79，','不能用作展开长。'],BLUE,8.1)
    a.note(12,134,134,'01   先走线，再决定怎样封 C',[
      '侧壁底面贴 A，净宽 48，外宽 58。左右孔中心均按 X280 试摆。',
      '插头试穿后，从左右分别试拆。孔边去毛刺，固定软护边。',
      '候选点与接收机在侧视图中有重叠，分别检查横向和垂向。',
      '若碰壳或折弯过紧，先改线位。别把整块蓝框挖空。'],AMBER,7.6)
    a.note(151,134,134,'02   接收机朝前，斜盖最后装',[
      '接收机后沿 X294 到斜盖内面竖向净空约 5.9，再扣固定层。',
      '端子向前，插头至 X231。两边天线远离碳杆和动力线。',
      '需检修就先试可拆带。封盖时泡沫胶只薄涂两条 5 宽斜边。',
      'H 与 C 之间不涂胶。全开、全闭不干涉，插头仍能拔出。'],TEAL,7.6)


def controls(d):
    a=Page(d,'操纵机构    /    前座底部要过线','图 05     02、03、26–33、51–58     ·     8.1–8.5、9.5     ·     木座尺寸为示例。先量两耳孔距、耳下高、木厚、螺长和带卡扣的插头。')
    a.head(12,43,'单侧翼顶 1:1    /    向左为机头，另一侧镜像')
    # X300 -> 15. Centreline of servo linkage is at y=73.
    a.block(39.5,51,3,47,'',INK,PAPER)
    for y in [64,76]:
        a.block(46,y,8,6,'',AMBER,WOOD)
    a.block(78,64,8,18,'',AMBER,WOOD)
    a.block(54.5,67,23,12,'舵机',BLUE,SKY,DASH)
    a.block(169,55,20,38,'',TAPE,None,DASH)
    a.block(185,71.9,14,2.2,'',AMBER,WOOD)
    a.guide(179,53,179,97,'X464')
    a.line(72,73,190,73,INK,.4)
    for x in [72,190]:
        a.dot(x,73,1.3,BLUE,.25,True)
    a.dim(72,62,190,62,'水平投影 118   /   勿当下料长')
    a.t(72,88,'X357',3.2,BLUE,True,.5)
    a.t(190,88,'X475',3.2,BLUE,True,.5)
    a.t(128,81,'拉杆中心线  D223.5',3.25,INK,True,.5)
    a.t(29,60,'RT',3.3,TEAL,True)
    a.t(29,67,'326',3.2,TEAL,True)
    a.line(49,73,26,84,AMBER,.24)
    a.t(16,90,'线口 6',3.2,AMBER,True)
    a.t(12,104,'前脚 X331–339，后脚 X363–371。X334 一带别把线夹压到木脚下。蓝点只示连杆位置。',3.35,GREY)
    a.head(217,43,'前座端面 1:1')
    for j in range(5):
        for x,w in ([(223,6),(235,6)] if j<3 else [(223,18)]):
            a.block(x,70-3*j,w,3,'',AMBER,WOOD)
    a.dim(223,81,241,81,'18')
    a.dim(250,58,250,73,'15')
    a.t(218,92,'净口 6 × 9，桥厚 6',3.38,TEAL,True)
    a.t(218,101,'例用 t3，耳下高 14',3.2,GREY)
    a.note(12,111,134,'木座试片    /    一侧用量，左右各做一套',[
       '前座底下 3 层，每层两片 8×6。上 2 层各用一片 8×18。',
       '后座 5 层各 8×18。示例两侧共小片 12、整片 14。先核余料。',
       '座高按耳下高加 1 后向上取整层。线口需试穿完整插头。',
       '若耳孔距 28 且对称，孔中心试位 X337、365，距内边仅 2。',
       '螺长暂按 6，耳厚若为 2，入木 4，桥下尚余 2。实量再定。',
       '木层用 AB。离机试孔、试拔，泡沫胶贴翼，机壳不粘。',
       '拆桨隔离三相，空载回中后断电装臂。验混控四角无卡滞。'],BLUE,8.05)
    a.head(153,118,'翼侧剖面 4:1    /    只削 E 底侧')
    a.block(155,129,44,20,'A',INK,PAPER)
    a.path([(199,129),(240,129),(240,149),(219,149)],TEAL,.32,fill=MINT,closed=True)
    a.line(159,127.6,239,127.6,TAPE,1)
    a.line(199,129,219,149,PINK,.6)
    a.t(229,141,'E',4,TEAL,True)
    a.t(244,134,'顶面贴带',3.25,TAPE,True)
    a.t(244,142,'底退 5',3.25,PINK,True)
    a.t(244,150,'板厚 5 时 45°',3.15,INK,True)
    for j,t in enumerate(['保留上棱 X464，底边退至 X469。A 固定边不削。','顶带宽 20，铰缝前后各搭 10。两舵端各留隙 1。','舵角试位 X470–484，须核实背板、带边与孔的重叠。','翼尖底边贴 X320–525，K 贴 X374–525。后缘缝在 X484。']):
        a.t(152,159+j*7.5,t,3.3,INK)


def lid(d):
    a=Page(d,'舱盖    /    左边同轴，右边分别量高','图 06     04、43、44、59–72     ·     3.4、3.5、10.1–10.3     ·     盖板完整纸样用 P1 第 27 页。这里从翼顶看，机头在左，磁铁在上方。')
    a.head(12,44,'盖前缘至后磁铁 1:1    /    磁铁从顶面投影，实物贴在背面')
    a.block(16,54,254,58,'',INK,WHITE)
    for x in [14,25,36,47,247]:
        a.block(16+x,67,4,32,'',GREY,PAPER)
    a.line(270,54,270,112,WHITE,.8)
    a.line(270,54,270,112,GREY,.23,THIN)
    for x in (76,246):
        a.block(x-8,59,16,14,'',AMBER,WOOD,DASH)
        a.dot(x,66,5,TEAL,.43)
        a.cross(x,66,2.3,TEAL)
        a.block(x-5.5,100.7,11,10.95)
        a.line(x-5.5,113.2,x+5.5,113.2,TEAL,1.35)
        a.guide(x,51,x,115,'X'+str(x-16))
    a.guide(16,113.2,269,113.2)
    a.t(160,69,'磁铁中心离右盖边 12   /   Y+17',3.65,TEAL,True,.5)
    a.t(160,86,'盖宽 58    ·    仅画前 254，尾段见 P1',3.5,INK,True,.5)
    a.t(160,105,'上叶伸入至 11.3   /   轴在左盖边外约 1.2',3.38,TEAL,True,.5)
    a.dim(280,54,280,66,'12')
    a.head(12,126,'托台单套 1:1    /    取两套')
    a.block(14,134,16,14,'台',AMBER,WOOD)
    a.block(36,134,20,14,'背',AMBER,WOOD)
    for x in [64,80]:
        a.path([(x,134),(x+10,134),(x+10,144)],AMBER,.25,fill=WOOD,closed=True)
    a.t(14,155,'16×14',3,INK,True)
    a.t(37,155,'20×14',3,INK,True)
    a.t(64,155,'10×10 两撑',3,INK,True)
    for i,t in enumerate(['各厚暂取 3，撑为直角三角形。','木接木薄涂 AB，背板两端各伸 2。','两撑齐台板前后端，避开包带。']):
        a.t(12,165+7.6*i,t,3.15,INK)
    a.note(97,122,94,'04 / 44    右壁内侧',[
     '各量一对包带、胶和两磁铁吸合总厚 h。',
     '从 SR 顶往下量 h 放台面，Z45.5−h。',
     '例 h4.7，前座下方净高约 7−4.7＝2.3。',
     '背板 20×14 与台板 16×3 贴壁用泡沫胶。',
     '磁铁贴木用相容 AB，贴 PP 先试泡沫胶。',
     '校极性，吸合面不涂胶。'],AMBER,7.53)
    a.note(195,122,90,'59–64    左壁外侧',[
     '25×11 为整副展开示例。两副共两根轴。',
     '下叶平贴左壁约 11×6.3。先试剥离。',
     '适配后用泡沫胶贴，轴节不涂。短带',
     '避开通风窗，开合 20 次不松动。',
     '磁铁仅锁盖。脱落立即收起，远离',
     '儿童和电池端子。'],TEAL,7.53)


def battery(d):
    a=Page(d,'可换电池    /    先试两道带，再定报警器','图 07     45–48、73–78、91–94     ·     4.2、7.3–7.4、9.2、10.4、11.2     ·     机头向左。电池中心 X137 用作初摆。底板厚、插头和线材按实物复核。')
    a.head(12,42,'翼顶 1:1    /    从 X60 起，右壁在上。示例假块已移至 X159 极限，勿据此认定飞行重心。')
    # Horizontal origin -36. At X159 the housing stops at X212.
    ox=-36
    for y in [54,107]:
        a.block(24,y,208,5)
    for x in (70,145):
        a.block(ox+x,64,75,38,'',AMBER,WOOD)
    a.block(ox+106,65.5,106,35,'',BLUE,SKY,DASH)
    a.t(107,84,'47  假块 106 × 35',3.13,BLUE,True,.5)
    for x in (120,166):
        a.block(ox+x-5,63,10,40,'',TAPE,None,DASH)
    a.block(ox+215,79,38,23.5,'92',AMBER,WOOD)
    a.block(ox+215,102.5,38,3,'',AMBER,WOOD)
    a.block(ox+215,105.5,38,1.5)
    a.block(ox+205,89,10,12,'94',BLUE,None,DASH,2.75)
    a.block(ox+74,82,30,16,'48  主头',BLUE,SKY,DASH)
    for x in [70,120,145,166,220]:
        a.guide(ox+x,51,ox+x,64,'X'+str(x))
    for x in (130,176):
        a.cross(ox+x,103,1.8,BLUE)
    a.t(38,76,'45',3.6,AMBER,True)
    a.t(170,75,'46',3.6,AMBER,True,1)
    a.t(222,117,'线夹中心 X130、176',3.16,GREY,True,1)
    a.dim(34,120,184,120,'托板共 150   /   明确接缝见 P1 第 5 页')
    a.note(236,49,49,'X159 试位',[
      '假块壳尾 X212。','托架起点 X215。','平面余量 3。','插头前伸 10，','必须核实高度。','两夹 X130、176。','带宽 10 为示意。'],AMBER,7.65)
    a.note(12,128,133,'01   左壁试件与插头',[
      '背板 38×16×3，托板 38×23.5×3。底齐 Z26，AB 胶接长边。',
      '薄魔术贴合厚先按 1.5，背板两端另留 8 贴保险带。',
      '绝缘垫两片 11×17×1，前沿比托板前边靠后 4 和 23。',
      '后移方案 X215–253。平衡头底距翼面 33 才试后限 X159，',
      '低位 28 先止 X149。原位 X206 起，高低限分别为 X150、140。',
      '须同时查盖下净空、焊点、声孔、后窗和可拆路径。'],TEAL,7.0)
    a.note(151,128,134,'02   托板、绑带与整机重心',[
      'X120 和 X166 两道带独立锚固。带路不能抬高托板或压线。',
      '上图 94 平衡头与电池在平面相交，先量高度。48 主头上下各',
      '余约 1.5，仅指模型。任何位置夹线、顶盖或碰电芯就缩短行程。',
      '电池同批实称 165.8 g。电池中心 X137 时全重估 594.0 g，',
      '重心估 X186.9。报警器、木座、胶等按净增量更新，避免重计。',
      '称量合盖状态整机，核对左右平衡。行程不能当飞行重心范围。'],BLUE,7.0)


def wiring(d):
    a=Page(d,'电装接线    /    从接收机沿线找到舵机','图 08     48–58、85–94     ·     4.4、9.1–9.5、10.4、11.4     ·     右翼顶局部 1:1，机头向上，飞机左侧按中线镜像。图上点位用于试摆，勿打孔。')
    # X230 at 39, aircraft right out toward the right of the page.
    def pt(x,y):
        return 34+y,41+x-230
    a.guide(*pt(230,0),*pt(372,0))
    a.block(*pt(246,-13.5),27,48,'50',BLUE,SKY,DASH)
    for i in range(6):
        y=9-3*i
        a.line(*pt(231 if i<3 else 239,y),*pt(246,y),TEAL if i<3 else RULE,1.25)
    a.block(*pt(230,24),5,82,'',TEAL,MINT)
    a.block(*pt(324.5,0),242,3,'',INK,PAPER)
    a.t(18,136,'326',3.25,INK,True)
    a.t(20,150,'轴线',3.05,GREY)
    a.t(20,157,'Y0',3.16,GREY,True)
    for y in (214.5,226.5):
        a.block(*pt(331,y),6,8,'',AMBER,WOOD)
    a.block(*pt(363,214.5),18,8,'',AMBER,WOOD)
    a.block(*pt(339.5,217.5),12,23,'52',BLUE,SKY,DASH)
    wire=next(r for r in R6['wiring']['leads'] if r['id']=='leadR')
    a.path([pt(x,y) for x,y,z in wire['pts']],BLUE,.48,DASH)
    for n,(x,y) in enumerate([(280,29),(288,52),(300,105),(313,157),(326,200)]):
        u,v=pt(x,y)
        a.cross(u,v,2.0,TEAL)
        a.t(u+(4 if not n else 0),v-4.8,['壁口 280','①  288 / 52','②  300 / 105','③  313 / 157','护套 326 / 200'][n],3.25,INK,True,0 if not n else .5)
    a.dot(*pt(334,212),1.55,PINK,.28)
    a.line(*pt(334,212),230,151,PINK,.27)
    a.t(228,153,'旧带取消，留线口',3.17,PINK,True,1)
    a.t(249,168,'机壳',3.05,AMBER,True,1)
    a.note(77,39,100,'接收机端子朝机头',[
     'CH1 右舵机，CH2 左舵机，CH3 电调为试接。',
     '按实物 S、+、− 逐列核对。CH4–6 暂空。',
     '只用单个匹配 BEC 供电。3S 禁止直连接收机。',
     'XT60 接电调。报警器核负极及逐节抽头再接。'],TEAL,7.12)
    a.note(181,39,104,'原线先量，再决定是否加长',[
      '用绳走实路，计入弯线、护套和插拔余量。',
      '不足时每侧试一条 30 cm 直延长线，禁用 Y 线。',
      '接头试放 X306.5、D131。短带跨外壳防脱，',
      '不可拉线芯，不把接头藏进翼板或孔里。'],BLUE,7.12)
    a.t(146,91,'标记为 X / D    ·    实物定孔',3.02,GREY,True)
    a.note(44,144,131,'翼面固定与回中',[
      '三处十字试贴短带，软套越杆。绕至前座净口，沿 D223.5、Z8.5 穿入。',
      '电调控制线沿左壁，X94、192 限位。留松弯，避开两道电池带。',
      '拆桨并隔离三相，空载回中再断电。装臂锁紧，查舵向和混控四角。'],TEAL,7.2)
    a.t(182,179,'粗蓝线为路径示意，非开槽线。',3.08,BLUE,True)


def fmt(n):
    return f'{n:g}'.replace('-','−')


def index(d,i):
    group=ROWS[i*8:i*8+8]
    a=Page(d,'逐件明细    /    '+group[0]['number']+' – '+group[-1]['number'],
           '点击编号查看整机位置，点图号或步骤跳转。坐标按合盖、回中、电池中心 X137、报警器后移试位。外廓含突出物，孔位和线长按实物。')
    a.rec(12,37,273,8,None,fill=INK)
    for x,t in [(14,'编号   /   零件与尺寸'),(77,'基准点 (X, Y, Z) 及外廓范围'),(153,'固定、留白与复核    /    D 表示距中线，不带正负号')]:
        a.t(x,42.5,t,3.28,WHITE,True)
    for j,row in enumerate(group):
        y=45+17.35*j
        f=row['fit']
        assert f['index']==len(d)
        a.rec(12,y,273,17.35,None,fill=PAPER if j%2==0 else WHITE)
        a.key(14,y+2,row['number'],TEAL if f['basis']=='设计' else AMBER)
        a.t(27,y+6.6,row['name'],3.5,INK,True,limit=47)
        a.t(14,y+13.3,f['basis']+'   '+f['size'],3.13,GREY,limit=60)
        a.link(12,y,63,16,row['link'])
        pt='   '.join(fmt(t) for t in row['point'])
        a.t(77,y+6.5,row['datum']+'   '+pt,3.15,TEAL,True,limit=73)
        spans='   '.join(k+'～'.join(fmt(v) for v in r) for k,r in zip('XYZ',row['bounds']))
        a.t(77,y+13.25,spans,3.08,GREY,limit=73)
        a.t(153,y+4.75,f['mount'],3.13,INK,limit=130)
        a.t(153,y+9.85,f['check'],3.1,AMBER,limit=130)
        a.t(153,y+15.1,'图 '+str(f['page'])+' ↗',3.09,TEAL,True)
        a.link(152,y+10.3,19,6.8,DATA['book']+'#page='+str(f['page']))
        for k,num in enumerate(f['steps']):
            x=175+k*25
            a.t(x,y+15.1,'步骤 '+num+' ↗',3.05,BLUE,True)
            a.link(x-1,y+10.3,24,6.8,SITE+'#build-'+num.replace('.','-'))



def rods(d,standalone=False):
    a=Page(d,'三根原杆切成四件    /    先量有效长度，再下锯','图 21     17、18、23、24     ·     2.4、2.5、5.3–5.5     ·     Ø3 实心碳杆。示例按每根可用 1000、每锯损耗 2 排料。实物未量，不按本页条形图截杆。',standalone)
    a.head(12,41,'01   下料示意    /    数字为 mm，粉线为锯口，浅灰为预估余料')
    for i in range(3):
        y=46+i*14
        a.t(12,y+6.4,f'第 {i+1} 根',3.62,INK,True)
        x=35
        groups=[(652,'23   RT 上横杆   652   /   两端方正' if not i else '24   RB 下横杆   652   /   两端方正'),(346,'余约 346')] if i<2 else [
          (401,'17   YL 左斜杆   401 毛坯'),(401,'18   YR 右斜杆   401 毛坯'),(194,'余约 194')]
        for j,(length,t) in enumerate(groups):
            last=j==len(groups)-1
            a.block(x,y,length*.244,9,t,GREY if last else (TEAL if i<2 else AMBER),PAPER if last else (MINT if i<2 else WOOD),fs=3.45)
            x+=length*.244
            if not last:
                a.line(x+.244,y-1,x+.244,y+10,PINK,.45)
                x+=.488
    a.t(12,91,'锯条落在废料侧。第三根先分出第一段，再以新端面为零量第二段。每段都留足 401，不能按一根杆上的 802 刻度连切。',3.44,INK,True)
    a.head(12,102,'02   翼底试摆    /    放大示意')
    # End faces are parallel lines at constant X, mirrored for the two wings.
    for i,k in enumerate(['右 YR','左 YL']):
        y=108+i*19
        a.t(12,y+7.6,k,3.4,INK,True)
        run=10*284/268
        off=0 if i else run
        pts=[(35+off,y),(106+off,y),(106+run-off,y+10),(35+run-off,y+10)]
        a.path(pts,BLUE,.35,fill=SKY,closed=True)
        a.guide(30,y+5,123,y+5)
        for u,v in [(pts[0],pts[3]),(pts[1],pts[2])]:
            a.line(*u,*v,PINK,.6)
            a.dot((u[0]+v[0])/2,y+5,.76,INK,.15,True)
        a.t(76,y+4,'两端平行',3.1,BLUE,True,.5)
    a.t(34,145,'前接 U',3.35,TEAL,True)
    a.t(103,145,'后抵 J',3.35,TEAL,True)
    a.t(12,153,'两黑点间 390.49    /    最长轴向约 393.67',3.55,INK,True)
    a.t(12,161,'端面与长轴约 43.34°，按木座实物划线。',3.22,GREY)
    a.note(130,98,155,'03   先直切，再单独修斜面',[
      '成人操作，先在废端试锯。包带划线，软垫夹稳，两侧支承，用细齿锯轻锯。',
      '23、24 各保留完整的 652。端面垂直，贴翼时轴线 X326，左右各 326。',
      '把下横杆 RB、前承座 U、后垫块 J 干摆在翼底。斜杆前端中心放 X45、',
      '距中线 20，后端中心放 X313、距中线 304。左右镜像。毛坯两端均分余量。',
      '顺木端面划两道平行线，标好朝上面，取下再锯，留少量逐次磨合。',
      '检查整段贴翼、端面平抵，V 和 Q 盖片放平。端头劈裂或短缺换料，勿拼杆。'],TEAL,7.85)
    a.t(12,173,'护目镜、防尘口罩、局部集尘，远离孩子和电装。碳粉导电，湿擦清理，勿吹扫。勿用剪钳硬断或手折。',3.48,AMBER,True)
    a.t(12,182,'原尺寸量规    /    F1 第 26 页 M1–M3 按 220、440 拼，Y1–Y2 在 200 拼。用钢尺验 50、652 和 390.49。第 27 页看接头。',3.16,TEAL,True)
    if not standalone:
        a.t(281,91,'打开量规 ↗',3.4,TEAL,True,1)
        a.link(243,84,40,10,SITE+'DD01-v04-rods.pdf')


def rod_pack():
    # Preserve F1 drawing coordinates and original sheet IDs 26 / 27.
    pack=fitz.open()
    rods(pack,True)
    with fitz.open(OUT/'DD01-v04-A4.pdf') as f1:
        pack.insert_pdf(f1,from_page=25,to_page=26)
    pack.set_metadata({'title':'DD01 · 碳杆下料、1:1 量规与接头'})
    pack.set_toc([[1,'下料与修斜口',1],[1,'原尺寸量规 · F1 第 26 页',2],[1,'翼底接头 · F1 第 27 页',3]])
    pack.xref_set_key(pack.pdf_catalog(),'ViewerPreferences','<</PrintScaling/None/Duplex/Simplex>>')
    pack.save(OUT/'DD01-v04-rods.pdf',garbage=4,deflate=True)
    pack.close()



def build():
    make.font=paint.font=font
    doc=fitz.open()
    for draw in (intro,nose,belly,wall,controls,lid,battery,wiring):
        draw(doc)
    for i in range(12):
        index(doc,i)
    rods(doc)
    rod_pack()
    assert len(doc)==21
    doc.set_metadata({'title':'DD01 纸燕 840 · R7 安装图与 94 件尺寸','author':'DD01'})
    doc.xref_set_key(doc.pdf_catalog(),'ViewerPreferences','<</PrintScaling/None/Duplex/Simplex>>')
    names=['校准与目录','机头','翼底与滑靴','舱壁与斜盖','木座与舵面','合页和托台','托板与报警器','接线']
    doc.set_toc([[1,t,p+1] for p,t in enumerate(names+['编号 '+r['number']+' 起' for r in ROWS[::8]]+['碳杆下料与修端'])])
    doc.save(FILE,garbage=4,deflate=True)
    doc.close()


if __name__=='__main__':
    build()
