"""DD01 S1. Full-size cut-out stickers. Run here with the P1 environment + Inkscape.
All shapes, images and lettering reuse the aircraft's livery.mjs data. Positions in mm.
"""
import csv, io, json, math, re, subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from functools import lru_cache
import fitz
from fontTools import subset
from fontTools.ttLib import TTFont
from shapely.geometry import box, Polygon, LineString
from shapely import affinity as af
from shapely.ops import unary_union
import make
from make import Art, MM, rect
from paint import LIVERY, texture, ROOT, Sheet

OUT=ROOT/'livery'
NAME='DD01-v04-stickers'
INK,TEAL,GREY,GUIDE,RULE='123749','006D68','4E6973','9AA8AE','C7D5D8'
BLUE,RED,DARK,YELLOW='26A5E0','FA5726','11365A','FFCE28'
SHORT=['主图案','左翼与左翼尖','右翼与右翼尖','前缘和后斜纹','机腹识别条']
@lru_cache(None)
def font(b):
    chars=Path(__file__).read_text()+'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
    f=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',fontNumber=2)
    s=subset.Subsetter(options=subset.Options(retain_gids=True));s.populate(text=chars);s.subset(f)
    buf=io.BytesIO();f.save(buf)
    return fitz.Font(fontbuffer=buf.getvalue())

# Every build checks all three 3D editions against the same 13 painted faces.
def check_textures():
    for path in ('lite/DD01-Lite.glb','lite/side/DD01-S.glb'):
        raw=(ROOT/path).read_bytes();e=20+int.from_bytes(raw[12:16],'little')
        doc=json.loads(raw[20:e])
        assert {n['name'][7:] for n in doc['nodes'] if n['name'].startswith('livery_')}==set(LIVERY)
        for i,img in enumerate(doc['images']):
            v=doc['bufferViews'][img['bufferView']];k=e+8+v['byteOffset']
            assert raw[k:k+v['byteLength']]==texture(i)
check_textures()
js="""import {faces} from './livery.mjs';
console.log(JSON.stringify(Object.fromEntries(faces.map(([,key,w,h,d])=>[key,d.replace(/ xlink:href="[^"]+"/g,'')]))))"""
raw=json.loads(subprocess.check_output(['node','--input-type=module','-e',js],cwd=ROOT/'src'))
svg={name:ET.fromstring('<g>'+v+'</g>') for name,v in raw.items()}
assert set(svg)==set(LIVERY)
top=svg['top'][1]
def tiles(e):
    # Polygon-only paths in livery.mjs, including compact SVG H and V notation.
    for d in e.attrib['d'].strip('Z').split('Z'):
        nums=iter(re.findall(r'[a-zA-Z]|-?[0-9.]+',d))
        pts=[]
        for n in nums:
            if n=='H':x=float(next(nums))
            elif n=='V':y=float(next(nums))
            else:
                x=float(next(nums) if n in ('M','L') else n)
                y=float(next(nums))
            pts.append((x,y))
        yield pts

def points(e):
    return next(tiles(e))
def move(g,x=0,y=0):return af.translate(g,xoff=x,yoff=y)
def flip(g):return af.scale(g,xfact=-1,origin=(0,0))
def local(g,x,y):
    l,t,r,b=g.bounds
    return move(g,x-(l+r)/2,y-(t+b)/2)
def poly(a,g,color):
    a.path(list(g.exterior.coords)[:-1],None,0,fill=color,closed=True)
def border(a,g):
    a.path(list(g.simplify(.08).exterior.coords)[:-1],GUIDE,.145,closed=True)
def soft_rect(x,y,w,h,r=1.75):
    return box(x+r,y+r,x+w-r,y+h-r).buffer(r)
records=[]
def record(a,key,g,location,guide=True):
    if guide:border(a,g)
    records.append((a.page.number+1,key,g,location))
def label(a,x,y,t,fs=3,c=GREY,align=.5,maxw=0):
    a.text(x,y,t,fs,c,True,align,maxw)
