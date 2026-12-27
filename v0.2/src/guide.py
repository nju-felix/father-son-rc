"""Build the standalone illustrated v0.2 design proposal."""
from pathlib import Path
import fitz, math
from fontTools import subset
from fontTools.ttLib import TTFont
from layout import HERE,OUT,balance,clearance,wood_slots,diagram,rows,ng,checks
checks()
scratch=HERE/'out';scratch.mkdir(exist_ok=True)
fonts=[]
for k in ('Regular','Bold'):
    path=scratch/(k+'.otf')
    chars=Path(__file__).read_text()+''.join(i['name'] for i in rows)+'0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ−'
    if not path.exists() or path.stat().st_mtime<Path(__file__).stat().st_mtime:
        font=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+k+'.ttc',fontNumber=2)
        opts=subset.Options();opts.retain_gids=True
        sub=subset.Subsetter(options=opts);sub.populate(text=chars)
        sub.subset(font);font.save(path)
    fonts.append(fitz.Font(fontfile=str(path)))
doc=fitz.open();toc=[]
u=72/25.4
navy='103348';teal='006F76';gray='3C5867';soft='EDF4F6';rule='C6D7DB';white='FFFFFF';fire='F06631';warn='9A3619'
def rgb(c):return tuple(x/255 for x in bytes.fromhex(c))
def point(x,y):return x*u,y*u
def rect(x,y,w,h,c):
    p.draw_rect(fitz.Rect(point(x,y),point(x+w,y+h)),color=None,fill=rgb(c))
def line(x,y,x1,y1,c=rule,l=.24):
    p.draw_line(point(x,y),point(x1,y1),color=rgb(c),width=l*u)
def text(x,y,s,z=3.9,c=gray,b=0,w=182,a=0):
    wide=fonts[b].text_length(s,fontsize=z)
    if wide>w:z=z*w/wide;wide=w
    if z<3.25:print('small:',round(z,2),s)
    assert all(fonts[b].has_glyph(ord(t)) for t in s),s
    p.insert_text(point(x-wide*a,y),s,fontname=['regular','bold'][b],fontsize=z*u,color=rgb(c))
def lines(y,*ss,x=14,w=182,g=6.7):
    for i,s in enumerate(ss):text(x,y+g*i,s,w=w)
def pic(n,x,y,w):
    path=OUT/'views'/f'v{n}.png'
    img=fitz.Pixmap(str(path));h=w*img.height/img.width
    p.insert_image(fitz.Rect(point(x,y),point(x+w,y+h)),filename=str(path))
def page(title,sub):
    global p
    p=doc.new_page(width=210*u,height=297*u)
    for i,f in enumerate(fonts):p.insert_font(fontname=['regular','bold'][i],fontbuffer=f.buffer)
    toc.append([1,title,len(doc)])
    rect(14,12,6,4,fire)
    text(23,15.9,'DD01    /    纸燕 660',4.1,navy,1)
    text(196,15.9,'设计提案    ·    v0.2     /     2026.12.27',3.6,teal,1,a=1)
    text(14,31,title,7.6,navy,1)
    text(14,40,sub)
    line(14,276,196,276)
    text(14,284,'纸燕 660     /     概念试摆，未完成实机验证     ·     长度单位 mm     ·     图示不作切割样板',3.33)
    text(196,284,f'0{len(doc)}    /    06',3.6,teal,1,a=1)
def title(y,s,x=14,w=182):text(x,y,s,4.75,navy,1,w)
def box(y,s,t,good=False):
    c=teal if good else warn
    rect(14,y,182,23,'DEF2EF' if good else 'FFF0E6')
    rect(14,y,1.5,23,teal if good else fire)
    text(19,y+8.6,s,4.28,c,1,173)
    text(19,y+17,t,3.79,navy,0,173)
