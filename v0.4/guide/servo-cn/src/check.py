"""Local, network-free checks of the reader, simulator, record and guide link."""
from pathlib import Path
import os
from shutil import which
from itertools import product
from playwright.sync_api import sync_playwright
import fitz

root=Path(__file__).resolve().parents[1]
base='https://nju-felix.github.io/father-son-rc/guide/'
url=base+'servo-cn/'
def check_route(route):
    addr=route.request.url.split('#')[0]
    if addr==url:route.fulfill(path=root/'index.html')
    elif addr==base:route.fulfill(path=root.parent/'index.html')
    else:route.abort()
def shot(loc,name):
    if 'REPORT_DIR' in os.environ:
        loc.screenshot(path=Path(os.environ['REPORT_DIR'])/(name+'.png'),animations='disabled')
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=which('chromium'),args=['--enable-unsafe-swiftshader'])
    errors=[]
    for width in [320,390,1280]:
        p=br.new_page(viewport={'width':width,'height':820},reduced_motion='reduce')
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.set_default_timeout(8000)
        p.route('**/*',check_route)
        p.goto(url)
        p.evaluate('document.fonts.ready')
        assert p.locator('article').count()==14
        assert not p.evaluate('document.documentElement.scrollWidth>innerWidth'),width
        assert not p.evaluate('[...document.links].filter(a=>a.getAttribute("href").startsWith("#")&&!document.querySelector(a.hash)).length')
        p.select_option('#nav','p6')
        p.click('[data-move="right"]')
        assert '左边压下' in p.inner_text('#motionMsg')
        assert p.inner_text('#motionMsg').find('右边抬起')>=0
        if width==390:shot(p.locator('#motion'),'phone-motion')
        p.click('[data-move="zero"]')
        p.select_option('#nav','p7')
        def evaluate(pull,right,mapping):
            for i,v in [('pull',pull),('right',right),('mapping',mapping)]:p.select_option('#'+i,v)
            return p.inner_text('#advice')
        assert '方向符合' in evaluate('UU','DU','12')
        assert '不要只反转' in evaluate('UU','UD','21')
        assert '通道 2' in evaluate('UD','UU','21')
        assert '通道 1' in evaluate('UD','DD','12')
        if width==390:shot(p.locator('#diagnosis'),'phone-diagnosis')
        assert '通道 2' in evaluate('DU','DD','12')
        assert '通道 1' in evaluate('DU','UU','21')
        assert '两侧升降都反' in evaluate('DD','DU','12')
        assert '不要改' in evaluate('bad','UU','12')
        assert '先断电' in evaluate('UU','UD','')
        assert '不要对调' in evaluate('UU','UD','other')
        if width==390:
            for a,b,m in product(['UD','DU','UU','DD'],['UD','DU','UU','DD'],['12','21']):
                result=evaluate(a,b,m)
                assert '通道 3 当前' not in result
                if (a[0]==a[1])==(b[0]==b[1]):assert '不符合普通飞翼' in result
        p.select_option('#nav','p8')
        def key(k):p.click('[data-key="'+k+'"]')
        key('ok');key('ok');key('up')
        assert '当前选中 2' in p.inner_text('#keyresult')
        if width==390:shot(p.locator('#p8 .practice'),'phone-keys')
        key('ok');key('up')
        assert '只允许' in p.inner_text('#keyresult')
        key('save')
        assert '1 正　2 反' in p.text_content('#demo')
        p.select_option('#nav','p14')
        for i,vals in enumerate([(20,21),(26,26),(15,16),(27,16),(15,28),(20,21)]):
            for side,n in zip('左右',vals):p.fill('[data-ht="'+str(i)+side+'"]',str(n))
        assert '后拉左右位移差 1 mm' in p.inner_text('#results')
        assert '不符' not in p.inner_text('#results')
        if width==390:shot(p.locator('#p14'),'phone-log')
        p.reload()
        assert p.inner_text('#diff1')=='+6 / +5'
        with p.expect_download() as dl:p.click('#export')
        assert '后拉左侧高度　26' in dl.value.path().read_text()
        p.on('dialog',lambda d:d.accept())
        p.click('#clearLog')
        assert p.input_value('[data-ht="0左"]')==''
        print('PASS',width,'px controls, simulator, directions, measurements and download',flush=True)
        p.close()
    p=br.new_page(viewport={'width':390,'height':844})
    p.route('**/*',check_route)
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(base+'#step-9')
    p.wait_for_selector('#servoCn',timeout=12000)
    assert p.locator('#servoCn a').first.get_attribute('href')=='./servo-cn/'
    shot(p.locator('#servoCn'),'phone-entry')
    p.evaluate("location.hash='step-8'")
    p.wait_for_selector('#servoCn',state='hidden',timeout=3000)
    assert not errors,errors
    print('PASS guide link, selected step visibility')
    br.close()
with fitz.open(root/'DD01-FSi6X-CN.pdf') as pdf:
    assert len(pdf.get_toc())==len(pdf)==14
    assert len(pdf[0].get_links())>=4
    assert any(l.get('uri','').startswith(url) for l in pdf[-1].get_links())
    assert all(abs(p.rect.width-595.3)<2 and abs(p.rect.height-841.9)<2 for p in pdf)
    print('PASS PDF page format, bookmarks and links')
