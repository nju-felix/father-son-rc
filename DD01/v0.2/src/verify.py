from pathlib import Path
from playwright.sync_api import sync_playwright
from layout import OUT,balance,clearance
import shutil, json, struct
pic=OUT/'views';pic.mkdir(exist_ok=True)
with sync_playwright() as s:
 b=s.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--no-sandbox'])
 p=b.new_page(viewport={'width':1380,'height':880},accept_downloads=True)
 err=[];p.on('pageerror',lambda e:err.append(str(e)))
 p.set_content((OUT/'DD01-v02-3D.html').read_text())
 p.set_default_timeout(10000)
 assert p.locator('nav button').count()==9,err
 def view(i):p.locator('nav button').nth(i).evaluate('el=>el.click()')
 def change(q,value):p.locator(q).evaluate('(el,v)=>{el.value=v;el.dispatchEvent(new Event("input"))}',str(value))
 def txt(q):return p.locator(q).text_content()
 p.screenshot(path=str(pic/'viewer.png'))
 for n in (118,140,166):
  for t in (0,10,20):
   change('#bat',n);change('#tail',t)
   mass,x=balance(n,tail=t)
   assert txt('#cg')==f'X{x:.1f}' and txt('#mass')==f'{mass:.1f}'
 p.locator('#ledger').click()
 for i in [15,16,17]:change('tbody tr:nth-child('+str(i+1)+') td:nth-child(2) input',0)
 change('#bat',140);change('#tail',0)
 assert txt('#cg')=='X204.4',txt('#cg')
 p.locator('#defaults').click();p.locator('#close').click()
 assert txt('#cg')=='X169.4'
 with p.expect_download(timeout=30000) as dl:p.locator('#save').click()
 dl.value.save_as(str(OUT/'DD01-v02.glb'))
 data=(OUT/'DD01-v02.glb').read_bytes()
 assert data[:4]==b'glTF' and len(data)==struct.unpack_from('<I',data,8)[0]
 obj=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
 print('glb meshes',len(obj['meshes']),flush=True)
 assert len(obj['meshes'])>65
 p.set_viewport_size({'width':390,'height':844})
 p.locator('nav button').nth(6).click()
 for a in [0,5,10,15]:
  change('#pitch',a)
  assert f'{clearance(-a):.1f}' in txt('#hint')
 assert p.evaluate('document.body.scrollWidth<=innerWidth')
 p.screenshot(path=str(pic/'mobile.png'),full_page=True)
 change('#pitch',0)
 p.add_style_tag(content='header,nav,footer,aside,.actions,#pick,small{display:none!important}main{display:block}section{height:100vh!important;min-height:0}')
 for i,h in enumerate([1040,1660,930,938,990,1420,650,1240,920]):
  p.set_viewport_size({'width':1440,'height':h});view(i)
  p.wait_for_timeout(180)
  p.screenshot(path=str(pic/f'v{i}.png'))
  print(i,txt('h2'),flush=True)
 assert not err,err
 b.close()
