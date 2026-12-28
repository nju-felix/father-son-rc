"""P1. Reuse the R6 GLB's exact 13 UV faces and F1 datum in tiled paper drawings.
Lengths, including font sizes and all page coordinates here, are millimetres.
"""
import io
import json
import math
from pathlib import Path
from functools import lru_cache
import fitz
from fontTools import subset
from fontTools.ttLib import TTFont
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union
import make as f
from make import Art, MM, pos, rect, rgb

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'print'
BASE = 'DD01-v04-paint-'
INK, GREY, RULE = '13334B','445F70','B4C8D1'
TEAL, MINT = '006E65','E9F6F1'
PINK, ROSE = 'BB3750','FFF2F3'
TAPE, LILAC = '763B99','F5EEFB'
BLUE, SKY = '16578D','EAF3FC'
DARK, OCEAN, ORANGE, SUN = '11365A','26A5E0','FA5726','FFCE28'
AMBER, CREAM = '984505','FFF3DC'
THIN = [.65, 1.15]
DASH = [2.2, 1.1]
CW, CH = 174, 265
W,H = CW*5,CH*2
MID,NOSE = W/2,2.5
GLB = (ROOT/'DD01-v04.glb').read_bytes()
END = 20 + int.from_bytes(GLB[12:16],'little')
G = json.loads(GLB[20:END])
R6 = G['extras']['dd01']
BOUNDS = {r['id']:r['bounds'] for r in R6['positions']['items']}
LIVERY = R6['livery']
assert len(LIVERY)==13 and len(BOUNDS)==94
FACES = set()


@lru_cache(None)
def font(b):
    # The F1 primitives expect subset fonts with the original CFF glyph indices.
    chars = Path(__file__).read_text()+'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    opts = subset.Options(retain_gids=True)
    face = TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',fontNumber=2)
    ss = subset.Subsetter(options=opts)
    ss.populate(text=chars)
    ss.subset(face)
    buf=io.BytesIO()
    face.save(buf)
    return fitz.Font(fontbuffer=buf.getvalue())


@lru_cache(None)
def texture(n):
    v=G['bufferViews'][G['images'][n]['bufferView']]
    a=END+8+v['byteOffset']
    return GLB[a:a+v['byteLength']]


class Sheet(Art):
    def t(self,x,y,s,z=3.25,c=INK,b=False,a=0,limit=0,rot=0):
        if limit:
            width=font(b).text_length(str(s),fontsize=z)
            if width>limit:
                z*=limit/width
                assert z>=2.54,(s,z)
        self.text(x,y,s,z,c,b,a,rotate=rot)

    def tag(self,x,y,s,c=TEAL,z=3.0,a=.5):
        w=font(True).text_length(s,fontsize=z)+3.6
        self.rec(x-a*w,y-z-.8,w,z+2.6,None,fill='FFFFFF')
        self.t(x,y,s,z,c,True,a)

    def key(self,x,y,code,c=TEAL):
        self.rec(x,y,11,6.4,None,fill=c)
        self.t(x+5.5,y+4.5,code,3.1,'FFFFFF',True,.5)

    def note(self,x,y,w,title,lines,tone=TEAL,h=6.4):
        bg={AMBER:CREAM,TEAL:MINT,BLUE:SKY,PINK:ROSE,TAPE:LILAC}[tone]
        self.rec(x,y,w,h*len(lines)+13,None,fill=bg)
        self.rec(x,y,1,h*len(lines)+13,None,fill=tone)
        self.t(x+4,y+6.7,title,3.95,tone,True,limit=w-8)
        for i,line in enumerate(lines):
            self.t(x+4,y+13.4+i*h,line,3.24,INK,limit=w-7)

    def table(self,x,y,widths,heads,rows,rh=8.6,fs=3.25):
        for i,row in enumerate([heads]+rows):
            yy=y+i*rh
            self.rec(x,yy,sum(widths),rh,None,fill=INK if not i else ('F0F6F8' if i%2 else 'FFFFFF'))
            offset=x
            assert len(row)==len(widths)
            for j,(w,cell) in enumerate(zip(widths,row)):
                self.t(offset+2,yy+rh*.5+fs*.37,cell,fs,'FFFFFF' if not i else (TEAL if not j else INK),
                       not i or j==0,limit=w-3.6)
                offset+=w

    def pic(self,name,x,y,k=1,mirror=False):
        face=LIVERY[name]
        FACES.add(name)
        w,h=face['width']*k,face['height']*k
        if mirror:
            # Reverse the PDF placement matrix for the far face without changing any bitmap.
            self.page.wrap_contents()
            self.page.insert_image(rect(x,y,w,h),stream=texture(face['image']),keep_proportion=False)
            ref=self.page.get_contents()[-1]
            doc=self.page.parent
            data=doc.xref_stream(ref)
            doc.update_stream(ref,f'q -1 0 0 1 {(2*x+w)*MM:.6f} 0 cm\n'.encode()+data+b'\nQ')
        else:
            self.page.insert_image(rect(x,y,w,h),stream=texture(face['image']),keep_proportion=False)

    def hatch(self,poly,step=4.5):
        if poly.is_empty:
            return
        shape=self.page.new_shape()
        l,t,r,b=poly.bounds
        for j in range(math.floor((l+t)/step),math.ceil((r+b)/step)+1):
            d=j*step
            hit=poly.intersection(LineString([(l-1,d-l+1),(r+1,d-r-1)]))
            for line in getattr(hit,'geoms',[hit]):
                if line.geom_type=='LineString' and line.length>.05:
                    shape.draw_line(pos(*line.coords[0]),pos(*line.coords[-1]))
        shape.finish(width=.14*MM,color=rgb('D87682'))
        shape.commit()

    def dim(self,x,y,X,Y,txt,c=GREY):
        horiz=y==Y
        self.line(x,y,X,Y,c,.18)
        for u,v in [(x,y),(X,Y)]:
            self.line(u-1.25,v+1.25,u+1.25,v-1.25,c,.25)
        if horiz:
            self.t((x+X)/2,y-1.55,txt,3.04,c,True,.5)
        else:
            self.t(x-1.8,(y+Y)/2,txt,3.04,c,True,.5,rot=90)


