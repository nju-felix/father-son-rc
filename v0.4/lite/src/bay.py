"""Build the B battery bay field guide from the DD01-Lite scene, workbook and step views.
Run python bay.py here after node build.mjs. Pass --cache DIR to reuse the model views.
The last page uses true A4 millimetres. All drawing heights start at the upper wing skin.
"""
from pathlib import Path
from functools import lru_cache
import argparse, csv, io, json, math, tempfile
import fitz
from reportlab.graphics.barcode import qrencoder
from fontTools import subset
from fontTools.ttLib import TTFont
from webtest import browser

root=Path(__file__).resolve().parents[1]
site='https://nju-felix.github.io/father-son-rc/lite/'
name='DD01-Lite-battery.pdf'
M=72/25.4
ink='0C3349';teal='006C66';grey='436071';line='AFC7D0';white='FFFFFF'
pale='EEF5F8';mint='E1F5F1';blue='1B628D';ice='E1F1FC';wood='EFD7AA'
amb='97470D';cream='FFF1DC';orange='EE9038';red='AF3E36';rose='FFEBE7'
purple='75488A';lav='F1EBF9';foam='D8E5EA'
doc=fitz.open()
toc=[]; links=[]; texts=[]

def audit():
    raw=(root/'DD01-Lite.glb').read_bytes()
    glb=json.loads(raw[20:20+int.from_bytes(raw[12:16],'little')])
    nodes={n['name']:n for n in glb['nodes']}
    assert not {'W0','W1','BBtray','BBrail','HF','MF','HR','MR'} & nodes.keys()
    def bounds(k):
        n=nodes[k]
        assert not any(z in n for z in ('scale','matrix','rotation'))
        p=glb['meshes'][n['mesh']]['primitives']
        tra=n.get('translation',[0,0,0])
        return tuple(round((f(glb['accessors'][v['attributes']['POSITION']][a][i]
             for v in p)+tra[i])*1000,2) for i in range(3) for a,f in [('min',min),('max',max)])
    # GLB axes are aft, up (origin at wing mid-plane), left.
    for k,ref in {'BAT':(76,182,4,31,-17.5,17.5),'ESC':(8,66,2.5,18.5,-13,13),
            'RX':(246,294,2.5,17.5,-13.5,13.5),'H':(0,275,45.5,50.5,-29,29),
            'hook':(70,220,2.5,4,-12.5,12.5),'SL':(0,312,2.5,45.5,24,29),
            'SR':(0,312,2.5,45.5,-29,-24),'XT60':(74,104,34,44,-1,15),
            'loop0':(115,125),'loop1':(161,171),'B1':(6,206),'pin0':(231,246)}.items():
        assert bounds(k)[:len(ref)]==ref,(k,bounds(k))
    assert bounds('bolts')[1]==5.8
    assert bounds('H')[2]-bounds('XT60')[3]==1.5
    assert bounds('XT60')[2]-bounds('BAT')[3]==3
    with open(root/'DD01-Lite-mass.csv',encoding='utf-8-sig') as f:
        data={r[0]:(float(r[2]),float(r[3])) for r in list(csv.reader(f))[1:]}
    assert data['BAT']==(165.8,129) and data['ESC']==(38.1,37) and data['RX']==(15,270)
    mass=sum(m for m,x in data.values());cg=sum(m*x for m,x in data.values())/mass
    assert (round(mass,1),round(cg,1))==(574.7,188.8)
    plan=json.loads((root.parent/'src/plan.json').read_text())['sheets'][1]
    assert sorted(round(min(x for x,y in p)-10) for p in plan['H'][1:])==[14,25,36,47,247,258]
    print('B control dimensions and mass checked',mass,cg)

def views(cache):
    shots={'electric':450,'battery':625,'strap':672,'lid':525,'wall':650,'motorBack':640}
    missing=[k for k in shots if not (cache/(k+'.png')).exists()]
    if not missing:return
    with browser() as (b,url):
        p=b.new_page(viewport=dict(width=1200,height=450),device_scale_factor=1.25)
        p.goto(url)
        p.wait_for_function('document.body.dataset.ready==="yes"',timeout=20000)
        for k in missing:
            p.set_viewport_size(dict(width=1200,height=shots[k]))
            p.evaluate('s=>window.plate(s)',k)
            p.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
            p.screenshot(path=cache/(k+'.png'))
def pic(k,x,y,w,h):
    p.insert_image(rect(x,y,w,h),filename=str(cache/(k+'.png')))

@lru_cache(None)
def font(b):
    f=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',fontNumber=2)
    ss=subset.Subsetter(options=subset.Options(retain_gids=True))
    ss.populate(text=Path(__file__).read_text()+'0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')
    ss.subset(f)
    buf=io.BytesIO();f.save(buf)
    return fitz.Font(fontbuffer=buf.getvalue())
def rgb(c):return tuple(int(c[i:i+2],16)/255 for i in (0,2,4)) if c else None
def pt(x,y):return fitz.Point(x*M,y*M)
def rect(x,y,w,h):return fitz.Rect(x*M,y*M,(x+w)*M,(y+h)*M)
def path(ps,c=ink,z=.3,fill=None,dash=False,close=False):
    p.draw_polyline([pt(x,y) for x,y in ps],width=z*M,color=rgb(c),fill=rgb(fill),
                    dashes='[4 3] 0' if dash else None,closePath=close)
def ln(x,y,X,Y,c=line,z=.28,dash=False):path([(x,y),(X,Y)],c,z,dash=dash)
def box(x,y,w,h,f=None,c=None,z=.25,dash=False):
    p.draw_rect(rect(x,y,w,h),color=rgb(c),fill=rgb(f),width=z*M,dashes='[4 3] 0' if dash else None)
def dot(x,y,r,c=teal):p.draw_circle(pt(x,y),r*M,color=None,fill=rgb(c))
def tx(x,y,s,size=3.85,c=ink,b=False,a=0,w=0):
    s=str(s);f=font(b)
    assert all(f.has_glyph(ord(ch)) for ch in s),s
    width=f.text_length(s,fontsize=size)
    if w and width>w:
        size*=w/width;width=w
    if size<2.83:print('small',p.number+1,round(size,2),s)
    x-=a*width
    assert x>6.9 and x+width<203.1 and 6<y<291,(s,x,y,width)
    texts.append((p.number,x,y,width,size,s))
    p.insert_text(pt(x,y),s,fontsize=M*size,fontname='bd' if b else 'rg',color=rgb(c))
