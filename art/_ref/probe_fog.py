# 诊断2：为什么回到 z17 后画面几乎全黑（是迷雾？还是瓦片没画？）
import json
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True,
                           args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = b.new_context(viewport={'width': 430, 'height': 900}, geolocation=GEO,
                        permissions=['geolocation'], locale='zh-CN')
    p = ctx.new_page()
    p.goto(URL, wait_until='load', timeout=60000)
    p.wait_for_function('() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length>0',
                        timeout=45000)
    p.wait_for_timeout(6000)

    def dump(tag):
        r = p.evaluate('''() => {
          const P = window.__mapPoc;
          const ov = document.querySelector('canvas.fx-overlay');
          const ovR = ov.getBoundingClientRect(), mapR = P.map().getContainer().getBoundingClientRect();
          const s = ov.width / ovR.width;
          const pt = P.map().latLngToContainerPoint(P.me());
          const cx = Math.round((pt.x - (ovR.left - mapR.left)) * s);
          const cy = Math.round((pt.y - (ovR.top - mapR.top)) * s);
          const px = ov.getContext('2d').getImageData(cx, cy, 1, 1).data;
          return { explore: document.getElementById('explorePill').textContent,
                   visited: P.visitedSet.size,
                   centerAlpha: px[3], centerRgb: [px[0], px[1], px[2]],
                   ov: [ov.width, ov.height], ovPos: [ov.style.left, ov.style.top],
                   ovSize: [ov.style.width, ov.style.height],
                   mapSize: [P.map().getSize().x, P.map().getSize().y],
                   zoom: P.map().getZoom() };
        }''')
        print(tag, json.dumps(r, ensure_ascii=False))

    dump('load')
    p.evaluate('() => { const m = window.__mapPoc.map(); m.setZoom(17, {animate:false}); m.setView(window.__mapPoc.me(), 17, {animate:false}); }')
    p.wait_for_timeout(3000)
    dump('z17 again')
    p.screenshot(path='art/_ref/probe-fog-on.png')
    p.evaluate('() => { window.__mapPoc.noFog = true; window.__mapPoc.redraw(); }')
    p.wait_for_timeout(800)
    dump('noFog')
    p.screenshot(path='art/_ref/probe-fog-off.png')
    ctx.close(); b.close()
