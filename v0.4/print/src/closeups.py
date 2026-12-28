"""Build both R7 installation sheets from the CAD datums. Raster copies are PDF renders.

The nine unlabelled CAD views in closeup-views are the original image objects
from 3441173, extracted in page order with pdfimages -png. No old page text
or dimension graphics are reused. Lengths (including text sizes) are mm.
"""
from functools import lru_cache
from pathlib import Path
import io
import math
import subprocess
import tempfile

import fitz
from fontTools import subset
from fontTools.ttLib import TTFont
from reportlab.graphics.barcode import qrencoder
import make
import paint
from paint import Sheet, rect, MM, BOUNDS, INK, GREY, RULE, TEAL, MINT, BLUE, THIN, AMBER, CREAM

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / 'closeups'
PDF = 'DD01-v04-碳杆与防火墙安装特写.pdf'
IMAGES = ['carbon-spars-closeup', 'firewall-install-closeup']
SITE = 'https://nju-felix.github.io/father-son-rc/'
WHITE, LIGHT, WOOD = 'FFFFFF', 'F0F5F7', 'FAE0B3'
FOAM, EPOXY, TAPE, CARBON = 'EE651F', '7941B4', '00897F', '294357'
rows = {r['id']: r for r in paint.R6['positions']['items']}


def verify_geometry():
    assert paint.R6['positions']['edition'] == 'R7'
    assert BOUNDS['P0'] == [[-3, 0], [-25, 25], [-6, 44]]
    assert rows['P0']['point'] == [0, 0, 22] and BOUNDS['ESC'][0] == [8, 66]
    assert BOUNDS['A'][2] == [-2.5, 2.5]
    for k, z in [('RT', 4), ('RB', -4)]:
        assert BOUNDS[k] == [[324.5, 327.5], [-326, 326], [z-1.5, z+1.5]]
    for side, sign in [('L', -1), ('R', 1)]:
        for name, x, d, z in [('P', [0,60], [21,24], [2.5,21.5]),
                               ('U', [0,45], [9,25], [-5.5,-2.5]),
                               ('V', [0,60], [10,37], [-8.5,-5.5]),
                               ('J', [313,324.5], [292,322], [-5.5,-2.5]),
                               ('Q', [305,331], [292,322], [-8.5,-5.5])]:
            assert BOUNDS[name+side] == [x, sorted(sign*y for y in d), z]
        a, b = rows['Y'+side]['lines'][0]
        assert [a, b] == [[45, sign*20, -4], [313, sign*304, -4]]
        assert round(math.dist(a,b), 2) == 390.49
        assert BOUNDS['U'+side][2][0] - BOUNDS['P0'][2][0] == 0.5


@lru_cache(None)
def font(bold):
    chars = Path(__file__).read_text() + '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    face = TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-' +
                  ('Bold' if bold else 'Regular') + '.ttc', fontNumber=2)
    ss = subset.Subsetter(options=subset.Options(retain_gids=True))
    ss.populate(text=chars)
    ss.subset(face)
    out = io.BytesIO()
    face.save(out)
    return fitz.Font(fontbuffer=out.getvalue())


