"""Check the mobile callout map, all 94 links and the servo seat demonstration."""
from pathlib import Path
import json
import shutil
import sys
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
glb = (root / 'DD01-v04.glb').read_bytes()
gltf = json.loads(glb[20:20 + int.from_bytes(glb[12:16], 'little')])
stations = gltf['extras']['dd01']['numberIndex']
assert len(stations) == 94 and sum(s['wood'] for s in stations) == 21
assert len({x for s in stations for x in s['contacts']}) == 67
assert {n['name'] for n in gltf['nodes'] if 'dd01Number' in n.get('extras', {})} == {
    s['id'] for s in stations if not s['id'].startswith('seat')}

def run(p):
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.set_default_timeout(15000)
    if len(sys.argv) > 1:
        p.goto(sys.argv[1])
    else:
        p.set_content((root / 'DD01-v04-3D.html').read_text())
    p.wait_for_function('document.body.dataset.ready==="true"')
    def snap(name):
        if len(sys.argv) == 1:
            p.wait_for_timeout(350)
            p.screenshot(path=root / 'views' / (name + '.png'))
    def click(q):
        p.locator(q).first.click()
    def part(n):
        assert p.locator('#partInfo .stationTitle b').inner_text() == n
        assert p.locator('#numberHome').is_visible()
        assert 'NaN' not in p.locator('#overlay').inner_html()
    def home():
        click('#numberHome')
        p.locator('#numberIndex').wait_for()
    p.locator('#tags [data-number="01"]').wait_for()
    assert p.locator('#numberList button').count() == 94
    click('#numberIndex [data-scene="alarm"]')
    for mode in ['tray','wall','lead','plug','gap','bay']:
        click(f'[data-am="{mode}"]')
        assert p.locator('#alarmPanel').is_visible()
        assert p.locator('#alarmModes [aria-pressed="true"]').get_attribute('data-am') == mode
        if mode in ('gap','bay'):
            click('[data-ax="159"]')
            assert '壳尾至托板 3 mm' in p.inner_text('#alarmBadge')
        if mode in ('tray','wall','lead','bay','gap','plug'):
            snap('alarm-'+mode)
        if mode in ('tray','wall','plug'):
            click('#alarmPose')
            assert p.inner_text('#alarmPose')=='分开看'
        if mode=='gap':
            height = p.locator('#alarmHeight')
            change = '(e,v)=>{e.value=v;e.dispatchEvent(new Event("input"))}'
            height.evaluate(change,28)
            assert 'X125–149' in p.inner_text('#alarmRead') and '碰电池' in p.inner_text('#alarmBadge')
            height.evaluate(change,33)
            assert 'X125–159' in p.inner_text('#alarmRead')
            click('[data-ashift="0"]')
            assert '重叠 6' in p.inner_text('#alarmRead')
            click('[data-ashift="1"]')
        if mode=='bay':
            p.locator('#alarmLid').evaluate("e=>{e.value=0;e.dispatchEvent(new Event('input'))}")
            assert p.inner_text('#alarmLidValue')=='0°'
    click('[data-ax="137"]')
    click('#alarmBack')
    click('#tags [data-number="01"]')
    part('01')
    p.locator('#overlay [data-install="can"] rect').wait_for()
    snap('motor-apart')
    click('#overlay [data-install="P0"] rect')
    part('05')
    click('#partInfo [data-joint="P0"]')
    assert p.input_value('#bondSelect') == 'P0'
    home()
    click('#tags [data-number="02"]')
    part('02')
    snap('seat-apart')
    for step in ['stack','foot','ear','arm']:
        click(f'[data-seat-step="{step}"]')
        assert p.locator('#overlay text').count() == 4
        if step in ('stack','foot'):
            snap('seat-' + step)
        for pose in ['join','locate','apart']:
            click(f'[data-pose="{pose}"]')
            part('02')
    click('[data-cut="port"]')
    assert '前座线口' in p.inner_text('#bondKey')
    snap('seat-port')
    click('[data-cut="depth"]')
    assert '螺钉透视' in p.inner_text('#bondKey')
    snap('seat-depth')
    assert '距线口余 2' in p.text_content('#overlay')
    click('#seatEdit')
    p.locator('[data-size="L"]').evaluate("e=>{e.value=9;e.dispatchEvent(new Event('input',{bubbles:true}))}")
    assert '触及过线口' in p.inner_text('#seatGuide')
    home()
    click('#tags [data-number="03"]')
    assert '触及过线口' not in p.inner_text('#seatGuide')
    home()
    click('#numWood')
    assert p.locator('#numberList button').count() == 21
    click('#numNext')
    click('#tags [data-number="11"]')
    part('11')
    home()
    assert p.inner_text('#numberPage') == '2 / 6'
    click('#numAll')
    p.fill('#numberSearch','左舵机木座')
    assert p.locator('#numberList button').count() == 1
    p.fill('#numberSearch','05')
    click('#numberList button')
    part('05')
    home()
    click('#numAll')
    print('Mobile navigation, motor, seat stages and dimensional warnings OK',flush=True)
    # Verify each link against the published manifest, including every joint option.
    p.evaluate("""rows=>{
      const $=s=>document.querySelector(s)
      let n=0
      for(const s of rows){
        $('#numberList [data-station-id="'+s.id+'"]').click()
        if(s.joint==='alarm'){
          if($('#alarmPanel').hidden||!$('#alarmName').textContent.startsWith(s.num))throw Error('Broken alarm '+s.num)
          $('#alarmBack').click()
          continue
        }
        if($('#partInfo .stationTitle b').textContent!==s.num||
           $('#bondSelect').value!==s.joint||!$('[data-pose=apart].on')||
           !$('#bondCard .g div').textContent||/undefined|NaN/.test($('#partInfo').textContent))
          throw Error('Broken station '+s.id)
        for(const k of s.contacts){
          if(s.contacts.length>1)$('#partInfo [data-joint="'+k+'"]').click()
          if($('#bondSelect').value!==k||$('#partInfo .stationTitle b').textContent!==s.num)
            throw Error('Broken joint '+k+' for '+s.id)
          n++
        }
        $('#numberHome').click()
        if($('#numberIndex').hidden)throw Error('Cannot return from '+s.id)
      }
      return n
    }""", stations)
    print('All 94 stations and alternate joints OK',flush=True)
    for size in [(320,640),(390,844),(900,700),(1366,820)]:
        p.set_viewport_size(dict(zip(('width','height'),size)))
        p.wait_for_timeout(100)
        for i in range(24):
            expected = [s['num'] for s in stations[4*i:4*i+4]]
            p.wait_for_function('nums=>Array.from(document.querySelectorAll("#tags [data-number]"),e=>e.dataset.number).join()==nums.join()',arg=expected)
            bad = p.evaluate("""()=>{
             const els=Array.from(document.querySelectorAll('#tags [data-number]'))
             const clicked=els.filter(el=>{
               const r=el.getBoundingClientRect()
               return !el.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2))
             }).map(el=>el.dataset.number)
             return clicked.concat(document.body.scrollWidth>innerWidth?['body']:[])
            }""")
            assert not bad,(size,expected,bad)
            p.locator('#numNext').evaluate('el=>el.click()')
        print(size,'all pins reachable',flush=True)
    assert not errors,errors[:2]

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),
        args=['--enable-unsafe-swiftshader','--no-sandbox'])
    run(browser.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True))
    browser.close()