def grid(y,widths,rs,h=9.45):
    assert sum(widths)==182
    for i,row in enumerate(rs):
        j=y+i*h;x=14
        rect(14,j,182,h,navy if i==0 else soft if i%2 else white)
        for val,w in zip(row,widths,strict=True):
            text(x+2,j+h*.5+1.35,val,3.7,white if not i else navy,int(not i or x==14),w-3.7)
            x+=w
    line(14,j+h,196,j+h)
M,X=balance()
page('把蛋蛋的折脊放回机腹','保留斜前缘、宽直后缘和两侧上折翼尖。将电池藏到翼下，机背留出大片白色，尾端保留小三角。')
pic(0,14,47,182)
rect(14,178.4,182,24,navy)
for j,(k,v) in enumerate([('翼展 × 翼身长','660 × 480'),('整机估重',f'{M:.1f} g'),('默认估算重心',f'X{X:.1f}'),('水平静态桨隙','18.8 mm')]):
    x=18+45*j
    text(x,188.8,v,5.3,white,1,41)
    text(x,197.3,k,3.5,'C1DADF')
title(216,'这版先解决什么')
lines(225,'把电池移到翼下，横向碳杆与斜杆之间增加搭片，给舵面留缝。电池前后调整的几何范围从 24 扩至 48。',
      '代价是整机估重增加约 16.5 g，机腹更深，侧面积及推力线相对重心的位置也变了。飞行稳定性仍需复核。')
box(247,'先做实物试摆，保留原作的折纸比例感。','图中为 v0.2 计算模型。没有装机实测，前桨在低头或侧翻时仍可能触地，不据此装桨试飞。')

page('原作、机腹与设备位置','依据 P01–P06 六张照片做外形对照。原作没有比例尺，以下尺寸来自工程试摆。')
pic(8,14,47,89);pic(2,107,47,89)
text(14,111,'01   纸模简化示意',3.83,teal,1)
text(107,111,'02   翼下电池舱与折脊',3.83,teal,1)
lines(121,'P01、P06 支持暂将手捏的窄端作为机头。P02、P03 能看到前部叠层，电动版用前座板和两片木侧片传力。',
      'P04 的中央下折与 P05、P06 的尾端小折片分开保留。翼尖板高从 65 减至 48，尾片改成底 80、高 27 的三角形。',
      '这两处缩小是为了减轻尾部并贴近原作。折角、面积和方向稳定性尚需验证，不能由照片推定。')
pic(3,14,145,104)
title(151,'从下面打开',123,73)
lines(160,'移开 V 形腹盖后，从下方装卸电池。',
      '图中隐藏近侧壁，青色是电池，深蓝',
      '是接收机。电调在短前罩下方。',
      '用同尺寸、同重量的假块检查绑带、',
      '防滑垫、出线和接头。试摆全程断电。',x=123,w=73,g=7.4)
lines(223,'电池占位 106 × 35 × 27，舱内宽 50。X118 时电池前缘距木侧片末端 15，X166 时后缘距接收机 16。',
      '托板 100 × 32，两侧各悬出约 1.5。两道绑带从托板上方穿过，前后限位、散热及实际插头尺寸还需核对。')
box(247,'比较原型时，先看轮廓和折线。','3D 模型里可切到「纸模」或点「白纸配色」。保留尾端折片的同时，还要观察两侧翼尖是否对称。',True)

page('重心可调范围加大，配平仍待验证','X0 为主翼前端中心，向后为正。所有位置均为设计值。表中只计一套单发、两舵机配置。')
grid(47,[58,29,25,70],[
 ('项目','质量 g','中心 X','依据'),
 ('3S 2200 mAh','165.80','140','同批一块实称，外包待量'),
 ('A2208 KV1800','47.00','−20','含支架和螺丝，桨夹待核'),
 ('好盈 30A V2 / iA6B','38.10 / 15','41 / 259','各一只实称'),
 ('MG90S 两只','34.00','325','按每只 17 g 计'),
 ('6040 桨一支','6.75','−43','两支合称 13.5 g 后平分'),
 ('PP 板件','116.54','分件','按整板 163 g 及净面积折算'),
 ('层板 / 碳杆','17.22 / 21.21','分件','层板按 9 g 每片，碳杆按密度估计'),
 ('胶带、舵角、绑带、线束等','64.00','分件','估算，实测时冲减同类预留'),
 ('总计',f'{M:.2f}',f'{X:.2f}','不含额外轮架与配重')],8.7)
