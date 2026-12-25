# -*- coding: utf-8 -*-
import json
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
    page.wait_for_timeout(3500)

    res = page.evaluate("""async () => {
      const P = window.__mapPoc;
      await P.snesLoadImages();
      const tileXY = (lat, lng, z) => {
        const n = Math.pow(2, z);
        const x = Math.floor((lng + 180) / 360 * n);
        const r = lat * Math.PI / 180;
        const y = Math.floor((1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n);
        return [x, y];
      };
      const out = {};
      for (const [name, lat, lng, z] of [['z6', 32, 112, 6], ['z8', 39.9, 116.4, 8], ['z11', 39.9, 116.4, 11], ['z10_sh', 31.2, 121.4, 10]]) {
        const [tx, ty] = tileXY(lat, lng, z);
        const layers = await P.loadVecTile(z, tx, ty);
        if (!layers) { out[name] = { fail: true }; continue; }
        const times = [];
        let last = null;
        for (let i = 0; i < 3; i++) {
          const t0 = performance.now();
          last = P.renderSnesTile(layers, { z, x: tx, y: ty }, z, tx, ty);
          times.push(Math.round((performance.now() - t0) * 10) / 10);
        }
        out[name] = { tx, ty, times, stats: last.__stats };
      }
      // overlay draw time at low zoom
      P.map().setView([32, 112], 6, { animate: false });
      await new Promise(r => setTimeout(r, 300));
      const ot = [];
      for (let i = 0; i < 5; i++) { const t0 = performance.now(); P.drawOverlay(); P.drawMapLabels(); ot.push(Math.round((performance.now() - t0) * 100) / 100); }
      out.overlay_z6 = ot;
      P.map().setView([39.9042, 116.4074], 12, { animate: false });
      await new Promise(r => setTimeout(r, 300));
      const ot12 = [];
      for (let i = 0; i < 3; i++) { const t0 = performance.now(); P.drawOverlay(); P.drawMapLabels(); ot12.push(Math.round((performance.now() - t0) * 100) / 100); }
      out.overlay_z12 = ot12;
      return out;
    }""")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    print('LOGS', logs[-5:])
    b.close()
