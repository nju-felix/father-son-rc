from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parents[2]
work=out.parents[1]/'build'/'nose'
work.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1350,'height':900})
 errs=[]
 page.on('pageerror',lambda e: (errs.append(str(e)),print(e)))
 page.set_content((out/'Su27-PP5-nose.html').read_text())
 page.wait_for_function("!!window.prototypeView")
 page.screenshot(path=work/'test.png')
 page.add_style_tag(content='header,footer,nav,aside,#name{display:none}main{height:100vh}')
 page.set_viewport_size({'width':1400,'height':710})
 for i,j in [(2,0),(0,1),(2,1),(3,1),(3,4),(1,1),(2,2),(2,3)]:
  page.evaluate('([i,j])=>prototypeView(i,j)',[i,j])
  page.screenshot(path=work/f'{i}{j}.png')
 assert not errs,errs
 b.close()
