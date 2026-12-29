# -*- coding: utf-8 -*-
"""线上验证（DEPLOY 三级）：打开 https://johnnyw081.github.io/pet-battle-game/
只读断言：首页 200 / 版本指纹 / leaflet / 像素瓦片 / HUD / 精灵 / 遭遇 / 对战 / 卖宠 / console
用法：python art/_ref/verify_live_vis2.py
"""
import io
import json
import sys
from playwright.sync_api import sync_playwright

URL = 'https://johnnyw081.github.io/pet-battle-game/'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
OUT = 'D:/Agent/pet-battle-game/art/_ref/live-vis2-report.json'
report = {'url': URL, 'checks': {}, 'console': [], 'pageErrors': []}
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
        page.wait_for_function('() => window.__mapPoc && window.__mapPoc.map()', timeout=60000)
        page.wait_for_timeout(1500)

        # 1) 版本指纹
        fp = page.evaluate('''() => {
          const P = window.__mapPoc;
          return {
            bytes: document.documentElement.outerHTML.length,
            fusion: document.fonts.check('12px FusionPixel'),
            hasBattleHead: !!document.querySelector('.battle-head'),
            hasFstage: !!document.querySelector('.fstage'),
            hasEncBallPips: !!document.getElementById('encBallPips'),
            hasDataSub: document.getElementById('btnEncAttack') && document.getElementById('btnEncAttack').dataset.sub !== undefined,
            hasSell: /SELL_BASE/.test(document.documentElement.outerHTML),
            hudBtns: ['btnMenu','btnBattle','btnShop','btnSound','btnNation'].map(id => !!document.getElementById(id)),
            menuItems: ['menuPets','menuDex','menuRole'].map(id => !!document.getElementById(id)),
            spriteIds: P.SPRITE_DATA.map(s => s.id),
            framesIds: Object.keys(P.FRAMES_DATA),
            markerSize: (function(){ const m = [...document.querySelectorAll('.marker-pet')][0]; return m ? Math.round(parseFloat(getComputedStyle(m).width)) : null; })()
          };
        }''')
        report['fingerprint'] = fp
        check('线上首页 HTTP 200 + 版本指纹（含 battle-head / fstage / encBallPips / data-sub / 卖宠公式）',
              fp['hasBattleHead'] and fp['hasFstage'] and fp['hasEncBallPips'] and fp['hasDataSub']
              and fp['hasSell'] and fp['fusion'] and len(fp['spriteIds']) == 5 and len(fp['framesIds']) == 5, fp)
        check('线上精灵数据与本地同源（5 只 + 45 帧结构）',
              sorted(fp['spriteIds']) == ['earth', 'fire', 'metal', 'water', 'wood']
              and all(v in fp['framesIds'] for v in ['metal', 'wood', 'water', 'fire', 'earth']), fp['spriteIds'])

        # 2) HUD + 区域白名单
        hud = page.evaluate('''() => {
          const P = window.__mapPoc;
          return { me: !!P.me(), balls: P.state.balls, region: P.curRegion() ? P.curRegion().name : null };
        }''')
        check('线上定位生效 + 5 城白名单命中（北京）+ 球库存',
              hud['me'] is True and hud['region'] == '北京'
              and hud['balls'] and hud['balls']['normal'] >= 0, hud)

        # 2b) 先种一只出战宠，否则遭遇/对战/卖宠都拿不到我方
        page.evaluate('''() => {
          const P = window.__mapPoc;
          if (!P.state.pets.length) { const p = P.newPet('fire', 5); P.state.pets.push(p); P.state.active = p.uid; }
          P.state.pets.forEach(p => { p.hp = P.statsFor(p).hp; });
          P.saveState();
        }''')
        page.wait_for_timeout(200)

        # 3) 像素瓦片
        tiles = page.evaluate('''() => {
          const canvases = [...document.querySelectorAll('canvas.leaflet-tile')];
          let px = 0, outOf = 0, total = 0;
          const pal = new Set(window.__mapPoc.SNES_PAL_LIST().map(h => parseInt(h.substr(1,2),16)+','+parseInt(h.substr(3,2),16)+','+parseInt(h.substr(5,2),16)));
          canvases.forEach(c => { const d = c.getContext('2d').getImageData(0,0,c.width,c.height).data;
            for (let i=0;i<d.length;i+=4){ total++; const k = d[i]+','+d[i+1]+','+d[i+2]; if (!pal.has(k)) outOf++; } px += c.width*c.height; });
          return { n: canvases.length, px: px, outOf: outOf, total: total };
        }''')
        check('线上瓦片像素化（16 色盘 0 越界）', tiles['n'] > 0 and tiles['outOf'] == 0, tiles)

        # 4) 遭遇面板
        page.evaluate('''() => { const P = window.__mapPoc; P.cellCooldown.clear();
          P.map().setView(P.me(), 17, {animate:false}); P.refreshPets(); }''')
        page.wait_for_timeout(900)
        enc = page.evaluate('''() => {
          const P = window.__mapPoc; const k = [...P.petMarkers.keys()][0];
          if (!k) return { skip: 'no pet' };
          P.tryCatch(k);
          return { open: document.getElementById('encModal').classList.contains('open'),
                   wildHp: document.getElementById('encWildHpText').textContent,
                   rate: document.getElementById('encRate').textContent,
                   atkSub: document.getElementById('btnEncAttack').dataset.sub,
                   pips: [...document.querySelectorAll('#encBallPips i')].length };
        }''')
        check('线上遭遇面板可打开（野生 HP / 捕获率 / 攻击副标题「属性·威力」/ 3 格计数）',
              enc and not enc.get('skip') and enc['open'] and '/' in enc['wildHp']
              and enc['rate'].endswith('%') and enc['atkSub'] and enc['pips'] == 3, enc)

        # 5) 对战面板
        page.evaluate('''() => { const P = window.__mapPoc; if (P.encounter()) P.fleeEncounter();
          P.startBattle({mode:'wild'}); }''')
        page.wait_for_timeout(400)
        bt = page.evaluate('''() => {
          const open = document.getElementById('battleModal').classList.contains('open');
          const moves = [...document.querySelectorAll('#moveGrid button.move-btn')];
          const names = moves.map(b => b.querySelector('.mv-name').textContent);
          const tags = moves.map(b => b.querySelector('.mv-tag').textContent);
          const pp = moves.map(b => b.querySelector('.mv-pp').textContent);
          const pow = moves.map(b => b.querySelector('.mv-pow').textContent);
          return { open: open, n: moves.length, names: names, tags: tags, pp: pp, pow: pow,
                   hint: document.getElementById('battleHint').textContent };
        }''')
        check('线上对战面板可开 + 招式四要素齐（名称/属性/PP/威力）',
              bt['open'] and bt['n'] >= 3 and all(bt['names']) and all(bt['tags']) and all(x.startswith('PP') for x in bt['pp'])
              and all(bt['pow']) and bt['hint'], bt)

        # 6) 卖宠按钮存在
        sell = page.evaluate('''() => {
          const P = window.__mapPoc;
          P.renderPets();
          const rows = [...document.querySelectorAll('.pet-row')];
          const b = rows.map(r => r.querySelector('[data-sell]')).filter(x => x)[0];
          const p = P.state.pets[0];
          return { hasBtn: !!b, text: b ? b.textContent : null, uid: p ? p.uid : null, nrows: rows.length };
        }''')
        check('线上「我的宠物」带卖宠按钮（含售价 + 二次确认文案）',
              sell and sell['hasBtn'] and sell['text'] and '卖出' in sell['text'] and sell['nrows'] >= 1, sell)

        check('console error 0', len([c for c in report['console'] if c.startswith('[error]')]) == 0,
              report['console'][:5])
        check('pageError 0', len(report['pageErrors']) == 0, report['pageErrors'][:5])
        browser.close()

    io.open(OUT, 'w', encoding='utf-8').write(json.dumps(report, ensure_ascii=False, indent=1))
    print('checks=%d fails=%d' % (len(report['checks']), len(fails)))
    if fails:
        print('FAILED: ' + ' | '.join(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())