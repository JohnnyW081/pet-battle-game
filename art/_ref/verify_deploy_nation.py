"""线上部署验证（DEPLOY-NATION）：对 GitHub Pages 线上站跑关键路径。
用法：python art/_ref/verify_deploy_nation.py
输出：逐项 PASS/FAIL + 摘要；结果写 art/_ref/deploy-nation-report.json
"""
import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = 'https://johnnyw081.github.io/pet-battle-game/'
OUT = Path(__file__).with_name('deploy-nation-report.json')
CHROME_ARGS = ['--no-proxy-server', '--disable-features=Translate']

results = []


def check(name, ok, detail=None):
    results.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS  ' if ok else 'FAIL  ') + name + ((' | ' + str(detail)) if detail is not None else ''), flush=True)


def wait_tiles(page, timeout=8000):
    """等瓦片 canvas 出现并稳定（不做像素级判定，像素判定另做）。"""
    try:
        page.wait_for_function(
            '() => document.querySelectorAll("canvas.leaflet-tile").length > 0', timeout=timeout)
    except Exception:
        pass
    page.wait_for_timeout(1200)


def tile_pixels(page):
    """统计可见瓦片 canvas 的非透明像素数量（抽样）。"""
    return page.evaluate("""() => {
      const cs = Array.from(document.querySelectorAll('canvas.leaflet-tile'));
      let total = 0, painted = 0, err = null;
      for (const c of cs) {
        if (!c.width || !c.height) continue;
        try {
          const ctx = c.getContext('2d');
          const d = ctx.getImageData(0, 0, c.width, c.height).data;
          total += d.length / 4;
          for (let i = 3; i < d.length; i += 4 * 97) if (d[i] > 0) painted++;
        } catch (e) { err = String(e); }
      }
      return { canvases: cs.length, sampled: total, painted, err };
    }""")


def set_zoom(page, lat, lng, z):
    page.evaluate("""([lat, lng, z]) => {
      const m = window.__mapPoc.map();
      m.setView([lat, lng], z, { animate: false });
    }""", [lat, lng, z])
    wait_tiles(page)


