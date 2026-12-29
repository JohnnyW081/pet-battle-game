# -*- coding: utf-8 -*-
import io, sys, json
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
    page.wait_for_timeout(1000)
    cards = page.evaluate('''() => {
      const P = window.__mapPoc;
      return [...document.querySelectorAll('.pet-card')].map(c => {
        const ctr = c.querySelector('.ctr');
        const tier = c.querySelector('.tier');
        const dist = c.querySelector('.dist');
        return {
          ctrText: ctr ? ctr.textContent : '(no .ctr)',
          ctrClass: ctr ? ctr.className : '(none)',
          tierText: tier ? tier.textContent : '(no .tier)',
          distClass: dist ? dist.className : '(none)',
          distText: dist ? dist.textContent : '(none)',
          outer: c.querySelector('.meta') ? c.querySelector('.meta').innerHTML.slice(0, 200) : '(no meta)'
        };
      });
    }''')
    for c in cards:
        print(json.dumps(c, ensure_ascii=False))
    b.close()