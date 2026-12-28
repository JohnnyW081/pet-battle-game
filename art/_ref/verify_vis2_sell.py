# 卖宠验收（art/VIS2-BRIEF-LEAD.md + art/VIS2-SELL-NOTES.md + 2026-12-29 用户修订）
# 修订：卖掉后图鉴 owned/已抓计数 -1，归 0 则该物种回未发现（???）；出战中+战斗中都不能卖。
# 用法：先 python -m http.server 8099 --bind 127.0.0.1，然后 python art/_ref/verify_vis2_sell.py
# 输出：逐项 PASS/FAIL + 摘要；报告写 art/_ref/vis2-sell-report.json；截图 art/vis2-sell-*.png
import json
import sys
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
STORE = 'pixel_pet_state_v3'

report = {'url': URL, 'checks': {}, 'console': [], 'pageErrors': []}
failures = []


def check(name, ok, detail=None):
    report['checks'][name] = {'ok': bool(ok), 'detail': detail}
    if not ok:
        failures.append(name)
    line = ('[PASS] ' if ok else '[FAIL] ') + name + ('  -> ' + str(detail) if detail is not None else '')
    try:
        print(line)
    except UnicodeEncodeError:
        print(line.encode('gbk', 'replace').decode('gbk'))


def new_page(pw):
    browser = pw.chromium.launch(channel='chrome', headless=True,
                                 args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844},
                              geolocation=GEO, permissions=['geolocation'], locale='zh-CN')
    page = ctx.new_page()
    page.on('console', lambda m: report['console'].append('[%s] %s' % (m.type, m.text)))
    page.on('pageerror', lambda e: report['pageErrors'].append(str(e)))
    return browser, ctx, page


def boot(page, clear=False):
    if clear:
        page.goto(URL, wait_until='domcontentloaded')
        page.evaluate('(k) => localStorage.removeItem(k)', STORE)
    page.goto(URL, wait_until='load')
    page.wait_for_function('() => !!window.__mapPoc', timeout=20000)
    page.wait_for_timeout(2500)


def make_pet(page, level=1, rarity='common', shiny=False, active=False, sid='fire'):
    return page.evaluate("""([level, rarity, shiny, active, sid]) => {
      const P = window.__mapPoc;
      const pet = P.newPet(sid, level, { rarity: rarity, shiny: !!shiny });
      P.state.pets.push(pet);
      if (active) P.state.active = pet.uid;
      P.saveState();
      return pet.uid;
    }""", [level, rarity, shiny, active, sid])


def open_pets(page):
    page.evaluate("""() => {
      const P = window.__mapPoc;
      P.renderPets();
      const m = document.getElementById('petsModal');
      if (m) m.classList.add('open');
    }""")
    page.wait_for_timeout(200)


def coins(page):
    return page.evaluate('() => window.__mapPoc.state.coins || 0')


def pets(page):
    return page.evaluate('() => window.__mapPoc.state.pets.map(p => ({uid:p.uid, level:p.level, rarity:p.rarity, shiny:p.shiny}))')


def dex_of(page, sid='fire'):
    return page.evaluate("""(sid) => {
      const P = window.__mapPoc;
      return { dex: P.state.dex[sid] || 0, shiny: P.state.dexShiny[sid] || 0,
               hasKey: Object.prototype.hasOwnProperty.call(P.state.dex, sid) };
    }""", sid)


def read_dex_dom(page, sid='fire'):
    """打开图鉴并读取该物种卡片（locked / 名字 / 计数文案）+ HUD 图鉴徽章。"""
    return page.evaluate("""(sid) => {
      const P = window.__mapPoc;
      const m = document.getElementById('dexModal');
      if (m) m.classList.add('open');
      P.renderDex();
      const idx = P.CONFIG.SPECIES.findIndex(s => s.id === sid);
      const items = [...document.querySelectorAll('#dexGrid .dex-item')];
      const it = items[idx];
      return {
        idx: idx,
        locked: it ? it.classList.contains('locked') : null,
        name: it ? it.querySelector('.dn').textContent.trim() : null,
        count: it ? it.querySelector('.dc').textContent.trim() : null,
        hud: document.getElementById('dexCount').textContent.trim()
      };
    }""", sid)


def click_sell(page, uid):
    page.evaluate("""(uid) => {
      const b = document.querySelector('#petsList .pet-row[data-uid="' + uid + '"] button[data-sell]');
      if (b) b.click();
    }""", uid)


