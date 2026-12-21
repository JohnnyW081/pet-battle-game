# 诊断3：z15→z18→17 之后画面发黑，是迷雾叠了两层还是瓦片透明度卡住？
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
          const ovs = [...document.querySelectorAll('canvas.fx-overlay')];
          const tiles = [...document.querySelectorAll('canvas.leaflet-tile')];
          return {
            ovCount: ovs.length,
            ovRects: ovs.map(o => { const r = o.getBoundingClientRect();
              return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height), o.width, o.height]; }),
            tileOpacity: [...new Set(tiles.map(t => getComputedStyle(t).opacity))],
            tileCls: [...new Set(tiles.map(t => t.className))],
            tileZ: [...new Set(tiles.map(t => getComputedStyle(t).zIndex))],
            explore: document.getElementById('explorePill').textContent,
            noFog: !!P.noFog
          };
        }''')
        print(tag, json.dumps(r, ensure_ascii=False))

    dump('load')
    for z in (15, 18):
        p.evaluate('(z) => { window.__mapPoc.map().setZoom(z, {animate:false}); }', z)
        p.wait_for_timeout(2600)
    p.evaluate('(z) => { const m = window.__mapPoc.map(); m.setZoom(17, {animate:false}); m.setView(window.__mapPoc.me(), 17, {animate:false}); }', 17)
    p.wait_for_timeout(3500)
    dump('after zoom loop')
    p.screenshot(path='art/_ref/p3-on.png')
    p.evaluate('() => { window.__mapPoc.noFog = true; window.__mapPoc.redraw(); }')
    p.wait_for_timeout(900)
    dump('noFog')
    p.screenshot(path='art/_ref/p3-off.png')
    ctx.close(); b.close()

from PIL import Image
for f in ('art/_ref/p3-on.png', 'art/_ref/p3-off.png'):
    im = Image.open(f).convert('RGB')
    w, h = im.size
    px = [im.getpixel((x, y)) for x in range(10, w - 10, 17) for y in range(80, h - 120, 17)]
    print(f, 'avg', tuple(sum(c[i] for c in px) // len(px) for i in range(3)))
