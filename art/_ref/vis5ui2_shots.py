# -*- coding: utf-8 -*-
"""VIS5-UI2 截图：底部卡片「选中=粗金框 / 未选中=细框」对比（390x844）
选中动作放在同一个 evaluate 里做（与 verify_poc 同法），避免 page.click 后被 map 事件重渲染冲掉。
产出 art/vis5-ui2-bottom.png（未选中态）/ vis5-ui2-sel.png（选中态）/ vis5-ui2-cards.txt
用法：python art/_ref/vis5ui2_shots.py
"""
import json
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
OUT = 'D:/Agent/pet-battle-game/art/'


def probe():
    return '''() => {
      return [...document.querySelectorAll('.pet-card')].map(c => {
        const r = c.getBoundingClientRect();
        const cs = getComputedStyle(c);
        return { sel: c.classList.contains('sel'), shiny: c.classList.contains('shiny'),
                 rlegend: c.classList.contains('r-legend'), rarer: c.classList.contains('r-rare'),
                 border: cs.border, shadow: cs.boxShadow,
                 w: Math.round(r.width), h: Math.round(r.height) };
      });
    }'''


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

        before = page.evaluate(probe())
        page.screenshot(path=OUT + 'vis5-ui2-bottom.png',
                        clip={'x': 0, 'y': 700, 'width': 390, 'height': 144})
        print('未选中态 -> art/vis5-ui2-bottom.png')

        # 选中动作与读取放在同一个 evaluate 内（同 verify_poc 做法）
        after = page.evaluate('''() => {
          const card = document.querySelector('.pet-card');
          if (card) card.click();
          return ('__PROBE__') + JSON.stringify([...document.querySelectorAll('.pet-card')].map(c => {
            const r = c.getBoundingClientRect();
            const cs = getComputedStyle(c);
            return { sel: c.classList.contains('sel'), shiny: c.classList.contains('shiny'),
                     rlegend: c.classList.contains('r-legend'), rarer: c.classList.contains('r-rare'),
                     border: cs.border, shadow: cs.boxShadow,
                     w: Math.round(r.width), h: Math.round(r.height) };
          }));
        }''')
        after = json.loads(after[len('__PROBE__'):])
        page.screenshot(path=OUT + 'vis5-ui2-sel.png',
                        clip={'x': 0, 'y': 700, 'width': 390, 'height': 144})
        print('选中态 -> art/vis5-ui2-sel.png')

        with open(OUT + 'vis5-ui2-cards.txt', 'w', encoding='utf-8') as f:
            f.write('=== 未选中 ===\n' + json.dumps(before, ensure_ascii=False, indent=1) + '\n')
            f.write('=== 选中后 ===\n' + json.dumps(after, ensure_ascii=False, indent=1) + '\n')
        print('card probe -> art/vis5-ui2-cards.txt')
        b.close()


if __name__ == '__main__':
    main()