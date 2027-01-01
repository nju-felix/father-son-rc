from pathlib import Path
from playwright.sync_api import sync_playwright
from shutil import which
from os import environ
root=Path(__file__).resolve().parents[2]
base='https://nju-felix.github.io/father-son-rc/guide/'
def serve(r):
    if not r.request.url.startswith(base):return r.abort()
    f=root/r.request.url.split('#')[0][len(base):]
    if f.is_dir():f=f/'index.html'
    return r.fulfill(path=f)
with sync_playwright() as s:
    b=s.chromium.launch(executable_path=which('chromium'),args=['--enable-unsafe-swiftshader'])
    errors=[]
    for w,h in [(1320,840),(390,844)]:
        t=b.new_page(viewport=dict(width=w,height=h))
        t.on('pageerror',lambda e:errors.append(str(e)))
        t.route('**/*',serve)
        t.goto(base+'repair/')
        t.wait_for_selector('#pins button',timeout=12000)
        assert t.locator('#list button').count()==5
        assert not t.evaluate("document.documentElement.scrollWidth>innerWidth")
        for i in [0,1,2,3,4]:
            t.locator('#list button').nth(i).click()
            assert 'undefined' not in t.inner_text('#pins')
            if 'REPORT_DIR' in environ and i in [0,2]:
                t.locator('#stage').screenshot(path=str(Path(environ['REPORT_DIR'])/f'wall{w}-{i}.png'))
        t.locator('#closed').click()
        t.locator('#open').click()
        t.locator('#parts').select_option('D5')
        assert '螺母' in t.inner_text('#partName')
        assert not errors,errors
        t.close()
    b.close()
print('Repair model checked.')