def mid(x,y,s,size=3.7,c=ink,w=0):tx(x,y,s,size,c,True,.5,w)
def end(x,y,s,size=3.5,c=grey,w=0):tx(x,y,s,size,c,True,1,w)
def arrow(ps,c=teal,z=.56,head=2.1):
    path(ps,c,z)
    x,y=ps[-1];X,Y=ps[-2]
    t=math.atan2(y-Y,x-X)
    path([(x,y)]+[(x-head*math.cos(t+a),y-head*math.sin(t+a)) for a in (.46,-.46)],None,0,c,close=True)
def dim(x,X,y,s,c=grey):
    ln(x,y,X,y,c,.23)
    for i in [x,X]:ln(i,y-1.3,i,y+1.3,c,.25)
    mid((x+X)/2,y-1.4,s,3.2,c)
def qr(x,y,w,url):
    code=qrencoder.QRCode(4,qrencoder.QRErrorCorrectLevel.M)
    code.addData(url);code.make()
    n=code.getModuleCount();d=w/(n+8)
    sh=p.new_shape()
    for j in range(n):
        for i in range(n):
            if code.isDark(j,i):sh.draw_rect(rect(x+d*(4+i),y+d*(4+j),d+.013,d+.013))
    sh.finish(color=None,fill=rgb(ink));sh.commit()
def hot(x,y,w,h,page):links.append((p.number,rect(x,y,w,h),page))
def page(title,tag,step,sub):
    global p
    p=doc.new_page(width=210*M,height=297*M)
    n=p.number+1;toc.append([1,'%02d  %s'%(n,title),n])
    for b in [False,True]:p.insert_font(fontname='bd' if b else 'rg',fontbuffer=font(b).buffer)
    box(11,9,12,7,teal);mid(17,14,'%.2d'%n,3.8,white)
    tx(26,14,'DD01    /    纸燕 840    ·    修订 B     /     '+tag,3.6,teal,True)
    tx(11,25.1,title,7.15,ink,True,w=159)
    tx(11,32.65,sub,3.64,grey,w=158)
    qr(176,7,24,site+'#'+step);hot(172,7,29,28,site+'#'+step)
    mid(188,33,'3D 步骤 '+step,3.08,teal,24)
    ln(11,36,199,36,teal,.48)
    ln(11,281.5,199,281.5)
    tx(11,288,'DD01   /   电池舱安装图解     ·     尺寸 mm',3.19,grey,True)
    if n>1:mid(115,288,'回目录',3.5,teal);hot(101,282,28,10,1)
    if n<10:mid(155,288,'下一页  >',3.5,teal);hot(139,282,32,10,n+1)
    end(199,288,'%02d  /  10'%n,3.72,ink)
def section(y,t,u=''):
    box(11,y-4.1,1.6,5.1,teal);tx(15,y,t,4.55,ink,True)
    if u:end(199,y,u,3.35,grey)
def note(y,title,rows,warn=False):
    col,bg=(amb,cream) if warn else (teal,mint)
    box(11,y,188,12+6.1*len(rows),bg)
    box(11,y,1.15,12+6.1*len(rows),col)
    tx(15.5,y+6.75,title,4.05,col,True,w=179)
    for j,r in enumerate(rows):tx(15.5,y+13.25+j*6.1,r,3.77,ink,w=179)
def step(y,n,t,rows):
    box(11,y-4.4,10,6.9,teal);mid(16,y+.52,str(n),3.58,white)
    tx(24,y+.35,t,4.28,ink,True,w=174)
    for j,r in enumerate(rows):tx(24,y+7.15+6.12*j,r,3.82,w=174)
def table(y,cols,rows,h=10,fs=3.66):
    assert sum(cols)==188
    for j,row in enumerate(rows):
        assert len(row)==len(cols)
        Y=y+j*h
        box(11,Y,188,h,(pale if j%2 else white) if j else ink)
        x=11
        for i,(s,w) in enumerate(zip(row,cols)):
            tx(x+2.2,Y+h/2+fs*.36,s,fs if j else fs-.12,white if not j else (teal if not i else ink),not j or not i,w=w-4.1)
            x+=w
    ln(11,y+len(rows)*h,199,y+len(rows)*h)
def cover():
    page('电池舱布局与安装','开盖总图','7.2','主翼 840 × 525  ·  先用假电池。全程拆桨、断电，电机三相线分开并逐根绝缘。')
    pic('electric',11,40,188,70.5)
    box(11,110.5,188,9,ink)
    mid(105,116.6,'俯视开盖   /   机头在左，机尾在右。画面上侧为飞机右侧，下侧为飞机左侧。',3.65,white)
    section(130,'沿主翼中线，从前往后放','X0 取主翼鼻端中点，即防火墙背面')
    x=lambda u:17+u*.55
    box(x(0),142,312*.55,31.9,pale,grey)
    for y in (142,171.15):box(x(0),y,312*.55,2.75,foam,grey)
    box(x(-3),143,1.65,29,wood,amb)
    ln(x(0),158,x(312),158,grey,.22,True)
    for a,b,c,d,title in [(8,66,grey,white,'49 电调'),(76,182,blue,white,'47 电池'),(246,294,teal,white,'50 接收机')]:
        box(x(a),148,x(b)-x(a),20,c);mid(x(143 if a==76 else (a+b)/2),159.2,title,3.76,d)
        mid(x((a+b)/2),180,'X%d–%d'%(a,b),3.56,ink)
    for u in (120,166):
        box(x(u-5),146,5.5,24,orange)
        ln(x(u),145,x(u),140.4,amb);mid(x(u),139,'X%d'%u,3.4,amb)
    box(x(74),150,16.5,8.8,wood,amb)
    mid(x(89),155.8,'48',3.16,amb)
    for j in range(3):box(x(231),152+j*3.6,8.25,2.4,wood,amb)
    mid(x(206),154.7,'插拔区',3.72,teal)
    mid(x(206),164,'留空',3.72,teal)
    for val,lab in [(0,'X0'),(275,'X275'),(312,'X312')]:
        ln(x(val),140.3,x(val),144,grey);mid(x(val),139,lab,3.25,grey)
    tx(11,188,'黄色 48 是 XT60 插头，试放在电池前部上方。橙色两圈是前、后绑带。',3.78,grey)
    section(199,'按部位查图','点目录跳页，点右上角二维码打开对应 3D 步骤')
    for j,t in enumerate(['备料与实测','先试两道绑带','立舱壁、贴魔术贴','电调与主插头','接收机和侧壁线孔','三组线和报警器','翻盖、封舱与换电','验收和重心记录','1:1 舱底定位纸样']):
        col=j%3;row=j//3;u=11+col*63.5;v=204+row*12.2
        box(u,v,61,10.5,mint if j==8 else pale)
        tx(u+2.4,v+6.9,'%02d'%(j+2),3.57,teal,True)
        tx(u+11,v+6.9,t,3.71,ink,True,w=48);hot(u,v,61,10.5,j+2)
    note(245,'现在只做第一件事',[
        '将机头朝前，摆好两片舱壁和假电池。先量、先试绕，确认能取出后才标记。',
        '只裁了板就先干拼。完成整机第 1–4 章后再装舱，立壁前先做第 6 页的过线孔试验。'])
