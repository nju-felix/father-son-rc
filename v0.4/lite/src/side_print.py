"""Two A4 sheets. The second one is drawn directly in mm with no raster rescaling."""
from pathlib import Path
from functools import lru_cache
from reportlab.graphics.barcode import qrencoder
from tempfile import TemporaryDirectory
import io,sys,fitz
from fontTools import subset
from fontTools.ttLib import TTFont
from side_check import capture
import wood11
from make import Art,rect,MM,NAVY,GREEN,RED,SLATE,LIGHT,BLUE,PALE,CREAM,CUT
out=Path(__file__).resolve().parents[1]/'side'
site='https://nju-felix.github.io/father-son-rc/lite/side/'
@lru_cache(None)
def font(b):
    f=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',fontNumber=2)
    s=subset.Subsetter(options=subset.Options(retain_gids=True))
    s.populate(text=Path(__file__).read_text()+'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')
    s.subset(f)
    buff=io.BytesIO()
    f.save(buff)
    return fitz.Font(fontbuffer=buff.getvalue())
wood11.make.font=font
def heading(n,title,lead):
    a=Art(doc,210,297)
    t=a.text
    t(13,13,'DD01     /     纸燕 840     ·     S  侧卧试件     /     翼顶     /     mm',3.3,GREEN,True)
    t(13,23,title,6.7,NAVY,True)
    t(13,30,lead,3.45,SLATE,False,0,154)
    a.line(13,34,197,34,GREEN,.53)
    code=qrencoder.QRCode(4,qrencoder.QRErrorCorrectLevel.M)
    uri=site+('#3' if n==2 else '')
    code.addData(uri);code.make()
    for i in range(code.getModuleCount()):
        for j in range(code.getModuleCount()):
            if code.isDark(i,j):a.rec(175+j*.625,9+i*.625,.64,.64,None,fill=NAVY)
    a.page.insert_link(dict(kind=fitz.LINK_URI,uri=uri,**{'from':rect(173,7,25,25)}))
    a.line(13,280,197,280,LIGHT)
    t(13,286,'扫码看分解与穿带方向     /     成人负责刀具与电气     /     无桨验证，未做载荷试验',3.05,SLATE)
    t(197,286,f'0{n}   /   02',3.3,GREEN,True,1)
    return a
