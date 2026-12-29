# VIS3 诊断：把当前 index.html 的 z17 截图与真实 OpenStreetMap 瓦片同框对比（同一地理范围）
# 用法：python art/_ref/vis3_osm_compare.py <tag>  → art/vis3-osm-<tag>.png + art/vis3-osm-<tag>.json
import json
import math
import os
import sys

import requests
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}
PROXY = {'http': 'http://127.0.0.1:10808', 'https': 'http://127.0.0.1:10808'}
tag = sys.argv[1] if len(sys.argv) > 1 else 'now'
ZOOM = 17


def tile_xy(lat, lng, z):
    n = 2 ** z
    x = (lng + 180.0) / 360.0 * n
    y = (1.0 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2.0 * n
    return x, y


with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True,
                           args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = b.new_context(viewport={'width': 1280, 'height': 800}, geolocation=GEO,
                        permissions=['geolocation'], locale='zh-CN')
    p = ctx.new_page()
    p.goto(URL, wait_until='load', timeout=60000)
    p.wait_for_function('() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length>0',
                        timeout=45000)
    p.wait_for_timeout(5000)
    p.evaluate('(z) => window.__mapPoc.map().setView(window.__mapPoc.me(), z, {animate:false})', ZOOM)
    p.wait_for_timeout(3500)
    p.screenshot(path='art/_tmp-ours-z%d.png' % ZOOM)
    bounds = p.evaluate('''() => { const m = window.__mapPoc.map(); const b = m.getBounds();
        return {n: b.getNorth(), s: b.getSouth(), w: b.getWest(), e: b.getEast(),
                c: m.getCenter(), z: m.getZoom()}; }''')
    b.close()

nx0, ny0 = tile_xy(bounds['n'], bounds['w'], ZOOM)
nx1, ny1 = tile_xy(bounds['s'], bounds['e'], ZOOM)
tx0, ty0, tx1, ty1 = int(nx0), int(ny0), int(nx1), int(ny1)
W = (tx1 - tx0 + 1) * 256
H = (ty1 - ty0 + 1) * 256
canvas = Image.new('RGB', (W, H), (11, 16, 32))
sess = requests.Session()
sess.proxies = PROXY
sess.headers['User-Agent'] = 'pet-battle-game-vis3-check/1.0'
ok = 0
for ty in range(ty0, ty1 + 1):
    for tx in range(tx0, tx1 + 1):
        fn = 'art/_osm_tiles/%d_%d_%d.png' % (ZOOM, tx, ty)
        if not os.path.exists(fn):
            os.makedirs('art/_osm_tiles', exist_ok=True)
            r = sess.get('https://tile.openstreetmap.org/%d/%d/%d.png' % (ZOOM, tx, ty), timeout=30)
            if r.status_code != 200:
                continue
            open(fn, 'wb').write(r.content)
        try:
            im = Image.open(fn).convert('RGB')
        except Exception:
            continue
        canvas.paste(im, ((tx - tx0) * 256, (ty - ty0) * 256))
        ok += 1
# 裁到视口对应的像素范围
ox = (nx0 - tx0) * 256
oy = (ny0 - ty0) * 256
crop = canvas.crop((int(ox), int(oy), int(ox) + 1280, int(oy) + 800))
ours = Image.open('art/_tmp-ours-z%d.png' % ZOOM).convert('RGB')
side = Image.new('RGB', (2560 + 8, 800), (11, 16, 32))
side.paste(ours, (0, 0))
side.paste(crop, (1288, 0))
d = ImageDraw.Draw(side)
d.text((8, 6), 'OURS (pixel SNES) z%d' % ZOOM, fill=(255, 243, 196))
d.text((1296, 6), 'OSM standard tile (ground truth) z%d' % ZOOM, fill=(255, 243, 196))
side.save('art/vis3-osm-%s.png' % tag)
json.dump({'bounds': bounds, 'tiles_ok': ok}, open('art/vis3-osm-%s.json' % tag, 'w'), ensure_ascii=False, indent=1)
print('tiles ok', ok, 'side-by-side -> art/vis3-osm-%s.png' % tag)