def kit():
    page('把实物和模型尺寸对一遍','备料与基准','5.1','从已裁好的 PP 板开始。先在桌上干拼，全程不通电。尺寸按长 × 宽 × 高记录。')
    section(46,'先认准三条基准','X 向尾部增加，D 从中线向外量，高度从主翼上表面量')
    x=lambda u:18+u*.55
    Y=lambda v:86-.63*v
    box(14,86,180,3.15,foam,grey)
    box(x(-3),Y(41.5),1.65,31.5,wood,amb)
    path([(x(0),Y(43)),(x(275),Y(43)),(x(312),86)],teal,.62)
    box(x(70),Y(1.5),150*.55,1.5*.63,teal)
    box(x(76),Y(28.5),106*.55,27*.63,ice,blue)
    box(x(74),Y(41.5),30*.55,10*.63,wood,amb)
    box(x(8),Y(16),58*.55,16*.63,foam,grey)
    box(x(246),Y(15),48*.55,15*.63,mint,teal)
    mid(x(37),82.4,'电调',3.65,grey)
    mid(x(143),77,'电池',3.87,blue);mid(x(143),82,'X129',3.52,blue)
    mid(x(270),82.6,'接收机',3.41,teal)
    mid(x(89),63.96,'XT60',3.13,amb)
    for u in [120,166]:
        box(x(u-5),Y(30),5.5,18.9,None,orange,.6)
    tx(19,55.6,'H 平盖底面高 43',3.37,teal,True)
    tx(146,55.6,'X275 后开始下斜',3.37,teal,True)
    for u,lab in [(0,'X0'),(66,'66'),(76,'76'),(182,'182'),(246,'246'),(294,'294'),(312,'312')]:
        ln(x(u),89,x(u),91,grey);mid(x(u),95,lab,3.08,grey)
    tx(11,103,'从飞机左边看，机头在左。66、76 等数字均从同一个 X0 量，不把电机长度算进去。',3.58,grey,w=188)
    section(115,'已购件和占位尺寸','同批实称只代表重量，外形及插头需另量')
    table(120,[45,26,42,75],[
        ['部件 / 数量','同批实称','模型占位','现在拿尺量什么'],
        ['47 格氏 3S 2200 ×1','165.8 g','106 × 35 × 27','含热缩皮最厚处、出线端、主头极性'],
        ['49 好盈 30A V2 ×1','38.1 g','58 × 26 × 16','加散热片高约 17.5，另量引线与底垫'],
        ['50 FS-iA6B ×1','15.0 g','48 × 27 × 15','插头向前凸出量、天线根和固定带'],
        ['48 XT60 插合一对','待称','30 × 16 × 10','带热缩套合计厚度、硬线的转弯空间'],
        ['L1 粘扣带 / 两道绑带','待称','毛面 150 × 25','合厚先按 1.5。两道绑带分别量宽、厚、长'],
        ['可选低压报警器 ×1','待称','按实物','含插头、针脚、绝缘层及固定贴的厚度']],10.85)
    section(207,'试装前放到桌上的东西')
    step(216,'1','做一个能拿出来的假块',[
        '按实物最大尺寸做硬纸块，标前端和中心。封牢配重并尽量居中，调到同一块电池的实重。',
        '加短软线和假插头模拟出线。实电池远离刀具、金属屑、胶和热源，不拿电芯当裁切垫。'])
    step(240,'2','备齐连接件和工具',[
        '48 宽方正垫块、直尺、卡尺、细绳、粘扣带、两根可闭合绑带、绝缘护边、透明保护膜。',
        '另备试过的泡沫胶、木对木用环氧 AB 胶、20 宽纤维胶带和可揭胶带。先在余料上试粘。'])
    tx(11,272,'实物记录    电池 ______ × ______ × ______      实重 ______ g      勾毛合厚 ______      前端出线  □ 是  □ 否',3.78,teal,True,w=188)
