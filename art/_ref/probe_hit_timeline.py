# -*- coding: utf-8 -*-
"""受击演出时间线探针：点一次招式按钮，采样 .fighter 的 class / img src / animationName。"""
import json
import sys
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True,
                           args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = b.new_context(viewport={'width': 430, 'height': 900}, geolocation=GEO,
                        permissions=['geolocation'], locale='zh-CN')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto(URL, wait_until='load', timeout=60000)
    page.wait_for_function('() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length > 0',
                           timeout=45000)
    page.wait_for_timeout(3000)
    page.evaluate("""() => { const P = window.__mapPoc;
      if (!P.state.pets.length) {
        const pet = P.newPet('metal', 5, { rarity: 'common', shiny: false,
          iv: { hp: 20, atk: 20, def: 20, spd: 20 }, nature: 'balanced' });
        P.state.pets.push(pet); P.state.active = pet.uid; P.saveState();
      }
      P.state.pets.forEach(p => { p.hp = P.statsFor(p).hp; }); P.saveState(); }""")
    page.wait_for_timeout(300)
    page.click('#btnBattle')
    page.wait_for_timeout(400)
    page.evaluate("() => { const b = window.__mapPoc.battle(); if (b) { b.myStats.spd = 99; b.enemy.spd = 0; } }")
    tl = page.evaluate("""async () => {
      const P = window.__mapPoc;
      const rnd = Math.random; Math.random = () => 0.5;
      const ef = document.getElementById('enemyFighter');
      const im = ef.querySelector('img');
      const t0 = performance.now();
      const out = [];
      const snap = () => out.push({
        t: Math.round(performance.now() - t0),
        cls: ef.className,
        anim: getComputedStyle(ef).animationName,
        imgAnim: getComputedStyle(im).animationName,
        lock: im.dataset.animLock || '0',
        frame: im.dataset.frame || '-',
        srcLen: im.src.length,
        floats: document.querySelectorAll('.dmg-float').length
      });
      document.querySelectorAll('#moveGrid button.move-btn')[0].click();
      for (let i = 0; i < 40; i++) { snap(); await new Promise(r => setTimeout(r, 25)); }
      Math.random = rnd;
      return out;
    }""")
    page.wait_for_timeout(50)
    print(json.dumps(tl, ensure_ascii=False))
    print('animLog:', json.dumps(page.evaluate('() => window.__mapPoc.animLog'), ensure_ascii=False))
    print('pageErrors:', errs)
    ctx.close(); b.close()
