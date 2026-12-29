from pathlib import Path
import os
import shutil
from playwright.sync_api import sync_playwright

GUIDE_DIR = Path(__file__).resolve().parent.parent
HTML_PATH = GUIDE_DIR / 'index.html'
GLB_PATH = GUIDE_DIR / 'DD01-Final.glb'
SHOT_DIR = Path(os.environ.get('DD01_SHOT_DIR', 'src/out/guide_shots'))
SHOT_DIR.mkdir(parents=True, exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=shutil.which('chromium') or shutil.which('google-chrome'),
        args=['--enable-unsafe-swiftshader', '--no-sandbox']
    )
    page = browser.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)

    page.goto(os.environ.get('DD01_GUIDE_URL', HTML_PATH.as_uri()), wait_until='load')
    page.wait_for_function("document.body.dataset.ready === 'true'", timeout=10000)
    page.wait_for_timeout(450)

    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), "Mobile horizontal overflow!"

    # Walk all 10 steps on mobile and capture key steps
    for i in range(10):
        page.locator(f'.rail-btn[data-idx="{i}"]').click()
        page.wait_for_timeout(550)
        badge = page.inner_text('#stepBadge')
        assert f'第 {i+1} / 10 步' in badge, badge
        assert page.locator('#woodSheets').is_visible() == (i == 1)
        if i == 1:  # Step 2: the two sheets, the finished dimensions and the print file
            page.locator('.sheet-view').first.click()
            assert page.inner_text('#sheetTitle') == '切割图'
            page.locator('#sheetZoom').click()
            assert page.evaluate("document.querySelector('#sheetScroll').scrollLeft > 0")
            page.locator('#sheetSwitch').click()
            assert page.inner_text('#sheetTitle') == '打磨图'
            assert page.locator('#sheetDownload').get_attribute('href').endswith('sanding.png')
            page.locator('#sheetClose').click()
            assert page.url.endswith('#step-2')
            for item in page.locator('#woodSheets a[download]').all():
                path = GUIDE_DIR / item.get_attribute('href')
                assert path.is_file() and path.stat().st_size > 0
                if page.url.startswith('http'):
                    with page.expect_download() as sheet:
                        item.click()
                    assert sheet.value.suggested_filename == path.name
                    assert sheet.value.path().read_bytes() == path.read_bytes()
            assert page.locator('#woodSheets a[download]').count() == 3
        elif i == 2:  # Step 3: carbon spars + explode
            page.locator('#btnExplode').click()
            page.wait_for_timeout(500)
            page.screenshot(path=str(SHOT_DIR / 'mobile_step3_spars_explode.png'))
            page.locator('#btnExplode').click()
            page.wait_for_timeout(350)
        elif i == 4:  # Step 5: firewall P0
            page.screenshot(path=str(SHOT_DIR / 'mobile_step5_firewall.png'))
        elif i == 6:  # Step 7: fuselage walls + base strap notches
            page.screenshot(path=str(SHOT_DIR / 'mobile_step7_walls_notches.png'))
        elif i == 8:  # Step 9: electronics + wall-notch battery straps
            page.screenshot(path=str(SHOT_DIR / 'mobile_step9_gear_straps.png'))
        elif i == 9:  # Step 10: open tape-hinged hatch + CG
            page.locator('#btnHatch').click()
            page.wait_for_timeout(550)
            page.screenshot(path=str(SHOT_DIR / 'mobile_step10_hatch_cg.png'))

    # Test part chip click + tooltip
    page.locator('.part-chip').first.click()
    page.wait_for_timeout(300)
    assert page.locator('#partTip').is_visible()

    # Test done toggle
    page.locator('#btnDone').click()
    page.wait_for_timeout(200)
    assert '已完成 1 / 10 步' in page.inner_text('#progressText')
    page.locator('#btnDone').click()

    # Test GLB download exact byte match
    with page.expect_download() as dl:
        page.locator('#btnDownload').click()
    assert Path(dl.value.path()).read_bytes() == GLB_PATH.read_bytes(), "Downloaded GLB mismatch!"

    # Desktop check
    page.set_viewport_size({'width': 1280, 'height': 800})
    page.locator('.rail-btn[data-idx="8"]').click()
    page.wait_for_timeout(550)
    page.screenshot(path=str(SHOT_DIR / 'desktop_step9.png'))

    assert not errors, f"Page/Console errors: {errors}"
    browser.close()
print("ALL MOBILE & DESKTOP 3D GUIDE CHECKS PASSED WITH ZERO ERRORS!")
