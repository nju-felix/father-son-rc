"""DD01 Lite. The origin is the midpoint of A's short nose, not the edge of sheet 1."""
from functools import lru_cache
from pathlib import Path
import io

import fitz
from fontTools import subset
from fontTools.ttLib import TTFont
from wood11 import make, out
from make import Art, rect, MM

ink='102F45'
g='007369'
blue='2563A5'
mint='E7F6F2'
o='AC4A12'
grey='486276'
light='B8CECE'
w='FFFFFF'
purple='6E548E'
outline=[(u-450,v-8) for u,v in make.PLAN[0]['A'][0]]
assert outline==[(-420,484),(-379,484),(-379,464),(-68,464),(-68,484),(68,484),(68,464),(379,464),(379,484),(420,484),(420,320),(40,0),(-40,0),(-420,320),(-420,484)]

@lru_cache(None)
def font(bold):
    chars=Path(__file__).read_text()+'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
    face=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if bold else 'Regular')+'.ttc',fontNumber=2)
    ss=subset.Subsetter(options=subset.Options(retain_gids=True))
    ss.populate(text=chars)
    ss.subset(face)
    buf=io.BytesIO()
    face.save(buf)
    return fitz.Font(fontbuffer=buf.getvalue())

def save(doc,tag,title):
    doc.set_metadata({'title': 'DD01 纸燕 840 · '+title})
    doc.xref_set_key(doc.pdf_catalog(),'ViewerPreferences','<</PrintScaling/None/Duplex/Simplex>>')
    doc.save(out/('DD01-Lite-'+tag+'.pdf'),deflate=True,garbage=4)
    doc.close()

