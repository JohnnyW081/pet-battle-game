# VIS5：定位人物 48px vs 32px 真实地图对照 + 5 角色切换自检
# 用法：python art/_ref/vis5_shrink_shot.py
import json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}

SET48 = '''() => {
  const P = window.__mapPoc;
  const role = P.meRoles[P.meRoleIdx()];
  const cv = document.createElement('canvas'); cv.width = 48; cv.height = 48;
  const cx = cv.getContext('2d');
  for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) {
    const ch = role.art[y][x];
    if (ch === '.') continue;
    cx.fillStyle = role.pal[ch];
    cx.fillRect(x * 3, y * 3, 3, 3);
  }
  P.meMarker().setIcon(L.icon({ iconUrl: cv.toDataURL(), iconSize: [48, 48], iconAnchor: [24, 24], className: 'marker-me' }));
  return true;
}'''

SET32 = '''() => {
  const P = window.__mapPoc;
  P.meMarker().setIcon(L.icon({ iconUrl: P.meSprites[P.meRoleIdx()], iconSize: [32, 32], iconAnchor: [16, 16], className: 'marker-me' }));
  return true;
}'''

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True,
                           args=['--no-proxy-server', '--force-device-scale-factor=1'])
    ctx = b.new_context(viewport={'width': 1280, 'height': 800}, geolocation=GEO,
                        permissions=['geolocation'], locale='zh-CN')
    p = ctx.new_page()
    errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(URL, wait_until='load', timeout=60000)
    p.wait_for_function('() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length>0',
                        timeout=45000)
    p.wait_for_timeout(4500)
    p.evaluate('() => window.__mapPoc.map().setView(window.__mapPoc.me(), 17, {animate:false})')
    p.wait_for_timeout(2500)

    # 新 32px
    p.evaluate(SET32)
    p.wait_for_timeout(600)
    p.screenshot(path='art/_tmp-vis5-32.png')
    # 旧 48px（同一视角，仅把图标换回 48px 重采样）
    p.evaluate(SET48)
    p.wait_for_timeout(600)
    p.screenshot(path='art/_tmp-vis5-48.png')

    # 5 个角色在 32px 下的切换自检
    info = p.evaluate('''() => {
      const P = window.__mapPoc;
      const out = { sizes: [], switched: [] };
      for (let i = 0; i < P.meRoles.length; i++) {
        P.setMeRole(i);
        const ic = P.meMarker().options.icon.options;
        const el = document.querySelector('.marker-me');
        out.sizes.push(el ? Math.round(el.getBoundingClientRect().width) : null);
        out.switched.push(!!(ic && ic.iconUrl === P.meSprites[i] && ic.iconSize[0] === 32 && ic.iconAnchor[0] === 16));
      }
      P.setMeRole(0);
      return out;
    }''')
    ctx.close()
    b.close()

# 拼接对照图
a48 = Image.open('art/_tmp-vis5-48.png')
a32 = Image.open('art/_tmp-vis5-32.png')
box = (540, 300, 740, 500)   # 玩家点附近 200×200
c48 = a48.crop(box)
c32 = a32.crop(box)
Z = 2
W = 200 * Z * 2 + 24
out = Image.new('RGB', (W, 200 * Z + 60), (11, 16, 32))
out.paste(c48.resize((200 * Z, 200 * Z), Image.NEAREST), (0, 40))
out.paste(c32.resize((200 * Z, 200 * Z), Image.NEAREST), (200 * Z + 24, 40))
d = ImageDraw.Draw(out)
try:
    f = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 18)
except Exception:
    f = ImageFont.load_default()
d.text((8, 8), 'BEFORE 48px (16x3px)', fill=(255, 243, 196), font=f)
d.text((200 * Z + 32, 8), 'AFTER 32px (16x2px, ~67%)', fill=(255, 243, 196), font=f)
out.save('art/vis5-me-shrink.png')

# 真实地图原尺寸并排（不放大），方便看整体观感
full = Image.new('RGB', (1280 * 2 + 12, 800), (11, 16, 32))
full.paste(a48, (0, 0))
full.paste(a32, (1292, 0))
d2 = ImageDraw.Draw(full)
d2.text((8, 6), 'BEFORE 48px', fill=(255, 243, 196), font=f)
d2.text((1300, 6), 'AFTER 32px', fill=(255, 243, 196), font=f)
full.save('art/vis5-me-shrink-full.png')

summary = {'roles_32px_widths': info['sizes'], 'all_switched_ok': all(info['switched']),
           'pageerrors': errs}
json.dump(summary, open('art/vis5-me-shrink.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(summary, ensure_ascii=False))
