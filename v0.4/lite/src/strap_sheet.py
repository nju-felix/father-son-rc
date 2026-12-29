"""One A4 workshop insert for B step 5.1. No change to the uncut A wing in the GLB.
Build next to bay.py with python strap_sheet.py. Only the top view is at 1:1.
"""
import math, io, json
from functools import lru_cache
from pathlib import Path
import fitz
import numpy as np
import bay
from bay import (root, M, ink, teal, grey, line, white, pale, mint, blue,
                 ice, wood, amb, cream, orange, red, rose, purple, foam, rect,
                 path, ln, box, dot, tx, mid, end, arrow, dim, qr)

stem='DD01-Lite-straps'
origin=(60,54)
rows=(120,166)
D=20
L,W=12,2
orangeRed='D94E19'
gold='FFBE63'

@lru_cache(None)
def typeface(bold):
    f=bay.TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if bold else 'Regular')+'.ttc',fontNumber=2)
    subset=bay.subset.Subsetter(options=bay.subset.Options(retain_gids=True))
    subset.populate(text=Path(__file__).read_text()+'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')
    subset.subset(f)
    buf=io.BytesIO();f.save(buf)
    return fitz.Font(fontbuffer=buf.getvalue())

def audit_model():
    # Read the rectangular sections of the teaching belts. Positive GLB Z is aircraft left.
    b=(root/'DD01-Lite.glb').read_bytes()
    offset=20+int.from_bytes(b[12:16],'little')
    data=json.loads(b[20:offset]); idx={n['name']:n for n in data['nodes']}
    def vertices(k):
        n=idx[k]
        assert not any(q in n for q in ('rotation','matrix','scale'))
        m=data['meshes'][n['mesh']]['primitives'][0]
        a=data['accessors'][m['attributes']['POSITION']]
        v=data['bufferViews'][a['bufferView']]
        at=offset+8+v.get('byteOffset',0)+a.get('byteOffset',0)
        assert a['componentType']==5126 and v.get('byteStride',12)==12
        xyz=np.frombuffer(b,dtype='<f4',count=a['count']*3,offset=at).reshape((-1,3))
        return np.round(1000*(xyz+np.asarray(n.get('translation',[0,0,0]))),3)
    assert np.max(vertices('A')[:,1])-np.min(vertices('A')[:,1])==5
    assert np.isclose(abs(vertices('BAT')[:,2]).max(),17.5)
    assert abs(vertices('SL')[:,2]).min()==abs(vertices('SR')[:,2]).min()==24
    assert (D-W/2-17.5,24-D-W/2)==(1.5,3)
    assert abs(vertices('GL')[:,2]).max()==abs(vertices('GR')[:,2]).max()==7.5
    assert abs(vertices('B1')[:,2]).max()==12
    for j,X in enumerate(rows):
        v=vertices('loop'+str(j))
        assert (v[:,0].min(),v[:,0].max())==(X-5,X+5)
        for sign in [1,-1]:
            side=sign*v[(v[:,1]>2.5)&(v[:,1]<4)&(sign*v[:,2]>0),2]
            assert np.allclose([side.min(),side.max()],[D-.5,D+.5])
        for k in ['YL','YR']:
            # Conservative AABB check for the diagonals where they cross each row.
            rod=vertices(k)
            assert np.min(abs(rod[:,2])-(rod[:,0]-45)*284/268)>16
            assert 16+(X-L/2-45)*284/268>D+W/2
    assert rows[0]-L/2>vertices('XT60')[:,0].max()
    assert rows[1]+L/2<vertices('BAT')[:,0].max()
    assert L-W>=10 and W>1
    print('Matched 10 mm bands, 1 mm side section, A, sidewalls, battery, XT60, reinforcements and diagonals.')

def capsule(cx,cy,k):
    # Round ends tangent to parallel sides. L is the overall length, not the straight run.
    r=k*W/2; straight=k*(L-W)/2
    pts=[]
    for a,b in [(-1,180),(1,0)]:
        for j in range(25):
            t=math.radians(b+180*j/24)
            pts.append((cx+r*math.cos(t),cy+a*straight+r*math.sin(t)))
    path(pts,orangeRed,.22 if k==1 else .42,cream,close=True)

def tag(x,y,n,col=ink,r=3.36):
    dot(x,y,r,col);mid(x,y+1.27,str(n),3.52,white)

