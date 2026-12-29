# -*- coding: utf-8 -*-
"""VIS13 自检：品质/闪光改为名字颜色（390x844）
用法：python art/_ref/vis13_check.py
产出 art/vis13-ui-pets.png / vis13-ui-nearby.png / vis13-ui-enc.png + vis13-ui-report.json
"""
import json
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
OUT = 'D:/Agent/pet-battle-game/art/'
rep = {'checks': {}, 'errors': []}
fails = []


def check(name, ok, detail=None):
    rep['checks'][name] = {'ok': bool(ok), 'detail': detail}
    if not ok:
        fails.append(name)
    line = ('[PASS] ' if ok else '[FAIL] ') + name + ('  -> ' + str(detail) if detail is not None else '')
    try:
        print(line)
    except UnicodeEncodeError:
        print(line.encode('gbk', 'replace').decode('gbk'))


def main():
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', headless=True, args=['--no-proxy-server'])
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, geolocation=GEO,
                            permissions=['geolocation'], locale='zh-CN')
        page = ctx.new_page()
        page.on('pageerror', lambda e: rep['errors'].append('PAGEERR ' + str(e)))
        page.on('console', lambda m: rep['errors'].append('CONSOLE ' + m.text) if m.type == 'error' else None)
        page.goto(URL, wait_until='load')
        page.wait_for_function('() => window.__mapPoc && window.__mapPoc.map()')
        page.wait_for_timeout(1200)

        # 1) 四个颜色类的 computed color
        cols = page.evaluate('''() => {
          const mk = cls => { const s = document.createElement('span');
            s.className = cls; s.textContent = 'x';
            document.body.appendChild(s);
            const c = getComputedStyle(s).color; s.remove(); return c; };
          return { common: mk('name name-common'), rare: mk('name name-rare'), epic: mk('name name-epic'),
                   legend: mk('name name-legend'), shiny: mk('name name-shiny') };
        }''')
        rep['colors'] = cols
        check('稀有 = 紫 / 闪光 = 金（用户指定），史诗橙 / 传说红 / 普通白',
              cols['rare'] == 'rgb(192, 132, 252)' and cols['shiny'] == 'rgb(251, 191, 36)'
              and cols['epic'] == 'rgb(251, 146, 60)' and cols['legend'] == 'rgb(248, 113, 113)'
              and cols['common'] == 'rgb(234, 241, 255)', cols)

        # 2) 我的精灵：4 档 + 闪光，看 .pname 颜色
        pets = page.evaluate('''() => {
          const P = window.__mapPoc;
          P.state.pets = [];
          const mk = (rarity, shiny) => { const p = P.newPet('fire', 5, {rarity: rarity, shiny: shiny});
            P.state.pets.push(p); return p; };
          mk('common', false); mk('rare', false); mk('epic', false); mk('legend', false); mk('rare', true);
          P.state.active = P.state.pets[0].uid;
          P.saveState();
          P.renderPets();
          document.getElementById('petsModal').classList.add('open');
          return [...document.querySelectorAll('#petsList .pet-row')].map(r => {
            const n = r.querySelector('.pname');
            return { cls: n.className, color: getComputedStyle(n).color,
                     name: n.textContent.trim().slice(0, 6),
                     rarity: r.dataset.rarity, shiny: r.dataset.shiny,
                     badges: r.querySelectorAll('.rarity-badge').length,
                     badgeDisplay: (r.querySelector('.rarity-badge') || null)
                       ? getComputedStyle(r.querySelector('.rarity-badge')).display : 'none' };
          });
        }''')
        rep['pets'] = pets
        by = {p['rarity'] + ('+shiny' if p['shiny'] == '1' else ''): p for p in pets}
        check('我的精灵：普通白 / 稀有紫 / 史诗橙 / 传说红 / 稀有+闪光=金（闪光优先）',
              by['common']['color'] == cols['common']
              and by['rare']['color'] == cols['rare']
              and by['epic']['color'] == cols['epic']
              and by['legend']['color'] == cols['legend']
              and by['rare+shiny']['color'] == cols['shiny'],
              {k: v['color'] for k, v in by.items()})
        check('我的精灵：稀有度徽章不再显示（display none / 不渲染）',
              all(p['badges'] == 0 or p['badgeDisplay'] == 'none' for p in pets), [p['badges'] for p in pets])
        page.screenshot(path=OUT + 'vis13-ui-pets.png')
        page.evaluate("() => document.getElementById('petsModal').classList.remove('open')")

        # 3) 附近精灵卡片
        page.evaluate('''() => { const P = window.__mapPoc;
          P.cellCooldown.clear(); P.map().setView(P.me(), 17, {animate:false}); P.refreshPets(); }''')
        page.wait_for_timeout(900)
        near = page.evaluate('''() => [...document.querySelectorAll('.pet-card')].map(c => {
          const n = c.querySelector('.name');
          return { cls: n.className, color: getComputedStyle(n).color, rarity: c.dataset.rarity,
                   shiny: c.querySelector('img').dataset.shiny,
                   badges: c.querySelectorAll('.rarity-badge').length };
        })''')
        rep['nearby'] = near
        check('附近精灵卡片名字带 name-* class 且无徽章',
              bool(near) and all('name-' in n['cls'] and n['badges'] == 0 for n in near), near[:3])
        page.screenshot(path=OUT + 'vis13-ui-nearby.png',
                        clip={'x': 0, 'y': 700, 'width': 390, 'height': 144})

        # 4) 遭遇面板
        enc = page.evaluate('''() => {
          const P = window.__mapPoc;
          const k = [...P.petMarkers.keys()][0];
          if (!k) return { skip: 'no pet' };
          P.tryCatch(k);
          const w = document.getElementById('encWildName');
          const m = document.getElementById('encMyName');
          return { wildCls: w.className, wildColor: getComputedStyle(w).color,
                   myCls: m.className, myColor: getComputedStyle(m).color,
                   badges: document.querySelectorAll('#encModal .rarity-badge').length,
                   shinyMarks: document.querySelectorAll('#encModal .shiny-mark').length };
        }''')
        rep['enc'] = enc
        check('遭遇面板：双方名字带 name-* class，无徽章',
              enc and not enc.get('skip') and 'name-' in enc['wildCls'] and 'name-' in enc['myCls']
              and enc['badges'] == 0, enc)
        page.wait_for_timeout(300)
        page.screenshot(path=OUT + 'vis13-ui-enc.png')

        check('pageerror / console error 0', len(rep['errors']) == 0, rep['errors'][:4])
        b.close()

    open(OUT + 'vis13-ui-report.json', 'w', encoding='utf-8').write(json.dumps(rep, ensure_ascii=False, indent=1))
    print('checks=%d fails=%d' % (len(rep['checks']), len(fails)))
    if fails:
        print('FAILED: ' + ' | '.join(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    raise SystemExit(main())