def bar(a,x,y):
    a.ruler(x,y)
    label(a,x+25,y-2.4,'50 mm',2.6,TEAL)
def head(a,num,heading,sub):
    a.rec(9,8,10,7.5,None,fill=TEAL)
    label(a,14,13.4,'%02d'%num,3.85,'FFFFFF')
    label(a,22,13.65,'DD01   /   '+heading,4.55,INK,0)
    if num==4:
        label(a,227,13.3,sub,3.1,GREY,1)
        bar(a,237,14.3)
    else:
        label(a,144,13.3,sub,2.94,GREY,1)
        bar(a,151,14.3)
    a.line(9,17.2,288 if num==4 else 201,17.2,RULE,.23)

# Keep the actual JPEG bytes. Viewport & fragment positioning follow the original SVG.
sources=fitz.open()
for name,n in [('logo-badge',1024),('cartoon-lineart',864)]:
    p=sources.new_page(width=n,height=1024 if n==1024 else 1152)
    p.insert_image(p.rect,filename=str(OUT/('dd01-'+name+'.jpg')))
def jpg(a,which,x,y,mirror=False,trim=None):
    orig,idx=which
    item=svg[orig].findall('g/svg')[idx]
    u,v,w,h=map(float,item.attrib['viewBox'].split())
    W,H=[float(item.attrib[k]) for k in ('width','height')]
    sc=min(W/w,H/h)
    clip=fitz.Rect(u,v,u+w,v+h)
    if trim:clip=fitz.Rect(*trim)
    px=x-W/2+(W-w*sc)/2+(clip.x0-u)*sc
    py=y-H/2+(H-h*sc)/2+(clip.y0-v)*sc
    a.page.show_pdf_page(rect(px,py,clip.width*sc,clip.height*sc),sources,0 if w==1024 else 1,clip=clip,keep_proportion=False)
    if mirror:
        doc=a.page.parent
        ref=a.page.get_contents()[-1]
        doc.update_stream(ref,f'q -1 0 0 1 {x*2*MM:.7f} 0 cm\n'.encode()+doc.xref_stream(ref)+b'\nQ')

@lru_cache(None)
def vectors(k):
    # Preserve the original 900-weight lettering, including the asymmetry of SL/SR.
    face=LIVERY[k]
    w,h=face['width'],face['height']
    inner=''.join(ET.tostring(e,encoding='unicode') for e in svg[k] if e.tag!='defs' and e.find('svg') is None)
    doc=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}mm" height="{h}mm">{inner}</svg>'
    b=subprocess.run(['inkscape','--pipe','--export-type=pdf','--export-text-to-path','--export-filename=-'],
         input=doc.encode(),stdout=subprocess.PIPE,check=True).stdout
    return fitz.open('pdf',b)
def lettering(a,k,clip,x,y,turn=False):
    u,v,w,h=clip
    W,H=(h,w) if turn else (w,h)
    a.page.show_pdf_page(rect(x-W/2,y-H/2,W,H),vectors(k),0,clip=rect(u,v,w,h),rotate=90 if turn else 0,keep_proportion=False)
    return soft_rect(x-W/2,y-H/2,W,H)
def badge(a,x,y,d,key,desc):
    # Extra room around the crest, small stars, paper wing and the two tails.
    jpg(a,('top',0 if key=='A1' else 1) if d==76 else ('lid',0),x,y,trim=(46,125,979,915))
    xy=[(77,278),(225,319),(218,248),(280,240),(512,156),(643,193),(792,200),
        (794,333),(949,278),(913,476),(841,579),(750,630),(810,704),(851,731),
        (788,808),(819,880),(586,826),(512,869),(405,814),(206,880),(234,796),
        (180,723),(237,687),(224,597),(145,530),(76,350)]
    g=Polygon([(x+(i-512)*d/1024,y+(j-512)*d/1024) for i,j in xy]).convex_hull.buffer(1.5 if d==76 else .86)
    record(a,key,g,desc)
