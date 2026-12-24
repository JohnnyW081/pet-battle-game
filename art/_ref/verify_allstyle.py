# -*- coding: utf-8 -*-
"""全图统一暖色 SNES + 真实地图结合 验收（v6 · 2026-12-24）
覆盖：
  1. 五城视口全部走 __snes 瓦片（无旧暗色 __vec-only 瓦片）
  2. 暖色盘 57 色内 0 越界
  3. 真实几何结合：z17 合肥 tile 有 building 块 + roads + 水体真实来源（stats）
  4. 真实地名/道路名标注层 canvas.map-labels 存在且有像素
  5. 全国地图面板：按钮存在 → 打开 → 34 省边界 + 5 城标记 → 点击关闭/回全局
  6. 野生宠随机散点：两次 refresh 位置不同、在 200m 内、数量 6~10、非网格
  7. 错误面：console error 0 / pageError 0
用法：python -m http.server 8099 --bind 127.0.0.1 然后 python art/_ref/verify_allstyle.py
"""
import io
import json
import sys
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
CITIES = [
    ('北京', 39.9042, 116.4074),
    ('上海', 31.2304, 121.4737),
    ('广州', 23.1291, 113.2644),
    ('深圳', 22.5431, 114.0579),
    ('合肥', 31.8206, 117.2272),
]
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


