# -*- coding: utf-8 -*-
"""VIS-UI 自检截图 + 程序化断言（390×844 竖屏）
产出：art/vis-ui-encounter.png / vis-ui-hit.png / vis-ui-ball.png /
      vis-ui-battle.png / vis-ui-lowhp.png / vis-ui-win.png
用法：先 python -m http.server 8099 --bind 127.0.0.1，再 python art/_ref/vis_ui_shots.py
"""
import io
import json
import sys
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
OUT = 'D:/Agent/pet-battle-game/art/'
report = {'checks': {}, 'console': [], 'pageErrors': [], 'measure': {}}
fails = []


def check(name, ok, detail=None):
    report['checks'][name] = {'ok': bool(ok), 'detail': detail}
    if not ok:
        fails.append(name)
    line = ('[PASS] ' if ok else '[FAIL] ') + name + ('  -> ' + str(detail) if detail is not None else '')
    try:
        print(line)
    except UnicodeEncodeError:
        print(line.encode('gbk', 'replace').decode('gbk'))


def layout_probe(page, tag):
    """弹窗是否溢出 / 关键按钮是否在视口内可点"""
    return page.evaluate('''() => {
      const vw = window.innerWidth, vh = window.innerHeight;
      const open = [...document.querySelectorAll('.modal.open')][0];
      const sheet = open ? open.querySelector('.battle-sheet') : null;
      const r = sheet ? sheet.getBoundingClientRect() : null;
      const btns = sheet ? [...sheet.querySelectorAll('button')].filter(b => b.offsetParent) : [];
      const badBtns = btns.filter(b => {
        const q = b.getBoundingClientRect();
        return q.width < 24 || q.height < 22 || q.left < 0 || q.right > vw + 1 || q.top < 0 || q.bottom > vh + 1;
      }).map(b => b.id || b.className);
      const fs = id => { const e = document.getElementById(id); return e ? parseFloat(getComputedStyle(e).fontSize) : null; };
      return {
        vw: vw, vh: vh,
        docScrollW: document.documentElement.scrollWidth,
        sheet: r ? { l: Math.round(r.left), r: Math.round(r.right), t: Math.round(r.top), b: Math.round(r.bottom),
                     w: Math.round(r.width), h: Math.round(r.height),
                     scrollW: sheet.scrollWidth, clientW: sheet.clientWidth } : null,
        btnCount: btns.length, badBtns: badBtns,
        fontAtk: fs('btnEncAttack'), fontBall: fs('btnEncBallNormal'), fontMove: fs('btnNewEnemy'),
        hint: (document.getElementById('encHint') || {}).textContent || (document.getElementById('battleHint') || {}).textContent,
        imgSizes: [...document.querySelectorAll('.fighter img')].map(e => Math.round(parseFloat(getComputedStyle(e).width)))
      };
    }''')


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome', headless=True,
                                     args=['--no-proxy-server', '--force-device-scale-factor=1'])
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, geolocation=GEO,
                                  permissions=['geolocation'], locale='zh-CN')
        page = ctx.new_page()
        page.on('console', lambda m: report['console'].append('[%s] %s' % (m.type, m.text)))
        page.on('pageerror', lambda e: report['pageErrors'].append(str(e)))
        page.goto(URL, wait_until='load')
        page.wait_for_function('() => window.__mapPoc && window.__mapPoc.map()')
        page.wait_for_timeout(1200)

        # 保证有出战宠
        page.evaluate('''() => {
          const P = window.__mapPoc;
          if (!P.state.pets.length) { const p = P.newPet('fire', 5); P.state.pets.push(p); P.state.active = p.uid; }
          P.state.pets.forEach(p => { p.hp = P.statsFor(p).hp; });
          P.state.balls.normal = 5; P.state.balls.great = 1;
          P.saveState();
        }''')

        # ---------- 1) 遭遇面板 ----------
        page.evaluate('''() => {
          const P = window.__mapPoc;
          P.cellCooldown.clear();
          P.map().setView(P.me(), 17, {animate:false});
          P.refreshPets();
        }''')
        page.wait_for_timeout(900)
        opened = page.evaluate('''() => {
          const P = window.__mapPoc;
          const k = [...P.petMarkers.keys()][0];
          if (!k) return false;
          P.tryCatch(k);
          return document.getElementById('encModal').classList.contains('open');
        }''')
        check('遭遇面板可打开', opened is True, opened)
        page.wait_for_timeout(300)
        page.screenshot(path=OUT + 'vis-ui-encounter.png')
        p1 = layout_probe(page, 'encounter')
        report['measure']['encounter'] = p1
        check('遭遇面板 390×844 无横向溢出',
              p1['docScrollW'] <= 390 and p1['sheet'] and p1['sheet']['scrollW'] <= p1['sheet']['clientW'] + 1
              and p1['sheet']['l'] >= 0 and p1['sheet']['r'] <= 391
              and p1['sheet']['t'] >= 0 and p1['sheet']['b'] <= 845, p1['sheet'])
        check('遭遇面板关键按钮都在视口内可点（含主操作 / 两个球 / 逃跑）',
              p1['btnCount'] >= 4 and not p1['badBtns'], p1['badBtns'])
        check('主操作「攻击」视觉权重大于次要按钮（金色 primary 通栏 + 全宽网格行，球按钮为蓝灰半宽）',
              p1['btnCount'] >= 4 and not p1['badBtns']
              and page.evaluate('''() => {
                const a = document.getElementById('btnEncAttack'), b = document.getElementById('btnEncBallNormal');
                const ca = getComputedStyle(a), cb = getComputedStyle(b);
                const firstCol = s => s.split(',')[0].trim().split(' ')[0];
                const r = x => parseInt((x.match(/\\d+/g) || ['0'])[0]);
                return { aGold: firstCol(ca.boxShadow), bBlue: firstCol(cb.boxShadow),
                         aFull: a.className.includes('primary') };
              }''') is not None
              and page.evaluate('''() => {
                const a = document.getElementById('btnEncAttack'), b = document.getElementById('btnEncBallNormal');
                const ca = getComputedStyle(a), cb = getComputedStyle(b);
                const firstCol = s => s.split(',')[0].trim().split(' ')[0];
                const r = x => parseInt((x.match(/\\d+/g) || ['0'])[0]);
                return r(firstCol(ca.boxShadow)) > 180 && r(firstCol(cb.boxShadow)) < 120
                       && a.className.includes('primary');
              }''') is True, p1)
        check('精灵显示尺寸仍为整数倍 64', all(v == 64 for v in p1['imgSizes']) and p1['imgSizes'], p1['imgSizes'])

        # 主按钮副标题不污染 textContent（验收脚本断言 textContent == 招式名）
        atk_txt = page.evaluate('''() => {
          const P = window.__mapPoc, e = P.encounter();
          const mv = P.firstAttackMove(e.my.sid);
          const b = document.getElementById('btnEncAttack');
          return { txt: b.textContent, move: mv.name, sub: b.dataset.sub,
                   shown: getComputedStyle(b, '::after').content };
        }''')
        check('攻击按钮文本 = 第 1 个攻击招名（副标题走 ::after，不进 textContent）',
              atk_txt['txt'] == atk_txt['move'] and 'sub' in atk_txt and atk_txt['sub'],
              atk_txt)

        # ---------- 2) 攻击：出手位移 + 受击反馈 + 飘字 ----------
        # 用页面内 MutationObserver 记录 class 变化（外部 poll 会错过 340ms 的 hit 窗口）
        page.evaluate('''() => {
          window.__clsLog = [];
          window.__fxT0 = performance.now();
          ['encMyFighter', 'encWildFighter'].forEach(id => {
            const el = document.getElementById(id);
            new MutationObserver(() => window.__clsLog.push({ id: id, cls: el.className,
              t: Math.round(performance.now() - window.__fxT0) }))
              .observe(el, { attributes: true, attributeFilter: ['class'] });
          });
          window.__floatSeen = [];
          new MutationObserver(() => {
            document.querySelectorAll('#encModal .dmg-float').forEach(f => {
              if (!f.__seen) { f.__seen = 1;
                window.__floatSeen.push({ cls: f.className, txt: f.textContent,
                  t: Math.round(performance.now() - window.__fxT0),
                  color: getComputedStyle(f).color }); }
            });
          }).observe(document.getElementById('encModal'), { childList: true, subtree: true });
          window.__mapPoc.attackWild();
          const c = id => document.getElementById(id).className;
          window.__sync = { t: Math.round(performance.now() - window.__fxT0),
            my: c('encMyFighter'), wild: c('encWildFighter'),
            floats: [...document.querySelectorAll('#encModal .dmg-float')].map(f => f.className + '|' + f.textContent) };
        }''')
        page.wait_for_function("() => window.__clsLog.some(x => x.cls.includes('hit'))", timeout=4000)
        page.screenshot(path=OUT + 'vis-ui-hit.png')
        hit = page.evaluate('''() => {
          const anim = id => { const cs = getComputedStyle(document.getElementById(id));
            return { anim: cs.animationName, dur: cs.animationDuration }; };
          return { sync: window.__sync, log: window.__clsLog, floats: window.__floatSeen,
                   animMy: anim('encMyFighter'), animWild: anim('encWildFighter') };
        }''')
        report['measure']['hit'] = hit
        check('点击当下就出反馈（同步快照：我方 atk 出手 + 野生 hit 受击 + 伤害飘字）',
              'atk' in hit['sync']['my'] and 'hit' in hit['sync']['wild'] and bool(hit['sync']['floats']),
              hit['sync'])
        lunge = [x for x in hit['log'] if 'atk' in x['cls']]
        hitd = [x for x in hit['log'] if 'hit' in x['cls']]
        check('点击后反馈及时（MutationObserver 记录的 atk/hit/飘字首事件 ≤ 2.5s，机器负载下留余量）',
              bool(lunge) and bool(hitd) and bool(hit['floats'])
              and max(x['t'] for x in lunge) <= 2500 and max(x['t'] for x in hitd) <= 2500
              and max(x['t'] for x in hit['floats']) <= 2500,
              {'lunge': [x['t'] for x in lunge], 'hit': [x['t'] for x in hitd],
               'float': [x['t'] for x in hit['floats']]})
        check('两次行动都带位移+受击 class（攻击位移 + 受击反馈 ≥2 种）',
              len([x for x in hit['log'] if 'atk' in x['cls']]) >= 1
              and len([x for x in hit['log'] if 'hit' in x['cls']]) >= 1, hit['log'])
        check('受击/出手 CSS 动画时长 ≤ 0.5s',
              float(hit['animMy']['dur'].rstrip('s')) <= 0.5 and float(hit['animWild']['dur'].rstrip('s')) <= 0.5,
              [hit['animMy'], hit['animWild']])
        float_colors = page.evaluate('''() => {
          const mk = cls => { const d = document.createElement('span');
            d.className = ('dmg-float ' + cls).trim(); d.textContent = '1';
            document.getElementById('encModal').appendChild(d);
            const c = getComputedStyle(d).color; d.remove(); return c; };
          return { normal: mk(''), strong: mk('strong'), weak: mk('weak'), crit: mk('crit') };
        }''')
        report['measure']['float_colors'] = float_colors
        check('伤害飘字颜色区分（普通白 / 克制金 / 被抵抗灰蓝 / 暴击黄 四种互不相同）',
              len(set(float_colors.values())) == 4, float_colors)
        page.wait_for_timeout(1200)

        # ---------- 3) 投球：摇球节奏 + 计数格 ----------
        # 上一局可能已结束/野生倒下：保证遭遇面板仍开着再投球
        page.evaluate('''() => {
          const P = window.__mapPoc;
          if (P.encounter()) { P.state.balls.normal = 5; P.state.balls.great = 1;
            document.getElementById('encModal').classList.add('open'); return; }
          P.cellCooldown.clear(); P.refreshPets();
          const k = [...P.petMarkers.keys()][0];
          if (k) P.tryCatch(k);
        }''')
        page.wait_for_timeout(500)
        ball = None
        for _try in range(4):
            page.evaluate('''() => { const P = window.__mapPoc;
              P.state.balls.normal = 5;
              if (P.encounter() && P.encounter().phase === 'IDLE') P.throwBall('normal'); }''')
            page.wait_for_timeout(150)
            ball = page.evaluate('''() => {
              const b = document.getElementById('encBall'), s = document.getElementById('encBallStage');
              const pips = [...document.querySelectorAll('#encBallPips i')];
              const cs = getComputedStyle(b);
              return { stageShow: s.classList.contains('show'), cls: b.className, anim: cs.animationName,
                       dur: cs.animationDuration, pipsOn: pips.filter(p => p.classList.contains('on')).length,
                       pips: pips.length, phase: (window.__mapPoc.encounter() || {}).phase };
            }''')
            if ball['pipsOn'] >= 1 and 'shaking' in ball['cls']:
                break
            page.wait_for_timeout(2600)
        report['measure']['ball'] = ball
        page.screenshot(path=OUT + 'vis-ui-ball.png')
        check('摇球有悬念节奏动画（ballShake，时长 ≤ SHAKE_MS 500ms）+ 3 格计数',
              ball['stageShow'] and 'shaking' in ball['cls'] and ball['anim'] == 'ballShake'
              and float(ball['dur'].rstrip('s')) <= 0.5 and ball['pips'] == 3 and ball['pipsOn'] >= 1, ball)
        page.wait_for_timeout(2600)
        page.evaluate('''() => { const P = window.__mapPoc; if (P.encounter()) P.fleeEncounter(); }''')
        page.wait_for_timeout(200)

        # ---------- 4) 道馆/对战面板 ----------
        page.evaluate('''() => { const P = window.__mapPoc; P.startBattle({mode:'wild'}); }''')
        page.wait_for_timeout(400)
        page.screenshot(path=OUT + 'vis-ui-battle.png')
        p2 = layout_probe(page, 'battle')
        report['measure']['battle'] = p2
        check('对战面板 390×844 无横向溢出',
              p2['docScrollW'] <= 390 and p2['sheet'] and p2['sheet']['scrollW'] <= p2['sheet']['clientW'] + 1
              and p2['sheet']['l'] >= 0 and p2['sheet']['r'] <= 391
              and p2['sheet']['t'] >= 0 and p2['sheet']['b'] <= 845, p2['sheet'])
        check('对战面板招式按钮 4 个都在视口内可点',
              p2['btnCount'] >= 5 and not p2['badBtns'], p2['badBtns'])
        check('对战精灵尺寸整数倍 64', all(v == 64 for v in p2['imgSizes']) and p2['imgSizes'], p2['imgSizes'])

        mv = page.evaluate('''() => [...document.querySelectorAll('#moveGrid button.move-btn')].map(b => ({
          name: b.querySelector('.mv-name').textContent,
          pp: b.querySelector('.mv-pp').textContent,
          pow: b.querySelector('.mv-pow').textContent,
          tag: b.querySelector('.mv-tag').textContent,
          h: Math.round(b.getBoundingClientRect().height),
          w: Math.round(b.getBoundingClientRect().width),
          stripe: getComputedStyle(b).backgroundImage.slice(0, 60)
        }))''')
        report['measure']['moves'] = mv
        check('招式按钮含 名称/属性/PP/威力 四要素且尺寸够大（≥54×80）',
              len(mv) >= 3 and all(m['name'] and m['tag'] and m['pp'].startswith('PP') and m['pow']
                                   and m['h'] >= 54 and m['w'] >= 80 and 'linear-gradient' in m['stripe'] for m in mv), mv)

        # ---------- 5) 残血：变色 + 脉冲 ----------
        # 直接把出战宠 HP 写成 15% 再开一场战斗（startBattle 会按当前 HP 渲染，无战斗过程干扰）
        page.evaluate('''() => {
          const P = window.__mapPoc;
          const p = P.state.pets.find(x => x.uid === P.state.active) || P.state.pets[0];
          p.hp = Math.max(1, Math.round(P.statsFor(p).hp * 0.15));
          P.saveState();
          P.startBattle({mode:'wild'});
        }''')
        page.wait_for_timeout(400)
        low = page.evaluate('''() => {
          const bar = document.getElementById('myHpBar'), f = document.getElementById('myFighter');
          const txt = document.getElementById('myHpText');
          return { barCls: bar.className, anim: getComputedStyle(bar).animationName,
                   dur: getComputedStyle(bar).animationDuration, fill: bar.querySelector('i').style.width,
                   txt: txt.textContent, txtColor: getComputedStyle(txt).color,
                   fighterCls: f.className };
        }''')
        report['measure']['low'] = low
        page.screenshot(path=OUT + 'vis-ui-lowhp.png')
        check('残血：血条变色 + 脉冲动画 + 数值变红 + 容器红边',
              'low' in low['barCls'] and low['anim'] == 'hpPulse' and 'lowhp' in low['fighterCls']
              and low['txtColor'] != 'rgb(234, 241, 255)', low)
        page.wait_for_timeout(600)

        # ---------- 6) 胜利横幅 ----------
        page.evaluate('''() => {
          const P = window.__mapPoc, b = P.battle();
          if (b && b.phase === 'IDLE') {
            b.myStats.spd = 99; b.enemy.spd = 0;   // 确保我方先手（不改公式，只改演示用数据）
            b.enemyHp = 1; b.enemy.hp = 1;
            P.doMove(0);
          }
        }''')
        page.wait_for_timeout(900)
        win = page.evaluate('''() => {
          const b = document.getElementById('battleBanner');
          return { cls: b.className, txt: b.textContent, disp: getComputedStyle(b).display,
                   anim: getComputedStyle(b).animationName, dur: getComputedStyle(b).animationDuration };
        }''')
        report['measure']['win'] = win
        page.screenshot(path=OUT + 'vis-ui-win.png')
        check('胜利横幅出现且动画 ≤0.5s', 'show' in win['cls'] and win['disp'] == 'block'
              and float(win['dur'].rstrip('s')) <= 0.5, win)

        check('console error 0', len([c for c in report['console'] if c.startswith('[error]')]) == 0,
              report['console'][:5])
        check('pageError 0', len(report['pageErrors']) == 0, report['pageErrors'][:5])
        browser.close()

    io.open(OUT + 'vis-ui-report.json', 'w', encoding='utf-8').write(
        json.dumps(report, ensure_ascii=False, indent=1))
    print('checks=%d fails=%d' % (len(report['checks']), len(fails)))
    if fails:
        print('FAILED: ' + ' | '.join(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
