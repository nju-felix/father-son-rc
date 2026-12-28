from pathlib import Path
from webtest import browser
import json
import subprocess

root=Path(__file__).resolve().parents[1]
def capture(tmp):
    views=json.loads(subprocess.check_output(['node','--input-type=module','-e',
        "import {views} from './views.js';console.log(JSON.stringify(Object.keys(views)))"],cwd=root/'src'))
    with browser() as (b,url):
        page=b.new_page(viewport={'width':1120,'height':675})
        page.on('pageerror',lambda err:print(err))
        page.goto(url)
        page.wait_for_function('document.body.dataset.ready==="yes"', timeout=12000)
        for name in views:
            page.evaluate('s=>window.plate(s)',name)
            page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
            page.screenshot(path=tmp/(name+'.png'))
        page.close()
