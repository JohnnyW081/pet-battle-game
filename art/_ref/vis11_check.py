# -*- coding: utf-8 -*-
"""VIS11 自检：顶栏右对齐 + 顶栏按钮细框（390x844）
用法：python art/_ref/vis11_check.py
产出 art/vis11-ui-top.png / vis11-ui-full.png / vis11-ui-modal.png + vis11-ui-report.json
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
        page.evaluate('''() => {
          const P = window.__mapPoc;
          if (!P.state.pets.length) { const p = P.newPet('fire', 5); P.state.pets.push(p); P.state.active = p.uid; }
          P.state.pets.forEach(p => { p.hp = P.statsFor(p).hp; });
          P.cellCooldown.clear(); P.map().setView(P.me(), 17, {animate:false}); P.refreshPets();
        }''')
        page.wait_for_timeout(900)

        d = page.evaluate('''() => {
          const R = e => { const q = e.getBoundingClientRect(); return { l: Math.round(q.left), r: Math.round(q.right), t: Math.round(q.top), b: Math.round(q.bottom) }; };
          const cs = e => { const c = getComputedStyle(e); return { bw: c.borderTopWidth, bc: c.borderTopColor, bs: c.boxShadow }; };
          const btns = [...document.querySelectorAll('.hud-actions .btn')];
          const pills = [...document.querySelectorAll('.hud-top .hud-pill')];
          const modalBtn = document.querySelector('#shopModal .btn');
          return {
            vw: window.innerWidth,
            actions: R(document.querySelector('.hud-actions')),
            pills: pills.map(p => ({ id: p.id, ...R(p) })),
            btns: btns.map(x => ({ id: x.id, ...R(x), cs: cs(x) })),
            pillCS: cs(pills[0]),
            cardCS: (() => { const e = document.querySelector('.pet-card'); return e ? cs(e) : null; })(),
            globalBtnCS: modalBtn ? cs(modalBtn) : null,
            docScrollW: document.documentElement.scrollWidth,
            actionsOverflow: (() => { const a = document.querySelector('.hud-actions'); return a.scrollWidth > a.clientWidth + 1; })()
          };
        }''')
        rep['measure'] = d

        # ① 右对齐
        check('顶栏按钮组贴右：.hud-actions.right == 390-10',
              abs(d['actions']['r'] - (d['vw'] - 10)) <= 1, d['actions'])
        check('5 个按钮都贴右（最右按钮 right == 380）',
              max(x['r'] for x in d['btns']) == d['vw'] - 10, [x['r'] for x in d['btns']])
        check('方框行（pill）与按钮行右边缘一致（整块右对齐）',
              max(p['r'] for p in d['pills']) == d['actions']['r'],
              {'pillsRight': max(p['r'] for p in d['pills']), 'actionsRight': d['actions']['r']})
        check('390 宽下无横向溢出、按钮组不滚动',
              d['docScrollW'] <= 390 and not d['actionsOverflow'],
              {'docScrollW': d['docScrollW'], 'overflow': d['actionsOverflow']})

        # ② 顶栏按钮细框
        check('顶栏 5 按钮 border = 1px #1a2542（与 .hud-pill / .pet-card 一致）',
              all(x['cs']['bw'] == '1px' and x['cs']['bc'] == 'rgb(26, 37, 66)' for x in d['btns'])
              and d['pillCS']['bw'] == '1px' and d['pillCS']['bc'] == 'rgb(26, 37, 66)'
              and d['cardCS'] and d['cardCS']['bw'] == '1px' and d['cardCS']['bc'] == 'rgb(26, 37, 66)',
              {'btns': [x['cs'] for x in d['btns']], 'pill': d['pillCS'], 'card': d['cardCS']})
        check('顶栏普通按钮去掉了粗 inset 高光（box-shadow none）',
              all(x['cs']['bs'] == 'none' for x in d['btns'] if x['id'] != 'btnBattle'),
              [x['cs']['bs'] for x in d['btns'] if x['id'] != 'btnBattle'])
        check('对战按钮保留金色强调但同样 1px（inset 1px #d8a53a）',
              'rgb(216, 165, 58) 0px 0px 0px 1px inset' in [x['cs']['bs'] for x in d['btns'] if x['id'] == 'btnBattle'][0],
              [x['cs']['bs'] for x in d['btns'] if x['id'] == 'btnBattle'][0])
        check('全页 .btn 未被改（弹窗按钮仍是 2px #05070f）',
              d['globalBtnCS'] and d['globalBtnCS']['bw'] == '2px' and d['globalBtnCS']['bc'] == 'rgb(5, 7, 15)',
              d['globalBtnCS'])

        # 截图
        page.screenshot(path=OUT + 'vis11-ui-full.png')
        page.screenshot(path=OUT + 'vis11-ui-top.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 96})
        page.evaluate("() => document.getElementById('btnShop').click()")
        page.wait_for_timeout(300)
        page.screenshot(path=OUT + 'vis11-ui-modal.png')
        print('screenshots -> art/vis11-ui-full.png / vis11-ui-top.png / vis11-ui-modal.png')

        check('pageerror / console error 0', len(rep['errors']) == 0, rep['errors'][:4])
        b.close()

    open(OUT + 'vis11-ui-report.json', 'w', encoding='utf-8').write(json.dumps(rep, ensure_ascii=False, indent=1))
    print('checks=%d fails=%d' % (len(rep['checks']), len(fails)))
    if fails:
        print('FAILED: ' + ' | '.join(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    raise SystemExit(main())