def front(tmp):
    a=heading(1,'舵机侧放，两根扎带扣住托板','先拿一只 MG90S 在余料上做样。通过检查后，另一侧镜像安装。第 2 页有原尺寸纸样。')
    t=a.text
    for i,(k,title) in enumerate([(1,'分解  /  两条 PP 垫脚撑起托板'),(3,'仰看托板  /  两带从中间穿过'),(4,'装好  /  输出轴横向，单臂朝上'),(6,'左翼外侧  /  机头在左，拉杆朝后')]):
        x=13+94*(i%2)
        y=38+64*(i//2)
        a.page.insert_image(rect(x,y,90,53.44),filename=str(tmp/f's{k}.png'))
        t(x+45,y+59,title,3.25,GREEN,True,.5)
        a.page.insert_link(dict(kind=fitz.LINK_URI,uri=site+'#'+str(k+1),**{'from':rect(x,y,90,60)}))
    steps=[
    ('01   核实实物','宽侧躺平，出线端朝机头，轴朝本侧翼尖。避开标签、凸起与螺孔，试放两条带。','每侧试备 2 根 2.5 × 120 尼龙扎带、1 片约 20 × 18 薄舵机双面贴。规格待核。'),
    ('02   做托板','木板前后口磨圆。两条 PP 平行贴在木板底面两外边，中央留宽 22、高 5 的通道。','木贴 PP、PP 贴 PP 都先试胶。泡沫胶按标签压合、固化。整片揭起或变形就停。'),
    ('03   找位置','按背面图先摆在翼顶。拿单臂比对杆线，检查线根能绕向机头，再撤掉舵机。','只给两条垫脚底面涂合格泡沫胶，粘到裸翼。压平，等完全固化。通道不涂胶。'),
    ('04   穿带固定','在硬壳平面下垫薄双面贴防滑。两带沿机身从托板后缘下穿到前缘，翻上绕过机壳。','分居耳片两侧，锁头放后上方，手收紧剪平。带不压线、不绕垫脚，保留安装耳。'),
    ('05   回中接杆','拆桨，电机三相分开绝缘。右 CH1、左 CH2，电调 CH3 的 BEC 供电。油门锁定。','空臂回中后断电，装向上的单臂及中心钉。杆长用实物量，后端舵角加背板对夹。'),
    ('06   试动复查','先画壳与板的对齐线。试件查推拉、侧滑、扭转与剥离。无桨从小行程查到混控四角。','拉升两舵向上，右滚右上左下。若错位、卡杆、舵机嗡响、托板翘起或压壳，立即停。')]
    for i,(key,l,r) in enumerate(steps):
        y=166+i*15.4
        a.line(13,y,197,y,LIGHT,.15)
        t(13,y+6,key,3.55,GREEN,True)
        for j,text in enumerate((l,r)): t(43,y+6+5.6*j,text,3.4,NAVY,False,0,154)
    a.rec(13,260,184,15,None,fill=CREAM)
    t(17,266,'换舵机时先断电、拆杆和拔插头。护住线皮，在锁头处剪断两带，用细线分离薄贴，托板留在翼上。',3.2,RED,True,0,176)
    t(17,271.5,'不能用电池宽绑带或 10 厚 EVA 顶替。模型中的灰色单臂表示最终姿态，通电回中前先取下。',3.2,RED,False,0,176)
def back():
    a=heading(2,'先裁托板，再按横杆找位置','A4 纵向，实际大小 100%，关闭适合纸张。外边按线中取净尺寸。沿 X 的一边始终是 24。')
    t=a.text
    t(13,43,'01   下料   /   仅切下方 6 个矩形',4.4,NAVY,True)
    a.ruler(145,43)
    t(170,39,'实量 50 mm',3.05,GREEN,True,.5)
    for i in [0,1]:
        x=13+i*43
        a.rec(x,49,40,24,CUT,.2,fill='FDF0D7')
        t(x+20,56,['02   左托板','03   右托板'][i],3.6,NAVY,True,.5)
        t(x+20,62,'椴木  24 × 40 × 3',3.25,NAVY,False,.5)
        t(x+20,68,'朝机头的一边在上',2.8,SLATE,False,.5)
    for i,id in enumerate(['02I','02O','03I','03O']):
        x=105+i*12
        a.rec(x,49,9,24,CUT,.2,fill=PALE)
        t(x+4.5,56,id,3.2,GREEN,True,.5)
        t(x+4.5,64,['内','外'][i%2],3.5,GREEN,True,.5)
        t(x+4.5,69,'PP',2.7,GREEN,False,.5)
    for i,row in enumerate(['PP 垫条 × 4','24 × 9 × 5','内侧靠机身','外侧靠翼尖']):t(157,54+i*5.8,row,3.5,GREEN,i==0)
    t(13,80,'第 4 张 100 × 50 椴木可切两片，图上间隔 3，锯缝和修边计在外侧。PP 用同厚边料。另备试件。',3.35,SLATE,False,0,184)
    a.line(13,85,197,85,LIGHT)
    t(13,94,'02   翼顶 1:1 试位   /   只描绿色区域，主翼不开孔',4.4,NAVY,True)
    t(13,101,'机头朝上。X 从鼻边中点沿中线向后量，D 从中线垂直向外量。两面旧 B 版木脚痕迹不用。',3.42,SLATE)
    for side,(x,sign) in enumerate([(57,-1),(153,1)]):
        label=['左翼     /     02 + 51','右翼     /     03 + 52'][side]
        t(x,111,label,3.85,GREEN,True,.5)
        f=121
        a.rec(x-39,f,78,20,None,fill='EBF1F3')
        a.line(x-40,f+10,x+40,f+10,BLUE,.35)
        t(x,f+6,'RT  碳杆中心线  X326',3.25,BLUE,True,.5)
        t(x,f+17,'压带后缘  X336',3.06,SLATE,False,.5)
        a.line(x,114,x,184,GREEN,.2,[2,1])
        a.rec(x-20,f+31,40,24,NAVY,.2,[1,.65])
        for q in [-1,1]:
            g=x-20 if q<0 else x+11
            a.rec(g,f+31,9,24,GREEN,.18,fill='C6EBDF')
            t(g+4.5,f+40,'外' if q==sign else '内',3.1,GREEN,True,.5)
            t(g+4.5,f+50,'贴',3.1,GREEN,True,.5)
        a.cross(x,f+43,3,RED)
        a.dot(x,f+43,1,RED)
        t(x,f+37,'机头端',2.9,NAVY,True,.5)
        t(x,f+52,'留空 22',3.1,NAVY,True,.5)
        for label,y in [('X347',f+32),('X359',f+44),('X371',f+56)]:t(x+23,y,label,3,NAVY,True)
        a.line(x-25,f+20,x-25,f+31,RED)
        for y in (f+20,f+31):a.line(x-27,y,x-23,y,RED)
        t(x-28,f+27,'11',3,RED,True,1)
        t(x,190,'中心点    X359   /   D216.5',3.6,RED,True,.5)
    t(13,199,'两垫条都从 X347 到 X371。内条 D196.5–205.5，外条 D227.5–236.5。虚线框 24 × 40 全部留白。',3.5,NAVY,True,0,184)
    t(13,206,'先在横杆线标出左右 D216.5，然后对准图中虚线，向后量 33 到红十字。未装杆可直接在翼顶描点。',3.4,SLATE,False,0,184)
    a.line(13,212,197,212,LIGHT)
    t(13,221,'03   以实物定孔线   /   以下为试摆值',4.4,NAVY,True)
    for i,(k,v) in enumerate([
     ('机壳','侧放占位沿 X 23、沿 D 22、高 12。两带试对 D215.5 和 D224.5，避开线根与轴。'),
     ('拉杆','单臂孔试对 D232.5。舵角上孔投影靠 X464，底座试放 X476–490，避开铰链带。'),
     ('校准','实测机壳中心至臂孔向外偏距 e，试放 D = 232.5 − e。整座同移，重描两条胶面。'),
     ('走线','线朝前，套软管跨 X326 / D200。短带横压线套，依次试在 X313 / D157、300 / 105、288 / 52。'),
     ('复核','两侧装法对称。换座后复称总重、重心和左右平衡。需用同材试件另验胶接、绑带与带载变形。')]):
        t(13,230+i*8,k,3.6,GREEN,True)
        t(32,230+i*8,v,3.45,NAVY,False,0,165)
    t(13,274,'S 试件替代 B 的 M、F 木座和耳钉。保留电机固定、连杆防脱、飞翼混控及全部无桨地检。',3.3,RED,True)
doc=fitz.open()
with TemporaryDirectory() as folder:
    tmp=Path(sys.argv[1]) if len(sys.argv)>1 else Path(folder)
    if len(sys.argv)<2:capture(tmp)
    front(tmp);back()
doc.set_metadata({'title':'DD01 纸燕 840 / S 侧卧舵机安装与纸样'})
doc.save(out/'DD01-S.pdf',deflate=True,garbage=4)
with fitz.open(out/'DD01-S.pdf') as d:
    for i,pg in enumerate(d):
        assert '侧卧试件' in pg.get_text()
        pg.get_pixmap(dpi=180).save(out/('DD01-S-'+str(i+1)+'.png'))
