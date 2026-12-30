"""Optional local Playwright smoke test for the 10-step entry points and M143."""
from pathlib import Path
from shutil import which
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[2]
base = 'https://dd01.test/'
def serve(route):
    rel = route.request.url[len(base):].split('#')[0]
    file = root / rel
    if file.is_dir():
        file = file / 'index.html'
    if file.is_file() and root in file.resolve().parents:
        route.fulfill(path=file)
    else:
        route.abort()

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=which('chromium'), args=['--enable-unsafe-swiftshader'])
    p = browser.new_page(viewport=dict(width=390, height=844))
    errors = []
    p.on('pageerror',lambda err: errors.append(str(err)))
    p.route(base+'**',serve)
    p.goto(base+'#step-7')
    p.wait_for_selector('#midChoice')
    for step in [2, 5, 7, 9, 10, 7]:
        p.locator('.rail-btn').nth(step-1).click()
        assert p.locator('#midChoice').is_visible() == (step!=5)
        assert p.locator('#woodSheets').is_visible() == (step==2)
        assert p.evaluate('document.documentElement.scrollWidth') <= 390
    p.locator('#midChoice a').first.click()
    p.wait_for_selector('#pins button')
    assert p.locator('#fallback').is_hidden()
    assert p.locator('#parts option').count() > 60
    for i in range(8):
        p.locator('#cams button').nth(i).click()
        mark = p.locator('#pins button').first
        mark.click()
        assert mark.text_content().split()[0] == p.locator('#parts').input_value()
    p.locator('#parts').select_option('W2')
    assert '中垫木' in p.locator('#parts option:checked').inner_text()
    for i in range(5):
        p.locator('#steps button').nth(i).click()
    for i, val in enumerate(['150', '250', '300', '200']):
        p.fill('#f'+str(i), val)
    assert '190.0' in p.locator('#cg').inner_text()
    for i, val in enumerate(['187.4','191.4','202.2','208.0','219.7']):
        p.locator('#presets button').nth(i).click()
        assert val in p.locator('#out').inner_text(),p.locator('#out').inner_text()
    for width in (320,390,1260):
        p.set_viewport_size(dict(width=width,height=844))
        p.locator('#steps button').first.click()
        assert p.evaluate('document.documentElement.scrollWidth') == width
    assert not errors,errors
    browser.close()
    print('Guide links, views, pins, five assembly steps, weights and widths OK.')
