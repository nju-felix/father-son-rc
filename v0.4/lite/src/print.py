"""Render a clickable, workshop-ready guide with a separate exact-size cutting sheet."""
import json
import base64
import os
import subprocess
import tempfile
from pathlib import Path
from html import escape as h

import fitz
from reportlab.graphics.barcode import qrencoder
from shots import capture
from webtest import browser
import wood11
import mount_cards

src=Path(__file__).resolve().parent
out=src.parent
data=json.loads(subprocess.check_output(['node','--input-type=module','-e',"""
 import {chapters,base,refs} from './lessons.js'
 console.log(JSON.stringify({chapters,base,refs}))"""],cwd=src))
site=data['base']+'lite/'
chapters=data['chapters']
css="""
@page{size:A4 portrait;margin:0}
*{box-sizing:border-box}body{margin:0;color:#123349;font:10.45pt/1.45 "Noto Sans CJK SC",sans-serif;font-variant-numeric:tabular-nums}
section{position:relative;width:210mm;height:296.6mm;padding:10mm 13mm;break-after:page}
section:last-child{break-after:auto}
a{color:#006d67;text-decoration:none}b,strong{font-weight:700}p,h1,h2,h3{margin:0}
header{position:relative;padding:0 26mm 3.2mm 0;border-bottom:.5mm solid #0b756f}
header em{color:#007265;font-size:9pt;letter-spacing:.4mm;font-style:normal;font-weight:700}
h1{margin:1.2mm 0;font-size:19pt;line-height:1.3}header p{font-size:10pt;color:#355667}
.qr{position:absolute;right:-1.4mm;top:-1.6mm;width:26mm}
footer{position:absolute;bottom:8.2mm;left:13mm;right:13mm;border-top:.3mm solid #b5cfd3;display:flex;justify-content:space-between;padding-top:2mm;font-size:9pt;color:#3d626c}
.plates{display:flex;gap:3mm;margin:3mm 0 2.5mm}figure{margin:0;flex:1;background:#edf5f6;border-radius:1mm;overflow:hidden}
figure img,figure svg{display:block;width:100%;height:50mm;object-fit:contain}figcaption{background:#12384d;color:white;padding:1.4mm 2.4mm;font-size:9pt}
.kit{background:#e5f4ef;padding:2mm 3mm;color:#07594f;font-size:9.6pt;border-left:1mm solid #08796f}
article{display:grid;grid-template-columns:12mm 1fr;gap:2mm;border-bottom:.2mm solid #c7dbdd;padding:3mm 0}
article h2{font-size:12.3pt;margin-bottom:1mm;line-height:1.3}article h2 a{color:#123349}
article small{font-size:9pt;font-weight:400;color:#526978;margin-left:3mm}article h2 .ref{font-size:9pt;float:right;color:#006f67}
article i{font:700 11pt/7.4mm "Noto Sans CJK SC";text-align:center;color:white;background:#007267;border-radius:1mm;display:block}
article u{display:block;margin:2.6mm auto;width:4.2mm;height:4.2mm;border:.3mm solid #658995;border-radius:.65mm}
article p{margin:0 0 1.05mm}article .check{color:#175c55;font-size:9.9pt}article .check b{color:#087367}
aside{background:#fff2df;color:#804113;margin-top:3mm;font-size:10pt;line-height:1.47;padding:2.3mm 3.3mm}
.tight article{padding:1.9mm 0;font-size:10pt;line-height:1.42}.tight article .check{font-size:9.6pt}.tight figure img,.tight figure svg{height:44mm}
.tighter article{padding:1.55mm 0;font-size:9.7pt;line-height:1.37}.tighter .check{font-size:9.4pt}.tighter figure img,.tighter figure svg{height:38mm}
.tighter aside{font-size:9.5pt}
.cover{height:83mm;display:flex;background:#edf5f6;margin:4mm 0 3mm;align-items:stretch}.cover img{width:119mm;object-fit:contain}
.cover .stats{background:#10384c;flex:1;color:white;padding:5mm}
.stats b{display:block;font-size:15pt;color:#a8e7d4;margin-top:3mm}
.index a{display:grid;grid-template-columns:12mm 1fr 23mm 20mm;align-items:center;padding:2mm 0;border-bottom:.2mm solid #cededf;gap:1mm}
.index span{font-size:9.5pt;color:#416475;text-align:right}.index b{color:#10384c}.heading{margin:4mm 0 1mm;font-size:12.5pt}
.task{padding:1.8mm 0;border-bottom:.2mm solid #c9d9d8;font-size:10.1pt;line-height:1.39}.task b{color:#006f67}.tight .task{font-size:9.6pt;padding:1.4mm 0}.tighter .task{font-size:9.5pt;padding:1.2mm 0}
.form{padding:3mm 1mm;line-height:2.1;color:#476575;font-size:10pt}
"""
def qr(t):
    code=qrencoder.QRCode(4,qrencoder.QRErrorCorrectLevel.M)
    code.addData(t)
    code.make()
    n=code.getModuleCount()
    d=''.join(f'M{x} {y}h1v1h-1Z' for x in range(n) for y in range(n) if code.isDark(y,x))
    return f'<a class="qr" href="{t}"><svg viewBox="-4 -4 {n+8} {n+8}"><path d="{d}"/></svg></a>'

