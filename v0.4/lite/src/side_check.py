from webtest import browser
from pathlib import Path
from sys import argv
from tempfile import TemporaryDirectory
def capture(out):
    with browser() as (b,url):
        for width,height in [(390,844),(1120,665)]:
            p=b.new_page(viewport={'width':width,'height':height})
            errors=[]
            p.on('pageerror',lambda err:errors.append(err))
            p.on('console',lambda msg:print(msg.text[:150]) if msg.type=='error' else None)
            p.goto(url+'side/')
            p.wait_for_function('document.body.dataset.ready==="yes"',timeout=12000)
            assert p.locator('h1').inner_text().startswith('主翼')
            p.screenshot(path=out/f'm{width}.png')
            p.locator('#next').click()
            assert p.url.endswith('#1')
            for k in range(7):
                p.locator('nav button').nth(k).click()
                assert p.url.endswith('#'+str(k+1))
                assert p.evaluate('document.body.scrollWidth<=innerWidth')
                if k:
                    for _ in range(2):p.locator('#flip').click()
                if k==3 and width==390:p.screenshot(path=out/'bottom.png')
            assert not errors,errors
            if width>500:
                for k in range(7):
                    p.evaluate('k=>window.plate(k)',k)
                    p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                    p.screenshot(path=out/f's{k}.png')
            p.close()
            print('checked',width)
if __name__=='__main__':
    if len(argv)>1:capture(Path(argv[1]))
    else:
        with TemporaryDirectory() as f:capture(Path(f))