def first(d):
    a=Art(d,210,297)
    head(a,1,'机徽与卡通','实际大小 100%   ·   先量右尺')
    for x,key,title in [(44,'A1','左翼机徽'),(117,'A2','右翼机徽')]:
        badge(a,x,48,76,key,title+'，X250 / D161，原方幅 76')
    badge(a,177,33,32,'H1','舱盖，X62-94，距左边 17-49')
    label(a,177,50,'舱盖 H',2.9,TEAL)
    for x,y,rev in [(177,65.5,False),(105,215.6,True)]:
        jpg(a,('crestL',0),x,y,rev)
        record(a,'KR' if rev else 'KL',soft_rect(x-16,y-11,32,22,3.4),'中央折片'+('右面' if rev else '左面')+'，X460-492，距顶线 16-38')
        label(a,x,y+15.9,"K  右面" if rev else "K  左面",2.83,TEAL)
    # Pilot and shark have their own black factory contours. Other scenes use
    # a single outside trim line to keep loose clouds, sparks and contrails attached.
    jpg(a,('top',4),57,118.3)
    record(a,'A3',box(10.35,82.3,103.65,154.3),'左翼小机长，X356-433 / D61-158',False)
    jpg(a,('top',5),156.0,115)
    record(a,'A4',soft_rect(110.7,85.5,88.6,59.6,3),'右翼纸飞机，X357-428 / D64-156')
    label(a,155.5,152,'纸飞机与云朵可沿灰线整组剪',3.1,TEAL)
    for j,(x,y,title) in enumerate([(36,178.7,'左翼流星，X374-416 / D256-310'),(94,178.7,'右翼笑脸云，X374-416 / D255-309')]):
        jpg(a,('top',2+j),x,y)
        record(a,'A'+str(5+j),soft_rect(x-26.75,y-19.6,53.5,39.2,2.6),title)
    for j,(s,x) in enumerate([('L',143),('R',183)]):
        side='右' if j else '左'
        jpg(a,('wall'+s,0),x,174)
        record(a,'S'+s+'1',box(x-17.5,162,x+17.5,186),side+'舱壁小鲨鱼，距顶 10-34，X'+('214-249' if j else '212-247'),False)
        label(a,x,193.1,'S'+s+'  '+side+'舱壁',2.87,TEAL)
        mx=[46,164][j]
        shape=lettering(a,'wall'+s,(204 if j else 3.1,9.4,67.9,25.15),mx,215.6)
        record(a,'S'+s+'2',shape,side+'舱壁鲨鱼嘴，嘴尖朝前，X4-70，距顶 10-34')
        tx=55 if not j else 155
        shape=lettering(a,'wall'+s,(109 if j else 79,13,92,17),tx,242.8)
        record(a,'S'+s+'3',shape,side+'舱壁字样，距顶约 15-28，DD-01 起 X'+('115' if j else '82'))
    title=lettering(a,'lid',(20,98,21,72),46,266.9,True)
    record(a,'H2',title,'舱盖 DD-01，沿机身由前往后，X98-170')
    title=lettering(a,'lid',(38,177.6,13,58),117,267.5,True)
    record(a,'H3',title,'舱盖 蛋蛋小机长，X177.6-235.6，右边胶带处让开')
    label(a,175,263.8,'H  舱盖字样',3.45,TEAL)
    label(a,175,270,'从机头往后读',3.05,GREY)
    a.line(9,280,201,280,RULE,.22)
    label(a,9,286,'沿浅灰外线剪，无灰线沿黑虚线剪。保留图内航迹，文字整条贴。',3.17,GREY,0)
    label(a,201,286,'1:1   /   纸燕 840',3.05,TEAL,1)
def star(e):
    x,y,k=map(float,re.findall(r'-?[0-9.]+',e.attrib['transform']))
    g=Polygon([(x+k*i,y+k*j) for i,j in points(e[0])])
    return g,g.buffer(.7*k),e[0].attrib['fill'][1:].upper(),x,y

