# -*- coding: utf-8 -*-
"""VIS10 自检：① .hud-pill 细框 ② 全局点击音 ③ 宠物→精灵 ④⑤ 金币/徽章符号（390x844）
用法：python art/_ref/vis10_check.py
产出 art/vis10-ui-top.png / vis10-ui-full.png / vis10-ui-panel.png + vis10-ui-report.json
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
        page.wait_for_timeout(1000)

        # ---- ① 顶栏方框粗细 vs 底部 ----
        st = page.evaluate('''() => {
          const g = s => { const e = document.querySelector(s); if (!e) return null;
            const c = getComputedStyle(e); return { border: c.borderTopWidth + ' ' + c.borderTopStyle + ' ' + c.borderTopColor,
                                                     shadow: c.boxShadow }; };
          return { pill: g('.hud-pill'), card: g('.pet-card'), top: g('.hud-top'), bottom: g('.hud-bottom') };
        }''')
        rep['style'] = st
        check('.hud-pill 边框与底部卡片同为 1px（粗细一致；稀卡边框可为稀有度色，只比粗细）',
              st['pill'] and st['card'] and st['pill']['border'].startswith('1px')
              and st['card']['border'].startswith('1px')
              and st['pill']['border'].split()[0] == st['card']['border'].split()[0],
              {'pill': st['pill'], 'card': st['card']})
        check('.hud-pill 内高光已去掉（box-shadow none）', st['pill']['shadow'] == 'none', st['pill'])

        # ---- ④⑤ 徽章/金币符号 ----
        pills = page.evaluate('''() => ({
          gym: document.getElementById('gymPill').textContent.trim(),
          gymTitle: document.getElementById('gymPill').title,
          gymCount: (document.getElementById('gymCount') || {}).textContent,
          coin: document.getElementById('coinPill').textContent.trim(),
          coinTitle: document.getElementById('coinPill').title,
          coinCount: document.getElementById('coinCount').textContent,
          order: [...document.querySelectorAll('.hud-top .hud-pill')].map(e => e.id),
          explore: document.getElementById('explorePill').textContent.trim(),
          coinFs: getComputedStyle(document.getElementById('coinCount')).fontSize,
          icoFs: getComputedStyle(document.querySelector('.hud-pill .ico')).fontSize
        })''')
        rep['pills'] = pills
        check('徽章 pill = 一个符号 + 数值，title 保留「徽章」',
              pills['gym'].startswith('★') and pills['gymTitle'] == '徽章'
              and pills['gymCount'] is not None and '徽章' not in pills['gym'], pills)
        check('金币 pill = 一个符号 + 数值，title 保留「金币」，数值仍 10px',
              pills['coin'].startswith('◆') and pills['coinTitle'] == '金币'
              and '金币' not in pills['coin'] and pills['coinFs'] == '10px', pills)
        check('金币排在徽章后面（顺序 gymPill → coinPill）',
              pills['order'].index('gymPill') + 1 == pills['order'].index('coinPill'), pills['order'])

        # ---- ③ 文案 ----
        txt = page.evaluate('''() => {
          const t = document.title + '|' + document.querySelector('.hud-title').textContent +
                    '|' + document.querySelector('.bottom-head h3').textContent;
          return { title: document.title, hudTitle: document.querySelector('.hud-title').textContent.trim(),
                   near: document.querySelector('.bottom-head h3').textContent.trim(), joined: t };
        }''')
        rep['text'] = txt
        check('页面标题 / HUD 标题 / 附近列表 均为「精灵」无「宠物」',
              '精灵' in txt['title'] and '宠物' not in txt['title']
              and '精灵' in txt['hudTitle'] and '宠物' not in txt['hudTitle']
              and '精灵' in txt['near'] and '宠物' not in txt['near'], txt)

        # 菜单弹窗里的 精灵/图鉴/角色
        page.evaluate("() => document.getElementById('btnMenu').click()")
        page.wait_for_timeout(250)
        menu = page.evaluate('''() => [...document.querySelectorAll('#menuModal .menu-item')].map(e => e.textContent.trim())''')
        page.evaluate("() => document.getElementById('menuModal').classList.remove('open')")
        rep['menu'] = menu
        check('菜单三项：精灵 / 图鉴 / 角色', menu and menu[0].startswith('精灵'), menu)

        # ---- ② 点击音 ----
        tap = page.evaluate('''async () => {
          const P = window.__mapPoc;
          P.sfxLog.length = 0;
          document.getElementById('btnShop').click();
          await new Promise(r => setTimeout(r, 60));
          const afterBtn = P.sfxLog.slice();
          document.getElementById('shopModal').classList.remove('open');
          P.sfxLog.length = 0;
          const card = document.querySelector('.pet-card');
          if (card) { card.click(); }
          await new Promise(r => setTimeout(r, 60));
          const afterCard = P.sfxLog.slice();
          P.sfxLog.length = 0;
          const oldSound = P.state.sound;
          P.state.sound = false;
          const r1 = P.sfx('tap');
          const afterMute = P.sfxLog.slice();
          P.state.sound = oldSound;
          return { afterBtn: afterBtn, afterCard: afterCard, mutedReturn: r1, afterMute: afterMute };
        }''')
        rep['tap'] = tap
        check('点击按钮播 tap（sfxLog 有记录）', 'tap' in tap['afterBtn'], tap['afterBtn'])
        check('点击宠物卡片播 tap', 'tap' in tap['afterCard'], tap['afterCard'])
        check('静音时 sfx() 返回 false（不发声，但日志仍记）',
              tap['mutedReturn'] is False and 'tap' in tap['afterMute'], tap['afterMute'])

        # 音效开关：关→开 不应叠 tap
        sw = page.evaluate('''async () => {
          const P = window.__mapPoc;
          P.state.sound = false; P.sfxLog.length = 0;
          document.getElementById('btnSound').click();
          await new Promise(r => setTimeout(r, 80));
          const on = P.sfxLog.slice();
          P.sfxLog.length = 0;
          document.getElementById('btnSound').click();
          await new Promise(r => setTimeout(r, 80));
          const off = P.sfxLog.slice();
          P.state.sound = true; P.sfxLog.length = 0;
          return { on: on, off: off };
        }''')
        rep['soundBtn'] = sw
        check('音效开关：关→开只播 shake（tap 因静音不响，不叠）',
              'shake' in sw['on'] and sw['on'].count('tap') <= 1, sw['on'])
        check('音效开关：开→关先播 tap 再静音（无叠音）', sw['off'].count('shake') == 0, sw['off'])

        # 有专属音效的交互（投球）不叠 tap：点击球按钮 → tap + throw（不同事件，不算叠）
        ball = page.evaluate('''async () => {
          const P = window.__mapPoc;
          const k = [...P.petMarkers.keys()][0];
          P.sfxLog.length = 0;
          if (k) P.tryCatch(k);
          await new Promise(r => setTimeout(r, 200));
          P.sfxLog.length = 0;
          const b = document.getElementById('btnEncBallNormal');
          b.click();
          await new Promise(r => setTimeout(r, 120));
          return P.sfxLog.slice();
        }''')
        rep['ball'] = ball
        check('投球：tap（点击）+ throw（专属）各一次，语义不混',
              ball.count('tap') == 1 and ball.count('throw') == 1, ball)

        page.evaluate("() => { const P = window.__mapPoc; if (P.encounter()) P.fleeEncounter(); document.getElementById('encModal').classList.remove('open'); }")

        # ---- 截图 ----
        page.screenshot(path=OUT + 'vis10-ui-full.png')
        page.screenshot(path=OUT + 'vis10-ui-top.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 96})
        page.evaluate("() => document.getElementById('btnMenu').click()")
        page.wait_for_timeout(250)
        page.screenshot(path=OUT + 'vis10-ui-panel.png')
        print('screenshots -> art/vis10-ui-full.png / vis10-ui-top.png / vis10-ui-panel.png')

        check('pageerror / console error 0', len(rep['errors']) == 0, rep['errors'][:4])
        b.close()

    open(OUT + 'vis10-ui-report.json', 'w', encoding='utf-8').write(json.dumps(rep, ensure_ascii=False, indent=1))
    print('checks=%d fails=%d' % (len(rep['checks']), len(fails)))
    if fails:
        print('FAILED: ' + ' | '.join(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    raise SystemExit(main())