def straps():
    page('两道绑带如何绕过机腹','带路与防磨','5.1','先做整圈试绕，再立腹脊。前带 73、后带 76 各自闭合，任何一道都不能靠胶带代替。')
    section(46,'从机尾朝机头看横截面','左右与飞机一致  /  省略中间胶层')
    # Cross-section through the front strap, vertical distance referenced to the top of A.
    u=56;k=.86;X=lambda d:u+d*k;Y=lambda h:89-h*k
    box(12,Y(0),88,5*k,foam,grey)
    for d in (-29,24):box(X(d),Y(43),5*k,43*k,foam,grey)
    box(X(-29),Y(48),58*k,5*k,foam,grey)
    box(X(-12.5),Y(1.5),25*k,1.5*k,teal)
    box(X(-17.5),Y(28.5),35*k,27*k,ice,blue)
    box(X(-2.5),Y(-5),5*k,68.5*k,foam,grey)
    for d in [-7.5,2.5]:box(X(d),Y(-5),5*k,24*k,pale,grey)
    box(X(-12),Y(-73.5),24*k,5*k,foam,grey)
    box(X(-10),Y(-78.5),20*k,.75,teal)
    pts=[(-20,29.2),(20,29.2),(20,-5.5),(12.5,-5.5),(12.5,-79.6),(-12.5,-79.6),(-12.5,-5.5),(-20,-5.5),(-20,29.2)]
    path([(X(d),Y(z)) for d,z in pts],orange,1.2)
    box(51,60.7,10,3.1,amb);mid(56,79.8,'47 电池',3.66,blue)
    tx(12,60,'左 SL',3.4,teal,True);end(100,60,'右 SR',3.4,teal)
    tx(12,86,'25 主翼',3.35,grey,True)
    tx(12,104,'穿带口',3.42,amb,True);arrow([(25,103),(32,103),(38.8,91)],amb,.36)
    tx(72,111,'补片 GL / GR',3.21,grey,True);arrow([(71,109),(62,106)],grey,.36)
    tx(12,129,'34 腹脊 B0',3.43,grey,True);arrow([(33,128),(53.8,128)],grey,.36)
    tx(72,151,'37 滑靴 B1',3.29,grey,True);arrow([(71,150),(66,154)],grey,.36)
    mid(56,165.7,'下方跨过滑靴，外面另加可换护带',3.36,amb)
    pic('strap',104,52,95,53.2)
    tx(104,113,'橙色是两条独立的带子',4.02,amb,True)
    for j,s in enumerate(['前中心 X120，后中心 X166。两者相距 46。','模型用宽 10，侧段约在中线左右各 20。','每道用细绳从上面起，穿一侧翼板到下方，','沿腹脊外侧绕滑靴，再从另一侧回到顶部。','实量一圈后另加回穿和搭扣所需长度。','侧段距壁仅约 4，试片受力开裂就停。']):
        tx(104,121+j*6.55,s,3.65,w=94)
    end(199,165.7,'橙线只示路径，不提供直接开槽的孔位。',3.36,amb)
    section(177,'按这个顺序做','对应 5.1、5.3、5.4')
    step(187,'1','摆齐假块、两壁、腹脊、两片补片和滑靴',[
        '用绳绕两处，确认闭合端在电池上方、能开盖解锁。带子不能压住出线、插头或软电芯边角。',
        '确认壁脚、腹部胶缝及斜杆均不被切到。两侧带路没有余量时停下，不能削舱壁或切腹脊。'])
    step(211,'2','先在同厚边料试穿，合格再做主翼',[
        '按实物带宽和厚度试做最小圆头带孔，开口处两面用纤维带防勒，压实后检查边缘。由成人操作。',
        '确需开口才把试穿结果转到 A，先穿带，再固定 B0、GL、GR、B1。不要把带子粘死在胶缝里。'])
    step(235,'3','保护滑靴下面最易磨的部分',[
        'B1 从 X6 到 X206，宽 24。底面居中贴两层 200 × 20 纤维带，带路外侧再覆可换护带。',
        '扣件不落在机腹。断电托住机身试翻转，确认假块不滑、板面不塌、带子能换。'])
    tx(11,253,'B0 沿翼底中线贴 X0–314，GL、GR 贴两侧 X10–195，B1 贴平底。接触处用试过的泡沫胶。',3.56,grey,w=188)
    note(258,'带子太短、磨地或勒出凹痕就停',[
        '不要把两段短带随意接长，也不能只靠底部魔术贴。调整后用等重假块再试一次。'],True)

def walls():
    page('舱壁、舱底和魔术贴怎么装','安装接触面','6.2','试穿带和试线孔都通过后再粘。修订 B 省去 W0、W1 木托板，电池上方不装磁吸托台。')
    section(46,'动胶前，先按第 6 页试穿侧壁孔','从上往下看  /  机头朝左，右舱壁在画面上方')
    X=lambda u:17+.555*u
    Y=lambda d:79+.555*d
    box(X(0),Y(-29),312*.555,58*.555,pale,grey)
    for d in (-29,24):box(X(0),Y(d),312*.555,5*.555,foam,grey)
    for d in (-24,21):box(X(0),Y(d),60*.555,3*.555,wood,amb)
    box(X(-3),Y(-25),3*.555,50*.555,wood,amb)
    box(X(70),Y(-12.5),150*.555,25*.555,mint,teal)
    box(X(76),Y(-17.5),106*.555,35*.555,None,blue,.38,True)
    ln(X(0),79,X(312),79,grey,.22,True)
    for x in (120,166):ln(X(x),Y(-20),X(x),Y(20),orange,.65,True)
    mid(X(144),77.6,'L1 毛面',3.56,teal)
    mid(X(144),84.7,'宽 25',3.5,teal)
    mid(X(30),76,'前座侧片',3.32,amb);mid(X(30),84.3,'PL / PR',3.4,amb)
    mid(X(261),76,'后舱留空',3.56,grey);mid(X(261),84.8,'接收机试位',3.56,grey)
    dim(X(70),X(220),57.2,'150   /   X70–220',teal)
    tx(16,59.8,'05 防火墙',3.35,amb,True)
    end(196,59.8,'42 右舱壁 SR',3.35,grey)
    end(196,102.8,'41 左舱壁 SL',3.35,grey)
    dim(X(76),X(182),103,'电池轮廓 X76–182',blue)
    step(115,'1','贴两片上侧木片，再贴舱壁',[
        'PL、PR 各 60 × 19 × 3，底面在 X0–60、离中线 21–24。用已试过的泡沫胶立贴翼顶。',
        '先按整机 5.2 装 P0。舱壁高 43、厚 5，前端齐 X0，两壁内面距中线各 24，外面各 29。',
        '舱壁的 312 × 5 底边贴翼顶，内侧前段贴木片外侧 60 × 19。两处薄用通过试粘的泡沫胶。'])
    step(145,'2','用 48 宽垫块撑直，固化后取出',[
        '在前、中、后复量净宽，均为 48。前 60 段两片木片之间净宽约 42。胶未硬透不收紧绑带。',
        '垫块放在木片后方，别把前段撑开。第 6 页的侧壁小孔要在立壁前用废片试穿。'])
    section(169,'毛面贴飞机，勾面贴电池','从机尾看中部横截面  /  图中上下分开便于看清')
    for j,(y,w,f,c,t) in enumerate([(178,52,ice,blue,'47 电池底部'),(190,38,grey,grey,'硬勾面'),(202,38,teal,teal,'柔软毛面'),(214,66,foam,grey,'25 主翼 A 顶面')]):
        box(48-w/2,y,w,8,f,c)
        mid(48,y+5.25,t,3.51,white if j in (1,2) else ink)
    for u in (36,60):
        arrow([(u,198.3),(u,201.7)],amb,.52,1.5)
    for i,t in enumerate(['在 X70、220 各标中线左右 12.5，连成 150 × 25。','试粘合格后把毛面背胶贴到裸 PP，压平并按说明静置。','硬勾面背胶贴在平整牢固的外包膜上，不挡标签与出线。','先用假块压合，两道带各自锁好，绑带扣要避开主头。','拆时托住包体逐段分离，禁止提电线或硬撬电芯。']):
        tx(87,182.6+i*8.55,t,3.8,w=112)
    note(232,'为什么还要两道绑带',[
        '勾毛面减少电池前后滑移，两道独立闭合带负责约束电池。H 翻盖仅防护，不能拿盖子压紧电池。',
        '确认背胶与 PP、包膜都相容。不要用 AB 胶、热熔胶把电池粘死，不用自锁扎带勒电芯。'])
    tx(11,268,'粘前核对    □ 胶面留裸板    □ 上下带口无锐边    □ 线束能走通    □ 垫块取得出    □ 电池能换',3.82,teal,True,w=188)
