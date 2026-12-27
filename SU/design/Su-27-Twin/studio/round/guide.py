"""Generate a two-page A4 shopping and dry-fit guide from the model views."""
from pathlib import Path
from urllib.parse import quote
import fitz
import subprocess,json
out=Path(__file__).resolve().parents[2]
work=out.parents[1]/'build'/'nose'
doc=fitz.open()
def search(q):return 'https://s.taobao.com/search?q='+quote(q)
orders='https://buyertrade.taobao.com/trade/itemlist/list_bought_items.htm'
ink='163440'
teal='006A66'
orange='BD4412'
P=72/25.4
def xy(x,y):return fitz.Point(x*P,y*P)
def rect(x,y,w,h):return fitz.Rect(xy(x,y),xy(x+w,y+h))
def color(s):return tuple(x/255 for x in bytes.fromhex(s))
def text(x,y,s,size=3.6,c=ink):
    if not s.isascii():pg.insert_font(fontname='zh',fontbuffer=fitz.Font('china-s').buffer)
    pg.insert_text(xy(x,y),s,fontsize=size*P,fontname='hebo' if s.isascii() else 'zh',color=color(c))
def link(x,y,w,title,url):
    pg.draw_rect(rect(x,y,w,10),color=None,fill=color('E1F3EF'))
    text(x+3,y+6.6,title,3.4,teal)
    pg.insert_link(dict(kind=fitz.LINK_URI,uri=url,**{'from':rect(x,y,w,10)}))
def img(x,y,w,f):
    pix=fitz.Pixmap(str(work/(f+'.png')))
    pg.insert_image(rect(x,y,w,w*710/1400),stream=pix.tobytes('jpg',jpg_quality=94))
def title(i,s):
    global pg
    pg=doc.new_page(width=210*P,height=297*P)
    text(13,15,'PROJECT D     /     PP5 R2     +     NOSE STUDY',3.3,teal)
    text(179,15,'0%d   /   02'%i,3.3,teal)
    text(13,28,s,6.6)
    pg.draw_line(xy(13,33),xy(197,33),color=color(teal))
title(1,'圆润前机身    /    补购与试样')
img(13,39,90,'01');img(107,39,90,'21')
text(13,91,'原版    /    5 mm 板端外露',3.7)
text(107,91,'试样    /    软鼻套与分段外罩',3.7)
text(13,105,'01    先找一块软料',4.7,teal)
text(13,113,'轻质可回弹 EPP 边角料，净尺寸至少 120 × 80 × 70 mm，1 块。')
text(13,120,'先问「小旺铺子呀」能否随原板寄出。可让卖家拍按压回弹视频，确认无硬壳、无预留孔。')
link(13,126,47,'原淘宝订单',orders)
link(63,126,60,'店名与 EPP 搜索',search('小旺铺子呀 EPP'))
link(126,126,71,'淘宝全站搜 EPP 料块',search('航模 EPP 泡沫块 边角料'))
text(13,150,'02    卡纸试弯后再选薄板',4.7,teal)
text(13,158,'外罩优先用废卡纸分片试形。需要做泡沫版时，再选 2 mm 柔性 PP 魔术板，900 × 500 mm。')
text(13,165,'原订单的商品缩略图列出 2 mm，先问能否给小样。整张只作试制用量估算，尚未完成曲面展开。')
link(13,171,58,'按原店名搜魔术板',search('小旺铺子呀 魔术板'))
link(74,171,58,'按原商品标题搜',search('自制航模拼装手工制作 DIY 飞机 魔术板'))
link(135,171,62,'搜 2 mm 薄板',search('2mm PP 魔术板 航模'))
text(13,196,'03    核验后才补缺口',4.7,teal)
text(13,204,'已有 20 mm 纤维胶带、透明泡沫胶、4 根碳棒和一套拉杆。先数够不够 6 组舵角与拉杆。')
text(13,211,'按 800、710、710、约 198 × 2 mm 排碳杆，预留切缝。胶带与胶水都先在边料上测剥离。')
link(13,217,68,'牛牌航空工厂店 · 搜索',search('牛牌航空工厂店'))
link(84,217,53,'搜舵角拉杆',search('航模 舵角 30cm 钢丝 快调 套装'))
link(140,217,57,'搜实心碳棒',search('航模 3mm 实心碳棒 1米'))
text(13,244,'可以直接发给板材店',4.3,orange)
text(13,252,'我之前买了 4 张 5 mm 魔术板。请问有可回弹 EPP 边角料吗？净尺寸至少 12 × 8 × 7 厘米。')
text(13,259,'原款 2 mm 薄板能否卷弯、有无小样？两样各多重，寄到南京含运费多少钱？原单能否合寄？')
text(13,280,'绿色按钮为订单或关键词搜索入口。店铺库存、商品详情、价格与合寄条件尚未核实。',3.2,orange)
title(2,'可换软鼻套    /    1:1 外形试样')
text(13,41,'A4 纵向，实际大小 100%。先量下方 100 mm 标尺。尺寸均为 mm，外形仅用于无动力试样。',3.45)
prof=json.loads(subprocess.check_output(['node','--input-type=module','-e',"""import {profile} from './round/fairing.js';console.log(JSON.stringify(Array.from({length:211},(_,i)=>profile(i/2-40))))"""]))
def trace(pts,c=ink,dash=None):
    pg.draw_polyline([xy(*a) for a in pts],color=color(c),width=.78,dashes=dash)
