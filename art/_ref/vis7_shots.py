# -*- coding: utf-8 -*-
"""VIS7 截图：390×844 底部抽屉（中文 12px / 数字 10px）确认
用法：python art/_ref/vis7_shots.py
"""
import json
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
OUT = 'D:/Agent/pet-battle-game/art/'


def main():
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

        info = page.evaluate('''() => {
          const r = document.querySelector('.hud-bottom').getBoundingClientRect();
          const cards = [...document.querySelectorAll('.pet-card')];
          const cjk = [...document.querySelectorAll('.hud-bottom *')].filter(e => {
            let t = ''; e.childNodes.forEach(n => { if (n.nodeType === 3) t += n.textContent; });
            return /[\\u4e00-\\u9fff]/.test(t.trim());
          }).map(e => getComputedStyle(e).fontSize);
          return { bottom: Math.round(r.top), h: Math.round(r.height), cards: cards.length,
                   cjkFontSizes: [...new Set(cjk)], docScrollW: document.documentElement.scrollWidth };
        }''')
        print(json.dumps(info, ensure_ascii=False))
        page.screenshot(path=OUT + 'vis7-ui-bottom.png',
                        clip={'x': 0, 'y': 844 - 130, 'width': 390, 'height': 130})
        page.screenshot(path=OUT + 'vis7-ui-full.png')
        print('screenshots -> art/vis7-ui-bottom.png / vis7-ui-full.png')
        b.close()


if __name__ == '__main__':
    main()