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
def generate():
    make.font=font
    doc=fitz.open()
    a=Art(doc)
    t=a.text
    a.rec(12,9,2,14,None,fill=GREEN)
    t(18,15,'极简版  /  3 张椴木板切 11 片',6.4,NAVY,True)
    t(18,22,'仅用这张图。图上规格为横 × 纵 × 厚，单位 mm。按 100 × 50 足尺板、厚 3 试排。',3.15,SLATE)
    t(285,15,'DD01   /   纸燕 840     ·     LITE 11      /      1:1',3.65,GREEN,True,1)
    t(285,22,'A4 横向    /    实际大小 100%    /    禁用适应页面',3.2,SLATE,True,1)
    a.line(12,26,285,26,LIGHT)
    cuts=layout()
    instructions=[
        ['01   /   机头共用     ·     3 片','从左量 50 取 P0，余料从上量 16 取 UL、UR。','防火墙用满板宽。上沿画记号，背面写朝向。','轴心距上 22、左右各 25。此处只定位，不当钻孔点。','拿实际十字架转印，孔距、螺纹与线束护圈另核。'],
        ['02   /   左翼     ·     4 片','先取左侧整条宽 60，再分成 27 与 19。','右料从上取 QL，随后横取 JL。留料侧保净尺寸。','JL 在纸面旋转了 90°。装机时沿 X 长 11.5，向外宽 30。','写好 L。V、Q 是跨杆承力盖片，不能省。'],
        ['03   /   右翼     ·     4 片','沿用第 2 张切法，切完先写 R，左右成对复量。','两块上侧片 P 要立装，沿 X 长 60，高 19，底仅宽 3。','两侧木件都要试贴同批 Ø3 碳杆，接头不能翘空。','三张板已够，另外三张留作试胶和备用。']]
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
    doc.set_metadata({'title':'DD01 Lite · 11 片椴木 1:1 切割图'})
    doc.xref_set_key(doc.pdf_catalog(),'ViewerPreferences','<</PrintScaling/None/Duplex/Simplex>>')
    doc.save(out/'DD01-Lite-wood.pdf',deflate=True,garbage=4)
    a.page.get_pixmap(matrix=fitz.Matrix(2,2)).save(out/'DD01-Lite-wood.png')
    doc.close()
if __name__=='__main__':
    generate()
