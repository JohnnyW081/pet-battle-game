# -*- coding: utf-8 -*-
"""VIS6 截图 + 断言：顶部菜单合并 / 上下线条粗细 / 中文字号统一（390x844）
产出 art/vis6-ui-top.png / vis6-ui-menu.png / vis6-ui-bottom.png / vis6-ui-cards.txt
用法：python art/_ref/vis6_shots.py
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
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        page.on('console', lambda m: errs.append('[console] ' + m.text) if m.type == 'error' else None)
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
          const h = document.querySelector('.hud-top');
          const bt = document.querySelector('.hud-bottom');
          const csT = getComputedStyle(h), csB = getComputedStyle(bt);
          const btns = [...document.querySelectorAll('.hud-top .hud-actions .btn')].map(x => ({
            id: x.id, w: Math.round(x.getBoundingClientRect().width),
            right: Math.round(x.getBoundingClientRect().right),
            fs: getComputedStyle(x).fontSize }));
          const fontSizes = {};
          const sample = ['.hud-title', '.hud-pill', '.hud-actions .btn', '.bottom-head h3',
                          '.bottom-head span', '.pet-card .name', '.pet-card .dist', '.pet-card .lv',
                          '.shop-item .sprice', '.move-btn .mv-pow', '.dmg-float'];
          sample.forEach(s => {
            const e = document.querySelector(s);
            if (e) fontSizes[s] = getComputedStyle(e).fontSize;
          });
          return {
            topLine: csT.borderBottomWidth + ' ' + csT.borderBottomStyle + ' ' + csT.borderBottomColor,
            botLine: csB.borderTopWidth + ' ' + csB.borderTopStyle + ' ' + csB.borderTopColor,
            topShadow: csT.boxShadow, botShadow: csB.boxShadow,
            btns: btns, fontSizes: fontSizes,
            docScrollW: document.documentElement.scrollWidth,
            hudTop: Math.round(h.getBoundingClientRect().top)
          };
        }''')
        print(json.dumps(info, ensure_ascii=False, indent=1))

        page.screenshot(path=OUT + 'vis6-ui-top.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 96})
        page.screenshot(path=OUT + 'vis6-ui-bottom.png', clip={'x': 0, 'y': 700, 'width': 390, 'height': 144})

        # 打开菜单弹层
        page.evaluate("() => document.getElementById('btnMenu').click()")
        page.wait_for_timeout(300)
        menu = page.evaluate('''() => {
          const m = document.getElementById('menuModal');
          return { open: m.classList.contains('open'),
                   items: [...m.querySelectorAll('.menu-item')].map(x => x.textContent.trim()),
                   petCount: document.getElementById('petCount').textContent,
                   dexCount: document.getElementById('dexCount').textContent };
        }''')
        print('MENU:', json.dumps(menu, ensure_ascii=False))
        page.screenshot(path=OUT + 'vis6-ui-menu.png')

        # 点菜单里的 宠物 → 打开 petsModal
        page.evaluate("() => document.getElementById('menuPets').click()")
        page.wait_for_timeout(400)
        after = page.evaluate('''() => ({
          petsOpen: document.getElementById('petsModal').classList.contains('open'),
          menuOpen: document.getElementById('menuModal').classList.contains('open') })''')
        print('AFTER MENU->PETS:', json.dumps(after, ensure_ascii=False))
        page.evaluate("() => document.getElementById('petsModal').classList.remove('open')")

        # 菜单 → 图鉴 / 角色
        for item, modal in [('menuDex', 'dexModal'), ('menuRole', 'roleModal')]:
            page.evaluate("() => document.getElementById('btnMenu').click()")
            page.wait_for_timeout(150)
            page.evaluate("() => document.getElementById('%s').click()" % item)
            page.wait_for_timeout(300)
            r = page.evaluate("() => document.getElementById('%s').classList.contains('open')" % modal)
            print('%s -> %s open:' % (item, modal), r)
            page.evaluate("() => document.getElementById('%s').classList.remove('open')" % modal)

        print('pageerrors:', errs)
        b.close()


if __name__ == '__main__':
    main()