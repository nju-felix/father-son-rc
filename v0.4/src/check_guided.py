"""Exercise the guided build in an isolated browser without changing anybody's checklist."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from functools import partial
import json
import shutil
import subprocess
import sys
from playwright.sync_api import sync_playwright

src = Path(__file__).resolve().parent
root = src.parent
if len(sys.argv)>1:
    url=sys.argv[1]
else:
    class LocalViewer(SimpleHTTPRequestHandler):
        def log_message(self,*args):
            pass
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(LocalViewer,directory=str(root)))
    Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/DD01-v04-3D.html'
jobs = json.loads(subprocess.check_output(['node','--input-type=module','-e',"""
import {jobs,detailTitle,pp} from './guide-data.js'
import {bonds} from './bonds.js'
import assert from 'node:assert/strict'
assert.equal(pp.length,17)
assert.equal(jobs.length,55)
assert.equal(new Set(jobs.map(j=>j.goal)).size,jobs.length)
for(const j of jobs)for(const r of j.refs)assert(detailTitle(r)&&!detailTitle(r).includes('undefined'))
for(const b of bonds)assert(jobs.some(j=>j.refs.some(r=>r.split('-')[1]===b.id)),b.id)
console.log(JSON.stringify(jobs.map(t=>({hash:t.hash,key:t.key,hold:t.hold}))))
"""],cwd=src))

def run(p):
    errors=[]
    p.set_default_timeout(13000)
    p.on('pageerror',lambda e:errors.append(str(e)[:200]))
    def click(q):
        p.locator(q).first.click()
    def focus(n):
        assert p.locator('#buildStep').is_visible()
        assert p.inner_text('#buildBody h2').startswith(jobs[n]['key']+'\u3000'),p.inner_text('#buildBody h2')
    def snap(which):
        if len(sys.argv)==1:
            p.wait_for_timeout(250)
            p.screenshot(path=root/'views'/('guide-'+which+'.png'))
    p.goto(url+'#build')
    p.wait_for_function('document.body.dataset.ready==="true"')
    focus(0)
    assert p.locator('.bins [data-picture]').count()==17
    snap('start')
    click('.bins [data-picture="T0"]')
    assert p.locator('#bonding').is_visible()
    click('#guideOpen')
    focus(0)
    click('#gPreview')
    focus(1)
    assert p.inner_text('#buildBar span')=='0 / 55'
    click('#gAdvance')
    focus(0)
    click('#gAdvance')
    focus(1)
    p.goto(url+'#build')
    p.reload()
    p.wait_for_function('document.body.dataset.ready==="true"')
    focus(1)
    click('#gAdvance')
    focus(2)
    snap('tail')
    click('[data-menu]')
    assert p.locator('#menuList details').count()==11
    click('#menuClose')
    click('#gRefs')
    assert p.locator('#buildBody').evaluate('e=>e.scrollTop>0')
    click('[data-learn="bond-ER"]')
    assert p.locator('#bonding').is_visible()
    click('#guideOpen')
    focus(2)
    assert p.locator('#buildBody').evaluate('e=>e.scrollTop>0')
    click('#gAdvance')
    focus(3)
    click('[data-flip-plate]')
    assert '翼底' in p.inner_text('#buildPlate')
    click('#gAdvance')
    click('.gNotes summary')
    p.locator('#noteField').fill('试片 A')
    click('#gAdvance')
    focus(5)
    assert p.locator('#buildBody .woodLinks a[href$="wood-C.pdf"]').is_visible()
    assert p.locator('#buildBody .woodLinks a[href$="wood-C.png"]').is_visible()
    for n in range(1,5):
        assert p.locator(f'#buildBody .woodLinks a[href$="wood-A4.pdf#page={n}"]').count()==1
    click('#gAdvance')
    focus(5)
    assert p.locator('#confirmHold').is_visible()
    click('#gBack')
    assert p.locator('#noteField').input_value()=='试片 A'
    click('#guideOpen')
    click('#stepsOpen')
    assert p.inner_text('#taskCount')=='5 / 55'
    click('[data-guided="build"]')
    focus(5)
    print('First session, diagram, hold, notes and shared checklist OK',flush=True)
    # Check every step and return from all local references, including the plug modal.
    results=p.evaluate("""async () => {
     const el=k=>document.getElementById(k)
     const all=(q)=>Array.from(document.querySelectorAll(q))
     let tests=0
     for(let i=5;i<55;i++){
      if(el('buildStep').hidden || !el('buildBody').querySelector('.gGoal'))throw Error('No goal '+i)
      if(el('buildBody').scrollWidth>el('buildBody').clientWidth+1)throw Error('Horizontal overflow '+i)
      const refs=all('#buildBody [data-learn]').map(b=>b.dataset.learn)
      if(!refs.length)throw Error('Missing references '+i)
      for(const ref of refs){
        const key=el('buildBody').querySelector('h2').textContent
        document.querySelector('#buildBody [data-learn="'+ref+'"]').click()
        if(!el('buildStep').hidden)throw Error('No detail '+ref)
        if(ref.startsWith('plug-')){
          if(!el('plugs').open)throw Error('No plug '+ref)
          el('plugClose').click()
          await new Promise(resolve=>setTimeout(resolve,80))
        }
        if(el('buildStep').hidden)el('guideOpen').click()
        if(el('buildStep').hidden || key!==el('buildBody').querySelector('h2').textContent)throw Error('Bad return '+ref)
        tests++
      }
      if(el('confirmHold'))el('confirmHold').click()
      el('gAdvance').click()
      if(i%4===0)await new Promise(requestAnimationFrame)
     }
     return [tests,el('buildBar').querySelector('span').textContent]
    }""")
    assert results[1]=='55 / 55',results
    print('55 jobs complete, chapters 2–11 references:',results,flush=True)
    click('[data-undo]')
    assert p.inner_text('#buildBar span')=='54 / 55'
    click('#guideOpen')
    click('#guideOpen')
    focus(54)
    for slug, n in [('2-2',1),('2-2',3),('2-3',1),('2-3',4),('8-4',2),('9-2',2),('10-3',1)]:
        for mode, scope in [('build','#buildBody'),('steps','#tasks #job'+slug.split('-')[1])]:
            p.goto(url+'#'+mode+'-'+slug)
            sheet = scope+' .woodLinks a'
            p.locator(sheet+f'[href$="wood-A4.pdf#page={n}"]').wait_for()
            assert p.locator(sheet+f'[href$="wood-{n}.png"]').is_visible()
    for w,h in [(320,640),(390,844),(740,360),(1280,800)]:
        p.set_viewport_size({'width':w,'height':h})
        for n in [0,2,3,5,23,38,47]:
            p.goto(url+'#'+jobs[n]['hash'])
            p.wait_for_function("id=>document.querySelector('#buildBody h2').textContent.startsWith(id+'　')",arg=jobs[n]['key'])
            assert p.evaluate("""()=>['body','header','#buildBar','#buildBody','#buildFoot'].every(s=>{
             const e=document.querySelector(s)
             return e.scrollWidth<=e.clientWidth+1})"""),(w,h,n)
            if w==390 and n==38:snap('seat')
        click('#guideOpen')
        assert p.evaluate("document.body.scrollWidth<=innerWidth+1 && document.querySelector('header').scrollWidth<=innerWidth+1"),(w,h)
        print('Layout OK',w,h,flush=True)
    assert not errors,errors[:3]

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--enable-unsafe-swiftshader','--no-sandbox'])
    run(b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True))
    b.close()
if len(sys.argv)==1:
    server.shutdown()
    server.server_close()
