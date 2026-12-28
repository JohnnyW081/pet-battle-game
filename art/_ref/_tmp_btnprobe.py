# -*- coding: utf-8 -*-
import io, sys
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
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
    page.evaluate('''() => {
      const P = window.__mapPoc;
      if (!P.state.pets.length) { const p = P.newPet('fire', 5); P.state.pets.push(p); P.state.active = p.uid; }
      P.state.pets.forEach(p => { p.hp = P.statsFor(p).hp; });
      P.cellCooldown.clear(); P.map().setView(P.me(), 17, {animate:false}); P.refreshPets();
    }''')
    page.wait_for_timeout(900)
    page.evaluate('''() => { const P = window.__mapPoc; const k = [...P.petMarkers.keys()][0]; if (k) P.tryCatch(k); }''')
    page.wait_for_timeout(300)
    r = page.evaluate('''() => {
      const a = document.getElementById('btnEncAttack'), b = document.getElementById('btnEncBallNormal');
      const ca = getComputedStyle(a), cb = getComputedStyle(b);
      return { aClass: a.className, bClass: b.className, aColor: ca.color, bColor: cb.color,
               aGold: ca.boxShadow, bGold: cb.boxShadow,
               aFull: a.className.includes('primary') };
    }''')
    print(r)
    b.close()