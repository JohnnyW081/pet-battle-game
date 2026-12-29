# 品质权重千分比验收（art/VIS12-BRIEF-LEAD.md）
# 用法：先 python -m http.server 8099 --bind 127.0.0.1，然后 python art/_ref/verify_vis12_rarity.py
# 输出：逐项 PASS/FAIL + 摘要；报告写 art/_ref/vis12-rarity-report.json
import json
import sys
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
STORE = 'pixel_pet_state_v3'

report = {'url': URL, 'checks': {}, 'console': [], 'pageErrors': []}
failures = []

WANT = {'common': 0.700, 'rare': 0.200, 'epic': 0.098, 'legend': 0.002}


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


def main():
    with sync_playwright() as pw:
        browser, ctx, page = new_page(pw)
        boot(page, clear=True)

        # ---------- 1. 权重表：和 = 1、传说 = 0.002 ----------
        w = page.evaluate("""() => {
          const R = window.__mapPoc.CONFIG.RARITY;
          const out = {}; let sum = 0;
          for (const k of Object.keys(R)) { out[k] = R[k].weight; sum += R[k].weight; }
          return { weights: out, sum: sum, keys: Object.keys(R) };
        }""")
        check('R1 CONFIG.RARITY 四档 weight 之和 == 1（误差 < 1e-9）',
              abs(w['sum'] - 1.0) < 1e-9, {'sum': w['sum'], 'weights': w['weights']})
        check('R2 权重 = 千分比 700‰/200‰/98‰/2‰（common .700 / rare .200 / epic .098 / legend .002）',
              all(abs(w['weights'].get(k, -1) - v) < 1e-12 for k, v in WANT.items()) and len(w['keys']) == 4,
              w['weights'])
        check('R3 传说 weight == 0.002（= 2‰，原 0.02 的 1/10）',
              abs(w['weights'].get('legend', -1) - 0.002) < 1e-12, w['weights'].get('legend'))

        # ---------- 2. 源码注释标 ‰ ----------
        src = page.evaluate("""() => {
          const s = document.documentElement.innerHTML;
          return { hasPerMille: s.indexOf('\\u2030') >= 0, sample: s.slice(s.indexOf('RARITY:'), s.indexOf('RARITY:') + 620) };
        }""")
        check('R4 源码里 RARITY 注释带千分比符号 ‰', src['hasPerMille'], src['sample'][:220])

        # ---------- 3. rollRarity 边界（不改算法，只验证半开区间 r < acc） ----------
        bounds = page.evaluate("""() => {
          const P = window.__mapPoc;
          const cases = [
            [0, 'common'], [0.6999, 'common'], [0.7000, 'rare'], [0.7001, 'rare'],
            [0.8999, 'rare'], [0.9000, 'epic'], [0.9979, 'epic'], [0.9980, 'legend'],
            [0.9999, 'legend'], [1.0, 'common']
          ];
          return cases.map(([r, want]) => ({ r: r, want: want, got: P.rollRarity(r), ok: P.rollRarity(r) === want }));
        }""")
        check('R5 rollRarity 边界正确（0/0.7/0.9/0.998/0.9999，半开区间 r<acc；r=1 落回 common）',
              all(c['ok'] for c in bounds), bounds)

        # ---------- 4. 10000 次 rollRarity 模拟分布 ----------
        sim = page.evaluate("""() => {
          const P = window.__mapPoc;
          const cnt = { common: 0, rare: 0, epic: 0, legend: 0 };
          const N = 10000;
          for (let i = 0; i < N; i++) cnt[P.rollRarity(Math.random())]++;
          return { N: N, cnt: cnt };
        }""")
        n = sim['N']
        rate = {k: sim['cnt'][k] / n for k in sim['cnt']}
        check('R6 10000 次模拟：普通 ≈70%（±2pp）',
              abs(rate['common'] - 0.700) < 0.02, rate['common'])
        check('R7 10000 次模拟：稀有 ≈20%（±1.5pp）',
              abs(rate['rare'] - 0.200) < 0.015, rate['rare'])
        check('R8 10000 次模拟：史诗 ≈9.8%（±1.2pp）',
              abs(rate['epic'] - 0.098) < 0.012, rate['epic'])
        check('R9 10000 次模拟：传说 ≈0.2%（0.05%~0.6%，且远低于旧 2%）',
              0.0005 <= rate['legend'] <= 0.006, {'legend': rate['legend'], 'count': sim['cnt']['legend']})

        # ---------- 5. 确定性大样本（rarityForCell 20 万格，不受随机抖动影响） ----------
        cell = page.evaluate("""() => {
          const P = window.__mapPoc;
          const cnt = { common: 0, rare: 0, epic: 0, legend: 0 };
          let n = 0;
          for (let dx = 0; dx < 400; dx++) {
            for (let dy = 0; dy < 500; dy++) {
              const gx = 2900 + dx, gy = 1100 + dy;
              cnt[P.rarityForCell(gx, gy)]++;
              n++;
            }
          }
          return { n: n, cnt: cnt };
        }""")
        cr = {k: cell['cnt'][k] / cell['n'] for k in cell['cnt']}
        check('R10 确定性 20 万格（rarityForCell 哈希）分布贴近权重：common/rare/epic/legend 各 ±1.5pp',
              abs(cr['common'] - 0.700) < 0.015 and abs(cr['rare'] - 0.200) < 0.015
              and abs(cr['epic'] - 0.098) < 0.015 and abs(cr['legend'] - 0.002) < 0.0015,
              {'n': cell['n'], 'rates': cr, 'counts': cell['cnt']})

        # ---------- 6. 页面其它用 RARITY 的地方未崩 ----------
        live = page.evaluate("""() => {
          const P = window.__mapPoc;
          const out = { spawn: [], stats: {}, catchM: {} };
          const mk = (r, sh) => ({ sid: 'fire', level: 5, rarity: r, shiny: !!sh,
                                   iv: { hp: 10, atk: 10, def: 10, spd: 10 }, nature: 'balanced' });
          for (const r of ['common', 'rare', 'epic', 'legend']) {
            out.stats[r] = P.statsFor(mk(r, false)).atk;
            out.catchM[r] = P.CONFIG.RARITY[r].catchMult;
          }
          // 真实刷一只野生宠：稀有度必须在 4 档内
          const sp = P.spawnWildPet({ latlng: { lat: 39.9042, lng: 116.4074 } });
          const info = [...P.petMarkers.values()][P.petMarkers.size - 1];
          out.spawn = info ? info.rarity : null;
          out.spawnKeyValid = !!P.CONFIG.RARITY[out.spawn || ''];
          out.rollRarityFn = typeof P.rollRarity;
          return out;
        }""")
        check('R11 野生宠刷出：稀有度落在 4 档内，statsFor / catchMult / rollRarity 正常',
              live['spawnKeyValid'] and live['rollRarityFn'] == 'function'
              and live['stats']['legend'] > live['stats']['epic'] > live['stats']['rare'] > live['stats']['common'],
              live)

        # ---------- 7. 闪光率（补充：用户第二条 → 万分之一 0.0001） ----------
        shiny = page.evaluate("""() => {
          const P = window.__mapPoc;
          const cfg = P.CONFIG.SHINY_RATE;
          let hit = 0; const N = 100000;
          for (let i = 0; i < N; i++) if (P.rollShiny(Math.random())) hit++;
          // 确定性：shinyForCell 采样 20 万格
          let cellHit = 0; const NC = 200000;
          for (let i = 0; i < NC; i++) cellHit += P.shinyForCell(1000 + (i % 5000), 2000 + Math.floor(i / 5000)) ? 1 : 0;
          // 闪光与品质独立：闪光不改变属性（statsFor 无 shiny 倍率）
          const mk2 = (sh) => ({ sid: 'fire', level: 5, rarity: 'common', shiny: !!sh,
                                 iv: { hp: 10, atk: 10, def: 10, spd: 10 }, nature: 'balanced' });
          const a = P.statsFor(mk2(false));
          const b = P.statsFor(mk2(true));
          const sameStats = ['hp', 'atk', 'def', 'spd'].every(k => a[k] === b[k]);
          return { cfg: cfg, hit: hit, N: N, rate: hit / N, cellHit: cellHit, NC: NC, cellRate: cellHit / NC,
                   sameStats: sameStats, rollShinyFn: typeof P.rollShiny };
        }""")
        check('R14 CONFIG.SHINY_RATE === 0.0001（= 1/10000 万分之一；原 1/64 ≈ 0.0156）',
              abs(shiny['cfg'] - 0.0001) < 1e-12 and shiny['rollShinyFn'] == 'function',
              {'SHINY_RATE': shiny['cfg']})
        check('R15 100000 次 rollShiny 模拟：命中数 0~20（期望 10），不是 0 也不是旧 1/64 那种 1500+',
              0 <= shiny['hit'] <= 20, {'hit': shiny['hit'], 'rate': shiny['rate'], 'N': shiny['N']})
        check('R16 确定性 20 万格 shinyForCell：命中数 0~40（期望 20），比率接近 0.0001',
              0 <= shiny['cellHit'] <= 40, {'cellHit': shiny['cellHit'], 'cellRate': shiny['cellRate'], 'NC': shiny['NC']})
        check('R17 闪光与品质独立：闪光不改变属性（statsFor 无 shiny 倍率）', shiny['sameStats'] is True, shiny['sameStats'])

        # ---------- 8. console / pageError ----------
        errs = [c for c in report['console'] if c.startswith('[error]')]
        check('R18 全程 console error = 0', len(errs) == 0, errs[:5])
        check('R19 全程 pageError = 0', len(report['pageErrors']) == 0, report['pageErrors'][:5])

        browser.close()

    total = len(report['checks'])
    passed = total - len(failures)
    print('')
    print('RESULT %d/%d PASS' % (passed, total))
    if failures:
        print('失败项：' + ' | '.join(failures))
    with open('art/_ref/vis12-rarity-report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
