from playwright.sync_api import sync_playwright
from pathlib import Path
import sys, shutil
with sync_playwright() as s:
 b=s.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1150,'height':1030})
 err=[];p.on('pageerror',lambda e:err.append(e))
 p.set_content(Path('out/DD01-3D.html').read_text());assert p.locator('button').count()==10,err
 p.add_style_tag(content='header,nav,footer,#key{display:none!important} main{height:100vh!important}')
 for i in ([int(i) for i in sys.argv[1:]] or range(10)):
  p.set_viewport_size({'width':1280,'height':[880,960,640,760,960,456,635,635,920,880][i]})
  p.locator('button').nth(i).evaluate('b=>b.click()')
  p.locator('canvas').screenshot(path=str(i)+'.png')
  print(i,p.locator('strong').text_content(),flush=True)
 p.set_viewport_size({'width':390,'height':844})
 p.set_content(Path('out/DD01-3D.html').read_text())
 p.locator('button').nth(2).click();p.locator('input').press('End')
 assert '174.3' in p.locator('output').text_content()
 assert p.evaluate('document.body.scrollWidth<=innerWidth')
 p.screenshot(path='mobile.png'); p.locator('button').nth(0).click(); p.screenshot(path='phone0.png')
 assert not err,err
 b.close()