def sideface(a,top,y):
    t,L=a.text,a.line
    X=69
    k=.143
    def xy(d,x): return X+k*d,y+k*x
    def line(d,x,e,z,col,width=.34,dash=None):
        L(*xy(d,x),*xy(e,z),col,width,dash)
    def mark(d,x,c,r=.68):
        a.dot(*xy(d,x),r,c,.12,True)
    def band(d,x,e,z,col,edge=None):
        a.rec(*xy(d,x),k*(e-d),k*(z-x),edge,.15,fill=col)
    def group(yy,title,rows,col=blue):
        t(136,yy,title,3.64,col,True,0,65)
        for n,row in enumerate(rows):
            t(136,yy+5.05*(n+1),row,3.07,ink,False,0,65.5)
    a.rec(8,y-14,194,8,None,fill=ink)
    t(11,y-8.4,'01   正面   /   翼顶' if top else '02   反面   /   翼底',4.05,w,True)
    t(199,y-8.55,'机头朝上，左手边是飞机左翼' if top else '沿中线左右翻，机头仍朝上，左手边变成飞机右翼',3.25,'D7F2EB',True,1)
    a.path([xy(d,x) for d,x in outline],ink,.45,fill='F7FBFC',closed=True)
    # Distinguish the pre-cut edge from the later assembled tail.
    for sign in [-1,1]:
        for d in (420,379,68):
            line(sign*d,484,sign*d,525,grey,.23,[.85,.85])
        line(sign*68,464,sign*68,484,grey,.23)
        line(sign*379,464,sign*379,484,grey,.23)
    line(-420,525,420,525,grey,.27,[1.2,1])
    # Stations for dry layout before paint. Retain the full outline of the blank.
    if top:
        band(-12.5,70,12.5,220,'FFD8AB',o)
        for h in [-1,1]:
            band(*([24,0,29,312] if h>0 else [-29,0,-24,312]),blue)
            band(*([21,0,24,60] if h>0 else [-24,0,-21,60]),purple)
            band(*([415,320,420,484] if h>0 else [-420,320,-415,484]),blue)
            band(*([69,454,378,464] if h>0 else [-378,454,-69,464]),'D7E7F7')
            d=h*223.5
            for x,lo,hi in [(339,-9,-3),(339,3,9),(371,-9,9)]:
                band(d+lo,x,d+hi,x+8,'FEE6C1',purple)
            a.cross(*xy(d,359),1.55,o)
            a.dot(*xy(d,359),.82,o,.33)
        band(-2.5,374,2.5,484,blue)
    else:
        band(-2.5,0,2.5,314,'7EAFE0')
        for h in [-1,1]:
            for d,e,x,z in [(9,25,0,45),(292,322,313,324.5),(2.5,7.5,10,195)]:
                band(min(h*d,h*e),x,max(h*d,h*e),z,'BBD8F2',blue)
            line(h*20,45,h*304,313,blue,.55)
            mark(h*20,45,blue)
            mark(h*304,313,blue)
    line(0,0,0,484,g,.47,[2,1])
    line(-326,326,326,326,g,.63)
    for d,x in [(0,0),(0,484),(-326,326),(326,326),(0,326)]:
        mark(d,x,g)
    a.line(X,y-1,X,y-4,g,.33)
    t(X-2,y-1.5,'40',2.8,g,True,1)
    t(X+2,y-1.5,'40',2.8,g,True)
    t(84,y+1.2,'X0  起尺',3.3,g,True)
    L(X+.7,y,82,y,g,.22)
    t(9,y+2,'飞机左翼  L' if top else '飞机右翼  R',3.48,ink,True)
    t(129,y+2,'飞机右翼  R' if top else '飞机左翼  L',3.48,ink,True,1)
    # Crossbar station is also measurable 158 mm forward of either fixed tab.
    for h in [-1,1]:
        x=X+326*k*h
        L(x,y+46.62,x,y+43.9,g,.32)
    t(60,y+43.9,'23   RT   X326' if top else '24   RB   X326',3.26,g,True,1)
    t(78,y+43.9,'左右各 326',3.26,g,True)
    L(70.5,y+47.6,70.5,y+49.3,g,.22)
    L(70.5,y+49.3,72.2,y+49.3,g,.22)
    L(72.2,y+49.3,72.2,y+47.6,g,.22)
    if top:
        L(*xy(-29,145),51,y+20.735,blue,.3)
        t(49.6,y+21.8,'舱壁',3.25,blue,True,1)
        a.path([xy(12.5,112),(89,y+16),(93,y+12)],o,.28)
        t(93.5,y+11.85,'魔术贴留白',3.15,o,True)
        for h in [-1,1]:
            t(X+h*223.5*k,y+57.5,'舵机试位',3.05,o,True,.5)
        t(74,y+57,'K',3,blue,True)
        L(69.4,y+56,73,y+56,blue,.24)
        t(10,y+36,'翼尖',3.15,blue,True)
        a.path([(13,y+37),(10,y+41),(9.4,y+49)],blue,.25)
        group(y+.7,'A   机舱两边各画两条线',[
            '41 / 42   舱壁 SL、SR 从 X0 到 X312。',
            '内边离中线 24，外边 29，舱净宽 48。',
            '11 / 12   前木片 P 在 X0–60、D21–24。'])
        group(y+23,'B   舵机与双耳木座试摆',[
            '51 / 52   沿中线量到 X359，横着向',
            '左右各量 223.5，标机壳中心。先试摆。',
            '木脚 X339–347、371–379，先留裸板。'],o)
        group(y+45.3,'C   涂装前给胶和胶带留白',[
            '26 / 27   翼尖从 X320 起，贴外沿内侧 5。',
            '28   中央折片 K 从 X374 起，居中宽 5。',
            '这三件以后随固定后缘延至 X525。',
            '29 / 30   铰带在 A 上占 X454–464，',
            '每侧 D69–378。上横杆压带宽 20。'])
    else:
        a.path([xy(-20,45),(49,y+6.44),(45,y+11)],blue,.28)
        t(44,y+12.1,'起点 U',3.3,blue,True,1)
        t(16,y+18,'X45 / D20',3.25,blue,True)
        a.path([xy(304,313),(120,y+36),(120,y+30)],blue,.3)
        t(128,y+22.7,'终点 J',3.3,blue,True,1)
        t(128,y+28,'X313 / D304',3.2,blue,True,1)
        t(44,y+36.8,'右斜杆',3.1,blue,True,.5)
        t(94,y+36.8,'左斜杆',3.1,blue,True,.5)
        L(*xy(7.5,173),79,y+24.74,blue,.3)
        t(80,y+25.8,'B0',3.2,blue,True)
        t(63,y+55,'与正面横杆',3.17,g,True,1)
        t(75,y+55,'上下对正',3.17,g,True)
        group(y+.7,'D   两侧各连一条斜线',[
            '17 / 18   从 X45 向外量 20，点在 U 后沿。',
            '从 X313 向外量 304，点在 J 前沿。',
            '同侧两点连线。沿中线量 X，勿沿斜边量。'])
        group(y+23,'E   斜杆两端的木片',[
            '13 / 14   前承座 U 在 X0–45、D9–25。',
            '19 / 20   后垫块 J 在 X313–324.5，',
            'D292–322。J 后沿紧靠下横杆前缘。',
            '盖片 V、Q 压在木和杆上，先不描。'])
        group(y+50.2,'F   沿中线标腹脊',[
            '34   B0 从 X0 到 X314，中线两侧各 2.5。',
            '35 / 36   补片从 X10 到 X195，左右',
            '各占 D2.5–7.5。穿带口等实物试绕。'])
    for h in [-1,1]:
        line(h*68,464,h*379,464,ink,.47)
    t(37,y+63.7,'X464  舵口前边',3.14,ink,True,.5)
    t(101,y+63.7,'X464  舵口前边',3.14,ink,True,.5)
    t(69,y+73.6,'X484  中点',3.1,g,True,.5)
    t(10,y+73.65,'X484  接固定后缘',2.97,ink,True)
    t(127.7,y+73.65,'X525  拼好才有',3.0,grey,True,1)
    a.line(132.6,y-2.5,132.6,y+75.7,light,.27)