def sub(x,y,n,t):
    box(x,y-4.6,7.2,6.65,teal)
    mid(x+3.6,y+.04,n,3.52,white)
    tx(x+9.7,y+.25,t,4.32,ink,True)

def top():
    cx,cy=origin
    sub(10,42,'A','主翼上表面   /   1:1 对位')
    end(110,42,'机头朝上',3.7,teal)
    ln(114.5,38.5,114.5,244,line,.28)
    box(cx-29,cy,58,190,'FAFCFD')
    for x in [cx-29,cx+24]:
        box(x,cy,5,190,foam)
        for y in range(cy+5,cy+190,5):ln(x,y,x+5,y-5,'B2C8D0',.16)
        box(x,cy,5,190,None,grey,.23)
    # Nose datum from A. Stop the outline just after the straight 80 mm front edge.
    path([(10,cy+10*320/380),(cx-40,cy),(cx+40,cy),(110,cy+10*320/380)],ink,.52)
    dim(cx-40,cx+40,50,'主翼鼻端 80',ink)
    for a,b in [(52,57),(62.4,65.2),(70.7,85.5),(91.2,95.4),(107.5,112.3),(118,124)]:
        ln(cx,a,cx,b,teal,.24,True)
    dot(cx,cy,.95,teal)
    mid(cx,61.2,'X0   鼻端中点',3.76,teal)
    mid(20,71,'飞机左',3.7,grey)
    mid(100,71,'飞机右',3.7,grey)
    mid(cx,69.5,'沿中线向后量',3.64,grey)
    arrow([(cx,73),(cx,82)],teal,.48)
    # Inset dimension foil, ahead of the battery for readability.
    dim(cx-24,cx+24,90,'舱内净宽 48')
    mid(cx,100,'灰纹为舱壁胶面',3.51,grey)
    mid(cx,106,'两侧各宽 5，勿切',3.51,grey)
    tx(16,95,'左舱壁',3.33,grey,True);tx(16,100,'SL',3.35,grey,True)
    arrow([(25.5,96),(32,96)],grey,.36)
    end(110,95,'右舱壁',3.33,grey);end(110,100,'SR',3.35,grey)
    arrow([(97,96),(88,96)],grey,.36)
    box(cx-17.5,cy+76,35,106,ice,blue,.34,True)
    box(cx-12.5,cy+70,25,120,mint,None)
    for x in [cx-12.5,cx+12.5]:ln(x,cy+70,x,244,teal,.28,True)
    ln(cx-12.5,cy+70,cx+12.5,cy+70,teal,.28,True)
    ln(cx-17.5,cy+76,cx+17.5,cy+76,blue,.32,True)
    ln(cx-17.5,cy+182,cx+17.5,cy+182,blue,.32,True)
    for a,b in [(124,132.5),(137.2,140),(145,157.1),(163,168.4),(179.6,186.7),(192.5,194.2),(199.5,202.4),(207.6,214.3),(226,244)]:
        ln(cx,a,cx,b,teal,.23,True)
    mid(cx,116.3,'中线',3.43,teal)
    mid(cx,136.3,'蓝框为电池',3.43,blue)
    # Four centre locations and a dimension chain in the same reference frame.
    for j,X in enumerate(rows):
        y=cy+X
        box(cx-19,y-5,38,10,'FFE8CC')
        for s in (-1,1):
            ln(cx+22.5*s,y,cx+16.4*s,y,amb,.23,True)
        for n,sign in enumerate((-1,1)):
            x=cx+sign*D
            capsule(x,y,1)
            ln(x-2.1,y,x+2.1,y,red,.23)
            ln(x,y-1.3,x,y+1.3,red,.19)
            tag(cx+sign*13.2,y,2*j+n+1,amb)
        mid(cx,y+1.3,('73 前带' if not j else '76 后带'),3.57,amb)
        ln(13,y,cx-D-2.1,y,grey,.25)
        tx(10,y-2.2,'X'+str(X),4.33,ink,True)
        tx(10,y+5.3,('X%d–%d'%(X-6,X+6)),3.4,amb,True)
        ln(cx+D+2.1,y,100,y,grey,.24)
    ln(98,cy+120,98,cy+166,grey,.28)
    for y in [cy+120,cy+166]:ln(96,y+1.7,100,y-1.7,ink,.35)
    box(90,190,20,15,white)
    mid(100,195.3,'孔心距',3.4,grey)
    mid(100,202,'46',4.88,ink)
    for x in (cx-D,cx+D):ln(x,144,x,166.4,grey,.24,True)
    for a,b in [(cx-D,cx),(cx,cx+D)]:dim(a,b,152,'20',ink)
    dim(cx-D,cx+D,145,'孔心间距 40',ink)
    mid(cx,161.5,'左下穿   /   右上返',3.36,amb,33)
    mid(cx,191,'47 电池',3.94,blue)
    dot(cx,cy+129,.76,blue)
    ln(30,cy+129,cx,cy+129,blue,.22,True)
    end(29,cy+130.25,'X129',3.37,blue)
    mid(cx,198,'宽 35 试摆',3.37,blue)
    mid(cx,206.4,'毛面宽 25',3.51,teal)
    end(29,131,'X76',3.38,blue);ln(30,130,42,130,blue,.22)
    end(29,237,'X182',3.38,blue);ln(30,236,42,236,blue,.22)
    tx(16,115,'校准尺',3.33,ink,True)
    tx(16,120,'50 mm',3.33,teal,True)
    # Independent 50 mm bar running in X.
    ln(10,77,10,127,ink,.33)
    for j in range(6):ln(10,77+10*j,10+(4 if j in [0,5] else 2.2),77+10*j,ink,.32)