class Plate(Sheet):
    def link(self, x, y, w, h, suffix):
        self.page.insert_link({'kind':fitz.LINK_URI, 'from':rect(x,y,w,h), 'uri':SITE+suffix})

    def qr(self, suffix):
        code = qrencoder.QRCode(4, qrencoder.QRErrorCorrectLevel.M)
        code.addData(SITE+suffix)
        code.make()
        n = code.getModuleCount()
        k = 21/(n+8)
        shape = self.page.new_shape()
        for i in range(n):
            for j in range(n):
                if code.isDark(i,j):
                    shape.draw_rect(rect(179+(j+4)*k, 8+(i+4)*k, k, k))
        shape.finish(color=None, fill=(0.03,0.14,0.2))
        shape.commit()
        self.link(150,8,50,21,suffix)

    def __init__(self, doc, title, sub, jump, target, footer):
        super().__init__(doc, 210, 297)
        n = len(doc)
        self.rec(10,9,2,19,None,fill=TEAL)
        self.t(15,12.3,f'DD01    /    纸燕 840      ·      v0.4 R7      /      安装特写       {n:02}   /   02',3.34,TEAL,True)
        self.t(15,20.9,title,6.35,INK,True,limit=130)
        self.t(15,27.6,sub,3.14,GREY,False,limit=133)
        self.t(178,17,'扫码或点击',3.1,GREY,False,1)
        self.t(178,22.5,jump,3.44,TEAL,True,1)
        self.qr(target)
        self.rec(10,32,190,9,None,fill=LIGHT)
        for x,c,t in [(13,FOAM,'泡沫胶   /   贴 PP'),(56,EPOXY,'环氧 AB 胶   /   木接木或碳杆'),
                      (119,TAPE,'20 宽纤维胶带')]:
            self.rec(x,35,3,3,None,fill=c)
            self.t(x+5,37.8,t,3.03,INK,True)
        self.t(197,37.8,'设计值   ·   mm',3.04,INK,True,1)
        self.line(10,277,200,277,RULE)
        self.t(10,282.4,'主翼窄端中点 X0 向后   /   D 距中线   /   翼板中面 Z0 向上',2.95,GREY)
        self.t(10,287.4,'A4 单面   ·   实际大小 100%   ·   仅量标注 1:1 的局部',2.93,GREY)
        self.t(198,282.4,footer+'  ↗',3.15,TEAL,True,1)
        self.link(113,278,87,6,'DD01-v04-rods.pdf' if n==1 else 'DD01-v04-fit.pdf#page=2')
        self.t(144,288,'复量 50',2.9,GREY,True,1)
        self.ruler(148,287.5)

    def panel(self, x, y, w, h, num, title, view, lines, route):
        self.rec(x,y,w,h,RULE,.2)
        self.rec(x,y,w,8.6,None,fill='E5F2F0')
        self.t(x+2.5,y+5.85,f'{num:02}   '+title,3.54,INK,True,limit=w-11)
        self.t(x+w-2,y+5.85,'↗',3.6,TEAL,True,1)
        self.link(x,y,w,8.6,route)
        end = y+h-3.35
        baseline = end-5.12*(len(lines)-1)
        area = rect(x+.4,y+9,w-.8,baseline-y-14)
        self.page.draw_rect(area,color=None,fill=make.rgb('F6F9FA'))
        self.page.insert_image(area, filename=str(HERE/'closeup-views'/f'view-{view:03}.png'))
        for j,t in enumerate(lines):
            self.t(x+2.45,baseline+j*5.12,t,3.20,TEAL if j==0 else INK,j==0,limit=w-4.9)

    def band(self, title, detail):
        self.rec(10,179,190,9,None,fill=INK)
        self.t(13,185.1,title,3.64,WHITE,True)
        self.t(197,185.1,detail,3.12,'C4F3ED',True,1)
        self.rec(10,188,190,64,RULE,.2)
        self.rec(10,255,190,18,None,fill=CREAM)
        self.rec(10,255,1.1,18,None,fill=AMBER)

    def check(self, first, second, link):
        self.t(14,262,first,3.68,AMBER,True,limit=181)
        self.t(14,269.2,second,3.27,INK,False,limit=181)
        self.link(10,255,190,18,link)

    def block(self,x,y,w,h,fill,text='',color=INK,fs=3.27):
        self.rec(x,y,w,h,INK,.23,fill=fill)
        if text:
            self.t(x+w/2,y+h/2+fs*.36,text,fs,color,True,.5,w-1.5)


