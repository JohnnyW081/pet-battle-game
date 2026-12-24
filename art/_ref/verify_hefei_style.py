# -*- coding: utf-8 -*-
"""合肥试点 · 暖色 SNES 渲染器验收（Playwright + 系统 Chrome，需本地 8099 服务）

覆盖（art/HEFEI-PILOT-BRIEF.md 三.4）：
  1 暖色盘就位（≥40 色，颜色全部来自图集 → 画面 0 越界）
  2 合肥瓦片确实是暖色（平均明度 / B 通道显著低于 R、G，非深蓝）
  3 props：z12 = 0 / z14 ≤ 80 / z16 有 props
  4 确定性：同一瓦片两次渲染逐像素一致
  5 伪崖壁像素存在（wallBlocks > 0 且画面有岩层色）
  6 北京（其它城市）仍走旧暗色渲染：无 __snes 标记、16 色盘、0 越界
  7 console error 0 / pageError 0
  8 z14 单瓦片纯绘制中位数（简报目标 ≤130ms）
截图：art/style-proposal/hefei-mobile.png / hefei-z14.png / hefei-z17.png

用法：python -m http.server 8099 --bind 127.0.0.1  然后  python art/_ref/verify_hefei_style.py
"""
import io
import json
import sys
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
HF = {'latitude': 31.8206, 'longitude': 117.2272}
BJ = {'latitude': 39.9042, 'longitude': 116.4074}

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


# ---------- 页面内 JS ----------
TILE_STATS_JS = """() => {
  const P = window.__mapPoc;
  const tiles = [...document.querySelectorAll('canvas.leaflet-tile')];
  const snes = tiles.filter(t => t.__snes);
  const out = { total: tiles.length, snes: snes.length, vec: tiles.filter(t => t.__vec).length,
                ready: !!(P.SNES && P.SNES.ready), palCount: (P.SNES_PAL_LIST() || []).length,
                pal: (P.SNES_PAL_LIST() || []).slice(0, 8), stats: snes.map(t => t.__stats) };
  /* 采样所有瓦片像素：暖色判定 + 调色板外色计数 */
  const palSet = new Set((P.SNES_PAL_LIST() || []).map(h => h.toLowerCase()));
  let r = 0, g = 0, b = 0, n = 0, offPal = 0;
  for (const cv of snes) {
    const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
    for (let i = 0; i < d.length; i += 4 * 7) {
      if (d[i + 3] === 0) continue;
      r += d[i]; g += d[i + 1]; b += d[i + 2]; n++;
      const h = '#' + ('0' + d[i].toString(16)).slice(-2) + ('0' + d[i + 1].toString(16)).slice(-2) +
        ('0' + d[i + 2].toString(16)).slice(-2);
      if (!palSet.has(h)) offPal++;
    }
  }
  out.mean = n ? { r: +(r / n).toFixed(1), g: +(g / n).toFixed(1), b: +(b / n).toFixed(1),
                   lum: +((r * 0.299 + g * 0.587 + b * 0.114) / n).toFixed(1) } : null;
  out.offPalette = offPal;
  return out;
}"""

# 渲染指定 zoom 的单瓦片（合肥中心），返回统计 + 确定性
RENDER_JS = """async (z) => {
  const P = window.__mapPoc;
  await P.snesLoadImages();
  const lat = 31.8206, lng = 117.2272;
  const n = Math.pow(2, z);
  const tx = Math.floor((lng + 180) / 360 * n);
  const latRad = lat * Math.PI / 180;
  const ty = Math.floor((1 - Math.log(Math.tan(latRad) + 1 / Math.cos(latRad)) / Math.PI) / 2 * n);
  const dz = Math.min(z, 14);
  const sc = Math.pow(2, z - dz);
  const dx = Math.floor(tx / sc), dy = Math.floor(ty / sc);
  const layers = await P.loadVecTile(dz, dx, dy);
  if (!layers) return { error: 'no tile data' };
  const a = P.renderSnesTile(layers, { z: z, x: tx, y: ty }, dz, dx, dy);
  const b2 = P.renderSnesTile(layers, { z: z, x: tx, y: ty }, dz, dx, dy);
  const da = a.getContext('2d').getImageData(0, 0, 256, 256).data;
  const db = b2.getContext('2d').getImageData(0, 0, 256, 256).data;
  let same = true;
  for (let i = 0; i < da.length; i++) if (da[i] !== db[i]) { same = false; break; }
  return { stats: a.__stats, deterministic: same, png: a.toDataURL('image/png') };
}"""