def page(d,n,title,sub='',wide=True):
    w,h=(297,210) if wide else (210,297)
    a=Sheet(d,w,h)
    a.t(12,14.2,'DD01    /    纸燕 840     +     v0.4 R6     /     P1',3.5,TEAL,True)
    a.t(w-12,14.2,f'A4     ·     mm          {n:02}   /   32',3.5,GREY,True,1)
    a.line(12,18,w-12,18,RULE,.24)
    a.t(12,28,title,6.35,INK,True)
    if sub:
        a.t(12,35,sub,3.45,GREY,limit=w-24)
    a.line(12,h-21,w-12,h-21,RULE)
    a.t(12,h-13,'只描彩色与卡通轮廓    /    单面 100%    /    复量 50 mm',3.2,GREY)
    a.ruler(w-62,h-13)
    return a


def frame(a,x,y,w,h,color=TEAL,fill=None,dash=None):
    a.rec(x,y,w,h,color,.29,dash,fill)


def r6(id):
    (x,X),(y,Y),_=BOUNDS[id]
    return x,X,y,Y


def wing(d,under):
    a=Sheet(d,W,H)
    side=-1 if under else 1
    def uv(x,y):
        return MID+side*y,NOSE+x
    def block(x,X,y,Y):
        p=uv(x,y);q=uv(X,Y)
        return min(p[0],q[0]),p[1],abs(Y-y),X-x
    def mark(x,X,y,Y,style='pp'):
        c,color,dash={
            'pp':(TEAL,MINT,None),'ply':(TEAL,'DDF0E6',None),
            'tape':(TAPE,None,DASH),'test':(BLUE,None,DASH),
            'cover':(AMBER,None,[3,1,.5,1])}[style]
        frame(a,*block(x,X,y,Y),c,color,dash)
    def part(id,style='pp'):
        mark(*r6(id),style)
    def segment(x,y,X,Y,c=BLUE,l=.22,dashes=None):
        a.line(*uv(x,y),*uv(X,Y),c,l,dashes)
    def word(x,y,t,c=TEAL,z=3.1,rot=0):
        a.t(*uv(x,y),t,z,c,True,.5,rot=rot)
    def patch(x,X,y,Y):
        u,v,w,h=block(x,X,y,Y)
        return box(u,v,u+w,v+h)
    def leader(x,y,X,Y,t,c=TEAL):
        p=uv(x,y);end=uv(X,Y)
        a.line(*p,*end,c,.22)
        a.dot(*p,.65,c,.2,True)
        a.t(end[0]+(2 if end[0]>p[0] else -2),end[1]+1.1,t,3.22,c,True,0 if end[0]>p[0] else 1)
    # F1 A was nested with the nose at (450,8). Other five separate pieces
    # have installed bounds recorded in R6. No lip, air gap or scarf is added.
    A=Polygon([uv(v-8,u-450) for u,v in f.PLAN[0]['A'][0]])
    assert A.bounds==(15,2.5,855,486.5)
    solids=[A]+[patch(*r6(k)) for k in ['T0','TL','TR','EL','ER']]
    pp=unary_union(solids)
    reserves=[patch(0,525,-34,34),patch(317,335,-420,420)]
    for s in (-1,1):
        reserves.extend([patch(320,525,406*s,420*s),patch(444,484,68*s,379*s),
                         patch(474,494,-68,68),patch(474,494,379*s,420*s)])
        if under:
            reserves.append(LineString([uv(45,20*s),uv(313,304*s)]).buffer(9,cap_style=2))
            reserves.append(patch(0,60,9*s,37*s))
            reserves.append(patch(305,331,292*s,322*s))
        else:
            reserves.append(patch(330,375,210*s,237*s))
            reserves.append(patch(464,490,216*s,231*s))
            reserves.append(LineString([uv(x,y*s) for x,y in [(280,29),(288,52),(300,105),(313,157),(326,200),(334,212),(336,223.5)]]).buffer(8))
        for x,y in [(288,52),(300,105),(313,157)] if not under else []:
            reserves.append(patch(x-10,x+10,(y-5)*s,(y+5)*s))
        reserves.append(patch(314,338,57*s,77*s))
    a.hatch(unary_union(reserves).intersection(pp))
    a.pic('bottom' if under else 'top',15,NOSE)
    if not under:
        for k in 'LR':
            a.pic('elev'+k,*uv(464,r6('E'+k)[2]))
    for shape in solids:
        a.path(list(shape.exterior.coords),INK,.32)
    for s,k in [(-1,'L'),(1,'R')]:
        # Temporary tape footprints. A and the elevons rotate around X464.
        for y in (33,395):
            mark(474,494,(y-10)*s,(y+10)*s,'tape')
        if not under:
            mark(454,474,69*s,378*s,'tape')
            word(461,136*s,'只贴翼顶  ·  20 宽纤维带',TAPE)
            word(471,306*s,'X464  ·  缝两侧各搭 10',TAPE)
            # Only the first 205 mm of the 225 mm tip land on A and TL/TR.
            fx,tail,fy,fY=r6('F'+k)
            assert tail==545
            mark(fx,525,fy,fY)
            word(416,417.5*s,'F'+k+'   /   5 × 205',TEAL,2.9,90)
            for lo,hi in [(214.5,220.5),(226.5,232.5)]:
                mark(331,339,lo*s,hi*s,'ply')
            mark(363,371,214.5*s,232.5*s,'ply')
            part('servo'+k,'test')
            a.cross(*uv(351,s*223.5),2.3,BLUE)
            segment(357,s*223.5,475,s*223.5,BLUE,.22,THIN)
            a.dot(*uv(475,s*223.5),1.4,BLUE,.24)
            word(407,s*236,'拉杆投影  ·  不粘',BLUE,3.0,90)
            word(408,s*211,'舵机 '+k+'   /   X351',BLUE,3.05,90)
            word(503,s*223.5,'E'+k+'   /   309 × 61',GREY)
            word(511,s*223.5,'机身'+('左' if k=='L' else '右')+'侧   ·   仅画上面',GREY,3)
            for x,y in [(288,52),(300,105),(313,157),(334,212)]:
                a.cross(*uv(x,y*s),1.8,BLUE)
            a.path([uv(x,y*s) for x,y in [(280,29),(287,48),(288,52),(300,105),(313,157),
                    (322,185),(326,200),(333,209),(334,212),(336,223.5),(339.5,223.5)]],BLUE,.29,DASH)
            word(309,s*72,'走线试摆 '+k,BLUE,3)
        else:
            part('U'+k,'ply')
            part('J'+k,'ply')
            # Width of the rod is indicated by two thin parallel edges.
            dy=1.5*math.hypot(268,284)/268
            for offset in [-dy,dy]:
                segment(45,(20+offset)*s,313,(304+offset)*s,TEAL,.22)
            segment(45,20*s,313,304*s,TEAL,.26,THIN)
            for x,y in [(45,20),(313,304)]:
                a.cross(*uv(x,y*s),1.7,INK)
            part('V'+k,'cover')
            part('Q'+k,'cover')
            word(24,s*17,'U'+k,TEAL)
            word(24,s*31,'V'+k+'  盖',AMBER,3,90)
            word(321,s*307,'J'+k,TEAL,3)
            word(303,s*307,'Q'+k+'  跨接',AMBER)
            leader(168,150.34*s,170,101*s,'Y'+k+'  斜杆   Ø3')
            leader(311,301.88*s,280,253*s,'X313  ·  偏 304')
            word(207,s*172,'中段接触线贴翼底',TEAL)
            word(503,s*223.5,'E'+k+'  背面留白    /    勿贴铰链带',GREY)
        word(513,s*397,'T'+k,INK)
        mark(314,338,57*s,77*s,'tape')
    # Wing-root and central spar datums.
    segment(0,0,525,0,BLUE,.23,[8,1.5,1.5,1.5])
    for x in (0,45,60,70,120,145,166,220,246,294,312,326,374,464,484,525):
        segment(x,-2,x,2,BLUE)
    if under:
        part('B0')
        word(168,0,'B0  腹脊   /   314 × 5',TEAL,3,90)
        for s,k in [(-1,'L'),(1,'R')]:
            part('G'+k)
            word(100,s*5,'G'+k+'  补片  /  185 × 5',TEAL,2.9,90)
            leader(45,20*s,61,60*s,'X45  ·  偏 20')
            word(245,s*12,'中线  Y0',BLUE,3,90)
    else:
        for s,k in [(-1,'L'),(1,'R')]:
            part('P'+k,'ply')
            part('S'+k)
            word(149,s*26.5,'S'+k+'  舱壁   /   312 × 5',TEAL,2.9,90)
            word(32,s*22.5,'P'+k,TEAL,2.65,90)
            leader(84,s*24,83,s*41,'内壁 24')
        for k,name in [('W0','前托板'),('W1','后托板')]:
            part(k,'ply')
            x,X,_,_=r6(k)
            word(x+(23 if k=='W0' else 40),0,k+'  '+name,TEAL,3.7)
            word(x+(32 if k=='W0' else 49),0,'75 × 38',TEAL)
        for x in (120,166):
            mark(x-5,x+5,-20,20,'test')
            word(x+1,0,'绑带  X'+str(x),BLUE)
        for x,t in [(70,'X70'),(145,'X145'),(220,'X220')]:
            leader(x,19,x+(8 if x==220 else 0),39,t)
        a.dim(MID-19,NOSE+210,MID+19,NOSE+210,'38')
        part('ESC','test')
        word(30,0,'电调',BLUE,3.25)
        word(38,0,'8–66',BLUE,3)
        word(47,0,'可拆',BLUE,3)
        part('RX','test')
        mark(254,286,-8,8,'tape')
        word(275,0,'RX',BLUE)
        word(251,0,'插口朝前',BLUE,2.97)
        mark(374,525,-2.5,2.5)
        word(430,0,'K   /   5 × 151',TEAL,3,90)
    word(514,20,'T0',GREY)
    key='RB' if under else 'RT'
    part(key)
    segment(326,-326,326,326,INK,.2,THIN)
    for s in (-1,1):
        word(334,122*s,key+'   /   X326   ·   Ø3 × 652',TEAL,3.1)
        word(324,378*s,'留白 18',PINK,3.0)
        word(346,s*65,'20 宽短带示例',TAPE,2.96)
        a.cross(*uv(326,326*s),2,TEAL)
        word(119,280*s,'飞机'+('左' if s<0 else '右')+'侧   /   '+('R' if s>0 else 'L'),INK,5)
        word(131,280*s,'从中线向'+('左' if s<0 else '右')+'量   ·   mm',GREY,3.6)
    # The blank corners of the assembly carry the directions after trimming.
    for u in (32,728):
        a.t(u,26,'DD01    /    '+('B   翼底' if under else 'T   翼顶'),5.9,INK,True)
        a.t(u,38,'机头向上    ·    '+('从机腹看' if under else '从机背看'),4.1,TEAL,True)
        a.t(u,51,'板边描准，斜纹留白',3.75,GREY)
        a.t(u,61,'绿色接触面   /   紫色带位',3.75,GREY)
        a.t(u,71,'蓝虚线试摆   /   棕点划线为盖片',3.75,GREY)
        a.t(u,81,'校核翼宽 840   ·   总长 525',3.75,GREY)
    word(12,-65,'X0 起量',BLUE,3.4)
    word(12,65,'窄端机头',BLUE,3.4)
    return a


