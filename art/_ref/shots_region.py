# 区域白名单截图：城外（南京，未开放）/ 城内（北京，正常 + HUD 区域名）
# 用法：先起 python -m http.server 8099 --bind 127.0.0.1，再 python art/_ref/shots_region.py
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
READY = ('() => window.__mapPoc && '
         'document.querySelectorAll("canvas.leaflet-tile").length > 0')
CASES = [
    ('南京（区域外）', 32.0603, 118.7969, 'art/region-outside.png'),
    ('北京（城内）', 39.9042, 116.4074, 'art/region-beijing.png'),
]


def probe(page):
    return page.evaluate("""() => {
      const P = window.__mapPoc;
      const r = P.curRegion();
      return { region: r ? r.name : null,
               pill: document.getElementById('regionName').textContent,
               pillOff: document.getElementById('regionPill').classList.contains('region-off'),
               pets: P.petMarkers.size, poi: P.poiMarkers.length,
               summary: document.getElementById('nearbySummary').textContent,
               banner: getComputedStyle(document.getElementById('banner')).display !== 'none'
                       ? document.getElementById('banner').textContent : null };
    }""")


with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True,
                           args=['--no-proxy-server', '--force-device-scale-factor=1'])
    for label, lat, lng, path in CASES:
        ctx = b.new_context(viewport={'width': 390, 'height': 844},
                            geolocation={'latitude': lat, 'longitude': lng},
                            permissions=['geolocation'], locale='zh-CN')
        p = ctx.new_page()
        p.goto(URL, wait_until='load', timeout=60000)
        p.wait_for_function(READY, timeout=45000)
        p.wait_for_timeout(6000)
        p.evaluate('() => { const P = window.__mapPoc; P.map().setView(P.me(), 16, {animate: false}); }')
        p.wait_for_timeout(2500)
        info = probe(p)
        p.screenshot(path=path)
        print('shot ->', path, label, info)
        ctx.close()
    b.close()
