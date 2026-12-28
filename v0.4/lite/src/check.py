"""Smoke test the shipped assembly guide, drawing and embedded model."""
import csv
import json
import subprocess

import fitz

from webtest import browser
from wood11 import layout, out


def check_files(steps, base):
    with fitz.open(out/'DD01-Lite-guide.pdf') as pdf, fitz.open(out/'DD01-Lite-wood.pdf') as sheet:
        assert len(pdf)==len(pdf.get_toc())==11 and len(sheet)==1
        assert all(abs(p.rect.width*25.4/72-(297 if p.number==10 else 210))<.35 for p in pdf)
        links={l.get('uri') for p in pdf for l in p.get_links()}
        assert all(base+'lite/#'+s['id'] in links for s in steps)
        assert pdf[-1].get_pixmap().digest==sheet[0].get_pixmap().digest
        rects={tuple(round(v*25.4/72,2) for v in d['rect']) for d in pdf[-1].get_drawings()}
        assert (234,199,284,199) in rects
        for c in layout():
            x,y=12+c.u,30+(c.board-1)*55+c.v
            assert (x,y,x+c.wh[0],y+c.wh[1]) in rects
    with fitz.open(out/'DD01-Lite-marks.pdf') as overview, fitz.open(out/'DD01-Lite-transfer.pdf') as tiles:
        assert len(overview)==1 and len(tiles)==20 and base+'lite/DD01-Lite-marks.pdf' in links
        for n,page in enumerate(tiles):
            lines=page.get_drawings()
            rails=[r['rect'] for r in lines if abs(r['rect'].width*25.4/72-652)<.01]
            assert len(rails)==1 and abs(rails[0].y0*25.4/72-(357-250*((n%10)//5)))<.01
            assert any(abs(r['rect'].width*25.4/72-50)<.01 for r in lines)
    with (out/'DD01-Lite-mass.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.reader(f))[1:]
    mass=sum(float(r[2]) for r in rows)
    x=sum(float(r[2])*float(r[3]) for r in rows)/mass
    assert (len(rows),round(mass,1),round(x,1))==(44,570.1,186.9)
    b=(out/'DD01-Lite.glb').read_bytes()
    nodes={p['name'] for p in json.loads(b[20:20+int.from_bytes(b[12:16],'little')])['nodes']}
    assert all(c.code in nodes for c in layout())
    assert not nodes.intersection('PROP W0 W1 D0 D1 MF MR BF BR HF HR BBtray'.split())
    print('11 pages, all step links, ruler, cut sizes, GLB and mass passed')


def check_ui(b,url,steps,width,height):
    errors=[]
    p=b.new_page(viewport=dict(width=width,height=height),is_mobile=width<500,has_touch=width<500)
    p.set_default_timeout(10000)
    p.on('pageerror',lambda err:errors.append(str(err)))
    def ready():
        p.goto(url)
        p.wait_for_function("document.body.dataset.ready==='yes'")
    ready()
    p.click('#next')
    assert p.url.endswith('#1.2') and p.inner_text('#progress')=='0 / 34'
    p.click('#prev')
    p.click('#done')
    ready()
    assert '1.2' in p.inner_text('#kicker') and p.inner_text('#progress')=='1 / 34'
    p.click('#menu')
    assert p.locator('#list [data-to]').count()==34
    p.click('#resume')
    for step in steps:
        p.evaluate('id => location.hash=id',step['id'])
        p.wait_for_function('t=>document.querySelector("h1").textContent===t',arg=step['title'])
        assert p.locator('#cards [data-part]').count()==len(step['parts']), step['id']
        assert p.evaluate("""()=>[document.documentElement,document.querySelector('article')].every(n=>n.scrollWidth<=n.clientWidth+1)"""), step['id']
        if step['id']=='1.2':
            assert p.locator('#refs a').get_attribute('href').endswith('DD01-Lite-marks.pdf')
            p.click('[data-view=bottom]')
            assert '右翼在左' in p.inner_text('#caption')
            p.click('[data-view=top]')
            assert '左翼在左' in p.inner_text('#caption')
        if step['id']=='3.1':
            assert p.locator('#refs a').get_attribute('href').endswith('DD01-Lite-wood.pdf')
            p.click('#explode')
            p.locator('#cards button').first.click()
            assert 'P0' in p.inner_text('#info') or '防火墙' in p.inner_text('#info')
            p.click('[data-view=step]')
        if step['id']=='8.3':
            for j,w in enumerate(['100','200','250','100']):
                p.fill('#w'+str(j),w)
            assert 'X150.0' in p.inner_text('#result')
            p.fill('#w2','50')
            assert '核对' in p.inner_text('#result')
    p.click('#next')
    p.click('#resume')
    assert '1.2' in p.inner_text('#kicker')
    assert not errors, errors
    p.close()
    print(width,height,'34 views, parts, progress, menu, CG and validation passed')


if __name__=='__main__':
    code="import {steps,base,chapters} from './lessons.js'; console.log(JSON.stringify([steps,base,chapters.length]))"
    steps,base,count=json.loads(subprocess.check_output(['node','--input-type=module','-e',code],cwd=out/'src'))
    assert (count,len(steps),sum(s['min'] for s in steps))==(8,34,315)
    check_files(steps,base)
    with browser() as (b,url):
        for size in [(375,812),(1366,850)]:
            check_ui(b,url,steps,*size)
