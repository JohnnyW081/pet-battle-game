import json
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--no-proxy-server'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, geolocation=GEO,
                        permissions=['geolocation'], locale='zh-CN')
    page = ctx.new_page()
    page.goto(URL, wait_until='load')
    page.wait_for_function('() => window.__mapPoc && window.__mapPoc.map()')
    page.wait_for_timeout(1200)
    r = page.evaluate('''() => {
      const out = [];
      ['btnPets','btnDex'].forEach(id => {
        const e = document.getElementById(id);
        const q = e.getBoundingClientRect();
        const cx = q.left + q.width/2, cy = q.top + q.height/2;
        const el = document.elementFromPoint(cx, cy);
        out.push({ id: id, rect: { l: Math.round(q.left), t: Math.round(q.top), w: q.width, h: q.height },
                   hit: el ? (el.id || el.className) : null });
      });
      const hud = document.querySelector('.hud-top').getBoundingClientRect();
      return { items: out, hud: { l: hud.left, t: hud.top, w: hud.width, h: hud.height },
               title: document.querySelector('.hud-title').getBoundingClientRect().toJSON(),
               actions: document.querySelector('.hud-actions').getBoundingClientRect().toJSON() };
    }''')
    print(json.dumps(r, ensure_ascii=False, indent=1))
    b.close()