PERF_JS = """async (z) => {
  const P = window.__mapPoc;
  await P.snesLoadImages();
  const lat = 31.8206, lng = 117.2272;
  const n = Math.pow(2, z);
  const tx = Math.floor((lng + 180) / 360 * n);
  const latRad = lat * Math.PI / 180;
  const ty = Math.floor((1 - Math.log(Math.tan(latRad) + 1 / Math.cos(latRad)) / Math.PI) / 2 * n);
  const dz = Math.min(z, 14);
  const sc = Math.pow(2, z - dz);
  const dx = Math.floor(tx / sc), dy = Math.floor(ty / sc);
  const layers = await P.loadVecTile(dz, dx, dy);
  P.renderSnesTile(layers, { z: z, x: tx, y: ty }, dz, dx, dy);   // 预热
  const ts = [];
  for (let i = 0; i < 7; i++) {
    const t0 = performance.now();
    P.renderSnesTile(layers, { z: z, x: tx, y: ty }, dz, dx, dy);
    ts.push(performance.now() - t0);
  }
  ts.sort((a, b) => a - b);
  return { med: +ts[3].toFixed(1), min: +ts[0].toFixed(1), max: +ts[6].toFixed(1), all: ts.map(t => +t.toFixed(1)) };
}"""

BJ_PALETTE_JS = """() => {
  const P = window.__mapPoc;
  const tiles = [...document.querySelectorAll('canvas.leaflet-tile')];
  /* v6 起北京也走暖色 SNES：验收盘改用 SNES 暖色盘（57 色） */
  const pal = (P.SNES_PAL_LIST() || []);
  const palSet = new Set(pal.map(h => h.toLowerCase()));
  let off = 0, n = 0;
  for (const cv of tiles) {
    const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
    for (let i = 0; i < d.length; i += 4 * 7) {
      if (d[i + 3] === 0) continue;
      n++;
      const h = '#' + ('0' + d[i].toString(16)).slice(-2) + ('0' + d[i + 1].toString(16)).slice(-2) +
        ('0' + d[i + 2].toString(16)).slice(-2);
      if (!palSet.has(h)) off++;
    }
  }
  return { palSize: pal.length, tiles: tiles.length,
           snes: tiles.filter(t => t.__snes).length,
           vec: tiles.filter(t => t.__vec).length,
           sampled: n, offPalette: off };
}"""

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', headless=True,
                                 args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844},
                              geolocation=HF, permissions=['geolocation'], locale='zh-CN')
    ctx.add_init_script('window.__noMapLabels = true;')   # 像素断言不看地名标注层（独立画布）
    page = ctx.new_page()
    page.on('console', lambda m: report['console'].append('[%s] %s' % (m.type, m.text)))
    page.on('pageerror', lambda e: report['pageErrors'].append(str(e)))
    page.goto(URL, wait_until='load', timeout=60000)
    page.wait_for_function(
        '() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length > 0',
        timeout=45000)
    page.wait_for_timeout(7000)

    # ---------------- 合肥（试点）----------------
    hf = page.evaluate(TILE_STATS_JS)
    check('合肥视口瓦片全部走暖色 SNES 渲染器', hf['snes'] > 0 and hf['snes'] == hf['total'], 
          {'snes': hf['snes'], 'total': hf['total'], 'vec': hf['vec']})
    check('暖色盘就位（≥40 色，运行期从图集提取）', hf['palCount'] >= 40,
          {'palCount': hf['palCount'], 'sample': hf['pal']})
    check('暖色盘外颜色为 0（画面像素全部来自图集）', hf['offPalette'] == 0, hf['offPalette'])
    m = hf['mean'] or {}
    check('画面确实是暖色（平均明度 ≥ 100，B 通道显著低于 R/G）',
          (m.get('lum') or 0) >= 100 and m.get('b', 999) < m.get('r', 0) and m.get('b', 999) < m.get('g', 0),
          m)
    check('视口内 props 存在', sum((s or {}).get('props', 0) for s in hf['stats']) > 0,
          {'propsTotal': sum((s or {}).get('props', 0) for s in hf['stats'])})
    page.screenshot(path='art/style-proposal/hefei-mobile.png')

    # ---------------- 单瓦片：z12 / z14 / z16 ----------------
    import base64
    r12 = page.evaluate(RENDER_JS, 12)
    r14 = page.evaluate(RENDER_JS, 14)
    r16 = page.evaluate(RENDER_JS, 16)
    r17 = page.evaluate(RENDER_JS, 17)
    if r14.get('png'):
        with io.open('art/style-proposal/hefei-z14.png', 'wb') as f:
            f.write(base64.b64decode(r14['png'].split(',', 1)[1]))
    if r17.get('png'):
        with io.open('art/style-proposal/hefei-z17.png', 'wb') as f:
            f.write(base64.b64decode(r17['png'].split(',', 1)[1]))

    check('z12 不放 props（性能 + 画面密度）', r12.get('stats', {}).get('props') == 0, r12.get('stats'))
    check('z14 props ≤ 80（简报硬上限）', 0 <= r14.get('stats', {}).get('props', 999) <= 80, r14.get('stats'))
    check('z16 props 存在（树/灌木/花落地）', r16.get('stats', {}).get('props', 0) > 0, r16.get('stats'))
    check('同一瓦片两次渲染逐像素一致（确定性，无 Math.random）',
          r14.get('deterministic') and r16.get('deterministic'),
          {'z14': r14.get('deterministic'), 'z16': r16.get('deterministic')})
    # v2：不再画 3 行伪崖壁（改为真实建筑轮廓 + 真实路网 + 纹理采样），建筑像素必须来自真实building轮廓
    bld = r17.get('stats', {}).get('building', 0)
    check('真实建筑轮廓已绘制（z17 合肥城区 building 块 > 0）', bld > 0,
          {'z14': r14.get('stats', {}), 'z17': r17.get('stats', {})})

    # ---------------- 性能 ----------------
    perf = page.evaluate(PERF_JS, 14)
    report['perf'] = perf
    check('合肥 z14 单瓦片纯绘制中位数 ≤ 130ms（简报目标）', perf['med'] <= 130, perf)

    # ---------------- 北京（全图统一第 6 版：也走暖色 SNES + 真实几何）----------------
    ctx.set_geolocation(BJ)
    page.evaluate('() => window.__mapPoc.map().setView([39.9042, 116.4074], 15, {animate: false})')
    page.wait_for_timeout(9000)
    bj = page.evaluate(BJ_PALETTE_JS)
    check('北京同样走暖色 SNES 渲染器（全图统一，无 __vec 旧渲染残留）',
          bj['snes'] > 0 and bj['vec'] == bj['snes'], bj)
    check('北京画布 0 越界色（暖色盘 57 色内）', bj['offPalette'] == 0, bj)

    # ---------------- 错误面 ----------------
    errs = [c for c in report['console'] if c.startswith('[error]')]
    check('console error 0', len(errs) == 0, errs[:5])
    check('pageError 0', len(report['pageErrors']) == 0, report['pageErrors'][:5])

    browser.close()

report['failures'] = failures
with io.open('art/_ref/hefei-style-report.json', 'w', encoding='utf-8') as f:
    f.write(json.dumps(report, ensure_ascii=False, indent=1))
print('\n%d 项：通过 %d / 失败 %d' % (len(report['checks']),
      len(report['checks']) - len(failures), len(failures)))
if failures:
    print('失败项：' + ' | '.join(failures))
sys.exit(1 if failures else 0)