def fin(a,y,side,outer):
    # Local X increases aft. Seen from the port side, the nose is on the left.
    rev=(side=='R')==outer
    def orient(g):
        return move(flip(g) if rev else g,219.5 if rev else -9.5,y-4)
    face=svg['tip'+side+('out' if outer else 'in')]
    shapes=[]
    for e in face[:2]:
        for pt in tiles(e):
            g=orient(Polygon(pt))
            poly(a,g,e.attrib['fill'][1:].upper())
            shapes.append(g)
    for e in face[2:]:
        inner,outerline,c,_,_=star(e)
        for g,cc in [(outerline,DARK),(inner,c)]:poly(a,orient(g),cc)
        shapes.append(orient(outerline))
    contour=unary_union(shapes).convex_hull.buffer(.95)
    # Keep the cut line on the panel even at the swept leading edge.
    blank=orient(Polygon([(0,94),(69,0),(200,0),(225,29),(225,94)]))
    assert blank.contains(contour)
    loc=('外' if outer else '内')
    key='F'+side
    record(a,key+loc,contour,key+loc+'面，大星中心距前端 120、距顶 40')
    label(a,199 if rev else 10.5,y+5,key+'  '+loc+'面',3.64,TEAL,1 if rev else 0)
    label(a,199 if rev else 10.5,y+11.3,'机头在右' if rev else '机头在左',2.94,GREY,1 if rev else 0)
def panel(d,side):
    a=Art(d,210,297)
    name='左' if side=='L' else '右'
    head(a,2 if side=='L' else 3,name+'翼与'+name+'翼尖','按飞行方向分左右   ·   1:1')
    fin(a,21,side,True)
    fin(a,100,side,False)
    body=Polygon(points(top[8][0]))
    streaks=[LineString(v).buffer(1.5,cap_style=2) for v in tiles(top[8][1])]
    def bolt(g):
        return move(flip(g) if side=='L' else g,132 if side=='L' else -38,232-256.5)
    poly(a,bolt(body.buffer(1.7)),DARK);poly(a,bolt(body),YELLOW)
    for g in streaks:poly(a,bolt(g),YELLOW)
    outer=unary_union([body.buffer(1.7)]+streaks).convex_hull.buffer(.9)
    record(a,side+'0',bolt(outer),name+'闪电含两短线，主轮廓 X164-271，D51-119')
    # Ordered by X on the upper wing. Grey captions stay outside each sticker.
    label(a,91,182.5,name+'翼顶    /    星下数字是距机头的毫米数',3.2,TEAL,0)
    for j,(x,y,i) in enumerate([(105.5,200,4),(134,200,7),(158.5,200,6),(187,200,5),
                                 (105.5,231,9),(132.5,231,13),(161,231,12),(190,231,14)]):
        inner,g,c,D,X=star(top[i])
        h=move(g,x-D,y-X)
        poly(a,h,DARK);poly(a,move(inner,x-D,y-X),c)
        record(a,side+str(j+1),h.buffer(.92),name+'星，X%g / D%g'%(X,D))
        label(a,x,y+([18.7,16,14.2,16.9][j] if j<4 else 16.5),'X%g'%X,2.9,GREY)
    e=svg['elev'+side][0]
    areas=[]
    for el in e:
        g=Polygon(points(el))
        if side=='L':g=move(flip(g),309)
        g=move(g,49 if side=='L' else -121,229.8)
        areas.append(g);poly(a,g,el.attrib['fill'][1:].upper())
    record(a,'E'+side,unary_union(areas).convex_hull.buffer(.85),name+'升降副翼，X485-521 / D283-334')
    label(a,151,270,'E'+side+'   '+name+'升降副翼',3.24,TEAL,0)
    label(a,151,276,'优先用作描样，避免增重。',3.05,GREY,0)
    label(a,151,282,'灰线外的文字全部剪掉。',3.05,GREY,0)
    label(a,12 if side=='L' else 83,283,'闪电 '+side,3.02,TEAL,0 if side=='L' else 1)