title(144,'尾部增重会用掉多少调整行程？')
grid(150,[51,43,44,44],[('电池中心','X118','X140','X166')]+[
 (s,*[f'X{balance(b,tail=t)[1]:.1f}' for b in (118,140,166)]) for s,t in [('默认装机',0),('X430 增加 10 g',10),('X430 增加 20 g',20)]],8.9)
lines(195,'电池每移动 10 mm，整机重心约移动 3.15 mm。若尾部多 10 g，电池中心从 X140 调到约 X124 可抵消影响。',
      '这只说明质量分布如何变化。X118–166 是电池的几何试摆范围，实际可用行程受插头、限位与固定方式约束。')
title(216,'如何理解 6.6% 的名义静裕度')
lines(225,'主翼外轮廓保持 23.28 dm²，翼载约 22.6 g/dm²。沿用裸翼中性点约 X194、平均气动弦 374.2 进行对照。',
      '薄平板模型未计新腹舱、翼尖、舵缝、弹性或推进气流。静裕度不能代替俯仰配平、侧向稳定与失速验证。')
box(247,'不能把拆掉动力件的电动版直接手抛。','其余不变，拆桨和电机后约 X191.2，再拆电调到 X204.4，已越过裸翼参考点。无动力机须独立列账验证。')

page('让力从前座传到主翼','图中展示木侧片、杆端搭片及可拆腹盖的相对位置。连接件与胶层要用实物试件验证。')
pic(4,14,47,90);pic(5,125,47,63)
title(119,'前座与两侧舱壁',14,88)
title(119,'横杆与斜杆',108,88)
lines(128,'50 × 50 前板后接两片 50 × 15 木侧片。',
      '侧片同时贴住翼下和侧壁内面，短前罩',
      '不承担电机载荷。先核对板厚、孔位、',
      '螺丝余量、进出线和端面胶合。',x=14,w=87)
lines(128,'斜杆末端从 X277 移到 X299。距横杆中心',
      '由 27 缩至 5。下方 24 × 16 木搭片跨过',
      '两杆，先试贴合和剥离。圆杆与平板的',
      '线接触需要鞍形胶座或等效承托。',x=108,w=88)
pic(7,14,159,92)
title(168,'后缘与舵机',111,85)
lines(177,'两片升降副翼各 250 × 53.5，前缝 1.5，',
      '左右侧缝各 1。两舵机后移到 X325，',
      '两路推杆直距各约 110.4，另留端头。',
      '用实购合页试出铰链轴线和倒角，复核',
      '俯仰、滚转叠加时有无卡死和舵机堵转。',
      '两舵机各用一个独立通道。',x=111,w=85,g=7.5)
box(247,'先做胶接与扭转试件，再决定是否保留搭片结构。','分解距离仅为展示。胶品牌适配、碳杆端部、舵角孔位、仓盖锁止和受载挠度均未验证。')

page('桨盘离地了，低头时会怎样？','以翼板中面为 Z0，向上为正。桨盘中心 X−43、Z+12.5，名义直径 152.4。')
pic(6,14,47,182)
title(139,'侧视图中的橙圈代表整副桨的旋转范围')
lines(148,'v0.1 的桨盘下缘低于主翼板底 51.2。v0.2 改用机腹耐磨条作为接地面，最低点 Z−82.5，桨盘最低点 Z−63.7。',
      '以木条前端 X36 为支点，忽略侧倾、形变与地面起伏。低头角为 θ，净空约为 18.8 cos θ − 79 sin θ。')