def tile(d,src,under,index):
    # Each cell is the same scale as the master PDF, including all contact lines.
    # Only the bottom and right margins carry a 6 mm duplicate strip.
    a=Sheet(d,210,297)
    row,col=divmod(index,5)
    ident=('B' if under else 'T')+f'{index+1:02}'
    page_no=index+(17 if under else 7)
    x,y=18,16
    dw=6 if col<4 else 0
    dh=6 if not row else 0
    area=rect(x,y,CW+dw,CH+dh)
    a.page.show_pdf_page(area,src,int(under),clip=rect(col*CW,row*CH,CW+dw,CH+dh),keep_proportion=False)
    a.t(11,12.25,ident+'    '+('翼底   /   B' if under else '翼顶   /   T'),3.82,INK,True)
    a.t(53,12.25,f'第 {row+1} 行   ·   第 {col+1} 列       1:1     /     机头向上',3.13,TEAL,True)
    a.ruler(136,12.8)
    a.t(189,12.4,'50',3.0,GREY,True)
    a.t(12.25,83,ident+'   /   DD01    P1    ·    '+str(page_no)+' / 32',3.1,INK,True,.5,rot=90)
    a.t(12.25,167,'剪左、上红线    ·    绿虚线右侧、下侧留 6 搭接',3.05,GREY,True,.5,rot=90)
    a.t(12.25,248,'彩色照画    /    斜纹留白    /    标注勿描',3.05,GREY,True,.5,rot=90)
    for xx,yy,X,Y,stay in [(x,y,x,y+CH+dh,False),(x,y,x+CW+dw,y,False),
                           (x+CW,y,x+CW,y+CH+dh,dw),(x,y+CH,x+CW+dw,y+CH,dh)]:
        a.line(xx,yy,X,Y,TEAL if stay else PINK,.18,DASH if stay else THIN)
    for xx in [x,x+CW]:
        for yy in [y,y+CH]:
            a.cross(xx,yy,2.2,INK)
    # A half diamond on each side of the joint. Both triangles meet at the trim.
    for horiz,dist,sign,enabled in [(0,0,1,col>0),(0,CW,-1,dw),(1,0,1,row>0),(1,CH,-1,dh)]:
        if not enabled:
            continue
        for part in (.18,.82):
            v=part*(CW if horiz else CH)
            def xy(p,q):
                return (x+v+p,y+dist+sign*q) if horiz else (x+dist+sign*q,y+v+p)
            a.path([xy(-1.65,0),xy(0,1.65),xy(1.65,0)],INK,.12,fill=INK,closed=True)


