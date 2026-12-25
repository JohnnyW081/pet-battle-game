# -*- coding: utf-8 -*-
"""战斗闭环验收（2026-12-25）：胜/负结算后自动退出战斗画面 + 中途退出不再后台结算
覆盖：
  1. 胜利：结果横幅 + toast（含 EXP）→ 自动关闭 battleModal → 回到地图；phase=ENDED / win=true
  2. 失败：结果先出 → 自动关闭 battleModal；phase=ENDED / win=false
  3. 战斗中手动「退出」：立即关闭面板、phase=ENDED、forfeited=true、toast「已退出战斗」；等待 >2 个行动间隔后无后台继续结算（日志/血量/回合数不变）
  4. ACTING 中退出后立刻开新战斗：旧定时器失效（新战斗 1.6s 后仍是 IDLE、双方 HP 不变）
  5. console error 0 / pageError 0
用法：python -m http.server 8099 --bind 127.0.0.1 然后 python art/_ref/verify_battle_exit.py
"""
import io
import json
import sys
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
report = {'url': URL, 'checks': {}, 'console': [], 'pageErrors': [], 'measure': {}}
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


SETUP_JS = """() => {
  const P = window.__mapPoc;
  const pet = P.newPet('wood', 5, {});
  P.state.pets = [pet]; P.state.active = pet.uid; P.state.gyms = {};
  P.state.pets.forEach(p => { p.hp = P.statsFor(p).hp; });
  P.saveState();
  return { uid: pet.uid, hp: pet.hp, max: P.statsFor(pet).hp };
}"""

