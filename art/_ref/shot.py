# 快速截图：手机主界面 / 桌面，便于人眼检查像素 HUD
import sys
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True,
                           args=['--no-proxy-server', '--force-device-scale-factor=1'])
    for w, h, name in ((430, 900, 'art/_ref/shot-mobile.png'), (1280, 800, 'art/_ref/shot-desktop.png')):
        ctx = b.new_context(viewport={'width': w, 'height': h}, geolocation=GEO,
                            permissions=['geolocation'], locale='zh-CN')
        p = ctx.new_page()
        p.goto(URL, wait_until='load', timeout=60000)
        p.wait_for_function('() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length>0',
                            timeout=45000)
        p.wait_for_timeout(6000)
        p.evaluate('() => { const m = window.__mapPoc.map(); m.setView(window.__mapPoc.me(), 17, {animate:false}); }')
        p.wait_for_timeout(2500)
        p.screenshot(path=name)
        print('shot ->', name)
        ctx.close()
    b.close()
