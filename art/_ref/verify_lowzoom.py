# -*- coding: utf-8 -*-
"""全国缩放 + 低缩放 LOD 验收（2026-12-25）
覆盖：
  1. 缩放范围 ZOOM_MIN 3 ~ ZOOM_MAX 18
  2. z3 / z6 / z8 / z11 瓦片走 LOD（lod=1，无建筑/街区/props），暖色盘 0 越界
  3. 低缩放覆盖层：迷雾 0 像素、explorePill 隐藏、200m 脉冲圈隐藏、宠物/POI 隐藏
  4. 5 城高亮：z<6 只画圈点、z>=6 带 5 城名字
  5. 低缩放渲染耗时：drawOverlay 单次 < 30ms；单瓦片渲染中位 < 400ms
  6. z12 回到原路径：low-zoom 移除、迷雾有像素、宠物/POI 恢复、瓦片 lod=0 有 block
  7. z3 → z12 回升后宠物/POI 自动恢复
  8. 合肥 z17 非 LOD 单瓦片仍有 building > 0（z12+ 不回归）
  9. console error 0 / pageError 0
用法：python -m http.server 8099 --bind 127.0.0.1 然后 python art/_ref/verify_lowzoom.py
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


SNAP_JS = """(z) => {
  const P = window.__mapPoc, map = P.map(), cont = map.getContainer();
  const tiles = [...document.querySelectorAll('canvas.leaflet-tile')];
  const loaded = tiles.filter(t => t.classList.contains('leaflet-tile-loaded')).length;
  const pal = new Set(P.SNES_PAL_LIST().map(h => (parseInt(h.substr(1,2),16))+','+(parseInt(h.substr(3,2),16))+','+(parseInt(h.substr(5,2),16))));
  let bad = 0, total = 0;
  for (const cv of tiles.slice(0, 4)) {
    const d = cv.getContext('2d', {willReadFrequently: true}).getImageData(0, 0, cv.width, cv.height).data;
    for (let i = 0; i < d.length; i += 4) { total++; if (!pal.has(d[i]+','+d[i+1]+','+d[i+2])) bad++; }
  }
  const stats = tiles.filter(t => t.__snes && t.__stats).map(t => t.__stats);
  const ov = document.querySelector('canvas.fx-overlay');
  let fogPx = 0;
  if (ov) { const d = ov.getContext('2d').getImageData(0, 0, ov.width, ov.height).data; for (let i = 3; i < d.length; i += 4) if (d[i]) fogPx++; }
  const pets = [...document.querySelectorAll('.marker-pet')];
  const ring = document.querySelector('.pulse-ring');
  const exp = document.getElementById('explorePill');
  return {
    zoom: map.getZoom(), tiles: tiles.length, loaded, snes: tiles.filter(t => t.__snes).length,
    lodAll: stats.length ? stats.every(s => s.lod === 1) : null,
    blockSum: stats.reduce((a, s) => a + (s.block || 0), 0),
    buildingSum: stats.reduce((a, s) => a + (s.building || 0), 0),
    propsSum: stats.reduce((a, s) => a + (s.props || 0), 0),
    roadsSum: stats.reduce((a, s) => a + (s.roads || 0), 0),
    waterSum: stats.reduce((a, s) => a + (s.water || 0), 0),
    greenSum: stats.reduce((a, s) => a + (s.green || 0), 0),
    statsN: stats.length, bad, total, fogPx,
    lowClass: cont.classList.contains('low-zoom'),
    base: map.hasLayer(P.LOD.base()), labelsLayer: map.hasLayer(P.LOD.labels()),
    domLabels: [...document.querySelectorAll('.lowzoom-region-label')].map(e => e.textContent),
    ringDisp: ring ? getComputedStyle(ring).display : null,
    explore: exp ? getComputedStyle(exp).display : null,
    petsDom: pets.length, visPets: pets.filter(e => e.offsetParent !== null).length,
    poiMarkers: P.poiMarkers.length, poiDom: document.querySelectorAll('.marker-poi').length,
    degraded: P.VEC.stats.degraded, fails: P.VEC.stats.fails
  };
}"""

OVL_JS = """async () => {
  const P = window.__mapPoc, ts = [];
  for (let i = 0; i < 7; i++) { const t0 = performance.now(); P.drawOverlay(); ts.push(Math.round((performance.now() - t0) * 100) / 100); }
  ts.sort((a, b) => a - b);
  return { times: ts, median: ts[3] };
}"""


def goto_zoom(page, lat, lng, z):
    return page.evaluate("""async ([lat, lng, z]) => {
      const P = window.__mapPoc, map = P.map();
      const t0 = performance.now();
      map.setView([lat, lng], z, {animate: false});
      const wantLow = z < P.LOD.LIMIT;
      const tEnd = performance.now() + 15000;
      while (performance.now() < tEnd) {
        const tiles = [...document.querySelectorAll('canvas.leaflet-tile')];
        const loaded = tiles.filter(t => t.classList.contains('leaflet-tile-loaded')).length;
        if (tiles.length > 0 && loaded === tiles.length && P.LOD.isLow() === wantLow) {
          await new Promise(r => setTimeout(r, 250));
          return { ms: Math.round(performance.now() - t0), tiles: tiles.length, loaded };
        }
        await new Promise(r => setTimeout(r, 50));
      }
      return { ms: -1, timeout: true };
    }""", [lat, lng, z])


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
    page.wait_for_function(
        '() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length > 0',
        timeout=45000)
    page.wait_for_timeout(3500)

    # ---------- 1 缩放范围 ----------
    lim = page.evaluate("() => { const m = window.__mapPoc.map(); return [m.getMinZoom(), m.getMaxZoom()]; }")
    check('缩放范围 3~18（z3 全国概览 + z18 极限放大）', lim == [3, 18], lim)

    # ---------- 2/3/4 低缩放各档 ----------
    lod_snaps = {}
    for tag, lat, lng, z in [('z3', 35, 105, 3), ('z6', 32, 112, 6),
                             ('z8', 39.9, 116.4, 8), ('z11', 39.9, 116.4, 11)]:
        load = goto_zoom(page, lat, lng, z)
        snap = page.evaluate(SNAP_JS, z)
        ovl = page.evaluate(OVL_JS)
        lod_snaps[tag] = {'load': load, 'snap': snap, 'overlay': ovl}
        report['measure'][tag] = {'loadMs': load.get('ms'), 'overlayMedianMs': ovl['median'],
                                  'tiles': snap['tiles'], 'badPalettePx': snap['bad']}
        check('%s 视口瓦片加载完成且全部 __snes（LOD）' % tag,
              load.get('ms', -1) >= 0 and snap['tiles'] > 0 and snap['loaded'] == snap['tiles']
              and snap['snes'] == snap['tiles'] and snap['lodAll'] is True,
              {'loadMs': load.get('ms'), 'tiles': snap['tiles'], 'loaded': snap['loaded'],
               'snes': snap['snes'], 'lodAll': snap['lodAll'], 'statsN': snap['statsN']})
        check('%s LOD 只画水系/大绿地/主干次干：无建筑/街区/props' % tag,
              snap['blockSum'] == 0 and snap['buildingSum'] == 0 and snap['propsSum'] == 0,
              {'block': snap['blockSum'], 'building': snap['buildingSum'], 'props': snap['propsSum'],
               'roads': snap['roadsSum'], 'water': snap['waterSum'], 'green': snap['greenSum']})
        check('%s 暖色盘 0 越界（抽 4 瓦片 %d 像素）' % (tag, snap['total']),
              snap['total'] > 0 and snap['bad'] == 0, {'bad': snap['bad'], 'total': snap['total']})
        check('%s 低缩放覆盖层隐藏：迷雾 0 / 宠物 0 / POI 0 / 脉冲圈与 explorePill 隐藏' % tag,
              snap['lowClass'] and snap['fogPx'] == 0 and snap['visPets'] == 0 and snap['poiMarkers'] == 0
              and snap['poiDom'] == 0 and snap['ringDisp'] == 'none' and snap['explore'] == 'none',
              {'lowClass': snap['lowClass'], 'fogPx': snap['fogPx'], 'visPets': snap['visPets'],
               'poiMarkers': snap['poiMarkers'], 'poiDom': snap['poiDom'],
               'ringDisp': snap['ringDisp'], 'explore': snap['explore']})
        check('%s 5 城高亮圈层已显示' % tag, snap['base'] is True, snap['base'])
        check('%s drawOverlay 低缩放快路径中位 < 30ms' % tag,
              0 <= ovl['median'] < 30, {'medianMs': ovl['median'], 'times': ovl['times']})

    s3 = lod_snaps['z3']['snap']
    check('z3 不带城市名（只画光圈与金点）', s3['labelsLayer'] is False and s3['domLabels'] == [],
          {'labelsLayer': s3['labelsLayer'], 'domLabels': s3['domLabels']})
    s6 = lod_snaps['z6']['snap']
    check('z6 5 城名字齐全（北京/上海/广州/深圳/合肥）',
          s6['labelsLayer'] is True and sorted(s6['domLabels']) == sorted(['北京', '上海', '广州', '深圳', '合肥']),
          s6['domLabels'])
    check('z8/z11 同样带 5 城名字',
          lod_snaps['z8']['snap']['labelsLayer'] and len(lod_snaps['z8']['snap']['domLabels']) == 5
          and lod_snaps['z11']['snap']['labelsLayer'] and len(lod_snaps['z11']['snap']['domLabels']) == 5,
          {'z8': lod_snaps['z8']['snap']['domLabels'], 'z11': lod_snaps['z11']['snap']['domLabels']})
    check('LOD 保留要素：z6 有道路像素、z3 有水体或绿地像素',
          s6['roadsSum'] > 0 and (s3['waterSum'] + s3['greenSum']) > 0,
          {'z6_roads': s6['roadsSum'], 'z3_water': s3['waterSum'], 'z3_green': s3['greenSum']})

    # 单瓦片 LOD 渲染耗时（z8/z11 北京）
    perf = page.evaluate("""async () => {
      const P = window.__mapPoc;
      await P.snesLoadImages();
      const tileXY = (lat, lng, z) => {
        const n = Math.pow(2, z);
        return [Math.floor((lng + 180) / 360 * n),
                Math.floor((1 - Math.log(Math.tan(lat * Math.PI / 180) + 1 / Math.cos(lat * Math.PI / 180)) / Math.PI) / 2 * n)];
      };
      const out = {};
      for (const [name, lat, lng, z] of [['z8', 39.9, 116.4, 8], ['z11', 39.9, 116.4, 11]]) {
        const [tx, ty] = tileXY(lat, lng, z);
        const layers = await P.loadVecTile(z, tx, ty);
        const ts = [];
        let last = null;
        for (let i = 0; i < 3; i++) {
          const t0 = performance.now();
          last = P.renderSnesTile(layers, {z, x: tx, y: ty}, z, tx, ty);
          ts.push(Math.round((performance.now() - t0) * 10) / 10);
        }
        ts.sort((a, b) => a - b);
        out[name] = { times: ts, median: ts[1], stats: last.__stats };
      }
      return out;
    }""")
    report['measure']['singleTile'] = perf
    for k in ('z8', 'z11'):
        check('%s 单瓦片 LOD 渲染中位 < 400ms' % k,
              perf[k]['median'] < 400 and perf[k]['stats']['lod'] == 1
              and perf[k]['stats']['block'] == 0 and perf[k]['stats']['building'] == 0,
              {'medianMs': perf[k]['median'], 'times': perf[k]['times'],
               'lod': perf[k]['stats']['lod'], 'block': perf[k]['stats']['block']})

    # ---------- 6/7 z3 → z12 回升后原路径恢复 ----------
    low_again = goto_zoom(page, 35, 105, 3)
    low_snap = page.evaluate(SNAP_JS, 3)
    back = goto_zoom(page, 39.9042, 116.4074, 12)
    z12 = page.evaluate(SNAP_JS, 12)
    ovl12 = page.evaluate(OVL_JS)
    z12['overlay'] = ovl12
    report['measure']['z12'] = {'loadMs': back.get('ms'), 'overlayMedianMs': ovl12['median'],
                                'tiles': z12['tiles'], 'badPalettePx': z12['bad']}
    check('先回 z3（确认已进入低缩放）再升 z12：宠物/POI 自动恢复',
          low_snap['lowClass'] and low_snap['visPets'] == 0 and low_snap['poiMarkers'] == 0
          and z12['lowClass'] is False and z12['visPets'] > 0 and z12['poiMarkers'] > 0
          and z12['poiDom'] == z12['poiMarkers'],
          {'lowPets': low_snap['visPets'], 'lowPoi': low_snap['poiMarkers'],
           'z12Pets': z12['visPets'], 'z12Poi': z12['poiMarkers'], 'z12PoiDom': z12['poiDom']})
    check('z12 退出 LOD：low-zoom 移除、高亮层关闭、迷雾/探索度/脉冲圈/宠物/POI 回归',
          z12['lowClass'] is False and z12['base'] is False and z12['labelsLayer'] is False
          and z12['fogPx'] > 0 and z12['explore'] != 'none' and z12['ringDisp'] != 'none'
          and z12['visPets'] > 0 and z12['poiMarkers'] > 0 and z12['domLabels'] == [],
          {'lowClass': z12['lowClass'], 'base': z12['base'], 'labelsLayer': z12['labelsLayer'],
           'fogPx': z12['fogPx'], 'explore': z12['explore'], 'ringDisp': z12['ringDisp'],
           'visPets': z12['visPets'], 'poi': z12['poiMarkers'], 'domLabels': z12['domLabels']})
    check('z12 瓦片走原路径：lod=0 且有街区/绿色像素（非 LOD）',
          z12['statsN'] > 0 and z12['bad'] == 0
          and page.evaluate("""() => {
            const tiles = [...document.querySelectorAll('canvas.leaflet-tile')];
            const st = tiles.filter(t => t.__snes && t.__stats).map(t => t.__stats);
            return st.length > 0 && st.every(s => s.lod === 0) && st.reduce((a, s) => a + (s.block || 0), 0) > 0;
          }"""),
          {'statsN': z12['statsN'], 'blockSum': z12['blockSum'], 'bad': z12['bad']})
    check('z12 暖色盘 0 越界', z12['total'] > 0 and z12['bad'] == 0, {'bad': z12['bad'], 'total': z12['total']})

    # ---------- 8 合肥 z17 非 LOD 单瓦片仍保留真实建筑 ----------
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
    report['measure']['hefei_z17'] = r17
    check('合肥 z17 非 LOD 单瓦片：lod=0 + building > 0 + roads > 0',
          r17.get('lod') == 0 and r17.get('building', 0) > 0 and r17.get('roads', 0) > 0,
          {k: r17.get(k) for k in ('lod', 'building', 'roads', 'water', 'green', 'block', 'props')})

    # ---------- 9 错误面 ----------
    errs = [c for c in report['console'] if c.startswith('[error]')]
    check('console error 0', len(errs) == 0, errs[:5])
    check('pageError 0', len(report['pageErrors']) == 0, report['pageErrors'][:5])

    browser.close()

report['failures'] = failures
with io.open('art/_ref/lowzoom-report.json', 'w', encoding='utf-8') as f:
    f.write(json.dumps(report, ensure_ascii=False, indent=1))
print('\n%d 项：通过 %d / 失败 %d' % (len(report['checks']),
      len(report['checks']) - len(failures), len(failures)))
if failures:
    print('失败项：' + ' | '.join(failures))
sys.exit(1 if failures else 0)
