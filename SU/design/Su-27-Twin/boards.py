"""Su-27 Twin • PP5 / R2. Run with Python 3, PyMuPDF, fonttools and shapely."""
from itertools import combinations
from math import hypot
from pathlib import Path

import fitz
from shapely import LineString, Polygon, box, union_all
from shapely.affinity import scale, translate
from plan_90cm import RIGHT_PLANFORM, HINGES_RIGHT, FIN_HINGE, SPARS_RIGHT

ROOT = Path(__file__).resolve().parent
PT = 72 / 25.4
INK, TEAL, BLUE, ORANGE = "122E41", "00766F", "2165AB", "BE500D"
GREY, PALE, SOFT = "526978", "DDF3EE", "E6EFF8"
CN = fitz.Font("china-s").buffer

# Airframe coordinates. The half outline is the original design, including the flat nose.
half = Polygon(RIGHT_PLANFORM)
edge = 56 + (380-240)*94/225
joint = [(380,edge),(380,60),(455,30),(455,0)]
front = Polygon([(0,0),(0,10),(240,56)] + joint)
mirror = lambda p: scale(p, yfact=-1, origin=(0,0))
nose = front.union(mirror(front))
wing = Polygon(joint[::-1] + RIGHT_PLANFORM[3:])
fin = Polygon([(0,168),(270,168),(270,0),(190,0)])
wall = Polygon([(0,0),(240,0),(620,27),(620,52),(0,52)])
# Board axes U right, V down. Print A once, flip over horizontally about its long axis for B.
def offset(p, x, y):
    return translate(p,xoff=x,yoff=y)

def at_nose(x,y):
    return (770+y,20+x)

A = {"W":offset(wing,-370,10),
     "F":Polygon([(280-x,310+y) for x,y in fin.exterior.coords]),
     "T1":box(10,202,110,242), "T2":box(10,250,110,290)}
B = {key:offset(mirror(p),0,500) for key,p in A.items()}
C = {"N":Polygon([at_nose(x,y) for x,y in nose.exterior.coords]),
     "E1":box(667,32,725,84), "E2":box(810,32,868,57),
     "H":box(10,422,250,490), "K":box(258,422,639,490),
     "S1":offset(wall,10,308),"S2":offset(wall,10,365)}
for i,v in enumerate([10,58,106,154,202,255]):
    C[f"D{i+1}"] = box(10,v,640,v+(43 if i<4 else 48))
boards = [A,B,C]
# Guides, never automatic through-cuts. X680 is one uninterrupted 800 mm cross spar.
guides = [((680,0),(680,400),"G1"), ((330,85),(1040,85),"G2"),
          (SPARS_RIGHT[2][:2], SPARS_RIGHT[2][2:4],"G3"),
          ((740,125),(947,125),"F"), ((410,73.5),(1040,73.5),"D"),
          ((410,116.5),(1040,116.5),"D"), ((140,31.5),(760,31.5),"S")]

def validate():
    stock = box(0,0,900,500)
    for code,items in zip("ABC",boards):
        for k,p in items.items():
            assert p.is_valid and stock.buffer(-9.99).covers(p), (code,k,p.bounds)
        d=min(p.distance(q) for p,q in combinations(items.values(),2))
        assert d >= 4.999, (code,d)
        print(code, len(items), "min gap", round(d,2), "mm | area", round(sum(p.area for p in items.values())/1e6,5),"m2")
    # Reverse the actual board transforms and test both overlap and missing material.
    pieces = [offset(A["W"],370,-10),offset(B["W"],370,-490),
              Polygon([(v-20,u-770) for u,v in C["N"].exterior.coords])]
    full = union_all(pieces)
    assert sum(p.area for p in pieces)-full.area < 1e-6
    assert full.symmetric_difference(half.union(mirror(half))).area < 1e-6
    assert full.bounds == (0,-450,1160,450)
    assert len(A)+len(B)+len(C)==21 and abs(hypot(380,27)-381)<.05
    for start,end,name in guides:
        assert half.buffer(1e-7).covers(LineString([start,end])),name
    for x,y,X,Y,_ in HINGES_RIGHT:
        assert wing.buffer(1e-7).covers(LineString([(x,y),(X,Y)]))
    assert fin.covers(LineString([FIN_HINGE[:2],FIN_HINGE[2:]]))
    assert half.covers(box(410,71,1040,119)) and half.covers(box(140,0,760,34))