def detail():
    sub(119,42,'B','单孔放大   /   先试边料')
    x=131;y=72
    capsule(x,y,3)
    ln(x-4.8,y,x+4.8,y,red,.26,True)
    ln(x,y-19.5,x,y+19.5,red,.19,True)
    dim(x-3,x+3,51,'2',ink)
    for Y in [54,90]:ln(121,Y,131,Y,grey,.25)
    ln(122.5,54,122.5,90,grey,.26)
    box(118.2,68.5,8.2,7,white);mid(122.3,73.4,'12',3.78,ink)
    tx(140,54.6,'12 × 2 mm',5.91,amb,True)
    tx(140,62.2,'两端 R1，含圆头总长 12',3.61,ink,True,w=60)
    tx(140,69.2,'长边顺机头到机尾方向。',3.68,grey)
    tx(140,76.1,'只穿软带尾，扣具留舱内。',3.58,grey)
    tx(140,83.3,'孔内沿距中线 19，外沿 21。',3.61,ink,True,w=60)
    tx(140,90.3,'距电池约 1.5，距舱壁约 3。',3.61,ink,True,w=60)
    ln(119,95.5,200,95.5,line)
    sub(119,104,'C','穿带剖面   /   从机尾向前看')
    mid(160,113,'前带 1 下穿、2 上返    ·    后带 3 下穿、4 上返',3.52,amb,81)
    x0=159.5;z0=157;k=.78
    X=lambda v:x0+v*k;Z=lambda v:z0-v*k
    for d in [-29,24]:box(X(d),Z(43),5*k,43*k,foam,grey)
    for d,w in [(-50,29),(-19,38),(21,29)]:
        box(X(d),Z(0),w*k,5*k,foam,grey)
    box(X(-12.5),Z(1.5),25*k,1.5*k,teal)
    box(X(-17.5),Z(28.5),35*k,27*k,ice,blue)
    mid(x0,147.7,'电池',4.04,blue)
    box(X(-2.5),Z(-5),5*k,68.5*k,foam,grey)
    for d in [-7.5,2.5]:box(X(d),Z(-5),5*k,24*k,pale,grey)
    box(X(-12),Z(-73.5),24*k,5*k,foam,grey)
    box(X(-10),Z(-78.5),20*k,.56,teal)
    belt=[(0,30),(-20,30),(-20,-6),(-12.5,-6),(-12.5,-80),(12.5,-80),(12.5,-6),(20,-6),(20,30),(0,30)]
    path([(X(d),Z(h)) for d,h in belt],orangeRed,1.12)
    for a,b in [((-20,21),(-20,5)),((-12.5,-37),(-12.5,-51)),((-9,-80),(7,-80)),((12.5,-51),(12.5,-37)),((20,5),(20,21)),((19,30),(10,30))]:
        arrow([(X(a[0]),Z(a[1])),(X(b[0]),Z(b[1]))],orangeRed,.87,3.7)
    box(x0-5,Z(34),10,3.8,amb)
    mid(x0,126.6,'扣件留在上面',3.77,amb)
    mid(126,132,'左',3.94,ink);mid(193,132,'右',3.94,ink)
    for x,t in [(126,'下穿'),(193,'上返')]:
        mid(x,145,t,3.81,amb)
        mid(x,154,'翼板',3.41,grey)
    mid(133,171,'5 厚 PP',3.4,grey)
    mid(132.5,187.6,'B0 腹脊',3.6,grey)
    arrow([(141,186),(146,186),(153,181),(157,181)],grey,.31)
    mid(186,182,'补片',3.46,grey)
    mid(186,187.5,'GL / GR',3.3,grey)
    arrow([(179,179),(170,171),(164.1,170)],grey,.34)
    mid(185,208,'B1 滑靴',3.52,grey)
    arrow([(179,210),(168,216)],grey,.31)
    mid(159.5,226.9,'从滑靴下面绕过，外覆可更换的防磨带。',3.67,amb,80)
    box(119,230,81,14.4,cream)
    mid(159.5,235.8,'两个扣都在电池上方，留足回折长度。',3.59,amb)
    mid(159.5,241.7,'不交叉，不在腹脊和滑靴上开孔。',3.59,amb)