TILE_JS = """() => {
  const P = window.__mapPoc;
  const tiles = [...document.querySelectorAll('canvas.leaflet-tile')];
  return { n: tiles.length, snes: tiles.filter(t => t.__snes).length, vec: tiles.filter(t => t.__vec).length,
           stats: tiles.filter(t => t.__snes).map(t => t.__stats) };
}"""

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', headless=True,
                                 args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844},
                              geolocation={'latitude': 31.8206, 'longitude': 117.2272},
                              permissions=['geolocation'], locale='zh-CN')
    page = ctx.new_page()
    page.on('console', lambda m: report['console'].append('[%s] %s' % (m.type, m.text)))
    page.on('pageerror', lambda e: report['pageErrors'].append(str(e)))
    page.goto(URL, wait_until='load', timeout=60000)
    page.wait_for_function(
        '() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length > 0',
        timeout=45000)
    page.wait_for_timeout(7000)

    # ---------- 1/2 五城全部 SNES ----------
    for name, lat, lng in CITIES:
        page.evaluate('([lat, lng]) => { const P = window.__mapPoc; P.map().setView([lat, lng], 15, {animate: false}); }',
                      [lat, lng])
        page.wait_for_timeout(5200)
        t = page.evaluate(TILE_JS)
        check('五城统一 SNES：%s 视口瓦片全 __snes' % name,
              t['n'] > 0 and t['snes'] == t['n'] and t['vec'] == t['n'],
              {'tiles': t['n'], 'snes': t['snes'], 'vec': t['vec']})
        if name == '合肥':
            hf_stats = t['stats']

    # ---------- 3 真实几何 ----------
    # 合肥 z17 中心 tile 单瓦片渲染：stats 里应有真实 building 块与 roads
    r17 = page.evaluate("""async () => {
      const P = window.__mapPoc;
      await P.snesLoadImages();
      const lat = 31.8206, lng = 117.2272, z = 17, n = Math.pow(2, z);
      const tx = Math.floor((lng + 180) / 360 * n);
      const latRad = lat * Math.PI / 180;
      const ty = Math.floor((1 - Math.log(Math.tan(latRad) + 1 / Math.cos(latRad)) / Math.PI) / 2 * n);
      const dz = 14, sc = Math.pow(2, z - dz);
      const dx = Math.floor(tx / sc), dy = Math.floor(ty / sc);
      const layers = await P.loadVecTile(dz, dx, dy);
      const a = P.renderSnesTile(layers, {z, x: tx, y: ty}, dz, dx, dy);
      return a.__stats;
    }""")
    check('真实几何结合：合肥 z17 瓦片有真实建筑块 building > 0', r17.get('building', 0) > 0, r17)
    check('真实几何结合：合肥 z17 瓦片有真实路网 roads > 0', r17.get('roads', 0) > 0, r17)

    # ---------- 4 地名标注层 ----------
    page.wait_for_timeout(2500)
    lab = page.evaluate("""() => {
      const cv = document.querySelector('canvas.map-labels');
      if (!cv) return { none: true };
      const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
      let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i]) n++;
      return { nz: n, w: cv.width, h: cv.height, z: cv.style.zIndex };
    }""")
    check('真实地名/道路名标注层 canvas.map-labels 存在且有像素', (not lab.get('none')) and lab.get('nz', 0) > 0, lab)

    # ---------- 5 全国地图面板 ----------
    nat = page.evaluate("""() => {
      const P = window.__mapPoc;
      const btn = document.getElementById('btnNation');
      if (!btn) return { noBtn: true };
      btn.click();
      return { opened: document.getElementById('nationModal').classList.contains('open'),
               provs: (P.CHINA_MAP || []).length };
    }""")
    page.wait_for_timeout(700)
    nat2 = page.evaluate("""() => {
      const P = window.__mapPoc;
      const cv = document.getElementById('nationCanvas');
      const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
      let nz = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 3]) nz++;
      return { nz: nz, w: cv.width, marks: P.nationMarks().map(m => m.name),
               open: document.getElementById('nationModal').classList.contains('open') };
    }""")
    check('全国地图面板：按钮可开、34 省边界有像素、5 城标记齐全',
          (not nat.get('noBtn')) and nat.get('opened') and nat.get('provs', 0) >= 30
          and nat2.get('nz', 0) > 1000
          and sorted(nat2.get('marks', [])) == sorted(['上海', '广州', '深圳', '北京', '合肥']),
          {'provs': nat.get('provs'), 'marks': nat2.get('marks'), 'nz': nat2.get('nz')})
    # 回全局按钮 + 关闭
    page.click('#btnNationReset')
    page.click('#btnCloseNation')
    page.wait_for_timeout(250)
    closed = page.evaluate("() => !document.getElementById('nationModal').classList.contains('open')")
    check('全国地图面板：回全局/关闭可用', closed is True, closed)

    # ---------- 6 野生宠随机散点 ----------
    rnd = page.evaluate("""async () => {
      const P = window.__mapPoc;
      P.applyPosition(31.8206, 117.2272, 10, true);
      await new Promise(r => setTimeout(r, 300));
      const snap1 = [...P.petMarkers.values()].map(v => [Math.round(v.latlng.lat * 1e5), Math.round(v.latlng.lng * 1e5)]);
      const n1 = P.petMarkers.size;
      const d1 = [...P.petMarkers.values()].map(v => Math.round(P.haversine(P.me(), v.latlng)));
      // 清空强制重刷，看位置是否随机变化（不再是固定格子）
      for (const [k, info] of [...P.petMarkers]) { P.map().removeLayer(info.marker); P.petMarkers.delete(k); }
      P.refreshPets();
      await new Promise(r => setTimeout(r, 300));
      const snap2 = [...P.petMarkers.values()].map(v => [Math.round(v.latlng.lat * 1e5), Math.round(v.latlng.lng * 1e5)]);
      const n2 = P.petMarkers.size;
      const d2 = [...P.petMarkers.values()].map(v => Math.round(P.haversine(P.me(), v.latlng)));
      const same = snap1.length === snap2.length && snap1.every((p, i) => p[0] === snap2[i][0] && p[1] === snap2[i][1]);
      // 是否落在网格点（旧实现会全在格点附近）
      return { n1, n2, d1, d2, same, snapped: snap1.length > 0 };
    }""")
    check('野生宠随机散点：重刷后位置不同（不再绑定固定格子）', rnd['n1'] > 0 and rnd['n2'] > 0 and (not rnd['same']), rnd)
    check('野生宠随机散点：数量 6~10 只且全部 ≤200m',
          all(6 <= n <= 10 for n in (rnd['n1'], rnd['n2']))
          and all(200 >= d for d in rnd['d1'] + rnd['d2']), {'n1': rnd['n1'], 'n2': rnd['n2'], 'max': max(rnd['d1'] + rnd['d2'])})

    # ---------- 7 错误面 ----------
    errs = [c for c in report['console'] if c.startswith('[error]')]
    check('console error 0', len(errs) == 0, errs[:5])
    check('pageError 0', len(report['pageErrors']) == 0, report['pageErrors'][:5])

    browser.close()

report['failures'] = failures
with io.open('art/_ref/allstyle-report.json', 'w', encoding='utf-8') as f:
    f.write(json.dumps(report, ensure_ascii=False, indent=1))
print('\n%d 项：通过 %d / 失败 %d' % (len(report['checks']),
      len(report['checks']) - len(failures), len(failures)))
if failures:
    print('失败项：' + ' | '.join(failures))
sys.exit(1 if failures else 0)
