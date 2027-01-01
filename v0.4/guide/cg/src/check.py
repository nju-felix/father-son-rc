"""Serve local DD01 files through intercepted requests for offline Playwright checks."""
from pathlib import Path
from shutil import which
from playwright.sync_api import sync_playwright
from os import environ
base='https://nju-felix.github.io/father-son-rc/guide/'
root=Path(__file__).resolve().parents[2]
def route(r):
    url=r.request.url.split('#')[0].split('?')[0]
    if not url.startswith(base):return r.abort()
    file=root/url[len(base):]
    if file.is_dir():file=file/'index.html'
    if file.is_file():return r.fulfill(path=file)
    return r.abort()
def snap(p,name):
    if 'REPORT_DIR' in environ:p.screenshot(path=Path(environ['REPORT_DIR'])/(name+'.png'))
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=which('chromium'),args=['--enable-unsafe-swiftshader'])
    for width,height in [(390,844),(1280,820),(320,740)]:
        errors=[]
        p=browser.new_page(viewport={'width':width,'height':height})
        p.route('**/*',route)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.set_default_timeout(15000)
        p.goto(base+'#step-10')
        p.wait_for_selector('body[data-ready=true]')
        p.wait_for_selector('#viewBalance')
        p.click('#viewBalance')
        p.wait_for_selector('#btnCG')
        assert p.url.endswith('#step-10/cg')
        p.reload()
        p.wait_for_selector('body[data-ready=true] #btnCG')
        p.wait_for_timeout(550)
        snap(p,'model'+str(width))
        assert p.locator('#btnCG').get_attribute('class').endswith('on')
        p.click('#btnCG')
        assert 'on' not in p.locator('#btnCG').get_attribute('class')
        p.click('#viewBalance')
        p.click('#btnReset')
        p.evaluate("location.hash='step-9'")
        p.wait_for_selector('#servoCn')
        assert not p.locator('#balanceGuide').is_visible()
        p.evaluate("location.hash='step-10'")
        p.wait_for_selector('#viewBalance')
        p.click('#balanceGuide a[href="./cg/"]')
        p.wait_for_url(base+'cg/')
        p.wait_for_load_state('load')
        assert p.evaluate('[...document.images].every(i=>i.naturalWidth>0)')
        assert not p.evaluate('document.documentElement.scrollWidth>innerWidth')
        snap(p,'page'+str(width))
        p.click('#example')
        assert '3.36' in p.inner_text('#advice') and '1.49' in p.inner_text('#ratio')
        for _ in range(2):
            p.click('#alarmMass')
            assert p.input_value('#mass')=='565.6' and p.input_value('#read')==''
            p.click('#example')
            assert '3.41' in p.inner_text('#advice') and '1.47' in p.inner_text('#ratio')
        p.click('#baseMass')
        assert p.input_value('#mass')=='557' and p.input_value('#read')==''
        p.click('#example')
        p.fill('#mass','536')
        assert '3.23' in p.inner_text('#advice')
        p.fill('#pack','540')
        assert '核对重量' in p.inner_text('#advice')
        p.fill('#pack','165.8')
        p.fill('#mass','557')
        for mode,val,expected in [('spar',139,'接近'),('spar',140,'往机尾'),('nose',190,'往机头'),('tail',338,'接近'),('nose',-1,'超出'),('nose',185,'往机尾')]:
            p.select_option('#mode',mode)
            p.fill('#read',str(val))
            assert expected in p.inner_text('#advice')
        p.evaluate('document.querySelector("#calc").scrollIntoView()')
        snap(p,'calc'+str(width))
        p.click('#clear')
        assert p.input_value('#read')==''
        assert not errors,errors
        print('PASS',width,flush=True)
        p.close()
    browser.close()