def power():
    page('把电调和 XT60 放进前舱','前舱与电源','7.1b','先锁好电机架并试拆一次。电池先用假块，插头用空壳模拟。检查走向时保持断电。')
    pic('motorBack',11,40,89,47.5)
    pic('battery',104,40,95,49.5)
    mid(55.5,95,'前墙内侧   /   三相从护圈通过',3.5,grey)
    mid(151,95,'移开侧壁看主线   /   电池假块前端出线',3.5,grey)
    section(106,'先看最容易顶盖的位置','侧视，机头向左  /  高度从翼顶向上量')
    X=lambda x:14+x*.89;Y=lambda h:159-h*.98
    box(14,159,122,3,foam,grey)
    box(11.3,118.33,2.7,44.7,wood,amb)
    box(X(0),Y(48),122,4.9,foam,grey)
    box(X(8),Y(16),58*.89,16*.98,grey,ink);mid(X(37),153.2,'49 电调',3.9,white)
    for i in range(6):box(X(12+i*9),Y(17.5),3.56,1.47,ink)
    box(X(70),Y(1.5),59,1.47,teal)
    box(X(76),Y(28.5),60*.89,27*.98,ice,blue)
    mid(X(104),147.5,'47 电池',4.2,blue)
    box(X(74),Y(41.5),30*.89,9.8,wood,amb)
    mid(X(89),124.62,'48  XT60',3.45,amb)
    box(X(115),Y(30),8.9,1.45,orange)
    box(X(115),Y(28.5),8.9,27.9,None,orange,.4,True)
    path([(X(66),146),(X(69),143),(X(69),125),(X(71),123.2),(X(74),123.2)],red,.98)
    path([(X(76),142),(X(73),140),(X(73),132),(X(79),130),(X(108),130),(X(112),129),(X(112),125),(X(108),123.2),(X(104),123.2)],red,.98)
    tx(17,123,'盖底高 43',3.45,grey,True)
    tx(17,134,'散热面朝上',3.45,grey,True)
    dim(X(8),X(66),170,'外壳 X8–66')
    dim(X(76),X(136),170,'电池前沿 X76')
    for i,(t,r) in enumerate([('盖底与插头顶','43 − 41.5 = 1.5'),('插头底与电池顶','31.5 − 28.5 = 3'),('两外壳纵向间隙','76 − 66 = 10')]):
        tx(142,117+i*19,t,3.72,grey,True)
        tx(142,124+i*19,r,4.28,amb,True)
    step(181,'1','49 电调放在舱底中线，散热面朝上',[
        '以 X8–66 试放。前螺栓若伸入 5.8，纵向只剩 2.2。还要摆上护圈、三相线、插头和扳手试拆。',
        '用防滑垫及可拆束带固定，锚点要先验证。右壁限位三相线，别挡散热片或前四道窗。'])
    step(205,'2','48 主插头放在第一道绑带前方，手指能提起插头外壳',[
        'XT60 暂占 X74–104，中心偏左 7。主线从电池前端靠右抬起，向后留弯，再折回插头后端。',
        '电调端从左侧接近。用可解的软带在左壁限位，插头不压电芯，线不夹在带下。实物出线优先。'])
    step(229,'3','轻放平盖，检查最厚处和硬线的自然弯曲',[
        '模型顶隙只有 1.5，热缩管、接头凸边和背胶都会吃掉余量。先在假块上模拟实物全高。',
        '盖子靠自重应能落平。若必须按住才能封，或开盖会拉动插头，先取下重排，不能硬折导线。'])
    note(250,'通电前的硬条件',[
        '电池主头型号、极性、额定电流和固定锚点均须确认。3S 主头只接匹配的电调输入，绝不直插接收机。'],True)