def svg(inner):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 250" font-size="16" font-family="Noto Sans CJK SC" fill="#123349">'+inner+'</svg>'

drawings={
'bevel':svg('''<rect x="25" y="87" width="182" height="57" fill="#b8d9dc" stroke="#133f50"/><path d="M207 87H416V144H264Z" fill="#fff" stroke="#133f50"/>
<path d="M207 87V144H264Z" stroke="#db6826" fill="#ffdfbc" stroke-dasharray="5 3"/>
<path d="M90 80H325" stroke="#00776c" stroke-width="10"/>
<g text-anchor="middle"><text x="207" y="50" fill="#00776c" font-weight="bold">顶面胶带跨缝 10 + 10</text>
<text x="119" y="123">固定主翼 A</text><text x="339" y="123">活动舵面 E</text>
<text x="229" y="139" font-size="13">45°</text>
<path d="M207 152V184 M264 152V184 M207 176H264" stroke="#9d460a" fill="none"/>
<text x="235" y="203" fill="#9d460a">底面退 5</text>
<text x="155" y="175">X464</text><text x="312" y="175">X469</text></g>'''),
'pin':svg('''<text x="220" y="30" text-anchor="middle" font-weight="bold">iA6B　按同一竖列插三针</text>'''+''.join(
    f'<text x="{x}" y="61" text-anchor="middle">{t}</text><rect x="{x-32}" y="70" width="64" height="111" rx="8" fill="#163c50"/>'+''.join(
    f'<circle cx="{x}" cy="{y}" r="10" fill="{col}"/>' for y,col in [(90,'#ffc45b'),(125,'#f76a64'),(160,'#b5dbe0')])
    for x,t in [(128,'CH1 右'),(234,'CH2 左'),(340,'CH3 电调')])+'''
    <text x="23" y="96">S 信号</text><text x="23" y="131">＋电源</text><text x="23" y="166">− 负极</text>
    <text x="220" y="218" text-anchor="middle" fill="#934012">核对实物印记，3S 不直插接收机</text>'''),
'nose':svg('''<rect x="135" y="44" width="168" height="168" stroke="#153946" fill="#fff1db" stroke-width="2"/>
<path d="M219 44V212 M135 118H303" stroke="#087467" stroke-dasharray="5 4"/><path d="M209 118H229 M219 108V128" stroke="#c24b1b" stroke-width="3"/>
<text x="218" y="29" text-anchor="middle">50</text><text x="169" y="110">25</text><text x="253" y="110">25</text>
<path d="M120 44H99V118H120" fill="none" stroke="#934012"/><text x="48" y="86">22</text><text x="315" y="123">轴心</text>
<text x="219" y="183" text-anchor="middle" font-size="15">十字只标中心</text><text x="217" y="238" text-anchor="middle" fill="#934012">孔位按实物转印</text>'''),
'glue':svg('''<text x="26" y="34" font-weight="bold">胶面看材料，先试粘</text>'''+''.join(f'<rect x="23" y="{y}" width="394" height="45" rx="6" fill="white"/><rect x="23" y="{y}" width="6" height="45" fill="{col}"/><text x="44" y="{y+28}" font-weight="bold" fill="{col}">{t}</text><text x="160" y="{y+28}">{u}</text>' for y,col,t,u in [(55,'#00716a','泡沫胶','PP 贴 PP、木片或碳杆'),(112,'#6a4d94','环氧 AB','木贴木、木片跨贴碳杆'),(169,'#a34b12','纤维带','压紧、耐磨、柔性铰链')])),
}
labels=[
 ('markTop','正面 · 机头朝上，青色是基准','markBottom','反面 · 机头朝上，左右互换','旧 X351 不用。木脚试位看 6.6。两侧斜杆各从 X45、离中线 20 连到 X313、离中线 304。'),
 ('glue','接头选胶速查','joint','示例 · 木盖 Q 要跨贴三处','两组试片约 10 分钟动手。开放时间、压合和完全固化时间分别按胶瓶说明，不能用手摸干代替固化。'),
 ('nose','P0 正面定位示意 · 不作钻模','motor','试摆螺母、护圈与电调净空','切割用末两页 1:1 图。P0 暂按厚 3。电机支架、过线路径和后轴避让都要对实物再钻。'),
 ('innerFit','短钉从架背进入固定端','blocks','左侧两座 · 前座中间过线','孔距与紧固件看实物。主体和木座排料见末两页。前座线口试穿不过时，先改纸样。'),
 ('rods','翼底 · 四根杆上下布置','joint','左后节点 · Q 压 J、斜杆、RB','前盖 V 同时贴 U 和斜杆。盖片区留裸材，先确认接头贴合再施胶。'),
 ('strap','仅示带路 · 隐去主翼与舱壁','skid','B1 贴两层纤维带，无木条','穿带口不能照示意图开。先用绳和假块试出实际位置与长度，护好所有受压棱边。'),
 ('wall','左壁试穿点 · 孔径随插头','bevel','侧剖 · 只削橙色三角部分','两端各 1 是横向舵端间隙。贴带先固定上棱，确认四个方向都不卡，切勿粘死活动面。'),
 ('seatPlan','左翼俯视 · 前两脚和后座底','port','沿线看前座 · 先试插头','先试件后装机。木座不粘横杆压带，线口和座钉下方要保留检修空间。'),
 ('motorStack','两组螺钉 · 金色内圈、蓝色外圈','motorBack','从舱内检查螺母、护圈和电调','只有外圈紧固件穿 P0。所有孔位仍需复核。安装架或螺丝不同，先按实物改试板。'),
 ('electric','机舱俯视 · 鼻向左','servo','双耳螺钉可拆，机壳免胶','图示线束只表示走向。电机三根线仍要断开，各自绝缘。舵机胶层未完全固化不得加载。'),
 ('pin','以接收机外壳标记为准','wires','两侧舵机分别接入接收机','通电顺序是先遥控、后接电调电池。断电先拔电池、再关遥控。调混控和回中时不要连接动力三相。'),
 ('servoStack','装臂前确认机壳与木座紧固','link','臂孔与舵角孔对线，杆长现场量','舵角底座不能压住铰带。上孔试对铰线，实际舵角形状不明时先做纸样试摆。'),
 ('lid','左铰链、右折耳、独立斜盖','cg','橙线是重心试位，机头朝左','电池 X129 试摆时约 574.7 g、X188.8。偏差按实物查明。地检通过仍需另核动力、结构和配平。')
]
def footer(p):
    return f'<footer><b>DD01　/　纸燕 840　·　修订 B</b><span>尺寸 mm　·　图为示意，末两页 1:1</span><b>{p:02} / 18</b></footer>'

