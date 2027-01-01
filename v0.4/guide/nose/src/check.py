"""Capture the actual viewer for the illustrated guide. Requires playwright + chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import tempfile,os
root=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=root.parent))
Thread(target=server.serve_forever,daemon=True).start()
d=Path(os.environ.get('N86_IMGS','/tmp/dd01-n86'))
d.mkdir(exist_ok=True)
errors=[]
with sync_playwright() as s:
 b=s.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
 page=b.new_page(viewport={'width':1420,'height':920},device_scale_factor=1.5)
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
 page.goto(f'http://127.0.0.1:{server.server_port}/nose/')
 page.wait_for_selector('#pins button')
 page.screenshot(path=str(d/'all.png'))
 for i,name in enumerate(['拆换','合装','分解','胶面','走线','正面','机身','整机']):
  page.locator('#views button').nth(i).click()
  page.locator('#stage').screenshot(path=str(d/f'v{i}.png'))
 for j in [390,320]:
  page.set_viewport_size({'width':j,'height':844})
  page.locator('#list button').first.click()
  page.screenshot(path=str(d/f'm{j}.png'))
  assert page.evaluate('document.body.scrollWidth')<=j
  for i in range(7):
   page.locator('#list button').nth(i).click()
   assert page.locator('#number').inner_text().endswith(f'0{i+1} / 07')
   assert page.evaluate('[...document.querySelectorAll("#pins button")].every(x=>x.offsetLeft>=0&&x.offsetLeft+x.offsetWidth<=document.getElementById("stage").offsetWidth+1)')
 page.locator('#spread').evaluate('e=>{e.value="0";e.dispatchEvent(new Event("input"))}')
 page.locator('#open').click()
 page.locator('#labels').click()
 for k in page.locator('#parts').evaluate('s=>[...s.options].map(x=>x.value)'):
  page.locator('#parts').evaluate('(e,k)=>{e.value=k;e.dispatchEvent(new Event("change"))}',k)
  assert page.locator('#partName').inner_text().startswith(k)
 print('Part lookups OK',page.locator('#parts option').count())
 for btn in ['wood','nylon','orig']:
  page.locator('#'+btn+'Btn').click()
  assert page.locator('#partName').inner_text().startswith('N1' if btn=='wood' else 'M1')
 b.close()
server.shutdown()
assert not errors,errors[:2]
print('Desktop, 390 & 320, steps, parts, controls OK')
