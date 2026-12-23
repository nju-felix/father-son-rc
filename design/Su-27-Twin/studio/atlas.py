"""Publish a printable viewing guide and a lightweight three-view preview."""
import fitz
import json
from pathlib import Path
out=Path(__file__).resolve().parents[1]
work=out.parents[1]/'build'/'studio'
views=json.loads((work/'views.json').read_text())
pdf=fitz.open()
W,H=842,595
font=fitz.Font('china-s')
ink='123542'
teal='006A66'
orange='EC5B26'
gray='486672'

def color(c):
    return tuple(channel/255 for channel in bytes.fromhex(c))
def text(x,y,t,size,c=ink):
    name='hebo' if t.isascii() else 'zh'
    if name=='zh':page.insert_font(fontname='zh',fontbuffer=font.buffer)
    page.insert_text((x,y),t,fontname=name,fontsize=size,color=color(c))
def block(x,y,w,h,c):
    page.draw_rect((x,y,x+w,y+h),color=None,fill=color(c))
def photo(i,x,y,w):
    pix=fitz.Pixmap(str(work/f'v{i}.png'))
    assert (pix.width,pix.height)==(1600,1000)
    page.insert_image((x,y,x+w,y+w*.625),stream=pix.tobytes('jpg',jpg_quality=93))
def wrap(x,y,t,width,size=11):
    line=''
    for letter in t:
        if font.text_length(line+letter,fontsize=size)>width:
            text(x,y,line,size,gray)
            y+=size*1.58
            line=''
        line+=letter
    text(x,y,line,size,gray)
def head(index,title):
    block(28,23,4,29,orange)
    text(42,44,title,21)
    text(642,34,'PROJECT D    /    SU-27 TWIN',11,teal)
    text(642,50,f'PP5    R2     /     {index:02d}    -    12',10,gray)
def footer():
    block(28,548,786,1,'CCD9DA')
    text(28,570,'原型试装示意。设备尺寸、孔位与受力待实测。下料请用 PP5 R2 的 1:1 板图。',10,gray)
    text(694,570,'900  x  1160  mm',11,teal)

page=pdf.new_page(width=W,height=H)
head(0,'机械龙 05    /    双发尾推试装图册')
photo(0,28,73,518)
photo(6,554,73,260)
photo(11,554,241,260)
for i,x,y,label in [(1,28,417,'涂装与整体比例'),(7,293,417,'三张板的分解布局'),(12,554,417,'尾锥与桨盘')]:
    text(x,y+1,f'{i:02d}',11,orange)
    text(x+25,y,label,12,ink)
text(28,470,'17 件泡沫板件    /    6 个舵机    /    2 套尾推动力    /    1 块 3S 电池',16,teal)
text(28,498,'先看整机六个视角，再从分解图找到加强件和电装位置。需要自己转动视角或拆去盖板时，请打开同目录的 3D 文件。',11,gray)
footer()
page.get_pixmap(matrix=fitz.Matrix(2.1,2.1),clip=fitz.Rect(0,0,W,438)).save(out/'Su27-PP5-views.jpg',jpg_quality=94)
checks=[
 '机械龙 05 是涂装参考。平板轮廓与舱体取自现有切割图，盖板上的玻璃效果属于图案。',
 '用 20 mm 宽的纤维胶带做接头试片。等胶固化，再检查弯曲、剥离和翘曲。',
 '试摆两只电调和实物线束，检查气流、接头与底板的拆装余量。',
 '轮径、轴距和支柱长度为占位。此图不能用于确定起落架安装孔或支撑点。',
 '正视时机体左侧在读者右手边。先将两翼放平，再检查两片垂尾是否同角度外倾。',
 '断电后以直径 152.4 mm 的纸圆盘代替真桨模拟扫掠范围，检查两侧满舵状态。',
 '先拼左右翼身，再装机头。碳棒和附件先摆放，确认贴合与对称后再粘。',
 '直径 3 mm 碳棒购入 4 根，单根长度待核。横杆至少需要完整的 800 mm。',
 '图中电池暂取 106 × 35 × 27 mm。预留插拔、扎带和接收机天线空间。',
 '购入 8 个 MG90S，另 2 个备用。模型展示 6 组传动，不代表拉杆套装内数量足够。',
 'G2 位于通道内侧上方。图中线束表示路径概念，勿据此截线或开孔。',
 '暂取桨盘 X1080，尾锥半宽 16 mm。俯视单侧只差 2.8 mm。实际轴高、桨夹和挠度会改变间隙。'
]
for i,view in enumerate(views):
    page=pdf.new_page(width=W,height=H)
    head(i+1,view[1]+'    /    '+view[0])
    photo(i,101,67,640)
    # Reserve a light footer band on each plate for the assembly notes.
    block(28,472,786,76,'FFFFFF')
    text(29,490,view[5].replace('|','    /    '),12,teal)
    wrap(29,510,view[4] if i!=11 else '桨盘内缘距中线各 18.8 mm。断电复核全行程和挠曲余量，可能擦碰时暂停装桨。',780,10.5)
    text(29,536,checks[i],10.5,gray)
    footer()
pdf.subset_fonts()
pdf.save(out/'Su27-PP5-atlas.pdf',garbage=4,deflate=True,no_new_id=True)
