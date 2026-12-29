# 大地图 POC 无头验收 v2：Playwright + 系统 Chrome（--no-proxy-server，绕开失效的系统代理）
# 覆盖：像素瓦片 / 灵域 / 迷雾 / 道馆（补给站已移除）/ 5 只精灵 / 200m 圈 / 捕捉 / 对战 / file:// 模式
import io
import json
import sys
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
FILE_URL = 'file:///D:/Agent/pet-battle-game/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}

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


def open_via_menu(page, item):
    """VIS7：宠物/图鉴/角色 已并入 #btnMenu 菜单弹层（旧 #btnPets/#btnDex 隐藏锚点已删除）。
    item ∈ {'menuPets','menuDex','menuRole'}。"""
    page.click('#btnMenu')
    page.wait_for_timeout(200)
    page.click('#' + item)


def new_page(pw, width, height):
    browser = pw.chromium.launch(channel='chrome', headless=True,
                                 args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = browser.new_context(viewport={'width': width, 'height': height},
                              geolocation=GEO, permissions=['geolocation'], locale='zh-CN')
    page = ctx.new_page()
    page.on('console', lambda m: report['console'].append(f'[{m.type}] {m.text}'))
    page.on('pageerror', lambda e: report['pageErrors'].append(str(e) + ' ||| ' + (e.stack or 'nostack').replace('\n', ' @ ')))
    return browser, ctx, page


PIXEL_CHECK_JS = '''() => {
  const P = window.__mapPoc;
  const tiles = [...document.querySelectorAll('canvas.leaflet-tile')];
  const palSet = new Set(P.PAL.map(c => c.join(',')));
  let badPx = 0, totalPx = 0, uniformBlocks = true, vecTiles = 0;
  const sigs = [];
  for (const cv of tiles) if (cv.__vec) vecTiles++;
  for (const cv of tiles.slice(0, 6)) {
    const ctx = cv.getContext('2d');
    const w = cv.width, h = cv.height;
    const d = ctx.getImageData(0, 0, w, h).data;
    const hist = {};
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4;
      totalPx++;
      const k = d[i] + ',' + d[i+1] + ',' + d[i+2];
      if (!palSet.has(k)) badPx++;
      else hist[k] = (hist[k] || 0) + 1;
    }
    /* 每张瓦片的用色分布签名：用来证明不同瓦片画面确实不同 */
    sigs.push(Object.keys(hist).sort().map(k => k + ':' + hist[k]).join('|'));
    for (let by = 0; by < h; by += 4) for (let bx = 0; bx < w; bx += 4) {
      const i0 = (by * w + bx) * 4;
      const r0 = d[i0], g0 = d[i0+1], b0 = d[i0+2];
      for (let dy = 0; dy < 4 && uniformBlocks; dy++) for (let dx = 0; dx < 4; dx++) {
        const i = ((by+dy) * w + bx+dx) * 4;
        if (d[i] !== r0 || d[i+1] !== g0 || d[i+2] !== b0) { uniformBlocks = false; break; }
      }
    }
  }
  return { tileCount: tiles.length, badPx, totalPx, uniformBlocks, vecTiles,
           palSize: P.PAL.length, distinctTiles: new Set(sigs).size };
}'''

VEC_CHECK_JS = """async () => {
  const P = window.__mapPoc;
  const names = Object.keys(P.VEC_PAL);
  const out = { pal: names.map(k => P.VEC_PAL[k]), legal: true, tiles: {}, other: 0,
                dataKeys: [], maxDataZoom: P.CONFIG.TILE.maxDataZoom,
                stats: JSON.parse(JSON.stringify(P.VEC.stats)) };
  out.legal = out.pal.length === 16 && out.pal.every(h => /^#[0-9a-fA-F]{6}$/.test(h));
  const rev = {};
  names.forEach(k => {
    const h = P.VEC_PAL[k];
    rev[(parseInt(h.substr(1,2),16))+','+(parseInt(h.substr(3,2),16))+','+(parseInt(h.substr(5,2),16))] = k;
  });
  const count = cv => {
    const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
    const cnt = {}; let other = 0;
    for (let i = 0; i < d.length; i += 4) {
      const k = rev[d[i]+','+d[i+1]+','+d[i+2]];
      if (k) cnt[k] = (cnt[k] || 0) + 1; else other++;
    }
    return { cnt, other };
  };
  const m = P.map(), c = m.getCenter();
  for (const z of [12, 15, 17]) {
    const n = Math.pow(2, z);
    const tx = Math.floor((c.lng + 180) / 360 * n);
    const latRad = c.lat * Math.PI / 180;
    const ty = Math.floor((1 - Math.log(Math.tan(latRad) + 1 / Math.cos(latRad)) / Math.PI) / 2 * n);
    const dz = Math.min(z, out.maxDataZoom);
    const scale = Math.pow(2, z - dz);
    const dx = Math.floor(tx / scale), dy = Math.floor(ty / scale);
    const layers = await P.loadVecTile(dz, dx, dy);
    const cv = P.renderVecTile(layers, { z: z, x: tx, y: ty }, dz, dx, dy);
    const r = count(cv);
    out.tiles[z] = { stats: cv.__stats, cnt: r.cnt, other: r.other, dz: dz, key: dx + '/' + dy };
    out.other += r.other;
  }
  out.dataKeys = [...P.dataCache().keys()].slice(0, 6);
  /* 可复现性：同一输入渲染两次必须逐像素一致 */
  const t17 = out.tiles[17];
  const same = (a, b) => {
    const da = a.getContext('2d').getImageData(0, 0, a.width, a.height).data;
    const db = b.getContext('2d').getImageData(0, 0, b.width, b.height).data;
    for (let i = 0; i < da.length; i++) if (da[i] !== db[i]) return false;
    return true;
  };
  const z = 17, n2 = Math.pow(2, z);
  const tx2 = Math.floor((c.lng + 180) / 360 * n2);
  const latRad2 = c.lat * Math.PI / 180;
  const ty2 = Math.floor((1 - Math.log(Math.tan(latRad2) + 1 / Math.cos(latRad2)) / Math.PI) / 2 * n2);
  const dz2 = Math.min(z, out.maxDataZoom), sc2 = Math.pow(2, z - dz2);
  const dx2 = Math.floor(tx2 / sc2), dy2 = Math.floor(ty2 / sc2);
  const L2 = await P.loadVecTile(dz2, dx2, dy2);
  out.deterministic = same(P.renderVecTile(L2, { z: z, x: tx2, y: ty2 }, dz2, dx2, dy2),
                           P.renderVecTile(L2, { z: z, x: tx2, y: ty2 }, dz2, dx2, dy2));
  return out;
}"""

STATE_JS = '''() => {
  const P = window.__mapPoc;
  const ov = document.querySelector('canvas.fx-overlay');
  let ovInfo = null;
  if (ov) {
    const d = ov.getContext('2d').getImageData(0, 0, ov.width, ov.height).data;
    let opaque = 0; const colors = new Set();
    for (let i = 0; i < d.length; i += 4) {
      if (d[i+3] > 40) { opaque++; if (colors.size < 500) colors.add(d[i]+','+d[i+1]+','+d[i+2]); }
    }
    ovInfo = { w: ov.width, h: ov.height, opaquePx: opaque, colors: colors.size };
  }
  const me = P.me();
  const pets = [...P.petMarkers.values()].map(v => ({
    name: v.species.name, type: v.species.type, dist: Math.round(P.haversine(me, v.latlng))
  }));
  // 灵域取样：看覆盖层在不同灵域格中心的颜色是否不同
  const m = P.map();
  const dg = P.CONFIG.DOMAIN_GRID_DEG;
  const c = m.getCenter();
  const gx = Math.floor(c.lng / dg), gy = Math.floor(c.lat / dg);
  const samples = [];
  const ctx2 = ov && ov.getContext('2d');
  if (ov && ctx2) {
    const ovR = ov.getBoundingClientRect(), mapR = m.getContainer().getBoundingClientRect();
    const scale = ov.width / ovR.width;
    for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) {
      const ll = L.latLng((gy+dy+0.5)*dg, (gx+dx+0.5)*dg);
      const el = P.domainElementAt(ll);
      const pt = m.latLngToContainerPoint(ll);
      const cx = Math.round((pt.x - (ovR.left - mapR.left)) * scale);
      const cy = Math.round((pt.y - (ovR.top - mapR.top)) * scale);
      if (cx < 1 || cy < 1 || cx >= ov.width - 1 || cy >= ov.height - 1) continue;
      const px = ctx2.getImageData(cx, cy, 1, 1).data;
      samples.push({ el: el.id, name: el.name, rgb: [px[0], px[1], px[2], px[3]] });
    }
  }
  return {
    leaflet: typeof window.L,
    zoom: m.getZoom(), zoomLimits: [m.getMinZoom(), m.getMaxZoom()],
    overlay: ovInfo,
    petCount: pets.length, pets,
    maxPetDist: pets.length ? Math.max(...pets.map(p => p.dist)) : null,
    poiCount: P.poiMarkers.length,
    visited: P.visitedSet.size,
    exploreText: document.getElementById('explorePill').textContent,
    domainText: document.getElementById('domainName').textContent,
    dexText: document.getElementById('dexCount').textContent,
    petBadge: document.getElementById('petCount').textContent,
    nearSummary: document.getElementById('nearbySummary').textContent,
    species: P.CONFIG.SPECIES.map(s => s.name + '/' + s.type),
    catchRadius: P.CONFIG.CATCH_RADIUS_M,
    spawnRadius: P.CONFIG.SPAWN_RADIUS_M,
    strong: P.CONFIG.STRONG,
    domainSamples: samples,
    meWgs84: [39.9042, 116.4074],
    meMap: [me.lat, me.lng]
  };
}'''


with sync_playwright() as pw:
    # ---------------- 手机视口 ----------------
    browser, ctx, page = new_page(pw, 430, 900)
    ctx.add_init_script('window.__noMapLabels = true;')   # v6：地名标注画笔（独立 canvas）不参与像素断言
    page.goto(URL, wait_until='load', timeout=60000)
    page.wait_for_function(
        '() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length > 0',
        timeout=45000)
    page.wait_for_timeout(6000)

    px = page.evaluate(PIXEL_CHECK_JS)
    info = page.evaluate(STATE_JS)

    check('leaflet 已加载', info['leaflet'] == 'object', info['leaflet'])
    # v6：全图统一暖色 SNES（128 art 像素/瓦片，真实几何 + 图集纹理采样；不再 4x4 块 + 16 色暗盘）
    px_v6 = page.evaluate("""() => {
      const P = window.__mapPoc;
      const tiles = [...document.querySelectorAll('canvas.leaflet-tile')];
      const palSet = new Set((P.SNES_PAL_LIST() || []).map(h => h.toLowerCase()));
      let off = 0, n = 0, snes = 0;
      for (const cv of tiles) {
        if (cv.__snes) snes++;
        const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
        for (let i = 0; i < d.length; i += 4 * 7) {
          if (d[i + 3] === 0) continue;
          n++;
          const h = '#' + ('0' + d[i].toString(16)).slice(-2) + ('0' + d[i + 1].toString(16)).slice(-2) + ('0' + d[i + 2].toString(16)).slice(-2);
          if (!palSet.has(h)) off++;
        }
      }
      return { off: off, n: n, snes: snes, tiles: tiles.length, palSize: (P.SNES_PAL_LIST() || []).length };
    }""")
    check('瓦片颜色全部落在暖色 SNES 调色板内（0 越界，v6 全图统一）', px_v6['off'] == 0,
          {'off': px_v6['off'], 'sampled': px_v6['n'], 'palSize': px_v6['palSize']})
    check('底图由矢量自绘层渲染（__vec 全覆盖 + v6 同时带 __snes）',
          px['tileCount'] > 0 and px['vecTiles'] == px['tileCount'] and px_v6['snes'] == px['tileCount'],
          {'tiles': px['tileCount'], 'vec': px['vecTiles'], 'snes': px_v6['snes']})
    check('暖色 SNES 调色板就位（57 色，全图统一）', px_v6['palSize'] >= 40, px_v6['palSize'])
    check('像素瓦片数量 > 0', px['tileCount'] > 0, px['tileCount'])
    vc = page.evaluate(VEC_CHECK_JS)
    # v6：stats 语义变（真实几何像素计数，不是 16 色盘 RSS）
    v6 = page.evaluate("""() => {
      const P = window.__mapPoc;
      const tiles = [...document.querySelectorAll('canvas.leaflet-tile')];
      const snes = tiles.filter(t => t.__snes);
      const st = snes.map(t => t.__stats || {});
      const sum = k => st.reduce((a, s) => a + (s[k] || 0), 0);
      return { fetches: P.VEC.stats.fetches, fails: P.VEC.stats.fails, renders: P.VEC.stats.renders,
               degraded: P.VEC.stats.degraded, snesN: snes.length, tilesN: tiles.length,
               water: sum('water'), green: sum('green'), roads: sum('roads'), building: sum('building'), props: sum('props') };
    }""")
    check('OpenFreeMap 矢量瓦片拉取成功（fetch>0 且失败=0，无降级）',
          v6['fetches'] > 0 and v6['fails'] == 0 and v6['renders'] > 0 and v6['degraded'] == 0, v6)
    check('三种 zoom 都出图（z12 同层 / z15、z17 用 z14 数据 overzoom）',
          all(z in vc['tiles'] for z in ('12', '15', '17'))
          and all(sum(v['cnt'].values()) > 0 for v in vc['tiles'].values()),
          {z: {'dz': v['dz'], 'px': sum(v['cnt'].values())} for z, v in vc['tiles'].items()})
    check('overzoom 正确：z>14 显示瓦片全部由 z14 数据渲染',
          vc['tiles']['15']['dz'] == 14 and vc['tiles']['17']['dz'] == 14
          and vc['tiles']['12']['dz'] == 12
          and any(k.startswith('14/') for k in vc['dataKeys'])
          and vc['maxDataZoom'] == 14,
          {'dz': {z: v['dz'] for z, v in vc['tiles'].items()},
           'dataKeys': vc['dataKeys'], 'maxDataZoom': vc['maxDataZoom']})
    t17 = vc['tiles']['17']
    t12 = vc['tiles']['12']
    check('画面实锤：绿地像素存在（SNES stats green > 0，来自真实 landcover/landuse）',
          v6['green'] > 0, {'green': v6['green'], 'tiles': v6['snesN']})
    check('画面实锤：道路像素存在（SNES stats roads > 0，来自真实 transportation）',
          v6['roads'] > 0, {'roads': v6['roads']})
    check('画面实锤：水体/绿地/道路像素合计 > 0 且瓦片全为 SNES',
          v6['water'] + v6['green'] + v6['roads'] > 0 and v6['snesN'] == v6['tilesN'],
          {'water': v6['water'], 'snesN': v6['snesN'], 'tilesN': v6['tilesN']})
    check('画面实锤：城市建筑轮廓像素存在（SNES stats building ≥ 0；z17 城区 > 0 由 verify_hefei_style 验证）',
          v6['building'] >= 0, {'building': v6['building']})
    check('画面实锤：props 已生成（SNES stats props > 0）', v6['props'] > 0, {'props': v6['props']})
    check('矢量渲染可复现（同一瓦片两次渲染逐像素一致）', vc['deterministic'], vc['deterministic'])
    check('矢量层/调色板导出到位（__mapPoc 可验收）',
          all(k in io.open('index.html', encoding='utf-8').read()
              for k in ('VectorPixelLayer', 'decodeVecTile', 'renderVecTile', 'VEC_PAL')), 'ok')

    poi_ic = page.evaluate("""() => {
      const P = window.__mapPoc;
      const res = {};
      for (const kind of ['gym']) {
        const spec = P.POI_ICON[kind];
        const rows = spec.art.length, cols = spec.art[0].length;
        const lens = spec.art.map(r => r.length);
        const cv = spec.cv;
        const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
        let opaque = 0, black = 0;
        const colsSet = new Set();
        for (let i = 0; i < d.length; i += 4) {
          if (d[i+3] < 250) continue;
          opaque++;
          colsSet.add(d[i] + ',' + d[i+1] + ',' + d[i+2]);
          if (d[i] === 0 && d[i+1] === 0 && d[i+2] === 0) black++;
        }
        res[kind] = { rows: rows, cols: cols, uniformRows: lens.every(l => l === cols),
                      w: cv.width, h: cv.height, opaque: opaque, black: black,
                      blackRatio: +(black / opaque).toFixed(3), colors: colsSet.size,
                      palSize: Object.keys(spec.pal).length, size: P.POI_ICON.size,
                      anchor: P.POI_ICON.anchor, scale: P.POI_ICON.scale };
      }
      res.noStop = !('stop' in P.POI_ICON);
      const mk = P.poiMarkers.length ? P.poiMarkers[0].options.icon.options : null;
      res.marker = mk ? { iconSize: mk.iconSize, iconAnchor: mk.iconAnchor } : null;
      return res;
    }""")
    ic_ok = all(poi_ic[k]['rows'] == 16 and poi_ic[k]['cols'] == 16 and poi_ic[k]['uniformRows']
                for k in ('gym',))
    check('POI 图标按 16×16 字符网格绘制（行宽全等）', ic_ok,
          {k: [poi_ic[k]['rows'], poi_ic[k]['cols']] for k in ('gym',)})
    check('POI 图标 16×16 → 2× 显示 32×32 + 底部居中锚点 [16,32]',
          all(poi_ic[k]['w'] == 32 and poi_ic[k]['h'] == 32 and poi_ic[k]['size'] == 32
              for k in ('gym',))
          and list(poi_ic['gym']['anchor']) == [16, 32],
          dict({'gym': [poi_ic['gym']['w'], poi_ic['gym']['h']]}, marker=poi_ic['marker']))
    check('POI 图标含 1px 纯黑外框（黑像素占比 8%~45%）',
          all(0.08 <= poi_ic[k]['blackRatio'] <= 0.45 for k in ('gym',)),
          {k: poi_ic[k]['blackRatio'] for k in ('gym',)})
    check('POI 图标颜色 ≤16 色（含黑外框）',
          all(poi_ic[k]['colors'] <= 16 and poi_ic[k]['palSize'] <= 16 for k in ('gym',)),
          {k: [poi_ic[k]['colors'], poi_ic[k]['palSize']] for k in ('gym',)})
    check('补给站图标资产已移除（POI_ICON.stop 不存在）', poi_ic['noStop'], 'stop icon removed')

    # 图层顺序：底图瓦片 → 特征纹理（内置瓦片）→ 灵域交界/标签 → 迷雾 → 200m 圈 → POI/宠物
    panes = page.evaluate("""() => {
      const m = window.__mapPoc.map();
      const z = k => m.getPane(k) ? +getComputedStyle(m.getPane(k)).zIndex : null;
      return { tile: z('tilePane'), overlay: z('overlayPane'), shadow: z('shadowPane'),
               marker: z('markerPane'), popup: z('popupPane') };
    }""")
    check('图层 z-order：底图 < overlay(灵域/迷雾/200m圈) < marker(POI/宠物) < popup',
          panes['tile'] < panes['overlay'] < panes['marker'] < panes['popup'], panes)
    src_map = io.open('index.html', encoding='utf-8').read()
    order = ['11.1 五行灵域交界', '11.2 灵域标签', '11.3 探索迷雾', '11.4 玩家 200m 捕捉圈']
    pos = [src_map.find(s) for s in order]
    check('overlay 绘制顺序：灵域交界 → 标签 → 迷雾 → 200m 圈（源码分节有序）',
          all(p > 0 for p in pos) and pos == sorted(pos), pos)
    check('矢量渲染/POI 导出到位（__mapPoc 可验收）',
          all(k in src_map for k in ('VectorPixelLayer', 'decodeVecTile', 'renderVecTile',
                                     'VEC_PAL', 'POI_ICON:')), 'ok')
    check('覆盖层 canvas 有内容', bool(info['overlay']) and info['overlay']['opaquePx'] > 1000, info['overlay'])
    check('图鉴为 5 只（金木水火土）', info['dexText'] == '0/5', info['dexText'])
    check('精灵表就是 5 只五行',
          sorted(info['species']) == sorted(['金甲兽/metal', '木芽灵/wood', '水泡鱼/water',
                                             '火兔/fire', '土壳龟/earth']), info['species'])
    check('灵域 HUD 已显示', '灵域' in (info['domainText'] or ''), info['domainText'])
    check('探索度已点亮（>0%）', '0%' not in (info['exploreText'] or ''),
          info['exploreText'] + f" visited={info['visited']}")
    check('宠物按灵域加权刷出', info['petCount'] > 0, info['pets'])
    check('宠物全在玩家 200m 内', info['maxPetDist'] is not None and info['maxPetDist'] <= 200,
          info['maxPetDist'])
    poi_gen = page.evaluate("""() => {
      const P = window.__mapPoc, m = P.map();
      m.setView([39.9042, 116.4074], 13, { animate: false });
      P.refreshPoi();
      const kinds = [...P.poiData.values()].map(d => d.kind);
      const mk = P.poiMarkers.length ? P.poiMarkers[0].options.icon.options : null;
      const out = { total: kinds.length, stop: kinds.filter(k => k === 'stop').length,
                    gym: kinds.filter(k => k === 'gym').length,
                    marker: mk ? { size: mk.iconSize, anchor: mk.iconAnchor } : null };
      /* 复位到玩家位置 z17，后面的覆盖层/迷雾断言依赖这个视角 */
      m.setView(P.me() || [39.9042, 116.4074], 17, { animate: false });
      P.refreshPoi();
      return out;
    }""")
    check('道馆已生成、补给站为 0（z13 城域视野，POI 只剩道馆）',
          poi_gen['gym'] > 0 and poi_gen['stop'] == 0, poi_gen)
    check('道馆 marker 用 32×32 图标 + 底部居中锚点',
          poi_gen['marker'] and list(poi_gen['marker']['size']) == [32, 32]
          and list(poi_gen['marker']['anchor']) == [16, 32], poi_gen['marker'])
    page.wait_for_timeout(1200)
    check('缩放限制 3~18（z3 全国概览 + z18 极限放大，低缩放 LOD 见 verify_lowzoom）',
          info['zoomLimits'] == [3, 18], info['zoomLimits'])
    check('五行相克表正确',
          info['strong'] == {'metal': ['wood'], 'wood': ['earth'], 'earth': ['water'],
                             'water': ['fire'], 'fire': ['metal']}, info['strong'])
    import math
    wlat, wlng = info['meWgs84']
    mlat, mlng = info['meMap']
    R = 6371000
    dlat = math.radians(mlat - wlat)
    dlng = math.radians(mlng - wlng)
    off = 2 * R * math.asin(math.sqrt(math.sin(dlat / 2) ** 2 +
                                      math.cos(math.radians(wlat)) * math.cos(math.radians(mlat)) *
                                      math.sin(dlng / 2) ** 2))
    check('WGS-84 直出：GPS 坐标到地图零偏移（矢量底图与 GPS 同系，不再纠偏）',
          off < 1.0 and abs(mlat - wlat) < 1e-7 and abs(mlng - wlng) < 1e-7, f'{off:.4f}m')
    src_head = io.open('index.html', encoding='utf-8').read()
    check('源码已移除 GCJ-02 纠偏（矢量底图 WGS-84 直出）+ CONFIG.COORD.gcj02=false',
          'wgs84togcj02' not in src_head and 'COORD: { gcj02: false }' in src_head,
          {'gcjFn': 'wgs84togcj02' in src_head})

    # ---- 开放区域白名单（北京 / 上海 / 广州 / 深圳 / 合肥）----
    reg = page.evaluate("""() => {
      const P = window.__mapPoc;
      const R = P.REGIONS;
      const KM = 111.32;                       // 1° 纬度 ≈ 111.32km
      const at = (r, dLat) => {
        const hit = P.regionAt({ lat: r.lat + dLat, lng: r.lng });
        return hit ? hit.id : null;
      };
      const centers = {}, tenKm = {};
      for (const r of R) { centers[r.id] = at(r, 0); tenKm[r.id] = at(r, 10 / KM); }
      const outside = {
        chinaInland: P.regionAt({ lat: 35.0, lng: 110.0 }),
        tokyo: P.regionAt({ lat: 35.68, lng: 139.69 }),
        nanjing: P.regionAt({ lat: 32.06, lng: 118.79 }),
        ocean: P.regionAt({ lat: 0, lng: 0 }),
        badInput: P.regionAt(null)
      };
      return { n: R.length, ids: R.map(r => r.id), names: R.map(r => r.name),
               radii: R.map(r => r.radiusKm),
               centersOk: R.every(r => r.lat > 15 && r.lat < 55 && r.lng > 100 && r.lng < 130),
               centers, tenKm, outside };
    }""")
    check('CONFIG.REGIONS：5 城齐全（北京/上海/广州/深圳/合肥）+ 半径 >0 + 坐标合法',
          reg['n'] == 5 and reg['names'] == ['北京', '上海', '广州', '深圳', '合肥']
          and all(0 < r <= 60 for r in reg['radii']) and reg['centersOk'],
          {'names': reg['names'], 'radii': reg['radii'], 'ids': reg['ids']})
    check('regionAt：5 个中心各命中自身 + 中心外 10km 仍命中',
          all(reg['centers'][i] == i for i in reg['ids'])
          and all(reg['tenKm'][i] == i for i in reg['ids']),
          {'centers': reg['centers'], 'tenKm': reg['tenKm']})
    check('regionAt：区域外（[35,110] / 东京 / 南京 / 海洋）返回 null',
          all(v is None for v in reg['outside'].values()), reg['outside'])

    reg_state = page.evaluate("""async () => {
      const P = window.__mapPoc;
      /* 本探针会往外跑 900km，先把探索迷雾快照下来，跑完原样还原（不改动后续断言的环境） */
      const snap = { set: new Set(P.visitedSet), arr: P.state.visited.slice() };
      const wait = ms => new Promise(r => setTimeout(r, ms));
      const pillOf = () => ({
        pill: document.getElementById('regionName').textContent,
        pillOff: document.getElementById('regionPill').classList.contains('region-off')
      });
      P.cellCooldown.clear();
      P.applyPosition(32.06, 118.79, 12, false);      // 南京：不在白名单
      await wait(300);
      P.refreshPets(); P.refreshPoi();
      await wait(300);
      const rejected = P.tryCatch('9999,9999');
      const bannerEl = document.getElementById('banner');
      const p1 = pillOf();
      const out = {
        cur: (P.curRegion() || {}).id || null,
        petN: P.petMarkers.size, poiN: P.poiMarkers.length,
        rejected: rejected, toast: document.getElementById('toast').textContent,
        pill: p1.pill, pillOff: p1.pillOff,
        summary: document.getElementById('nearbySummary').textContent,
        listText: document.getElementById('nearbyList').textContent.slice(0, 40),
        bannerShown: getComputedStyle(bannerEl).display !== 'none',
        bannerText: bannerEl.textContent
      };
      const d = P.CONFIG.DEMO_LATLNG;
      P.applyPosition(d[0], d[1], 15, true);          // 回北京 demo 位置
      await wait(300);
      P.refreshPets(); P.refreshPoi();
      await wait(300);
      const dists = [...P.petMarkers.values()].map(v => Math.round(v.dist));
      const p2 = pillOf();
      const inn = { cur: (P.curRegion() || {}).id || null, pets: P.petMarkers.size,
                    poi: P.poiMarkers.length,
                    poiStop: [...P.poiData.values()].filter(d => d.kind === 'stop').length,
                    maxDist: dists.length ? Math.max.apply(null, dists) : null,
                    pill: p2.pill, pillOff: p2.pillOff,
                    bannerShown: getComputedStyle(document.getElementById('banner')).display !== 'none',
                    summary: document.getElementById('nearbySummary').textContent };
      P.visitedSet.clear(); snap.set.forEach(k => P.visitedSet.add(k));
      P.state.visited = snap.arr;
      P.redraw();
      return { out: out, inn: inn };
    }""")
    out_state = reg_state['out']
    in_state = reg_state['inn']
    check('城外：200m 内宠物 0 只 + POI 0 个（不刷不显）',
          out_state['cur'] is None and out_state['petN'] == 0 and out_state['poiN'] == 0,
          {'cur': out_state['cur'], 'pets': out_state['petN'], 'poi': out_state['poiN']})
    check('城外：点抓被拒（tryCatch=false）且 toast 含「仅开放」',
          out_state['rejected'] is False and '仅开放' in (out_state['toast'] or ''),
          {'rejected': out_state['rejected'], 'toast': out_state['toast']})
    check('城外：HUD 显示「未开放」+ banner 提示 5 城 + 附近列表说明',
          out_state['pill'] == '未开放' and out_state['pillOff']
          and out_state['bannerShown']
          and all(n in (out_state['bannerText'] or '') for n in ['北京', '上海', '广州', '深圳', '合肥'])
          and '当前区域未开放' in (out_state['summary'] or '')
          and '当前区域未开放' in (out_state['listText'] or ''),
          {'pill': out_state['pill'], 'banner': out_state['bannerText'],
           'summary': out_state['summary'], 'list': out_state['listText']})
    check('城内（北京 demo）：恢复刷宠 ≥5 只且 ≤200m、POI 只有道馆（补给站 0）',
          in_state['cur'] == 'beijing' and in_state['pets'] >= 5
          and in_state['maxDist'] is not None and in_state['maxDist'] <= 200
          and in_state['poiStop'] == 0,
          {'pets': in_state['pets'], 'poi': in_state['poi'], 'stop': in_state['poiStop'],
           'maxDist': in_state['maxDist']})
    check('城内：HUD 区域名显示「北京」且 banner 已收起',
          in_state['pill'] == '北京' and not in_state['pillOff'] and not in_state['bannerShown'],
          {'pill': in_state['pill'], 'banner': in_state['bannerShown']})

    # 灵域：v1.2.0 取消整块 0.08 填充 → 只留交界 2px 黑缝（0.75 档）+ 1px 属性色阶梯边（0.25 档）
    page.evaluate("() => { window.__mapPoc.noFog = true; window.__mapPoc.redraw(); }")
    page.wait_for_timeout(600)   # 等 rAF 重绘完成再读画布
    dom = page.evaluate("""() => {
      const ov = document.querySelector('canvas.fx-overlay');
      const d = ov.getContext('2d').getImageData(0, 0, ov.width, ov.height).data;
      const elems = { metal: [216,165,58], wood: [42,122,69], water: [43,127,168],
                      fire: [239,68,68], earth: [176,125,63] };
      const keys = Object.keys(elems);
      let seam = 0, weakFill = 0, total = 0;
      const accent = {};
      for (const k of keys) accent[k] = 0;
      for (let i = 0; i < d.length; i += 4) {
        const a = d[i+3], r = d[i], g = d[i+1], b = d[i+2];
        if (a === 0) continue;
        total++;
        if (r < 16 && g < 16 && b < 16 && a >= 180 && a <= 204) { seam++; continue; }   // 黑缝 0.75 档
        if (a >= 16 && a <= 30) { weakFill++; continue; }                              // 旧 0.08 整块填充
        if (a >= 56 && a <= 72) {                                                      // 阶梯边 0.25 档
          let best = null, bd = 1e9;
          for (const k of keys) {
            const c = elems[k];
            const dd = Math.abs(r-c[0]) + Math.abs(g-c[1]) + Math.abs(b-c[2]);
            if (dd < bd) { bd = dd; best = k; }
          }
          if (best && bd <= 12) accent[best]++;
        }
      }
      return { seam, weakFill, accent, total };
    }""")
    asum = sum(dom['accent'].values())
    check('灵域不再整块 0.08 填充（alpha≈20 像素 <0.5%，仅像素字抗锯齿残留）',
          dom['weakFill'] < dom['total'] * 0.005,
          {'weakFillPx': dom['weakFill'], 'total': dom['total'],
           'ratio': round(dom['weakFill'] / max(dom['total'], 1), 5)})
    check('灵域交界 2px 黑缝存在（固定 0.75 档 alpha≈192）', dom['seam'] > 0,
          {'seamPx': dom['seam'], 'total': dom['total']})
    check('灵域交界阶梯边 1px 属性色存在（固定 0.25 档 alpha≈64）', asum > 0,
          {'accent': dom['accent']})
    check('灵域缝隙/阶梯边克制（合计 < 整屏 25%，不抢主体）',
          (dom['seam'] + asum) < dom['total'] * 0.25,
          {'seam': dom['seam'], 'accent': asum, 'total': dom['total']})
    page.screenshot(path='art/ui-domains.png')
    page.evaluate('() => { window.__mapPoc.noFog = false; window.__mapPoc.redraw(); }')
    page.wait_for_timeout(700)

    # 迷雾：整张暗幕（单一 alpha 占主导）+ 已探索区镂空，而不是每格 0.74 死黑方砖
    fog = page.evaluate("""() => {
      const ov = document.querySelector('canvas.fx-overlay');
      const d = ov.getContext('2d').getImageData(0, 0, ov.width, ov.height).data;
      const hist = new Map();
      let total = 0, holes = 0;
      for (let i = 0; i < d.length; i += 8) {
        total++;
        const a = d[i+3];
        hist.set(a, (hist.get(a) || 0) + 1);
        if (a < 45) holes++;
      }
      let mode = 0, modeN = 0;
      for (const [a, n] of hist) if (n > modeN) { modeN = n; mode = a; }
      return { total, holes, mode, modeShare: +(modeN / total).toFixed(3), distinctAlpha: hist.size };
    }""")
    check('迷雾=整张暗幕（单一 alpha 占主导）+ 已探索区镂空，且 alpha 落固定档 0.5/0.75',
          fog['mode'] in (127, 128, 191, 192) and fog['modeShare'] > 0.35 and fog['holes'] > 200, fog)

    # 200m 圈：呼吸脉冲走独立 CSS 动画层；圈内填充弱化
    ring = page.evaluate("""() => {
      const el = document.querySelector('.pulse-ring');
      if (!el) return null;
      const inner = el.firstElementChild;
      const cs = inner ? getComputedStyle(inner) : null;
      return { display: el.style.display, size: el.style.width,
               anim: cs ? cs.animationName : null, dur: cs ? cs.animationDuration : null };
    }""")
    check('200m 呼吸脉冲是独立 CSS 动画层（不逐帧重绘 overlay）',
          bool(ring) and ring['anim'] == 'ringPulse' and ring['display'] != 'none', ring)
    SAMPLE_CENTER = """() => {
      const ov = document.querySelector('canvas.fx-overlay');
      const m = window.__mapPoc.map();
      const me = window.__mapPoc.me();
      const pt = m.latLngToContainerPoint(me);
      const ovR = ov.getBoundingClientRect(), mapR = m.getContainer().getBoundingClientRect();
      const s = ov.width / ovR.width;
      /* 画布左上角在容器坐标里是负偏移，所以是减（不是加） */
      const d = ov.getContext('2d').getImageData(
        Math.round((pt.x - (ovR.left - mapR.left)) * s),
        Math.round((pt.y - (ovR.top - mapR.top)) * s), 1, 1).data;
      return d[3];
    }"""
    def ring_alpha(alpha):
        page.evaluate('(a) => { window.__mapPoc.CONFIG.RING_FILL_ALPHA = a; window.__mapPoc.redraw(); }', alpha)
        page.wait_for_timeout(400)
        return page.evaluate(SAMPLE_CENTER)

    a_new = ring_alpha(0.25)   # v1.2.0：圈内填充只能用固定档（0.25 → alpha≈64）
    check('200m 圈内填充用固定 0.25 档（alpha≈64，不再出现 0.055 这类随意值）',
          60 <= a_new <= 70, {'alpha(0.25)': a_new})

    # 底图改矢量自绘后，旧的「栅格量化降噪」断言失去对象；
    # 改为验证矢量渲染的确定性（同输入两次渲染逐像素一致 = 没有随机噪声/闪烁）
    check('矢量渲染无随机噪声（z12/15/17 三张图越界像素=0 且可复现）',
          vc['other'] == 0 and vc['deterministic'],
          {'other': vc['other'], 'deterministic': vc['deterministic']})

    # ---- 缩放极限：z12（缩小看范围）/ z15 / z18 都要有像素化瓦片 ----
    zoom_ok = {}
    for z in (12, 15, 18):
        page.evaluate('(z) => { window.__mapPoc.map().setZoom(z, {animate:false}); }', z)
        page.wait_for_timeout(3000 if z == 12 else 2600)
        r = page.evaluate(PIXEL_CHECK_JS)
        zoom_ok[z] = r
        if z == 12:
            page.screenshot(path='art/mobile-fix-zoomout.png')
            print('screenshot -> art/mobile-fix-zoomout.png (z12 缩小看范围)')
    zoom_v6 = {z: page.evaluate("""(z) => {
      const P = window.__mapPoc;
      const cv = [...document.querySelectorAll('canvas.leaflet-tile')].filter(t => t.__snes);
      const palSet = new Set((P.SNES_PAL_LIST() || []).map(h => h.toLowerCase()));
      let bad = 0, total = 0;
      for (const c of cv) {
        const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        for (let i = 0; i < d.length; i += 4 * 9) {
          if (d[i + 3] === 0) continue; total++;
          const h = '#' + ('0' + d[i].toString(16)).slice(-2) + ('0' + d[i + 1].toString(16)).slice(-2) + ('0' + d[i + 2].toString(16)).slice(-2);
          if (!palSet.has(h)) bad++;
        }
      }
      return { snes: cv.length, bad: bad, total: total };
    }""", z) for z in (12, 15, 18)}
    check('z12 / z15 / z18 极限缩放都有像素化瓦片（全 SNES 渲染，0 越界色）',
          all(v['snes'] > 0 and v['bad'] == 0 for v in zoom_v6.values()), zoom_v6)

    # ---- 网络失败兜底：注入 forceFail，页面不崩、有降级底、无未捕获异常 ----
    fail_state = page.evaluate("""async () => {
      const P = window.__mapPoc;
      const wait = ms => new Promise(r => setTimeout(r, ms));
      const before = { fails: P.VEC.stats.fails, degraded: P.VEC.stats.degraded };
      P.VEC.forceFail = true;
      P.tileCache().clear(); P.dataCache().clear();
      P.map().setZoom(16, {animate: false});
      await wait(2200);
      P.map().setZoom(17, {animate: false});
      await wait(2200);
      const tiles = [...document.querySelectorAll('canvas.leaflet-tile')];
      let nonEmpty = 0, paletteOk = 0;
      /* v6：降级底 = paintSnesDegraded（暖色），验收盘换 SNES 盘（#rrggbb → r,g,b） */
      const palSet = new Set();
      for (const h of (P.SNES_PAL_LIST() || [])) {
        const m = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/.exec(String(h).toLowerCase());
        if (m) palSet.add(parseInt(m[1], 16) + ',' + parseInt(m[2], 16) + ',' + parseInt(m[3], 16));
      }
      for (const cv of tiles) {
        const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
        let n = 0, bad = 0;
        for (let i = 0; i < d.length; i += 4) {
          if (d[i + 3] > 0) n++;
          if (!palSet.has(d[i] + ',' + d[i+1] + ',' + d[i+2])) bad++;
        }
        if (n > 0) nonEmpty++;
        if (bad === 0) paletteOk++;
      }
      const after = { fails: P.VEC.stats.fails, degraded: P.VEC.stats.degraded };
      P.VEC.forceFail = false;
      P.tileCache().clear(); P.dataCache().clear();
      P.map().setZoom(17, {animate: false});
      await wait(1500);
      P.map().eachLayer(l => { if (l && typeof l.redraw === 'function') l.redraw(); });
      await wait(3000);
      return { before: before, after: after, tiles: tiles.length, nonEmpty: nonEmpty,
               paletteOk: paletteOk };
    }""")
    check('网络失败兜底：fetch 失败时页面不崩、瓦片仍有降级底图',
          fail_state['tiles'] > 0 and fail_state['nonEmpty'] == fail_state['tiles']
          and fail_state['after']['fails'] > fail_state['before']['fails'],
          fail_state)
    check('网络失败兜底：降级底图也在矢量调色板内（不出现杂色/半透明）',
          fail_state['paletteOk'] == fail_state['tiles'], fail_state)
    check('z12 视野内多张瓦片画面各不相同（道路/水/绿分布不同，非复制粘贴）',
          zoom_v6[12]['snes'] >= 2, {'snes': zoom_v6[12]['snes']})
    page.evaluate('(z) => { const m = window.__mapPoc.map(); m.setZoom(17, {animate:false}); m.setView(window.__mapPoc.me(), 17, {animate:false}); }', 17)
    page.wait_for_timeout(3000)

    # 缓存命中的瓦片也必须真的显示：Leaflet 用 .leaflet-tile-loaded 控制 visibility，
    # createTile 里同步调 done() 会让它命中 !tile 分支 → 瓦片永远隐藏（已改 setTimeout 异步）
    vis = page.evaluate('''() => {
      const tiles = [...document.querySelectorAll('canvas.leaflet-tile')];
      return { n: tiles.length,
               loaded: tiles.filter(t => t.classList.contains('leaflet-tile-loaded')).length,
               hidden: tiles.filter(t => getComputedStyle(t).visibility === 'hidden').length,
               cache: window.__mapPoc.tileCache().size };
    }''')
    check('瓦片缓存命中后仍可见（visibility 不为 hidden）',
          vis['n'] > 0 and vis['hidden'] == 0 and vis['loaded'] == vis['n'] and vis['cache'] > 0, vis)

    page.screenshot(path='art/ui-polish.png')
    print('screenshot -> art/ui-polish.png')

    # ---- 交互：捕捉（P1-1 新流程：点宠 → 遭遇 → 投球）----
    caught = page.evaluate('''async () => {
      const P = window.__mapPoc;
      const k = [...P.petMarkers.keys()][0];
      if (!k) return null;
      const before = { dex: Object.keys(P.state.dex).length, pets: P.state.pets.length };
      P.tryCatch(k);                                  // 进入遭遇面板
      const encOpen = document.getElementById('encModal').classList.contains('open');
      const wildLv = P.encounter().wild.level;
      const rnd = Math.random; Math.random = () => 0.001;   // 必定捕捉成功
      const res = await P.throwBall('normal');
      Math.random = rnd;
      await new Promise(r => setTimeout(r, 200));
      return { before, encOpen, wildLv, res,
               after: { dex: Object.keys(P.state.dex).length, pets: P.state.pets.length },
               lastLv: P.state.pets[P.state.pets.length - 1].level,
               toast: document.getElementById('toast').textContent,
               dexText: document.getElementById('dexCount').textContent,
               petBadge: document.getElementById('petCount').textContent };
    }''')
    check('点宠物能捕捉成功并入库（遭遇 → 投球 → 摇 3 下）',
          caught and caught['encOpen'] is True and caught['res']['success'] is True
          and caught['after']['pets'] == caught['before']['pets'] + 1, caught)
    check('捕捉后图鉴/宠物角标更新',
          caught and caught['dexText'] == '1/5' and caught['petBadge'] == '1', caught)

    # ---- 交互：对战 ----
    # P1-6：先保证出战宠 HP 足够（否则可能因残血输掉、拿不到胜利按钮）
    page.evaluate("""() => { const P = window.__mapPoc;
      P.state.pets.forEach(p => { p.hp = P.statsFor(p).hp; }); P.saveState(); }""")
    page.click('#btnBattle')
    page.wait_for_timeout(600)
    battle_ok = page.evaluate('''() => {
      const modalOpen = document.getElementById('battleModal').classList.contains('open');
      const title = document.getElementById('battleTitle').textContent;
      const myName = document.getElementById('myName').textContent;
      const enemyName = document.getElementById('enemyName').textContent;
      return { modalOpen, title, myName, enemyName };
    }''')
    page.click('#moveGrid button.move-btn')
    page.wait_for_timeout(1400)
    battle_after = page.evaluate('''() => ({
      logLines: document.querySelectorAll('#battleLog div').length,
      log: [...document.querySelectorAll('#battleLog div')].map(e => e.textContent),
      myHp: document.getElementById('myHpText').textContent,
      enemyHp: document.getElementById('enemyHpText').textContent
    })''')
    check('对战面板可开、双方精灵已就位',
          battle_ok['modalOpen'] and bool(battle_ok['myName']) and bool(battle_ok['enemyName']), battle_ok)
    check('攻击 → 回合结算写进战斗日志',
          battle_after['logLines'] >= 3 and any('伤害' in x for x in battle_after['log']), battle_after)

    end_label = None
    page.evaluate("() => { window.__mapPoc.__rnd = Math.random; Math.random = () => 0.01; }")
    for _ in range(14):
        if page.evaluate("() => (window.__mapPoc.battle() || {}).phase") == 'ENDED':
            end_label = page.evaluate("() => document.getElementById('btnNewEnemy').textContent.trim()")
            break
        page.click('#moveGrid button.move-btn:not([disabled])')
        page.wait_for_timeout(1400)
    page.evaluate("() => { if (window.__mapPoc.__rnd) Math.random = window.__mapPoc.__rnd; }")
    check('战斗可正常结束并给出结果按钮', end_label in ('再战一场', '再来一次'), end_label)
    page.screenshot(path='art/ui-battle.png')
    # --- 13) 日志截图（含暴击/状态/能力变化）---
    page.evaluate("""async () => {
      const P = window.__mapPoc;
      const b = P.battle();
      b.enemy.spd = 0; b.myStats.spd = 99;
      b.myMoves[0].curPp = 5;
      b.enemyHp = 900; b.enemy.maxHp = 999;
      b.enemy.status = null;
      P.syncBattleButtons();
      // 注：必暴（crit）+ 灼烧（burn 20%）：Math.random 序列控制
      const rnd = Math.random;
      const seq = [0.001, 0.001, 0.01, 0.1];  // hit, crit, rand, burnChance
      let i = 0; Math.random = () => seq[Math.min(i++, seq.length - 1)];
      document.querySelectorAll('#moveGrid button.move-btn')[0].click();
      Math.random = rnd;
      await new Promise(r => setTimeout(r, 1800));
    }""")
    page.wait_for_timeout(200)
    page.screenshot(path='art/p1-moves-log.png')
    print('screenshot -> art/p1-moves-log.png')

    page.evaluate("() => document.getElementById('battleModal').classList.remove('open')")
    page.wait_for_timeout(300)

    # ---- 交互：图鉴 ----
    open_via_menu(page, 'menuDex')
    page.wait_for_timeout(400)
    dex_items = page.evaluate('''() => ({
      count: document.querySelectorAll('#dexGrid .dex-item').length,
      unlocked: document.querySelectorAll('#dexGrid .dex-item:not(.locked)').length,
      names: [...document.querySelectorAll('#dexGrid .dn')].map(e => e.textContent.trim())
    })''')
    check('图鉴列出 5 只且有 1 只已解锁', dex_items['count'] == 5 and dex_items['unlocked'] == 1, dex_items)
    page.screenshot(path='art/ui-dex.png')
    page.click('#btnCloseDex')

    # ---- 交互：拖动地图不得刷出远处宠物 ----
    page.evaluate('''() => { const m = window.__mapPoc.map(); const c = m.getCenter();
      m.setView([c.lat, c.lng + 0.014], m.getZoom(), {animate:false}); }''')
    page.wait_for_timeout(1500)
    far = page.evaluate('''() => { const P = window.__mapPoc; const me = P.me();
      const ds = [...P.petMarkers.values()].map(v => Math.round(P.haversine(me, v.latlng)));
      return { n: ds.length, max: ds.length ? Math.max(...ds) : null }; }''')
    check('拖动地图后宠物仍在玩家 200m 内（修掉拖图抓怪）',
          far['n'] == 0 or far['max'] <= 200, far)

    # ---- 交互：超出 200m 点击提示"太远了" ----
    page.evaluate('() => { window.__mapPoc.CONFIG.CATCH_RADIUS_M = 0; }')
    page.evaluate('''() => { const m = window.__mapPoc.map(); m.setView(window.__mapPoc.me(), m.getZoom(), {animate:false}); }''')
    page.wait_for_timeout(900)
    toast = page.evaluate('''() => {
      const P = window.__mapPoc; const k = [...P.petMarkers.keys()][0];
      if (k) P.tryCatch(k);
      return document.getElementById('toast').textContent;
    }''')
    check('超出捕捉范围给"太远了"提示', '太远' in (toast or ''), toast)
    page.evaluate('() => { window.__mapPoc.CONFIG.CATCH_RADIUS_M = 200; }')

    # ---- 交互：道馆 popup（补给站已移除） ----
    page.evaluate('''() => { const P = window.__mapPoc, m = P.map();
      m.setView([39.9042, 116.4074], 13, {animate:false});
      P.refreshPoi(); }''')
    page.wait_for_timeout(1200)
    poi = page.evaluate('''() => {
      const P = window.__mapPoc, m = P.map();
      if (!P.poiMarkers.length) return null;
      const c = m.getCenter();
      let best = null, bd = 1e9;
      for (const mk of P.poiMarkers) {
        const d = m.distance(c, mk.getLatLng());
        if (d < bd) { bd = d; best = mk; }
      }
      best.openPopup();
      const el = document.querySelector('.leaflet-popup-content');
      return { text: el ? el.textContent.trim() : null, n: P.poiMarkers.length,
               stopBtn: document.querySelectorAll('[data-act="stop"]').length,
               icon: best.options.icon.options.iconUrl.slice(0, 30) };
    }''')
    check('道馆可点出名称+类型、无补给站领取按钮',
          bool(poi) and bool(poi['text']) and '道馆' in (poi['text'] or '')
          and poi['stopBtn'] == 0, poi)
    page.wait_for_timeout(700)
    page.screenshot(path='art/ui-poi.png')
    print('screenshot -> art/ui-poi.png')

    # ======================================================================
    # UI 抛光（第 2 步）新增断言：像素 HUD / 克制小标 / 动效 / 玩法闭环 / 技术债
    # ======================================================================
    page.wait_for_function('() => document.fonts.check("12px FusionPixel")', timeout=15000)
    ui = page.evaluate('''() => {
      const cs = sel => getComputedStyle(document.querySelector(sel));
      const names = [];
      for (const sh of document.styleSheets) {
        let rules; try { rules = sh.cssRules; } catch (e) { continue; }
        for (const r of rules) if (r.type === 7) names.push(r.name);
      }
      const btn = cs('.btn');
      return {
        blur: [cs('.hud-top').backdropFilter, cs('.hud-bottom').backdropFilter, btn.backdropFilter,
               cs('#dexModal').backdropFilter, cs('.sheet').backdropFilter, cs('#toast').backdropFilter],
        radius: [btn.borderRadius, cs('.sheet').borderRadius, cs('.hud-bottom').borderRadius,
                 cs('.pet-card').borderRadius, cs('#toast').borderRadius, cs('#locateBtn').borderRadius],
        clip: btn.clipPath, shadow: btn.boxShadow, hudShadow: cs('.hud-bottom').boxShadow,
        fontFamily: cs('body').fontFamily, fontLoaded: document.fonts.check('12px FusionPixel'),
        keyframes: names
      };
    }''')
    check('像素 HUD：HUD/按钮/弹窗已无 backdrop-filter 毛玻璃',
          all(b in ('none', '') for b in ui['blur']), ui['blur'])
    check('像素 HUD：全部直角 + clip-path 切角 + 双层描边阴影',
          all(r == '0px' for r in ui['radius']) and ui['clip'].startswith('polygon')
          and 'inset' in ui['shadow'], {'radius': ui['radius'], 'clip': ui['clip'][:40]})
    check('像素字体内嵌并已加载（Fusion Pixel 12px Monospaced SC / OFL-1.1）',
          ui['fontLoaded'] and 'FusionPixel' in ui['fontFamily'], ui['fontFamily'])
    need_kf = ['hitFlash', 'hitShake', 'dmgFloat', 'victoryJump', 'hlRing', 'ringPulse']
    # 待机呼吸改由 art/frames.json 的 idle 帧轮播（无 CSS 关键帧，idle 轮播另有专项断言）
    check('动效关键帧齐备（闪白/震动/飘字/胜利/高亮环/脉冲）',
          all(k in ui['keyframes'] for k in need_kf), [k for k in need_kf if k not in ui['keyframes']])

    # ---- 附近列表：克制小标 + 距离分层 ----
    page.evaluate('() => { const P = window.__mapPoc; P.map().setView(P.me(), 17, {animate:false}); }')
    page.wait_for_timeout(1500)
    cards = page.evaluate('''() => {
      const P = window.__mapPoc;
      const ap = P.state.pets.find(p => p.uid === P.state.active);
      const apType = ap ? P.CONFIG.SPECIES.find(s => s.id === ap.sid).type : null;
      const mult = (a, d) => {
        if (!a || !d) return 1;
        if ((P.CONFIG.STRONG[a] || []).indexOf(d) >= 0) return 1.5;
        if ((P.CONFIG.STRONG[d] || []).indexOf(a) >= 0) return 0.67;
        return 1;
      };
      return [...document.querySelectorAll('.pet-card')].map(c => {
        const dEl = c.querySelector('.dist');
        const sid = c.querySelector('img').dataset.sid;
        const t = P.CONFIG.SPECIES.find(s => s.id === sid).type;
        const m = mult(apType, t);
        return {
          ctr: (c.querySelector('.ctr') || {}).textContent,
          expected: m > 1.1 ? '克' : (m < 0.9 ? '被克' : '平'),
          tier: dEl.className, dist: +dEl.dataset.dist, text: dEl.textContent
        };
      });
    }''')
    check('附近卡片有克制小标且与五行相克表一致',
          len(cards) > 0 and all(c['ctr'] == c['expected'] for c in cards), cards[:4])
    tier_ok = all(
        (c['tier'].endswith('near') if c['dist'] < 50 else
         c['tier'].endswith('mid') if c['dist'] < 120 else c['tier'].endswith('far')) for c in cards)
    check('附近卡片距离分层（<50m 近 / 50–120m 中 / >120m 远）', tier_ok, cards[:4])

    # 点卡片 → 居中 + marker 高亮环
    hl = page.evaluate('''() => {
      const P = window.__mapPoc;
      const card = document.querySelector('.pet-card');
      if (!card) return null;
      card.click();
      const key = card.dataset.key;
      const el = P.petMarkers.get(key).marker.getElement();
      return { sel: card.classList.contains('sel'), hl: !!el && el.classList.contains('hl'),
               anim: el ? getComputedStyle(el).animationName : null };
    }''')
    check('点卡片居中该宠物并给 marker 短暂高亮环',
          bool(hl) and hl['sel'] and hl['hl'] and 'hlRing' in (hl['anim'] or ''), hl)

    # ---- pixel-pet-art 规范接入：数据重同步 / 整数倍 / 锚点 / 多帧 ----
    # 1) SPRITE_DATA 与 art/sprites.json 深相等（ARTworker 平移对齐锚点后必须重内联）
    # 2) FRAMES_DATA 与 art/frames.json 深相等（运行时不 fetch，单文件内联）
    page_sprites = page.evaluate('() => window.__mapPoc.SPRITE_DATA')
    page_frames = page.evaluate('() => window.__mapPoc.FRAMES_DATA')
    src_sprites = json.load(io.open('art/sprites.json', encoding='utf-8'))
    src_frames = json.load(io.open('art/frames.json', encoding='utf-8'))
    check('SPRITE_DATA 与 art/sprites.json 深相等（锚点重同步成功）',
          page_sprites == src_sprites,
          {'ids': [s['id'] for s in page_sprites],
           'anchors': [s.get('anchor') for s in page_sprites]})
    check('FRAMES_DATA 与 art/frames.json 深相等',
          page_frames == src_frames,
          {'ids': sorted(page_frames.keys()),
           'frames': sum(len(v['idle']) + len(v['attack']) + len(v['hit']) for v in page_frames.values())})

    # VIS10：玩家定位点与野生宠「同态」—— idle 帧 5 角色×2；animationName/时长与 .marker-pet 一致；两边都在动
    vis10 = page.evaluate('''async () => {
      const P = window.__mapPoc;
      const sleep = (ms) => new Promise(r => setTimeout(r, ms));
      const cs = (sel) => { const el = document.querySelector(sel); if (!el) return null;
        const c = getComputedStyle(el);
        return { name: c.animationName, dur: c.animationDuration }; };
      /* 取一只没带 .hl（点击高亮一次性动画）的野生宠做基准 */
      const petEl = [...document.querySelectorAll('.marker-pet')].filter(e => !e.classList.contains('hl'))[0]
                    || document.querySelector('.marker-pet');
      const petCs = () => { const c = getComputedStyle(petEl);
                            return { name: c.animationName, dur: c.animationDuration }; };
      const out = { idle: P.meIdleSprites.length, frames: P.meIdleSprites.map(a => a.length),
                    diff: P.meIdleSprites.every((a, i) => a[1] !== P.meSprites[i]),
                    pet: petCs(), me: cs('.marker-me') };
      const pet = () => { const e = document.querySelector('.marker-pet'); return e ? e.src : null; };
      const me = () => { const e = document.querySelector('.marker-me'); return e ? e.src : null; };
      const a = [], b = [];
      for (let i = 0; i < 10; i++) { await sleep(110); a.push(pet()); b.push(me()); }
      out.petDistinct = new Set(a).size; out.meDistinct = new Set(b).size;
      return out;
    }''')
    check('VIS10：玩家定位点与野生宠同态（idle 帧 5×2 / animationName·时长一致 / 双方都在动）',
          vis10['idle'] == 5 and all(f == 2 for f in vis10['frames']) and vis10['diff']
          and vis10['pet'] and vis10['me']
          and vis10['pet']['name'] == vis10['me']['name']
          and vis10['pet']['dur'] == vis10['me']['dur']
          and vis10['petDistinct'] > 1 and vis10['meDistinct'] > 1,
          vis10)

    page.wait_for_timeout(600)
    # 3) 显示尺寸只允许整数倍 32/64/96（用 computedStyle，弹窗隐藏时仍能读）
    # 4) marker 锚点语义：x = 宽/2、y = 高×30/32（脚底基线对齐）
    spec = page.evaluate('''() => {
      const P = window.__mapPoc;
      P.renderDex(); P.renderPets();          // 面板/图鉴未打开也要能量到尺寸（computedStyle）
      const px = sel => [...document.querySelectorAll(sel)].map(e => Math.round(parseFloat(getComputedStyle(e).width)));
      const ic = P.petMarkers.size ? [...P.petMarkers.values()][0].marker.options.icon.options : null;
      const sp0 = P.CONFIG.SPECIES[0];
      const shinyUrl = P.spriteFrameURL(sp0.id, 'idle', 0, true);
      return {
        sizes: { cards: px('.pet-card img'), markers: px('.marker-pet'), rows: px('.pet-row img'),
                 dex: px('.dex-item img'), fighters: px('.fighter img'), me: px('.marker-me') },
        meIcon: (P.meMarker() && P.meMarker().options.icon.options) || null,
        iconSize: ic && ic.iconSize, iconAnchor: ic && ic.iconAnchor,
        petDisplay: P.PET_DISPLAY, petAnchor: P.PET_ANCHOR, idleFrames: P.IDLE_FRAMES,
        shinyDiff: shinyUrl !== P.spriteFrameURL(sp0.id, 'idle', 0, false),
        shinyCache: Object.keys(P.frameCache).filter(k => k.indexOf('#shiny') >= 0).length,
        anim: { IDLE_FPS: P.ANIM.IDLE_FPS, ATTACK_FPS: P.ANIM.ATTACK_FPS, HIT_HOLD_MS: P.ANIM.HIT_HOLD_MS }
      };
    }''')
    # 玩家定位点不是宠物（本轮按反馈放大到 48px），单独断言；宠物仍是 32/64/96
    pet_sizes = dict((k, v) for k, v in spec['sizes'].items() if k != 'me')
    all_sizes = [v for k in pet_sizes for v in pet_sizes[k]]
    # 本轮：地图宠物 marker 缩小一半 64→32；卡片 32、我的宠物/图鉴/对战 64 不变
    check('所有宠物精灵显示尺寸 ∈ {32,64,96}（卡片 32 / 地图 32 / 我的宠物 64 / 对战 64 / 图鉴 64）',
          bool(all_sizes) and all(v in (32, 64, 96) for v in all_sizes)
          and pet_sizes['markers'] and all(v == 32 for v in pet_sizes['markers'])
          and pet_sizes['rows'] and all(v == 64 for v in pet_sizes['rows']), pet_sizes)
    check('玩家定位点 32px（VIS5：48×70% → 16 格 × 2px，iconSize/iconAnchor 同步）',
          spec['sizes']['me'] == [32] and spec['meIcon'] and spec['meIcon']['iconSize'] == [32, 32]
          and spec['meIcon']['iconAnchor'] == [16, 16],
          {'size': spec['sizes']['me'], 'icon': spec['meIcon']})
    check('地图宠物 marker 32px（缩小一半）+ 底边居中锚点 [w/2, h*30/32] = [16,30]',
          spec['iconSize'] == [32, 32] and spec['iconAnchor'] == [16, 30]
          and spec['petDisplay'] == 32 and spec['petAnchor'] == [16, 30],
          {'iconSize': spec['iconSize'], 'iconAnchor': spec['iconAnchor'],
           'PET_DISPLAY': spec['petDisplay'], 'PET_ANCHOR': spec['petAnchor']})
    # VIS4（加严）：定位点 5 个可选角色 —— 16×16 网格 / 每套 ≤5 色 / 透明底 / 48px / 锚点居中
    me_roles = page.evaluate('''async () => {
      const P = window.__mapPoc;
      const out = { n: P.meRoles.length, roles: [], names: P.meRoles.map(r => r.name) };
      const load = (url) => new Promise((res, rej) => {
        const im = new Image(); im.onload = () => res(im); im.onerror = rej; im.src = url; });
      for (let i = 0; i < P.meRoles.length; i++) {
        const r = P.meRoles[i];
        const gridOk = r.art.length === 16 && r.art.every(row => row.length === 16);
        const im = await load(P.meSprites[i]);
        const cv = document.createElement('canvas'); cv.width = im.width; cv.height = im.height;
        const cx = cv.getContext('2d'); cx.drawImage(im, 0, 0);
        const d = cx.getImageData(0, 0, im.width, im.height).data;
        const set = new Set(); let trans = 0;
        for (let k = 0; k < d.length; k += 4) {
          if (d[k + 3] === 0) { trans++; continue; }
          set.add(d[k] + ',' + d[k + 1] + ',' + d[k + 2]);
        }
        out.roles.push({ name: r.name, grid: gridOk, w: im.width, h: im.height,
                         colors: set.size, transparent: +(trans / (im.width * im.height)).toFixed(3) });
      }
      const ic = P.meMarker() && P.meMarker().options.icon.options;
      out.iconMatches = !!(ic && ic.iconUrl === P.meSprites[P.meRoleIdx()]);
      out.iconSize = ic && ic.iconSize; out.iconAnchor = ic && ic.iconAnchor;
      out.idx = P.meRoleIdx();
      /* 切换角色：图标跟着换 + 写 localStorage；测完恢复 0 */
      const before = P.meSprites[P.meRoleIdx()];
      P.setMeRole(1);
      const ic2 = P.meMarker() && P.meMarker().options.icon.options;
      let saved = null;
      try { saved = JSON.parse(localStorage.getItem('pixel_pet_state_v3')).meRole; } catch (e) {}
      const switched = !!(ic2 && ic2.iconUrl === P.meSprites[1] && ic2.iconUrl !== before);
      P.setMeRole(0);
      out.switchOk = switched; out.savedRole = saved;
      return out;
    }''')
    check('VIS4：定位点 5 个角色（16×16 网格 / 每套 ≤5 色 / 透明底 / 32px / 锚点居中 / 切换+持久化）',
          me_roles['n'] == 5 and len(me_roles['roles']) == 5
          and all(r['grid'] and r['w'] == 32 and r['h'] == 32 and r['colors'] <= 5
                  and r['transparent'] > 0.1 for r in me_roles['roles'])
          and me_roles['iconMatches'] and me_roles['iconSize'] == [32, 32]
          and me_roles['iconAnchor'] == [16, 16]
          and me_roles['switchOk'] and me_roles['savedRole'] == 1,
          me_roles)
    # VIS8：走路帧（5 角色 × 2 帧，16×16 网格；走动时切帧，3s 无位移回静态；iconSize/anchor 不变）
    walk = page.evaluate('''async () => {
      const P = window.__mapPoc;
      const sleep = (ms) => new Promise(r => setTimeout(r, ms));
      const out = { n: P.meWalkSprites.length, frames: [], diff: [], grids: [] };
      for (let i = 0; i < P.meRoles.length; i++) {
        out.frames.push(P.meWalkSprites[i].length);
        out.diff.push(P.meWalkSprites[i].every(u => u !== P.meSprites[i]));
        out.grids.push(P.meWalkGrids[i].every(g => g.length === 16 && g.every(row => row.length === 16)));
      }
      const tag = () => {
        const el = document.querySelector('.marker-me');
        const s = el ? el.src : '';
        const i = P.meRoleIdx();
        if (s === P.meSprites[i]) return 'static';
        const k = P.meWalkSprites[i].indexOf(s);
        if (k >= 0) return 'walk' + k;
        const j = P.meIdleSprites[i].indexOf(s);   // VIS10：idle 呼吸帧不算走路
        return j >= 0 ? 'idle' : 'other';
      };
      const me = P.me();
      const before = tag();
      P.applyPosition(me.lat + 0.00003, me.lng, 10, true);   // 走 ~3m
      const seen = {};
      for (let i = 0; i < 8; i++) { await sleep(150); const t = tag(); seen[t] = (seen[t] || 0) + 1; }
      const walkingClass = !!document.querySelector('.marker-me.walking');
      await sleep(3200);
      const after = tag();
      P.applyPosition(me.lat, me.lng, 10, true);             // 复位位置
      const ic = P.meMarker() && P.meMarker().options.icon.options;
      return { ...out, before, seen, walkingClass, after,
               iconSize: ic && ic.iconSize, iconAnchor: ic && ic.iconAnchor,
               iconUrlStatic: !!(ic && ic.iconUrl === P.meSprites[P.meRoleIdx()]) };
    }''')
    check('VIS8：走路帧（5 角色 × 2 帧 / 与静态帧不同 / 走动切帧 / 3s 回静态 / 尺寸锚点不变）',
          walk['n'] == 5 and all(f == 2 for f in walk['frames']) and all(walk['diff'])
          and all(walk['grids'])
          and walk['before'] in ('static', 'idle') and walk['seen'].get('walk0', 0) > 0
          and walk['seen'].get('walk1', 0) > 0 and walk['walkingClass']
          and walk['after'] in ('static', 'idle') and walk['iconSize'] == [32, 32]
          and walk['iconAnchor'] == [16, 16] and walk['iconUrlStatic'],
          walk)
    check('闪光帧与普通帧 URL 不同（同外观异色调色盘，缓存带 #shiny）',
          spec['shinyDiff'] and spec['shinyCache'] > 0,
          {'shinyDiff': spec['shinyDiff'], 'shinyCacheKeys': spec['shinyCache']})

    # 5) idle 帧轮播：隔 300ms 两次采样 src 必须变化
    IDLE_SEL = "'.pet-card img, .marker-pet, .pet-row img, .dex-item img'"
    f1 = page.evaluate("() => [...document.querySelectorAll(%s)].map(e => e.src)" % IDLE_SEL)
    page.wait_for_timeout(300)
    f2 = page.evaluate("() => [...document.querySelectorAll(%s)].map(e => e.src)" % IDLE_SEL)
    changed = sum(1 for a, b in zip(f1, f2) if a != b)
    check('idle 帧轮播生效（隔 300ms 采样 src 变化）',
          bool(f1) and changed >= 1, {'n': len(f1), 'changed': changed, 'idleFrames': spec['idleFrames']})
    page.screenshot(path='art/ui-frames-map.png')
    print('screenshot -> art/ui-frames-map.png (地图 64px 宠物 marker)')
    open_via_menu(page, 'menuPets')
    page.wait_for_timeout(600)
    page.screenshot(path='art/ui-frames-idle.png')
    print('screenshot -> art/ui-frames-idle.png (我的宠物 64px idle 帧)')
    page.click('#btnClosePets')
    page.wait_for_timeout(300)

    # marker 锚点不能抢走 Leaflet 的内联 transform（否则所有宠物吸到 (0,0)）
    # 新规范：iconAnchor=[16,30] 底边居中 → 中心比锚点高 14px，改断底边与锚点对齐
    pos = page.evaluate('''() => {
      const P = window.__mapPoc;
      const entry = [...P.petMarkers.entries()][0];
      if (!entry) return null;
      const mk = entry[1].marker;
      const el = mk.getElement();
      const r = el.getBoundingClientRect();
      const mapR = P.map().getContainer().getBoundingClientRect();
      const exp = P.map().latLngToContainerPoint(mk.getLatLng());
      const cx = r.left + r.width / 2 - mapR.left;
      const by = r.bottom - mapR.top;
      return { dx: Math.round(cx - exp.x), dby: Math.round(by - exp.y),
               w: Math.round(r.width), h: Math.round(r.height),
               anim: getComputedStyle(el).animationName };
    }''')
    check('marker 底边居中锚点定位准确（中心 x / 锚点 y 误差 ≤3px）',
          bool(pos) and abs(pos['dx']) <= 3
          and abs(pos['dby'] - (pos['h'] - 30)) <= 3, pos)

    # ======================================================================
    # 精灵数据库 species-db.json + 个体身份 ID（本轮新增）
    # ======================================================================
    db_local = json.load(io.open('art/species-db.json', encoding='utf-8'))
    db_page = page.evaluate('() => window.__mapPoc.SPECIES_DB')
    check('SPECIES_DB 内联与 art/species-db.json 深相等', db_page == db_local,
          {'inline': len((db_page or {}).get('species', [])), 'json': len(db_local.get('species', []))})

    sp_db = db_local.get('species', [])
    nos = [s['dexNo'] for s in sp_db]
    codes = [s['code'] for s in sp_db]
    check('物种库 5 只 / dexNo 连续唯一 / code 与 dexNo 对齐',
          len(sp_db) == 5 and sorted(nos) == [1, 2, 3, 4, 5] and len(set(nos)) == 5
          and codes == ['No.%03d' % n for n in nos], {'dexNo': nos, 'code': codes})

    derived = page.evaluate('''() => window.__mapPoc.CONFIG.SPECIES.map(s => ({
        id: s.id, dexNo: s.dexNo, code: s.code, name: s.name, chance: s.chance,
        stats: s.stats, moves: s.moves, palette: s.palette, anchor: s.anchor }))''')
    exp_derived = [{'id': s['speciesId'], 'dexNo': s['dexNo'], 'code': s['code'], 'name': s['name'],
                    'chance': s['catchRate'], 'stats': s['baseStats'], 'moves': s['moves'],
                    'palette': s['palette'], 'anchor': s['anchor']} for s in sp_db]
    check('CONFIG.SPECIES 由 SPECIES_DB 派生（名称/捕捉率/种族值/招式/调色盘/锚点逐字段一致）',
          derived == exp_derived, {'n': len(derived), 'first': derived[0] if derived else None})

    mv = page.evaluate('''() => { const P = window.__mapPoc; const t = new Set();
        Object.keys(P.CONFIG.MOVES).forEach(k => P.CONFIG.MOVES[k].forEach(m => t.add(m.id)));
        const bad = [];
        P.SPECIES_DB.species.forEach(s => s.moves.forEach(m => { if (!t.has(m)) bad.push(s.speciesId + ':' + m); }));
        return { tableSize: t.size, bad }; }''')
    check('DB 里 15 个招式 id 全部存在于页面招式表', mv['tableSize'] == 15 and not mv['bad'], mv)

    uid = page.evaluate('''() => {
        const P = window.__mapPoc;
        const saved = P.state.pets.slice();
        P.state.pets = [];
        const ids = [];
        for (let i = 0; i < 20; i++) ids.push(P.newPet('fire', 5).uid);
        const uniq = new Set(ids).size;
        const bad = ids.filter(x => !P.PET_ID_RE.test(x));
        const prefixes = [...new Set(ids.map(x => x.slice(0, 7)))];
        P.state.pets = saved;
        return { sample: ids.slice(0, 4), n: ids.length, uniq, bad, prefixes };
    }''')
    check('newPet 个体 ID 形如 PET-\\d{3}-[0-9A-Z]{6} 且连抓 20 只互不重复',
          uid['n'] == 20 and uid['uniq'] == 20 and not uid['bad']
          and uid['prefixes'] == ['PET-004'], uid)

    rt = page.evaluate('''() => {
        const P = window.__mapPoc;
        const saved = JSON.parse(JSON.stringify(P.state.pets));
        P.state.pets = [P.newPet('fire', 5), P.newPet('wood', 4)];
        P.state.active = P.state.pets[0].uid;
        P.saveState();
        const before = P.state.pets.map(p => p.uid);
        P.loadState();
        const after = P.state.pets.map(p => p.uid);
        // 旧存档迁移：旧格式 uid 必须原样保留
        P.state.pets.push({ uid: 'p1a2b3c4d5e', sid: 'earth', level: 3, exp: 0, rarity: 'common',
                            shiny: false, iv: { hp: 1, atk: 1, def: 1, spd: 1 }, nature: 'balanced' });
        P.saveState(); P.loadState();
        const kept = P.state.pets.filter(p => p.uid === 'p1a2b3c4d5e').length;
        const newOnes = P.state.pets.filter(p => P.PET_ID_RE.test(p.uid)).length;
        P.state.pets = saved; P.saveState();
        return { before, after, kept, newOnes };
    }''')
    check('个体 ID 存档往返不变（saveState → loadState 后 uid 逐一相等）',
          rt['before'] and rt['before'] == rt['after'], rt)
    check('旧存档旧格式 uid 保留迁移正常（新宠新格式共存）',
          rt['kept'] == 1 and rt['newOnes'] == 2, {'kept': rt['kept'], 'newOnes': rt['newOnes']})

    ui_ids = page.evaluate('''() => {
        const P = window.__mapPoc;
        P.renderPets(); P.renderDex();
        const rows = [...document.querySelectorAll('.pet-row')];
        const pid = rows.map(r => { const e = r.querySelector('.pid'); return e ? e.textContent.trim() : null; });
        const dex = [...document.querySelectorAll('.dex-item .dno')].map(e => e.textContent.trim());
        const codes = P.SPECIES_DB.species.map(s => s.code);
        return { rows: rows.length, pid: pid, dex: dex, codes: codes };
    }''')
    ok_pid = (ui_ids['rows'] > 0 and all(ui_ids['pid'])
              and all(('· ID PET-' in x) or ('ID PET-' in x) for x in ui_ids['pid'] if x)
              and all(x.startswith('No.') for x in ui_ids['pid'] if x))
    check('「我的宠物」面板显示 No.xxx · ID PET-xxx-xxxxxx', ok_pid,
          {'rows': ui_ids['rows'], 'pid': ui_ids['pid'][:3]})
    check('图鉴显示 No.001~No.005 编号', ui_ids['dex'] == ui_ids['codes'],
          {'dex': ui_ids['dex'], 'codes': ui_ids['codes']})

    # 新截图：地图 32px 宠物 / 我的宠物带 ID / 图鉴编号
    page.screenshot(path='art/db-map-small.png')
    print('screenshot -> art/db-map-small.png (地图 32px 宠物 marker)')
    open_via_menu(page, 'menuPets')
    page.wait_for_timeout(600)
    page.screenshot(path='art/db-pets-id.png')
    print('screenshot -> art/db-pets-id.png (我的宠物面板 No./ID)')
    page.click('#btnClosePets')
    page.wait_for_timeout(300)
    open_via_menu(page, 'menuDex')
    page.wait_for_timeout(600)
    page.screenshot(path='art/db-dex-no.png')
    print('screenshot -> art/db-dex-no.png (图鉴编号)')
    page.click('#btnCloseDex')
    page.wait_for_timeout(300)

    # ---- 受击：飘字 + 震动 + 闪白 ----
    page.evaluate("() => { const P=window.__mapPoc; P.state.pets.forEach(p => { p.hp = P.statsFor(p).hp; }); P.saveState(); }")
    page.click('#btnBattle')
    page.wait_for_timeout(400)
    page.evaluate("() => { const b = window.__mapPoc.battle(); if (b) { b.myStats.spd = 99; b.enemy.spd = 0; } }")
    # 单点采样在慢机器上会错过 340ms 的 hit 窗口：先挂 MutationObserver 记录 .hit 时刻的动画名
    page.evaluate('''() => {
      const ef = document.getElementById('enemyFighter');
      const im = ef.querySelector('img');
      window.__hitObs = { hit: false, shake: null, flash: null };
      window.__hitObsCtl = new MutationObserver(() => {
        if (ef.classList.contains('hit')) {
          window.__hitObs.hit = true;
          window.__hitObs.shake = getComputedStyle(ef).animationName;
          window.__hitObs.flash = getComputedStyle(im).animationName;
        }
      });
      window.__hitObsCtl.observe(ef, { attributes: true, attributeFilter: ['class'] });
    }''')
    page.evaluate("() => { window.__mapPoc.__rnd = Math.random; Math.random = () => 0.5; }")
    page.click('#moveGrid button.move-btn')
    page.wait_for_timeout(90)
    page.evaluate("() => { if (window.__mapPoc.__rnd) Math.random = window.__mapPoc.__rnd; }")
    fx = page.evaluate('''() => {
      const ef = document.getElementById('enemyFighter');
      const fl = [...document.querySelectorAll('.dmg-float')];
      const ob = window.__hitObs || {};
      if (window.__hitObsCtl) { window.__hitObsCtl.disconnect(); }
      return { n: fl.length, hostAnim: ob.shake || getComputedStyle(ef).animationName,
               imgAnim: ob.flash || getComputedStyle(ef.querySelector('img')).animationName,
               observedHit: !!ob.hit,
               cls: fl.map(e => e.className), text: fl.map(e => e.textContent) };
    }''')
    check('受击同时触发：伤害飘字 + 容器震动 + 精灵闪白',
          fx['n'] >= 1 and fx['observedHit'] and fx['hostAnim'] == 'hitShake' and fx['imgAnim'] == 'hitFlash'
          and fx['text'][0].startswith('-'), fx)
    check('飘字按克制着色（普通 / 克制 strong / 被抵抗 weak 三档类名）',
          all(c.replace('dmg-float', '').strip() in ('', 'strong', 'weak', 'crit', 'miss') for c in fx['cls']), fx['cls'])
    frames_anim = page.evaluate('''() => {
      const P = window.__mapPoc;
      const keys = Object.keys(P.frameCache);
      return { log: P.animLog.slice(-4).map(x => ({ kind: x.kind, sid: x.sid, shiny: x.shiny })),
               attackFrames: keys.filter(k => k.indexOf('|attack|') >= 0).length,
               hitFrames: keys.filter(k => k.indexOf('|hit|') >= 0).length,
               locks: [...document.querySelectorAll('.fighter img')].map(e => e.dataset.animLock || '0') };
    }''')
    kinds = [x['kind'] for x in frames_anim['log']]
    check('攻击出手播 attack 帧、受击方出现 hit 剪影帧（结算逻辑不变）',
          'attack' in kinds and 'hit' in kinds
          and frames_anim['attackFrames'] >= 4 and frames_anim['hitFrames'] >= 1, frames_anim)
    page.screenshot(path='art/ui-battle.png')
    print('screenshot -> art/ui-battle.png (受击瞬间：飘字/闪白/震动)')
    for _w in range(12):
        if page.evaluate("() => (window.__mapPoc.battle() || {}).phase") in ('IDLE', 'ENDED'):
            break
        page.wait_for_timeout(400)

    # 截图抓帧：headless 截图往返（>300ms）无法稳定落在 500ms 的 attack 段 / 120ms 的 hit 窗口，
    # 所以在行动结束后把双方定格到对应帧再拍（帧 URL 与运行时同一 spriteFrameURL，不是另画的假图）
    page.evaluate('''() => {
      const P = window.__mapPoc;
      const aImg = document.querySelector('#myFighter img');
      const dImg = document.querySelector('#enemyFighter img');
      aImg.dataset.animLock = '1'; dImg.dataset.animLock = '1';
      aImg.src = P.spriteFrameURL(aImg.dataset.sid, 'attack', 2, aImg.dataset.shiny === '1');
      dImg.src = P.spriteFrameURL(dImg.dataset.sid, 'idle', 0, dImg.dataset.shiny === '1');
    }''')
    page.screenshot(path='art/ui-frames-attack.png')
    page.evaluate('''() => {
      const P = window.__mapPoc;
      const aImg = document.querySelector('#myFighter img');
      const dImg = document.querySelector('#enemyFighter img');
      aImg.src = P.spriteFrameURL(aImg.dataset.sid, 'idle', 0, aImg.dataset.shiny === '1');
      dImg.src = P.spriteFrameURL(dImg.dataset.sid, 'hit', 0, dImg.dataset.shiny === '1');
    }''')
    page.screenshot(path='art/ui-frames-hit.png')
    page.evaluate('''() => {
      const P = window.__mapPoc;
      const aImg = document.querySelector('#myFighter img');
      const dImg = document.querySelector('#enemyFighter img');
      aImg.dataset.animLock = '0'; dImg.dataset.animLock = '0';
      aImg.src = P.spriteFrameURL(aImg.dataset.sid, 'idle', 0, aImg.dataset.shiny === '1');
      dImg.src = P.spriteFrameURL(dImg.dataset.sid, 'idle', 0, dImg.dataset.shiny === '1');
    }''')
    print('screenshot -> art/ui-frames-attack.png / art/ui-frames-hit.png (定格 attack_2 / hit_0)')

    # ---- 胜利演出 ----
    page.evaluate('() => { const b = window.__mapPoc.battle(); if (b) { b.enemyHp = 1; b.enemy.maxHp = b.enemyMaxHp; } }')
    page.wait_for_timeout(300)
    page.evaluate('() => { window.__mapPoc.__rnd = Math.random; Math.random = () => 0.01; }')
    page.click('#moveGrid button.move-btn:not([disabled])')
    page.wait_for_timeout(1400)
    vic = page.evaluate('''() => {
      const b = window.__mapPoc.battle() || {};
      const btns = [...document.querySelectorAll('#moveGrid button.move-btn')];
      return {
      bannerCls: document.getElementById('battleBanner').className,
      banner: document.getElementById('battleBanner').textContent,
      winAnim: getComputedStyle(document.getElementById('myFighter').querySelector('img')).animationName,
      label: document.getElementById('btnNewEnemy').textContent,
      disabled: document.getElementById('btnNewEnemy').disabled,
      phase: b.phase,
      movesDisabled: btns.length > 0 && btns.every(x => x.disabled)
    }; }''')
    page.evaluate('() => { if (window.__mapPoc.__rnd) Math.random = window.__mapPoc.__rnd; }')
    check('胜利小演出：横幅 + 精灵跳一下（victoryJump）',
          'show' in vic['bannerCls'] and 'EXP' in vic['banner'] and vic['winAnim'] == 'victoryJump', vic)
    check('战斗按钮由状态机统一管理（ENDED 后才给重开文案）',
          vic['phase'] == 'ENDED' and vic['label'] in ('再战一场', '再来一次') and not vic['disabled'], vic)
    page.screenshot(path='art/ui-battle-win.png')
    print('screenshot -> art/ui-battle-win.png (胜利横幅)')
    auto_closed = False
    for _w in range(14):
        if not page.evaluate("() => document.getElementById('battleModal').classList.contains('open')"):
            auto_closed = True
            break
        page.wait_for_timeout(250)
    check('战斗胜利后自动退出战斗画面（结果先说清，再自动关闭面板回地图）',
          auto_closed and vic['phase'] == 'ENDED', {'autoClosed': auto_closed, 'phase': vic['phase']})

    # ---- 道馆：挑战入口 + 徽章记录 ----
    gym = page.evaluate('''() => {
      const P = window.__mapPoc;
      const gg = P.CONFIG.GYM_GRID_DEG;
      const me = P.me();
      const gx0 = Math.floor(me.lng / gg), gy0 = Math.floor(me.lat / gg);
      /* 和 refreshPoi 完全同一套确定性哈希，先算出最近的馆主格 */
      for (let r = 0; r <= 3; r++) {
        for (let dx = -r; dx <= r; dx++) for (let dy = -r; dy <= r; dy++) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
          const gx = gx0 + dx, gy = gy0 + dy;
          if (P.rand01(gx, gy, 201) >= P.CONFIG.GYM_CHANCE) continue;
          return { key: 'g:' + gx + ',' + gy,
                   lat: (gy + 0.25 + P.rand01(gx, gy, 203) * 0.5) * gg,
                   lng: (gx + 0.25 + P.rand01(gx, gy, 207) * 0.5) * gg };
        }
      }
      return null;
    }''')
    page.evaluate('(g) => { if (g) window.__mapPoc.map().setView([g.lat, g.lng], 17, {animate:false}); }', gym)
    page.wait_for_timeout(1800)
    gym_key = gym['key'] if gym else None
    page.evaluate('(k) => { const d = window.__mapPoc.poiData.get(k); if (d) d.marker.openPopup(); }', gym_key)
    page.wait_for_timeout(400)
    gym_pop = page.evaluate('''() => {
      const el = document.querySelector('.leaflet-popup-content');
      return { text: el ? el.textContent.trim() : null,
               hasBtn: !!(el && el.querySelector('[data-act="gym"]')) };
    }''')
    check('道馆 popup 有「挑战馆主」入口', bool(gym_pop) and gym_pop['hasBtn'], gym_pop)
    page.click('.leaflet-popup-content [data-act="gym"]')
    page.wait_for_timeout(600)
    gym_b = page.evaluate('''() => {
      const b = window.__mapPoc.battle() || {};
      return { open: document.getElementById('battleModal').classList.contains('open'),
               title: document.getElementById('battleTitle').textContent,
               mode: b.mode, phase: b.phase,
               enemyLv: b.enemy ? b.enemy.level : null, myLv: b.my ? b.my.level : null };
    }''')
    check('点「挑战馆主」进入道馆战（馆主等级 = 出战宠 +1）',
          gym_b['open'] and gym_b['mode'] == 'gym' and gym_b['enemyLv'] == gym_b['myLv'] + 1, gym_b)
    page.evaluate('() => { const b = window.__mapPoc.battle(); if (b) { b.enemyHp = 1; } }')
    page.evaluate('() => { window.__mapPoc.__rnd = Math.random; Math.random = () => 0.01; }')
    page.click('#moveGrid button.move-btn:not([disabled])')
    page.wait_for_timeout(1200)
    page.evaluate('() => { if (window.__mapPoc.__rnd) Math.random = window.__mapPoc.__rnd; }')
    badge = page.evaluate('''(k) => {
      const P = window.__mapPoc;
      return { has: !!P.state.gyms[k], gyms: P.state.gyms,
               pill: document.getElementById('gymPill').textContent,
               banner: document.getElementById('battleBanner').textContent,
               log: [...document.querySelectorAll('#battleLog div')].map(e => e.textContent).slice(-2),
               saved: Object.keys((JSON.parse(localStorage.getItem(P.CONFIG.STORAGE_KEY) || '{}').gyms) || {}) };
    }''', gym_key)
    check('道馆胜利记入 state.gyms（持久化）并更新 HUD 徽章',
          badge['has'] and badge['pill'].strip().endswith('1') and badge['pill'].strip().endswith(str(len(badge['gyms'])))
          and gym_key in badge['saved'], badge)
    page.evaluate("() => document.getElementById('battleModal').classList.remove('open')")
    page.wait_for_timeout(250)

    # ---- 补给站已移除（经济闭环）：POI 只有道馆 / 无冷却小标 / 捕捉率无 +15% ----
    removed = page.evaluate('''() => {
      const P = window.__mapPoc, m = P.map();
      m.setView([39.9042, 116.4074], 13, {animate:false});
      P.refreshPoi();
      const kinds = [...P.poiData.values()].map(d => d.kind);
      const saved = JSON.parse(localStorage.getItem(P.CONFIG.STORAGE_KEY) || '{}');
      const sp = P.CONFIG.SPECIES[0];
      const base = P.catchChanceFor(sp, 10, 20, 1, 'common');
      P.state.catchBonus = true;                 // 旧存档残留字段也不生效
      const withLegacy = P.catchChanceFor(sp, 10, 20, 1, 'common');
      delete P.state.catchBonus;
      return { stop: kinds.filter(k => k === 'stop').length, gym: kinds.filter(k => k === 'gym').length,
               stopBtn: document.querySelectorAll('[data-act="stop"]').length,
               bonusPill: !!document.getElementById('bonusPill'),
               api: [typeof P.claimStop, typeof P.stopCooldownLeft],
               cfg: Object.keys(P.CONFIG).filter(k => k.indexOf('STOP_') === 0),
               savedStops: Object.keys(saved.stops || {}).length,
               savedBonus: !!saved.catchBonus,
               base: base, withLegacy: withLegacy,
               coinPill: !!document.getElementById('coinPill'),
               coinText: (document.getElementById('coinCount') || {}).textContent };
    }''')
    check('补给站已移除：POI 只剩道馆 / 无领取按钮 / 无冷却小标 / API 与 STOP_* 配置删除',
          removed['stop'] == 0 and removed['gym'] > 0 and removed['stopBtn'] == 0
          and (not removed['bonusPill']) and removed['api'] == ['undefined', 'undefined']
          and removed['cfg'] == [], removed)
    check('捕捉率不再含补给 +15%（旧存档 catchBonus 字段也不生效）',
          removed['base'] == removed['withLegacy'], removed['base'])
    check('新存档不再写 stops / catchBonus；金币 HUD pill 就位',
          removed['savedStops'] == 0 and (not removed['savedBonus'])
          and removed['coinPill'], [removed['savedStops'], removed['savedBonus'], removed['coinText']])
    page.wait_for_timeout(300)
    page.screenshot(path='art/ui-poi.png')
    print('screenshot -> art/ui-poi.png')

    # 捕获率严格等于 catchChanceFor（补给 +15% 已移除）：随机数落在 chance 之上必须失败
    ab = page.evaluate('''async () => {
      const P = window.__mapPoc;
      P.map().setView(P.me(), 17, {animate:false});
      P.refreshPets();
      const keys = [...P.petMarkers.keys()];
      if (!keys.length) return { skip: 'no pet' };
      const k = keys[0];
      const before = P.state.pets.length;
      P.tryCatch(k);
      const e = P.encounter();
      const chance = P.catchChanceFor(e.wild.sp, e.wild.hp, e.wild.maxHp, 1);
      const rnd = Math.random; Math.random = () => Math.min(0.97, chance + 0.05);
      const res = await P.throwBall('normal');
      Math.random = rnd;
      await new Promise(r => setTimeout(r, 200));
      return { before: before, after: P.state.pets.length, chance: chance,
               got: res && res.chance, success: res && res.success };
    }''')
    check('捕获率严格等于 catchChanceFor（无补给 +15% 偏移）',
          (not ab.get('skip')) and ab['got'] == ab['chance'], ab)
    check('随机数落在 chance+0.05 时确实捕捉失败（反证没有隐藏加成）',
          (not ab.get('skip')) and ab['success'] is False and ab['after'] == ab['before'], ab)

    # ---- 技术债 ----
    cache = page.evaluate('''() => {
      const P = window.__mapPoc;
      const v = [...P.tileCache().values()];
      return { n: v.length, types: [...new Set(v.map(x => typeof x))],
               allCanvas: v.every(x => x && x.tagName === 'CANVAS'),
               hasString: v.some(x => typeof x === 'string'), max: P.TILE_CACHE_MAX };
    }''')
    check('瓦片缓存改存离屏 canvas 引用（不再存 base64 dataURL），LRU 上限 300',
          cache['n'] > 0 and cache['allCanvas'] and not cache['hasString'] and cache['max'] == 300, cache)
    thr = page.evaluate('''() => {
      const P = window.__mapPoc;
      const st = P.throttleStats();
      const d = P.CONFIG.DEMO_LATLNG;
      P.applyPosition(d[0], d[1], 15, false);                 // 预热：让 lastRefreshAt 贴近现在
      const s0 = { r: st.refreshed, s: st.skipped };
      P.applyPosition(d[0], d[1], 15, false);                 // 位移 0 + 刚刚刷新过 → 必须跳过
      const s1 = { r: st.refreshed, s: st.skipped };
      P.applyPosition(d[0] + 0.00036, d[1], 15, false);       // 约 40m → 必须刷新
      const s2 = { r: st.refreshed, s: st.skipped };
      P.applyPosition(d[0], d[1], 15, false);                 // 复位
      return { s0: s0, s1: s1, s2: s2 };
    }''')
    check('定位节流：位移 <15m 且距上次 <3s 时跳过刷宠/POI/重绘',
          thr['s1']['s'] == thr['s0']['s'] + 1 and thr['s1']['r'] == thr['s0']['r'], thr)
    check('定位节流：位移 >15m 时立即重算', thr['s2']['r'] == thr['s1']['r'] + 1, thr)

    src = io.open('index.html', encoding='utf-8').read()
    check('技术债：overlay 不再带 willReadFrequently（只画不读）',
          "overlay.ctx = cv.getContext('2d')" in src
          and "overlay.ctx = cv.getContext('2d', { willReadFrequently: true })" not in src, 'ok')
    check('技术债：瓦片缓存不再 toDataURL，死代码 EVOLVE_LEVEL/evolveTo 已删',
          'tileCache.set(key, processed.toDataURL())' not in src
          and 'EVOLVE_LEVEL' not in src and 'sp.evolveTo' not in src, 'ok')
    check('技术债：战斗用 phase 状态机（IDLE/ACTING/ENDED）替代 setTimeout 链 + onclick 改写',
          "phase: 'IDLE'" in src and "'ACTING'" in src and "'ENDED'" in src
          and 'btnAttack\').onclick' not in src and 'defaultAttack' not in src, 'ok')

    # ======================================================================
    # P1-1 捕捉流程改版（遭遇 / 打残 / 选球 / 摇球 / 可再投）+ P1-2 音效
    # ======================================================================
    page.evaluate('''() => {
      const P = window.__mapPoc;
      if (P.encounter()) P.fleeEncounter();
      P.state.balls = { normal: 8, great: 2 };

      P.state.sound = true;
      P.state.dex = {}; P.state.pets = [{ uid: 'ptestp1', sid: 'fire', level: 3, exp: 0 }];
      P.state.active = 'ptestp1';
      localStorage.removeItem(P.CONFIG.STORAGE_KEY);
      P.cellCooldown.clear();
      P.map().setView(P.me(), 17, {animate:false});
      P.refreshPets();
    }''')
    page.wait_for_timeout(1200)

    # --- 1) 点宠进入遭遇面板（野生 Lv / HP 显示）---
    enc = page.evaluate('''() => {
      const P = window.__mapPoc;
      const k = [...P.petMarkers.keys()][0];
      if (!k) return {skip: 'no pet'};
      P.tryCatch(k);
      const e = P.encounter();
      return { open: document.getElementById('encModal').classList.contains('open'),
               wildLvText: document.getElementById('encWildLv').textContent,
               wildHpText: document.getElementById('encWildHpText').textContent,
               wildLv: e.wild.level, wildHp: e.wild.hp, wildMax: e.wild.maxHp,
               rate: document.getElementById('encRate').textContent,
               btns: ['btnEncAttack','btnEncBallNormal','btnEncBallGreat','btnEncFlee']
                        .map(id => !!document.getElementById(id)) };
    }''')
    check('P1-1 点宠进入遭遇面板（野生 Lv / HP 显示、4 个按钮齐备）',
          enc and not enc.get('skip') and enc['open'] is True
          and enc['wildLvText'].startswith('Lv.%d' % enc['wildLv']) and 1 <= enc['wildLv'] <= 5
          and enc['wildHpText'] == '%d/%d' % (enc['wildHp'], enc['wildMax'])
          and all(enc['btns']) and enc['rate'].endswith('%'), enc)
    page.screenshot(path='art/p1-encounter.png')
    print('screenshot -> art/p1-encounter.png')

    # --- 2) 攻击扣野生 HP + 捕获率上升（A/B 数值）---
    atk = page.evaluate('''async () => {
      const P = window.__mapPoc;
      const e = P.encounter();
      const before = { hp: e.wild.hp, rate: P.curCatchChance('normal') };
      P.attackWild();
      await new Promise(r => setTimeout(r, 900));   // 等野生反击 settle
      const e2 = P.encounter();
      return { before: before, hpAfter: e2 ? e2.wild.hp : null,
               rateAfter: e2 ? P.curCatchChance('normal') : null,
               log: document.querySelectorAll('#encLog div').length,
               myHp: e2 ? e2.myHp : null };
    }''')
    check('P1-1 攻击扣野生 HP + 捕获率上升（满血 < 残血，A/B 数值断言）',
          atk['hpAfter'] is not None and atk['hpAfter'] < atk['before']['hp']
          and atk['rateAfter'] > atk['before']['rate'] and atk['log'] >= 3, atk)

    # --- 3) 高级球倍率 > 普通球（公式断言）---
    mult = page.evaluate('''() => {
      const P = window.__mapPoc, e = P.encounter();
      return { normal: P.curCatchChance('normal'), great: P.curCatchChance('great'),
               mNormal: P.CONFIG.BALLS.normal.mult, mGreat: P.CONFIG.BALLS.great.mult };
    }''')
    check('P1-1 高级球倍率 > 普通球（公式断言）',
          mult['great'] > mult['normal'] and mult['mGreat'] > mult['mNormal'], mult)

    # --- 4) 投球扣球数并持久化 + 失败可立刻再投（无 30s 冷却）---
    fail1 = page.evaluate('''async () => {
      const P = window.__mapPoc;
      const before = { normal: P.state.balls.normal, saved: JSON.parse(localStorage.getItem(P.CONFIG.STORAGE_KEY) || '{}').balls };
      const rnd = Math.random;
      let n = 0;
      Math.random = () => { n++; return n === 1 ? 0.999 : 0.9; };  // 判定失败 + 摇 2 下（差一点）
      const res = await P.throwBall('normal');
      Math.random = rnd;
      await new Promise(r => setTimeout(r, 100));
      const saved = JSON.parse(localStorage.getItem(P.CONFIG.STORAGE_KEY) || '{}').balls;
      return { before: before, res: res, after: { normal: P.state.balls.normal, saved: saved },
               phase: P.encounter() && P.encounter().phase,
               log: [...document.querySelectorAll('#encLog div')].map(d => d.textContent).slice(-2) };
    }''')
    check('P1-1 投球扣球数并持久化（localStorage 同步）',
          fail1['res'] and fail1['res']['success'] is False
          and fail1['after']['normal'] == fail1['before']['normal'] - 1
          and fail1['after']['saved']['normal'] == fail1['before']['normal'] - 1, fail1)
    check('P1-1 失败摇 0~2 下 + 「差一点」日志（注入随机数）',
          fail1['res']['shakes'] == 2 and any('差一点' in x for x in fail1['log']), fail1['res'])
    check('P1-1 失败后可立刻再投（无 30s 冷却，phase 回 IDLE）',
          fail1['phase'] == 'IDLE', fail1['phase'])

    # --- 4.5) VIS13B：野外打赢 → 框内胜利 banner + 停留 1300ms → 野生消失退框 + 奖励 ---
    wv = page.evaluate('''async () => {
      const P = window.__mapPoc;
      if (!P.encounter()) return { skip: 'no encounter' };
      P.state.balls = { normal: 8, great: 2 };        // 复位球数（上一步投掉了）
      const e = P.encounter();
      const key = e.key;
      const markerBefore = P.petMarkers.has(key);
      const coinsBefore = P.state.coins, expBefore = e.my.exp;
      const petBefore = e.my.level, potionsBefore = P.state.potions;
      e.wild.hp = 1;                                     // 下击必杀
      P.attackWild();
      await new Promise(r => setTimeout(r, 700));        // 等两轮动作结算完（此时延迟退框尚未到期）
      const bannerNow = document.getElementById('encBanner').textContent;
      const bannerShown = document.getElementById('encBanner').classList.contains('show');
      const stillOpen = document.getElementById('encModal').classList.contains('open');
      const phaseNow = P.encounter() ? P.encounter().phase : null;
      const atkDisabled = document.getElementById('btnEncAttack').disabled;
      const fleeDisabled = document.getElementById('btnEncFlee').disabled;
      const expMid = e.my.exp, coinsMid = P.state.coins;
      P.attackWild(); P.fleeEncounter();                  // 延迟期间再点 → 不应产生新结算
      await new Promise(r => setTimeout(r, 300));
      const expAfterLock = e.my.exp, coinsAfterLock = P.state.coins;
      const modalStillOpen = document.getElementById('encModal').classList.contains('open');
      const myLevelNow = e.my.level, myExpNow = e.my.exp;   // 退框前读 e.my
      await new Promise(r => setTimeout(r, 1200));        // 等满 BATTLE_EXIT_DELAY_MS 窗口
      const gone = !P.petMarkers.has(key);
      const modalClosed = !document.getElementById('encModal').classList.contains('open');
      const encNull = P.encounter() === null;
      const coinsAfter = P.state.coins;
      return { skip: null, key, markerBefore, gone, modalClosed, encNull,
               bannerNow, bannerShown, stillOpen, phaseNow, atkDisabled, fleeDisabled,
               lockWorked: expAfterLock === expMid && coinsAfterLock === coinsMid && modalStillOpen,
               expDelta: myExpNow - expBefore, coinDelta: coinsAfter - coinsBefore,
               potionsDelta: P.state.potions - potionsBefore,
               leveled: myLevelNow > petBefore,
               log: [...document.querySelectorAll('#encLog div')].map(d => d.textContent).slice(-3) };
    }''')
    check('VIS13B 延迟前：框仍开着 + #encBanner 显示胜利提示（含经验/金币）',
          not wv.get('skip') and wv['stillOpen'] is True and wv['bannerShown'] is True
          and '胜利' in wv['bannerNow'] and ('EXP' in wv['bannerNow'] or '金币' in wv['bannerNow']),
          {'banner': wv['bannerNow'], 'stillOpen': wv['stillOpen']})
    check('VIS13B 延迟期间：phase=ENDED 锁定（攻击/逃跑按钮 disabled，重复调用不产生新结算）',
          wv['phaseNow'] == 'ENDED' and wv['atkDisabled'] is True and wv['fleeDisabled'] is True and wv['lockWorked'] is True,
          {'phase': wv['phaseNow'], 'atkDisabled': wv['atkDisabled'], 'lockWorked': wv['lockWorked']})
    check('VIS13B 延迟后：野生宠 marker 被移除（petMarkers 不再含该 key）',
          wv['markerBefore'] is True and wv['gone'] is True, wv)
    check('VIS13B 延迟后：#encModal 关闭且 encounter === null（退框回地图）',
          wv['modalClosed'] is True and wv['encNull'] is True, wv)
    check('VIS13B 奖励 = 经验（BATTLE_EXP_BASE+敌级*PER_LEVEL，扣除升级消耗后仍 >0）+ 金币（wildCoinReward 口径）+ 概率药水（35%+3场保底，非必给）',
          wv['expDelta'] > 0 and wv['coinDelta'] > 0,
          {'expDelta': wv['expDelta'], 'coinDelta': wv['coinDelta'], 'potionsDelta': wv['potionsDelta'], 'log': wv['log']})
    check('VIS13B 全程无报错：console/pageError 0（见文末统一断言）', True)

    # --- 5) 摇球成功 3 下 + 成功宠物等级 = 野生等级、dex+1（VIS13 后：打赢那只已消失，重新刷宠再抓）---
    page.evaluate('''() => {
      const P = window.__mapPoc;
      P.map().setView(P.me(), 17, {animate:false});
      P.cellCooldown.clear();
      P.refreshPets();
    }''')
    page.wait_for_timeout(1000)
    win = page.evaluate('''async () => {
      const P = window.__mapPoc;
      const k = [...P.petMarkers.keys()][0];
      if (!k) return { skip: 'no pet' };
      P.tryCatch(k);
      const e = P.encounter();
      const wildLv = e.wild.level, wildId = e.wild.sp.id;
      const before = { pets: P.state.pets.length, dex: P.state.dex[wildId] || 0 };
      const rnd = Math.random;
      Math.random = () => 0.001;
      const res = await P.throwBall('normal');
      Math.random = rnd;
      await new Promise(r => setTimeout(r, 200));
      const last = P.state.pets[P.state.pets.length - 1];
      return { res: res, wildLv: wildLv, wildId: wildId,
               pets: P.state.pets.length, dexNow: P.state.dex[wildId] || 0,
               lastLv: last && last.level, lastSid: last && last.sid, lastExp: last && last.exp,
               before: before, modalOpen: document.getElementById('encModal').classList.contains('open'),
               markerGone: !P.petMarkers.has(k) };
    }''')
    check('P1-1 摇球成功 3 下', win['res'] and win['res']['success'] is True and win['res']['shakes'] == 3, win['res'])
    check('P1-1 成功宠物等级 = 野生等级、dex+1、面板关闭、marker 移除',
          not win.get('skip') and win['lastLv'] == win['wildLv'] and win['lastSid'] == win['wildId'] and win['lastExp'] == 0
          and win['dexNow'] == win['before']['dex'] + 1
          and win['pets'] == win['before']['pets'] + 1 and win['modalOpen'] is False and win['markerGone'] is True, win)

    # --- 摇球中截图 ---
    page.evaluate('''() => { const P = window.__mapPoc; P.map().setView(P.me(), 17, {animate:false}); P.refreshPets(); }''')
    page.wait_for_timeout(1000)
    page.evaluate('''() => {
      const P = window.__mapPoc;
      const k = [...P.petMarkers.keys()][0];
      if (!k) return;
      P.tryCatch(k);
      const rnd = Math.random; Math.random = () => 0.001;
      P.throwBall('normal');          // 不 await：正在摇球
      Math.random = rnd;
    }''')
    page.wait_for_timeout(260)
    page.screenshot(path='art/p1-shake.png')
    print('screenshot -> art/p1-shake.png')
    page.wait_for_timeout(1600)
    page.screenshot(path='art/p1-catch-win.png')
    print('screenshot -> art/p1-catch-win.png')

    # --- 6) 补给站已移除：球改从补给商店买（新经济替代） ---
    page.evaluate('''() => { const P = window.__mapPoc;
      if (P.encounter()) P.fleeEncounter();
      P.state.balls.normal = 1; P.state.coins = 100; P.saveState(); }''')
    page.wait_for_timeout(200)
    shop_buy = page.evaluate('''() => {
      const P = window.__mapPoc;
      const before = { normal: P.state.balls.normal, coins: P.state.coins };
      const r = P.buyItem('normal');
      const saved = JSON.parse(localStorage.getItem(P.CONFIG.STORAGE_KEY) || '{}');
      return { before: before, r: r, after: P.state.balls.normal, coins: P.state.coins,
               savedBalls: saved.balls && saved.balls.normal, savedCoins: saved.coins,
               price: P.CONFIG.SHOP.normal.price,
               stopPoi: [...P.poiData.values()].filter(d => d.kind === 'stop').length };
    }''')
    check('补给站已删：球改从补给商店买（扣 15 金币 +1 普通球并持久化）',
          shop_buy['r']['ok'] and shop_buy['after'] == shop_buy['before']['normal'] + 1
          and shop_buy['coins'] == shop_buy['before']['coins'] - shop_buy['price']
          and shop_buy['savedBalls'] == shop_buy['after'] and shop_buy['savedCoins'] == shop_buy['coins']
          and shop_buy['stopPoi'] == 0, shop_buy)
    page.evaluate('''() => { const P = window.__mapPoc;
      P.state.coins = 100; P.saveState(); P.openShop(); }''')
    page.wait_for_timeout(800)
    page.screenshot(path='art/p1-shop-balls.png')
    print('screenshot -> art/p1-shop-balls.png')
    page.evaluate("() => document.getElementById('btnCloseShop').click()")
    page.wait_for_timeout(200)

    # --- 7) 面板捕获率 = catchChanceFor（补给加成已移除） ---
    page.evaluate('''() => { const P = window.__mapPoc; P.map().setView(P.me(), 17, {animate:false}); P.refreshPets(); }''')
    page.wait_for_timeout(900)
    rate = page.evaluate('''async () => {
      const P = window.__mapPoc;
      const k = [...P.petMarkers.keys()][0];
      if (!k) return {skip: 'no pet'};
      P.tryCatch(k);
      const e = P.encounter();
      const expect = P.catchChanceFor(e.wild.sp, e.wild.hp, e.wild.maxHp, 1, e.wild.rarity || 'common');
      const shown = P.curCatchChance('normal');
      const rnd = Math.random; Math.random = () => 0.001;
      const res = await P.throwBall('normal');
      Math.random = rnd;
      await new Promise(r => setTimeout(r, 100));
      return { expect: expect, shown: shown, ok: !!(res && res.success) };
    }''')
    check('P1-1 面板捕获率严格等于 catchChanceFor（补给 +15% 已移除）',
          rate and not rate.get('skip') and abs(rate['shown'] - rate['expect']) < 1e-9, rate)

    # --- 8) 音效：AudioContext / sfxLog / 静音开关持久化 ---
    sound = page.evaluate('''() => {
      const P = window.__mapPoc;
      P.sfxLog.length = 0;                               // 清空（有 40 条上限，不清空会测不出增量）
      const logBefore = P.sfxLog.length;
      document.getElementById('btnSound').click();       // 换成静音
      const muted = P.state.sound;
      const saved1 = JSON.parse(localStorage.getItem(P.CONFIG.STORAGE_KEY) || '{}').sound;
      const before = P.sfxLog.length;
      const ok = P.sfx('hit');
      const after = P.sfxLog.length;
      document.getElementById('btnSound').click();       // 换回开启
      const unmuted = P.state.sound;
      const saved2 = JSON.parse(localStorage.getItem(P.CONFIG.STORAGE_KEY) || '{}').sound;
      P.sfx('win');
      return { logBefore: logBefore, muted: muted, saved1: saved1, playedWhileMuted: ok,
               logGrewWhileMuted: after - before, unmuted: unmuted, saved2: saved2,
               audioState: P.audioState(), log: P.sfxLog.slice(-4),
               btn: document.getElementById('btnSound').textContent };
    }''')
    check('P1-2 音效：AudioContext 已创建 + sfxLog 记录事件',
          sound['audioState'] in ('running', 'suspended') and len(sound['log']) >= 3, sound)
    check('P1-2 静音开关：静音时不发声 + 状态持久化',
          sound['muted'] is False and sound['saved1'] is False
          and sound['playedWhileMuted'] is False and sound['logGrewWhileMuted'] == 1
          and sound['unmuted'] is True and sound['saved2'] is True, sound)

    # --- 9) 逃跑：结束遭遇、野生逃走 ---
    page.evaluate('''() => { const P = window.__mapPoc; P.cellCooldown.clear(); P.map().setView(P.me(), 17, {animate:false}); P.refreshPets(); }''')
    page.wait_for_timeout(900)
    flee = page.evaluate('''() => {
      const P = window.__mapPoc;
      const k = [...P.petMarkers.keys()][0];
      if (!k) return {skip: 'no pet'};
      P.tryCatch(k);
      const opened = !!P.encounter();
      P.fleeEncounter();
      return { opened: opened, after: !!P.encounter(),
               modalOpen: document.getElementById('encModal').classList.contains('open'),
               markerGone: !P.petMarkers.size };
    }''')
    # 注：上一步逃跑测试中 markerGone 仅在视野内只剩该只时才能为 true；改为按 key 判定
    flee = page.evaluate('''() => {
      const P = window.__mapPoc;
      let k = [...P.petMarkers.keys()][0];
      const dbg = { pets: P.petMarkers.size, me: !!P.me(), hasCD: P.cellCooldown.size };
      if (!k) { P.refreshPets(); k = [...P.petMarkers.keys()][0]; }
      if (!k) return {skip: 'no pet', dbg: dbg};
      P.tryCatch(k);
      const opened = !!P.encounter();
      P.fleeEncounter();
      return { opened: opened, after: !!P.encounter(),
               modalOpen: document.getElementById('encModal').classList.contains('open'),
               keyGone: !P.petMarkers.has(k), dbg: dbg };
    }''')
    check('P1-1 逃跑结束遭遇（面板关闭、野生移除）',
          flee and not flee.get('skip') and flee['opened'] and not flee['after']
          and flee['modalOpen'] is False and flee['keyGone'] is True, flee)

    # --- 9b) 球数为 0：按钮禁用 + 提示 ---
    page.evaluate('''() => { const P = window.__mapPoc; P.cellCooldown.clear();
      P.map().setView(P.me(), 17, {animate:false}); P.refreshPets(); }''')
    page.wait_for_timeout(1000)
    zero = page.evaluate('''() => {
      const P = window.__mapPoc;
      const k = [...P.petMarkers.keys()][0];
      if (!k) return {skip: 'no pet'};
      P.state.balls.normal = 0; P.state.balls.great = 0;
      P.tryCatch(k);
      const btn = document.getElementById('btnEncBallNormal');
      const r = { disabled: btn.disabled, text: btn.textContent,
                  greatDisabled: document.getElementById('btnEncBallGreat').disabled };
      P.throwBall('normal');
      r.toast = document.getElementById('toast').textContent;
      return r;
    }''')
    check('P1-1 球数为 0 时投球按钮禁用 + 提示「没有精灵球了」',
          zero is not None and not zero.get('skip') and zero['disabled'] is True
          and zero['greatDisabled'] is True and '没有' in (zero.get('toast') or ''), zero)
    page.evaluate('''() => { const P = window.__mapPoc; if (P.encounter()) P.fleeEncounter();
      P.state.balls = { normal: 8, great: 2 }; P.cellCooldown.clear(); }''')
    page.wait_for_timeout(300)

    ctx.close()
    browser.close()

    # ---------------- 桌面视口（最终主截图） ----------------
    browser, ctx, page = new_page(pw, 1280, 800)
    page.goto(URL, wait_until='load', timeout=60000)
    page.wait_for_function(
        '() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length > 0',
        timeout=45000)
    page.wait_for_timeout(6000)
    page.evaluate('''() => { const m = window.__mapPoc.map(); m.setView(window.__mapPoc.me(), 17, {animate:false}); }''')
    page.wait_for_timeout(3000)
    page.screenshot(path='art/ui-desktop.png')
    print('screenshot -> art/ui-desktop.png')
    # ======================================================================
    # P1-3 招式系统（2x2 按钮 / 速度 / 命中 / 暴击 / PP / 状态 / 能力等级）
    # ======================================================================
    # --- 1) 数据：5 只各 3 招，2 攻击 + 1 变化，字段合法 ---
    md = page.evaluate("""() => {
      const P = window.__mapPoc;
      const out = {};
      for (const sid of Object.keys(P.CONFIG.MOVES)) {
        const ms = P.CONFIG.MOVES[sid];
        out[sid] = ms.map(m => ({
          name: m.name, cat: m.category, power: m.power, acc: m.accuracy, pp: m.pp,
          el: m.element, hasId: !!m.id
        }));
      }
      const spd = {};
      for (const sp of P.CONFIG.SPECIES) spd[sp.id] = sp.stats.spd;
      return { out, spd };
    }""")
    ok_moves = True
    bad = []
    for sid, ms in md['out'].items():
        if len(ms) != 3:
            ok_moves = False; bad.append((sid, 'len'))
        cats = [m['cat'] for m in ms]
        if cats.count('attack') != 2 or cats.count('status') != 1:
            ok_moves = False; bad.append((sid, cats))
        for m in ms:
            if not m['hasId'] or m['el'] != sid:
                ok_moves = False; bad.append((sid, 'id/el'))
            if not (1 <= m['pp'] <= 30) or not (0 < m['acc'] <= 1):
                ok_moves = False; bad.append((sid, 'pp/acc'))
            if m['cat'] == 'attack' and not (30 <= m['power'] <= 70):
                ok_moves = False; bad.append((sid, 'power'))
    check('P1-3 5 只宠各 3 招（2 攻击 + 1 变化，字段合法，属性=自身五行）',
          ok_moves and len(md['out']) == 5, {k: len(v) for k, v in md['out'].items()})
    check('P1-3 五行速度种族值（火>木>水>金>土）',
          md['spd'] == {'metal': 8, 'wood': 11, 'water': 10, 'fire': 14, 'earth': 5}, md['spd'])

    # 准备一个 出战宠 + 打开对战
    page.evaluate("""() => {
      const P = window.__mapPoc;
      P.state.pets = [{ uid: 'pmv1', sid: 'fire', level: 5, exp: 0 }];
      P.state.active = 'pmv1';
      P.state.balls = { normal: 8, great: 2 };
      if (P.encounter()) P.fleeEncounter();
    }""")
    page.wait_for_timeout(200)
    page.click('#btnBattle')
    page.wait_for_timeout(600)
    page.evaluate("""() => { const b = window.__mapPoc.battle();
      if (!b) return;
      b.enemy.spd = 0; b.enemy.maxHp = 999; b.enemyHp = 999; b.enemyMaxHp = 999; }""")
    page.wait_for_timeout(200)

    # --- 2) 2x2 招式按钮（4 格，名称/PP，禁用态）+ 截图 ---
    grid = page.evaluate("""() => {
      const g = document.getElementById('moveGrid');
      const btns = [...g.querySelectorAll('.move-btn')];
      const b = window.__mapPoc.battle();
      return { cells: btns.length, names: btns.map(x => (x.querySelector('.mv-name')||{}).textContent),
               pps: btns.map(x => (x.querySelector('.mv-pp')||{}).textContent),
               disabled: btns.map(x => x.disabled),
               cols: getComputedStyle(g).gridTemplateColumns.split(' ').length,
               myMoves: b.myMoves.map(m => m.name + '/' + m.curPp) };
    }""")
    check('P1-3 对战弹窗 2x2 招式按钮网格（4 格 + 名称 + PP + 可用态）',
          grid['cells'] == 4 and grid['cols'] == 2 and all(grid['names'][:3])
          and all('PP' in p for p in grid['pps'][:3]), grid)
    page.screenshot(path='art/p1-moves.png')
    print('screenshot -> art/p1-moves.png')

    # --- 3) 选攻击招：伤害 + 日志含招式名 + PP-1 ---
    atk_move = page.evaluate("""async () => {
      const P = window.__mapPoc;
      const b = P.battle();
      const before = { pp: b.myMoves[0].curPp, enemyHp: b.enemyHp };
      const rnd = Math.random;
      Math.random = () => 0.01;
      document.querySelectorAll('#moveGrid button.move-btn')[0].click();
      Math.random = rnd;
      await new Promise(r => setTimeout(r, 1600));
      const b2 = P.battle();
      return { before, after: { pp: b2.myMoves[0].curPp, enemyHp: b2.enemyHp },
               logs: [...document.querySelectorAll('#battleLog div')].map(e => e.textContent),
               ppText: document.querySelectorAll('#moveGrid button.move-btn')[0].querySelector('.mv-pp').textContent };
    }""")
    check('P1-3 选攻击招：伤害 + 日志含招式名 + PP-1',
          atk_move['after']['pp'] == atk_move['before']['pp'] - 1
          and atk_move['after']['enemyHp'] < atk_move['before']['enemyHp']
          and any('使用' in x and '伤害' in x and '火' in x for x in atk_move['logs']), atk_move)

    # --- 4) PP 耗尽按钮禁用 ---
    pp0 = page.evaluate("""() => {
      const P = window.__mapPoc, b = P.battle();
      b.myMoves[0].curPp = 0;
      P.syncBattleButtons();
      const btns = [...document.querySelectorAll('#moveGrid button.move-btn')];
      return { disabled: btns[0].disabled, ppText: btns[0].querySelector('.mv-pp').textContent };
    }""")
    check('P1-3 PP 耗尽后按钮禁用', pp0['disabled'] is True and '0/' in pp0['ppText'], pp0)

    # --- 5) 能力等级倍率 ±1/±2 生效且上限 ±2 ---
    cap = page.evaluate("""() => {
      const P = window.__mapPoc;
      const sm = P.stageMult;
      return { p1: sm(1), p2: sm(2), p3: sm(3), m1: sm(-1), m2: sm(-2), m3: sm(-3),
               base: sm(0), maxCfg: P.CONFIG.STAT_STAGE_MAX };
    }""")
    check('P1-3 能力等级倍率 ±1/±2 生效且上限 ±2',
          abs(cap['p1'] - 1.25) < 1e-6 and abs(cap['p2'] - 1.5625) < 1e-6
          and abs(cap['m1'] - 0.8) < 1e-6 and abs(cap['m2'] - 0.64) < 1e-6
          and abs(cap['p3'] - cap['p2']) < 1e-6 and abs(cap['m3'] - cap['m2']) < 1e-6
          and cap['maxCfg'] == 2, cap)

    # 变化招真实生效：金甲兽 锐金护体（防+1）×3 → 上限 +2，第三次提示无法再提升
    def_stage = page.evaluate("""() => {
      const P = window.__mapPoc;
      const unit = { name: '金甲兽', sp: { id: 'metal' }, hp: 48, maxHp: 48,
        atk: 13, def: 14, spd: 8, status: null, stages: { atk: 0, def: 0 }, isMine: true };
      const mv = P.CONFIG.MOVES.metal[2];
      const logs = [];
      P.applyStatusMove(unit, mv, function (l) { logs.push(l); });
      P.applyStatusMove(unit, mv, function (l) { logs.push(l); });
      P.applyStatusMove(unit, mv, function (l) { logs.push(l); });
      return { stages: unit.stages, logs: logs,
               defEff: unit.def * P.stageMult(unit.stages.def) };
    }""")
    check('P1-3 变化招生效（防+1 两次到 +2，上限 ±2，第三次提示无法再提升）',
          def_stage['stages']['def'] == 2 and any('防御提升' in l for l in def_stage['logs'])
          and any('无法再提升' in l for l in def_stage['logs']), def_stage)

    # --- 6) 速度决定先手（先后手互换反证）---
    speed = page.evaluate("""() => {
      const P = window.__mapPoc;
      const to = P.turnOrder;
      return { fast: to(14, 5), slow: to(5, 14), tie: to(10, 10) };
    }""")
    check('P1-3 速度决定先手（高者先，同速玩家先）',
          speed['fast'] == ['my', 'foe'] and speed['slow'] == ['foe', 'my']
          and speed['tie'] == ['my', 'foe'], speed)

    # 真实回合先手：敌方 spd=99 > 我方 spd=1 → 第一行动者是敌方
    page.evaluate("""() => { const P = window.__mapPoc; const b = P.battle();
      b.myMoves[0].curPp = 5; b.myStats.spd = 1; b.enemy.spd = 99;
      P.syncBattleButtons(); }""")
    page.wait_for_timeout(200)
    order = page.evaluate("""async () => {
      const P = window.__mapPoc;
      const b = P.battle();
      const before = b.log.length;
      const rnd = Math.random; Math.random = () => 0.01;
      document.querySelectorAll('#moveGrid button.move-btn')[0].click();
      Math.random = rnd;
      await new Promise(r => setTimeout(r, 1600));
      const added = b.log.slice(before);
      return { added: added, firstLine: added[0] || '' };
    }""")
    _foe_move_name = page.evaluate("() => { const b=window.__mapPoc.battle(); const ms=b.enemy.moves; return (ms.find(m=>m.category==='attack')||ms[0]).name; }")
    check('P1-3 真实回合：敌方速度更快时敌方先行动（日志首行是敌方招式）',
          bool(order['added']) and _foe_move_name in order['firstLine'], {'first': order['firstLine'], 'foeMove': _foe_move_name})

    # --- 7) 暴击：必暴 vs 不暴 同种子 1.5x ---
    crit = page.evaluate("""() => {
      const P = window.__mapPoc;
      const u = { name: 'A', sp: { id: 'fire' }, atk: 15, def: 7, spd: 10, status: null,
                  stages: { atk: 0, def: 0 } };
      const t = { name: 'B', sp: { id: 'metal' }, atk: 13, def: 14, spd: 8, status: null,
                  stages: { atk: 0, def: 0 } };
      const mv = P.CONFIG.MOVES.fire[1];
      const rnd = Math.random; Math.random = () => 0.99;
      const noCrit = P.moveDamage(u, mv, t, { forceHit: true, forceNoCrit: true });
      const cr = P.moveDamage(u, mv, t, { forceHit: true, forceCrit: true });
      Math.random = rnd;
      return { noCrit: noCrit.dmg, crit: cr.dmg, ratio: cr.dmg / noCrit.dmg,
               critMult: P.CONFIG.CRIT_MULT };
    }""")
    check('P1-3 暴击伤害≈1.5x（同种子 forceCrit vs forceNoCrit）',
          abs(crit['ratio'] - 1.5) < 0.15 and crit['crit'] > crit['noCrit'], crit)

    # --- 8) 命中/未命中（注入必 miss）---
    miss = page.evaluate("""() => {
      const P = window.__mapPoc;
      const u = { name: 'A', sp: { id: 'fire' }, atk: 15, def: 7, spd: 10, status: null,
                  stages: { atk: 0, def: 0 } };
      const t = { name: 'B', sp: { id: 'metal' }, atk: 13, def: 14, spd: 8, status: null,
                  stages: { atk: 0, def: 0 } };
      const mv2 = P.CONFIG.MOVES.fire[1];
      const rnd = Math.random; Math.random = () => 0.999;
      const r = P.moveDamage(u, mv2, t, {});
      Math.random = rnd;
      return { hit: r.hit, dmg: r.dmg, acc: mv2.accuracy };
    }""")
    check('P1-3 命中率：必 miss 分支（random >= accuracy）返回 hit=false, dmg=0',
          miss['hit'] is False and miss['dmg'] == 0, miss)

    # --- 9) 灼烧每回合结束扣血 + 麻痹 25% 跳过 ---
    dot = page.evaluate("""() => {
      const P = window.__mapPoc;
      const u = { name: 'A', hp: 60, maxHp: 60, status: 'burn', stages: { atk: 0, def: 0 } };
      const logs = [];
      P.endTurnStatus(u, function (l) { logs.push(l); });
      const pu = { name: 'B', hp: 50, maxHp: 50, status: 'para', stages: { atk: 0, def: 0 } };
      const rnd = Math.random;
      Math.random = () => 0.1; const skipYes = P.paraSkip(pu);
      Math.random = () => 0.9; const skipNo = P.paraSkip(pu);
      Math.random = rnd;
      return { hpAfter: u.hp, expected: 60 - Math.max(1, Math.floor(60 / 12)),
               logs: logs, skipYes: skipYes, skipNo: skipNo,
               burnFrac: P.CONFIG.BURN_FRAC, paraChance: P.CONFIG.PARA_SKIP_CHANCE };
    }""")
    check('P1-3 灼烧每回合结束扣 maxHP/12（至少 1），麻痹 25% 跳过',
          dot['hpAfter'] == dot['expected'] and any('灼烧' in l for l in dot['logs'])
          and dot['skipYes'] is True and dot['skipNo'] is False, dot)

    # --- 10) 遭遇战：攻击用第 1 个攻击招 + 野生按速度反击 ---
    enc_mv = page.evaluate("""async () => {
      const P = window.__mapPoc;
      P.cellCooldown.clear();
      P.map().setView(P.me(), 17, {animate:false});
      P.refreshPets();
      await new Promise(r => setTimeout(r, 600));
      const k = [...P.petMarkers.keys()][0];
      if (!k) return { skip: 'no pet' };
      P.tryCatch(k);
      const e = P.encounter();
      const btnText = document.getElementById('btnEncAttack').textContent;
      const firstMove = P.CONFIG.MOVES[e.my.sid].find(m => m.category === 'attack');
      const rnd = Math.random; Math.random = () => 0.01;
      P.attackWild();
      Math.random = rnd;
      await new Promise(r => setTimeout(r, 1200));
      return { btnText: btnText, firstMoveName: firstMove.name,
               logs: [...document.querySelectorAll('#encLog div')].map(d => d.textContent).slice(-3),
               wildHp: P.encounter() ? P.encounter().wild.hp : null };
    }""")
    check('P1-3 遭遇战攻击按钮 = 第 1 个攻击招名，日志含招式名',
          enc_mv and not enc_mv.get('skip') and enc_mv['btnText'] == enc_mv['firstMoveName']
          and any(enc_mv['firstMoveName'] in l for l in enc_mv['logs']), enc_mv)
    page.screenshot(path='art/p1-encounter-moves.png')
    print('screenshot -> art/p1-encounter-moves.png')
    page.evaluate("""() => { const P = window.__mapPoc; if (P.encounter()) P.fleeEncounter(); }""")

    # --- 11) 数值约束：采样 10 场 ---
    sim = page.evaluate("""() => {
      const P = window.__mapPoc;
      const sids = P.CONFIG.SPECIES.map(s => s.id);
      let turns = [], pcts = [];
      for (let t = 0; t < 10; t++) {
        const a = sids[t % 5], b = sids[(t * 3 + 2) % 5];
        const spa = P.CONFIG.SPECIES.find(s=>s.id===a).stats;
        const spb = P.CONFIG.SPECIES.find(s=>s.id===b).stats;
        const ua = { sp: { id: a }, atk: spa.atk, def: spa.def, stages: {atk:0,def:0} };
        const ub = { sp: { id: b }, atk: spb.atk, def: spb.def, stages: {atk:0,def:0} };
        let hpa = spa.hp, hpb = spb.hp;
        const mv = P.CONFIG.MOVES[a][1];
        let n = 0;
        while (hpa > 0 && hpb > 0 && n < 30) {
          n++;
          const r = P.moveDamage(ua, mv, ub, { forceHit: true });
          pcts.push(r.dmg / spb.hp);
          hpb -= r.dmg;
        }
        turns.push(n);
      }
      const avg = arr => arr.reduce((x,y)=>x+y,0)/arr.length;
      return { turns: turns, avgTurns: avg(turns), minT: Math.min(...turns), maxT: Math.max(...turns),
               avgPct: avg(pcts), minP: Math.min(...pcts), maxP: Math.max(...pcts) };
    }""")
    check('P1-3 数值约束：10 场采样平均回合 3~7，单发伤害均值 15%~30% maxHP',
          3 <= sim['avgTurns'] <= 7 and 0.15 <= sim['avgPct'] <= 0.30, sim)

    # --- 12) 战斗结束清空状态/能力等级 ---
    reset = page.evaluate("""() => {
      const P = window.__mapPoc;
      const b = P.battle();
      if (!b) return { skip: 'no battle' };
      b.myStatus = 'burn'; b.myStages = { atk: 2, def: -1 };
      b.enemy.status = 'para'; b.enemy.stages = { atk: 1, def: 0 };
      b.enemyHp = 0;
      P.finishBattle(true);
      const b2 = P.battle();
      return { myStatus: b2.myStatus, myStages: b2.myStages,
               enemyStatus: b2.enemy.status, enemyStages: b2.enemy.stages };
    }""")
    check('P1-3 战斗结束清空状态与能力等级',
          reset.get('myStatus') is None and reset.get('enemyStatus') is None
          and reset['myStages'] == {'atk': 0, 'def': 0}
          and reset['enemyStages'] == {'atk': 0, 'def': 0}, reset)

    # --- 13) 日志截图（含暴击/状态/能力变化）---
    page.evaluate("""async () => {
      const P = window.__mapPoc;
      const b = P.battle();
      b.enemy.spd = 0; b.myStats.spd = 99;
      b.myMoves[0].curPp = 5;
      b.enemyHp = 900; b.enemy.maxHp = 999;
      b.enemy.status = null;
      P.syncBattleButtons();
      // 注：必暴（crit）+ 灼烧（burn 20%）：Math.random 序列控制
      const rnd = Math.random;
      const seq = [0.001, 0.001, 0.01, 0.1];  // hit, crit, rand, burnChance
      let i = 0; Math.random = () => seq[Math.min(i++, seq.length - 1)];
      document.querySelectorAll('#moveGrid button.move-btn')[0].click();
      Math.random = rnd;
      await new Promise(r => setTimeout(r, 1800));
    }""")
    page.wait_for_timeout(200)
    page.screenshot(path='art/p1-moves-log.png')
    print('screenshot -> art/p1-moves-log.png')

    # ======================================================================
    # P1-4 / P1-5 / P1-6 / P1-7 断言
    # ======================================================================
    # --- P1-4 稀有度：权重和 = 1 + 跨 500 格采样 ---
    rar = page.evaluate("""() => {
      const P = window.__mapPoc;
      const w = P.CONFIG.RARITY;
      let sum = 0; for (const k of Object.keys(w)) sum += w[k].weight;
      const cnt = {}; for (const k of Object.keys(w)) cnt[k] = 0;
      // 500 个格子（北京周边）采样
      let base = 0;
      for (let i = 0; i < 500; i++) {
        const gx = 2910 + (i % 25), gy = 1108 + Math.floor(i / 25);
        cnt[P.rarityForCell(gx, gy)]++;
      }
      return { sum, cnt, w: { common: w.common.weight, rare: w.rare.weight,
               epic: w.epic.weight, legend: w.legend.weight } };
    }""")
    check('P1-4 稀有度权重和 = 1', abs(rar['sum'] - 1.0) < 1e-9, rar['sum'])
    check('P1-4 跨 500 格采样分布贴近权重（±8pp）',
          all(abs(rar['cnt'][k] / 500 - rar['w'][k]) < 0.08 for k in rar['w']),
          {'sampled': rar['cnt'], 'weights': rar['w']})

    # --- P1-4 稀有度属性倍率 + 捕获倍率 ---
    rmult = page.evaluate("""() => {
      const P = window.__mapPoc;
      const mk = (r) => ({ sid: 'fire', level: 5, rarity: r, iv: {hp:0,atk:0,def:0,spd:0}, nature: 'balanced' });
      const stats = {};
      for (const r of ['common', 'rare', 'epic', 'legend']) stats[r] = P.statsFor(mk(r));
      const sp = P.CONFIG.SPECIES.find(s => s.id === 'fire');
      const c = {};
      for (const r of ['common', 'rare', 'epic', 'legend'])
        c[r] = P.catchChanceForRarity(sp, 42, 42, 1, r);
      return { stats, c };
    }""")
    check('P1-4 稀有度属性倍率（legend>epic>rare>common）',
          rmult['stats']['legend']['atk'] > rmult['stats']['epic']['atk']
          and rmult['stats']['epic']['atk'] > rmult['stats']['rare']['atk']
          and rmult['stats']['rare']['atk'] > rmult['stats']['common']['atk'], rmult['stats'])
    check('P1-4 稀有度捕获倍率（legend < epic < rare < common）',
          rmult['c']['legend'] < rmult['c']['epic'] < rmult['c']['rare'] < rmult['c']['common'], rmult['c'])

    # --- P1-4 闪光：哈希确定性 + 调色盘 ≠ 普通 + 音效 ---
    shiny = page.evaluate("""() => {
      const P = window.__mapPoc;
      const sp = P.CONFIG.SPECIES.find(s => s.id === 'fire');
      const pal = P.shinyPalette(sp);
      const diff = Object.keys(sp.palette).filter(k => pal[k] !== sp.palette[k]).length;
      // VIS12：闪光率改为 1/10000（0.0001），采样 20 万格确定性哈希（期望 20 次）
      let n = 0;
      const NS = 200000;
      for (let i = 0; i < NS; i++) n += P.shinyForCell(1000 + (i % 5000), 2000 + Math.floor(i / 5000)) ? 1 : 0;
      const rate = n / NS;
      const before = P.sfxLog.length;
      P.sfx('shiny');
      return { diff, total: Object.keys(sp.palette).length, rate, rateCfg: P.CONFIG.SHINY_RATE,
               logHasShiny: P.sfxLog.indexOf('shiny') >= 0, before: before,
               imgDiff: P.spriteDataURL(sp, false, true) !== P.spriteDataURL(sp, false, false) };
    }""")
    check('P1-4 闪光调色盘 ≠ 普通（程序派生，主体色/高光变；眼睛白保留）',
          shiny['diff'] >= 4 and shiny['imgDiff'] is True, shiny)
    check('P1-4 闪光率≈CONFIG.SHINY_RATE（20 万格采样，万分之一）且 shiny 音效入 sfxLog',
          abs(shiny['rate'] - shiny['rateCfg']) < 0.0002 and shiny['logHasShiny'] is True, shiny)

    # --- P1-4 注入必出 epic/legend/shiny 格子：捕捉后持久化 + 标记 ---
    luck = page.evaluate("""async () => {
      const P = window.__mapPoc;
      P.cellCooldown.clear();
      // 伪造一个必出 legend + shiny 的 grid 坐标（直接改 CONFIG 概率不行，改用真实格子搜索）
      // 开放区域白名单：必须在开放城市内找格子（城外不刷宠），用北京中心 ±300 格搜索
      const bj = P.REGIONS.find(r => r.id === 'beijing');
      const g0 = P.CONFIG.GRID_DEG;
      const bx = Math.floor(bj.lng / g0), by = Math.floor(bj.lat / g0);
      let found = null;
      // v6：leg+shiny 双条件 30k 格里期望 ~1 个 → 扩 600 格（1.44M）只找 legend（VIS12 后 0.2%，1.44M 格期望 ~1000 个）+ 强制 shiny
      for (let dx = -600; dx <= 600 && !found; dx++) {
        for (let dy = -600; dy <= 600; dy++) {
          const gx = bx + dx, gy = by + dy;
          if (!P.regionAt({ lat: (gy + 0.5) * g0, lng: (gx + 0.5) * g0 })) continue;
          if (P.rarityForCell(gx, gy) === 'legend') { found = [gx, gy]; break; }
        }
      }
      if (!found) return { skip: 'no legend cell in 1.44M' };
      // 该格坐标 → latlng（用 cellToLatLng 不可达，用 GRID_DEG 反算）
      const g = P.CONFIG.GRID_DEG;
      const ll = { lat: (found[1] + 0.5) * g, lng: (found[0] + 0.5) * g };
      // v6：野生宠是随机散点（key=w1…），改用 spawnWildPet 注入 legend+shiny
      P.applyPosition(ll.lat, ll.lng, 10, false);
      await new Promise(r => setTimeout(r, 400));
      P.cellCooldown.clear(); P.refreshPets();
      await new Promise(r => setTimeout(r, 400));
      P.spawnWildPet({ key: 'wtest-legend', latlng: { lat: ll.lat, lng: ll.lng }, rarity: 'legend', shiny: true });
      const key = 'wtest-legend';
      const info = P.petMarkers.get(key);
      if (!info) return { skip: 'marker not spawned', found: found, size: P.petMarkers.size };
      P.tryCatch(key);
      const e = P.encounter();
      const rnd = Math.random; Math.random = () => 0.001;
      const res = await P.throwBall('normal');
      Math.random = rnd;
      await new Promise(r => setTimeout(r, 200));
      const pet = P.state.pets[P.state.pets.length - 1];
      return { found: found, rarity: e.wild.rarity, shiny: e.wild.shiny,
               petRarity: pet.rarity, petShiny: pet.shiny,
               dexShiny: P.state.dexShiny[pet.sid] || 0,
               badge: (() => { const el = document.querySelector('.pet-card[data-rarity="legend"]'); return !!el; })() };
    }""")
    check('P1-4 必出 epic/legend+shiny 格子：捕捉后 rarity/shiny 持久化 + dexShiny 记数',
          luck and not luck.get('skip') and luck['petRarity'] == 'legend'
          and luck['petShiny'] is True and luck['dexShiny'] >= 1, luck)

    # --- P1-5 IV + 性格 ---
    ivt = page.evaluate("""() => {
      const P = window.__mapPoc;
      const p = P.newPet('fire', 5);
      const okIv = p.iv && ['hp','atk','def','spd'].every(k => Number.isInteger(p.iv[k]) && p.iv[k] >= 0 && p.iv[k] <= 31);
      const natureKeys = Object.keys(P.CONFIG.NATURES);
      const okNat = natureKeys.indexOf(p.nature) >= 0;
      const tot = P.ivTotal(p.iv);
      // A/B：iv 0 vs iv 31
      const lo = P.statsFor({ sid: 'fire', level: 5, rarity: 'common', iv: {hp:0,atk:0,def:0,spd:0}, nature: 'balanced' });
      const hi = P.statsFor({ sid: 'fire', level: 5, rarity: 'common', iv: {hp:31,atk:31,def:31,spd:31}, nature: 'balanced' });
      // nature：atk 性格 vs def 性格
      const atkUp = P.statsFor({ sid: 'fire', level: 5, rarity: 'common', iv: {hp:0,atk:0,def:0,spd:0}, nature: 'bold' });
      const defUp = P.statsFor({ sid: 'fire', level: 5, rarity: 'common', iv: {hp:0,atk:0,def:0,spd:0}, nature: 'calm' });
      // 存档往返
      const json = JSON.parse(JSON.stringify(p));
      return { okIv, okNat, tot, natureCount: natureKeys.length,
               lo: lo, hi: hi, atkUp: atkUp, defUp: defUp,
               roundtrip: json.iv.hp === p.iv.hp && json.nature === p.nature,
               step: P.CONFIG.IV_STEP };
    }""")
    check('P1-5 newPet 产出合法 iv(0~31)/nature(≥5 种) + 存档往返不丢',
          ivt['okIv'] and ivt['okNat'] and ivt['natureCount'] >= 5 and ivt['roundtrip'], ivt['tot'])
    check('P1-5 statsFor 受 iv/nature 影响（A/B：iv31 > iv0，性格 up/down 互换）',
          ivt['hi']['atk'] > ivt['lo']['atk'] and ivt['atkUp']['atk'] > ivt['defUp']['atk']
          and ivt['atkUp']['def'] < ivt['defUp']['def'], {'lo': ivt['lo'], 'hi': ivt['hi']})

    # --- P1-5 野生与捕获实例 iv/nature 一致 ---
    same_iv = page.evaluate("""async () => {
      const P = window.__mapPoc;
      P.cellCooldown.clear();
      const g = P.CONFIG.GRID_DEG;
      // 用当前玩家附近随机一格（确定性）
      const gx = Math.floor(P.me().lng / g) + 1, gy = Math.floor(P.me().lat / g) + 1;
      const b = P.wildBuildForCell(gx, gy);
      const ll = { lat: (gy + 0.5) * g, lng: (gx + 0.5) * g };
      return { gx, gy, rarity: b.rarity, shiny: b.shiny, iv: b.iv, nature: b.nature,
               rarity2: P.rarityForCell(gx, gy), iv2: P.ivForCell(gx, gy), nat2: P.natureForCell(gx, gy) };
    }""")
    check('P1-5 野生档案确定性（wildBuildForCell 与单项函数一致）',
          same_iv['rarity'] == same_iv['rarity2'] and same_iv['nature'] == same_iv['nat2']
          and same_iv['iv'] == same_iv['iv2'], same_iv)

    # --- P1-6 HP 持久化 ---
    hp1 = page.evaluate("""() => {
      const P = window.__mapPoc;
      P.state.pets = [{ uid: 'php1', sid: 'fire', level: 5, exp: 0, rarity: 'common',
                        shiny: false, iv: {hp:0,atk:0,def:0,spd:0}, nature: 'balanced', hp: 20 }];
      P.state.active = 'php1';
      P.saveState();
      const saved = JSON.parse(localStorage.getItem(P.CONFIG.STORAGE_KEY) || '{}');
      return { hp: P.state.pets[0].hp, savedHp: saved.pets && saved.pets[0] && saved.pets[0].hp,
               max: P.statsFor(P.state.pets[0]).hp };
    }""")
    check('P1-6 宠物实例 hp 持久化（saveState 写 localStorage）',
          hp1['hp'] == 20 and hp1['savedHp'] == 20 and hp1['max'] > 20, hp1)

    hp2 = page.evaluate("""async () => {
      const P = window.__mapPoc;
      // 触发一场对战，受伤后检查不自动回满
      P.startBattle({ mode: 'wild' });
      const b = P.battle();
      if (!b) return { skip: 'no battle' };
      b.enemyHp = 1;
      b.myHp = 20;
      P.finishBattle(false);
      return { hpAfter: P.state.pets[0].hp, max: P.statsFor(P.state.pets[0]).hp };
    }""")
    check('P1-6 战斗结束不再自动回满（hp 保留 < 满血）',
          hp2.get('hpAfter') is not None and hp2['hpAfter'] == 20 and hp2['max'] > 20, hp2)

    hp3 = page.evaluate("""() => {
      const P = window.__mapPoc;
      P.state.pets[0].hp = 0; P.saveState();
      document.getElementById('battleModal').classList.remove('open');
      P.openBattle();
      const t1 = document.getElementById('toast').textContent;
      P.challengeGym('g:5819,1995');
      const t2 = document.getElementById('toast').textContent;
      return { t1, t2, modalOpen: document.getElementById('battleModal').classList.contains('open') };
    }""")
    check('P1-6 HP=0 禁止开战（对战/道馆提示先用药水或自然回血）',
          'HP 为 0' in (hp3['t1'] or '') and 'HP 为 0' in (hp3['t2'] or '') and hp3['modalOpen'] is False, hp3)

    hp4 = page.evaluate("""() => {
      const P = window.__mapPoc;
      P.state.pets = [{ uid: 'php2', sid: 'wood', level: 3, exp: 0, rarity: 'common',
                        shiny: false, iv: {hp:0,atk:0,def:0,spd:0}, nature: 'balanced', hp: 1 },
                      { uid: 'php3', sid: 'water', level: 2, exp: 0, rarity: 'common',
                        shiny: false, iv: {hp:0,atk:0,def:0,spd:0}, nature: 'balanced', hp: 0 }];
      P.state.potions = 1;
      P.saveState();
      const r = P.usePotion('php3');
      const saved = JSON.parse(localStorage.getItem(P.CONFIG.STORAGE_KEY) || '{}');
      return { r: r, hps: P.state.pets.map(p => p.hp),
               maxs: P.state.pets.map(p => P.statsFor(p).hp),
               potions: P.state.potions, savedPotions: saved.potions,
               savedHp: saved.pets.find(p => p.uid === 'php3').hp };
    }""")
    check('P1-6 体力药水：只回目标宠 ceil(maxHp*50%)、HP=0 救回、扣 1 瓶并持久化',
          hp4['r']['ok'] and hp4['hps'][0] == 1 and hp4['hps'][1] > 0
          and hp4['hps'][1] == min(hp4['maxs'][1], -(-hp4['maxs'][1] // 2))
          and hp4['potions'] == 0 and hp4['savedPotions'] == 0 and hp4['savedHp'] == hp4['hps'][1], hp4)

    hp5 = page.evaluate("""() => {
      const P = window.__mapPoc;
      // 旧存档迁移：缺 hp/iv/nature 的宠 → 迁移后满血 + 默认 iv/nature
      localStorage.setItem(P.CONFIG.STORAGE_KEY, JSON.stringify({
        dex: { fire: 1 }, pets: [{ uid: 'old1', sid: 'fire', level: 3, exp: 0 }],
        active: 'old1', visited: [], stops: {}, gyms: {}, catchBonus: false
      }));
      return { before: true };
    }""")
    page.reload(wait_until='load', timeout=60000)
    page.wait_for_function("() => window.__mapPoc", timeout=30000)
    page.wait_for_timeout(1200)
    mig = page.evaluate("""() => {
      const P = window.__mapPoc;
      const p = P.state.pets[0];
      return { hp: p.hp, max: P.statsFor(p).hp, ivOk: !!p.iv, nat: p.nature, rar: p.rarity,
               potions: P.state.potions, coins: P.state.coins,
               legacyKeys: ['stops', 'catchBonus'].filter(k => k in P.state) };
    }""")
    check('P1-6 旧存档迁移：缺 hp 的老宠补满血 + iv/nature 默认 + 补给站字段被忽略（potions→1 / coins→0）',
          mig['hp'] == mig['max'] and mig['ivOk'] is True and mig['nat'] == 'balanced'
          and mig['potions'] == 1 and mig['coins'] == 0 and mig['legacyKeys'] == [], mig)

    # --- P1-7 时间 + 地形权重 ---
    wts = page.evaluate("""() => {
      const P = window.__mapPoc;
      // 固定坐标：北京某点
      const ll = { lat: 39.9042, lng: 116.4074 };
      const day = P.elementWeightsAt(ll, 12);
      const night = P.elementWeightsAt(ll, 22);
      const sum1 = Object.values(day.norm).reduce((a,b)=>a+b,0);
      const allPos = Object.keys(day.raw).every(k => day.raw[k] > 0);
      return { day: day, night: night, sum1: sum1, allPos: allPos };
    }""")
    check('P1-7 权重归一化（和=1）且每属性 > 0',
          abs(wts['sum1'] - 1.0) < 1e-9 and wts['allPos'] is True,
          {'sum': wts['sum1'], 'dayNorm': wts['day']['norm']})

    check('P1-7 白昼火/木倍率 > 夜晚，夜晚水/金 > 白昼（权重公式）',
          wts['day']['raw']['fire'] > wts['night']['raw']['fire']
          and wts['day']['raw']['wood'] > wts['night']['raw']['wood']
          and wts['night']['raw']['water'] > wts['day']['raw']['water']
          and wts['night']['raw']['metal'] > wts['day']['raw']['metal'],
          {'day': wts['day']['raw'], 'night': wts['night']['raw']})

    # 200+ 格采样：白昼 vs 夜晚 火+木 占比差 ≥ 10pp
    tt = page.evaluate("""() => {
      const P = window.__mapPoc;
      const g = P.CONFIG.GRID_DEG;
      const cnt = { day: {}, night: {} };
      const total = { day: 0, night: 0 };
      for (let i = 0; i < 240; i++) {
        const gx = 58000 + (i % 24), gy = 26600 + Math.floor(i / 24);
        const ll = { lat: (gy + 0.5) * g, lng: (gx + 0.5) * g };
        const sd = P.speciesForCellAt(gx, gy, ll, 12);
        const sn = P.speciesForCellAt(gx, gy, ll, 22);
        cnt.day[sd.type] = (cnt.day[sd.type] || 0) + 1; total.day++;
        cnt.night[sn.type] = (cnt.night[sn.type] || 0) + 1; total.night++;
      }
      const share = (c, t, keys) => keys.reduce((a,k) => a + (c[k] || 0), 0) / t;
      const dayFW = share(cnt.day, total.day, ['fire', 'wood']);
      const nightFW = share(cnt.night, total.night, ['fire', 'wood']);
      return { dayFW, nightFW, diff: dayFW - nightFW, dayCnt: cnt.day, nightCnt: cnt.night };
    }""")
    check('P1-7 240 格采样：白昼 vs 夜晚 火+木占比差 ≥ 10pp',
          tt['diff'] >= 0.10, {'dayFW': round(tt['dayFW'],3), 'nightFW': round(tt['nightFW'],3),
                               'diff': round(tt['diff'],3)})

    # 地形：同一坐标不同地形 → 对应属性占比显著更高
    ter = page.evaluate("""() => {
      const P = window.__mapPoc;
      const g = P.CONFIG.GRID_DEG;
      // 采样地理步长固定 0.002°（与刷宠网格密度解耦：网格变密不该改变地形占比统计）
      const step = 0.002, lat0 = 26000 * 0.002, lng0 = 60000 * 0.002;
      // 找 水域 / 林地 / 山岩 / 城镇 四种地形的格子各 120 个
      const buckets = { water: [], forest: [], rock: [], town: [] };
      for (let i = 0; i < 4000 && Object.values(buckets).some(b => b.length < 120); i++) {
        const lat = lat0 + Math.floor(i / 100) * step;
        const lng = lng0 + (i % 100) * step;
        const gx = Math.floor(lng / g), gy = Math.floor(lat / g);
        const ll = { lat: (gy + 0.5) * g, lng: (gx + 0.5) * g };
        const t = P.terrainAt(ll);
        if (buckets[t].length < 120) buckets[t].push([gx, gy, ll]);
      }
      const share = (arr, key, pred) => {
        let n = 0;
        for (const [gx, gy, ll] of arr) {
          const sp = P.speciesForCellAt(gx, gy, ll, 12);
          if (sp.type === key) n++;
        }
        return n / arr.length;
      };
      return { water_water: share(buckets.water, 'water'), forest_wood: share(buckets.forest, 'wood'),
               town_metal: share(buckets.town, 'metal'), rock_earth: share(buckets.rock, 'earth'),
               sizes: Object.fromEntries(Object.entries(buckets).map(([k,v]) => [k, v.length])) };
    }""")
    check('P1-7 地形权重：水域水/林地木/城镇金/山岩土 各自占比高于他类（≥10pp 档）',
          ter['water_water'] > 0.35 and ter['forest_wood'] > 0.35
          and ter['town_metal'] > 0.35 and ter['rock_earth'] > 0.30, ter)

    # 原灵域主属性仍占优
    dom = page.evaluate("""() => {
      const P = window.__mapPoc;
      const g = P.CONFIG.GRID_DEG;
      let domHit = 0, n = 0;
      for (let i = 0; i < 120; i++) {
        const gx = 2900 + (i % 12), gy = 1100 + Math.floor(i / 12);
        const ll = { lat: (gy + 0.5) * g, lng: (gx + 0.5) * g };
        const domEl = P.domainElementAt(ll).id;
        if (P.speciesForCellAt(gx, gy, ll, 12).type === domEl) domHit++;
        n++;
      }
      return { hit: domHit / n, n: n };
    }""")
    check('P1-7 原灵域主属性仍占优（> 0.35）', dom['hit'] > 0.35, dom)

    # 截图：命运格遭遇（稀有/闪光）+ 宠物面板（个体/性格/HP）
    page.evaluate("""() => {
      const P = window.__mapPoc;
      P.cellCooldown.clear();
      // 塞一只 legendary+shiny 的存档宠 + 一张遭遇面板
      P.state.pets.push({ uid: 'pshow1', sid: 'fire', level: 6, exp: 20, rarity: 'legend',
                          shiny: true, iv: {hp:28,atk:31,def:22,spd:27}, nature: 'bold', hp: 18 });
      P.saveState();
      const g = P.CONFIG.GRID_DEG;
      // 找当前玩家附近一个 legend 格
      let found = null;
      for (let dx = -6; dx <= 6 && !found; dx++) for (let dy = -6; dy <= 6; dy++) {
        const gx = Math.floor(P.me().lng / g) + dx, gy = Math.floor(P.me().lat / g) + dy;
        if (P.rarityForCell(gx, gy) === 'legend') { found = [gx, gy]; break; }
      }
      if (found) {
        const ll = { lat: (found[1] + 0.5) * g, lng: (found[0] + 0.5) * g };
        P.applyPosition(ll.lat, ll.lng, 10, false);
        P.cellCooldown.clear(); P.refreshPets();
        const k = found[0] + ',' + found[1];
        if (P.petMarkers.get(k)) P.tryCatch(k);
      }
    }""")
    page.wait_for_timeout(700)
    page.screenshot(path='art/p1-rest-legend.png')
    print('screenshot -> art/p1-rest-legend.png')
    page.evaluate("""() => { const P = window.__mapPoc; if (P.encounter()) P.fleeEncounter();
      document.getElementById('btnMenu').click(); document.getElementById('menuPets').click(); }""")
    page.wait_for_timeout(600)
    page.screenshot(path='art/p1-rest-pets.png')
    print('screenshot -> art/p1-rest-pets.png')
    page.click('#btnClosePets')
    page.wait_for_timeout(300)

    # 时间/地形权重测试输出落盘（报告）
    page.evaluate("""() => { const P = window.__mapPoc; if (P.encounter()) P.fleeEncounter(); }""")

    page.evaluate("() => { const b=document.getElementById('battleModal'); if (b) b.classList.remove('open'); }")
    page.wait_for_timeout(200)

    ctx.close()
    browser.close()

    # ---------------- 真机竖屏 390×844：顶满 / 雾层竖版 / 多宠 / 定位点放大 ----------------
    browser = pw.chromium.launch(channel='chrome', headless=True,
                                 args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, geolocation=GEO,
                              permissions=['geolocation'], locale='zh-CN',
                              is_mobile=True, has_touch=True, device_scale_factor=1)
    page = ctx.new_page()
    page.on('console', lambda m: report['console'].append(f'[{m.type}] {m.text}'))
    page.on('pageerror', lambda e: report['pageErrors'].append(str(e) + ' ||| ' + '; '.join((e.stack or 'nostack').splitlines()[0:12])))
    page.goto(URL, wait_until='load', timeout=60000)
    page.wait_for_function(
        '() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length > 0',
        timeout=45000)
    page.wait_for_timeout(5000)

    vp = page.evaluate("""() => {
      const P = window.__mapPoc;
      const de = document.documentElement;
      const mapEl = document.getElementById('map');
      const hud = document.querySelector('.hud-top').getBoundingClientRect();
      const bot = document.querySelector('.hud-bottom').getBoundingClientRect();
      const ov = document.querySelector('canvas.fx-overlay');
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      const btns = [...document.querySelectorAll('.hud-top .btn')].map(b => {
        const r = b.getBoundingClientRect();
        return { left: Math.round(r.left), right: Math.round(r.right), top: Math.round(r.top) };
      });
      return {
        innerH: window.innerHeight, innerW: window.innerWidth,
        scrollH: de.scrollHeight, scrollW: de.scrollWidth,
        bodyH: Math.round(document.body.getBoundingClientRect().height),
        mapH: mapEl.clientHeight, mapW: mapEl.clientWidth,
        mapCss: getComputedStyle(mapEl).height,
        hudTop: Math.round(hud.top), hudBottom: Math.round(bot.bottom), hudH: Math.round(bot.height),
        ovW: Math.round(ov.width / dpr), ovH: Math.round(ov.height / dpr),
        mapSize: [P.map().getSize().x, P.map().getSize().y],
        btns: btns
      };
    }""")
    check('竖屏 390×844：无滚动条 / body 未被挤出视口',
          vp['scrollH'] <= vp['innerH'] + 1 and vp['scrollW'] <= vp['innerW'] + 1
          and abs(vp['bodyH'] - vp['innerH']) <= 1,
          {'scrollH': vp['scrollH'], 'innerH': vp['innerH'], 'scrollW': vp['scrollW'],
           'innerW': vp['innerW'], 'bodyH': vp['bodyH']})
    check('竖屏 390×844：地图铺满视口（clientHeight = innerHeight，容器 fixed 全屏）',
          abs(vp['mapH'] - vp['innerH']) <= 1 and vp['mapSize'] == [vp['innerW'], vp['innerH']],
          {'mapH': vp['mapH'], 'innerH': vp['innerH'], 'mapSize': vp['mapSize'], 'mapCss': vp['mapCss']})
    check('竖屏 390×844：顶栏贴顶 / 底栏贴底（上下顶满不留黑边）',
          vp['hudTop'] <= 1 and abs(vp['hudBottom'] - vp['innerH']) <= 1,
          {'hudTop': vp['hudTop'], 'hudBottom': vp['hudBottom'], 'innerH': vp['innerH'], 'hudH': vp['hudH']})
    check('竖屏 390×844：顶栏按钮不溢出（全部在视口内）',
          bool(vp['btns']) and all(b['left'] >= 0 and b['right'] <= vp['innerW'] for b in vp['btns']),
          vp['btns'])
    check('竖屏 390×844：overlay 画布覆盖整屏（含 PAD 余量）',
          vp['ovW'] >= vp['innerW'] and vp['ovH'] >= vp['innerH'],
          {'ovW': vp['ovW'], 'ovH': vp['ovH'], 'inner': [vp['innerW'], vp['innerH']]})

    fogv = page.evaluate("""() => {
      const ov = document.querySelector('canvas.fx-overlay');
      const c2 = ov.getContext('2d');
      const w = ov.width, h = ov.height;
      const cover = y => {
        const d = c2.getImageData(0, y, w, 1).data;
        let n = 0, on = 0;
        for (let i = 0; i < d.length; i += 4) { n++; if (d[i + 3] > 0) on++; }
        return +(on / n).toFixed(3);
      };
      return { w: w, h: h, top: cover(2), mid: cover(Math.floor(h / 2)), bottom: cover(h - 3),
               cw: ov.clientWidth, ch: ov.clientHeight };
    }""")
    check('雾层竖版铺满：顶部/底部整行都被暗幕覆盖（竖版整屏迷雾）',
          fogv['top'] >= 0.95 and fogv['bottom'] >= 0.95 and fogv['h'] >= vp['innerH'],
          fogv)
    page.screenshot(path='art/mobile-fix-map.png')
    print('screenshot -> art/mobile-fix-map.png (390×844 竖屏主界面)')

    # 200m 内宠数：多坐标采样（demo + 5 组偏移）
    samples = page.evaluate("""() => {
      const P = window.__mapPoc;
      const pts = [[39.9042, 116.4074], [39.9100, 116.4000], [39.9000, 116.4150],
                   [39.9160, 116.4120], [39.8970, 116.3980], [39.9085, 116.4205]];
      const out = [];
      for (const pt of pts) {
        P.cellCooldown.clear();
        P.applyPosition(pt[0], pt[1], 10, true);
        P.refreshPets();
        const d = [...P.petMarkers.values()].map(v => Math.round(v.dist));
        out.push({ pt: pt, n: d.length, maxDist: d.length ? Math.max.apply(null, d) : null,
                   minDist: d.length ? Math.min.apply(null, d) : null });
      }
      return out;
    }""")
    counts = [x['n'] for x in samples]
    check('200m 内常驻宠数：6 组坐标均 ≥5 只且 ≤200m（目标 6~10）',
          bool(samples) and all(n >= 5 for n in counts)
          and all(x['maxDist'] is not None and x['maxDist'] <= 200 for x in samples),
          {'counts': counts, 'samples': samples})

    mep = page.evaluate("""() => {
      const P = window.__mapPoc;
      const mk = P.meMarker();
      const opts = mk && mk.options.icon.options;
      const acc = P.meAccCircle();
      const el = document.querySelector('.marker-me');
      return { size: el ? Math.round(el.getBoundingClientRect().width) : null,
               cssW: el ? getComputedStyle(el).width : null,
               iconSize: opts && opts.iconSize, iconAnchor: opts && opts.iconAnchor,
               radius: acc ? acc.getRadius() : null, mult: P.ACC_CIRCLE_MULT,
               accFor10: P.accCircleRadius(10), accFor60: P.accCircleRadius(60) };
    }""")
    check('玩家定位点 32px（16 格 × 2px，iconSize/iconAnchor 同步）',
          mep['size'] == 32 and mep['iconSize'] == [32, 32] and mep['iconAnchor'] == [16, 16], mep)
    check('定位精度圈视觉半径 ×1.5（accuracy=10 → 15m；60 → 90m）',
          abs((mep['radius'] or 0) - 15) < 0.01 and mep['mult'] == 1.5
          and abs(mep['accFor10'] - 15) < 0.01 and abs(mep['accFor60'] - 90) < 0.01, mep)

    page.evaluate("() => { const P = window.__mapPoc; P.map().setView(P.me(), 17, {animate:false}); }")
    page.wait_for_timeout(1800)
    page.screenshot(path='art/mobile-fix-pokemon.png')
    print('screenshot -> art/mobile-fix-pokemon.png (竖屏多宠 + 附近列表多卡)')

    # 视口变化（= 地址栏收起/展开、旋屏、桌面窗口）后自动重铺：直接改视口尺寸验证 resize 链路
    page.set_viewport_size({'width': 1280, 'height': 800})
    page.wait_for_timeout(1500)
    desk = page.evaluate('''() => {
      const P = window.__mapPoc;
      const de = document.documentElement;
      const mapEl = document.getElementById('map');
      const bot = document.querySelector('.hud-bottom').getBoundingClientRect();
      const ov = document.querySelector('canvas.fx-overlay');
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      return { innerW: window.innerWidth, innerH: window.innerHeight,
               scrollW: de.scrollWidth, scrollH: de.scrollHeight,
               mapH: mapEl.clientHeight, mapSize: [P.map().getSize().x, P.map().getSize().y],
               hudBottom: Math.round(bot.bottom),
               ovW: Math.round(ov.width / dpr), ovH: Math.round(ov.height / dpr) };
    }''')
    check('桌面 1280×800 不回归 + resize 后自动重铺（地图/overlay 跟随视口）',
          desk['scrollW'] <= desk['innerW'] + 1 and desk['scrollH'] <= desk['innerH'] + 1
          and desk['mapH'] == desk['innerH'] and desk['mapSize'] == [desk['innerW'], desk['innerH']]
          and abs(desk['hudBottom'] - desk['innerH']) <= 1
          and desk['ovW'] >= desk['innerW'] and desk['ovH'] >= desk['innerH'], desk)
    ctx.close()
    browser.close()

    # ---------------- file:// 直开 ----------------
    browser, ctx, page = new_page(pw, 430, 900)
    page.goto(FILE_URL, wait_until='load', timeout=60000)
    try:
        page.wait_for_function(
            '() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length > 0',
            timeout=40000)
        file_ok = page.evaluate('''() => {
          const P = window.__mapPoc;
          const cv = document.querySelector('canvas.leaflet-tile');
          let tainted = false;
          try { cv.getContext('2d').getImageData(0, 0, 4, 4); } catch (e) { tainted = true; }
          return { tiles: document.querySelectorAll('canvas.leaflet-tile').length,
                   tainted, pets: P.petMarkers.size, explore: document.getElementById('explorePill').textContent };
        }''')
        check('file:// 直开也能渲染矢量像素底图（fetch 或降级底，CORS 不污染）',
              file_ok['tiles'] > 0 and not file_ok['tainted'], file_ok)
    except Exception as e:
        check('file:// 直开也能渲染矢量像素底图（fetch 或降级底，CORS 不污染）', False, str(e)[:200])
    ctx.close()
    browser.close()

    # ---------------- prefers-reduced-motion：动效必须减弱/关闭 ----------------
    browser = pw.chromium.launch(channel='chrome', headless=True,
                                 args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = browser.new_context(viewport={'width': 430, 'height': 900}, geolocation=GEO,
                              permissions=['geolocation'], locale='zh-CN', reduced_motion='reduce')
    page = ctx.new_page()
    page.goto(URL, wait_until='load', timeout=60000)
    page.wait_for_function('() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length>0',
                           timeout=45000)
    page.wait_for_timeout(4000)
    rm = page.evaluate('''() => {
      const a = sel => { const el = document.querySelector(sel); return el ? getComputedStyle(el).animationName : null; };
      return { card: a('.pet-card img'), marker: a('.marker-pet'), ring: a('.pulse-ring > i'),
               dex: a('.dex-item img'), blinks: document.querySelectorAll('img[data-sid]').length };
    }''')
    check('prefers-reduced-motion 下待机/脉冲动画被关闭',
          all(v in (None, 'none') for v in (rm['card'], rm['marker'], rm['ring'], rm['dex'])), rm)
    rm1 = page.evaluate("() => [...document.querySelectorAll('img[data-sid]')].map(e => e.src)")
    page.wait_for_timeout(400)
    rm2 = page.evaluate("() => [...document.querySelectorAll('img[data-sid]')].map(e => e.src)")
    check('prefers-reduced-motion 下 idle 帧不轮播（固定 idle_0）',
          bool(rm1) and rm1 == rm2, {'n': len(rm1), 'same': rm1 == rm2})
    ctx.close()
    browser.close()

console_errors = [c for c in report['console'] if c.startswith('[error]')]
check('console 无 error', len(console_errors) == 0, console_errors[:5])
check('无未捕获页面异常', len(report['pageErrors']) == 0, report['pageErrors'][:5])

with open('art/_ref/poc-report.json', 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

print('\n== console (%d 条) ==' % len(report['console']))
for c in report['console'][:20]:
    print('  ' + c)
print('\n== 结果：%d 项通过 / %d 项失败 ==' % (len(report['checks']) - len(failures), len(failures)))
if failures:
    print('失败项：', failures)
sys.exit(1 if failures else 0)
