"""Render the concept dossier using local Chromium and the same meshes and ledger."""
from pathlib import Path
import json,base64,shutil,math
from playwright.sync_api import sync_playwright
import fitz
HERE=Path(__file__).resolve().parent
OUT=HERE.parent
data=json.loads((HERE/'plan.json').read_text())
s=data['info']
def image(name):
    raw=(OUT/'views'/(name+'.png')).read_bytes()
    return '<img src="data:image/png;base64,'+base64.b64encode(raw).decode()+'">'
def sheet(i):
    w,h=(900,500) if i<2 else (100,50)
    svg=[f'<svg viewBox="-2 -2 {w+4} {h+4}"><rect width="{w}" height="{h}" fill="#f3f8fa" stroke="#6b8996" stroke-width="{1 if i<2 else .45}"/>']
    for name,rings in data['sheets'][i].items():
        d=' '.join('M'+'L'.join(f'{x},{y}' for x,y in ring)+'Z' for ring in rings)
        fill=('#cbe8e6' if name[0] in 'ABSGH' else '#ffe1cc' if name[0] in 'ET' else '#d5e1ee') if i<2 else '#f2d7ab'
        xs,ys=zip(*rings[0]);cx=(min(xs)+max(xs))/2;cy=(min(ys)+max(ys))/2
        if name=='A':cy+=55
        if name=='K':cy+=9;cx+=19
        if name=='B0':cx-=48
        svg.append(f'<path d="{d}" fill="{fill}" fill-rule="evenodd" stroke="#27546a" stroke-width="{2 if i<2 else .4}"/>')
        labelsize=34 if i==0 else 19 if i==1 else 6.4
        svg.append(f'<text text-anchor="middle" font-weight="bold" font-size="{labelsize}" x="{cx}" y="{cy+labelsize*.35}" fill="#0f3949">{name}</text>')
    return ''.join(svg)+'</svg>'
def table(h,rows,cls=''):
    return f'<table class="{cls}"><tr>'+''.join('<th>'+str(x)+'</th>' for x in h)+'</tr>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</table>'
pages=[]
def page(label,title,body):
    n=len(pages)+1
    pages.append(f"""<section><header><b>DD01　/　纸燕 840</b><span>设计提案　·　V0.4　　　{label}</span></header>
    <h1>{title}</h1><article>{body}</article><footer><span>父子航模项目　/　2026.12.27　　　尺寸 mm　·　质量 g　·　未实飞</span><b>0{n}　 /　 06</b></footer></section>""")
