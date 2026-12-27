from playwright.sync_api import sync_playwright
from pathlib import Path
from shutil import which
dest=Path(__file__).resolve().parents[3]/'build/r31'
dest.mkdir(parents=True,exist_ok=True)
with sync_playwright() as s:
 b=s.chromium.launch(executable_path=which("chromium"),args=['--no-sandbox','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1200,'height':950})
 errors=[]
 p.on('pageerror',lambda e: errors.append(e))
 p.set_content(Path('Su27-R31-3D.html').read_text())
 assert p.locator('button').count()==10,errors
 for i in range(10):
    p.locator('button').nth(i).click()
    p.locator('canvas').screenshot(path=dest/f'{i}.png')
    print(i,p.inner_text('strong'))
 p.set_viewport_size({'width':390,'height':844});p.locator('button').nth(2).click()
 p.screenshot(path=dest/'phone.png')
 assert p.evaluate('document.body.scrollWidth<=innerWidth')
 assert not errors,errors
 b.close()