def carbon(doc):
    a=Plate(doc,'碳杆怎样接到前后木座','Ø3 实心杆   /   2 根整长横杆，2 根翼底斜杆   /   左右镜像，先试摆再上胶',
            '后盖片 3D','#bond-QL','打开 1:1 碳杆量规与修端图')
    a.panel(10,44,93,62,1,'翼底定位   /   机头朝下',0,[
        '17、18   左右斜杆 YL、YR    ·    先取 401 毛坯',
        '前端中心 X45、D20，后端中心 X313、D304。',
        '两端中心距 390.49，按 U 和 J 的木端面修斜口。'],'#place-bottom')
    a.panel(107,44,93,62,2,'上下横杆   /   先下后上',1,[
        '23、24   上 RT、下 RB    ·    各 652，整根不断',
        '两面轴线均在 X326，左右各伸 326。薄涂泡沫胶。',
        '固化后按试片跨带，避开木盖和 D200 舵机线。'],'#bond-RT-tape')
    a.panel(10,110,61,65,3,'斜杆端面抵木',2,[
        '17、18   端面与杆轴约 43.34°',
        '前抵 U，后抵 J。两切面平行。',
        '移开机翼，在工作台修端。',
        '杆贴翼用泡沫胶，抵木用 AB。'],'#bond-YLAft')
    a.panel(74.5,110,61,65,4,'后盖片跨三处',3,[
        '19、20   垫块 J   11.5 × 30 × 3',
        '21、22   后盖 Q   26 × 30 × 3',
        '两件均在 D292–322。盖下用 AB',
        '同时贴住斜杆末段、J 和下横杆。'],'#bond-QL')
    a.panel(139,110,61,65,5,'前盖片跨两处',4,[
        '13、14   承座 U   45 × 16 × 3',
        '15、16   前盖 V   60 × 27 × 3',
        '前端齐 X0。U 在 D9–25，V 在',
        'D10–37。用 AB 跨贴 U 和斜杆。'],'#bond-VL')
    a.band('06   后接头侧向投影    /    机头向左','放大 3 倍    ·    斜杆按侧面投影绘制')
    # True X and Z coordinates projected at 3:1. The angled rod reaches J
    # but never RB. No tape, glue layer or part is added below the PP sheet.
    x=lambda u: 15+3*(u-300)
    z=lambda v: 216-3*v
    a.block(x(300),z(2.5),108,15,'E4F5F0','25   主翼 A    /    PP 厚 5')
    a.block(x(300),z(-2.5),39,9,CARBON,'斜杆 Y',WHITE)
    a.block(x(313),z(-2.5),34.5,9,WOOD,'垫块 J')
    a.block(x(305),z(-5.5),78,9,WOOD,'后盖 Q    /    X305–331')
    for value,label in [(4,'RT'),(-4,'RB')]:
        a.dot(x(326),z(value),4.5,CARBON,.2,True)
        a.t(x(326),z(value)+1,label,2.87,WHITE,True,.5)
    a.line(x(305),z(-5.5),x(324.5),z(-5.5),EPOXY,.63)
    a.line(x(325.4),z(-5.5),x(326.6),z(-5.5),EPOXY,.63)
    a.line(x(313),z(-2.5),x(313),z(-5.5),EPOXY,.6)
    a.line(x(300),z(-2.5),x(324.5),z(-2.5),FOAM,.53)
    for h in [2.5,-2.5]:
        a.line(x(325.45),z(h),x(326.55),z(h),FOAM,.53)
    a.path([(x(321),208.2),(x(323),208.2),(x(325),199.5),(x(327),199.5),
            (x(329),208.2),(x(331),208.2)],TAPE,.53)
    for u,txt in [(313,'X313'),(324.5,'X324.5')]:
        a.line(x(u),241.5,x(u),245,GREY,.18,THIN)
        a.t(x(u),249,txt,3.04,GREY,True,.5)
    a.t(15,197,'机头方向  ←',3.08,GREY,True)
    a.t(15,204,'下横杆前缘抵 J 后端',3.21,TEAL,True)
    a.line(132,194,132,246,RULE)
    for i,(title,text) in enumerate([
        ('定位   /   J 在 X313–324.5','J 后沿紧靠 RB，斜杆不直抵 RB。'),
        ('试盖   /   三处接触高度一致','J 底面与两杆最低点均为 Z−5.5。'),
        ('贴合   /   Q 底面 Z−8.5','仅涂接触处，木盖下不垫胶带。')]):
        a.t(137,199+17*i,title,3.57,TEAL,True,limit=60)
        a.t(137,205+17*i,text,3.14,INK,limit=60)
    a.check('下料前核对    /    401 是斜杆毛坯，390.49 是两斜口中心距，最长轴向约 393.67。',
            '2.4–2.5 逐根修配。5.3–5.5 先装 RB、U、J，再贴斜杆和木盖，固化后翻面装 RT。木盖悬空就停。  ↗',
            '#build-5-4')


