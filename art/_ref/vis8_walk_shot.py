# VIS8：走路帧样图 + 真实地图实测截图
# 用法：python art/_ref/vis8_walk_shot.py
import base64
import io
import json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}


def decode(u):
    return Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGBA')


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
    p.wait_for_timeout(3200)
    p.evaluate('() => { if (window.__mapPoc.redraw) window.__mapPoc.redraw(); }')
    p.wait_for_timeout(1200)

    names = p.evaluate('() => window.__mapPoc.meRoles.map(r => r.name)')
    statics = p.evaluate('() => window.__mapPoc.meSprites')
    walks = p.evaluate('() => window.__mapPoc.meWalkSprites')

    # 1) 样图：上半 32px（每角色一行 静态/A/B），下半 96px（静态/A/B 三行 × 5 角色）
    CW, CH = 640, 640
    canvas = Image.new('RGB', (CW, CH), (11, 16, 32))
    d = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 15)
        fsm = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 12)
    except Exception:
        font = fsm = ImageFont.load_default()
    d.text((12, 8), '32px (map size)  static / walk A / walk B', fill=(232, 241, 255), font=fsm)
    for i, nm in enumerate(names):
        imgs = [decode(statics[i]), decode(walks[i][0]), decode(walks[i][1])]
        y = 34 + i * 40
        d.text((12, y + 8), '%d %s' % (i, nm), fill=(255, 243, 196), font=fsm)
        for k, im in enumerate(imgs):
            canvas.paste(im.resize((32, 32), Image.NEAREST), (150 + k * 40, y), im.resize((32, 32), Image.NEAREST))
    d.rectangle([0, 250, CW, CH], fill=(139, 168, 60))
    d.text((12, 256), '96px  rows = static / walk A / walk B,  cols = role 0..4', fill=(20, 15, 7), font=fsm)
    for r, nm in enumerate(names):
        for k in range(3):
            im = decode([statics[r], walks[r][0], walks[r][1]][k])
            canvas.paste(im.resize((96, 96), Image.NEAREST), (20 + r * 122, 280 + k * 112),
                         im.resize((96, 96), Image.NEAREST))
        d.text((20 + r * 122, 620), nm, fill=(20, 15, 7), font=fsm)
    canvas.save('art/vis8-me-walk.png')

    # 2) 真实地图实测：静止帧 / 走路帧 A / 走路帧 B（围绕玩家点裁 160×160）
    pt = p.evaluate("""() => { const P = window.__mapPoc; const m = P.map();
        const q = m.latLngToContainerPoint(P.me());
        const r = m.getContainer().getBoundingClientRect();
        return [q.x + r.left, q.y + r.top]; }""")
    CX, CY = int(pt[0]), int(pt[1])

    def crop_player(path):
        im = Image.open(path)
        return im.crop((CX - 40, CY - 40, CX + 40, CY + 40))

    def frame_tag():
        return p.evaluate("""() => {
          const P = window.__mapPoc;
          const el = document.querySelector('.marker-me');
          const src = el ? el.src : '';
          const i = P.meRoleIdx();
          if (src === P.meSprites[i]) return 'static';
          const k = P.meWalkSprites[i].indexOf(src);
          return k >= 0 ? ('walk' + k) : 'other';
        }""")

    def shot(path):
        im = Image.open(path)
        return im.crop((CX - 40, CY - 40, CX + 40, CY + 40))

    p.screenshot(path='art/_tmp-vis8-static.png', clip={'x': CX - 40, 'y': CY - 40, 'width': 80, 'height': 80})
    shot_static = Image.open('art/_tmp-vis8-static.png')
    tag_static = frame_tag()

    me = p.evaluate('() => window.__mapPoc.me()')
    p.evaluate('(m) => window.__mapPoc.applyPosition(m.lat + 0.00003, m.lng, 10, true)', me)

    def grab_walk(path, want_other_than):
        p.evaluate('() => window.__mapPoc.meWalkKick()')
        for _ in range(12):
            p.wait_for_timeout(90)
            tg = frame_tag()
            if tg != want_other_than:
                p.screenshot(path=path, clip={'x': CX - 40, 'y': CY - 40, 'width': 80, 'height': 80})
                return Image.open(path), tg
        p.screenshot(path=path, clip={'x': CX - 40, 'y': CY - 40, 'width': 80, 'height': 80})
        return Image.open(path), frame_tag()

    shot_a, tag_a = grab_walk('art/_tmp-vis8-walkA.png', tag_static)
    shot_b, tag_b = grab_walk('art/_tmp-vis8-walkB.png', tag_a)
    p.wait_for_timeout(3500)
    p.screenshot(path='art/_tmp-vis8-rest.png', clip={'x': CX - 40, 'y': CY - 40, 'width': 80, 'height': 80})
    shot_rest = Image.open('art/_tmp-vis8-rest.png')
    tag_rest = frame_tag()
    walk_state = {'tags': [tag_static, tag_a, tag_b, tag_rest],
                  'on_after_3s': p.evaluate('() => window.__mapPoc.meWalk().on')}

    Z = 5
    W = 80 * Z * 4 + 30
    out = Image.new('RGB', (W, 80 * Z + 40), (11, 16, 32))
    d2 = ImageDraw.Draw(out)
    for k, (lbl, im) in enumerate([('STATIC ' + tag_static, shot_static), ('走 ' + tag_a, shot_a),
                                   ('走 ' + tag_b, shot_b), ('3s 后 ' + tag_rest, shot_rest)]):
        out.paste(im.resize((80 * Z, 80 * Z), Image.NEAREST), (k * (80 * Z + 10), 32))
        d2.text((k * (80 * Z + 10) + 6, 8), lbl, fill=(255, 243, 196), font=font)
    out.save('art/vis8-me-walk-map.png')
    ctx.close()
    b.close()

summary = {'tags': walk_state, 'pageerrors': errs}
json.dump(summary, open('art/vis8-me-walk.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(summary, ensure_ascii=False))
