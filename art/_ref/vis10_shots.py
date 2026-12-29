# -*- coding: utf-8 -*-
"""VIS10 干净截图（不改状态）：顶栏 / 菜单面板 / 整页
用法：python art/_ref/vis10_shots.py
"""
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
OUT = 'D:/Agent/pet-battle-game/art/'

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
      P.state.coins = 123; P.state.gyms = P.state.gyms || {};
      P.cellCooldown.clear(); P.map().setView(P.me(), 17, {animate:false}); P.refreshPets();
    }''')
    page.wait_for_timeout(900)
    page.evaluate('''() => { const P = window.__mapPoc;
      P.state.coins = 123; P.saveState();
      document.getElementById('coinCount').textContent = '123';
      document.getElementById('gymPill').className = 'hud-pill badge-on';
      document.getElementById('gymCount').textContent = '2';
    }''')
    page.wait_for_timeout(200)
    page.screenshot(path=OUT + 'vis10-ui-full.png')
    page.screenshot(path=OUT + 'vis10-ui-top.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 96})
    page.evaluate("() => document.getElementById('btnMenu').click()")
    page.wait_for_timeout(250)
    page.screenshot(path=OUT + 'vis10-ui-panel.png')
    print('screenshots -> art/vis10-ui-full.png / vis10-ui-top.png / vis10-ui-panel.png')
    b.close()