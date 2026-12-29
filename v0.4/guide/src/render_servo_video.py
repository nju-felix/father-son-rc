from pathlib import Path
import shutil
import subprocess
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
GUIDE = HERE.parent
REPO = GUIDE.parents[1]
ART = Path('/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/bb9c9900-b115-43ce-9d35-54dc6886f343')
SCRATCH = ART / 'scratch'
SCRATCH.mkdir(parents=True, exist_ok=True)

import os
# 1. Bundle servo_video.js with esbuild
esbuild = REPO / 'src/node_modules/.bin/esbuild'
js_bundle = subprocess.check_output([
    str(esbuild),
    str(HERE / 'servo_video.js'),
    '--bundle', '--minify', '--format=esm',
], text=True, env={**os.environ, 'NODE_PATH': str(REPO / 'src/node_modules')})

html_text = (HERE / 'servo_video.html').read_text(encoding='utf-8').replace('__VIDEO_BUNDLE__', js_bundle)
tmp_html = SCRATCH / 'servo_video_bundled.html'
tmp_html.write_text(html_text, encoding='utf-8')

FPS = 24
DURATION = 26.0
TOTAL_FRAMES = int(FPS * DURATION)
out_mp4 = GUIDE / 'DD01-servo-method-a.mp4'

# 2. Launch ffmpeg with strict iPhone / iOS / QuickTime / Safari / WeChat compatibility!
# H.264 Main Profile Level 3.1, yuv420p, +faststart
ff = subprocess.Popen([
    'ffmpeg', '-y',
    '-f', 'image2pipe',
    '-vcodec', 'png',
    '-r', str(FPS),
    '-i', '-',
    '-c:v', 'libx264',
    '-profile:v', 'main',
    '-level', '3.1',
    '-pix_fmt', 'yuv420p',
    '-crf', '22',
    '-preset', 'medium',
    '-movflags', '+faststart',
    str(out_mp4),
], stdin=subprocess.PIPE, stderr=subprocess.PIPE)

with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=shutil.which('chromium') or shutil.which('google-chrome'),
        args=['--enable-unsafe-swiftshader', '--no-sandbox']
    )
    page = browser.new_page(viewport={'width': 720, 'height': 1280}, device_scale_factor=1)
    page.goto(tmp_html.as_uri(), wait_until='load')
    page.wait_for_function("document.body.dataset.ready === 'true'", timeout=15000)

    # Save 3 keyframe PNGs for visual inspection
    key_frames = {160: 'vid_kf_step1.png', 270: 'vid_kf_step2_mask.png', 480: 'vid_kf_step4_tape.png', 575: 'vid_kf_step5_actuate.png'}

    for f in range(TOTAL_FRAMES):
        t = f / FPS
        page.evaluate(f"window.renderAt({t:.4f})")
        png_bytes = page.screenshot(type='png')
        ff.stdin.write(png_bytes)
        if f in key_frames:
            (SCRATCH / key_frames[f]).write_bytes(png_bytes)
        if f % 120 == 0:
            print(f'Rendered frame {f}/{TOTAL_FRAMES} ({t:.1f}s)', flush=True)

    browser.close()

ff.stdin.close()
stderr_out = ff.stderr.read().decode('utf-8', errors='ignore')
rc = ff.wait()
assert rc == 0, f'ffmpeg failed ({rc}):\n{stderr_out[-1000:]}'

shutil.copy2(out_mp4, ART / 'DD01-舵机方式A安装教学.mp4')
size_kb = out_mp4.stat().st_size / 1024
print(f'SUCCESS: {out_mp4.name} ({size_kb:.1f} KB, {DURATION}s @ {FPS}fps, iOS H.264 yuv420p +faststart)')
