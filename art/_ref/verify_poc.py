# 大地图 POC 无头验收 v2：Playwright + 系统 Chrome（--no-proxy-server，绕开失效的系统代理）
# 覆盖：像素瓦片 / 灵域 / 迷雾 / 道馆补给站 / 5 只精灵 / 200m 圈 / 捕捉 / 对战 / file:// 模式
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
    print(('[PASS] ' if ok else '[FAIL] ') + name + ('  -> ' + str(detail) if detail is not None else ''))


def new_page(pw, width, height):
    browser = pw.chromium.launch(channel='chrome', headless=True,
                                 args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = browser.new_context(viewport={'width': width, 'height': height},
                              geolocation=GEO, permissions=['geolocation'], locale='zh-CN')
    page = ctx.new_page()
    page.on('console', lambda m: report['console'].append(f'[{m.type}] {m.text}'))
    page.on('pageerror', lambda e: report['pageErrors'].append(str(e)))
    return browser, ctx, page


PIXEL_CHECK_JS = '''() => {
  const P = window.__mapPoc;
  const tiles = [...document.querySelectorAll('canvas.leaflet-tile')];
  const palSet = new Set(P.PAL.map(c => c.join(',')));
  let badPx = 0, totalPx = 0, uniformBlocks = true;
  for (const cv of tiles.slice(0, 3)) {
    const ctx = cv.getContext('2d');
    const w = cv.width, h = cv.height;
    const d = ctx.getImageData(0, 0, w, h).data;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4;
      totalPx++;
      if (!palSet.has(d[i] + ',' + d[i+1] + ',' + d[i+2])) badPx++;
    }
    for (let by = 0; by < h; by += 4) for (let bx = 0; bx < w; bx += 4) {
      const i0 = (by * w + bx) * 4;
      const r0 = d[i0], g0 = d[i0+1], b0 = d[i0+2];
      for (let dy = 0; dy < 4 && uniformBlocks; dy++) for (let dx = 0; dx < 4; dx++) {
        const i = ((by+dy) * w + bx+dx) * 4;
        if (d[i] !== r0 || d[i+1] !== g0 || d[i+2] !== b0) { uniformBlocks = false; break; }
      }
    }
  }
  return { tileCount: tiles.length, badPx, totalPx, uniformBlocks, palSize: P.PAL.length };
}'''

SPECKLE_JS = """async () => {
  const P = window.__mapPoc;
  const m = P.map();
  const PAL = {
    VOID: [5,7,15], LAND: [11,16,32], BLOCK: [19,27,47], LAND_MID: [26,37,66], LAND_HIGH: [38,51,90],
    ROAD_DIM: [107,127,168], ROAD: [143,169,214], INK: [219,231,255], WATER_DEEP: [10,42,68],
    WATER_MID: [18,63,99], WATER_LIGHT: [43,127,168], GREEN_DEEP: [16,50,31], GREEN: [27,92,52],
    GREEN_LIGHT: [42,122,69], GOLD_DIM: [138,100,32], GOLD: [216,165,58]
  };
  /* 改前的 quantize（7 档灰度 + 0.22~0.42 反相提亮），仅作对比基线 */
  function qOld(r, g, b) {
    const mx = Math.max(r, g, b), mn = Math.min(r, g, b);
    const d = mx - mn, l = (mx + mn) / 510;
    if (d >= 22 && l < 0.94) {
      let h = 0;
      if (mx === r) h = 60 * (((g - b) / d) % 6);
      else if (mx === g) h = 60 * ((b - r) / d + 2);
      else h = 60 * ((r - g) / d + 4);
      if (h < 0) h += 360;
      if (h >= 165 && h < 275) return l > 0.88 ? PAL.WATER_LIGHT : (l > 0.5 ? PAL.WATER_MID : PAL.WATER_DEEP);
      if (h >= 75 && h < 165) return l > 0.74 ? PAL.GREEN_LIGHT : (l > 0.6 ? PAL.GREEN : PAL.GREEN_DEEP);
      if (h >= 30 && h < 75) return l > 0.72 ? PAL.GOLD : PAL.GOLD_DIM;
      return PAL.LAND_HIGH;
    }
    if (l >= 0.985) return PAL.ROAD;
    if (l >= 0.95) return PAL.LAND;
    if (l >= 0.90) return PAL.BLOCK;
    if (l >= 0.78) return PAL.LAND_MID;
    if (l >= 0.60) return PAL.LAND_HIGH;
    if (l >= 0.42) return PAL.ROAD_DIM;
    if (l >= 0.22) return PAL.INK;
    return PAL.VOID;
  }
  function loadImg(url) {
    return new Promise((res, rej) => {
      const im = new Image();
      im.crossOrigin = 'anonymous';
      im.onload = () => res(im);
      im.onerror = () => rej(new Error('tile load fail'));
      im.src = url;
    });
  }
  function grid(im, fn) {
    const N = 64;
    const cv = document.createElement('canvas');
    cv.width = N; cv.height = N;
    const c = cv.getContext('2d', { willReadFrequently: true });
    c.imageSmoothingEnabled = false;
    c.drawImage(im, 0, 0, N, N);
    const id = c.getImageData(0, 0, N, N);
    const px = [];
    for (let i = 0; i < id.data.length; i += 4) {
      const col = fn(id.data[i], id.data[i + 1], id.data[i + 2]);
      px.push(col[0] + ',' + col[1] + ',' + col[2]);
    }
    return { px, N };
  }
  function speckles(g) {
    const px = g.px, N = g.N;
    let n = 0;
    for (let y = 1; y < N - 1; y++) {
      for (let x = 1; x < N - 1; x++) {
        const i = y * N + x, c = px[i];
        if (c !== px[i - 1] && c !== px[i + 1] && c !== px[i - N] && c !== px[i + N]) n++;
      }
    }
    return n;
  }
  function tileUrl(z, sub) {
    const c = m.getCenter(), n = Math.pow(2, z);
    const tx = Math.floor((c.lng + 180) / 360 * n);
    const latRad = c.lat * Math.PI / 180;
    const ty = Math.floor((1 - Math.log(Math.tan(latRad) + 1 / Math.cos(latRad)) / Math.PI) / 2 * n);
    return P.CONFIG.TILE.url.replace('{s}', sub).replace('{x}', tx).replace('{y}', ty).replace('{z}', z);
  }
  const out = {};
  for (const z of [16, 18]) {
    const im = await loadImg(tileUrl(z, String((z % 4) + 1)));
    const a = grid(im, qOld), b = grid(im, P.quantize);
    out['z' + z] = { oldSpeckles: speckles(a), newSpeckles: speckles(b),
                     oldColors: new Set(a.px).size, newColors: new Set(b.px).size };
  }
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
    page.goto(URL, wait_until='load', timeout=60000)
    page.wait_for_function(
        '() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length > 0',
        timeout=45000)
    page.wait_for_timeout(6000)

    px = page.evaluate(PIXEL_CHECK_JS)
    info = page.evaluate(STATE_JS)

    check('leaflet 已加载', info['leaflet'] == 'object', info['leaflet'])
    check('瓦片全部落在 16 色调色盘内', px['badPx'] == 0, f"{px['badPx']}/{px['totalPx']} 越界")
    check('瓦片是 4x4 像素块（无抗锯齿）', px['uniformBlocks'], px['uniformBlocks'])
    check('调色盘正好 16 色', px['palSize'] == 16, px['palSize'])
    check('像素瓦片数量 > 0', px['tileCount'] > 0, px['tileCount'])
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
    check('道馆/补给站已生成', info['poiCount'] > 0, info['poiCount'])
    check('缩放限制 15~18', info['zoomLimits'] == [15, 18], info['zoomLimits'])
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
    check('WGS-84 → GCJ-02 纠偏生效（400~900m 且偏东北）',
          400 <= off <= 900 and mlat > wlat and mlng > wlng, f'{off:.0f}m')

    # 灵域：关雾后统计覆盖层（弱填充 alpha≈0.08 + 只在异属性交界画 1.5px 细线 alpha≈0.5）
    page.evaluate("() => { window.__mapPoc.noFog = true; window.__mapPoc.redraw(); }")
    page.wait_for_timeout(600)   # 等 rAF 重绘完成再读画布
    dom = page.evaluate("""() => {
      const ov = document.querySelector('canvas.fx-overlay');
      const d = ov.getContext('2d').getImageData(0, 0, ov.width, ov.height).data;
      const elems = { metal: [216,165,58], wood: [42,122,69], water: [43,127,168],
                      fire: [239,68,68], earth: [176,125,63] };
      const fill = {}, edge = {};
      for (const k in elems) { fill[k] = 0; edge[k] = 0; }
      const keys = Object.keys(elems);
      for (let i = 0; i < d.length; i += 8) {
        const a = d[i+3], r = d[i], g = d[i+1], b = d[i+2];
        if (a < 8) continue;
        /* 低 alpha 填充经过预乘/反预乘会漂 ±6，所以取最近属性色 + 容差 */
        let best = null, bd = 1e9;
        for (const k of keys) {
          const c = elems[k];
          const dd = Math.abs(r-c[0]) + Math.abs(g-c[1]) + Math.abs(b-c[2]);
          if (dd < bd) { bd = dd; best = k; }
        }
        if (best === null) continue;
        if (bd <= 40 && a >= 14 && a <= 32) fill[best]++;
        else if (bd <= 6 && a >= 105 && a <= 155) edge[best]++;
      }
      return { fill, edge };
    }""")
    fills = [k for k, v in dom['fill'].items() if v > 20]
    edges = [k for k, v in dom['edge'].items() if v > 3]
    fsum, esum = sum(dom['fill'].values()), sum(dom['edge'].values())
    check('灵域弱填充 alpha≈0.08 生效（关雾统计）', len(fills) >= 1,
          {'fill': dom['fill'], 'present': fills})
    check('灵域只在异属性交界画细线（alpha≈0.5）', len(edges) >= 1,
          {'edge': dom['edge'], 'present': edges})
    check('灵域不再是每格四边粗框（细线像素 << 填充像素）', esum < fsum * 0.2,
          {'edgeSum': esum, 'fillSum': fsum, 'ratio': round(esum / max(fsum, 1), 4)})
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
    check('迷雾=整张暗幕（单一 alpha 占主导）+ 已探索区镂空',
          fog['mode'] in range(130, 170) and fog['modeShare'] > 0.35 and fog['holes'] > 200, fog)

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

    a_old = ring_alpha(0.10)    # 改前的圈内填充
    a_new = ring_alpha(0.055)   # 改后
    check('200m 圈内填充已弱化（A/B 实测 0.10 vs 0.055，圈心 alpha 下降 ≥5）',
          a_new < a_old - 5 and a_new < 50, {'old(0.10)': a_old, 'new(0.055)': a_new})

    # 底图量化降噪：真实瓦片上孤立噪点 / 用色数都下降
    sp = page.evaluate(SPECKLE_JS)
    o_sum = sum(v['oldSpeckles'] for v in sp.values())
    n_sum = sum(v['newSpeckles'] for v in sp.values())
    red = (1 - n_sum / o_sum) if o_sum else 0
    check('底图量化降噪：孤立噪点下降 ≥20%（真实瓦片 old vs new）', red >= 0.20,
          {'perTile': sp, 'oldTotal': o_sum, 'newTotal': n_sum, 'reduction': '%.0f%%' % (red * 100)})
    check('底图量化降噪：用色数也下降（街区更整块）',
          all(v['newColors'] <= v['oldColors'] for v in sp.values()),
          {z: [v['oldColors'], v['newColors']] for z, v in sp.items()})

    # ---- 缩放极限：z15 / z18 都要有像素化瓦片 ----
    zoom_ok = {}
    for z in (15, 18):
        page.evaluate('(z) => { window.__mapPoc.map().setZoom(z, {animate:false}); }', z)
        page.wait_for_timeout(2600)
        r = page.evaluate(PIXEL_CHECK_JS)
        zoom_ok[z] = r
    check('z15 / z18 极限缩放都有像素化瓦片',
          all(v['tileCount'] > 0 and v['badPx'] == 0 for v in zoom_ok.values()), zoom_ok)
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

    # ---- 交互：捕捉（强制成功）----
    caught = page.evaluate('''() => {
      const P = window.__mapPoc;
      const k = [...P.petMarkers.keys()][0];
      if (!k) return null;
      const before = { dex: Object.keys(P.state.dex).length, pets: P.state.pets.length };
      const rnd = Math.random; Math.random = () => 0.001;   // 必定捕捉成功
      P.tryCatch(k);
      Math.random = rnd;
      return { before, after: { dex: Object.keys(P.state.dex).length, pets: P.state.pets.length },
               toast: document.getElementById('toast').textContent,
               dexText: document.getElementById('dexCount').textContent,
               petBadge: document.getElementById('petCount').textContent };
    }''')
    check('点宠物能捕捉成功并入库',
          caught and caught['after']['pets'] == caught['before']['pets'] + 1, caught)
    check('捕捉后图鉴/宠物角标更新',
          caught and caught['dexText'] == '1/5' and caught['petBadge'] == '1', caught)

    # ---- 交互：对战 ----
    page.click('#btnBattle')
    page.wait_for_timeout(600)
    battle_ok = page.evaluate('''() => {
      const modalOpen = document.getElementById('battleModal').classList.contains('open');
      const title = document.getElementById('battleTitle').textContent;
      const myName = document.getElementById('myName').textContent;
      const enemyName = document.getElementById('enemyName').textContent;
      return { modalOpen, title, myName, enemyName };
    }''')
    page.click('#btnAttack')
    page.wait_for_timeout(900)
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
    for _ in range(12):
        label = page.evaluate('() => document.getElementById("btnAttack").textContent.trim()')
        if label in ('再战一场', '再来一次'):
            end_label = label
            break
        page.click('#btnAttack')
        page.wait_for_timeout(600)
    check('战斗可正常结束并给出结果按钮', end_label in ('再战一场', '再来一次'), end_label)
    page.screenshot(path='art/ui-battle.png')
    page.click('#btnCloseBattle')
    page.wait_for_timeout(300)

    # ---- 交互：图鉴 ----
    page.click('#btnDex')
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

    # ---- 交互：道馆/补给站 popup ----
    page.evaluate('''() => { const m = window.__mapPoc.map(); m.setView(window.__mapPoc.me(), 17, {animate:false}); }''')
    page.wait_for_timeout(2500)
    target = page.evaluate('''() => {
      const P = window.__mapPoc;
      if (!P.poiMarkers.length) return null;
      const ll = P.poiMarkers[0].getLatLng();
      P.map().setView(ll, 17, {animate:false});
      return [ll.lat, ll.lng];
    }''')
    page.wait_for_timeout(1800)   # moveend → refreshPoi 重建标记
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
               icon: best.options.icon.options.iconUrl.slice(0, 30) };
    }''')
    check('道馆/补给站可点出名称+类型', bool(poi) and bool(poi['text']), poi)
    page.wait_for_timeout(700)
    page.screenshot(path='art/ui-poi.png')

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
    need_kf = ['idleBob', 'hitFlash', 'hitShake', 'dmgFloat', 'victoryJump', 'hlRing', 'ringPulse']
    check('动效关键帧齐备（待机/闪白/震动/飘字/胜利/高亮环/脉冲）',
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

    # ---- 待机：眨眼帧由网格派生 + idleBob 生效 ----
    blink = page.evaluate('''() => {
      const P = window.__mapPoc;
      const sp = P.CONFIG.SPECIES[0];
      const a = P.spriteDataURL(sp, false), b = P.spriteDataURL(sp, true);
      const mk = document.querySelector('.marker-pet');
      return {
        sameUrl: a === b,
        anim: mk ? getComputedStyle(mk).animationName : null,
        blinkImgs: document.querySelectorAll('img[data-sid]').length,
        cacheKeys: Object.keys(P.spriteCache)
      };
    }''')
    check('待机眨眼帧由 32×32 网格派生（未改 sprites.json）',
          (not blink['sameUrl']) and blink['blinkImgs'] > 0 and any('#' in k for k in blink['cacheKeys']), blink)
    check('地图 marker 待机呼吸动画（idleBob）',
          'idleBob' in (blink['anim'] or ''), blink['anim'])

    # marker 呼吸动画不能抢走 Leaflet 的内联 transform（否则所有宠物吸到 (0,0)）
    pos = page.evaluate('''() => {
      const P = window.__mapPoc;
      const entry = [...P.petMarkers.entries()][0];
      if (!entry) return null;
      const mk = entry[1].marker;
      const el = mk.getElement();
      const r = el.getBoundingClientRect();
      const mapR = P.map().getContainer().getBoundingClientRect();
      const exp = P.map().latLngToContainerPoint(mk.getLatLng());
      const cx = r.left + r.width / 2 - mapR.left, cy = r.top + r.height / 2 - mapR.top;
      return { dx: Math.round(cx - exp.x), dy: Math.round(cy - exp.y),
               anim: getComputedStyle(el).animationName };
    }''')
    check('marker 待机动画不影响定位（与 latLngToContainerPoint 误差 ≤3px）',
          bool(pos) and abs(pos['dx']) <= 3 and abs(pos['dy']) <= 3, pos)

    # ---- 受击：飘字 + 震动 + 闪白 ----
    page.click('#btnBattle')
    page.wait_for_timeout(400)
    page.click('#btnAttack')
    page.wait_for_timeout(90)
    fx = page.evaluate('''() => {
      const ef = document.getElementById('enemyFighter');
      const fl = [...document.querySelectorAll('.dmg-float')];
      return { n: fl.length, hostAnim: getComputedStyle(ef).animationName,
               imgAnim: getComputedStyle(ef.querySelector('img')).animationName,
               cls: fl.map(e => e.className), text: fl.map(e => e.textContent) };
    }''')
    check('受击同时触发：伤害飘字 + 容器震动 + 精灵闪白',
          fx['n'] >= 1 and fx['hostAnim'] == 'hitShake' and fx['imgAnim'] == 'hitFlash'
          and fx['text'][0].startswith('-'), fx)
    check('飘字按克制着色（普通 / 克制 strong / 被抵抗 weak 三档类名）',
          all(c.replace('dmg-float', '').strip() in ('', 'strong', 'weak') for c in fx['cls']), fx['cls'])
    page.screenshot(path='art/ui-battle.png')
    print('screenshot -> art/ui-battle.png (受击瞬间：飘字/闪白/震动)')

    # ---- 胜利演出 ----
    page.evaluate('() => { const b = window.__mapPoc.battle(); if (b) b.enemyHp = 1; }')
    page.wait_for_timeout(700)
    page.click('#btnAttack')
    page.wait_for_timeout(700)
    vic = page.evaluate('''() => ({
      bannerCls: document.getElementById('battleBanner').className,
      banner: document.getElementById('battleBanner').textContent,
      winAnim: getComputedStyle(document.getElementById('myFighter').querySelector('img')).animationName,
      label: document.getElementById('btnAttack').textContent,
      disabled: document.getElementById('btnAttack').disabled,
      phase: (window.__mapPoc.battle() || {}).phase
    })''')
    check('胜利小演出：横幅 + 精灵跳一下（victoryJump）',
          'show' in vic['bannerCls'] and 'EXP' in vic['banner'] and vic['winAnim'] == 'victoryJump', vic)
    check('战斗按钮由状态机统一管理（ENDED 后才给重开文案）',
          vic['phase'] == 'ENDED' and vic['label'] in ('再战一场', '再来一次') and not vic['disabled'], vic)
    page.screenshot(path='art/ui-battle-win.png')
    print('screenshot -> art/ui-battle-win.png (胜利横幅)')
    page.click('#btnCloseBattle')
    page.wait_for_timeout(250)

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
    page.evaluate('() => { const b = window.__mapPoc.battle(); if (b) b.enemyHp = 1; }')
    page.click('#btnAttack')
    page.wait_for_timeout(800)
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
    page.click('#btnCloseBattle')
    page.wait_for_timeout(250)

    # ---- 补给站：领取 → 捕捉 +15% → 冷却 ----
    stop = page.evaluate('''() => {
      const P = window.__mapPoc;
      const sg = P.CONFIG.STOP_GRID_DEG;
      const me = P.me();
      const gx0 = Math.floor(me.lng / sg), gy0 = Math.floor(me.lat / sg);
      for (let r = 0; r <= 4; r++) {
        for (let dx = -r; dx <= r; dx++) for (let dy = -r; dy <= r; dy++) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
          const gx = gx0 + dx, gy = gy0 + dy;
          if (P.rand01(gx, gy, 101) >= P.CONFIG.STOP_CHANCE) continue;
          return { key: 's:' + gx + ',' + gy,
                   lat: (gy + 0.2 + P.rand01(gx, gy, 103) * 0.6) * sg,
                   lng: (gx + 0.2 + P.rand01(gx, gy, 107) * 0.6) * sg };
        }
      }
      return null;
    }''')
    page.evaluate('(s) => { if (s) window.__mapPoc.map().setView([s.lat, s.lng], 17, {animate:false}); }', stop)
    page.wait_for_timeout(1800)
    stop_key = stop['key'] if stop else None
    page.evaluate('(k) => { const d = window.__mapPoc.poiData.get(k); if (d) d.marker.openPopup(); }', stop_key)
    page.wait_for_timeout(400)
    page.click('.leaflet-popup-content [data-act="stop"]')
    page.wait_for_timeout(400)
    claim = page.evaluate('''() => {
      const P = window.__mapPoc;
      const el = document.getElementById('bonusPill');
      const pop = document.querySelector('.leaflet-popup-content');
      const saved = JSON.parse(localStorage.getItem(P.CONFIG.STORAGE_KEY) || '{}');
      return { display: getComputedStyle(el).display, text: el.textContent,
               catchBonus: P.state.catchBonus, savedBonus: saved.catchBonus,
               savedStops: Object.keys(saved.stops || {}).length,
               pop: pop ? pop.textContent.trim() : null,
               hasBtn: !!(pop && pop.querySelector('[data-act="stop"]')) };
    }''')
    check('补给站「领取补给」→ 捕捉 +15% 小标 + 写入 localStorage',
          claim['catchBonus'] and claim['savedBonus'] and claim['display'] in ('inline-flex', 'flex')
          and '15' in claim['text'] and claim['savedStops'] >= 1, claim)
    check('领取后 popup 变冷却剩余、按钮消失', (not claim['hasBtn']) and '冷却' in (claim['pop'] or ''), claim)
    again = page.evaluate('''() => {
      const P = window.__mapPoc;
      const k = Object.keys(P.state.stops)[0];
      const r = P.claimStop(k);
      return { r: r, toast: document.getElementById('toast').textContent,
               left: P.stopCooldownLeft(k), ms: P.CONFIG.STOP_COOLDOWN_MS };
    }''')
    check('冷却期内重复领取被拒并提示剩余时间',
          again['r'] is False and '冷却' in again['toast'] and 0 < again['left'] <= again['ms'], again)
    page.wait_for_timeout(300)
    page.screenshot(path='art/ui-poi.png')
    print('screenshot -> art/ui-poi.png')

    # 加成真的生效：Math.random 固定在 chance+0.10（无加成必失败，有加成必成功）
    page.evaluate('() => { const P = window.__mapPoc; P.map().setView(P.me(), 17, {animate:false}); P.refreshPets(); }')
    page.wait_for_timeout(1200)
    bonus = page.evaluate('''() => {
      const P = window.__mapPoc;
      const keys = [...P.petMarkers.keys()];
      if (!keys.length) return { skip: 'no pet' };
      const k = keys[0], sp = P.petMarkers.get(k).species;
      const before = P.state.pets.length;
      const rnd = Math.random;
      Math.random = () => sp.chance + 0.10;
      P.tryCatch(k);
      Math.random = rnd;
      return { before: before, after: P.state.pets.length, chance: sp.chance,
               bonusNow: P.state.catchBonus,
               pill: document.getElementById('bonusPill').textContent,
               display: getComputedStyle(document.getElementById('bonusPill')).display };
    }''')
    check('加成提升实际成功率：随机数落在 chance+0.10 仍捕捉成功，且用一次即清',
          (not bonus.get('skip')) and bonus['after'] == bonus['before'] + 1
          and bonus['bonusNow'] is False, bonus)
    check('加成用掉后 HUD 转冷却剩余（不再显示 +15%）',
          '冷却' in bonus['pill'] and bonus['display'] in ('inline-flex', 'flex'), bonus)
    page.evaluate('() => { window.__mapPoc.refreshPets(); }')
    page.wait_for_timeout(900)
    nob = page.evaluate('''() => {
      const P = window.__mapPoc;
      const keys = [...P.petMarkers.keys()];
      if (!keys.length) return { skip: 'no pet' };
      const k = keys[0], sp = P.petMarkers.get(k).species;
      const before = P.state.pets.length;
      const rnd = Math.random;
      Math.random = () => sp.chance + 0.10;
      P.tryCatch(k);
      Math.random = rnd;
      return { before: before, after: P.state.pets.length,
               toast: document.getElementById('toast').textContent };
    }''')
    check('无加成时同一随机数确实捕捉失败（A/B 反证 +15% 生效）',
          (not nob.get('skip')) and nob['after'] == nob['before'], nob)

    # ---- 技术债 ----
    cache = page.evaluate('''() => {
      const P = window.__mapPoc;
      const v = [...P.tileCache().values()];
      return { n: v.length, types: [...new Set(v.map(x => typeof x))],
               allCanvas: v.every(x => x && x.tagName === 'CANVAS'),
               hasString: v.some(x => typeof x === 'string'), max: P.TILE_CACHE_MAX };
    }''')
    check('瓦片缓存改存离屏 canvas 引用（不再存 base64 dataURL），LRU 上限 240',
          cache['n'] > 0 and cache['allCanvas'] and not cache['hasString'] and cache['max'] == 240, cache)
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
        check('file:// 直开也能像素化（CORS 未被污染）',
              file_ok['tiles'] > 0 and not file_ok['tainted'], file_ok)
    except Exception as e:
        check('file:// 直开也能像素化（CORS 未被污染）', False, str(e)[:200])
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