def radio():
    page('后舱接收机与两个过线孔','侧壁先试穿','6.1','在立舱壁前完成孔位试验。接收机和插头要一起试摆，不能只看机壳塞不塞得下。')
    section(46,'两边同量，斜坡朝机尾','以左壁外侧为例  /  右壁按同样的前后基准量')
    X=lambda u:15+1.58*(u-200);Y=lambda h:119-1.3*h
    path([(X(200),119),(X(200),Y(43)),(X(275),Y(43)),(X(312),119)],grey,.34,pale,close=True)
    box(X(246),Y(15),48*1.58,15*1.3,mint,teal,.35)
    box(X(231),Y(11.25),15*1.58,9.75,wood,amb)
    mid(X(238),111.6,'插头',3.43,amb)
    mid(X(264),111.8,'50 接收机',3.83,teal)
    ln(X(275),Y(43),X(275),118,teal,.26,True)
    tx(17,60.6,'H 下方',3.46,teal,True)
    mid(X(275),59.6,'X275',3.48,teal)
    tx(143,69.4,'斜盖 C',3.59,teal,True)
    tx(18,73.7,'先在同厚 5 的废片上试孔',4,ink,True)
    tx(18,81.3,'孔需通过插头和软护边。',3.7,grey)
    tx(18,88.1,'图中十字只表示试位。',3.7,amb,True)
    xx=X(280);yy=Y(14.5)
    ln(xx-3,yy,xx+3,yy,red,.5);ln(xx,yy-3,xx,yy+3,red,.5)
    path([(xx,yy-3),(xx-7,86),(xx-31,86)],red,.35)
    tx(xx-30,84,'X280 试位',3.75,red,True)
    for v in [xx,X(312)]:ln(v,119,v,130,grey,.23)
    dim(xx,X(312),129,'向前 32',red)
    for j in [119,yy]:ln(xx+3,j,xx+13,j,red,.28)
    ln(xx+12,yy,xx+12,119,red,.28)
    mid(xx+20,111,'14.5',3.36,red)
    tx(15,126,'向上从底边量，向前从底边最后端量。',3.65,grey,True)
    step(140,'1','先试孔，再贴 SL、SR，舵机线从外往里穿',[
        '从舱壁底边末端 X312 向机头量 32，再从底边向上量 14.5。先画十字，暂不开正式孔。',
        '在废片试穿三孔插头与护边。把试片靠在接收机旁，连斜盖一起比对。内外都要能留松弯。',
        '核实边距、线壳和可拔出空间，再转印最小圆滑孔并加软护边。主翼和翻盖都不开舵机线孔。'])
    step(171,'2','50 接收机标签朝上，针脚朝机头',[
        '机壳中心试放 X270，居中。底部薄粘扣带，另加可拆保险带。天线避开碳杆、动力线和活动盖。',
        '插头最前约 X231，先向前留松弯再向两壁分开。后端 X294 处斜盖内高约 20.9，壳高暂按 15。',
        '底贴、束带和线束都要算进余下约 5.9。盖上 C 后不卡线，揭开后手能握住插头。'])
    section(202,'从接收机往舵机追线','左右镜像。D 是从主翼中线向该侧量的距离')
    table(207,[44,53,91],[
        ['位置','试放坐标 X / D','怎么固定'],
        ['过壁后第一点','288 / 52','用短带跨护套。接头留在可见处，别卡孔里。'],
        ['中间两点','300 / 105，313 / 157','需要延长时选三芯直延长线，插合后防脱。'],
        ['跨横杆 RT','326 / 约 200','软套从杆上面跨过，不切杆。余线不能扫到摆臂。']],10.45)
    note(255,'检查这条线能否返修',[
        '捏插头塑壳做一次拔插，抽换时不磨边、不卡舵机座。线不够长再试 30 cm 直延长线。'])
def wiring():
    page('主头、平衡头和三芯线分别接哪里','接线与限位','7.5','先认插头和设备丝印，后接线。下图表示电气连接，外形和线色以实物为准。')
    section(46,'从电池追到接收机','三相线在本次无桨检查中保持断开')
    def part(x,y,w,t,d,f,c):
        box(x,y,w,19,f,c,.28)
        mid(x+w/2,y+7.5,t,4.02,c,w-4)
        mid(x+w/2,y+14.3,d,3.42,grey,w-4)
    part(11,57,43,'47 电池','3S · 2200 mAh',ice,blue)
    part(84,57,45,'49 电调','好盈 30A V2',rose,red)
    part(155,57,44,'50 接收机','FS-iA6B',mint,teal)
    part(11,95,43,'低压报警器','选装 · 同一块电池',cream,amb)
    part(84,95,45,'01 电机','三相各自绝缘',pale,grey)
    part(155,95,44,'两只舵机','CH1 右  /  CH2 左',lav,purple)
    arrow([(54,66.5),(84,66.5)],red,1.02,2.6);mid(69,63.4,'48 XT60',3.63,red)
    mid(69,72.3,'粗主线',3.35,red)
    ln(129,66.5,155,66.5,purple,.96);mid(142,63.5,'CH3',3.6,purple);mid(142,72.3,'三芯',3.25,purple)
    arrow([(32.5,76),(32.5,95)],amb,.86)
    tx(36,86.4,'3S 平衡头',3.48,amb,True)
    for u in [102,106.5,111]:
        ln(u,76,u,83,grey,.73);ln(u,89,u,95,grey,.73)
    ln(100,88,113,84,red,.66)
    tx(115.5,87,'断开',3.45,red,True)
    for u in [174,180]:arrow([(u,76),(u,95)],teal,.76)
    tx(154.8,87,'各一根',3.44,teal,True)
    section(126,'三孔插头占一个通道的一整列','朝向以外壳标记为准，插反不能用来调舵向')
    table(131,[37,34,36,81],[
        ['接到接收机','信号 S','正极 / 负极','走线示例'],
        ['CH1 右舵机','橙','红 / 棕','从右壁 SR 进入，回弯后插到 CH1。'],
        ['CH2 左舵机','橙','红 / 棕','从左壁 SL 进入，避开电调三芯线。'],
        ['CH3 电调','白','红 / 黑','沿左内壁在 X94、192 试夹，再转向针排。']],9.95)
    tx(11,178,'线色仅举例。核实电调 BEC 输出和带载能力，由它经 CH3 给接收机和舵机供电，不并接第二电源。',3.6,grey,w=188)
    step(189,'1','把电调三芯线和电池粗线分开',[
        '三芯线从电调后端贴左壁走，在两处用可解线夹固定护套。绑带外侧到墙面约 3.5，先量实线厚度。',
        '主线只在前段留松弯。两只舵机要独立控制，收起 Y 线。这架只用一块电池，收起 XT60 并联线。'])
    step(213,'2','要装报警器，先用纸块模拟整件和插头',[
        '在电池后沿 X182 与插头区 X231 之间的左壁上部试摆，避开 X192 线夹和下方三芯线。',
        '用薄魔术贴固定绝缘背面，露出蜂鸣孔。平衡线沿左壁上方留松弯，另夹住护套，能拔插才保留。',
        '核对 3S 四线平衡头和报警器负端标记，逐针对齐。型号或极性不明就停，闲置插头独立绝缘。'])
    note(246,'这些线都留在舱内',[
        '电池主线、平衡线和电调三芯线都不穿舱盖。报警器不能悬在线头上，也不能借用舱盖压住。',
        '若与换电或线束冲突，先不装报警器并记录待解决项。试装增重单独称量，另核低压保护。'],True)