def images(directory):
    def img(name):
        if name in drawings: return drawings[name]
        return '<img src="data:image/png;base64,'+base64.b64encode((directory/(name+'.png')).read_bytes()).decode()+'">'
    return img

def booklet(directory):
    img=images(directory)
    index=''.join(f'<a href="{site}#{c["n"]}.1"><strong>{c["n"]:02}</strong><b>{c["title"]}</b><span>{c["time"]} 分</span><span>{n}</span></a>' for c,n in zip(chapters,['02','03','04–05','06','07','08–09','10–13','14']))
    pages=[f'''<section><div class="main"><header>{qr(site)}<em>DD01　 /　 纸燕 840　 ·　 v0.4　 修订 B</em>
    <h1>从裁好板到地面检查</h1><p>8 个阶段，48 步。扫码打开可旋转模型，点页内步骤标题直接跟做。</p></header>
    <div class="cover">{img('full')}<div class="stats">本次只备这些结构件<b>17 件 PP 板</b>沿用已裁轮廓<b>37 片椴木</b>试排 4 张 100 × 50 原板<b>4 段碳杆</b>3 根 Ø3 实心米杆</div></div>
    <div class="kit"><b>第一次只做第 1 阶段。</b>　窄鼻中点为 X0，沿中线向后量 X。D 是离中线的横向距离。从机尾看机头分左右。数字编号沿用整机图，L 为左、R 为右。</div>
    <h2 class="heading">制作目录　·　动手估算 9 小时 15 分</h2><div class="index">{index}
    <a href="{site}DD01-Lite-wood.pdf"><strong>附</strong><b>主体 11 片与木座 26 片 · 1:1</b><span>横向</span><span>17–18</span></a></div>
    <aside>第 15–16 页是舵机和电机安装详图。另留画画、固化、返工和测试时间。成人操作电气、胶和刀锯。全程拆桨，电机三相断开并分别绝缘。仅在规定检查环节接电。</aside></div>{footer(1)}</section>''']
    groups=[]
    for ch in chapters:
        plan={3:[(4,'主体备料、转印外孔'),(8,'桌上试锁、制作木座')],6:[(4,ch['title']),(8,'木座导孔、试摆和粘接')],7:[(3,'电机、穿板件和电调'),(6,'电池、接收机和舵机'),(9,'接线、混控和回中'),(11,'装臂、舵角与钢丝')]}
        start=0
        for end,title in plan.get(ch['n'],[(len(ch['steps']),ch['title'])]):
            groups.append((ch,ch['steps'][start:end],title))
            start=end
    assert len(labels)==len(groups)==13
    for j,((ch,steps,title),(a,b,c,d,note)) in enumerate(zip(groups,labels)):
        rows=''
        for s in steps:
            ref=''
            if s['ref']:
                text,url=data['refs'][s['ref']]
                if s['id']=='7.2':text='魔术贴剖面图'
                ref=f'<a class="ref" href="{data["base"]+url}">{text} ↗</a>'
            rows+=f'''<article><div><i>{s['id']}</i><u></u></div><div><h2>{ref}<a href="{site}#{s['id']}">{s['title']}</a><small>{s['min']} 分</small></h2>
            <p>{h(s['action'])}</p><div class="check"><b>检查　</b>{h(s['check'])}</div></div></article>'''
        extra=''
        if j==0:
            extra="""<h2 class="heading">桌上分四堆　·　对照字母找件</h2>
            <div class="form">□　4 件　A 主翼　＋　T0 中段、TL 和 TR 两端固定后缘<br>
            □　5 件　EL、ER 活动舵面　＋　FL、FR 翼尖立板　＋　K 中央折片<br>
            □　4 件　SL、SR 舱壁　＋　H 翻盖　＋　C 斜后盖<br>
            □　4 件　B0 腹脊　＋　B1 滑靴底　＋　GL、GR 两侧补片</div>"""
        if j==1:
            extra="""<h2 class="heading">拿起一个接头，先看两面是什么</h2>
            <div class="form"><b>防火墙 P0</b>　贴主翼鼻端的窄条用泡沫胶。贴四个木端面的位置用 AB 胶。<br>
            <b>碳杆</b>　长边贴 PP 用泡沫胶。端头抵木、木片跨压碳杆用 AB 胶。<br>
            <b>舵面</b>　活动缝只用纤维带作铰链。斜面和间隙里都不灌胶。<br>
            <b>可拆件</b>　电池、接收机、舱盖留出拆换空间，先试插拔再固定。</div>
            <h2 class="heading">记下完全固化后的结果</h2>"""
            extra+='<div class="form">泡沫胶　涂胶时间 __________　可检查时间 __________　结果 __________<br>环氧胶　涂胶时间 __________　可检查时间 __________　结果 __________</div>'
        if j==12:extra='<div class="form">前 X ______　前重 ______ g　后 X ______　后重 ______ g　实测重心 X ______</div>'
        pages.append(f'''<section><div class="main"><header>{qr(site+'#'+steps[0]['id'])}<em>阶段 {ch["n"]:02} / 08　 ·　 本页约 {sum(s["min"] for s in steps)} 分钟</em>
        <h1>{title}</h1><p>{ch['goal']}</p></header><div class="plates"><figure>{img(a)}<figcaption>{b}</figcaption></figure><figure>{img(c)}<figcaption>{d}</figcaption></figure></div>
        <div class="kit"><b>准备　</b>{ch['kit']}</div>{rows}<aside>{note}</aside>{extra}</div>{footer(j+2)}</section>''')
    pages.extend(mount_cards.page(card,qr,img,site) for card in mount_cards.cards)
    html='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>纸燕 840 修订 B 装配图解</title><style>'+css+'</style><body>'+''.join(pages)+'</body></html>'
    with browser() as (b,url):
        p=b.new_page()
        p.emulate_media(media='print')
        p.set_content(html)
        p.evaluate('document.fonts.ready')
        gaps=p.evaluate("""()=>Array.from(document.querySelectorAll("section"),s=>{
         const gap=()=>s.querySelector("footer").getBoundingClientRect().top-s.querySelector(".main").getBoundingClientRect().bottom
         for(let cl of ['tight','tighter'])if(gap()<9)s.className=cl
         return [s.className,Math.floor(gap())]})""")
        print(gaps)
        assert min(k for _,k in gaps)>2
        raw=p.pdf(print_background=True,prefer_css_page_size=True)
    with fitz.open(stream=raw,filetype='pdf') as result:
        assert len(result)==16
        with fitz.open() as details:
            details.insert_pdf(result,from_page=14,to_page=15)
            details.set_metadata({'title':'DD01 B · 舵机与电机安装图'})
            details.save(out/'DD01-Lite-mounts.pdf',deflate=True,garbage=4)
            for i,card in enumerate(mount_cards.cards):
                details[i].get_pixmap(dpi=172).save(out/('DD01-Lite-'+card[0]+'.png'))
        with fitz.open(out/'DD01-Lite-wood.pdf') as wood:
            result.insert_pdf(wood)
        result.set_toc([[1,'从裁好板到地面检查',1]]+[[1,f"{ch['n']:02}  {title}",j+2] for j,(ch,_,title) in enumerate(groups)]+[[1,"舵机固定",15],[1,"电机固定",16],[1,"主体 11 片",17],[1,"木座 26 片",18]])
        result.set_metadata({'title':'纸燕 840 · 修订 B 48 步装配教程','author':'DD01'})
        result.xref_set_key(result.pdf_catalog(),'ViewerPreferences','<</PrintScaling/None/Duplex/Simplex>>')
        result.save(out/'DD01-Lite-guide.pdf',deflate=True,garbage=4)
if __name__=='__main__':
    if os.getenv('LITE_FIGS'):
        booklet(Path(os.environ['LITE_FIGS']))
    else:
        wood11.generate()
        with tempfile.TemporaryDirectory(dir=out) as d:
            capture(Path(d))
            booklet(Path(d))
