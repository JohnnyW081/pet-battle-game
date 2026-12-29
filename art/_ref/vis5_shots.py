# -*- coding: utf-8 -*-
"""VIS5 截图：顶栏贴顶 + 底部抽屉文字小一号（390x844）
产出 art/vis5-ui-full.png / vis5-ui-top.png / vis5-ui-bottom.png
用法：python art/_ref/vis5_shots.py
"""
import io, sys, json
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

        top = page.evaluate('''() => {
          const h = document.querySelector('.hud-top');
          const r = h.getBoundingClientRect();
          const items = [...h.querySelectorAll('.hud-title, .hud-pill, .hud-actions .btn')].map(e => {
            const q = e.getBoundingClientRect();
            const cs = getComputedStyle(e);
            return { cls: e.className.split(' ')[0], top: Math.round(q.top),
                     h: Math.round(q.height), padV: cs.paddingTop + ' / ' + cs.paddingBottom,
                     fs: cs.fontSize, lh: cs.lineHeight, base: Math.round(q.bottom) };
          });
          return { top: Math.round(r.top), h: Math.round(r.height), items: items,
                   bodyTop: Math.round(document.body.getBoundingClientRect().top) };
        }''')
        top_json = json.dumps(top, ensure_ascii=False, indent=1)
        io.open(OUT + 'vis5-top.txt', 'w', encoding='utf-8').write(top_json)
        print('TOP BAR ->', top_json[:400])

        page.screenshot(path=OUT + 'vis5-ui-full.png')
        page.screenshot(path=OUT + 'vis5-ui-top.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 90})
        page.screenshot(path=OUT + 'vis5-ui-bottom.png',
                        clip={'x': 0, 'y': 720, 'width': 390, 'height': 124})
        print('screenshots -> art/vis5-ui-full.png / vis5-ui-top.png / vis5-ui-bottom.png')
        b.close()


if __name__ == '__main__':
    main()