def hatch():
    page('盖板怎样开合，电池怎样取出','翻盖与检修','8.1','H 从右侧掀开、向左翻。C 是后部独立检修盖。先用假块完成 10 次开合，再换实电静态复查。')
    section(46,'H 平盖和 C 斜盖','俯视，机头朝左  /  两侧胶带用不同颜色区分')
    X=lambda x:14+x*.573
    box(14,61,275*.573,58*.573,white,ink)
    box(X(275),61,37*.573,58*.573,pale,ink)
    for u in [14,25,36,47,247,258]:
        box(X(u),61+13*.573,4*.573,32*.573,grey)
    box(14,89.93,275*.573,4.3,teal)
    for u in [60,230]:
        box(X(u-7),58,14*.573,8.2,orange,amb)
        mid(X(u),55.7,'X%d'%u,3.65,amb)
    for y in [61.2,89.92]:
        box(X(275),y,37*.573,4.1,wood,amb)
    mid(X(145),77,'43  /  H 平盖',4.7,ink)
    mid(X(145),84,'275 × 58 × 5',3.73,grey)
    mid(X(293),77.5,'40',3.6,teal)
    mid(X(293),83,'C',3.9,teal)
    mid(X(145),57,'右壁 SR   /   两个可揭折耳',3.56,amb)
    mid(X(140),101,'左壁 SL   /   275 × 20 纤维带连续包角',3.7,teal)
    tx(11,109,'H 四窗端向前、两窗端向后。每窗 32 × 4，前沿从 X14、25、36、47、247、258 起。',3.64,grey,w=188)
    step(120,'1','做左侧柔性铰链',[
        'H 前端齐 X0。在合盖位置把一条 275 × 20 纤维带沿左侧接缝贴牢，向下包住 SL 外侧。',
        '示例在盖上约 7.5、侧壁约 12.5。转角留自然弯，开到换电位置不拉脱。六个窗全部留通。'])
    step(144,'2','右侧做两个手指能捏住的折耳',[
        'H 右边和 SR 对应处先贴透明底膜。在 X60 和 X230 各用一条可揭带跨缝，末端胶面对折 5。',
        '示例带宽 14，向盖内搭约 9。按实物试粘，不能压住通风口，底膜贴裸材，装饰贴纸让开。'])
    step(168,'3','让 C 能单独揭开',[
        'C 展开约 56.7 × 58 × 5，盖在 X275–312 的两条斜边上。左右各贴一条可揭带，不粘死。',
        '先看顶不顶接收机和天线。C 不搭住 H 的开启边。盖子合不上就检查最高点，不能用封条硬拉。'])
    pic('lid',11,190,92,40.25)
    tx(108,197,'看图时认机头',4.18,ink,True)
    tx(108,205,'这张 3D 斜视图的机头在右。',3.75,grey)
    tx(108,212,'揭开两个橙色折耳，先开 H。',3.75,grey)
    tx(108,219,'仅检修接收机时再拆 C。',3.75,grey)
    tx(108,226,'任何封条起皮或失粘都要更换。',3.75,amb,True)
    note(237,'每次换电都按这个顺序',[
        '固定机体，油门最低并锁定。开 H，先握塑壳拔开主头，再拔报警器平衡头，确认断电后关闭遥控。',
        '松线夹与两道绑带，托住电池逐段揭开魔术贴。新电池先定位、锁带、理线，检查盖下净空。',
        '不要在舱内充电。电池鼓包、破损或异常发热时停止使用，按电池厂商的安全说明处理。'])
def tests():
    page('装好后逐项验收','复称与记录','8.3','仅用于无桨地面检查。由成人负责刀具和电气操作。纸上占位、计算值都不能代替实机测量。')
    section(46,'无桨地检清单','留空代表未验证')
    for j,(t,desc) in enumerate([
        ('舱宽','前中后复量内宽 48，木片之间约 42。翼板平直，胶缝无白化、裂口或翘起。'),
        ('锚固','用等重假块，托住机体轻倾和翻转。两带都能锁、能换，不勒翼板、不刮地。'),
        ('插头','主头有可握位置，提起后能拔。前墙螺栓、三相接头与电调外壳互不顶压。'),
        ('翻盖','完成 10 次开合。线不压电芯，窗不堵，盖不翘。可单独取下 C 检修接收机。'),
        ('线束','接收机、电调和选装件均已固定。孔口不磨线，天线留空。通电后另查舵机全行程。'),
        ('断电','三相分离绝缘，主头、平衡头都拔开。实际电池无损伤，换上后再做静态复核。')]):
        y=56+j*9.1
        box(12,y-3.5,3.6,3.6,None,teal,.34);tx(19,y,t,3.77,teal,True)
        tx(33,y,desc,3.7,w=166)
    note(110,'确需检查舵机时',[
        '确认无桨、三相分离绝缘、机体固定、极性及 BEC 供电通过核对。先开遥控并锁油门，再接主头。',
        '触发异常动作或发热就立即安全断电。结束先拔电池，再关遥控。调位置前断开主头和平衡头。'],True)
    section(145,'X129 是电池中心试位，整机重心另量','修订 B 估算，未计个别实装差额')
    table(150,[46,43,99],[
        ['项目','数值','如何理解'],
        ['整机等效质量','约 574.7 g','含桨等效估算。贴纸、报警器、带扣和胶量须复核。'],
        ['估算重心','X188.8','假设电池为 165.8 g、中心 X129。尚无实飞验证。'],
        ['移动灵敏度','每移 5 mm 约变 1.44','电池前移，重心也前移。先查前方 10 mm 的线束空间。']],9.35,3.58)
    tx(11,195,'断电称量。用等重假件在原位置补齐拆下的桨及桨夹。两个去皮宽支承架前后夹住重心，翼面放平。',3.65,w=188)
    tx(11,202,'重心 X ＝（前秤读数 × 前支点 X ＋ 后秤读数 × 后支点 X）÷ 两秤读数之和',4.0,teal,True,w=188)
    tx(11,209,'移动电池前解开线夹、绑带和魔术贴。每次小量移动，重锁后再称。另查左右平衡。',3.63,grey,w=188)
    section(220,'实测记录','同一块电池、同一套飞行配置')
    for j,t in enumerate(['电池中心 X _______     前带实长 _______     后带实长 _______     主头到盖最小间隙 _______',
                           '前支点 X _______      前秤 _______ g      后支点 X _______      后秤 _______ g',
                           '实装等效总重 _______ g      重心 X _______      左右平衡 _______      开合通过 _______ 次']):
        tx(12,230+10*j,t,3.82,w=185)
        ln(11,232+10*j,199,232+10*j)
    note(258,'停止条件',[
        '任一项不合格先返修。锚固强度、动力、失控保护、配平及稳定性仍需验证，不能凭此记录首飞。'],True)
