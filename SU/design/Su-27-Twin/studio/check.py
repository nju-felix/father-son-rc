"""Run with python check.py [quick|release]. Reads a local file, with no server."""
from pathlib import Path
import json,struct,sys,shutil
from playwright.sync_api import sync_playwright
target=Path(__file__).resolve().parents[1]
build=target.parents[1]/'build'/'studio'
build.mkdir(exist_ok=True,parents=True)
mode=sys.argv[1] if len(sys.argv)>1 else 'check'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1440,'height':930})
 errors=[]
 page.on('console',lambda m:print(m.type,m.text[:250],flush=True) if m.type in ('error','warning') else None)
 page.on('pageerror',lambda e: (errors.append(str(e)),print(e,flush=True)))
 page.route('https://**',lambda r:r.abort())
 page.set_content((target/'Su27-PP5-3D.html').read_text())
 page.wait_for_function("!!document.querySelector('#mm').textContent",timeout=7000)
 page.wait_for_timeout(400)
 page.screenshot(path=build/'desktop.png')
 assert page.evaluate('!!window.pp5')
 assert page.evaluate('pp5.craft.panels.length')==23 # includes 6 hinged surfaces
 assert page.evaluate('pp5.views.length')==12
 assert page.evaluate('pp5.craft.panels.every(p=>p.m.geometry.groups.every(g=>g.count>0))')
 (build/'views.json').write_text(json.dumps(page.evaluate('pp5.views'),ensure_ascii=False))
 page.click('#pins button:first-child')
 assert page.locator('#focus').is_visible()
 page.click('#clear')
 page.click('#list')
 assert page.locator('#bom').is_visible()
 page.keyboard.press('Escape')
 page.click('nav button:last-child')
 page.eval_on_selector('#plane',"e=>{e.value='1075';e.dispatchEvent(new Event('input'))}")
 assert '2.3 mm' in page.inner_text('#gap')
 page.eval_on_selector('#plane',"e=>{e.value='1050';e.dispatchEvent(new Event('input'))}")
 assert '重叠 0.2 mm' in page.inner_text('#gap')
 page.click('#reset')
 page.eval_on_selector('#spread',"e=>{e.value='65';e.dispatchEvent(new Event('input'))}")
 assert page.evaluate('pp5.craft.units.N.position.x') < -100
 page.click('#reset')
 page.click('#open')
 assert not page.evaluate('pp5.craft.units.H.visible')
 page.click('#reset')
 # Generate clean figures, retaining model-space leaders and the zoom-accurate ruler.
 if mode=='release':
  page.set_viewport_size({'width':1600,'height':1000})
  style=page.add_style_tag(content="header,nav,footer,aside,.toolbar,.stamp{display:none!important}main{display:block}#stage{flex:none;height:100vh;width:100vw}#pins button{font-size:17px;padding:6px 11px}#ruler{font-size:16px}")
  page.wait_for_timeout(250)
 for i in range(12):
  page.evaluate('(i)=>{pp5.preset(i);pp5.draw()}',i)
  page.locator('#stage').screenshot(path=build/f'v{i}.png')
  if mode=='quick' and i==0:break
 if mode=='release':
  style.evaluate('s=>s.remove()')
  page.wait_for_timeout(200)
 page.evaluate('pp5.preset(0)')
 with page.expect_download() as dl:page.click('#glb')
 glb=build/'Su27-PP5.glb'
 dl.value.save_as(glb)
 buf=glb.read_bytes()
 assert struct.unpack_from('<4sII',buf)==(b'glTF',2,len(buf))
 data=json.loads(buf[20:20+struct.unpack_from('<I',buf,12)[0]])
 print('GLB',len(buf),len(data['meshes']),len(data['images']),flush=True)
 assert len(data['meshes'])>100 and len(data['images'])>5
 if mode=='release':shutil.copy(glb,target/glb.name)
 page.set_viewport_size({'width':390,'height':844})
 page.wait_for_function("!!document.querySelector('#mm').textContent",timeout=7000)
 page.wait_for_timeout(400)
 page.screenshot(path=build/'phone.png',full_page=True)
 assert page.evaluate('document.body.scrollWidth<=innerWidth')
 assert not errors, errors
 b.close()
