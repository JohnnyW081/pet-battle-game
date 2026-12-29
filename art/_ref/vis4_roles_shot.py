# VIS4：5 个定位点角色的样图 + 选择器截图 + 持久化自检
# 用法：python art/_ref/vis4_roles_shot.py
import base64
import io
import json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}


def decode(data_url):
    b64 = data_url.split(',', 1)[1]
    return Image.open(io.BytesIO(base64.b64decode(b64))).convert('RGBA')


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
    p.wait_for_timeout(3500)

    roles = p.evaluate('() => window.__mapPoc.meRoles.map(r => r.name)')
    sprites = p.evaluate('() => window.__mapPoc.meSprites')
    info = []
    imgs = []
    for name, url in zip(roles, sprites):
        im = decode(url)
        px = im.load()
        colors = {}
        transparent = 0
        for y in range(im.height):
            for x in range(im.width):
                r, g, bb, a = px[x, y]
                if a == 0:
                    transparent += 1
                    continue
                colors[(r, g, bb)] = colors.get((r, g, bb), 0) + 1
        info.append({'name': name, 'size': im.size, 'colors': len(colors),
                     'transparent_ratio': round(transparent / (im.width * im.height), 3)})
        imgs.append(im)

    # 样图：48px + 96px，两套背景
    W, H = 780, 470
    canvas = Image.new('RGB', (W, H), (11, 16, 32))
    d = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 15)
    except Exception:
        font = ImageFont.load_default()
    d.rectangle([0, 250, W, H], fill=(139, 168, 60))
    for i, (nm, im) in enumerate(zip(roles, imgs)):
        x = 20 + i * 150
        canvas.paste(im.resize((48, 48), Image.NEAREST), (x, 40), im.resize((48, 48), Image.NEAREST))
        canvas.paste(im.resize((96, 96), Image.NEAREST), (x - 24, 110), im.resize((96, 96), Image.NEAREST))
        d.text((x, 18), '%d %s' % (i, nm), fill=(255, 243, 196), font=font)
        canvas.paste(im.resize((48, 48), Image.NEAREST), (x, 290), im.resize((48, 48), Image.NEAREST))
        canvas.paste(im.resize((96, 96), Image.NEAREST), (x - 24, 350), im.resize((96, 96), Image.NEAREST))
    canvas.save('art/vis4-me-roles.png')

    # 角色选择器截图（桌面 + 手机）
    p.click('#btnMenu')
    p.wait_for_timeout(200)
    p.click('#menuRole')
    p.wait_for_timeout(500)
    p.screenshot(path='art/vis4-role-picker.png')
    # 选第 3 个（绿帽探险者）
    p.click('.role-card[data-role="2"]')
    p.wait_for_timeout(400)
    p.screenshot(path='art/vis4-role-picker-sel.png')
    icon2 = p.evaluate('() => window.__mapPoc.meMarker().options.icon.options.iconUrl')
    state2 = p.evaluate('() => JSON.parse(localStorage.getItem("pixel_pet_state_v3")).meRole')
    p.reload(wait_until='load')
    p.wait_for_function('() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length>0',
                        timeout=45000)
    p.wait_for_timeout(3000)
    role_after = p.evaluate('() => window.__mapPoc.meRoleIdx()')
    icon_after = p.evaluate('() => window.__mapPoc.meMarker().options.icon.options.iconUrl')
    # 恢复默认角色 0，避免污染后续验收
    p.evaluate('() => window.__mapPoc.setMeRole(0)')
    ctx.close()

    # 手机视口选择器
    ctx2 = b.new_context(viewport={'width': 390, 'height': 844}, geolocation=GEO,
                         permissions=['geolocation'], locale='zh-CN')
    p2 = ctx2.new_page()
    p2.goto(URL, wait_until='load', timeout=60000)
    p2.wait_for_function('() => window.__mapPoc && document.querySelectorAll("canvas.leaflet-tile").length>0',
                         timeout=45000)
    p2.wait_for_timeout(3000)
    p2.click('#btnMenu')
    p2.wait_for_timeout(200)
    p2.click('#menuRole')
    p2.wait_for_timeout(500)
    p2.screenshot(path='art/vis4-role-picker-mobile.png')
    ctx2.close()
    b.close()

summary = {'roles': info, 'switched_icon_changed': icon2 != sprites[0],
           'state_meRole': state2, 'persist_after_reload': role_after,
           'icon_after_reload_changed': icon_after != sprites[0], 'pageerrors': errs}
json.dump(summary, open('art/vis4-me-roles.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(summary, ensure_ascii=False, indent=1))
