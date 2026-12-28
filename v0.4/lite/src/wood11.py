"""Lite stock map from F1 part dimensions. All coordinates use millimetres."""
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import io
import sys
import fitz
from fontTools import subset
from fontTools.ttLib import TTFont
out=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(out.parent/'print/src'))
import make
from make import Art,NAVY,GREEN,PALE,CREAM,SLATE,BLUE,LIGHT,RED,CUT
from wood_nest import Cut,split,sizes

@lru_cache(None)
def font(bold):
    chars=Path(__file__).read_text()+"0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    face=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if bold else 'Regular')+'.ttc',fontNumber=2)
    ss=subset.Subsetter(options=subset.Options(retain_gids=True))
    ss.populate(text=chars)
    ss.subset(face)
    buff=io.BytesIO()
    face.save(buff)
    return fitz.Font(fontbuffer=buff.getvalue())

def layout():
    res=[Cut(1,'P0',0,0),Cut(1,'UL',52,0),Cut(1,'UR',52,18)]
    for i,s in enumerate('LR',2):
        res.extend([Cut(i,'V'+s,0,0),Cut(i,'P'+s,0,29),Cut(i,'Q'+s,62,0),Cut(i,'J'+s,62,32,True)])
    assert len(res)==len(set(r.code for r in res))==11
    assert sum(c.wh[0]*c.wh[1] for c in res)==11710
    for i in [1,2,3]:
        items=[r for r in res if r.board==i]
        assert split(items,2)
        for c in items:
            assert c.u+c.wh[0]<=100 and c.v+c.wh[1]<=50
        for a,b in combinations(items,2):
            assert max(a.u-b.u-b.wh[0],b.u-a.u-a.wh[0],a.v-b.v-b.wh[1],b.v-a.v-a.wh[1])>=2
    return res