# Compute rigid rotations from the SVG. Cut each long band normal to its axis.
def stripe(idx,side):
    g=Polygon(points(top[idx]))
    (x,y),(X,Y)=points(top[idx])[:2]
    if idx==10:(X,Y)=points(top[idx])[1];(x,y)=points(top[idx])[2]
    if idx==11:(x,y),(X,Y)=points(top[idx])[3],points(top[idx])[0]
    angle=math.degrees(math.atan2(Y-y,X-x))
    def tr(p):
        u=af.rotate(p,-angle,origin=(0,0))
        return af.scale(u,yfact=-1,origin=(0,0)) if side=='L' else u
    layers=[(tr(g),top[idx].attrib['fill'][1:].upper())]
    if idx==0:layers.append((tr(Polygon(points(top[1]))),BLUE))
    x,y,r,b=layers[0][0].bounds
    assert all(layers[0][0].buffer(.01).contains(p) for p,c in layers)
    return [(move(p,-x,-y),c) for p,c in layers],r-x,b-y
def long_bands(doc):
    a=Art(doc,297,210)
    head(a,4,'主翼斜纹与航迹','按色边剪    /    同号 1 接 2，平口相对    /    深蓝虚线整条剪')
    for idx,row,pitch,prefix in [(0,20,22,'B'),(2,108,11.9,'C')]:
        for j,side in enumerate('LR'):
            layers,w,h=stripe(idx,side)
            for half in range(2):
                cut=box(w*half/2,-1,w*(half+1)/2,h+1)
                y=row+(j*2+half)*pitch
                key=side+prefix+str(half+1)
                for k,(shape,col) in enumerate(layers):
                    part=shape.intersection(cut)
                    g=move(part,34-w*half/2,y)
                    poly(a,g,col)
                    if k==0:
                        record(a,key,g,('左' if j==0 else '右')+'前缘'+('蓝带' if idx==0 else '橙带')+('机头段' if half==0 else '外翼段')+('，整带 X14-310 / D47-398' if idx==0 else '，整带 X47-310 / D48-360'),False)
                label(a,9,y+h/2+1.1,key,3.6,TEAL,0)
                label(a,20,y+h/2+1.1,'前段' if half==0 else '后段',2.81,GREY,0)
                label(a,273 if not idx else 248,y+h/2+1.05,('接 '+key[:-1]+'2') if not half else ('接 '+key[:-1]+'1'),3.0,GREY,0)
    for j,s in enumerate('LR'):
        for k,idx in enumerate((10,11)):
            layers,w,h=stripe(idx,s)
            y=155.9+18.1*j+(16.2-h)/2
            g=move(layers[0][0],19 if not k else 176,y)
            poly(a,g,layers[0][1])
            record(a,s+('D' if not k else 'E'),g,('左' if j==0 else '右')+'后斜'+('蓝带，X347-442 / D290-395' if not k else '橙带，X361-442 / D324-399'),False)
            label(a,9 if not k else 166,y+h/2+1.25,records[-1][1],3.25,TEAL,0)
    # The original two 7/6 dashed trails run as single stickers.
    length=math.dist(*points(top[3]))
    for j,s in enumerate('LR'):
        y=192.0+j*5.25
        x=148.5-length/2
        for n in range(0,math.ceil(length),13):
            a.rec(x+n,y+.85,min(length-n,7),1.4,None,fill=DARK)
        record(a,s+'T线',box(x,y,x+length,y+3.1),('左' if not j else '右')+'前缘航迹，X74 / D54 起，向后至 X255 / D268')
