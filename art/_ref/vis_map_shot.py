# 地图改造前后对比截图：python art/_ref/vis_map_shot.py <prefix>
# 例：python art/_ref/vis_map_shot.py vis-map-before
import sys
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
prefix = sys.argv[1] if len(sys.argv) > 1 else 'vis-map'

SHOTS = [
    (390, 844, 17, prefix + '-mobile-z17.png'),
    (1280, 800, 17, prefix + '-desktop-z17.png'),
    (1280, 800, 14, prefix + '-desktop-z14.png'),
]

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True,
                           args=['--no-proxy-server', '--force-device-scale-factor=1'])
    for w, h, zoom, name in SHOTS:
        ctx = b.new_context(viewport={'width': w, 'height': h}, geolocation=GEO,
                            permissions=['geolocation'], locale='zh-CN')
        p = ctx.new_page()
        p.goto(URL, wait_until='load', timeout=60000)
        p.wait_for_function('() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length>0',
                            timeout=45000)
        p.wait_for_timeout(5000)
        p.evaluate('(z) => { const m = window.__mapPoc.map(); m.setView(window.__mapPoc.me(), z, {animate:false}); }', zoom)
        p.wait_for_timeout(3000)
        p.screenshot(path=name)
        print('shot ->', name)
        ctx.close()
    b.close()