def calibration(d):
    a=page(d,1,'先印这一页，和蛋蛋一起量准尺寸','已裁好的 PP 板放在纸样下面。先定位、试摆、遮胶，再描图。',False)
    a.rec(14,45,100,100,INK,.28)
    for i in range(0,101,5):
        r=2.3 if i%10 else 4.2
        a.line(14+i,45,14+i,45+r,INK,.18)
        a.line(14,45+i,14+r,45+i,INK,.18)
    a.t(64,57,'横、竖各 100 mm',4.7,INK,True,.5)
    a.page.insert_image(rect(32,60,64,64),filename=str(ROOT/'livery/dd01-logo-badge.jpg'))
    a.t(64,130,'量边框黑线中心到中心',3.7,TEAL,True,.5)
    a.t(64,139,'宽 ________     高 ________',3.6,INK,False,.5)
    a.note(121,45,77,'01   先校准打印机',[
        'A4 单面，实际大小 100%。','关掉适配、缩小、无边距放大。','按 PDF 自动横竖置中，勿拼版。','横竖都在 99.5–100.5 再继续。','换纸、换方向也要先量 50 刻度。'])
    a.note(121,95,77,'02   选你要用的页',[
        '02–06   看位置、用料和上色表','07–16   T 组，翼顶含后缘','17–26   B 组，翼底含后缘','27–31   舱盖、侧壁、尾鳍、翼尖','32          机徽和卡通原尺寸描样'],BLUE)
    a.t(12,159,'03    两张大图分别拼，每张五列两行',4.65,INK,True)
    for i,prefix in enumerate('TB'):
        x=12+96*i
        for n in range(10):
            u=x+(n%5)*18;v=166+(n//5)*14
            a.rec(u,v,17,13,RULE,.22,fill=(MINT if i==0 else SKY))
            a.t(u+8.5,v+5.9,prefix+f'{n+1:02}',3.65,TEAL if not i else BLUE,True,.5)
            a.t(u+8.5,v+10.8,'P'+f'{7+n+10*i:02}',2.87,GREY,False,.5)
    a.t(12,201,'上排朝机头    /    横向 174，纵向 265 为格距    /    纸张背面先写拼页号，裁完也能找回。',3.27,GREY)
    a.note(12,208,186,'04    成人裁纸，孩子找菱形，先拼横排再合上下排',[
        '沿红色点线剪左边和上边。绿虚线右侧、下侧的 6 mm 重复图留作搭接。最外圈红边可剪。',
        '新页盖在旧页搭边上，红边压齐绿线。看两对半菱形合成整颗，再对十字、图案和标线。',
        '只在纸背贴透明胶带。若最后一行或一列被打印机截断，先核对纸张尺寸和缩放，勿硬拉。',
        '量机翼实际轮廓，翼展 840，A 中线长 484，含后缘长 525。建议各误差不超过 1 mm。'],AMBER,6.9)
    a.t(12,259,'05    用低粘纸胶固定纸样，隔描图纸转印。只轻描轮廓和必要的铅笔基准，勿扎穿 PP。',3.39,TEAL,True)
    a.t(12,267,'先在边角料上试笔、试转印和揭胶。只裁纸，不重裁板。组装线与涂装分两遍描，避免混淆。',3.23,GREY)


def overview(d,src):
    a=page(d,2,'先分清两面，再决定哪里能画','缩略总图  /  不按本页量尺寸。两面都让机头朝上，板子绕头尾中线翻面。斜纹、尺寸线、十字、文字底框和拼缝都不画。')
    for i in (0,1):
        x=12+i*139
        a.key(x,41,'B' if i else 'T',BLUE if i else TEAL)
        a.t(x+15,46,'翼底朝上    /    画面左为飞机右侧' if i else '翼顶朝上    /    画面左为飞机左侧',3.84,INK,True)
        a.page.show_pdf_page(rect(x,51,134,134*H/W),src,i)
        frame(a,x,51,134,134*H/W,RULE)
    for x,c,txt in [(12,PINK,'斜纹  /  遮住留白'),(77,TEAL,'绿色块  /  贴合面'),(145,TAPE,'紫虚线  /  贴带'),(204,BLUE,'蓝虚线  /  试摆或中心线')]:
        if x==12:a.hatch(box(x,139,x+11,145),2.2)
        else:a.line(x,142,x+11,142,c,.48,None if x==77 else DASH)
        a.t(x+14,143,txt,3.47,c,True)
    a.note(12,152,132,'先做一遍铅笔定位，再贴美纹纸',[
        '把 A、T0、TL、TR、EL、ER 平放试拼，板缝不要贴死。',
        '标 X0、中线、横杆和安装边。先试摆木件、电装、线和胶带。',
        '按实际占宽扩大遮蔽。棕色点划框是后装的盖片投影。'])
    a.note(151,152,134,'蛋蛋画彩色，家长核对留白',[
        '白色保留 PP 本色。描卡通实线，绕开轮廓外的印刷小虚线。',
        '深蓝前缘虚线要画。绿框、胶带位、舵缝、过线区均不画。',
        '干透后揭带复量、复称。小磁铁、刀具与电气交给成人。'],AMBER)


def patterns(d):
    a=page(d,3,'主翼画什么，第一笔落在哪里','X 从窄端中心向后，D 从中线向本侧量。范围写作起点–终点，框尺寸按横向 × 前后。除标明侧别外，两边对称。')
    for i,(c,s) in enumerate([(DARK,'深海蓝'),(OCEAN,'天蓝'),(ORANGE,'橙红'),(SUN,'亮黄'),('FFFFFF','留白')]):
        x=12+55*i
        a.rec(x,41,11,8,RULE,.2,fill=c)
        a.t(x+14,46.6,s+'   #'+c,3.05,INK,True)
    a.table(12,54,[52,54,54,113],['翼顶 T 组','X 范围或中心','D 范围或中心','画法与颜色  /  以原尺寸页的轮廓为准'],[
        ['前缘双色带','14–310 / 18–307','47–398 / 48–391','深海蓝外框 351 × 296，内填天蓝 343 × 289。'],
        ['橙带、航迹','47–310 / 74–255','48–360 / 54–268','橙红 312 × 263。深蓝虚线宽 1.4，画 7 空 6。'],
        ['闪电和两根短线','164–271 / 233–264','51–119 / 73–103','亮黄闪电 68 × 107，深蓝描边宽 3.4。黄线宽 3。'],
        ['机徽 × 2','中心 250','中心 161','方框 76 × 76。机徽同向正读，照彩样描，白处不涂。'],
        ['前半部星星','140 / 166 / 213','90 / 53 / 48','依次天蓝 26、亮黄 16、亮黄 12。数字为星宽。'],
        ['后半部星星','297 / 300 / 356','253 / 204 / 48','依次亮黄 20、天蓝 16、亮黄 16。均描深蓝边。'],
        ['尾角两颗星','427 / 435','372 / 176','依次亮黄 24、天蓝 14。星宽按描边中心计。'],
        ['后斜带','347–442 / 361–442','290–395 / 324–399','天蓝 105 × 95，橙红 75 × 81。各段连角照描。'],
        ['左小机长 / 右纸飞机','356–433 / 357–428','61–158 / 64–156','左 97 × 77，右 92 × 71。黑线白底，保留飞行轨迹。'],
        ['左流星 / 右笑脸云','两边 374–416','256–310 / 255–309','图框各 54 × 42，黑线白底。完整小样见第 32 页。'],
        ['EL / ER 上面','两色均 485–521','283–317 / 309–334','天蓝 34 × 36，橙红 25 × 36。背面留白，不贴厚纸。'],
        ['翼底 B 组','356–390 / 398–412','两色均 61–397','深蓝 336 × 34，橙红 336 × 14。'],
        ['翼底第二条深蓝带','423–440','61–397','深蓝 336 × 17。两侧等宽，中央隔开 122。']
    ],8.32,3.08)
    a.t(12,178,'坐标按图形中心线或图框给出，描边有厚度。机徽、卡通按含白边的方框或矩形定位，不描框。屏幕、打印机和笔之间会有色差。',3.26,GREY)


def mounting(d):
    a=page(d,4,'翼顶安装表    /    绿色区域贴什么','X 从机头沿中线向后量，D 从中线向左或向右量。尺寸按机身方向 × 横向，单位 mm。胶接位置与留白宽度分别核对。')
    a.table(12,41,[51,40,47,135],['部件','X','D 或宽度','接触、固定及不能涂胶的位置'],[
        ['P0 前防火墙','0 端面','中线两侧各 25','50 × 5 与翼鼻贴合。上接 P、下接 U。安装孔按实物转印。'],
        ['PL / PR 上侧片','0–60','21–24','60 × 3 下窄面贴 A。外大面 60 × 19 靠舱壁内侧。'],
        ['SL / SR 舱壁','0–312','24–29','312 × 5 底边贴 A。用 48 内撑定净宽，外宽 58。'],
        ['W0 / W1 托板','70–145 / 145–220','各向外 19','各 75 × 38。两片贴在翼顶，先试绑带绕行。详见第 5 页。'],
        ['RT 上横杆','轴线 326','两侧各 326','Ø3 × 652 贴在翼面，不挖槽。胶带示例见第 6 页。'],
        ['左右舵机座试件','331–339 / 363–371','214.5–232.5','前脚分两块 8 × 6，中间留 6。后脚整块 8 × 18。实量耳距。'],
        ['K 中央折片','374–525','各向外 2.5','底边 151 × 5 跨 A 和 T0。中线不垫胶带。'],
        ['FL / FR 翼尖','320–525','415–420','只贴 205 × 5，跨 A 和 TL / TR。末尾 20 悬空。'],
        ['T0 / TL / TR','484 对接','0–68 / 379–420','固定后缘前端 5 厚窄面平接 A。T0 宽 136，TL、TR 各宽 41。'],
        ['固定缝补强试位','474–494','23–43 / 385–405','上下对称各贴 20 × 20 短带。依试片选用，避开 K 和翼尖。'],
        ['EL / ER 铰线','464','69–378','只贴顶面，20 宽带跨 X454–474。两端各留 1，舵面不涂胶。'],
        ['舵角和连杆','舵角 470–484','中心 223.5','舵角和背板对夹。X475 是连杆点示意，不能据此钻孔。']
    ],8.28,3.13)
    a.note(12,154,133,'先标脚位，再遮住贴合区',[
        '两面中线左右各 34，横杆 X317–335，翼尖外边各 14。',
        '舵缝前后各留 20，含 A 后段和舵面前段。缝内不上色。'])
    a.note(151,154,134,'胶只涂真实接触面',[
        'PP 对 PP、木贴 PP、杆贴 PP 先试泡沫胶。木对木、杆端贴木用环氧 AB 胶。',
        '试件合格再粘。禁画区不等于涂胶区，胶带不能塞在粘合面下面。'],AMBER)


def tray(d):
    a=page(d,5,'电池托板放哪儿    /    机舱局部 1:1','本页机头朝左。X0 对准 A 的窄端中点，蓝虚线对准板上中线。两片托板都在翼顶，向左右各伸 19。')
    base,cy=28,83
    for x in (0,70,145,220):
        a.line(base+x,49,base+x,114,GREY,.18,THIN)
        a.t(base+x,45,'X'+str(x),3.55,INK,True,.5)
    for x,X,label in [(0,70,'至托板 70'),(70,145,'75'),(145,220,'75')]:
        a.dim(base+x,52,base+X,52,label)
    for top,part in [(cy-29,'SR'),(cy+24,'SL')]:
        frame(a,base,top,228,5,TEAL,MINT)
        a.t(161,top+3.53,part+'    /    净距 48，外宽 58',3.08,TEAL,True,.5)
    for v in [-24,21]:
        frame(a,base,cy+v,60,3,TEAL,'CEE7DD')
    a.line(base,cy-40,base,cy+40,INK,.42)
    a.t(21,cy,'机头 X0   /   宽 80',3.42,INK,True,.5,rot=90)
    frame(a,base+8,cy-13,58,26,BLUE,SKY,DASH)
    a.t(base+37,cy-6,'电调   58 × 26',3.32,BLUE,True,.5)
    a.t(base+37,cy+8,'X8–66   可拆',3.13,BLUE,True,.5)
    for x,k in [(70,'W0'),(145,'W1')]:
        frame(a,base+x,cy-19,75,38,TEAL,MINT)
        center=base+x+(23 if k=='W0' else 52)
        a.t(center,cy-9,k+('   前托板' if k=='W0' else '   后托板'),4.13,TEAL,True,.5)
        a.t(center,cy+11,'75 × 38 × 3',3.62,INK,True,.5)
    a.line(base,cy,base+225,cy,BLUE,.2,[6,1.4,1,1.4])
    a.t(268,cy+1,'Y0',3.31,BLUE,True,.5)
    for x in (120,166):
        frame(a,base+x-5,cy-20,10,40,BLUE,SKY,DASH)
        a.t(base+x+1,cy,'绑带  X'+str(x),3.3,BLUE,True,.5,rot=90)
    a.dim(261,64,261,102,'38')
    a.dim(280,54,280,112,'58')
    a.t(15,131,'翼顶看    /    机身左侧 SL 在下',3.1,GREY,True)
    a.dim(base+70,120,base+220,120,'两片总长 150    ·    木片接缝 X145')
    a.line(base+66,96,base+66,122,GREY,.18,THIN)
    a.line(base+68,104,base+58,118,AMBER,.24)
    a.t(base+57,121,'仅留 4',3.35,AMBER,True,1)
    a.note(12,137,132,'01    先把两道带试出来',[
        '托板边与舱壁内侧每边留 5。绑带宽 10 为示意，先绕假块和托板试闭合。',
        '假块按实物制作。参考 106 × 35 × 27，同批实称 165.8 g。',
        '从中心 X137 试摆，范围 X84–190。再试 X125、159，复查插头、线和盖。',
        '若绑带垫起托板、无法抽换或压线，停止粘接，先解决锚固。'],AMBER)
    a.note(151,137,134,'02    假块能抽换后，再固定木片',[
        '木厚按 3 估算。两片 38 × 3 端面薄涂环氧 AB 胶，压平固化。',
        '试验通过后，托板底部实际贴翼处用泡沫胶。避开绑带路径和活动处。',
        '防滑垫在托板上，电池靠两道可拆带固定。不要粘电芯或用胶带代替绑带。',
        '本图只到机舱前段。接收机和线路在 T03、T08，翻到第 6 页查看。'])


def underside(d):
    a=page(d,6,'翼底的接头与翼顶的电装','翼底 B 组画面左是飞机右。D 永远从中线向该侧量。腹脊与补片整件留白。贴好承座和杆，再盖 V、Q。悬空处不灌胶。')
    a.table(12,41,[57,45,44,127],['翼底构件','X','D','接触关系  /  尺寸按机身方向 × 横向'],[
        ['B0 腹脊','0–314','两侧各 2.5','314 × 5 上窄边贴翼底中线，短斜边朝前。'],
        ['GL / GR 两侧补片','10–195','2.5–7.5','各 185 × 5 顶边贴翼底，侧面同时贴 B0。'],
        ['UL / UR 前承座','0–45','9–25','45 × 16 平贴翼底，前端齐 X0。后端抵斜杆。'],
        ['JL / JR 后垫块','313–324.5','292–322','11.5 × 30 平贴翼底。后边靠下横杆前缘。'],
        ['RB 下横杆','轴线 326','两侧各 326','Ø3 × 652。上、下横杆都只沿接触线贴翼面。'],
        ['YL / YR 斜杆','45 到 313','20 到 304','Ø3，轴长约 390.49，按 U、J 实物平修端面。轴两侧各留 9，按实贴范围加宽。'],
        ['VL / VR 前盖片','0–60','10–37','60 × 27 盖 U 和斜杆前段。胶只上在木与木、木与杆的接触处。'],
        ['QL / QR 后盖片','305–331','292–322','26 × 30 同时盖 J、斜杆末段与 RB。三处试贴实，木盖下不垫带。']
    ],8.15,3.05)
    a.note(12,119,132,'翼顶    /    木座 1:1 试摆图，机头朝左',[
        '两侧同形。机壳中心 X351、D223.5。先量耳孔距和耳下高。'],BLUE)
    x,y=19,146
    for v in (0,12):
        frame(a,x,y+v,8,6,TEAL,MINT)
    frame(a,x+32,y,8,18,TEAL,MINT)
    frame(a,x+8.5,y+3,23,12,BLUE,None,DASH)
    a.cross(x+20,y+9,2.4,BLUE)
    a.t(x+20,y+23,'前 331–339      后 363–371',2.95,INK,True,.5)
    for i,s in enumerate(['前脚各 8 × 6，中间空 6 过线。','后座 8 × 18，两座内距 24。','机壳不粘，木座固化后锁耳。','插头若穿不过，先改试件。']):
        a.t(67,147+6.8*i,s,3.11,INK)
    a.t(12,176,'B1 托底贴 B0，D0、D1 贴 B1。三件都不直接贴主翼。',3.12,TEAL,True)
    a.t(12,183,'C 斜后盖整块留白，贴两侧舱壁的后斜边。',3.12,TEAL,True)
    a.note(151,119,134,'翼顶    /    线和接收机也要留位置',[
        '电调用可拆束带。RX 壳体 X246–294、左右各 13.5，插口朝前。',
        '薄魔术贴试位 X254–286、左右各 8，另加可拆保险带。',
        '舵机线从侧壁 X280 出来。固定点用 (X, D) 标记，两侧相同。',
        '依次 (288, 52)、(300, 105)、(313, 157)，跨杆处 (326, 200)。',
        '第 4 处 (334, 212) 可能压住前脚，先挪开试摆，切勿照点穿孔。',
        '横杆短带可试 D57–77、X314–338。先验证粘性，不能压线。',
        '电装断电拆桨试摆。间隙不够、挤线或顶盖时停下，不强粘。'],AMBER,6.71)


def hatch_cover(d):
    # One uninterrupted full-length template. The title and instructions run beside it.
    a=Sheet(d,210,297)
    x,y=15,11
    a.pic('lid',x,y)
    a.hatch(box(x,y,x+10,y+275))
    frame(a,x,y,58,275,INK)
    for i in (14,25,36,47,247,258):
        frame(a,x+13,y+i,32,4,INK,'EEF2F4')
        a.t(x+29,y+i+3,'空',2.68,GREY,True,.5)
    for i in (60,230):
        frame(a,x+.35,y+i-5.5,10.95,11,TEAL,None,None)
        frame(a,x+2.5,y+i-13,7.5,26,TAPE,None,DASH)
        a.line(x-3,y+i,x+11.3,y+i,BLUE,.19,THIN)
        a.line(x+58,y+i,x+64,y+i,BLUE,.22)
        a.t(x+66,y+i+1.3,'X'+str(i),3.3,BLUE,True)
    a.t(83,16,'DD01    /    P1     ·     27 / 32',3.45,TEAL,True)
    a.t(83,28,'H    侧翻舱盖    /    1:1',5.84,INK,True)
    a.t(83,38,'上面朝你，机头朝上。整块 58 × 275。',3.75,INK,True)
    a.t(83,46,'先把蓝线这一侧对到飞机左舷。',3.52,GREY)
    a.t(83,55,'X 自前边向后，U 自左边向右。单位 mm。',3.52,GREY)
    a.table(92,77,[34,32,39],['图案','X','U 或尺寸'],[
        ['蓝线 / 橙线','60–237','12–15 / 52–55'],
        ['机徽','62–94','17–49，宽 32'],
        ['DD-01 深蓝','约 100–168','约 21.6–40'],
        ['蛋蛋小机长','约 179–234','深蓝，约 39–50'],
        ['前通风槽起点','14、25、36、47','居中 32 × 4'],
        ['后通风槽起点','247、258','居中 32 × 4']
    ],9,3.02)
    a.note(83,148,114,'左侧两处合页要先试摆',[
        '左边全长至少留白 10。绿框为上叶接触范围，',
        '两站 X60、230，各向前后 5.5，U0.35–11.3。',
        '紫框为短带试位，各向前后 13，U2.5–10。',
        '蓝线从 U12 起，离叶片仅约 0.7。实物或贴带',
        '更宽时，蓝线要让开。切勿在轴节、孔中涂胶。'],PINK)
    a.note(83,199,114,'盖底整面留白，磁铁在背面',[
        '磁铁中心 X60、230，距飞机右盖边各 12。',
        '标记转到背面，圆片按实测直径试摆，先验极性。',
        '磁铁、胶和包带总厚分别量，前后托台独立定高。'],BLUE)
    a.t(83,257,'六道槽内不画、不盖胶带。不要把绿框剪掉。',3.41,INK,True)
    a.line(83,266,197,266,RULE)
    a.t(83,278,'单面 100%    /    50 mm',3.2,TEAL,True)
    a.ruler(147,278)
    a.dim(12,11,12,286,'275')


def walls(d):
    a=page(d,28,'SL、SR    /    两块舱壁外侧 1:1','两条直段各 275 × 43。机头指向不同，先对齐直角前端，再接第 29 页的 37 mm 斜尾。粉斜纹留白，胶带只在指定位置试摆。')
    for k,y in [('L',48),('R',111)]:
        left=k=='L'
        x=11
        a.t(x,y-3.9,'SL    左壁    /    机头在左' if left else 'SR    右壁    /    接斜尾',3.65,TEAL,True)
        a.t(286,y-3.9,'接斜尾   X275' if left else '机头在右    X0',3.51,INK,True,1)
        a.pic('wall'+k,x,y)
        a.hatch(box(x,y+35,x+275,y+43))
        a.hatch(box(x,y,x+275,y+9))
        a.path([(x+(275 if left else 0),y),(x+(0 if left else 275),y),(x+(0 if left else 275),y+43),
                (x+(275 if left else 0),y+43)],INK,.28)
        xx=x+(275 if left else 0)
        a.line(xx,y,xx,y+43,PINK,.25,THIN)
        if left:
            for n in (60,230):
                frame(a,x+n-5.5,y,11,6.3,TEAL,None)
                frame(a,x+n-13,y+1,26,4.8,TAPE,None,DASH)
                a.t(x+n,y-3.2,'X'+str(n),3.1,TEAL,True,.5)
        a.t(150,y+40.25,'底边 8 留白    /    只在 5 厚的底端贴翼',3.15,PINK,True,.5)
    a.t(12,163,'外侧图案    /    X 从各自的机头向后量，竖向从顶边往下量。两壁内侧全部留白。',3.75,INK,True)
    a.t(12,171,'鲨鱼嘴两边均朝前，约 X4–70、下 10–34，深蓝轮廓，橙红口腔，白牙。小鲨鱼框 35 × 24，左 X212–247，右 X214–249，下 10–34。',3.15,INK,limit=272)
    a.t(12,179,'深蓝字约下 15–28。DD-01 左 X82–130、右 X115–163。蛋蛋号左 X139–169、右 X76–106。顶边 9 留白，左合页绿框在 X60、230。',3.15,GREY,limit=272)


def crest(d):
    a=page(d,29,'舱壁斜尾与中央折片 K    /    1:1','斜尾接第 28 页，K 的两面各描一次。按标注认机头，纸样只用来对位。K 底边贴翼，另一面照镜像画。')
    for left,y in [(True,48),(False,121)]:
        x=13
        def p(u,v):
            return (x+u if left else x+43-u,y+v)
        pts=[p(0,0),p(6,0),p(43,43),p(0,43)]
        a.path(pts,INK,.29)
        a.hatch(Polygon(pts))
        a.line(*p(6,0),*p(6,43),TEAL,.26,DASH)
        a.cross(*p(11,28.5),2.2,BLUE)
        a.dot(*p(11,28.5),1.65,BLUE,.21)
        a.t(x,y-4,'SL 斜尾' if left else 'SR 斜尾',3.57,TEAL,True)
        a.t(64,y+6,'左壁接右端' if left else '右壁接左端',3.74,INK,True)
        a.t(64,y+15,'绿线对 X275',3.33,GREY)
        a.t(64,y+23,'留 6 压在纸下',3.33,GREY)
        a.t(64,y+31,'尾长 37',3.33,GREY)
        a.t(64,y+39,'全长 312',3.33,GREY)
        X=119
        a.t(X,y-4,'K    /    面向飞机左侧，机头在左' if left else 'K    /    面向飞机右侧，机头在右',3.6,TEAL,True)
        def k(u,v):
            return X+(u if left else 151-u),y+v
        shape=[k(0,50),k(114,0),k(151,50)]
        a.pic('crestL' if left else 'crestR',X,y,mirror=not left)
        a.hatch(Polygon(shape).intersection(box(X,y+42,X+151,y+50)))
        a.path(shape,INK,.3,closed=True)
        a.t(X+75.5,y+47.4,'底边 151    /    留白 8',3.1,PINK,True,.5)
        a.line(*k(114,-2),*k(114,0),GREY,.19)
    a.t(12,105,'蓝十字仅示意出线点。',3.2,BLUE,True)
    a.t(119,106,'火箭黑线白底。以 K 前端向后 86–118，距顶点水平线向下 16–38，框 32 × 22。',3.13,GREY,limit=162)
    a.t(12,177,'出线点 X280，即距斜尾尖向前 32、距底边向上 14.5。按实际插头、软护套在余料试穿，再定孔形。图上的圆不能当钻孔模板。',3.21,BLUE,True,limit=271)
    a.t(119,184,'K 高 50，顶点距前端 114。贴翼位置 X374–525，底面 151 × 5。',3.16,GREY)


def fins(d,rev):
    a=page(d,30+int(rev),'翼尖立板    /    '+('FL 内面和 FR 外面' if rev else 'FL 外面和 FR 内面')+'    1:1',
           '机头在右，长斜边在右。图按实物翻面，星星、斜带都跟着反转。' if rev else '机头在左，长斜边在左。同一纸样用两次。描好一面，揭下晾干，再翻到背面。')
    x,y=36,47
    def p(u,v):
        return x+(225-u if rev else u),y+v
    shape=[p(0,94),p(69,0),p(200,0),p(225,29),p(225,94)]
    # The two corresponding laminate faces have the very same GLB image.
    k,k2=('tipLin','tipRout') if rev else ('tipLout','tipRin')
    assert LIVERY[k]['image']==LIVERY[k2]['image']
    FACES.add(k2)
    a.pic(k,x,y,mirror=rev)
    a.hatch(Polygon(shape).intersection(box(x,y+86,x+225,y+94)))
    a.path(shape,INK,.32,closed=True)
    a.line(*p(205,86),*p(205,98),PINK,.28,DASH)
    a.t(*p(104,91.5),'留白 8    /    直立贴翼 205',3.3,PINK,True,.5)
    a.t(*p(215,91.5),'悬空',3.1,PINK,True,.5)
    a.dim(29,y,29,y+94,'94')
    a.dim(x,y+101,x+225,y+101,'225')
    a.t(x if not rev else x+225,44,'前端   X320',3.55,TEAL,True,1 if rev else 0)
    a.t(12,158,'U 从长斜边的底端向后，V 从顶边向下。两面用同一量法，图中坐标均从板件自身起量。',3.48,INK,True)
    a.t(12,166,'天蓝条纹两段 U23–99、113–188，橙红条纹两段 U51–119、136–202。前三段 V4–77，尾部橙带 V8–77。按轮廓连角。',3.23,GREY)
    a.t(12,174,'大黄星中心 (120, 40)，宽 60。小蓝星中心 (193, 59)，宽 24。深蓝描边。星宽按描边中心量，星尖朝上。',3.23,GREY)
    a.t(12,182,'从 X320 贴到 X525，外面齐翼尖边。X525–545 的 20 悬空，不涂胶。底端先贴在 A 和固定后缘上，不跨到舵面。',3.15,TEAL,True)


def cards(d):
    a=page(d,32,'不用拼页的图案    /    全部 1:1','卡通照印刷实线描。机徽需印两枚可再印本页，或用同一张描两次。四角小标仅帮助对位，图框和印刷裁剪虚线不要画。')
    raw=fitz.open()
    for name in ['top','lid','wallL','crestL']:
        s=LIVERY[name]
        p=Sheet(raw,s['width'],s['height'])
        p.pic(name,0,0)
    def stamp(i,x,y,w,h,u,v,caption):
        a.page.show_pdf_page(rect(u,v,w,h),raw,i,clip=rect(x,y,w,h),keep_proportion=False)
        for dx,dy in [(0,0),(0,h),(w,h),(w,0)]:
            a.cross(u+dx,v+dy,.8,GREY)
        a.t(u+w/2,v+h+5.4,caption,3.23,TEAL,True,.5,limit=w+4)
    stamp(0,221,212,76,76,12,43,'主翼机徽    76 × 76')
    stamp(0,262,356,97,77,92,43,'左翼小机长    97 × 77')
    stamp(0,484,357,92,71,193,43,'右翼纸飞机    92 × 71')
    stamp(1,17,62,32,32,12,139,'机徽 32 × 32')
    stamp(0,110,374,54,42,54,135,'左流星 54 × 42')
    stamp(0,675,374,54,42,119,135,'右笑脸云 54 × 42')
    stamp(2,212,10,35,24,188,142,'鲨鱼 35 × 24')
    stamp(3,86,16,32,22,242,143,'火箭 32 × 22')
    raw.close()


def save(d,name,title,toc):
    d.set_metadata({'title':title,'author':'DD01 / 纸燕 840'})
    d.xref_set_key(d.pdf_catalog(),'ViewerPreferences','<</PrintScaling /None /Duplex /Simplex>>')
    d.set_toc(toc)
    d.save(OUT/(BASE+name+'.pdf'),garbage=4,deflate=True)
    d.close()


def build():
    f.font=font
    src=fitz.open()
    for under in (False,True):
        wing(src,under)
    d=fitz.open()
    calibration(d)
    overview(d,src)
    patterns(d)
    mounting(d)
    tray(d)
    underside(d)
    for under in (False,True):
        for i in range(10):
            tile(d,src,under,i)
    hatch_cover(d)
    walls(d)
    crest(d)
    fins(d,False)
    fins(d,True)
    cards(d)
    assert len(d)==32 and set(LIVERY)==FACES
    save(d,'A4','DD01 纸燕 840 · P1 涂装与粘接定位 · A4 实际大小',
         [[1,s,i] for i,s in [(1,'先量校准框'),(2,'翼顶、翼底总图'),(3,'图案与颜色'),(4,'翼顶安装表'),
          (5,'电池托板 1:1'),(6,'翼底与舵机座'),(7,'T01–10 翼顶'),(17,'B01–10 翼底'),
          (27,'H 侧翻盖'),(28,'SL / SR 舱壁'),(29,'斜尾与 K'),(30,'翼尖正反面'),(32,'机徽和卡通单页')]])
    save(src,'map','DD01 纸燕 840 · P1 整幅对照 · 870 × 530 mm',[[1,'翼顶 T',1],[1,'翼底 B',2]])


if __name__=='__main__':
    build()
