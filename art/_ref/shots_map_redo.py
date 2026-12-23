# 大地图重做（v1.2.0 五行地形主题盘）截图：竖屏 / z12 / 5 主题拼图 / POI popup / 桌面
# 用法：先起 python -m http.server 8099 --bind 127.0.0.1，再 python art/_ref/shots_map_redo.py
import base64
import io
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
READY = ('() => window.__mapPoc && '
         'document.querySelectorAll("canvas.leaflet-tile").length > 0')

THEMES_JS = """async () => {
  const P = window.__mapPoc;
  const NAMES = { metal: '金 metal', wood: '木 wood', water: '水 water',
                  fire: '火 fire', earth: '土 earth' };
  const m = P.map(), z = 16, n = Math.pow(2, z), c = m.getCenter();
  const tx = Math.floor((c.lng + 180) / 360 * n);
  const latRad = c.lat * Math.PI / 180;
  const ty = Math.floor((1 - Math.log(Math.tan(latRad) + 1 / Math.cos(latRad)) / Math.PI) / 2 * n);
  const url = P.CONFIG.TILE.url.replace('{s}', '1').replace('{x}', tx).replace('{y}', ty).replace('{z}', z);
  const im = await new Promise((res, rej) => {
    const i = new Image(); i.crossOrigin = 'anonymous';
    i.onload = () => res(i); i.onerror = () => rej(new Error('tile load fail')); i.src = url;
  });
  const W = 256, H = 256 + 26;
  const cv = document.createElement('canvas');
  cv.width = W * P.THEME_IDS.length; cv.height = H;
  const ctx = cv.getContext('2d');
  ctx.fillStyle = '#05070f'; ctx.fillRect(0, 0, cv.width, cv.height);
  P.THEME_IDS.forEach((id, i) => {
    const t = P.pixelateTile(im, id);
    ctx.drawImage(t, i * W, 0);
    ctx.fillStyle = '#e8d59a';
    ctx.font = 'bold 16px monospace';
    ctx.fillText(NAMES[id], i * W + 8, H - 8);
  });
  return cv.toDataURL('image/png');
}"""


def save_dataurl(dataurl, path):
    head, b64 = dataurl.split(',', 1)
    with io.open(path, 'wb') as f:
        f.write(base64.b64decode(b64))
    print('shot ->', path)


with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True,
                           args=['--no-proxy-server', '--force-device-scale-factor=1'])
    # 1) 竖屏 390×844
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, geolocation=GEO,
                        permissions=['geolocation'], locale='zh-CN')
    p = ctx.new_page()
    p.goto(URL, wait_until='load', timeout=60000)
    p.wait_for_function(READY, timeout=45000)
    p.wait_for_timeout(6000)
    p.evaluate('() => { const P = window.__mapPoc; P.map().setView(P.me(), 17, {animate: false}); }')
    p.wait_for_timeout(2500)
    p.screenshot(path='art/map-redo-mobile.png')
    print('shot -> art/map-redo-mobile.png')

    # 2) z12 缩小看范围
    p.evaluate('() => { const P = window.__mapPoc; P.map().setView(P.me(), 12, {animate: false}); }')
    p.wait_for_timeout(3000)
    p.screenshot(path='art/map-redo-z12.png')
    print('shot -> art/map-redo-z12.png')

    # 3) 5 套主题拼图（同一瓦片 × 5 主题，含标签）
    save_dataurl(p.evaluate(THEMES_JS), 'art/map-redo-themes.png')

    # 4) POI popup（走真实点击路径：先 setView 到 POI，再点 marker 元素）
    pick = p.evaluate("""() => {
      const P = window.__mapPoc;
      const list = [...P.poiData.entries()];
      const hit = list.find(e => e[1].kind === 'stop') || list.find(e => e[1].kind === 'gym') || list[0];
      if (!hit) return null;
      /* 视口中心向北上移 ≈130m → marker 落在视口下半，popup 在它上方，两个都看得见 */
      const ll = hit[1].marker.getLatLng();
      P.map().setView([ll.lat + 0.0012, ll.lng], 17, {animate: false});
      return { kind: hit[1].kind, name: hit[1].name, key: hit[0] };
    }""")
    p.wait_for_timeout(2500)
    box = p.evaluate("""() => {
      const out = [];
      document.querySelectorAll('.marker-poi').forEach(e => {
        const r = e.getBoundingClientRect();
        out.push({ x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2),
                   w: r.width, h: r.height });
      });
      return out;
    }""")
    vis = [bx for bx in box if 0 < bx['x'] < 390 and 0 < bx['y'] < 844]
    tgt = min(vis, key=lambda bx: abs(bx['x'] - 195) + abs(bx['y'] - 560))
    p.mouse.click(tgt['x'], tgt['y'])
    p.wait_for_timeout(1500)
    popup = p.evaluate("""() => {
      const el = document.querySelector('.leaflet-popup-content');
      return el ? { text: el.innerText.replace(/\\s+/g, ' ').slice(0, 50) } : null;
    }""")
    p.screenshot(path='art/map-redo-poi.png')
    print('shot -> art/map-redo-poi.png', pick, {'markerPx': [tgt['w'], tgt['h']]}, popup)

    # 4b) POI 图标原图大图（16×16 网格 ×2 显示，再 4× 放大看纯黑外框/高光）
    save_dataurl(p.evaluate("""() => {
      const P = window.__mapPoc;
      const items = [['stop', '补给站'], ['gym', '道馆']];
      const S = 128, PAD = 14, LAB = 26;
      const cv = document.createElement('canvas');
      cv.width = (S + PAD) * items.length + PAD;
      cv.height = S + PAD * 2 + LAB;
      const ctx = cv.getContext('2d');
      ctx.imageSmoothingEnabled = false;
      ctx.fillStyle = '#05070f'; ctx.fillRect(0, 0, cv.width, cv.height);
      items.forEach((it, i) => {
        const spec = P.POI_ICON[it[0]];
        const x = PAD + i * (S + PAD);
        ctx.drawImage(spec.cv, x, PAD, S, S);   // 32×32 → 128×128（整数 4×）
        ctx.fillStyle = '#e8d59a';
        ctx.font = 'bold 16px monospace';
        ctx.fillText(it[1] + ' · 16×16', x, PAD + S + 16);
      });
      return cv.toDataURL('image/png');
    }"""), 'art/map-redo-poi-icons.png')
    ctx.close()

    # 5) 桌面 1280×800
    ctx = b.new_context(viewport={'width': 1280, 'height': 800}, geolocation=GEO,
                        permissions=['geolocation'], locale='zh-CN')
    p = ctx.new_page()
    p.goto(URL, wait_until='load', timeout=60000)
    p.wait_for_function(READY, timeout=45000)
    p.wait_for_timeout(6000)
    p.evaluate('() => { const P = window.__mapPoc; P.map().setView(P.me(), 17, {animate: false}); }')
    p.wait_for_timeout(2500)
    p.screenshot(path='art/map-redo-desktop.png')
    print('shot -> art/map-redo-desktop.png')
    ctx.close()
    b.close()