STATE_JS = """() => {
  const P = window.__mapPoc, b = P.battle() || {};
  return { open: document.getElementById('battleModal').classList.contains('open'),
           phase: b.phase, win: b.win, forfeited: !!b.forfeited, mode: b.mode,
           banner: document.getElementById('battleBanner').textContent,
           bannerCls: document.getElementById('battleBanner').className,
           toast: document.getElementById('toast').textContent,
           toastCls: document.getElementById('toast').className,
           enemyHp: b.enemyHp, enemyModelHp: b.enemy ? b.enemy.hp : null, myHp: b.myHp, turn: b.turn,
           logN: (b.log || []).length,
           savedHp: P.state.pets[0].hp, savedExp: P.state.pets[0].exp,
           petHp: P.state.pets[0].hp, petMax: P.statsFor(P.state.pets[0]).hp,
           label: document.getElementById('btnNewEnemy').textContent.trim() };
}"""

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', headless=True,
                                 args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844},
                              geolocation={'latitude': 39.9042, 'longitude': 116.4074},
                              permissions=['geolocation'], locale='zh-CN')
    page = ctx.new_page()
    page.on('console', lambda m: report['console'].append('[%s] %s' % (m.type, m.text)))
    page.on('pageerror', lambda e: report['pageErrors'].append(str(e)))
    page.goto(URL, wait_until='load', timeout=60000)
    page.wait_for_function('() => window.__mapPoc && window.__mapPoc.map()', timeout=30000)
    page.wait_for_timeout(1500)
    setup = page.evaluate(SETUP_JS)

    # ---------- 1 胜利：自动退出 ----------
    page.evaluate("() => { const P = window.__mapPoc; P.openBattle(); }")
    page.wait_for_timeout(300)
    st_open = page.evaluate(STATE_JS)
    check('点对战进入战斗画面', st_open['open'] and st_open['phase'] == 'IDLE', st_open)
    page.evaluate("""() => {
      const P = window.__mapPoc, b = P.battle();
      b.enemyHp = 1; b.enemy.maxHp = b.enemyMaxHp;
      window.__rnd = Math.random; Math.random = () => 0.01;
    }""")
    page.click('#moveGrid button.move-btn:not([disabled])')
    page.wait_for_timeout(900)
    st_win = page.evaluate(STATE_JS)
    page.wait_for_timeout(2200)
    st_after = page.evaluate(STATE_JS)
    page.evaluate("() => { if (window.__rnd) { Math.random = window.__rnd; delete window.__rnd; } }")
    report['measure']['win'] = {'at900ms': st_win, 'at3100ms': st_after}
    check('胜利结算先给出结果（横幅带 EXP / toast 带 EXP / phase=ENDED）',
          st_win['phase'] == 'ENDED' and st_win['win'] is True
          and 'EXP' in (st_win['banner'] or '') and st_win['bannerCls'] == 'battle-banner show'
          and 'EXP' in (st_win['toast'] or ''), st_win)
    check('胜利后自动退出战斗画面（battleModal 自动关闭）',
          st_after['open'] is False, {'open': st_after['open'], 'phase': st_after['phase'],
                                      'banner': st_after['banner']})
    check('胜利后数据已落盘（经验/HP 写回存档，按钮文案=再战一场）',
          st_after['savedExp'] > 0 and st_after['savedHp'] == st_after['petHp']
          and st_after['label'] == '再战一场', st_after)

    # ---------- 2 失败：自动退出 ----------
    page.evaluate("""() => {
      const P = window.__mapPoc, p = P.state.pets[0];
      p.hp = P.statsFor(p).hp; P.saveState();
      P.openBattle();
      const b = P.battle();
      b.myHp = 1; b.enemyHp = 9999; b.enemy.maxHp = 9999;
      window.__rnd = Math.random; Math.random = () => 0.01;
    }""")
    page.wait_for_timeout(250)
    page.click('#moveGrid button.move-btn:not([disabled])')
    page.wait_for_timeout(1800)
    st_lose_wait = page.evaluate(STATE_JS)
    page.wait_for_timeout(1600)
    st_lose = page.evaluate(STATE_JS)
    page.evaluate("() => { if (window.__rnd) { Math.random = window.__rnd; delete window.__rnd; } }")
    report['measure']['lose'] = {'at1800ms': st_lose_wait, 'at3400ms': st_lose}
    check('失败结算：阶段 ENDED / win=false / 横幅与 toast 提示战败',
          st_lose['phase'] == 'ENDED' and st_lose['win'] is False
          and st_lose['bannerCls'] == 'battle-banner show' and ('败' in (st_lose['banner'] or '') or '战败' in (st_lose['banner'] or ''))
          and '失败' in (st_lose['toast'] or ''), st_lose)
    check('失败后自动退出战斗画面（battleModal 自动关闭）',
          st_lose['open'] is False, st_lose)
    check('失败后 HP 保留（不自动回满，hp=0 写回存档）',
          st_lose['savedHp'] == 0, {'savedHp': st_lose['savedHp'], 'hp': st_lose['petHp']})

    # ---------- 3 战斗中手动退出：立即关面板且停止后台结算 ----------
    page.evaluate("""() => {
      const P = window.__mapPoc, p = P.state.pets[0];
      p.hp = P.statsFor(p).hp; P.saveState();
      P.openBattle();
      window.__rnd = Math.random; Math.random = () => 0.01;
    }""")
    page.wait_for_timeout(250)
    # 点一个招式让战斗进入 ACTING（中间有 660ms 的定时器），立即点退出
    page.evaluate("""() => {
      const P = window.__mapPoc, b = P.battle();
      b.enemyHp = 9999; b.enemy.maxHp = 9999;
      document.querySelector('#moveGrid button.move-btn:not([disabled])').click();
    }""")
    page.wait_for_timeout(150)
    st_acting = page.evaluate(STATE_JS)
    page.click('#btnCloseBattle')
    page.wait_for_timeout(200)
    st_quit = page.evaluate(STATE_JS)
    page.wait_for_timeout(2200)
    st_quit_later = page.evaluate(STATE_JS)
    page.evaluate("() => { if (window.__rnd) { Math.random = window.__rnd; delete window.__rnd; } }")
    report['measure']['quit'] = {'acting': st_acting, 'justQuit': st_quit, 'later': st_quit_later}
    check('ACTING 中可点退出：立即关闭面板、phase=ENDED、forfeited、toast「已退出战斗」',
          st_acting['phase'] == 'ACTING' and st_quit['open'] is False
          and st_quit['phase'] == 'ENDED' and st_quit['forfeited'] is True
          and '退出战斗' in (st_quit['toast'] or ''), {'acting': st_acting['phase'], 'quit': st_quit})
    check('退出后无后台继续结算（2.2s 后日志/双方 HP/回合数不变）',
          st_quit_later['logN'] == st_quit['logN'] and st_quit_later['enemyHp'] == st_quit['enemyHp']
          and st_quit_later['myHp'] == st_quit['myHp'] and st_quit_later['turn'] == st_quit['turn']
          and st_quit_later['open'] is False,
          {'log': [st_quit['logN'], st_quit_later['logN']],
           'enemyHp': [st_quit['enemyHp'], st_quit_later['enemyHp']],
           'myHp': [st_quit['myHp'], st_quit_later['myHp']],
           'turn': [st_quit['turn'], st_quit_later['turn']]})

    # ---------- 4 ACTING 中退出后立刻开新战斗：旧定时器不污染新战斗 ----------
    page.evaluate("""() => {
      const P = window.__mapPoc, p = P.state.pets[0];
      p.hp = P.statsFor(p).hp; P.saveState();
      P.openBattle();
      window.__rnd = Math.random; Math.random = () => 0.01;
    }""")
    page.wait_for_timeout(250)
    page.evaluate("""() => {
      const P = window.__mapPoc, b = P.battle();
      b.enemyHp = 9999; b.enemy.maxHp = 9999;
      document.querySelector('#moveGrid button.move-btn:not([disabled])').click();
    }""")
    page.wait_for_timeout(120)
    page.evaluate("""() => {
      const P = window.__mapPoc;
      document.getElementById('btnCloseBattle').click();     // 退出旧战斗
      P.openBattle();                                        // 立刻开新战斗
      const b = P.battle(); b.enemyHp = 9999; b.enemy.maxHp = 9999;
    }""")
    exp4 = page.evaluate("() => { const b = window.__mapPoc.battle(); return { myHp: b.myHp, token: b.token }; }")
    page.wait_for_timeout(1600)
    st_new = page.evaluate(STATE_JS)
    page.evaluate("() => { if (window.__rnd) { Math.random = window.__rnd; delete window.__rnd; } }")
    report['measure']['newAfterQuit'] = st_new
    check('中途退出后立刻开新战斗：旧定时器失效（1.6s 后新战斗仍 IDLE、面板开、双方 HP 未变）',
          st_new['open'] is True and st_new['phase'] == 'IDLE'
          and st_new['enemyHp'] == 9999 and st_new['myHp'] == exp4['myHp']
          and st_new['logN'] == 1 and st_new['turn'] == 0,
          {'open': st_new['open'], 'phase': st_new['phase'], 'enemyHp': st_new['enemyHp'],
           'myHp': [st_new['myHp'], exp4['myHp']], 'logN': st_new['logN'], 'turn': st_new['turn']})
    page.evaluate("() => { window.__mapPoc.quitBattle(); }")

    # ---------- 5 错误面 ----------
    errs = [c for c in report['console'] if c.startswith('[error]')]
    check('console error 0', len(errs) == 0, errs[:5])
    check('pageError 0', len(report['pageErrors']) == 0, report['pageErrors'][:5])

    browser.close()

report['failures'] = failures
with io.open('art/_ref/battle-exit-report.json', 'w', encoding='utf-8') as f:
    f.write(json.dumps(report, ensure_ascii=False, indent=1))
print('\n%d 项：通过 %d / 失败 %d' % (len(report['checks']),
      len(report['checks']) - len(failures), len(failures)))
if failures:
    print('失败项：' + ' | '.join(failures))
sys.exit(1 if failures else 0)
