"""Check finished P1 PDFs, including the paper joints, against the R6 model."""
import fitz
import numpy as np
from paint import BASE, MM, OUT, r6


def check(a,b):
    np.testing.assert_allclose(a,b,rtol=0,atol=.005)


def lines(p):
    return np.array([list(x['rect']) for x in p.get_drawings()])/MM


def find(boxes,expected):
    assert np.any(np.max(np.abs(boxes-expected),axis=1)<.005),expected


def image_boxes(p):
    return np.array([img['bbox'] for img in p.get_image_info()])/MM


def raster(p):
    # Render independently from the saved documents. Four pixels per mm.
    pix=p.get_pixmap(matrix=fitz.Matrix(4/MM,4/MM))
    return np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,3)


def verify_tiles(book,master,face):
    reference=raster(master)
    boxes=image_boxes(master)
    error=0
    for i in range(10):
        row,col=divmod(i,5)
        x,y=col*174,row*265
        w=174+(6 if col<4 else 0)
        h=265+(6 if row==0 else 0)
        p=book[6+10*face+i]
        assert ('TB'[face]+f'{i+1:02}') in p.get_text()
        # Recover the exact untrimmed graphic, independent of PDF raster rounding.
        check(image_boxes(p)+[x-18,y-16,x-18,y-16],boxes)
        # Check clipped artwork and every duplicate strip. Exclude registration ink.
        delta=np.abs(raster(p)[64:64+h*4,72:72+w*4].astype(np.int16)-
                     reference[y*4:(y+h)*4,x*4:(x+w)*4])
        areas=[delta[12:1048,12:684]]
        if col<4:
            areas.append(delta[12:1048,708:716])
        if row==0:
            areas.append(delta[1072:1080,12:684])
        for area in areas:
            # Raster antialiasing varies slightly near boundaries of PDF forms.
            error=max(error,float(area.mean()))
            assert area.mean()<4,(face,i,area.mean())
    print(('Bottom' if face else 'Top'),f'10 tiles + 13 overlaps, worst mean RGB error {error:.3f}/255')


def main():
    book=fitz.open(OUT/(BASE+'A4.pdf'))
    master=fitz.open(OUT/(BASE+'map.pdf'))
    assert len(book)==32 and len(master)==2
    for doc in [book,master]:
        assert 'PrintScaling/None' in doc.xref_get_key(doc.pdf_catalog(),'ViewerPreferences')[1]
        for p in doc:
            expected=(870,530) if doc is master else ((210,297) if p.number==0 or 6<=p.number<=26 else (297,210))
            check(np.array(p.rect)[2:]/MM,expected)
            assert '\ufffd' not in p.get_text()
    find(lines(book[0]),[14,45,114,145])
    big=[lines(master[i]) for i in range(2)]
    for face,keys in enumerate(['PL PR SL SR W0 W1 RT RX ESC servoL servoR','B0 GL GR UL UR JL JR YL YR VL VR QL QR RB']):
        boxes=big[face]
        find(boxes,[15,2.5,855,486.5])
        for k in (keys+' T0 TL TR EL ER').split():
            x,X,y,Y=r6(k)
            if face:
                y,Y=-Y,-y
            if k in ('YL','YR'):  # slant axis joins two seats
                y,Y=sorted([(-1 if k=='YR' else 1)*n for n in (20,304)])
                x,X=45,313
            find(boxes,[435+y,2.5+x,435+Y,2.5+X])
        verify_tiles(book,master[face],face)
    for u in [15,850]:
        find(big[0],[u,322.5,u+5,527.5])
    for i,x in enumerate([70,145]):
        check(r6('W'+str(i)),[x,x+75,-19,19])
        find(lines(book[4]),[28+x,64,103+x,102])
    for i,x in enumerate([120,166]):
        check(r6(f'strap{i}0')[:2],[x-5,x+5])
        find(lines(book[4]),[28+x-5,63,28+x+5,103])
    assert r6('W0')[0]-r6('ESC')[1]==4
    for d in [-223.5,223.5]:
        for v in [-9,3]:
            find(big[0],[435+d+v,333.5,435+d+v+6,341.5])
        find(big[0],[435+d-9,365.5,435+d+9,373.5])
    check(image_boxes(book[26]),[[15,11,73,286]])
    check(image_boxes(book[27]),[[11,48,286,91],[11,111,286,154]])
    check(image_boxes(book[28]),[[119,48,270,98],[119,121,270,171]])
    for p in [book[29],book[30]]:
        check(image_boxes(p),[[36,47,261,141]])
    assert [np.sign(im['transform'][0]) for i in [28,29,30] for im in book[i].get_image_info()]==[1,-1,1,-1]
    print('P1 OK: 32 A4 pages, 2 masters, calibration square, mounting footprints and mirrored stencils.')


if __name__=='__main__':
    main()