def build():
    audit_model()
    bay.font=typeface
    doc=fitz.open();p=bay.p=doc.new_page(width=M*210,height=M*297)
    for b in (False,True):p.insert_font(fontname='bd' if b else 'rg',fontbuffer=typeface(b).buffer)
    tx(10,12.5,'DD01   /   纸燕 840    ·    修订 B     /     5.1 试绕   ·   5.3 穿带',3.54,teal,True)
    tx(10,22.8,'电池绑带穿法与主翼四孔定位',7.6,ink,True)
    qr(180,6.5,20, bay.site+'#5.1')
    end(178,13.1,'打开 3D',3.57,teal);end(178,20.2,'单位 mm',3.41,grey)
    p.insert_link({'kind':fitz.LINK_URI,'from':rect(161,6.5,39,19.8),'uri':bay.site+'#5.1'})
    box(10,26.6,190,8.7,cream)
    mid(105,32.5,'示例仅适用穿孔软端宽 10、厚约 1 的绑带。先在 5 厚 PP 边料上试，不要直接切主翼。',3.86,amb,185)
    top();detail()
    ln(10,248,200,248,teal,.42)
    for j,(label,s) in enumerate([
        ('量位置','主翼鼻端取中点 X0，沿中线向后量 120 和 166，各画一条垂线。线上往左、右各量 20。'),
        ('试穿孔','先量带尾最宽、最厚处。两面贴纤维带防勒，避开舱壁胶面。试穿顺畅、受力不裂再转印。'),
        ('查干涉','用等重假块试锁。左壁电调线和主插头不能被夹。带短、磨地、孔边变形或盖不平都要停。')]):
        Y=255+8.1*j
        tx(10,Y,label,3.8,teal,True);tx(28,Y,s,3.65,ink,w=172)
    box(10,276,190,10,pale)
    mid(105,282.5,'A4 单面 100% 打印，复量 50 mm 及孔心间距 40 mm。只转印中心点，槽口以试片验证结果为准。',3.53,grey,185)
    doc.set_metadata({'title':'DD01 · 主翼四孔定位与电池绑带绕法（试样）','author':'DD01'})
    doc.xref_set_key(doc.pdf_catalog(),'ViewerPreferences','<</PrintScaling /None /Duplex /Simplex>>')
    out=root/(stem+'.pdf')
    doc.save(out,garbage=4,deflate=True);doc.close()
    with fitz.open(out) as test:
        page=test[0]; assert len(test)==1 and len(page.get_links())==1
        assert abs(page.rect.width/M-210)<.001 and abs(page.rect.height/M-297)<.001
        allrects=[np.array(list(a['rect']))/M for a in page.get_drawings()]
        for x in (origin[0]-D,origin[0]+D):
            for y in rows:
                cy=origin[1]+y
                assert any(np.allclose(r,[x-W/2,cy-L/2,x+W/2,cy+L/2],atol=.001) for r in allrects)
        page.get_pixmap(dpi=200).save(str(root/(stem+'.png')))
        print('A4; four 12x2 trial slot bounds correct')
if __name__=='__main__':build()