def overview():
    doc=fitz.open()
    a=Art(doc,210,297)
    t=a.text
    t(8,11,'DD01    /    纸燕 840     ·     v0.4  修订 B      /      第 1.2 步',3.5,g,True)
    t(202,11,'设计尺寸  mm     /     读数画线，勿按缩图描板',3.18,grey,True,1)
    t(8,21,'主翼 A   正反面定位图',7.3,ink,True)
    t(202,20.6,'25 号件      840 × 484 × 5      只画线，先不切、不粘',3.55,ink,True,1)
    t(8,28,'1    找中点',3.48,g,True)
    t(31,28,'窄鼻平边宽 80，取中点。尾部中间的凸边宽 136，左右各量 68 取中点。两点连成中线。',3.37,ink,False,0,171)
    t(8,34,'2    定直角',3.48,g,True)
    t(31,34,'沿中线向后量 X，垂直中线向两侧量 D。到 X326 各量 D326 连横杆线，端点离两侧直边各 94。',3.37,ink,False,0,171)
    a.line(8,39.1,16,39.1,g,.7)
    t(18,40.3,'两面都画的基准',3.26,g,True)
    a.line(59,39.1,67,39.1,blue,.65)
    t(69,40.3,'本面定位',3.26,blue,True)
    a.cross(102,39.1,1.35,o)
    t(105,40.3,'先试摆，别开孔',3.26,o,True)
    a.line(151,39.1,159,39.1,grey,.35,[1.4,1])
    t(161,40.3,'后续拼上，先不画',3.26,grey,True)
    sideface(a,True,58)
    sideface(a,False,155)
    a.rec(8,235,194,11,None,fill=mint)
    t(11,242,'复核',3.55,g,True)
    t(24,242,'横杆线距 X484 凸边 158，距 X464 舵口前边 138。两面核对，三处凸边和两个舵口沿现成板边认。',3.29,ink,True,0,175)
    t(8,255,'魔术贴   /   按紧咬合，揭开可拆',4.6,ink,True)
    t(202,254.7,'第 7.2 步才贴    ·    现在只留白',3.4,o,True,1)
    a.rec(8,259,70,28,None,fill='F2F6F9')
    a.rec(12,261,38,5,None,fill=ink)
    t(31,264.7,'电池底部',3.05,w,True,.5)
    a.line(13,267,49,267,o,.92)
    for i in range(10):
        x=14+3.65*i
        a.path([(x,267),(x,270),(x+.45,270.6),(x+1.45,270.6),(x+1.92,270),(x+1.92,269.2)],o,.47)
    t(53,269.8,'硬勾面朝下',3.28,o,True)
    for i in range(14):
        x=13+2.51*i
        a.path([(x+.5,278),(x,275.9),(x+.5,274.9),(x+1.5,274.7),(x+2.2,275.7),(x+1.6,278)],g,.38)
    a.line(13,278,49,278,g,.92)
    t(53,277,'软毛面朝上',3.28,g,True)
    a.rec(12,279,38,5,None,fill='C6E9E1')
    t(31,282.7,'主翼正面舱底',3,ink,True,.5)
    for j,st in enumerate(['像运动鞋的粘扣带。背胶贴物体，勾和毛互相压住。','毛面居中留 X70–220，长 150。模型宽 25，按实物复核。','勾面贴电池底，避开线头。另用两道独立绑带锁紧。','画图案前先试摆，接触面和胶带落脚处都留裸板。']):
        t(82,264+j*6.6,st,3.42,ink if j!=2 else o,j==2,0,120)
    save(doc,'marks','主翼 A 正反面定位')
    with fitz.open(out/'DD01-Lite-marks.pdf') as view:
        view[0].get_pixmap(dpi=270).save(out/'DD01-Lite-marks.png')