def belly(doc):
    a=Art(doc,210,297)

    bands=list(tiles(svg['bottom'][0][0]))+list(tiles(svg['bottom'][0][1]))
    y=9.6
    for s in 'LR':
        for i,row in enumerate([0,2,1]):
            g=Polygon(bands[row])
            x0,y0,x1,y1=g.bounds
            w=(x1-x0)/2
            h=y1-y0
            for half in range(2):
                key=s+str(i+1)+('a' if half==0 else 'b')
                label(a,13,y+h/2+1,key,3.05,TEAL)
                label(a,13,y+h/2+5.5,'内' if not half else '外',2.66,GREY)
                frag=box(19,y,19+w,y+h)
                poly(a,frag,RED if row==2 else DARK)
                record(a,key,frag,('左' if s=='L' else '右')+'机腹，X%g-%g / D%g-%g'%(y0,y1,x0+half*w,x0+(half+1)*w),False)
                y+=h+1.6
    assert abs(y-288.8)<.0001
    for i,c in enumerate((BLUE,RED)):
        x=191+i*6.5
        shape=Polygon(points(svg['lid'][i]))
        g=local(shape,x+1.5,197.5)
        poly(a,g,c)
        record(a,'H'+str(i+4),g,'舱盖 X60-237，'+('蓝，距左边 12-15' if not i else '橙，距左边 52-55，避让封条后建议只留 X68-222'),False)
        label(a,x+1.5,105,'H'+str(4+i),2.85,TEAL)
    a.text(194.2,9.6,'DD01   /   05   机腹    ·    同号 a 接 b',3.18,INK,True,1,rotate=90)
    a.text(200,9.6,'H 舱盖双线   /   贴带处剪短',3.03,TEAL,True,1,rotate=90)
    a.line(190,49,190,99,INK,.22)
    for m in range(0,51,10):
        a.line(190,49+m,190+(2.6 if m in (0,50) else 1.3),49+m,INK,.22)
    a.text(196.6,75,'50 mm',3,TEAL,True,.5,rotate=90)