def rgb(code):
    return tuple(bytes.fromhex(code)[i]/255 for i in range(3))

def point(x,y):
    return fitz.Point(x*PT,y*PT)

def rect(x,y,w,h):
    return fitz.Rect(point(x,y),point(x+w,y+h))

def page(doc,w=297,h=210):
    return doc.new_page(width=w*PT,height=h*PT)

def line(pg,pts,c=INK,width=.3,dash=None,fill=None):
    pg.draw_polyline([point(*a) for a in pts],color=rgb(c),width=width*PT,
                     dashes=dash,fill=rgb(fill) if fill else None)

def frame(pg,x,y,w,h,c=INK,width=.25,fill=None):
    pg.draw_rect(rect(x,y,w,h),color=rgb(c),width=width*PT,fill=rgb(fill) if fill else None)

def label(pg,x,y,s,size=3.5,c=INK,bold=False):
    font="hebo" if bold else "helv"
    if not s.isascii():
        pg.insert_font(fontname="zh",fontbuffer=CN)
        font="zh"
    pg.insert_text(point(x,y),s,fontname=font,fontsize=size*PT,color=rgb(c))

def aux(pg,a,b,c=BLUE):
    line(pg,[a,b],c,.24,"[9 5] 0" if c==BLUE else "[2 4] 0")

def draw_board(doc,i):
    pg=page(doc,900,500)
    for p in boards[i].values():
        line(pg,p.exterior.coords)
    if i<2:
        def ab(x,y):
            return (x,500-y if i else y)
        def w(x,y):
            return ab(x-370,10+y)
        for x,y,X,Y,_ in HINGES_RIGHT:
            aux(pg,w(x,y),w(X,Y),ORANGE)
        aux(pg,ab(73,310),ab(73,478),ORANGE)
        for a,b,k in guides:
            seg=LineString([a,b]).intersection(wing)
            aux(pg,w(*seg.coords[0]),w(*seg.coords[-1]))
        for x,y,t in [(128,58,"W   /   "+("B" if i else "A")),(322,370,"G1"),
                      (140,90,"G2"),(540,238,"G3"),(380,130,"F   207"),
                      (164,27,"J0    /    705"),(95,451,"F   /   270 x 168"),
                      (20,225,"T1   /   100 x 40"),(20,273,"T2   /   100 x 40"),
                      (422,300,"AIL"),(601,250,"ELE"),(30,402,"RUD"),
                      (510,60,"W   /   X >")]:
            if t:
                label(pg,*ab(x,y),t,4,TEAL,True)
        label(pg,*ab(330,470),"PP5   /   R2        "+("B    MIRROR" if i else "A    FLIP FOR B")+"        900 x 500 mm",5,GREY,True)
    else:
        aux(pg,at_nose(0,0),at_nose(455,0))
        for a,b,k in guides:
            if k not in ("S","G2"):
                continue
            seg=LineString([a,b]).intersection(front)
            for sign in (-1,1):
                aux(pg,*[at_nose(x,y*sign) for x,y in seg.coords])
        label(pg,778,279,"N",6,TEAL,True)
        label(pg,775,458,"J1",4,TEAL)
        for k,p in C.items():
            if k=="N":
                continue
            x,y,X,Y=p.bounds
            desc=f"{k}   /   {X-x:.0f} x {Y-y:.0f}"
            label(pg,x+7,y+(Y-y)*.57,desc,4,TEAL,True)
            if X-x>500:
                for dx in [255,478]:
                    label(pg,x+dx,y+(Y-y)*.57,desc,3.7,GREY)
        label(pg,668,482,"C    /    PP5    R2",4,GREY,True)

def heading(pg,n,title,sub):
    frame(pg,12,12,3,14,TEAL,0,TEAL)
    label(pg,20,19,title,6.8)
    label(pg,20,26,sub,3.25,GREY)
    label(pg,234,18,"SU-27    /    TWIN",4.5,TEAL,True)
    label(pg,234,25,f"PP5     R2     /     {n:02d}",3.4,GREY,True)
    line(pg,[(12,32),(285,32)],TEAL,.45)