def master(a,top):
    # Actual mm, with 16 mm beyond the wingtips and 14 mm ahead of the nose.
    def p(d,x): return (436+d,14+x)
    def line(d,x,e,z,c=g,th=.3,dash=None):
        a.line(*p(d,x),*p(e,z),c,th,dash)
    def text(d,x,s,c=ink,size=4.4,align=.5):
        a.text(*p(d,x),s,size,c,True,align)
    def pin(d,x,c=g):
        a.dot(*p(d,x),1.25,c,.25)
        a.cross(*p(d,x),2.65,c)
    def box(d,x,e,z,c=blue,fill='F3F8FE'):
        a.rec(*p(min(d,e),x),abs(e-d),z-x,c,.24,[2,.8],fill)
    a.path([p(d,x) for d,x in outline],ink,.35,closed=True)
    if top:
        box(-12.5,70,12.5,220,o,'FFF7EC')
        box(-2.5,374,2.5,484)
        text(37,400,'28  K  中央折片',blue)
        text(40,407,'X374 起，居中宽 5',blue)
        text(141,130,'毛面试摆 150 × 25',o)
        text(141,138,'舱底 X70–220，宽按实物核对',o)
        line(12.5,128,115,128,o,.22)
    else:
        box(-2.5,0,2.5,314)
        text(44,212,'34  B0  中央腹脊',blue)
        text(42,220,'X0–314，宽 5',blue)
        text(-46,161,'补片 D2.5–7.5',blue)
    for sign,word in [(-1,'左' if top else '右'),(1,'右' if top else '左')]:
        text(sign*178,58,'飞机'+word+'翼',ink,7)
        text(sign*178,73,'主翼 A  /  '+('正面  翼顶' if top else '反面  翼底'),g,5)
        text(sign*178,87,'沿中线量 X，垂直中线向外量 D',grey)
        text(sign*178,97,'黑线仅核轮廓，铅笔点记，移走纸样再连线',grey)
        if top:
            box(sign*21,0,sign*24,60,purple)
            box(sign*24,0,sign*29,312)
            box(sign*415,320,sign*420,484)
            box(sign*69,454,sign*378,464)
            box(0,316,sign*326,336,g,w)
            text(sign*177,408,'舵机试位   X359 / D223.5',o)
            text(sign*177,417,'只点机壳中心，两耳试摆后再描木脚',o)
            for x,lo,hi in [(339,214.5,220.5),(339,226.5,232.5),(371,214.5,232.5)]:
                box(sign*lo,x,sign*hi,x+8,purple,'F4ECFE')
            text(sign*163,355,'前脚 X339–347',purple)
            text(sign*163,374,'后座 X371–379',purple)
            text(sign*172,390,'与压带净留 3，座底只贴裸板',purple)
            pin(sign*223.5,359,o)
            text(sign*177,450,'舵口上棱 X464   /   铰带在 A 上搭 10',blue)
            text(sign*52,176,'舱壁 5 宽',blue)
            text(sign*53,184,'D24–29',blue)
            text(sign*53,192,'X0–312',blue)
            text(sign*383,391,'翼尖内留 5',blue)
            text(sign*178,311,'20 宽纤维压带留白',g)
        else:
            box(sign*2.5,10,sign*7.5,195)
            box(sign*9,0,sign*25,45)
            box(sign*292,313,sign*322,324.5)
            line(sign*20,45,sign*304,313,blue,.45)
            pin(sign*20,45,blue)
            pin(sign*304,313,blue)
            text(sign*23,86,'X45 / D20',blue)
            text(sign*178,294,'X313 / D304',blue)
            text(sign*365,348,'J 后沿 X324.5',blue)
            text(sign*364,356,'D292–322',blue)
            text(sign*115,189,word+'斜杆轴线',blue)
            text(sign*178,455,'X464  舵口前边',ink)
        text(sign*322,385,'横杆端点 D326',g)
        text(sign*322,393,'离侧边 94',g)
        line(sign*326,326,sign*420,326,grey,.2,[1,2])
        text(sign*374,321,'94',grey)
        text(sign*408,476,'484',ink,3.9)
        text(sign*178,272,'十字为转印参考点，禁止据此打孔或开槽',o,4)
    line(0,0,0,484,g,.36,[5,1.2])
    line(-326,326,326,326,g,.45)
    for d,x in [(0,0),(0,484),(0,326),(-326,326),(326,326)]:
        pin(d,x)
    text(0,-4,'窄鼻中点   X0',g,4.5)
    text(-33,477,'X484 中点',ink)
    text(8,352,('23  RT  上横杆' if top else '24  RB  下横杆')+'   X326   左右各 326',g,4.1,0)
    text(-43,368,'横杆轴线与中线垂直',g)
    if not top:
        text(-48,300,'两侧 U 占 X0–45',blue)
        text(-48,307,'内边 D9，外边 D25',blue)