def map_png():
    """Phone-only guide. The photos of the painted surfaces are the real GLB textures."""
    doc=fitz.open()
    a=Sheet(doc,210,417)
    mint='E7F6F3'
    def txt(x,y,t,z=3.72,c=INK,align=0,w=0):
        label(a,x,y,t,z,c,align,w)
    def section(y,num,title,aside):
        end=140 if num=='03' else 200
        a.rec(7,y,end-4,10,None,fill=mint)
        a.rec(7,y,13,10,None,fill=TEAL)
        txt(13.5,y+6.75,num,4.6,'FFFFFF',.5)
        txt(23,y+6.9,title,4.9,TEAL)
        txt(end,y+6.65,aside,3.65,GREY,1)
    a.rec(0,0,210,21,None,fill=DARK)
    txt(8,10.2,'DD01   /   纸燕 840    ·    图案贴在哪里',6.2,'FFFFFF')
    txt(202,9.2,'手机对照图',4.35,'7CE0CE',1)
    txt(8,17.2,'机头朝上。X 从主翼鼻端中点向后量，D 从中线向两边量。单位 mm。',3.94,'FFFFFF')
    def wing(x,y,k,up):
        def outline(pts,c=GREY,z=.3):
            a.path([(x+u*k,y+v*k) for u,v in pts],c,z,closed=True)
        a.pic('top' if up else 'bottom',x,y,k)
        outline([(u-30,v-8) for u,v in make.PLAN[0]['A'][0]])
        for u,v,r in [(0,484,41),(379,484,82),(799,484,41)]:
            a.rec(x+u*k,y+v*k,r*k,41*k,GREY,.21)
        for s,u in [('L',42),('R',489)]:
            if up:a.pic('elev'+s,x+u*k,y+464*k,k)
            a.rec(x+u*k,y+464*k,309*k,61*k,GREY,.24)
        a.line(x+420*k,y,x+420*k,y+525*k,GUIDE,.22,[1.4,1.4])
        if up:
            a.rec(x+391*k,y,58*k,275*k,GUIDE,.21,fill='FFFFFF')
            a.pic('lid',x+391*k,y,k)
        a.line(x+94*k,y+326*k,x+746*k,y+326*k,GUIDE,.25,[1.9,1.3])
    section(24,'01','主翼上面','左翼在左    /    先试摆，再粘贴')
    wing(21,39,.2,True)
    for side in (-1,1):
        left=side<0
        def guide(x,y,X,Y,t,u):
            a.path([(105+side*x,y),(105+side*(x-5),y),(105+side*X,Y)],TEAL,.3)
            a.dot(105+side*X,Y,.7,TEAL,.25,True)
            txt(105+side*97,y-1.35,t,4.35,TEAL,int(not left),32)
            txt(105+side*97,y+4,u,3.48,GREY,int(not left),32)
        guide(64,61,33,89,'左机徽' if left else '右机徽','中心 X250  /  D161')
        guide(64,45,14,81,'左闪电' if left else '右闪电','先贴 X213 小星')
        guide(64,78,66,93,'蓝带 B   橙带 C','从前往后 1 接 2')
        txt(105+side*53,126.4,'流星' if left else '笑脸云',3.45,TEAL,.5)
        txt(105+side*22,128.9,'小机长' if left else '纸飞机',3.45,TEAL,.5)
    txt(105,151.4,'左翼从外到内贴流星、小机长。右翼从内到外贴纸飞机、笑脸云。',3.99,INK,.5)
    txt(105,158,'横虚线是碳杆 X326。纸边避开胶带、舵机和走线，舵面 EL、ER 建议只描色。',3.77,GREY,.5)
    section(163,'02','舱壁、舱盖与中央折片','看机头方向    /    两个火箭相反')
    for j,s in enumerate('LR'):
        x,y,k=9,184+34*j,.419
        txt(x,y-3,['SL    左舱壁    /    机头在左','SR    右舱壁    /    机头在右'][j],4.08,TEAL)
        a.pic('wall'+s,x+37*k*j,y,k)
        a.path([(x+(312-u if j else u)*k,y+v*k) for u,v in [(0,0),(275,0),(312,43),(0,43)]],GREY,.26,closed=True)
        for x0 in ([0] if not j else [53,223]):
            a.rec(x+(312-(x0+14) if j else 0)*k,y,(14 if j else 275)*k,(13.5 if j else 12.5)*k,'D67828',.33,[1,.65])
    txt(9,243,'橙色虚框留给铰链和封条。鲨鱼嘴朝前，先比对胶带再修白边。',3.77,GREY,0,133)
    txt(178,180.5,'H   四窗端朝前',3.86,TEAL,.5)
    x,y,k=163.5,183,.5
    a.pic('lid',x,y,k)
    a.rec(x,y,58*k,275*k,GREY,.26)
    for start in (14,25,36,47,247,258):
        a.rec(x+13*k,y+start*k,32*k,4*k,None,fill=GREY)
    a.rec(x,y,7.5*k,275*k,'D67828',.34,[1,.65])
    for start in (53,223):
        a.rec(x+49*k,y+start*k,9*k,14*k,'D67828',.34,[1,.65])
    for j,s in enumerate('LR'):
        x,y,k=10+67*j,249,.4
        a.pic('crest'+s,x,y,k,mirror=bool(j))
        a.path([(x+(151-u if j else u)*k,y+v*k) for u,v in [(0,50),(114,0),(151,50)]],GREY,.28,closed=True)
        txt(x+(103 if j else 48)*k,y+6,'K  '+('右面' if j else '左面'),3.72,TEAL,.5)
    txt(9,276,'火箭从折片前端往后量 86，距顶点水平线往下量 16。底边留白。',3.7,GREY,0,130)

    section(281,'03','两块翼尖与翼面小星','第 2、3 页')
    for j in range(2):
        x,y,k=9+67*j,296,.28
        a.pic('tip'+('R' if j else 'L')+'out',x,y,k,mirror=bool(j))
        a.path([(x+(225-u if j else u)*k,y+v*k) for u,v in [(0,94),(69,0),(200,0),(225,29),(225,94)]],GREY,.3,closed=True)
        txt(x+112.5*k,y+32,'FR 外面 / FL 内面' if j else 'FL 外面 / FR 内面',3.7,TEAL,.5)
    txt(178,327,'避开通风槽和两条封带',3.45,TEAL,.5)
    txt(9,335,'翼尖大星中心距前端 120、距顶边 40。翼面八颗星按纸样上的 X 对照下表定位，两侧相同。',3.74,INK,0,193)
    for j,key in enumerate(['X','D']):
        for col,value in enumerate([key]+[[140,166,213,297,300,356,427,435],[90,53,48,253,204,48,372,176]][j]):
            x=8+col*21.55
            a.rec(x,339+7.1*j,21.25,6.8,None,fill=TEAL if not col else ('EDF3F6' if not j else mint))
            txt(x+10.6,344+7.1*j,str(value),3.87,'FFFFFF' if not col else INK,.5)
    section(358,'04','机腹与长色条','第 4 页横向    /    第 5 页纵向')
    wing(8,371,.073,False)
    txt(38.65,413,'右 R                左 L',3.32,TEAL,.5)
    for j,line in enumerate(['翻到机腹，画面左边是右翼。a 靠中线，b 靠翼尖，平口相接。','三条前边距机头 356、398、423，均从 D61 延伸到 D397。','翼顶 B、C 从机头向后拼。D、E 从内向外贴，航迹整条剪。','舱盖橙线 H5 建议只留 X68–222，舱盖小字按封条位置左移。','先检查各处能自由活动，再复称、复测重心和左右平衡。']):
        txt(74,375+8.6*j,line,3.76,TEAL if j==4 else INK,0,129)
    a.page.get_pixmap(matrix=fitz.Matrix(2.74,2.74),alpha=False).save(str(OUT/(NAME+'-map.png')))


