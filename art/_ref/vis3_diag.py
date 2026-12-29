# VIS3 只读诊断：截图 + 导出 transportation_name 锚点 / 网格线宽度实测
# 用法：python art/_ref/vis3_diag.py <tag>   → 生成 art/vis3-diag-<tag>-*.png
import json
import sys
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
tag = sys.argv[1] if len(sys.argv) > 1 else 'now'

JS = r'''() => {
  const P = window.__mapPoc;
  const m = P.map();
  const me = P.me();
  const z = Math.round(m.getZoom());
  const out = { zoom: z, me: me, labels: [], roads: [] };
  const dz = 14;
  for (const ent of P.dataCache()) {
    const parts = ent[0].split('/');
    if (+parts[0] !== dz) continue;
    const layers = ent[1];
    const tn = layers.transportation_name;
    if (!tn) continue;
    const E = tn.extent || 4096;
    for (const f of tn.feats) {
      if (f.t !== 2 || !f.g) continue;
      const p = f.p || {};
      const name = p['name:zh-Hans'] || p['name:zh'] || p.name || '';
      if (!name) continue;
      const cls = String(p.class || '');
      let best = null, bestLen = -1;
      for (const ring of f.g) {
        if (ring.length < 2) continue;
        let total = 0;
        for (let i = 1; i < ring.length; i++) {
          const dx = ring[i][0] - ring[i - 1][0], dy = ring[i][1] - ring[i - 1][1];
          total += Math.hypot(dx, dy);
        }
        if (total > bestLen) { bestLen = total; best = ring; }
      }
      if (!best) continue;
      const mid = best[Math.floor(best.length / 2)];
      out.roads.push({ name: name, cls: cls, pts: best.length, len: Math.round(bestLen),
                       first: best[0], mid: mid, last: best[best.length - 1] });
    }
  }
  const cv = document.querySelector('canvas.map-labels');
  out.labelsCanvas = !!cv;
  return out;
}'''

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True,
                           args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = b.new_context(viewport={'width': 1280, 'height': 800}, geolocation=GEO,
                        permissions=['geolocation'], locale='zh-CN')
    p = ctx.new_page()
    errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(URL, wait_until='load', timeout=60000)
    p.wait_for_function('() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length>0',
                        timeout=45000)
    p.wait_for_timeout(5000)
    for zoom in (17, 15, 14):
        p.evaluate('(z) => window.__mapPoc.map().setView(window.__mapPoc.me(), z, {animate:false})', zoom)
        p.wait_for_timeout(3200)
        p.screenshot(path='art/vis3-diag-%s-z%d.png' % (tag, zoom))
        info = p.evaluate(JS)
        with open('art/vis3-diag-%s-z%d.json' % (tag, zoom), 'w', encoding='utf-8') as fh:
            json.dump(info, fh, ensure_ascii=False, indent=1)
        print('z%d roads=%d canvas=%s' % (zoom, len(info['roads']), info['labelsCanvas']))
    print('pageerrors:', errs)
    b.close()