def tiled():
    doc=fitz.open()
    for top,code in [(True,'T'),(False,'B')]:
        with fitz.open() as drawing:
            master(Art(drawing,872,528),top)
            for row in range(2):
                for col in range(5):
                    a=Art(doc,210,297)
                    n=row*5+col+1
                    side='正面  /  翼顶' if top else '反面  /  翼底'
                    x=172*col
                    y=250*row
                    a.page.show_pdf_page(rect(13,17,184,262),drawing,0,clip=rect(x,y,184,262),keep_proportion=False)
                    a.rec(19,23,172,250,grey,.17,[2,1])
                    for u in [19,191]:
                        for v in [23,273]:
                            a.cross(u,v,3.5,grey)
                    t=a.text
                    t(11,10.5,'DD01  /  B   ·   主翼 A    '+side,3.9,ink,True)
                    t(108,10.5,'机头朝上   ·   单面 100%   ·   mm',3.3,g,True,.5)
                    t(199,10.5,f'{code}{n:02}    /    第 {row+1} 行   第 {col+1} 列',3.65,ink,True,1)
                    t(11,15,'上排 01–05，下排 06–10，从左至右。沿灰虚框裁去下张纸的左边、上边，套准十字。',3.0,grey,False,0,188)
                    t(11,283,'虚框 172 × 250     /     青色为基准，蓝色为定位，橙色试摆。请勿切板。',3.0,ink,True,0,128)
                    t(11,288,'先量 50 标尺。对齐鼻中点和尾中点。若比例不符请直接按尺寸量。',3.0,grey,False,0,128)
                    a.line(147,284,197,284,g,.29)
                    for j in range(6):
                        a.line(147+10*j,284,147+10*j,281 if j in [0,5] else 282.5,g,.3)
                    t(172,288.5,'50 mm',3.1,g,True,.5)
    doc.set_toc([[1,'正面 01–10',1],[1,'反面 01–10',11]])
    save(doc,'transfer','主翼 A 双面转印 1:1')
    with fitz.open(out/'DD01-Lite-transfer.pdf') as pages:
        assert len(pages)==20
        for j,page in enumerate(pages):
            paths=page.get_drawings()
            assert any(abs((r['rect'].width/MM)-50)<.01 and r['rect'].height<.01 for r in paths)
            assert any(abs((r['rect'].width/MM)-172)<.01 and abs((r['rect'].height/MM)-250)<.01 for r in paths)
            for r in paths:
                u=r['rect'].width/MM
                if abs(u-652)<.1:
                    assert abs(u-652)<.01
                    assert abs(r['rect'].x0/MM-(13+436-326-172*(j%5)))<.01
                    assert abs(r['rect'].y0/MM-(17+14+326-250*((j%10)//5)))<.01

if __name__=='__main__':
    make.font=font
    overview()
    tiled()
