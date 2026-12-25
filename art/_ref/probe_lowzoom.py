# -*- coding: utf-8 -*-
import json, time
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844},
                        geolocation={'latitude': 39.9042, 'longitude': 116.4074},
                        permissions=['geolocation'], locale='zh-CN')
    page = ctx.new_page()
    logs = []
    page.on('console', lambda m: logs.append(f'[{m.type}] {m.text}'))
    page.on('pageerror', lambda e: logs.append('[pageerror] ' + str(e)))
    page.goto(URL, wait_until='load', timeout=60000)
    page.wait_for_function('() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length > 0', timeout=45000)
    page.wait_for_timeout(4000)
    print('init', page.evaluate("() => { const P=window.__mapPoc; return {minZoom:P.map().getMinZoom(), maxZoom:P.map().getMaxZoom(), zoom:P.map().getZoom(), pets:P.petMarkers.size, poi:P.poiMarkers.length, tiles:document.querySelectorAll('canvas.leaflet-tile').length}; }"))
    for z, lat, lng in [(3, 35, 105), (6, 32, 112), (8, 39.9, 116.4), (11, 39.9, 116.4), (6, 31.82, 117.22), (12, 39.9, 116.4), (17, 39.9042, 116.4074)]:
        t0 = time.time()
        page.evaluate('([lat,lng,z]) => { window.__mapPoc.map().setView([lat,lng], z, {animate:false}); }', [lat, lng, z])
        page.wait_for_timeout(3500)
        info = page.evaluate("""() => {
          const P = window.__mapPoc, map = P.map();
          const tiles = [...document.querySelectorAll('canvas.leaflet-tile')];
          const loaded = tiles.filter(t => t.classList.contains('leaflet-tile-loaded')).length;
          const st = tiles.filter(t => t.__snes && t.__stats).map(t => t.__stats);
          const palSrc = P.SNES_PAL_LIST();
          const pal = new Set(palSrc.map(h => (parseInt(h.substr(1,2),16))+','+(parseInt(h.substr(3,2),16))+','+(parseInt(h.substr(5,2),16))));
          let bad = 0, total = 0;
          for (const cv of tiles.slice(0, 6)) {
            const d = cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;
            for (let i=0;i<d.length;i+=4) { total++; if (!pal.has(d[i]+','+d[i+1]+','+d[i+2])) bad++; }
          }
          const ov = document.querySelector('canvas.fx-overlay');
          let fogPx = 0;
          if (ov) { const d = ov.getContext('2d').getImageData(0,0,ov.width,ov.height).data; for (let i=3;i<d.length;i+=4) if (d[i]) fogPx++; }
          const ring = document.querySelector('.pulse-ring');
          const pets = [...document.querySelectorAll('.marker-pet')];
          const visPets = pets.filter(e => e.offsetParent !== null).length;
          const lbls = [...document.querySelectorAll('.lowzoom-region-label')].map(e => e.textContent);
          const exp = document.getElementById('explorePill');
          return { zoom: map.getZoom(), tiles: tiles.length, loaded, snes: tiles.filter(t=>t.__snes).length,
            st: st, bad, total, fogPx, lowClass: map.getContainer().classList.contains('low-zoom'),
            base: map.hasLayer(P.LOD.base()), labels: map.hasLayer(P.LOD.labels()), domLabels: lbls,
            ringDisp: ring ? getComputedStyle(ring).display : null,
            pets: pets.length, visPets, poi: P.poiMarkers.length, poiDom: document.querySelectorAll('.marker-poi').length,
            explore: getComputedStyle(exp).display, renderMs: P.VEC.stats.renderMs, renders: P.VEC.stats.renders,
            degraded: P.VEC.stats.degraded, fails: P.VEC.stats.fails };
        }""")
        info['st_summary'] = [{k: s.get(k) for k in ('lod','water','green','block','building','roads','props')} for s in info['st'][:6] if s]
        del info['st']
        info['elapsed'] = round(time.time() - t0, 2)
        print(z, lat, lng, json.dumps(info, ensure_ascii=False))
    print('LOGS', '\n'.join(logs[-20:]))
    b.close()