for j,y in enumerate([87,159]):
    up=[(13+i/2,y-p[1 if j else 0]) for i,p in enumerate(prof)]
    low=[(13+i/2,y+p[2 if j else 0]) for i,p in enumerate(prof)]
    trace(up+low[::-1])
    trace([(13,y),(118,y)],teal,'[4 4] 0')
    dy=2.5 if j else 10
    dy2=2.5 if j else 10+65*46/240
    trace([(118,y-dy2),(53,y-dy),(53,y+dy),(118,y+dy2)],orange,'[6 4] 0')
    text(13,y-35,'侧视    /    高 56' if j else '俯视    /    宽 64',3.7,teal)
img(125,54,72,'34');text(125,98,'后端开口，套入原来的 N 板。',3.45)
text(125,106,'橙虚线表示原板占用区域。',3.45,orange)
text(125,114,'先按实测板厚试槽，逐步修配。',3.45)
img(125,128,72,'31')
text(125,173,'总长 105，套入 65，前伸 40。',3.5)
text(125,181,'装后全长约 1200，翼展 900。',3.5)
trace([(13,197),(113,197)])
for i in range(11):trace([(13+i*10,197),(13+i*10,193 if i%5==0 else 195)])
text(120,198,'100 mm',4)
text(13,214,'从便宜的试样开始',4.6,teal)
for i,s in enumerate([
 '先用包装余料做尺寸样件，成人操作刀具。沿外形线留修边量，分次修圆，别削薄原机头板。',
 '在一片同厚边料上试套，检查是否晃动、滑脱或压伤板面。先验证固定方案，再考虑上机。',
 '前端保留软料，不放金属、磁铁、硬胶块、碳杆或硬塑料尖头。磕碰后检查套内板端与电池固定。',
 '外罩是曲面概念，未给出展开片和固定件。保持舱盖可开合，避开横杆、散热口和走线。',
 '称重并重新核对重心。未验证抗撞、气动、固定可靠性和桨盘间隙，不能直接据此飞行。']):
    text(13,225+10*i,s,3.45,orange if i==4 else ink)
text(13,282,'此页仅供鼻套外形比对，不修改 R2 主板与接缝。',3.4,teal)
doc.subset_fonts();doc.save(out/'Su27-PP5-nose-guide.pdf',garbage=4,deflate=True,no_new_id=True)
with fitz.open(out/'Su27-PP5-nose-guide.pdf') as d:
    assert len(d[0].get_links())==9
    assert any(abs(o['rect'].width/P-100)<.01 for o in d[1].get_drawings())
    for p in d:
        assert all(w[2]<201*P for w in p.get_text('words'))
        p.get_pixmap().save(work/f'page{p.number}.png')
    d[0].get_pixmap(matrix=fitz.Matrix(2.4,2.4),clip=rect(10,37,190,59)).save(out/'Su27-PP5-nose-compare.jpg',jpg_quality=94)