css="""
@page{size:A4 landscape;margin:0}
*{box-sizing:border-box}body{margin:0;font:15px/1.57 'Noto Sans CJK SC',sans-serif;color:#153448;font-variant-numeric:tabular-nums;-webkit-print-color-adjust:exact}
section{position:relative;width:296.8mm;height:209.7mm;page-break-after:always;padding:9.2mm 12mm}
section:last-child{page-break-after:auto}
section:nth-child(3) img{height:254px;object-fit:cover}
section:nth-child(4) img{height:238px;object-fit:cover}section:nth-child(4) .alert{margin:12px 0 0;font-size:14px}
section:nth-child(4) td,section:nth-child(4) th{padding:4px 7px}
section:nth-child(4) table{font-size:13.5px}
section:nth-child(4) h2{margin-bottom:3px}
section:nth-child(5) .cap,section:nth-child(5) figcaption{font-size:12.8px;margin:4px 0}
section:nth-child(5) .box{margin:9px 0;font-size:14px;padding:8px 12px}
section:nth-child(5) .two svg{width:92%;margin:auto}
section:nth-child(6) img{height:303px;object-fit:cover}
section:nth-child(6) p{font-size:14px}section:nth-child(6) .cap{font-size:12.8px}

header,footer{display:flex;align-items:center;justify-content:space-between;color:#546b79;letter-spacing:.7px;font-size:13px}
header{border-bottom:2px solid #183b4d;padding-bottom:8px}header b{font-size:16px;color:#007b78}
footer{position:absolute;left:12mm;right:12mm;bottom:7mm;border-top:1px solid #b9cbcf;padding-top:6px;font-size:12px}footer b{color:#006a6c}
h1,h2,p,figure{margin:0}h1{margin:14px 0 16px;line-height:1.2;letter-spacing:.2px;font-size:28px}
h2{color:#006e70;line-height:1.45;margin:13px 0 5px;font-size:18px}
article>h2:first-child,div>h2:first-child{margin-top:0}
p+p{margin-top:7px}figure p,figcaption,.cap{font-size:13px;color:#476578;line-height:1.55;margin:6px 0}
b{color:#103649}strong{color:#ad401e}
img,svg{display:block;width:100%;height:auto}.two,.three,.split,.storage,.stats,.wood{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.three{grid-template-columns:repeat(3,1fr);gap:16px}.split{grid-template-columns:1.7fr 1fr;gap:24px}
.storage{grid-template-columns:1fr 1.25fr;gap:23px}
.stats{grid-template-columns:repeat(4,1fr);gap:1px;background:#416273;margin-top:12px}
.stats p{padding:11px 17px;background:#0f3749;color:#badddf;margin:0;font-size:13px}.stats b{display:block;color:white;font-size:24px}
.wood{grid-template-columns:repeat(6,1fr);gap:10px;font-size:12px;text-align:center}
.box,.alert{padding:11px 15px;margin:12px 0 0;background:#e6f4f2;border-left:4px solid #027774;color:#104c55}
.alert{background:#fff1e6;border-color:#d5602a;color:#84351a}
table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.45;margin:7px 0}
td,th{text-align:right;padding:6px 8px;border-bottom:1px solid #d5e3e5}td:first-child,th:first-child,.left td,.left th{text-align:left}
th{background:#113b4e;color:white;font-size:13px;font-weight:500}
tr:nth-child(even){background:#f3f8f8}.left td:first-child{font-weight:700;white-space:nowrap}
.tag{color:#007775;font-weight:700;font-size:13px;letter-spacing:2px}
.lead{font-size:16px;line-height:1.7}.mb{margin-bottom:12px}.fit{width:100%;height:225px;object-fit:cover}
"""
page('方案概览','从蛋蛋的折纸，到双板纸燕',f"""
<div class="split"><div>{image('hero')}<p class="cap">主翼轮廓 840 × 525。含桨帽及后伸翼尖的模型纵向外廓约 593。配色为示意，原始照片没有标尺。</p></div>
<div><p class="tag">纸燕 840　/　单发前拉飞翼</p>
<h2>留下辨识度最高的五个折面</h2>
<p class="lead">窄端朝前，斜前缘向两侧展开。保留宽直后缘、上折翼尖、中央向下折脊，以及蛋蛋在后缘折起的小三角。</p>
<h2>用两张板换取完整的主翼</h2>
<p>第一张板上主翼从机头一直延伸到舵面铰链。固定段再多留 20 mm，让后缘接缝避开铰链。第二张板排两片舵面、三段固定后缘、翼尖、舱体和腹脊。</p>
<h2>保持三项手柄操作</h2>
<p>油门、俯仰、横滚。固定翼尖配合两片升降副翼，暂不增加独立方向舵。舵面几何和混控方向可在配套 3D 模型中查看。</p>
<div class="alert">当前供方案评审与断电试装。还需验证胶接、翼扭、载荷、动力与实际配平。不要据此直接首飞。</div>
</div></div>
<div class="stats"><p>主翼投影<b>{s['area']:.2f} dm²</b></p><p>整机估算<b>{s['mass']:.1f} g</b></p><p>默认重心<b>X{s['x']:.1f} mm</b></p><p>翼载估算<b>{s['loading']:.2f} g/dm²</b></p></div>
""")
page('气动与操控','保留折纸轮廓，重新核对重心和舵面',f"""
<div class="two"><figure>{image('plan')}<figcaption>俯视，机头朝上。X0 是窄端中心，向后为正。X320 开始为直翼尖，X464 为铰链，X525 为后缘。两侧翼尖板延伸到 X545。</figcaption></figure>
<div><h2>翼展增大后，低速收益有多大</h2>
<p>与上次 760 补强算例的 548.6 g、21.00 g/dm² 相比，翼载约降 11.4%。同一升力系数下所需速度约低 5.9%，翼根弯矩粗估增约 19%。因此优先验证机翼扭转和接头。没有实测失速速度。</p>
<h2>翼尖选 94 mm，保留固定折边</h2>
{table(['翼尖高','整机估重','重心 X','侧面积矩比'],[[h,f'{m:.1f}',f'{x:.1f}',f'{v:.4f}'] for h,m,x,v in s['tips']])}
<p class="cap">以 86 mm 方案为对照，94 mm 约增 1.1 g。矩比仅比较几何，未计算侧滑导数、偏航阻尼、失速和松杆回平能力。</p></div></div>
<div class="two"><div><h2>纵向稳定性</h2><p>展弦比 {s['ar']:.2f}，平均气动弦 {s['mac']:.1f}。对称平板涡格半翼网格 442、1,768、3,978 个面元，裸翼中性点依次为 X218.1、217.5、217.3。以电池中心 X137 计算，裸翼静裕度约 <b>{s['sm']:.1f}%</b>。</p><p class="cap">原 760 的 X168 不适用。若假设中性点偏移 ±10 mm，静裕度约 5.1%–10.1%，并非实测安全界限。模型忽略机身、桨流、变形与分离。</p></div>
<div><h2>双升降副翼</h2><p>每片 309 × 61，左右各占独立通道。舵面两端留 1 mm 间隙，下缘倒角 45°，上侧胶带铰接。拉杆时两舵同上，向右滚时右上左下。调整回中和小舵量，保留配平余量。</p>
<p class="cap">3D 中的俯仰和横滚滑块只演示几何。气动配平上翘量和舵量都未定，须实测连杆、舵机行程、失控停机与左右回中。</p></div></div>
""")
page('结构接头','连续主杆、翼下承座、错开的后缘接缝',f"""
<div class="three">
<figure>{image('front')}<h2>01　前座接到翼下</h2>
<p>原上侧片与斜杆隔着翼板。现在防火墙下延到 Z−6，翼下承座 U 从 X0 到 X45，木片与防火墙相接。斜杆自 X45、|Y|20 起，切面抵住承座，由下盖片 V 跨接。</p></figure>
<figure>{image('end')}<h2>02　横杆与斜杆分开</h2>
<p>斜杆止于 X313、|Y|304。后垫块 J 接至 X324.5，后盖片 Q 跨过斜杆、垫块及下横杆。圆杆相切处仍依赖胶层，需检查剥离、承压和搭接。</p></figure>
<figure>{image('belly')}<h2>03　主梁避开中线构件</h2>
<p>上下主杆各长 652，X326、Z±4 连续表贴。上舱壁到 X312，斜盖到约 X316，腹脊到 X314。给横杆留出净空，避免在碳杆或中线上开断口。</p></figure>
</div>
<div class="two"><div><h2>后缘如何接回主翼</h2><p>三个固定段 T 在 X484 接回主翼，由中央 K 折片和两端 F 翼尖跨缝。胶带和胶接增量暂列 5 g。先做等宽样段，检查开裂、扭转及舵面间隙，称重后再更新重心。</p></div>
<div><h2>几何校核范围</h2><p>按 3 mm 椴木、5 mm PP 和 Ø3 圆杆建模。检查中位实体、两端电池位置、舵面 ±12° 代表姿态及杆端截面。偏转时不计活动连杆，尚未模拟螺钉、线束、胶层和装配公差。</p></div></div>
<div class="box">先把一侧前座、杆端和后缘分别做成同材料试件。由成人对称分级加载，记录载荷、挠度、翼尖扭转和卸载回弹。胶层起翘、压溃或有残余变形就停止。几何相接不等于承载通过。</div>
""")

