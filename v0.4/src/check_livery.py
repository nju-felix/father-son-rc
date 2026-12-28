"""Inspect the packaged materials, keep-out zones, and clickable location map."""
from pathlib import Path
import csv
import json
import shutil
import sys
import fitz
import numpy as np
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
blob = (root/'DD01-v04.glb').read_bytes()
end = 20 + int.from_bytes(blob[12:16], 'little')
doc = json.loads(blob[20:end])
extras = doc['extras']['dd01']
rows = extras['positions']['items']
with (root/'DD01-v04-positions.csv').open(encoding='utf-8-sig') as f:
    table = list(csv.reader(f))[1:]
assert len(rows) == len(table) == 94
for r, record in zip(rows, table):
    assert record[:2] == [r['number'], r['id']]
    assert list(map(float, record[4:7])) == r['point']
    assert record[-1] == r['link']
assert rows[50]['point'][:2] == [351, -223.5] and rows[51]['point'][:2] == [351, 223.5]
assert rows[22]['point'] == [326, 0, 4] and rows[23]['point'] == [326, 0, -4]
assert rows[40]['bounds'][1] == [-29, -24] and rows[41]['bounds'][1] == [24, 29]


def pixels(face):
    layer = extras['livery'][face]
    image = doc['images'][layer['image']]
    view = doc['bufferViews'][image['bufferView']]
    start = end + 8 + view['byteOffset']
    raw = blob[start:start+view['byteLength']]
    pix = fitz.Pixmap(raw)
    assert pix.alpha
    alpha = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, -1]
    ys, xs = np.nonzero(alpha > 4)
    assert xs.size > 100
    return ((xs + .5) * layer['width'] / pix.width, (ys + .5) * layer['height'] / pix.height)


for key, layer in extras['livery'].items():
    u, v = pixels(key)
    if layer['parent'] == 'A':
        y = abs(u-420)
        assert y.min() > 34 and y.max() < 406 and v.max() < 444
        assert np.all(y <= 40 + 1.1875*v)
        assert abs(v-326).min() > 9
        # Leave the servo lead and the two feet on each side clear.
        if key == "top":
            assert np.all(np.hypot(y-223.5, v-351) > 23)
        assert np.all((v < 270+.22*y) | (v > 340) | (y > 225))
    if key == 'lid':
        assert u.min() > 10 and v.min() > 51 and v.max() < 247
    if key.startswith(('tip','wall','crest')):
        assert v.max() < layer['height']-8
    if key.startswith('elev'):
        assert v.min() > 20
    if key.startswith('wall'):
        assert v.min() >= 9
    if key.startswith('tip'):
        assert np.all(u >= .734*(94-v)-.2)
print('Checked 13 painted faces, reserved areas, GLB and table datums.', flush=True)


def run(p):
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.set_default_timeout(22000)
    if len(sys.argv) > 1:
        p.goto(sys.argv[1].split('#')[0]+'#livery')
    else:
        p.route('https://dd01.test/', lambda route: route.fulfill(path=root/'DD01-v04-3D.html',content_type='text/html'))
        p.goto('https://dd01.test/#livery')
    p.wait_for_function('document.body.dataset.ready==="true"')
    assert p.locator('#paintQuick').is_visible()
    assert p.locator('#crest').evaluate('el=>el.naturalWidth===1024')
    for view in ['top', 'left', 'right', 'lid', 'wallL', 'wallR', 'tip', 'bottom', 'all']:
        p.locator('[data-face='+view+']').click()
        assert p.locator('#paintQuick .on').get_attribute('data-face') == view
    p.locator('#paintToggle').click()
    assert p.locator('body.plain').count() == 1
    p.locator('#paintToggle').click()
    p.locator('#placeOpen').click()
    assert p.locator('#placeLabels button').count() == 4
    for group in ('bottom','controls','lid','nose','foot','cabin','tail','top'):
        p.locator('#placeTabs [data-put='+group+']').click()
        assert p.locator('#placeLabels button').count() == 4
    p.locator('#placeLabels [data-put=servoL]').click()
    assert '223.5' in p.inner_text('#placeRead')
    p.locator('[data-install-part=servoL]').click()
    p.locator('#numberHome').click()
    assert p.locator('#placeSelect').input_value() == '51'
    p.locator('#placeSelect').select_option('91')
    p.locator('[data-install-part=BB]').click()
    p.locator('#alarmBack').click()
    assert p.locator('#placeSelect').input_value() == '91'
    p.evaluate("""items=>{
      const select=document.getElementById('placeSelect')
      for(const r of items){
        select.value=r.number
        select.dispatchEvent(new Event('change'))
        const read=document.getElementById('placeRead')
        const values=[...read.querySelector('.placeAxes').querySelectorAll('b')].map(el=>Number(el.innerText.replace('−','-')))
        if(values.some((v,i)=>Math.abs(v-r.point[i])>.001||!Number.isFinite(v)) ||
           read.querySelector('[data-install-part]').dataset.installPart!==r.id ||
           /undefined|NaN/.test(read.innerText))throw Error('Placement '+r.id+' '+values+' / '+r.point)
      }
    }""", rows)
    p.locator('#placeExit').click()
    assert p.locator('#modelLinks').is_visible()
    for w in (320, 390, 768, 1280):
        p.set_viewport_size({'width':w,'height':820})
        p.locator('#placeOpen').click()
        assert p.evaluate("document.body.scrollWidth<=innerWidth && document.querySelector('#placePanel').scrollWidth<=document.querySelector('#placePanel').clientWidth+1")
        p.locator('#placeExit').click()
    p.evaluate("location.hash='build-1-4'")
    p.wait_for_selector('#buildPlate .art')
    p.locator('[data-learn=place-bottom]').click()
    assert p.locator('#placeTabs [data-put=bottom]').get_attribute('aria-pressed') == 'true'
    p.locator('#guideOpen').click()
    p.wait_for_selector('#buildPlate .art')
    assert not errors, errors
    print('Nine views, eight location groups, 94 callouts, four screen sizes, installation and guide return OK.')


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox','--enable-unsafe-swiftshader'])
    run(browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True))
    browser.close()
