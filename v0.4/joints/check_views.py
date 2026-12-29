"""Test the two published, standalone bundles using the Lite browser harness."""
from pathlib import Path
import json
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'lite/src'))
from webtest import browser


def check(b, base, guide, width, height, exhaustive):
    errors = []
    page = b.new_page(viewport=dict(width=width, height=height), is_mobile=width<500)
    page.set_default_timeout(15000)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.route(base+'guide/**', lambda r: r.fulfill(path=root/'guide/index.html'))
    page.route('https://nju-felix.github.io/father-son-rc/lite/*',
               lambda r: r.fulfill(path=root/'lite'/r.request.url.split('/')[-1]))
    url = base + ('guide/#step-' if guide else '#')
    nose = '5' if guide else '5.2'
    page.goto(url+nose+'/bond/P0')
    page.wait_for_function('!!document.body.dataset.ready')
    assert '泡沫胶' in page.inner_text('.zKinds') and '环氧 AB 胶' in page.inner_text('.zKinds')
    assert {'PL','PR','UL','UR'} <= set(page.locator('#zOverlay text').all_text_contents())
    explode = '#btnExplode' if guide else '#explode'
    page.click(explode)
    assert '分解' in page.inner_text(explode)
    page.click(explode)
    page.click('#zFlip')
    page.click('#zLocate')
    assert '定位' in page.inner_text('#zStamp')
    page.click('#zLocate')
    page.click('#zLabels')
    assert not page.inner_html('#zOverlay')
    page.click('#zLabels')
    page.click('#zNext')
    assert page.url.endswith('/bond/PL')
    page.click('#zPrev')
    page.click('#zBrowse')
    page.select_option('#zFilter', 'ab')
    page.fill('#zFind', 'QL')
    page.click('[data-joint=QL]')
    assert page.url.endswith('/bond/QL') and 'AB' in page.inner_text('.zKinds')
    page.reload()
    page.wait_for_function('!!document.body.dataset.ready')
    assert page.input_value('#zPick')=='QL'
    page.click('#zToggle' if guide else '[data-view=step]')
    assert not page.is_visible('#zStamp')
    page.click('#zToggle')
    assert page.input_value('#zPick')=='QL'
    page.click('#zBrowse')
    entries = page.locator('[data-joint]').evaluate_all('(lst)=>lst.map(b=>[b.dataset.step,b.dataset.joint])')
    page.click('#zClose')
    entries = set(map(tuple,entries))
    assert len(entries)==(63 if guide else 60)
    assert ('7','patchL') in entries if guide else ('6.7','feetL') in entries
    assert ('9','servoL') not in entries if not guide else ('6.7','feetL') not in entries
    source = "import{plan}from'./joints/plan.js';console.log(JSON.stringify(plan("+str(guide).lower()+")))"
    rows = json.loads(subprocess.check_output(['node','--input-type=module','-e',source],cwd=root))
    assert entries=={(s,j['id']) for s,r in rows.items() if not r['review'] for j in r['items']}
    if exhaustive:
        for step, row in rows.items():
            if not row['items'] and not guide:
                continue  # checked separately in lite/src/check.py
            page.evaluate('h=>{location.hash=h}',url.split('#')[1]+step)
            page.wait_for_function('s=>document.querySelector("#stepBadge,#kicker").textContent.includes(s)',arg=('第 '+step+' /' if guide else '步骤 '+step+'　'))
            if not row['items']:
                assert '免胶' in page.inner_text('#zBox')
                continue
            assert page.locator('#zPick option').count()==len(row['items'])
            if not page.is_visible('#zStamp'):
                page.click('#zToggle')
            for j in row['items']:
                page.select_option('#zPick',j['id'])
                assert j['how']==page.inner_text('.zHow'), j['id']
                assert page.locator('#zOverlay text').count()>0, j['id']
                assert page.evaluate("""()=>[document.documentElement,document.querySelector('#panelScroll,article'),document.querySelector('#stage')].every(el=>el.scrollWidth<=el.clientWidth+1)"""), j['id']
            assert not errors, errors
    if guide:
        page.evaluate("location.hash='step-10'")
        page.wait_for_function("document.querySelector('#zPick').value==='hinge'")
        page.click('#btnHatch')
        assert not page.is_visible('#zStamp')
        page.click('.part-chip')
        assert page.is_visible('#partTip')
        page.click('#btnDone')
        assert '1 / 10' in page.inner_text('#progressText')
        page.reload()
        page.wait_for_function('!!document.body.dataset.ready')
        assert '1 / 10' in page.inner_text('#progressText')
        with page.expect_download() as dl:
            page.click('#btnDownload')
        assert Path(dl.value.path()).read_bytes()==(root/'guide/DD01-Final.glb').read_bytes()
    assert not errors,errors
    print('guide' if guide else 'lite',width,height,len(entries),'joints OK',flush=True)
    page.close()


if __name__=='__main__':
    with browser() as (b,base):
        for guide in [True, False]:
            check(b,base,guide,390,844,True)
            check(b,base,guide,1280,800,False)
