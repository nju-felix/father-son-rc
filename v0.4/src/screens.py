"""Render the local offline viewer with Chromium and run interaction checks."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from math import sin, cos, radians
import json, shutil
root=Path(__file__).resolve().parent.parent
v=root/'views'
v.mkdir(exist_ok=True)
def shoot():
 with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--enable-unsafe-swiftshader','--no-sandbox'])
    p=b.new_page(viewport={'width':1440,'height':926})
    p.set_default_timeout(9000)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('console',lambda m:print(m.text[:350],flush=True) if m.type in ('error','warning') else None)
    p.set_content((root/'DD01-v04-3D.html').read_text())
    def click(t):
        p.locator('#'+t).evaluate('e=>e.click()')
    def view(i):
        p.locator('nav button').nth(i).evaluate('e=>e.click()')
    def setval(id,v):
        p.locator('#'+id).evaluate('(e,v)=>{e.value=v;e.dispatchEvent(new Event("input"))}',v)
    def shot(k):
        p.wait_for_timeout(280)
        p.screenshot(path=str(v/(k+'.png')))
    p.wait_for_timeout(450)
    print('READY',p.evaluate('document.body.dataset.ready'),errors,flush=True)
    assert p.evaluate('document.body.dataset.ready')=='true'
    shot('viewer')
    p.set_viewport_size({'width':390,'height':844})
    assert p.evaluate('document.body.scrollWidth<=innerWidth')
    shot('phone')
    p.locator('#detail [data-scene="plug-extension"]').click()
    assert p.locator('#plugs').is_visible()
    for mode in ('extension','rx','link','spare'):
        p.locator(f'#plugTabs [data-mode="{mode}"]').click()
        assert p.evaluate('["plugs","plugNotes","plugTabs"].every(k=>{const el=document.getElementById(k);return el.scrollWidth<=el.clientWidth})')
        if mode=='rx':
            for j,part in enumerate(['右舵机','左舵机','电调'],1):
                p.locator(f'[data-channel="{j}"]').click()
                assert part in p.inner_text('#plugNotes h2')
            p.locator('[data-channel="1"]').click()
        p.wait_for_timeout(280)
        p.locator('#plugs').screenshot(path=v/('connect-'+mode+'.png'))
        if mode in ('extension','rx'):
            click('plugFace')
            p.wait_for_timeout(200)
            assert p.input_value('#plugSlide')=='0'
            click('plugAct')
            p.wait_for_function("document.querySelector('#plugSlide').value==='100'")
            assert p.inner_text('#plugAct')=='拔开'
    p.locator('[data-mode="extension"]').click()
    p.locator('[data-route="leadL-6"]').click()
    assert 'Y−131' in p.inner_text('#spotRead') or 'Y-131' in p.inner_text('#spotRead')
    click('reset')
    p.locator('[data-scene="power"]').click()
    for x in (125,159,137):
        setval('wireBat',x)
        assert str(x-119)+' mm' in p.inner_text('#wireGap')
    shot('power')
    p.locator('[data-spot="0"]').click()
    shot('plug')
    click('reset')
    p.locator('[data-scene="control-2"]').click()
    assert 'X231' in p.inner_text('#spotRead')
    shot('receiver')
    click('reset')
    p.locator('[data-scene="hatch-MF-0"]').click()
    setval('stackF',4.8);setval('stackR',4.6)
    assert '2.2 mm' in p.inner_text('#gapPR') and '40.9' in p.inner_text('#outR')
    click('resetStacks')
    assert '2.3 mm' in p.inner_text('#gapPR')
    click('reset')
    click('stepsOpen')
    assert p.locator('.chapter').count()==11
    shot('steps')
    for c in range(1,12):
        p.select_option('#taskSelect',str(c))
        assert p.locator('#taskBody article').count()==5
        assert p.evaluate('taskBody.scrollWidth<=taskBody.clientWidth')
    p.select_option('#taskSelect','1')
    shot('steps-first')
    p.locator('#job1 input').check()
    assert p.inner_text('#taskCount')=='1 / 55'
    p.locator('#job3 [data-atlas="bond-T0"]').click()
    assert p.locator('#bonding').is_visible()
    click('stepsOpen')
    assert p.locator('#job1 input').is_checked()
    p.locator('#job1 input').uncheck()
    click('taskClose')
    click('reset')
    # Match every modelled part to its sheet and check the measurement reference.
    sheets=p.evaluate('''() => [...document.querySelectorAll('#catalog [data-part]')].map(b=>{
        b.click()
        const d=document.querySelector('#detail')
        if(d.querySelector('h2 span').textContent!==b.dataset.part ||
           d.querySelectorAll('.coords div').length!==3 ||
           d.querySelectorAll('#other option').length!==88 ||
           !d.querySelector('.fixblock .checkit') || !d.querySelector('[data-bond]') ||
           /undefined|NaN/.test(d.textContent)) throw Error('图册信息缺失 '+b.dataset.part)
        return b.dataset.part
    })''')
    plan=json.loads((root/'src/plan.json').read_text())
    assert set(sheets)=={k for k,vv in plan['parts'].items() if not vv['paint']}
    p.locator('#catalog [data-part="BAT"]').evaluate('e=>e.click()')
    click('only')
    p.select_option('#other','RX')
    assert 'X 133，Y 0，Z −9' in p.inner_text('#distance')
    click('route')
    for wire in ['phase','power','control','leadL','leadR']:
        p.locator(f'#lines [data-wire="{wire}"]').evaluate('e=>e.click()')
        assert p.locator('#paths tbody tr').count()>=5
        assert 'NaN' not in p.inner_text('#paths')
        assert p.locator('#paths .fixblock').count()==1
        for n in range(p.locator('#spots [data-spot]').count()-1):
            p.locator(f'#spots [data-spot="{n}"]').evaluate('e=>e.click()')
            assert 'mm' in p.inner_text('#spotRead')
            if n==4 and wire in ('leadL','leadR'):
                assert '木座线口' in p.inner_text('#spotRead')
            if n==6 and wire in ('leadL','leadR'):
                info=p.inner_text('#paths')
                assert '105 mm' in info and ('210 mm' if wire=='leadL' else '201 mm') in info
            if wire=='leadL' and n in (0,2,5,6):shot({0:'port',2:'tape',5:'cross',6:'extension-location'}[n])
    click('reset')
    p.locator('[data-tab="hatch"]').click()
    assert p.inner_text('#angleNow')=='68°'
    shot('hatch')
    for site in ['HF','HR','MF','MR','all']:
        p.locator(f'[data-station="{site}"]').click()
        for a in (0,45,90):
            setval('lid',a)
            assert p.inner_text('#angleNow')==f'{a}°'
            if site=='MF' and a==0:shot('magnets')
            if site=='HF' and a==90:shot('hinge')
    click('cycle')
    p.wait_for_function("document.querySelector('#cycle').textContent==='演示开合'")
    assert p.inner_text('#angleNow')=='0°'
    p.locator('[data-tab="mounts"]').click()
    assert p.locator('#methodList [data-part]').count()==len(sheets)
    p.locator('[data-tab="simulate"]').click()
    assert p.inner_text('#mass')=='594.0' and p.inner_text('#cg')=='X186.9'
    click('magMass')
    assert p.inner_text('#mass')=='590.4' and p.inner_text('#cg')=='X187.2'
    click('list');assert p.locator('#book tbody tr').count()==51;click('close')
    click('reset')
    p.locator('[data-tab="bonding"]').click()
    assert p.locator('#bondSelect option').count()==67
    shot('bond-T0')
    p.locator('[data-pose="tape"]').click()
    shot('bond-tape')
    click('flipBond')
    p.select_option('#bondSelect','EL')
    shot('bond-EL')
    p.select_option('#bondSelect','QL')
    shot('bond-QL')
    for key,count in [('foam',43),('ab',17),('hardware',7),('tape',15),('all',67)]:
        p.locator(f'[data-supply="{key}"]').click()
        assert p.locator('#bondSelect option').count()==count
        click('nextBond')
        if key=='tape':
            assert '纤维胶带' in p.inner_text('#bondKey')
        elif key!='all':
            assert p.get_attribute('#bondCard','data-material')==key
    for k in ['BFwood','BRwood','MFb','MF','BF']:
        p.select_option('#bondSelect',k)
        if k=='MFb':p.locator('[data-pose="tape"]').click()
        if k!='BRwood':shot('bond-'+k)
        assert p.locator('.kitLinks button').count()==4
        if k.endswith('wood'):assert '前撑' in p.text_content('#overlay')
    p.locator('[data-scene="steps-10-3"]').first.click()
    assert p.locator('#job3 .toolLabel').count()==3
    p.locator('#job3 [data-atlas="bond-BRwood"]').click()
    assert p.input_value('#bondSelect')=='BRwood'
    p.locator('.kitLinks [data-bond="BR"]').click()
    assert '泡沫胶' in p.inner_text('#bondKey')
    # Drive each junction from the same controls as a phone user.
    p.evaluate('''()=>{
      const sel=document.querySelector('#bondSelect')
      for(const opt of sel.options){
       sel.value=opt.value;sel.dispatchEvent(new Event('change'))
       const root=document.querySelector('#bondCard')
       if(!root.querySelector('[data-scene]')||!root.dataset.material||root.querySelectorAll('.bondStep').length!==4 || /undefined|NaN/.test(root.textContent))
        throw Error('incomplete joint '+opt.value)
       for(const e of document.querySelectorAll('[data-pose]:not([hidden])')){
        e.click()
        if(!e.classList.contains('on'))throw Error(opt.value+' '+e.dataset.pose)
       }
      }
    }''')
    click('reset')
    p.add_style_tag(content='header,aside,#top,.tools,.bottom,#pick,#tags,#overlay,#fit{display:none!important}main{display:block;min-height:0}#stage{height:100vh}')
    for i,name,w,h in [(0,'hero',1520,976),(2,'belly',1290,906),(1,'plan',1290,906),(3,'side',1400,610),(5,'front',1020,800),(6,'end',1020,800),(7,'cabin',1340,705),(0,'explode',1420,980)]:
        p.set_viewport_size({'width':w,'height':h})
        view(i)
        if name=='explode':click('explode')
        shot(name)
        print(name,flush=True)
    view(3)
    setval('pitch',15);shot('pitch')
    for a in [0,10,15,20,30]:
        setval('pitch',a)
        assert f'{24.8*cos(radians(a))-48*sin(radians(a)):.1f}' in p.locator('#gap').text_content()
    info=json.loads((root/'src/plan.json').read_text())['info']
    for x in [125,137,159]:
        for i,g in enumerate([0,5,10,15]):
            setval('bat',x);setval('tail',g)
            assert p.locator('#cg').text_content()=='X'+format(info['sweep'][str(x)][i],'.1f')
    setval('roll',5);setval('elev',3)
    assert '左舵 -2°　右舵 8°' in p.locator('#angles').text_content()
    click('reset');click('list');assert p.locator('tbody tr').count()==55;click('close')
    with p.expect_download() as out: click('download')
    assert Path(out.value.path()).read_bytes()==(root/'DD01-v04.glb').read_bytes()
    assert not errors,errors
    b.close()
if __name__=='__main__':shoot()
