# 野生宠 10 秒定时刷新验收（art/VIS7-BRIEF-LEAD.md 任务 B，方案 A：只补齐不足）
# 用法：先 python -m http.server 8099 --bind 127.0.0.1，然后 python art/_ref/verify_vis7_spawn.py
# 输出：逐项 PASS/FAIL + 摘要；报告写 art/_ref/vis7-spawn-report.json
import json
import math
import sys
import time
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


def haversine(a, b):
    R = 6371000.0
    p1, p2 = math.radians(a['lat']), math.radians(b['lat'])
    dp = p2 - p1
    dl = math.radians(b['lng'] - a['lng'])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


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
    page.wait_for_timeout(3000)


def pet_snap(page):
    """当前野生宠：key 列表 + 位置 + 距我距离。"""
    return page.evaluate("""() => {
      const P = window.__mapPoc;
      const me = P.me();
      const out = [];
      for (const [k, info] of P.petMarkers) {
        out.push({ key: k, lat: info.latlng.lat, lng: info.latlng.lng,
                   dist: me ? P.haversine(me, info.latlng) : null });
      }
      return { me: me ? { lat: me.lat, lng: me.lng } : null, pets: out, zoom: P.map().getZoom() };
    }""")


def main():
    with sync_playwright() as pw:
        browser, ctx, page = new_page(pw)
        boot(page, clear=True)

        # ---------- 1. CONFIG 常量 ----------
        cfg = page.evaluate("""() => {
          const C = window.__mapPoc.CONFIG;
          return { ms: C.SPAWN_REFRESH_MS, min: C.SPAWN_COUNT_MIN, max: C.SPAWN_COUNT_MAX,
                   gap: C.PET_MIN_GAP_M, radius: C.SPAWN_RADIUS_M, lod: C.LOD_MAX_ZOOM };
        }""")
        check('W1 CONFIG.SPAWN_REFRESH_MS = 10000（单点可调）', cfg.get('ms') == 10000, cfg)
        check('W2 补齐参数未改（SPAWN_COUNT_MIN=6 / MAX=10 / PET_MIN_GAP_M=14 / SPAWN_RADIUS_M=200 / LOD_MAX_ZOOM=12）',
              cfg.get('min') == 6 and cfg.get('max') == 10 and cfg.get('gap') == 14 and
              cfg.get('radius') == 200 and cfg.get('lod') == 12, cfg)

        # ---------- 2. 定时器存在且间隔 10000 ----------
        st = page.evaluate('() => window.__mapPoc.spawnTimerState()')
        check('W3 定时刷新器已启动且间隔 = CONFIG.SPAWN_REFRESH_MS（10000）',
              st.get('running') is True and st.get('ms') == 10000, st)

        # ---------- 3. 真实等一个周期：定时器确实在跑 ----------
        t0 = page.evaluate('() => window.__mapPoc.spawnTimerState().ticks')
        time.sleep(11.0)
        t1 = page.evaluate('() => window.__mapPoc.spawnTimerState().ticks')
        check('W4 等 11s 后定时器至少触发 1 次（ticks 递增）', t1 > t0, {'ticks_before': t0, 'ticks_after': t1})

        # ---------- 4. 数量不足（<6）→ 补齐到 6~10 ----------
        n_before = len(pet_snap(page)['pets'])
        page.evaluate("""() => {
          const P = window.__mapPoc;
          const keys = [...P.petMarkers.keys()];
          for (const k of keys.slice(1)) {
            const info = P.petMarkers.get(k);
            if (info && info.marker && P.map()) P.map().removeLayer(info.marker);
            P.petMarkers.delete(k);
          }
        }""")
        page.evaluate('() => window.__mapPoc.spawnRefreshTick()')
        page.wait_for_timeout(200)
        s_after = pet_snap(page)
        n_after = len(s_after['pets'])
        gaps_ok = True
        for i in range(len(s_after['pets'])):
            for j in range(i + 1, len(s_after['pets'])):
                a, b = s_after['pets'][i], s_after['pets'][j]
                if haversine(a, b) < cfg['gap'] - 1e-6:
                    gaps_ok = False
        check('W5 数量 <6 时一次刷新补齐到 6~10 只', cfg['min'] <= n_after <= cfg['max'],
              {'before': n_before, 'after_delete': 1, 'after_tick': n_after})
        check('W6 补齐后全部落在 200m 内且间距 ≥ PET_MIN_GAP_M(14m)',
              all(p['dist'] is not None and p['dist'] <= cfg['radius'] for p in s_after['pets']) and gaps_ok,
              {'maxDist': round(max([p['dist'] or 0 for p in s_after['pets']] or [0]), 1), 'gapsOk': gaps_ok})

        # ---------- 5. 数量已足 → 不整批换血（原有 key 全部保留） ----------
        snap_a = pet_snap(page)
        keys_a = {p['key']: (round(p['lat'], 6), round(p['lng'], 6)) for p in snap_a['pets']}
        page.evaluate('() => window.__mapPoc.spawnRefreshTick()')
        page.wait_for_timeout(200)
        snap_b = pet_snap(page)
        keys_b = {p['key']: (round(p['lat'], 6), round(p['lng'], 6)) for p in snap_b['pets']}
        kept = all(k in keys_b and keys_b[k] == v for k, v in keys_a.items())
        no_new = set(keys_b) == set(keys_a)
        check('W7 数量已足时再刷新不整批换血：原有 marker key 与坐标全部保留、无新增',
              kept and no_new, {'count_a': len(keys_a), 'count_b': len(keys_b),
                                'kept': kept, 'same_set': no_new})

        # ---------- 6. 走出 200m 的野生宠被移除 ----------
        injected = page.evaluate("""() => {
          const P = window.__mapPoc;
          const me = P.me();
          const far = { lat: me.lat + 0.004, lng: me.lng };   // 约 445m，> 200m
          const pet = P.spawnWildPet({ latlng: far, key: 'w-far-test' });
          return { added: P.petMarkers.has('w-far-test'), dist: P.haversine(me, far) };
        }""")
        page.evaluate('() => window.__mapPoc.spawnRefreshTick()')
        page.wait_for_timeout(200)
        gone = page.evaluate("() => window.__mapPoc.petMarkers.has('w-far-test')")
        check('W8 走出 200m 的野生宠在一次刷新后被移除',
              injected['added'] is True and gone is False, injected)

        # ---------- 7. z<12 低缩放不刷 ----------
        low = page.evaluate("""() => {
          const P = window.__mapPoc;
          P.map().setView(P.me() ? [P.me().lat, P.me().lng] : [39.9042, 116.4074], 8, { animate: false });
          return { zoom: P.map().getZoom(), n: P.petMarkers.size };
        }""")
        page.evaluate('() => window.__mapPoc.spawnRefreshTick()')
        page.wait_for_timeout(200)
        low2 = page.evaluate('() => ({ zoom: window.__mapPoc.map().getZoom(), n: window.__mapPoc.petMarkers.size })')
        check('W9 低缩放 z<12 时刷新被跳过（宠物数量不变、不补不删）',
              low['zoom'] < cfg['lod'] and low2['n'] == low['n'], {'before': low, 'after': low2})

        # ---------- 8. 回到 z>=12 后刷新恢复 ----------
        page.evaluate("""() => {
          const P = window.__mapPoc;
          P.map().setView(P.me() ? [P.me().lat, P.me().lng] : [39.9042, 116.4074], 16, { animate: false });
        }""")
        page.wait_for_timeout(400)
        page.evaluate('() => window.__mapPoc.spawnRefreshTick()')
        page.wait_for_timeout(300)
        back = page.evaluate('() => ({ zoom: window.__mapPoc.map().getZoom(), n: window.__mapPoc.petMarkers.size })')
        check('W10 回到 z>=12 后刷新恢复，宠物补齐到 6~10',
              back['zoom'] >= cfg['lod'] and cfg['min'] <= back['n'] <= cfg['max'], back)

        # ---------- 9. 定时器可停、不泄漏 ----------
        page.evaluate("""() => {
          const P = window.__mapPoc;
          P.startSpawnTimer(); P.startSpawnTimer(); P.startSpawnTimer();   // 重复启动不应叠加
          P.stopSpawnTimer();
        }""")
        st2 = page.evaluate('() => window.__mapPoc.spawnTimerState()')
        ticks_after_stop = st2['ticks']
        time.sleep(11.0)
        st3 = page.evaluate('() => window.__mapPoc.spawnTimerState()')
        check('W11 stopSpawnTimer() 后定时器已停（running=false 且 11s 内 ticks 不再增长）',
              st2['running'] is False and st3['running'] is False and st3['ticks'] == ticks_after_stop,
              {'after_stop': st2, 'after_wait': st3})

        # ---------- 10. 重复启动不叠加 ----------
        page.evaluate("""() => {
          const P = window.__mapPoc;
          P.startSpawnTimer(); P.startSpawnTimer(); P.startSpawnTimer();
        }""")
        st4 = page.evaluate('() => window.__mapPoc.spawnTimerState()')
        check('W12 重复调用 startSpawnTimer() 不叠加（仍为单一定时器）',
              st4['running'] is True and st4.get('intervalCount') == 1, st4)

        # ---------- 11. pagehide 清理 ----------
        page.evaluate("() => window.dispatchEvent(new Event('pagehide'))")
        page.wait_for_timeout(150)
        st5 = page.evaluate('() => window.__mapPoc.spawnTimerState()')
        check('W13 pagehide 时自动清理定时器（running=false）', st5['running'] is False, st5)

        # ---------- 12. console / pageError ----------
        errs = [c for c in report['console'] if c.startswith('[error]')]
        check('W14 全程 console error = 0', len(errs) == 0, errs[:5])
        check('W15 全程 pageError = 0', len(report['pageErrors']) == 0, report['pageErrors'][:5])

        browser.close()

    total = len(report['checks'])
    passed = total - len(failures)
    print('')
    print('RESULT %d/%d PASS' % (passed, total))
    if failures:
        print('失败项：' + ' | '.join(failures))
    with open('art/_ref/vis7-spawn-report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