sweep_rows=[[b,*[f'{s["sweep"][str(x)][j]:.1f}' for x in (125,137,159)]] for j,b in enumerate(['0 g','+5 g','+10 g','+15 g'])]
page('称重与试摆','让电池全程受托，把尾重留在账上',f"""
<div class="two"><div>{image('cabin')}<p class="cap">打开舱盖，从左到右依次为电调、电池和接收机。橙色为两道绑带示意，实际锚固要用试件验证，不能只靠舱盖。</p>
<h2>实物尺寸要重新核对</h2>
<p>舱内宽 48。两片 75 × 38 椴木组成固定托板 X70–220。电池按 106 × 35 × 27 占位，中心从 X125 移到 X159 时，外廓最前 X72、最后 X212，全程有底板承托。</p>
<p>电调 X8–66，电池最前时余 6。XT60 在第一道带前试摆。接收机 X246–294，插头向前至 X231。后端距斜盖约 5.9，带插头及绑带试合盖。</p><div class="alert"><b>断电复测</b>　用实物或等重假块核实纵横向平衡。只去掉桨、电机、电调，按账本其余项不变，重心会移到 X{s['noDrive']:.1f}，超过裸翼中性点。禁止直接手抛。</div>
</div><div><h2>实测、折算与估值分列</h2>
{table(['质量口径','装机项目','g'],[
 ['同批复称','电池 165.8、电机含架 47、电调 38.1、<br>接收机 15、MG90S 两只 34','299.90'],
 ['均分','6040 两支合称 13.5，暂按一支计','6.75'],
 ['面积折算','PP 整板 163 g，按 17 件净面积估算','156.50'],
 ['估算','椴木含托台 41.43、碳杆 22.84','64.28'],
 ['预算','拉杆 10、固定 6、桨夹和线束 14、<br>胶与包带 28、后缘增量 5','63.00'],
 ['实称','四颗磁铁，合页需复称','3.60'],
 ['合计','含一块 3S 2200，无另加配重',f"{s['mass']:.2f}"]], 'left')}
<p class="cap">上轮双板约 579.2 g 用统一补强预算。本版改为逐项木件、滑靴、斜杆与舱体，合计约增 15 g。桨夹是否已含在电机称重内待核。</p>
<h2>若 X475 又增加质量</h2>
{table(['额外增重','电池 X125','X137','X159'],sweep_rows)}
<p class="cap">表内是整机重心 X。若以 X186.4 作断电试摆参照，电池前移至极限能补回约 5.8 g 额外尾重。此数不是允许的尾部增重指标。</p>
</div></div>

""")
page('双板排样','先确认实物余量，再决定下料',f"""
<div class="two"><figure>{sheet(0)}<figcaption><b>板 1 · 主翼 A</b>　900 × 500 × 5。全幅保持连续。左、右固定段和中段延至 X484，内侧凹口从 X464 开始。</figcaption></figure>
<figure>{sheet(1)}<figcaption><b>板 2 · 其余 16 件</b>　E 舵面，T 后缘，F 翼尖，K 三角片，S 舱壁，H/C 舱盖，B0/B1 腹脊与滑靴，G 补片。余料留作试件。</figcaption></figure></div>
<h2>椴木板 100 × 50，共用 6 片</h2>
<div class="wood">{''.join('<div>'+sheet(i)+'木片 '+str(i-1)+'</div>' for i in range(2,8))}</div>
<p class="cap">P0 防火墙，P 上侧片，U 翼下承座，V 前座下盖，W 电池底板，J 接头垫块，Q 接头盖片，D 滑靴耐磨条。按 3 mm 厚估算，片间预留 2 mm。部分零件用满原边，实物不足则重排。</p>
<div class="box">原采购 4 张 PP、10 片层板、4 根 Ø3 实心杆。名义用量为 2 张、6 片、3 根。按每根足 1 m，前两根各取 652，第三根做两根中心线约 {s['rod']:.1f} 的斜杆，另留两端斜切修配量。杆长、片厚、可用整料待核。</div>
<p class="cap">程序检查了板件越界和重叠。PP 件间至少 8 mm，板边至少 6 mm。本页仅作缩略排样，不能按 1:1 下料。坐标与零件明细在 src/plan.json。</p>
""")
page('验证项目','把落地净空、操控和动力分开验证',f"""
<div class="two"><div>{image('pitch')}<p class="cap">3D 侧视 · 低头 15°。桨盘中心 X−42、Z+22，半径 76.2。绕滑靴前接地点 X6、Z−79 旋转。上版显示方向与数值相反，现统一为正角低头。</p>
<h2>硬平面刚性模型的桨尖净空</h2>
{table(['低头角','0°','5°','10°','15°','20°'],[['净空',*[f'{s["clearance"][str(a)]:.1f}' for a in (0,5,10,15,20)]]])}
<p>底部木条从 5.5 加宽至 22，按重心高度估计横向静态倾覆角约 7°，仍会侧倾。要在断电下用等直径纸圆盘检查压缩、草面、侧倾和着陆姿态。</p>
<p class="cap">电机暂用水平轴线，较估计重心高约 {22-s['z']:.1f}。上版 3.3° 和固定垫片厚度不沿用。未计桨的挠曲、桨流、机身俯仰响应和地面起伏。</p></div>
<div><h2>01　亲子纸模</h2><p>同一张纸样印两份，比较直立和半折翼尖，每种三次，记录跑偏、抬头和低头。纸模只比较趋势。孩子可以参与观察、外观设计和记录。</p>
<h2>02　断电检查</h2><p>成人核对材料、胶合、接头、两翼扭转、重心与电池固定。复称所有新增零件，留出线束弯曲、散热和上盖拆卸空间。确认舵面动作不碰邻件。</p>
<h2>03　拆桨调控</h2><p>FS-i6X 使用独立模型位，iA6B 配两只 MG90S，左右独立混控。拆桨检查中立、方向、四角组合、失控停机和遥控距离。没有独立偏航输入，转弯需主动滚转回平。</p>
<h2>04　成人动力验证</h2><p>A2208 KV1800、30A V2、3S 2200 和 6040 只按现有器材列入方案。未取得本套电流、静推力和温升。由成人用可靠固定的专用试台核实桨向、限值与振动，人员远离桨盘。</p>
<div class="alert"><strong>先停在验证阶段。</strong> 禁止手持带桨试车。未核实结构、动力和配平前不要首飞。首次动力飞行须由有经验的固定翼飞手复核和接手。</div></div></div>
""")
html='<!doctype html><meta charset="utf-8"><title>DD01 · 纸燕 840　v0.4 方案</title><style>'+css+'</style><body>'+''.join(pages)+'</body>'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    pg=browser.new_page()
    pg.set_content(html)
    pg.emulate_media(media='print')
    gaps=pg.evaluate("""[...document.querySelectorAll('section')].map(s=>{
       const el=s.querySelector('article')
       return Math.round(s.querySelector('footer').getBoundingClientRect().top-el.getBoundingClientRect().bottom)
    })""")
    print('Space remaining',gaps)
    dest=OUT/'DD01-v04.pdf'
    pg.pdf(path=str(dest),print_background=True,prefer_css_page_size=True,tagged=True,outline=True)
    browser.close()
with fitz.open(dest) as doc:
    print('PDF pages',len(doc))
    for i,p in enumerate(doc):
        print(i+1,p.get_text()[-24:].strip())
    assert len(doc)==len(pages) and min(gaps)>5