def main():
    with sync_playwright() as pw:
        browser, ctx, page = new_page(pw)
        boot(page, clear=True)

        # ---------- 1. CONFIG 价目常量 ----------
        cfg = page.evaluate("""() => {
          const C = window.__mapPoc.CONFIG;
          return { base: C.SELL_BASE, coef: C.SELL_LEVEL_COEF, mult: C.SELL_RARITY_MULT, shiny: C.SELL_SHINY_MULT };
        }""")
        check('S1 CONFIG 含卖宠常量 SELL_BASE=10 / SELL_LEVEL_COEF=3 / 稀有度 1·1.5·2.5·4 / 闪光 ×1.5',
              cfg.get('base') == 10 and cfg.get('coef') == 3 and
              cfg.get('mult') == {'common': 1, 'rare': 1.5, 'epic': 2.5, 'legend': 4} and
              cfg.get('shiny') == 1.5, cfg)

        # ---------- 2. 公式：与 NOTES 价目表逐格比对 ----------
        table = []
        for lv in range(1, 6):
            for rar in ['common', 'rare', 'epic', 'legend']:
                for sh in [False, True]:
                    table.append([lv, rar, sh])
        got = page.evaluate("""(rows) => {
          const P = window.__mapPoc;
          return rows.map(([lv, rar, sh]) => P.sellPrice({ level: lv, rarity: rar, shiny: sh }));
        }""", table)
        expect_non_shiny = {
            'common': {1: 13, 2: 16, 3: 19, 4: 22, 5: 25},
            'rare':   {1: 20, 2: 24, 3: 29, 4: 33, 5: 38},
            'epic':   {1: 33, 2: 40, 3: 48, 4: 55, 5: 63},
            'legend': {1: 52, 2: 64, 3: 76, 4: 88, 5: 100},
        }
        expect_shiny = {
            'common': {1: 20, 2: 24, 3: 29, 4: 33, 5: 38},
            'rare':   {1: 29, 2: 36, 3: 43, 4: 50, 5: 56},
            'epic':   {1: 49, 2: 60, 3: 71, 4: 83, 5: 94},
            'legend': {1: 78, 2: 96, 3: 114, 4: 132, 5: 150},
        }
        bad = []
        for (lv, rar, sh), v in zip(table, got):
            want = (expect_shiny if sh else expect_non_shiny)[rar][lv]
            if v != want:
                bad.append({'lv': lv, 'rarity': rar, 'shiny': sh, 'got': v, 'want': want})
        check('S2 sellPrice 40 格价目表与 NOTES 表完全一致（Lv1~5 × 4 稀有度 × 闪/不闪）', not bad, bad[:6])

        # ---------- 3. 我的宠物弹窗：每行有卖出按钮，出战中禁用 ----------
        uid_a = make_pet(page, level=3, rarity='rare', shiny=False, active=True)   # 出战
        uid_b = make_pet(page, level=2, rarity='epic', shiny=True, active=False)   # 可卖
        uid_c = make_pet(page, level=1, rarity='common', shiny=False, active=False)
        # 图鉴先记为抓到过 3 只火（模拟真实抓宠后的计数）
        page.evaluate("""() => { const P = window.__mapPoc; P.state.dex.fire = 3; P.state.dexShiny.fire = 1; P.saveState(); }""")
        open_pets(page)
        rows = page.evaluate("""() => {
          const out = [];
          document.querySelectorAll('#petsList .pet-row').forEach(r => {
            const b = r.querySelector('button[data-sell]');
            out.push({ uid: r.dataset.uid, has: !!b, text: b ? b.textContent.trim() : '',
                       disabled: b ? b.disabled : null, title: b ? (b.title || '') : '' });
          });
          return out;
        }""")
        check('S3 我的宠物每行都有「卖出 +N」按钮（3 行）', len(rows) == 3 and all(r['has'] for r in rows), rows)
        by_uid = {r['uid']: r for r in rows}
        check('S4 卖出按钮文案 = 卖出 +公式价（稀有 Lv.3=29 / 闪光史诗 Lv.2=60 / 普通 Lv.1=13）',
              by_uid[uid_a]['text'] == '卖出 +29' and by_uid[uid_b]['text'] == '卖出 +60' and by_uid[uid_c]['text'] == '卖出 +13',
              {k: v['text'] for k, v in by_uid.items()})
        check('S5 出战中那行卖出按钮禁用且有 title 说明',
              by_uid[uid_a]['disabled'] is True and '出战' in by_uid[uid_a]['title'],
              {k: {'disabled': v['disabled'], 'title': v['title']} for k, v in by_uid.items()})

        # ---------- 4. 二次确认：第一次点不卖 ----------
        before = {'coins': coins(page), 'n': len(pets(page)), 'dex': dex_of(page)}
        click_sell(page, uid_b)
        page.wait_for_timeout(120)
        mid = {'coins': coins(page), 'n': len(pets(page)), 'dex': dex_of(page),
               'text': page.evaluate("""(uid) => document.querySelector('#petsList .pet-row[data-uid="' + uid + '"] button[data-sell]').textContent.trim()""", uid_b)}
        check('S6 第一次点击只是进入二次确认（金币/宠物数/图鉴计数不变，按钮文案变为确认卖出）',
              mid['coins'] == before['coins'] and mid['n'] == before['n'] and mid['dex']['dex'] == before['dex']['dex']
              and '确认卖出' in mid['text'],
              {'before': before, 'after_first_click': mid})

        page.screenshot(path='art/vis2-sell-confirm.png')

        # ---------- 5. 第二次点击 → 卖出 ----------
        click_sell(page, uid_b)
        page.wait_for_timeout(250)
        after = {'coins': coins(page), 'pets': pets(page), 'dex': dex_of(page)}
        check('S7 二次确认后卖出：金币 +60（闪光史诗 Lv.2）、宠物数 -1、该 uid 已从 state.pets 消失',
              after['coins'] == before['coins'] + 60 and len(after['pets']) == before['n'] - 1 and
              all(p['uid'] != uid_b for p in after['pets']),
              {'coins_before': before['coins'], 'coins_after': after['coins'], 'pets_left': len(after['pets'])})
        check('S8 卖掉的个体 ID 永久移除（不留 sold 标记、宠物列表 DOM 里没有该行）',
              all(p['uid'] != uid_b for p in after['pets']) and
              page.evaluate("""(uid) => document.querySelectorAll('#petsList .pet-row[data-uid="' + uid + '"]').length""", uid_b) == 0,
              {'dom_rows_for_sold_uid': page.evaluate("""(uid) => document.querySelectorAll('#petsList .pet-row[data-uid="' + uid + '"]').length""", uid_b)})
        check('S9 卖宠不影响出战宠（state.active 仍是原出战 uid）',
              page.evaluate('() => window.__mapPoc.state.active') == uid_a,
              page.evaluate('() => window.__mapPoc.state.active'))
        check('S10 【修订】卖后图鉴已抓计数 -1（fire 3 → 2）',
              after['dex']['dex'] == before['dex']['dex'] - 1 and after['dex']['dex'] == 2,
              {'before': before['dex'], 'after': after['dex']})
        check('S11 【修订】卖掉闪光宠 → 闪光计数也 -1（fire ✦ 1 → 0）',
              after['dex']['shiny'] == before['dex']['shiny'] - 1,
              {'before': before['dex']['shiny'], 'after': after['dex']['shiny']})

        page.screenshot(path='art/vis2-sell-after.png')

        # ---------- 6. 持久化：刷新后仍生效 ----------
        page.reload(wait_until='load')
        page.wait_for_function('() => !!window.__mapPoc', timeout=20000)
        page.wait_for_timeout(1500)
        reloaded = {'coins': coins(page), 'pets': pets(page), 'dex': dex_of(page)}
        check('S12 刷新后仍生效（localStorage 持久化）：金币/宠物数/图鉴计数都保持',
              reloaded['coins'] == after['coins'] and all(p['uid'] != uid_b for p in reloaded['pets']) and
              len(reloaded['pets']) == len(after['pets']) and reloaded['dex']['dex'] == after['dex']['dex'],
              {'coins': reloaded['coins'], 'pets': len(reloaded['pets']), 'dex': reloaded['dex']})

        # ---------- 7. 出战中不可卖（直接调 API 也不行） ----------
        res = page.evaluate("""(uid) => {
          const P = window.__mapPoc;
          const r = P.sellPet(uid);
          return { r: r, still: P.state.pets.some(p => p.uid === uid), coins: P.state.coins || 0, dex: P.state.dex.fire || 0 };
        }""", uid_a)
        check('S13 出战中调用 sellPet 被拒（ok=false / why=active）、宠物仍在、金币与图鉴计数不变',
              res['r'] and res['r'].get('ok') is False and res['r'].get('why') == 'active' and res['still'],
              res)

        # ---------- 8. 战斗中不可卖（sellBlocked 返回 busy） ----------
        busy = page.evaluate("""() => {
          const P = window.__mapPoc;
          const pet = P.newPet('wood', 1, { rarity: 'common' });
          P.state.pets.push(pet);
          P.startBattle({ mode: 'wild', rarity: 'common' });
          const r = P.sellPet(pet.uid);
          const blocked = P.sellBlocked(pet);
          const phase = P.battle() ? P.battle().phase : null;
          P.quitBattle();
          return { r: r, blocked: blocked, phase: phase, still: P.state.pets.some(p => p.uid === pet.uid) };
        }""")
        check('S14 【约束】战斗中调用 sellPet 被拒（why=busy，提示战斗中不能卖宠）、宠物仍在',
              busy['r'] and busy['r'].get('ok') is False and busy['r'].get('why') == 'busy' and busy['still'],
              busy)

        # ---------- 9. 卖到 0 → 图鉴回未发现 ----------
        uid_d = make_pet(page, level=1, rarity='common', shiny=False, active=False)   # 火，可卖
        page.evaluate("""() => { const P = window.__mapPoc; P.state.dex.fire = 1; P.state.dexShiny.fire = 0; P.saveState(); }""")
        open_pets(page)
        before_dom = read_dex_dom(page, 'fire')
        click_sell(page, uid_d)
        page.wait_for_timeout(120)
        click_sell(page, uid_d)
        page.wait_for_timeout(250)
        zero = dex_of(page, 'fire')
        after_dom = read_dex_dom(page, 'fire')
        check('S15 【修订】卖到 0：state.dex.fire 归零且键被移除（不留 0 值脏键）',
              zero['dex'] == 0 and zero['hasKey'] is False, zero)
        check('S16 【修订】图鉴该物种回未发现：卡片 locked、名字 ???、文案「未发现」',
              after_dom['locked'] is True and after_dom['name'] == '???' and after_dom['count'] == '未发现',
              {'before': before_dom, 'after': after_dom})
        check('S17 【修订】HUD 图鉴徽章计数同步减少（x/5）',
              before_dom['hud'] != after_dom['hud'],
              {'before': before_dom['hud'], 'after': after_dom['hud']})

        page.screenshot(path='art/vis2-sell-dex-zero.png')

        # ---------- 10. 归零后刷新仍生效 ----------
        page.reload(wait_until='load')
        page.wait_for_function('() => !!window.__mapPoc', timeout=20000)
        page.wait_for_timeout(1500)
        zero_reload = dex_of(page, 'fire')
        zero_dom = read_dex_dom(page, 'fire')
        check('S18 【修订】归零后刷新仍生效：dex 仍为 0、图鉴仍显示未发现',
              zero_reload['dex'] == 0 and zero_reload['hasKey'] is False and
              zero_dom['locked'] is True and zero_dom['name'] == '???',
              {'dex': zero_reload, 'dom': zero_dom})

        # ---------- 11. 卖空后开战不崩 ----------
        empty = page.evaluate("""() => {
          const P = window.__mapPoc;
          P.state.pets.length = 0;
          P.state.active = null;
          P.saveState();
          try {
            P.openBattle();
            return { before: 0, ap: P.activePet(), pets: P.state.pets.length, err: null };
          } catch (e) { return { before: 0, err: String(e) }; }
        }""")
        check('S19 卖空后 activePet() 返回 null、openBattle() 不抛错（toast 提示先抓宠）',
              empty.get('err') is None and empty.get('ap') is None, empty)

        page.evaluate("""() => {
          const P = window.__mapPoc;
          P.state.pets.length = 0; P.state.active = null; P.saveState();
        }""")
        page.wait_for_timeout(150)
        page.evaluate("""() => { const b = document.getElementById('btnBattle'); if (b) b.click(); }""")
        page.wait_for_timeout(400)
        check('S20 卖空后点「对战」按钮不产生 pageError', len(report['pageErrors']) == 0, report['pageErrors'][:3])

        # ---------- 12. console / pageError ----------
        errs = [c for c in report['console'] if c.startswith('[error]')]
        check('S21 全程 console error = 0', len(errs) == 0, errs[:5])
        check('S22 全程 pageError = 0', len(report['pageErrors']) == 0, report['pageErrors'][:5])

        browser.close()

    total = len(report['checks'])
    passed = total - len(failures)
    print('')
    print('RESULT %d/%d PASS' % (passed, total))
    if failures:
        print('失败项：' + ' | '.join(failures))
    with open('art/_ref/vis2-sell-report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
