# 矢量自绘像素地图截图：竖屏 / z12 / z17（水+路+绿+建筑）/ 桌面 / 归属
# 用法：先起 python -m http.server 8099 --bind 127.0.0.1，再 python art/_ref/shots_vec.py
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
READY = ('() => window.__mapPoc && '
         'document.querySelectorAll("canvas.leaflet-tile").length > 0')
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
# 后海一带：有水、有主干道、有绿地，z17 能同时看到四类要素
DETAIL = [39.9405, 116.3850]


def shot(p, path, label):
    p.screenshot(path=path)
    print('shot ->', path, label)


def stats(p):
    return p.evaluate("""() => {
      const P = window.__mapPoc;
      const s = P.VEC.stats;
      return { zoom: P.map().getZoom(), fetches: s.fetches, renders: s.renders,
               degraded: s.degraded, fails: s.fails, cache: P.tileCache().size };
    }""")


with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True,
                           args=['--no-proxy-server', '--force-device-scale-factor=1'])

    # 1) 竖屏 390×844（默认 z16 主界面）
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, geolocation=GEO,
                        permissions=['geolocation'], locale='zh-CN')
    p = ctx.new_page()
    p.goto(URL, wait_until='load', timeout=60000)
    p.wait_for_function(READY, timeout=45000)
    p.wait_for_timeout(9000)
    shot(p, 'art/map-vec-mobile.png', '竖屏 z16 主界面')

    # 2) z12（缩到全市）
    p.evaluate('() => { const P = window.__mapPoc; P.map().setView(P.me(), 12, {animate:false}); }')
    p.wait_for_timeout(7000)
    shot(p, 'art/map-vec-z12.png', 'z12 全市路网')

    # 3) z17（后海：水 + 主干道 + 绿地）
    p.evaluate("""() => { const P = window.__mapPoc; P.map().setView(%s, 17, {animate:false}); }""" % DETAIL)
    p.wait_for_timeout(8000)
    shot(p, 'art/map-vec-z17.png', 'z17 水/路/绿/建筑')
    print('stats', stats(p))
    ctx.close()

    # 4) 桌面 1280×800 + 归属文字
    ctx = b.new_context(viewport={'width': 1280, 'height': 800}, geolocation=GEO,
                        permissions=['geolocation'], locale='zh-CN')
    p = ctx.new_page()
    p.goto(URL, wait_until='load', timeout=60000)
    p.wait_for_function(READY, timeout=45000)
    p.wait_for_timeout(9000)
    p.evaluate('() => { const P = window.__mapPoc; P.map().setView(P.me(), 16, {animate:false}); }')
    p.wait_for_timeout(6000)
    shot(p, 'art/map-vec-desktop.png', '桌面 1280×800')
    # 归属：整页 + 归属控件放大图
    p.locator('.leaflet-control-attribution').screenshot(path='art/map-vec-attribution.png')
    print('shot -> art/map-vec-attribution.png (归属文字)')
    try:
        print('attribution text:', p.locator('.leaflet-control-attribution').inner_text().encode('ascii', 'backslashreplace').decode('ascii'))
    except Exception:
        print('attribution text: (unprintable)')
    ctx.close()
    b.close()