def intro(doc):
    pg=page(doc)
    heading(pg,1,"先校准，再拼纸","900 × 500 × 5 mm 魔术板    /    机长 1160 mm    /    翼展 900 mm    /    原型试装版")
    frame(pg,16,45,100,100)
    for j in range(1,10):
        L=5 if j==5 else 2
        line(pg,[(16+10*j,45),(16+10*j,45+L)])
        line(pg,[(16,45+10*j),(16+L,45+10*j)])
    label(pg,36,94,"100 x 100",9,TEAL,True)
    label(pg,32,105,"横竖分别量，取线中心距",4.2)
    label(pg,16,155,"两边各为 100 mm，建议误差不超过 0.5 mm。",3.55)
    for j,(a,b,c) in enumerate([
        ("01    只试打本页","选 A4 横向、单面、实际大小 100%。","关闭适合纸张、缩放、无边距放大和多页合一。"),
        ("02    先拼 A，再翻面描 B","第 3 至 11 页，按 3 行 × 3 列拼成 A。","沿长边上下翻转整张纸样描 B，左右各一件。"),
        ("03    拼 C，整张 D 留作备用","第 12 至 23 页，按 3 行 × 4 列拼成 C。","页码先从左到右，再从上到下。不要拼到 A 上。"),
        ("04    对准十字，别按纸边对接","相邻页重叠 12 mm，沿十字中心裁掉一侧白边。","透光对齐两枚十字和轮廓，贴纸背。复量长边。")]):
        y=44+j*30
        label(pg,132,y,a,4.6,TEAL)
        label(pg,132,y+8,b,3.8)
        label(pg,132,y+15,c,3.8)
    frame(pg,12,168,273,28,PALE,0,PALE)
    for x,c,d,t in [(18,INK,None,"黑实线   切外轮廓"),(104,BLUE,"[9 5] 0","蓝长虚线   只描定位"),(193,ORANGE,"[2 4] 0","橙点线   舵面轴线")]:
        line(pg,[(x,177),(x+18,177)],c,.5,d)
        label(pg,x+22,178.5,t,3.8)
    label(pg,18,189,"灰十字只用于拼纸。先切试片，验证胶与板材相容。孔槽、舵面和电机座在实物试装后另做。",3.8)
    pg=page(doc)
    heading(pg,2,"三板排样与接缝","本页为缩略图，请勿按本页切板。板面左上角为原点，向右为 U，向下为 V，单位 mm。")
    for i,(x,name) in enumerate([(13,"A    左翼身"),(107,"B    右翼身"),(201,"C    机头及附件")]):
        label(pg,x,41,name,4,TEAL)
        frame(pg,x,46,81,45,GREY,.2)
        for k,p in boards[i].items():
            line(pg,[(x+.09*u,46+.09*v) for u,v in p.exterior.coords],INK,.23,
                 fill=PALE if k in ("W","N") else SOFT)
        label(pg,x,98,["W + F + T1 + T2","W + F + T1 + T2","N + D1-6 + S1-2 + H + K + E1-2"][i],3.2,GREY)
    line(pg,[(12,104),(285,104)],GREY,.2)
    def small(x,y):
        return 15+x*.09,151+y*.09
    for p,fill in [(nose,PALE),(wing,SOFT),(mirror(wing),SOFT)]:
        line(pg,[small(*a) for a in p.exterior.coords],INK,.28,fill=fill)
    for s in (1,-1):
        line(pg,[small(x,s*y) for x,y in joint],ORANGE,.55)
        line(pg,[small(330,s*85),small(1040,s*85)],BLUE,.3)
    line(pg,[small(455,0),small(1160,0)],ORANGE,.55)
    line(pg,[small(680,-400),small(680,400)],BLUE,.45)
    for x,y,t in [(39,153,"N"),(66,135,"B"),(66,171,"A"),(96,150,"J0"),(49,137,"J1")]:
        label(pg,x,y,t,3.6,INK,True)
    label(pg,13,196,"俯视，机头朝左。橙色为板缝，蓝色为跨缝杆。",3.45)
    for j,(t,desc) in enumerate([
        ("J0    左右翼身先合拢","对齐中线直边 705 mm，尾尖齐平。不要把纸张重叠量带入板缝。"),
        ("J1    机头后伸段嵌入","两肩在机头后 380 mm，中央伸到 455 mm。板边平接，禁止叠板。"),
        ("G1 / G2    整根跨过板缝","横杆 800 mm 跨中缝，纵杆 710 mm 各一根跨两肩。交叉处不叠开槽。"),
        ("试装    暂不装桨","先试胶、查翘曲、称重。按拼接说明核对舵面、动力座及桨盘间隙。")]):
        label(pg,129,116+j*21,t,4.2,TEAL)
        label(pg,129,124+j*21,desc,3.48)
    label(pg,129,195,"D 板保留整张。先看第 24 页试装步骤和同目录 README.md。",3.45,GREY)