def firewall(doc):
    a=Plate(doc,'前防火墙与机头木座','05   P0 防火墙   /   50 × 50 × 3    ·    先量实物、试装和开孔，再分面粘合',
            '四木端面 3D','#bond-P0wood','打开 R7 前座尺寸图与电调定位')
    a.panel(10,44,93,62,1,'七件木座   /   断电拆桨试摆',5,[
        '05   P0 配左右上侧片 P、下承座 U、下盖片 V',
        'P 竖在翼顶，U 贴翼底，V 跨接 U 和斜杆。',
        '先让四个木端面和翼鼻齐 X0，再试靠 P0 背面。'],'#place-nose')
    a.panel(107,44,93,62,2,'四个木端面   /   环氧 AB 胶',6,[
        '11、12   PL、PR    60 × 19 × 3   /   D21–24',
        '13、14   UL、UR    45 × 16 × 3   /   D9–25',
        '上方两块各贴 3 × 19，下方两块各贴 16 × 3。'],'#bond-P0wood')
    a.panel(10,110,93,65,3,'翼鼻贴防火墙   /   泡沫胶',7,[
        '25   主翼 A 鼻端宽 80，中间 50 × 5 贴 P0。',
        'P0 下沿比 U 底面低 0.5 mm。P0 背面齐 X0。',
        '从翼底向下量 3.5 到墙底。翼鼻左右各露 15。',
        '先干摆再分面薄涂，两种胶分开，夹具扶正。'],'#bond-P0')
    a.panel(107,110,93,65,4,'电机架与电调   /   先核净空',8,[
        '01 电机、06 安装架用紧固件锁紧，电机不粘。',
        '49 电调试摆 X8–66。P0 背面到电调前端为 8。',
        '螺母等若突出 5–7，余 1–3。三相线沿右壁走。',
        '试线弯，螺钉避开绕组。电调可拆，留出散热面。'],'#bond-motor')
    a.band('05   P0 背面与下沿剖面','左图 1:1     /     右图 4:1     ·     孔位按实物转印')
    # Back of the firewall viewed from the tail. The printed face is exactly 50 mm.
    x0,y0=28,197
    a.t(15,194,'背面   /   从机尾向前看',3.23,TEAL,True)
    a.block(x0,y0,50,50,WOOD)
    for sign in [-1,1]:
        for k in ['P','U']:
            (_, (lo, hi), (bottom,top))=BOUNDS[k+('L' if sign<0 else 'R')]
            a.rec(x0+25+lo,y0+44-top,hi-lo,top-bottom,None,fill=EPOXY)
    a.rec(x0,y0+41.5,50,5,None,fill=FOAM)
    a.t(x0+25,y0+45.08,'A   主翼端面   50 × 5',2.95,WHITE,True,.5)
    a.line(53,197,53,237,BLUE,.19,THIN)
    a.line(28,219,78,219,BLUE,.19,THIN)
    a.cross(53,219,3,BLUE)
    a.dot(53,219,1.2,BLUE,.25)
    a.t(53,211,'轴心距顶 22',3.2,INK,True,.5)
    a.t(53,228,'距左右边各 25',3.07,INK,True,.5)
    a.t(53,234,'轴心 Z22',3.05,BLUE,True,.5)
    a.dim(23,197,23,219,'22')
    a.dim(83,197,83,247,'50')
    a.t(19,231,'PL',3,EPOXY,True,.5)
    a.t(88,231,'PR',3,EPOXY,True,.5)
    a.t(19,246,'UL',3,EPOXY,True,.5)
    a.t(88,246,'UR',3,EPOXY,True,.5)
    a.line(92,192,92,248,RULE)
    a.t(98,194,'下沿剖面   /   D17，机头向左',3.23,TEAL,True)
    # X0 on the rear face of P0, Z0 through the PP mid-plane. At D17 the
    # top side pieces are outside the section and V sits directly below U.
    x=lambda v:113+4*v
    z=lambda v:207-4*v
    a.block(x(-3),z(2.5),12,34,WOOD,'P0')
    a.block(x(0),z(2.5),34,20,'DFF2EC','A   厚 5')
    a.block(x(0),z(-2.5),34,12,WOOD,'U   厚 3')
    a.block(x(0),z(-5.5),34,12,'F6D29C','V   厚 3')
    a.line(113,197,113,217,FOAM,.65)
    a.line(113,217,113,229,EPOXY,.65)
    a.line(113,217,147,217,FOAM,.5)
    a.line(113,229,147,229,EPOXY,.5)
    a.line(113,207,120,207,GREY,.19,THIN)
    a.line(147,217,151,217,GREY,.22)
    a.t(153,218.1,'翼底   Z−2.5',3.13,INK,True)
    a.path([(145,229),(150,229),(155,225)],TEAL,.32)
    a.t(157,226,'U 底   Z−5.5',3.22,TEAL,True)
    a.path([(107,231),(107,243),(115,246)],AMBER,.34)
    a.dot(107,231,.68,AMBER,.2,True)
    a.t(117,247.2,'P0 底   Z−6',3.22,AMBER,True)
    a.rec(151,197,46,14,None,fill=CREAM)
    a.t(174,202.2,'P0 下沿比 U 底面',3.05,AMBER,True,.5)
    a.t(174,208.8,'低 0.5 mm',4.7,AMBER,True,.5)
    a.t(153,235,'P0 背面贴 U 前端（X0）。',3.12,INK,True)
    a.t(153,241,'从 U 底面向下量，',3.1,INK)
    a.t(153,247,'勿以 V 底面作基准。',3.1,INK)
    a.check('装机前核对    /    轴心在 Y0、Z22。先量支架孔距、孔边余量和护圈外径，不照图钻孔。',
            '4.1、4.5 拆桨断电，单独夹稳木板再钻孔。7.1、7.2 对位粘接。9.1 检查螺母和三相线无干涉。  ↗',
            '#build-4-5')


def build():
    verify_geometry()
    make.font = paint.font = font
    doc=fitz.open()
    carbon(doc)
    firewall(doc)
    doc.set_metadata({'title':'DD01 纸燕 840 · v0.4 R7 · 碳杆与防火墙安装特写','author':'DD01'})
    doc.set_toc([[1,'碳杆与前后接头',1],[1,'前防火墙与下沿高差',2]])
    doc.xref_set_key(doc.pdf_catalog(),'ViewerPreferences','<</PrintScaling/None/Duplex/Simplex>>')
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        folder=Path(tmp)
        doc.save(folder/PDF, garbage=4, deflate=True)
        doc.close()
        for page, name in enumerate(IMAGES, start=1):
            subprocess.run(['pdftoppm','-r','300','-f',str(page),'-l',str(page),'-singlefile',
                            '-png',str(folder/PDF),str(folder/name)],check=True)
        for filename in folder.iterdir():
            filename.replace(OUT/filename.name)


if __name__ == '__main__':
    build()