def check(doc):
    import itertools
    assert len(doc)==5 and len(records)==len({r[1] for r in records})==69
    fitz.TOOLS.set_small_glyph_heights(True)
    for i,p in enumerate(doc):
        w,h=p.rect.width/MM,p.rect.height/MM
        group=[k for k in records if k[0]==i+1]
        assert abs(min(w,h)-210)<.001 and abs(max(w,h)-297)<.001
        assert len(group)==[17,12,12,14,14][i]
        for x,y,X,Y,text,*_ in p.get_text('words'):
            word=box(x/MM,y/MM,X/MM,Y/MM)
            for _,k,shape,_ in group:
                assert not word.intersects(shape),(text,k)
        cuts=sum(k[2].area for k in group)
        shortest=9999
        for _,k,g,desc in group:
            assert box(8,8,w-8,h-8).covers(g),('edge',i,k,g.bounds)
        for a,b in itertools.combinations(group,2):
            gap=a[2].distance(b[2]);shortest=min(shortest,gap)
            assert gap>=1.5,('gap',i,a[1],b[1],gap)
        print(i+1,len(group),'min gap',round(shortest,2),'area %.1f mm2'%cuts,'%.2f g at 80gsm'%(cuts*.00008))
def book():
    make.font=font
    doc=fitz.open()
    first(doc)
    for s in 'LR':panel(doc,s)
    long_bands(doc)
    belly(doc)
    check(doc)
    doc.set_metadata({'title':'DD01 纸燕 840 · 1:1 剪贴图案','author':'DD01'})
    doc.xref_set_key(doc.pdf_catalog(),'ViewerPreferences','<</PrintScaling /None /Duplex /Simplex>>')
    doc.set_toc([[1,'%02d   %s'%(i+1,v),i+1] for i,v in enumerate(SHORT)])
    doc.save(OUT/(NAME+'.pdf'),deflate=True,garbage=4)
    with fitz.open() as one:
        one.insert_pdf(doc,from_page=0,to_page=0)
        one.set_metadata({'title':'DD01 纸燕 840 · 机徽与卡通单页','author':'DD01'})
        one.xref_set_key(one.pdf_catalog(),'ViewerPreferences','<</PrintScaling /None /Duplex /Simplex>>')
        one.save(OUT/(NAME+'-main.pdf'),deflate=True,garbage=4)
    with open(OUT/(NAME+'.csv'),'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(('页','编号','页左 mm','页上 mm','纸样宽 mm','纸样高 mm','参考外框面积 mm²','装机位置 mm'))
        for i,k,g,desc in records:
            l,t,r,b=g.bounds
            w.writerow((i,k,round(l,2),round(t,2),round(r-l,2),round(b-t,2),round(g.area,2),desc))
if __name__=='__main__':
    book()
    map_png()
