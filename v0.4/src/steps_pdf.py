"""Print the checklist data one workshop chapter per A4 sheet."""
import json
import shutil
import subprocess
from html import escape
from pathlib import Path
import fitz
from reportlab.graphics.barcode import qrencoder
from playwright.sync_api import sync_playwright

SRC=Path(__file__).resolve().parent
OUT=SRC.parent/'DD01-v04-steps.pdf'
SITE='https://nju-felix.github.io/father-son-rc/#'
data=json.loads(subprocess.check_output(['node','--input-type=module','-e',
    """import {lessons,minutes,effort,total} from './steps.js'
    import {linkText} from './step-links.js'
    import {jobs} from './guide-data.js'
    for(const [i,c] of lessons.entries()){
        c.mins=minutes(c)
        for(const [j,s] of c.items.entries()){
            s.refs=s.links.map(id=>[id,linkText(id)])
            const job=jobs.find(t=>t.key===(i+1)+'.'+(j+1))
            s.fit=job.links.filter(([,url])=>url.includes('DD01-v04-fit.pdf')||url.endsWith('DD01-v04-rods.pdf'))
               .map(([title,url])=>[url,title.split(' · ')[0]])
        }
    }
    console.log(JSON.stringify({lessons,effort,total}))"""],cwd=SRC))
chapters=data['lessons']

def qr(url):
    code=qrencoder.QRCode(4,qrencoder.QRErrorCorrectLevel.M)
    code.addData(url)
    code.make()
    n=code.getModuleCount()
    d=''.join(f'M{x} {y}h1v1h-1Z' for x in range(n) for y in range(n) if code.isDark(y,x))
    return f'<a class="qr" href="{url}"><svg viewBox="-4 -4 {n+8} {n+8}"><path d="{d}"/></svg></a>'

style="""
@page{size:A4 portrait;margin:0}
*{box-sizing:border-box}
body{margin:0;color:#11364a;font:10.4pt/1.47 "Noto Sans CJK SC",sans-serif;font-variant-numeric:tabular-nums}
section{width:210mm;height:296.7mm;padding:11mm 14mm;position:relative;break-after:page}
section:last-child{break-after:auto}
header{position:relative;border-bottom:1.6pt solid #126962;min-height:29mm;padding-right:29mm}
a{color:#00675d;text-decoration:none}
.qr{position:absolute;right:-2mm;top:-1.7mm;width:27mm;height:27mm}
header div{font-weight:bold;font-size:9.5pt;letter-spacing:.7px;color:#006c61}
h1{font-size:18.5pt;line-height:1.25;margin:1.7mm 0}
header p{color:#446071;font-size:9.6pt}
p{margin:0}
footer{position:absolute;bottom:9.5mm;left:14mm;right:14mm;display:flex;justify-content:space-between;border-top:.35mm solid #9bb5ba;padding-top:2.3mm;font-size:9pt;color:#496774}
footer b{color:#00655c}
aside{color:#155c5a;background:#e9f5f1;padding:2.1mm 3.1mm;margin:2.8mm 0 1mm;border-left:2pt solid #178479}
article{border-bottom:.22mm solid #b9ccce;padding:2mm 0 2.3mm}
article:last-child{border:0}
h2{margin:0 0 .5mm;display:flex;align-items:center;gap:2mm;font-size:12pt;line-height:1.4}
h2:before{content:'';width:3.4mm;height:3.4mm;border:1.1pt solid #407580}
h2 b{color:#006d66}
h2 small{margin-left:auto;color:#5a6e79;font-weight:normal;font-size:9.4pt}
.kit{color:#426372;font-size:.94em;margin-bottom:.45mm}
.pass{color:#0a665f;margin-top:.4mm}
.warn{color:#974119;margin-top:.4mm}
.refs{font-size:8.7pt;line-height:1.4;color:#00665e;margin-top:.6mm}
.refs a{border-bottom:.2mm solid #8dbeb8;white-space:nowrap;display:inline-block;margin-right:3mm}
.memo{position:absolute;bottom:22mm;left:14mm;right:14mm;border-bottom:.25mm solid #b9ccce;border-top:.25mm solid #b9ccce;line-height:11mm;color:#557179;font-size:9.3pt}
.memo b{color:#146861;margin-right:5mm}
section.tight article{font-size:10pt;line-height:1.4;padding:1.75mm 0}
section.tight h2{font-size:11.6pt}
section.dense article{font-size:9.6pt;line-height:1.36;padding:1.35mm 0}
section.dense .refs{font-size:8.3pt}
table{width:100%;border-collapse:collapse;margin:5mm 0;font-size:10.8pt}
td,th{padding:2.65mm 2mm;border-bottom:.25mm solid #c5d5d9;text-align:left}
th{background:#173c4f;color:white}
td:first-child{font-weight:bold;color:#007269}
td:last-child,th:last-child{text-align:right}
.note{margin:4mm 0 1mm;color:#006962;font-size:12pt;font-weight:bold}
.key{padding-left:3mm;border-left:2pt solid #b94b18;margin-top:3mm}
"""
def section(i,title,caption,content):
    url=SITE+('steps-'+str(i) if i else 'steps')
    label=f'第 {i:02} 章' if i else '制作目录'
    memo='<div class="memo"><b>本章记录</b>日期 __________　　实测 / 待处理 ______________________________________________</div>' if i else ''
    return f"""<section id="ch{i}"><header>{qr(url)}
    <div>DD01　/　纸燕 840　·　v0.4 R7　　 {label}</div><h1>{title}</h1><p>{caption}</p></header>
    <main>{content}</main>{memo}
    <footer><a href="#ch0">返回目录</a><span>扫码进入手机清单　·　单位 mm　·　仅供制作和地面检查</span>
    <b>{i+1:02} / {len(chapters)+1:02}</b></footer></section>"""

