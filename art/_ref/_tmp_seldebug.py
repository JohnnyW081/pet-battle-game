import json
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--no-proxy-server'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, geolocation=GEO,
                        permissions=['geolocation'], locale='zh-CN')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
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
    r = page.evaluate('''() => {
      const P = window.__mapPoc;
      const card = document.querySelector('.pet-card');
      const key = card ? card.dataset.key : '(no card)';
      const hasKey = key !== '(no card)' && P.petMarkers.has(key);
      const nMarkers = P.petMarkers.size;
      if (card) card.click();
      const selAfter = document.querySelectorAll('.pet-card.sel').length;
      return { key: key, hasKey: hasKey, nMarkers: nMarkers, selAfter: selAfter,
               cardSel: card ? card.classList.contains('sel') : '(no card)' };
    }''')
    print(json.dumps(r, ensure_ascii=False))
    print('pageerrors:', errs)
    b.close()