def main():
    console_errors = []
    page_errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome', headless=True, args=CHROME_ARGS)
        ctx = browser.new_context(viewport={'width': 390, 'height': 844},
                                  is_mobile=True, has_touch=True,
                                  device_scale_factor=2,
                                  geolocation={'latitude': 39.9042, 'longitude': 116.4074},
                                  permissions=['geolocation'], locale='zh-CN')
        page = ctx.new_page()
        page.on('console', lambda m: console_errors.append(m.text) if m.type == 'error' else None)
        page.on('pageerror', lambda e: page_errors.append(str(e)))

        page.goto(URL, wait_until='load', timeout=60000)
        page.wait_for_function('() => !!window.__mapPoc', timeout=30000)
        wait_tiles(page)
        page.wait_for_timeout(2500)  # 等定位 + 首次刷新宠物/POI

        # 1-2 打开与 HUD
        check('C01 打开线上无 pageError', len(page_errors) == 0, page_errors[:3])
        check('C02 打开线上无 console error', len(console_errors) == 0, console_errors[:3])
        hud = page.inner_text('#explorePill').strip() if page.query_selector('#explorePill') else ''
        region_txt = page.evaluate(
            "() => (window.__mapPoc.curRegion() || {}).name || document.body.innerText.includes('北京')")
        check('C03 HUD 显示北京', '北京' in region_txt or '北京' in page.inner_text('body')[:4000],
              region_txt)

        # 3 缩放范围
        lim = page.evaluate("() => { const m = window.__mapPoc.map(); return [m.getMinZoom(), m.getMaxZoom()]; }")
        check('C04 min/max zoom = [3,18]', lim == [3, 18], lim)

        # 4-8 全国低缩放 z5
        set_zoom(page, 35, 105, 5)
        st = page.evaluate("""() => {
          const P = window.__mapPoc, m = P.map();
          const vis = sel => Array.from(document.querySelectorAll(sel)).filter(e => {
            const r = e.getBoundingClientRect();
            return r.width > 0 && r.height > 0 && getComputedStyle(e).display !== 'none';
          }).length;
          return {
            isLow: P.LOD.isLow(),
            zoom: m.getZoom(),
            bodyLow: document.body.classList.contains('low-zoom'),
            contLow: m.getContainer().classList.contains('low-zoom'),
            petsVisible: vis('.marker-pet'),
            poiVisible: vis('.marker-poi'),
            pillVisible: vis('#explorePill'),
            pillDisplay: getComputedStyle(document.getElementById('explorePill')).display,
            baseOn: m.hasLayer ? undefined : undefined
          };
        }""")
        check('C05 z5 LOD.isLow() = true', st['isLow'] is True, st['zoom'])
        check('C06 z5 body/容器有 low-zoom', st['bodyLow'] and st['contLow'],
              [st['bodyLow'], st['contLow']])
        check('C07 z5 宠物 marker 不可见', st['petsVisible'] == 0, st['petsVisible'])
        check('C08 z5 POI marker 不可见', st['poiVisible'] == 0, st['poiVisible'])
        check('C09 z5 #explorePill 不可见', st['pillVisible'] == 0 and st['pillDisplay'] == 'none',
              [st['pillVisible'], st['pillDisplay']])
        tp = tile_pixels(page)
        check('C10 z5 瓦片 canvas 有绘制内容', tp['canvases'] > 0 and tp['painted'] > 0 and not tp['err'],
              tp)

        # 11 z6 5 城标签
        set_zoom(page, 35, 105, 6)
        lz = page.evaluate("""() => {
          const P = window.__mapPoc, m = P.map();
          const labels = P.LOD.labels();
          const onMap = m.hasLayer(labels);
          const visible = Array.from(document.querySelectorAll('.lowzoom-region-label')).filter(e => {
            const r = e.getBoundingClientRect();
            return r.width > 0 || r.height > 0;
          }).length;
          const texts = Array.from(document.querySelectorAll('.lowzoom-region-label span')).map(e => e.textContent);
          return { onMap, visible, texts, low: P.LOD.isLow(), zoom: m.getZoom() };
        }""")
        check('C11 z6 5 城标签可见', lz['onMap'] and len(lz['texts']) >= 5 and lz['low'],
              {'onMap': lz['onMap'], 'texts': lz['texts']})

        # 12 z12+ 恢复
        set_zoom(page, 35, 105, 12)
        back = page.evaluate("""() => {
          const P = window.__mapPoc, m = P.map();
          return { low: P.LOD.isLow(), bodyLow: document.body.classList.contains('low-zoom'),
                   zoom: m.getZoom() };
        }""")
        check('C12 z12 低缩放关闭', back['low'] is False and back['bodyLow'] is False, back)

        # 13 回北京 z17
        set_zoom(page, 39.9042, 116.4074, 17)
        page.evaluate("() => { window.__mapPoc.refreshPets(); window.__mapPoc.refreshPoi(); }")
        page.wait_for_timeout(2500)
        bj = page.evaluate("""() => {
          const vis = sel => Array.from(document.querySelectorAll(sel)).filter(e => {
            const r = e.getBoundingClientRect();
            return r.width > 0 && r.height > 0 && getComputedStyle(e).display !== 'none';
          }).length;
          const P = window.__mapPoc;
          return { pets: vis('.marker-pet'), poi: vis('.marker-poi'),
                   pill: vis('#explorePill'), low: P.LOD.isLow(),
                   petLayer: P.petMarkers.size, poiLayer: P.poiMarkers.length };
        }""")
        check('C13 z17 北京：宠物 >=5 / POI 有 marker / explorePill 恢复',
              bj['pets'] >= 5 and bj['poi'] > 0 and bj['pill'] == 1 and bj['low'] is False, bj)

        # 14 遭遇面板可开
        enc = page.evaluate("""() => {
          const P = window.__mapPoc;
          const pets = Array.from(P.petMarkers.values()).map(i => i.marker).filter(Boolean);
          if (!pets.length) return { ok: false, why: 'no pet marker' };
          const el = pets[0].getElement();
          const ev = el.querySelector('canvas,img') || el;
          ev.dispatchEvent(new MouseEvent('click', { bubbles: true }));
          return { ok: true };
        }""")
        page.wait_for_timeout(800)
        enc_state = page.evaluate("""() => {
          const P = window.__mapPoc, e = P.encounter && P.encounter();
          const panel = document.querySelector('#encounterModal, #encounterPanel, .encounter-modal');
          return { has: !!e, open: panel ? panel.classList.contains('open') : null };
        }""")
        check('C14 遭遇面板可开（可选项）', enc.get('ok') and (enc_state['has'] or enc_state['open']),
              enc_state)

        # 15-17 战斗：胜利后自动退场
        page.evaluate("""() => {
          const P = window.__mapPoc;
          if (!P.state.pets.length) {
            const sp = (P.SPECIES_DB && P.SPECIES_DB.species) ? P.SPECIES_DB.species[0] : null;
            const sid = sp ? sp.speciesId : 'metal';
            const p = P.newPet(sid, 12, {});
            P.state.pets.push(p);
          }
          P.state.active = P.state.pets[0].uid;
          if (P.state.pets[0].hp === 0) P.state.pets[0].hp = undefined;
          P.saveState();
        }""")
        page.evaluate("() => { const P = window.__mapPoc; P.openBattle(); }")
        page.wait_for_timeout(500)
        bt = page.evaluate("""() => {
          const b = window.__mapPoc.battle();
          const md = document.getElementById('battleModal');
          return { open: md.classList.contains('open'), phase: b && b.phase,
                   btns: document.querySelectorAll('button.move-btn:not(.empty)').length };
        }""")
        check('C15 openBattle → 面板打开 + phase=IDLE', bt['open'] and bt['phase'] == 'IDLE' and bt['btns'] > 0, bt)

        page.evaluate("""() => {
          const b = window.__mapPoc.battle();
          b.enemyHp = 1; b.enemy.hp = 1;
          Math.random = () => 0.01;
          const btn = document.querySelector('button.move-btn:not(.empty)');
          btn.click();
        }""")
        page.wait_for_timeout(1200)
        win = page.evaluate("""() => {
          const b = window.__mapPoc.battle();
          const bn = document.getElementById('battleBanner');
          const md = document.getElementById('battleModal');
          return { phase: b.phase, win: b.win, banner: bn ? bn.textContent : '',
                   bannerShown: bn ? bn.classList.contains('show') : false,
                   open: md.classList.contains('open') };
        }""")
        check('C16 胜利：phase=ENDED + 横幅含胜利/EXP',
              win['phase'] == 'ENDED' and win['win'] is True and win['bannerShown']
              and ('胜利' in win['banner'] or 'EXP' in win['banner']), win)

        page.wait_for_timeout(1600)
        closed = page.evaluate("() => document.getElementById('battleModal').classList.contains('open')")
        check('C17 约1.6s 后战斗面板自动关闭', closed is False, closed)

        # 18-20 手动退出：立即关面板、phase=ENDED、forfeited、2s 后状态不变
        page.evaluate("() => { window.__mapPoc.openBattle(); }")
        page.wait_for_timeout(400)
        page.evaluate("""() => {
          const P = window.__mapPoc, b = P.battle();
          b.enemyHp = 9999; b.enemy.hp = 9999; b.enemy.maxHp = 9999;
          Math.random = () => 0.01;
          document.querySelector('button.move-btn:not(.empty)').click();
        }""")
        page.wait_for_timeout(150)
        page.evaluate("() => document.getElementById('btnCloseBattle').click()")
        page.wait_for_timeout(120)
        quit1 = page.evaluate("""() => {
          const b = window.__mapPoc.battle();
          return { open: document.getElementById('battleModal').classList.contains('open'),
                   phase: b.phase, forfeited: b.forfeited === true, win: b.win };
        }""")
        check('C18 手动退出：面板立即关闭 + phase=ENDED + forfeited=true',
              quit1['open'] is False and quit1['phase'] == 'ENDED'
              and quit1['forfeited'] is True and quit1['win'] is False, quit1)

        # 退出瞬间已发出的那一招允许落地；基线取“退出后”的状态，再等 2s 看是否还在变
        mid = page.evaluate("""() => {
          const b = window.__mapPoc.battle();
          return { logLen: (b.log || []).length, myHp: b.myHp, enemyHp: b.enemyHp, phase: b.phase };
        }""")
        page.wait_for_timeout(2000)
        after = page.evaluate("""() => {
          const b = window.__mapPoc.battle();
          return { open: document.getElementById('battleModal').classList.contains('open'),
                   logLen: (b.log || []).length, myHp: b.myHp, enemyHp: b.enemyHp, phase: b.phase };
        }""")
        same = (after['open'] is False and after['logLen'] == mid['logLen']
                and after['myHp'] == mid['myHp'] and after['enemyHp'] == mid['enemyHp']
                and after['phase'] == 'ENDED')
        check('C19 退出后 2s 无后台回合继续（日志/HP/回合不变）', same,
              {'quit_baseline': mid, 'after_2s': after})

        check('C20 全程 console error 仍为 0', len(console_errors) == 0, console_errors[:3])
        check('C21 全程 pageError 仍为 0', len(page_errors) == 0, page_errors[:3])

        ctx.close()
        browser.close()

    passed = sum(1 for r in results if r['ok'])
    total = len(results)
    OUT.write_text(json.dumps({'url': URL, 'passed': passed, 'total': total, 'results': results},
                              ensure_ascii=False, indent=2), encoding='utf-8')
    print('SUMMARY %d/%d' % (passed, total), flush=True)
    if passed != total:
        print('FAILED: ' + ', '.join(r['name'] for r in results if not r['ok']), flush=True)
    return 0 if passed == total else 1


if __name__ == '__main__':
    sys.exit(main())
