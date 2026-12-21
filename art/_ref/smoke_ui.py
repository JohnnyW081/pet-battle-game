# 冒烟：加载页面，收集 console / pageerror / 字体 / 关键新功能初检
import json
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
logs, errs = [], []

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True,
                           args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = b.new_context(viewport={'width': 430, 'height': 900}, geolocation=GEO,
                        permissions=['geolocation'], locale='zh-CN')
    p = ctx.new_page()
    p.on('console', lambda m: logs.append(f'[{m.type}] {m.text}'))
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(URL, wait_until='load', timeout=60000)
    p.wait_for_function('() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length>0',
                        timeout=45000)
    p.wait_for_timeout(5000)
    out = p.evaluate('''async () => {
      await document.fonts.ready;
      const fontOk = document.fonts.check('12px FusionPixel');
      const btn = document.querySelector('.btn');
      const cs = getComputedStyle(btn);
      const hud = getComputedStyle(document.querySelector('.hud-bottom'));
      const cards = [...document.querySelectorAll('.pet-card')].map(c => ({
        ctr: (c.querySelector('.ctr') || {}).textContent,
        dist: (c.querySelector('.dist') || {}).textContent,
        cls: (c.querySelector('.dist') || {}).className
      }));
      return {
        fontOk, fontFam: getComputedStyle(document.body).fontFamily,
        btnRadius: cs.borderRadius, btnClip: cs.clipPath.slice(0, 40), btnShadow: cs.boxShadow.slice(0, 60),
        hudBlur: hud.backdropFilter,
        cards,
        gymPill: document.getElementById('gymPill').textContent,
        bonusDisplay: getComputedStyle(document.getElementById('bonusPill')).display,
        tileCacheTypes: [...window.__mapPoc.tileCache().values()].map(v => typeof v).filter((v, i, a) => a.indexOf(v) === i),
        tileCacheSize: window.__mapPoc.tileCache().size,
        poiKeys: [...window.__mapPoc.poiData.keys()].slice(0, 6),
        petCount: window.__mapPoc.petMarkers.size,
        blinkImgs: document.querySelectorAll('img[data-sid]').length
      };
    }''')
    print(json.dumps(out, ensure_ascii=False, indent=2))
    print('--- console ---')
    for l in logs: print(l)
    print('--- errors ---', errs)
    ctx.close(); b.close()