grid(162,[48,50,84],[('机头下俯','静态桨隙','局限')]+[(str(a)+'°',f'{clearance(-a):.1f} mm',s) for a,s in [(0,'水平硬地，未计草叶与缓冲压缩'),(5,'余量快速缩小'),(10,'轻微形变也可能触地'),(15,'桨盘已穿过地面')]],9)
title(218,'真正的约束是姿态、支撑和冲击')
lines(227,'理论触地角约 13.4°。底部耐磨条仅宽 8，不能稳定支撑左右滚转。腹盖变形也可能把载荷传给电池。',
      '请先用纸圆盘和等重假块核查。需验证侧倾、滑撬受力、防松和电池隔离，再决定起落架或其他起降方式。')
box(247,'这版改善了水平净空，尚未解决真实着陆。','低置电池会改变垂向重心与推力线的相对位置。需复核动力俯仰、桨型匹配、电流、温升与接收机供电。')

page('现有物料够不够？','下图仅检查平面占用。SU-27 R3.1 已安排第 4 张板和 4 根碳杆，先核对实物分配。')
def polygon(points,c):
    p.draw_polyline([point(*a) for a in points],closePath=True,color=rgb(navy),fill=rgb(c),width=.24*u)
rect(15,47,180,100,soft)
for k,q in diagram().items():
    polygon([(15+x*.2,47+y*.2) for x,y in q.exterior.coords],dict(W='FFFFFF',S='B1D3DC',V='8FD6D2',F='FFAC75',K='FFAC75').get(k[0],'F8D997'))
    a,b=q.centroid.coords[0]
    if k[0] not in 'TP':text(15+a*.2,48+b*.2,k,3.3,navy,1,a=.5)
text(105,154,'900 × 500 × 5 的单张排样预览。W 主翼一体，S 舱壁，V 腹盖斜面，F 翼尖，K 尾部小折片。',3.48,teal,a=.5)
title(167,'两张层板与两根碳杆的占用假设')
for j,ls in enumerate(wood_slots):
    left=14+j*54
    rect(left,174,50,25,soft)
    for k,x,y,w,h in ls:
        rect(left+x*.5,174+y*.5,w*.5,h*.5,'F6D691' if k in ['前座','电池托板'] else 'A4DAD2' if k=='座侧片' else 'B6CBD9')
        if w>=32:text(left+(x+w/2)*.5,175.1+(y+h/2)*.5,k,3.3,navy,1,a=.5)
lines(177,'100 × 50 × 3，按切缝 1 mm 排样。',
      '每根碳杆排 620 + 347.9，两刀各留 2。',
      '原长至少 971.9，实际长度待量。',
      '直径按 3，密度暂估 1.55 g/cm³。',x=122,w=74)
lines(210,'层板 10 张，SU 计划用 8 张。两张余料需保持完整，厚度和锯缝不符就重排。两机同时装机还差一只电调和一台接收机。',
      '两根短拉杆直距合计约 221，核对端头、钢丝根数和舵角。现有电机、舵机与电池按单舱计划数量够用。')
title(233,'下一轮只验证一件事')
box(241,'先用两张 A4 纸模比翼尖角度，直立和半折各轻送三次。','记录跑偏、抬头或低头。刀具、胶、电池与动力由成人负责。实机首飞须由有经验的飞手复核并在合规场地进行。',True)
text(14,271,'依据    DD01 v0.1 复核 b145baf   /   原型观察 b43a498   /   SU-27 采购与实称 16c0cc6   /   v0.2 计算见 layout.py',3.32)
doc.set_toc(toc)
doc.set_metadata({'title':'DD01 · 纸燕 660 v0.2 设计提案','author':'DD01'})
doc.save(OUT/'DD01-v02.pdf',garbage=4,deflate=True,no_new_id=True)
for page in doc:
    for word in page.get_text('words'):
        assert min(word[0],word[1],page.rect.width-word[2],page.rect.height-word[3])>8*u,word
