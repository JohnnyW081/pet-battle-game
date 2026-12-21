# 诊断：复现 verify 里的 z15→z18→17 流程，看第 17 级瓦片为什么是空的
import json
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
logs = []

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True,
                           args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = b.new_context(viewport={'width': 430, 'height': 900}, geolocation=GEO,
                        permissions=['geolocation'], locale='zh-CN')
    p = ctx.new_page()
    p.on('console', lambda m: logs.append(f'[{m.type}] {m.text}'))
    p.goto(URL, wait_until='load', timeout=60000)
    p.wait_for_function('() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length>0',
                        timeout=45000)
    p.wait_for_timeout(6000)

    def stat(tag):
        r = p.evaluate('''() => {
          const P = window.__mapPoc;
          const tiles = [...document.querySelectorAll('canvas.leaflet-tile')];
          let nonEmpty = 0;
          for (const t of tiles) {
            const d = t.getContext('2d').getImageData(0, 0, t.width, t.height).data;
            let n = 0;
            for (let i = 3; i < d.length; i += 4) if (d[i] > 0) n++;
            if (n > 1000) nonEmpty++;
          }
          return { tiles: tiles.length, nonEmpty, cache: P.tileCache().size,
                   zoom: P.map().getZoom(), markers: P.petMarkers.size,
                   me: P.me(), center: P.map().getCenter(),
                   visited: P.visitedSet.size,
                   explore: document.getElementById('explorePill').textContent,
                   noFog: !!P.noFog,
                   tilePane: document.querySelector('.leaflet-tile-pane').className,
                   sample: (() => {
                     const t = document.querySelector('canvas.leaflet-tile');
                     const d = t.getContext('2d').getImageData(0, 0, t.width, t.height).data;
                     const hist = {};
                     for (let i = 0; i < d.length; i += 4) {
                       const k = d[i] + ',' + d[i+1] + ',' + d[i+2];
                       hist[k] = (hist[k] || 0) + 1;
                     }
                     return Object.entries(hist).sort((a,b) => b[1]-a[1]).slice(0,5);
                   })() };
        }''')
        print(tag, json.dumps(r, ensure_ascii=False))
        return r

    stat('load z16')
    for z in (15, 18):
        p.evaluate('(z) => { window.__mapPoc.map().setZoom(z, {animate:false}); }', z)
        p.wait_for_timeout(2600)
        stat('z%d' % z)
    p.evaluate('(z) => { const m = window.__mapPoc.map(); m.setZoom(17, {animate:false}); m.setView(window.__mapPoc.me(), 17, {animate:false}); }', 17)
    for i in range(6):
        p.wait_for_timeout(1000)
        stat('back to 17 +%ds' % (i + 1))
    p.screenshot(path='art/_ref/probe-17.png')
    print(logs[-6:])
    ctx.close(); b.close()