ids=dict(P0='05',PL='11',PR='12',UL='13',UR='14',VL='15',VR='16',JL='19',JR='20',QL='21',QR='22')
names=dict(P0='防火墙',U='翼下承座',P='上侧片',V='下盖片',J='后垫块',Q='后盖片')
def seat_layout():
    # Two strips of seven M pieces. F pieces split by columns on the right.
    stock=[Cut(4,'M'+str(j+1),10*(j%7),20*(j//7)) for j in range(14)]
    stock+=[Cut(4,'F'+str(j+1),70+10*(j//4),8*(j%4)) for j in range(12)]
    assert split(stock,2)
    for c in stock:
        assert c.u+c.wh[0]<=100 and c.v+c.wh[1]<=50
    for a,b in combinations(stock,2):
        assert max(a.u-b.u-b.wh[0],b.u-a.u-a.wh[0],a.v-b.v-b.wh[1],b.v-a.v-a.wh[1])>=2
    return stock

def seats(doc):
    a=Art(doc)
    t=a.text
    a.rec(12,9,2,14,None,fill=GREEN)
    t(18,15,'02     第 4 张板    /    双耳舵机木座试件',6.3,NAVY,True)
    t(18,22,'先用实物核尺寸。每台 7 片 M、6 片 F。板厚按 3，图中外框为单张 100 × 50。',3.5,SLATE)
    t(285,15,'DD01    /    B    ·    1:1     /    mm',4,GREEN,True,1)
    t(285,22,'A4 横向    /    实际大小 100%',3.4,SLATE,True,1)
    a.line(12,26,285,26,LIGHT)
    a.rec(12,34,100,50,SLATE,.18,[1,.7],fill='F8FAFC')
    for c in seat_layout():
        x,y=12+c.u,34+c.v
        w,h=c.wh
        left=int(c.code[1:])<=(7 if c.code[0]=='M' else 6)
        a.rec(x,y,w,h,CUT,.18,fill=PALE if left else CREAM)
        t(x+w/2,y+h/2+.96,c.code,2.7,GREEN if left else RED,True,.5,7)
    t(12,91,'左座 02   M1–7、F1–6',3.57,GREEN,True)
    t(112,91,'右座 03   M8–14、F7–12',3.57,RED,True,1)
    a.rec(120,34,165,9,None,fill=NAVY)
    t(124,40.4,'木件总数 37 片    /    第 1 页 11 片，本页 26 片',3.8,'FFFFFF',True)
    for i,txt in enumerate(['M   8 × 18 × 3，共 14 片。F   8 × 6 × 3，共 12 片。8 沿 X，18 或 6 沿翼展。','先按实物夹出一套。用废料试锯，切缝加修边不超过 2，先切条后分段。','前座下方两脚各叠 3 片 F，上跨 2 片 M。后座叠 5 片 M。两座高度相同。','左座 M1、2 跨顶，M3–7 在后。右座 M8、9 跨顶，M10–14 在后。','F1–3 和 F4–6 分两脚，另一侧用 F7–9 和 F10–12。先核实再下料。']):
        t(124,52+i*9.3,txt,3.6,RED if i==1 else NAVY,i==1,0,157)
    a.line(12,98,285,98,LIGHT)
    t(12,108,'前座正视    /    放大 3 倍',4,NAVY,True)
    for j in range(3):
        for x in (18,54): a.rec(x,154-j*9,18,9,NAVY,.25,fill=CREAM)
    for j in range(2):a.rec(18,118+j*9,54,9,NAVY,.25,fill=PALE)
    t(45,124,'M   18 宽',3.5,GREEN,True,.5)
    t(45,133,'M',3.5,GREEN,True,.5)
    for x in (27,63): t(x,151,'3 × F',3.55,RED,True,.5)
    t(45,147,'过线口',3,GREEN,True,.5)
    t(45,154,'6 × 9',3,GREEN,True,.5)
    t(45,171,'禁胶，线束要能抽出',3.7,RED,True,.5)
    for i,txt in enumerate(['装配前必须核对    /    例值不作钻孔依据','量耳下高 H、耳厚 e、两孔中心距、机壳长度和板厚 t。所列试件适用 H 约 14、t 约 3。','示例耳下净隙为 5t − H ≈ 1。壳长 23，两座内距 24。底不顶翼，侧不夹壳，两耳同时落平。','示例耳孔距 28。孔心距木块内边仅 2，按实物核对孔径、木纹与边距，另做同批试件。','前耳钉入木量约为头下长度减耳厚和垫厚，必须小于顶两层实厚并留余量，防止刺线。','只用环氧 AB 胶粘木片。底脚用试过的泡沫胶粘裸 PP。机壳、线和螺钉不涂胶。','两侧都要试穿插头与复拆。耳孔边距不足、木座劈裂或拔松，停下改座，不能直接上机。']):
        t(85,108+i*10.5,txt,4.2 if i==0 else 3.62,GREEN if not i else RED if i in [3,6] else NAVY,i in [0,3,6],0,199)
    a.line(12,187,285,187,LIGHT)
    t(12,199,'先量 50 标尺。六张中试排四张，另两张先留给试胶、夹持和返工。勿徒手夹持小片钻锯。',3.62,NAVY,True)
    t(230,199,'50',3.25,GREEN,True,1)
    a.ruler(234,199)
    return a

def generate():
    make.font=font
    doc=fitz.open()
    a=Art(doc)
    t=a.text
    a.rec(12,9,2,14,None,fill=GREEN)
    t(18,15,'01    主体 11 片   /   另见下页 26 片',6.4,NAVY,True)
    t(18,22,'主体下料。图上规格为横 × 纵 × 厚，单位 mm。按 100 × 50 足尺板、厚 3 试排。',3.15,SLATE)
    t(285,15,'DD01   /   纸燕 840     ·     修订 B      /      1:1',3.65,GREEN,True,1)
    t(285,22,'A4 横向    /    实际大小 100%    /    禁用适应页面',3.2,SLATE,True,1)
    a.line(12,26,285,26,LIGHT)
    cuts=layout()
    instructions=[
        ['01   /   机头共用     ·     3 片','从左量 50 取 P0，余料从上量 16 取 UL、UR。','防火墙用满板宽。上沿画记号，背面写朝向。','轴心距上 22、左右各 25。此处只定位，不当钻孔点。','拿实际十字架转印，孔距、螺纹与线束护圈另核。'],
        ['02   /   左翼     ·     4 片','先取左侧整条宽 60，再分成 27 与 19。','右料从上取 QL，随后横取 JL。留料侧保净尺寸。','JL 在纸面旋转了 90°。装机时沿 X 长 11.5，向外宽 30。','写好 L。V、Q 是跨杆承力盖片，不能省。'],
        ['03   /   右翼     ·     4 片','沿用第 2 张切法，切完先写 R，左右成对复量。','两块上侧片 P 要立装，沿 X 长 60，高 19，底仅宽 3。','两侧木件都要试贴同批 Ø3 碳杆，接头不能翘空。','主体用三张。舵机座另用第 4 张，见下页。']]
    for i,lines in enumerate(instructions,1):
        y=30+(i-1)*55
        a.rec(12,y,100,50,SLATE,.18,[1,.7],fill='F8FAFC')
        for c in [r for r in cuts if r.board==i]:
            x,v=12+c.u,y+c.v
            w,h=c.wh
            k=c.code
            a.rec(x,v,w,h,CUT,.19,fill=CREAM if k[0]=='J' else PALE)
            label=ids[k]+' '+k+' '+names['P0' if k=='P0' else k[0]]
            t(x+w/2,v+h/2-.5 if k[0]=='J' else v+h/2-1,label,3.8,GREEN,True,.5,limit=w-2)
            t(x+w/2,v+h/2+(3.65 if k[0]=='J' else 4.8),f'{w:g}×{h:g}×3',3.4,NAVY,True,.5,limit=w-2)
            if k=='P0':
                t(x+25,v+38,'实物转印孔位',3.1,RED,True,.5)
        a.rec(120,y,165,9.2,None,fill=NAVY if i==1 else GREEN)
        t(124,y+6.4,lines[0],3.85,'FFFFFF',True)
        for j,ln in enumerate(lines[1:]):
            t(123,y+17+j*9.2,ln,3.55,RED if j==2 else NAVY,j==2,limit=158)
    a.line(12,193,285,193,LIGHT)
    t(12,199.2,'先量右侧 50 标尺。相邻件只预留一道 2，含切缝与修边。黑线为净边，成人夹稳后切。',3.18,NAVY,True,limit=207)
    t(230,199.2,'50',3.25,GREEN,True,1)
    a.ruler(234,199)
    more=seats(doc)
    doc.set_metadata({'title':'DD01 B · 主体与舵机座 37 片切割图'})
    doc.xref_set_key(doc.pdf_catalog(),'ViewerPreferences','<</PrintScaling/None/Duplex/Simplex>>')
    doc.save(out/'DD01-Lite-wood.pdf',deflate=True,garbage=4)
    doc[0].get_pixmap(matrix=fitz.Matrix(2,2)).save(out/'DD01-Lite-wood.png')
    doc[1].get_pixmap(matrix=fitz.Matrix(2,2)).save(out/'DD01-Lite-seat.png')
    doc.close()
if __name__=='__main__':
    generate()