rows=''.join(f"""<tr><td>{i:02}</td><td><a href="#ch{i}">{ch['title']}</a></td>
   <td>{ch['manual']}</td><td>{ch['mins']} 分</td><td>{i+1:02}</td></tr>""" for i,ch in enumerate(chapters,1))
pages=[section(0,'裁好板以后，按这份清单做',
   f"{len(chapters)} 个大步骤　 /　每章 5 步　 /　共 {data['total']} 步　 /　动手约 {round(data['effort']/60)} 小时",
   f"""<aside>PP 已试胶、已裁板。R7 图号链接到原尺寸安装图册。先做第 1 章，保留余料，暂不钻孔或上胶。每章可单独打印。页角二维码直达对应清单，点每步的 3D 链接可看接头。</aside>
   <table><thead><tr><th>章</th><th>操作</th><th>F1 手册页</th><th>动手约</th><th>本册页</th></tr></thead><tbody>{rows}</tbody></table>
   <div class="note">怎么看图，什么时候打勾</div>
   <p>从机尾向前看分左右，X 从主翼窄端中心向后量，Z 从翼板中面向上量。3D 粘贴特写中，橙色为泡沫胶，紫色为环氧 AB 胶，青色为纤维胶带，灰色为免胶固定。完成检查后才勾选。时间未含固化、等待与返工。</p>
   <div class="key"><b>先做试件。</b> 胶面与贴带面留白。按产品说明核材质，泡沫胶逐种试粘，环氧 AB 胶另用工具按比例混匀。完全固化后试剥离、抗拔与弯扭。出现松脱、软化、卡滞或净空不足时，停在对应工序。</div>
   <div class="note">工作台分工</div>
   <p>成人负责刀锯、胶、电池、电气与动力。加工前断电拆桨并移开电池。孩子可协助核编号、读尺和记重量。不得拆去动力件直接手抛或手持带桨试车。</p>""")]
for i,ch in enumerate(chapters,1):
    content='<aside>'+ch['goal']+'</aside>'
    for j,s in enumerate(ch['items'],1):
        color,label=('warn','通过再继续') if s['hold'] else ('pass','检查')
        links=''.join(f'<a href="{SITE}{h}">{escape(t)}</a>' for h,t in s['refs'])
        links+=''.join(f'<a href="{url}">{t}</a>' for url,t in s['fit'])
        content+=f"""<article><h2><b>{i}.{j}</b>{s['title']}<small>约 {s['time']} 分钟</small></h2>
        <p class="kit"><b>准备　</b>{s['kit']}</p><p>{s['work']}</p>
        <p class="{color}"><b>{label}　</b>{s['pass']}</p><div class="refs">3D　{links}</div></article>"""
    pages.append(section(i,ch['title'],f"5 个小步骤　 /　约 {ch['mins']} 分钟　 /　F1 手册第 {ch['manual']} 页",content))

html='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>DD01 纸燕 840 · v0.4 R7 从裁好板到地面检查</title><style>'+style+'</style><body>'+''.join(pages)+'</body></html>'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    pg=browser.new_page()
    pg.emulate_media(media='print')
    pg.set_content(html)
    pg.evaluate('document.fonts.ready')
    gaps=pg.evaluate("""Array.from(document.querySelectorAll('section'),el=>{
        const gap=()=>el.querySelector('.memo,footer').getBoundingClientRect().top-el.querySelector('main').getBoundingClientRect().bottom
        for(const k of ['tight','dense']) if(gap()<12) el.classList.add(k)
        return [el.id,Math.round(gap()),el.className]
    })""")
    print(gaps)
    assert all(g[1]>=6 for g in gaps)
    pg.pdf(path=str(OUT),prefer_css_page_size=True,print_background=True,tagged=True,outline=True)
    browser.close()
with fitz.open(OUT) as doc:
    assert len(doc)==len(pages)
    for i,page in enumerate(doc):
        assert len(page.get_links())>=6
        if i:
            assert f'{i}.5' in page.get_text(),i
    print(len(doc),'pages',sum(len(p.get_links()) for p in doc),'links')