def template():
    page('1:1 舱底定位纸样','A4 单面 100%','7.2','只用于转印中心和边界。先量校准尺，关闭适应页面。不可据此开孔、切槽或直接涂胶。')
    x=105;y=46
    # Aircraft right points to page right when the nose is up.
    box(x-29,y,58,229,white,grey,.23)
    for s in [-1,1]:
        box(x+(24 if s==1 else -29),y,5,229,foam,grey,.25)
        box(x+(21 if s==1 else -24),y,3,60,wood,amb,.2)
    box(x-25,y-3,50,3,wood,amb,.27)
    box(x-13,y+8,26,58,pale,grey,.32)
    for i in range(6):box(x-12,y+12+i*9,24,4,foam)
    box(x-12.5,y+70,25,150,mint,teal,.42)
    box(x-17.5,y+76,35,106,None,blue,.45,True)
    box(x-15,y+74,16,30,cream,amb,.35,True)
    box(x-24,y+197,10,17,None,purple,.38,True)
    path([(x-10,y+66),(x-18,y+68),(x-22,y+69),(x-22,y+212),(x-18,y+217),(x-9,y+218),(x+3,y+226)],purple,.68)
    for a in [94,192]:dot(x-22,y+a,1.1,purple)
    for a in [120,166]:
        box(x-20,y+a-5,40,10,None,amb,.32,True)
        ln(x-21,y+a,x+21,y+a,orange,.62)
    ln(x,39,x,277,teal,.24,True)
    arrow([(105,44),(105,38.6)],teal,.48)
    tx(112,41.5,'机头',3.5,teal,True)
    for u in [-40,40]:
        ln(x+u,y-1,x+u,y+2,grey,.3)
        ln(x+u,y,x+(29 if u>0 else -29),y,grey,.3)
    def left(X,s,dx=-26,c=grey):
        Y=y+X
        ln(51,Y,x+dx,Y,c,.23);dot(x+dx,Y,.67,c)
        end(49,Y+1.2,s,3.63,c,36)
    def right(X,s,dx=26,c=grey):
        Y=y+X
        ln(x+dx,Y,150,Y,c,.23);dot(x+dx,Y,.67,c)
        tx(152,Y+1.22,s,3.56,c,True,w=47)
    left(0,'X0   主翼鼻端',-40);left(8,'X8   电调前沿',-13)
    right(0,'鼻宽 80  /  各 40',40)
    right(20,'49 电调居中',13)
    right(30,'前座木片内边 D21',21,amb)
    right(40,'右壁内边 D24',24)
    right(50,'右壁外边 D29',29)
    right(60,'木片末端 X60',24,amb)
    mid(38,67.5,'校准尺 50 mm',3.58,teal)
    ln(13,74,63,74,ink,.31)
    for i in range(6):
        L=3 if i in (0,5) else 1.6
        ln(13+i*10,74-L,13+i*10,74,ink,.28)
    for i,t in enumerate(['正面朝上，对准中线。','纸上左右与飞机相同。','灰带是舱壁，保留裸板。']):
        tx(13,82+i*6.1,t,3.52,grey,True)
    left(66,'X66   电调后沿',-13)
    left(76,'X76   电池前沿',-17.5,blue)
    left(94,'X94   三芯线夹',-22,purple)
    right(70,'X70   毛面前沿',12.5,teal)
    right(83,'48 插头在电池上方',1,amb)
    right(94,'电池侧边 D17.5',17.5,blue)
    right(106,'毛面侧边 D12.5',12.5,teal)
    left(120,'X120   前带中心',-20,amb)
    left(129,'X129   电池中心',0,blue)
    dot(x,y+129,1.1,blue)
    right(120,'73 前带试位',20,amb)
    right(141,'47 电池外框',17.5,blue)
    right(151,'L1 毛面 150 × 25',12.5,teal)
    for i,t in enumerate(['两道带试宽 10，','中心相距 46。','只抄横线，不切槽。']):
        tx(13,187+i*6.1,t,3.6,amb,True)
    left(166,'X166   后带中心',-20,amb)
    right(166,'76 后带试位',20,amb)
    left(182,'X182   电池后沿',-17.5,blue)
    left(192,'X192   三芯线夹',-22,purple)
    right(182,'从此向后留插拔空间',17.5,blue)
    left(205,'可选报警器试摆区',-19,purple)
    right(220,'X220   毛面后沿',12.5,teal)
    for i,t in enumerate(['紫线沿左壁去 CH3。','紫框处须避开三芯线。','电线与插头实物优先。']):
        tx(13,259+i*6.35,t,3.43,purple,True)
    for i,t in enumerate(['纸样只覆盖前 229。','再从 X0 量到 X246，','接收机壳延至 X294。']):
        tx(148,239+i*6.3,t,3.44,grey,True,w=50)
    end(198,275,'向下为机尾',3.45,teal)
def save():
    assert len(doc)==10
    for i,r,target in links:
        obj=dict(kind=fitz.LINK_URI,uri=target) if isinstance(target,str) else dict(kind=fitz.LINK_GOTO,page=target-1,to=pt(0,0))
        doc[i].insert_link(dict(obj,**{'from':r}))
    doc.set_metadata({'title':'DD01 纸燕 840 · 电池舱布局与安装 · 修订 B','author':'DD01'})
    doc.set_toc(toc)
    doc.xref_set_key(doc.pdf_catalog(),'ViewerPreferences','<</PrintScaling /None /Duplex /Simplex>>')
    doc.save(root/name,garbage=4,deflate=True)
    with fitz.open(root/name) as proof:
        assert sum(len(pg.get_links()) for pg in proof)==len(links)
        for pg in proof:
            assert abs(pg.rect.width/M-210)<.001 and abs(pg.rect.height/M-297)<.001
        page=proof[9]
        rects=[tuple(round(v/M,2) for v in a['rect']) for a in page.get_drawings()]
        for r in [(13,74,63,74),(92.5,116,117.5,266),(87.5,122,122.5,228),(92,54,118,112)]:
            assert r in rects,r
    print(root/name,len(links),'links, true-size rectangles checked')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--cache',type=Path)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        cache=args.cache or Path(temp)
        cache.mkdir(exist_ok=True,parents=True)
        audit();views(cache)
        for fun in (cover,kit,straps,walls,power,radio,wiring,hatch,tests,template):fun()
        save()