def steps(doc):
    pg=page(doc)
    heading(pg,24,"试装顺序    /    先验证接头","左图为机头接缝放大示意，右图为机腹进气道截面。示意图不用于描板。长度单位 mm。")
    def zoom(x,y):
        return 40+.315*(x-380),85+.315*y
    for s in (1,-1):
        line(pg,[zoom(300,s*81),zoom(380,s*edge),zoom(440,s*139.56)],INK,.35)
        line(pg,[zoom(x,y*s) for x,y in joint],ORANGE,.75)
        line(pg,[zoom(330,85*s),zoom(550,85*s)],BLUE,.5)
    line(pg,[zoom(455,0),zoom(550,0)],ORANGE,.75)
    label(pg,22,87,"N",5,TEAL,True)
    label(pg,72,82,"J0",4,ORANGE,True)
    label(pg,48,64,"J1",4,ORANGE,True)
    label(pg,80,55,"G2",4,BLUE,True)
    label(pg,68,97,"455 / 30",3.5)
    label(pg,42,109,"380 / 60",3.5)
    label(pg,13,138,"标注为 X / 离中线距离。上下对称。",3.5,GREY)
    for i,t in enumerate(["01    两对 T 试片先做对接，比较胶合与双面贴带。","       等完全固化，再检查剥离和弯曲。","02    平台试拼 J0，再推入 N。对准两肩和尾尖。","       验证翼尖对称，确认无翘曲后再胶合。","03    20 mm 纤维胶带居中跨缝，上下贴合。","       预留加强杆及壁板胶位，交叉处不开双槽。"]):
        label(pg,110,45+i*8,t,3.55)
    frame(pg,231,45,48,5,INK,.3,SOFT)
    for x in (231,274):
        frame(pg,x,50,5,43,INK,.3,PALE)
    frame(pg,231,93,48,5,INK,.3,PALE)
    label(pg,242,71,"38 x 43",4.1,TEAL,True)
    label(pg,231,105,"D1 + D2 + D5",3.5,TEAL,True)
    for i,t in enumerate(["04    座舱两壁净距 58，前高 52，后高 25。H 留作活动盖，K 盖后段。","05    两条进气道从 X410 到 1040，中心距 190。底板在侧壁下方。","06    垂尾只固定前 207，后 63 留给方向舵。按实物检查全舵量。","07    预留电池固定、走线和散热空间。记录重量，重新核算重心。"]):
        label(pg,110,114+i*8,t,3.55)
    frame(pg,12,151,273,45,"FFF1E3",0,"FFF1E3")
    label(pg,18,161,"断电检查    /    电机座先不钻孔",4.6,ORANGE)
    for i,t in enumerate(["两侧电机轴各离中线 95。用直径 152.4 mm 的纸圆盘模拟桨盘，内缘只离中线 18.8 mm。","按实际桨夹位置检查尾锥、舵面、线材和板材弯曲后的间隙。余量不足时，暂停装桨并调整尾部。","这些纸样只验证排版几何。接头、动力座、重心和操控仍需实测。成人用刀，联调拆桨，首飞请有经验的飞手把关。"]):
        label(pg,18,171+8*i,t,3.65)


