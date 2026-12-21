# 大地图 POC 无头验收 v2：Playwright + 系统 Chrome（--no-proxy-server，绕开失效的系统代理）
# 覆盖：像素瓦片 / 灵域 / 迷雾 / 道馆补给站 / 5 只精灵 / 200m 圈 / 捕捉 / 对战 / file:// 模式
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

    # 灵域色块：关雾后统计覆盖层 canvas 里 5 种属性色的像素（坐标无关）
    page.evaluate("() => { window.__mapPoc.noFog = true; window.__mapPoc.redraw(); }")
    page.wait_for_timeout(600)   # 等 rAF 重绘完成再读画布
    dom = page.evaluate("""() => {
      const ov = document.querySelector('canvas.fx-overlay');
      const d = ov.getContext('2d').getImageData(0, 0, ov.width, ov.height).data;
      const elems = { metal: [216,165,58], wood: [42,122,69], water: [43,127,168],
                      fire: [239,68,68], earth: [176,125,63] };
      const fill = {}, edge = {};
      for (const k in elems) { fill[k] = 0; edge[k] = 0; }
      for (let i = 0; i < d.length; i += 8) {
        const a = d[i+3], r = d[i], g = d[i+1], b = d[i+2];
        for (const k in elems) {
          const c = elems[k];
          if (Math.abs(r-c[0]) <= 2 && Math.abs(g-c[1]) <= 2 && Math.abs(b-c[2]) <= 2) {
            if (a >= 35 && a <= 60) fill[k]++;
            else if (a >= 170 && a <= 215) edge[k]++;
            break;
          }
        }
      }
      return { fill, edge };
    }""")
    fills = [k for k, v in dom['fill'].items() if v > 20]
    edges = [k for k, v in dom['edge'].items() if v > 5]
    check('灵域半透明色块按属性着色（关雾统计）', len(fills) >= 1,
          {'fill': dom['fill'], 'present': fills})
    check('灵域色块有 Bayer 抖动边（点阵描边）', len(edges) >= 1,
          {'edge': dom['edge'], 'present': edges})
    page.screenshot(path='art/map-poc-domains.png')
    page.evaluate('() => { window.__mapPoc.noFog = false; window.__mapPoc.redraw(); }')
    page.wait_for_timeout(400)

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

    page.screenshot(path='art/map-poc.png')
    print('screenshot -> art/map-poc.png')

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
    page.screenshot(path='art/map-poc-battle.png')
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
    page.screenshot(path='art/map-poc-dex.png')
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
    page.screenshot(path='art/map-poc-poi.png')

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
    page.screenshot(path='art/map-poc-desktop.png')
    print('screenshot -> art/map-poc-desktop.png')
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