def tile(doc,masters,i):
    # Same 12 mm overlap in both axes. Each cross has identical coordinates on adjacent pages.
    cols,dx,u0 = (3,260,0) if i==0 else (4,220,-6)
    dy,v0 = 164,-2
    name = "A" if i==0 else "C"
    w,h = dx+12,dy+12
    coverage=[]
    for r in range(3):
        for c in range(cols):
            u,v=u0+c*dx,v0+r*dy
            pg=page(doc)
            x0,y0=(297-w)/2,17
            src=rect(u,v,w,h) & masters[i].rect
            dst=src+((x0-u)*PT,(y0-v)*PT,(x0-u)*PT,(y0-v)*PT)
            pg.show_pdf_page(dst,masters,i,clip=src,keep_proportion=False)
            coverage.append(box(u,v,u+w,v+h))
            label(pg,x0,11.8,f"{name}    /    R{r+1}   C{c+1}",4.3,TEAL,True)
            label(pg,x0+50,11.8,"FLIP FOR B" if not i else "SINGLE SET",3.4,GREY,True)
            label(pg,x0+w-103,11.8,f"SU-27  /  PP5  R2       1:1     100%       {len(doc):02d}   /   24",3.45,GREY,True)
            for x in (x0+6,x0+w-6):
                for y in (y0+6,y0+h-6):
                    line(pg,[(x-3,y),(x+3,y)],GREY,.19)
                    line(pg,[(x,y-3),(x,y+3)],GREY,.19)
                    pg.draw_circle(point(x,y),1.6*PT,color=rgb(GREY),width=.16*PT)
            label(pg,x0,200,f"U {u+6:03d}    V {v+6:03d}    /    mm      +      {dx} x {dy}     /     12 mm overlap",3.2,GREY)
            x=x0+w-100
            line(pg,[(x,199),(x+100,199)],TEAL,.25)
            for k in range(11):
                line(pg,[(x+k*10,197),(x+k*10,200)],TEAL,.22)
            label(pg,x-19,200,"100 mm",3.2,TEAL)
    assert union_all(coverage).covers(union_all(list(boards[i].values())).buffer(.5))

def save(doc,suffix,count,w,h):
    path=ROOT/f"Su27-PP5-{suffix}.pdf"
    doc.subset_fonts()
    doc.save(path,garbage=4,deflate=True,no_new_id=True)
    with fitz.open(path) as out:
        assert len(out)==count
        if count==24:
            out[1].get_pixmap(matrix=fitz.Matrix(2,2)).save(ROOT / "Su27-PP5-map.png")
        for p in out:
            assert abs(p.rect.width/PT-w)<.001 and abs(p.rect.height/PT-h)<.001
            if count==24 and 2<=p.number<23:
                # Read the exported tile placement and clipping box back in PDF coordinates.
                ref=p.get_xobjects()[0][0]
                def vector(key):
                    return [float(n) for n in out.xref_get_key(ref,key)[1].strip("[]").split()]
                a,b,c,d,tx,ty=vector("Matrix")
                assert (a,b,c,d)==(1,0,0,1)
                if p.number<11:
                    r,col=divmod(p.number-2,3)
                    u,tile_width=260*col,272
                else:
                    r,col=divmod(p.number-11,4)
                    u,tile_width=220*col-6,232
                v=164*r-2
                assert abs(tx/PT-((297-tile_width)/2-u))<.001 and abs(ty/PT-(v-307))<.001
                expected=[max(0,u),max(0,500-v-176),min(900,u+tile_width),min(500,500-v)]
                assert all(abs(t/PT-e)<.001 for t,e in zip(vector("BBox"),expected))
                assert any(abs(d["rect"].width/PT-100)<.01 and d["rect"].height<.01
                           for d in p.get_drawings())
        if count==24:
            assert any(abs(d["rect"].width/PT-100)<.01 and abs(d["rect"].height/PT-100)<.01
                       for d in out[0].get_drawings())
    print(path.name,count,"pages",w,h)

if __name__=="__main__":
    validate()
    masters=fitz.open()
    for i in range(3):
        draw_board(masters,i)
    doc=fitz.open()
    intro(doc)
    for i in (0,2):
        tile(doc,masters,i)
    steps(doc)
    save(doc,"A4",24,297,210)
    save(masters,"900x500",3,900,500)
