# VIS10：野生宠 vs 玩家「同态」实测截图（动画各截两帧）
# 用法：python art/_ref/vis10_same_state_shot.py
import json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

URL = 'http://127.0.0.1:8099/index.html'
GEO = {'latitude': 39.9042, 'longitude': 116.4074}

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

    info = p.evaluate('''() => {
      const P = window.__mapPoc;
      const m = P.map();
      const c = (ll) => { const q = m.latLngToContainerPoint(ll); const r = m.getContainer().getBoundingClientRect();
                          return [Math.round(q.x + r.left), Math.round(q.y + r.top)]; };
      const mePt = c(P.me());
      let best = null, bd = 1e9;
      P.petMarkers.forEach((v) => {
        const pt = c(v.latlng);
        const d = Math.hypot(pt[0] - mePt[0], pt[1] - mePt[1]);
        if (d < bd) { bd = d; best = { pt: pt, name: v.species.name, sid: v.species.id }; }
      });
      return { me: mePt, pet: best, dist: Math.round(bd) };
    }''')

    def crop(path, pt, half=24):
        return Image.open(path).crop((pt[0] - half, pt[1] - half, pt[0] + half, pt[1] + half))

    # 同一时刻截两帧（间隔 130ms，能落到不同帧）
    frames = []
    for k in range(2):
        p.screenshot(path='art/_tmp-vis10-%d.png' % k)
        frames.append(k)
        p.wait_for_timeout(130)

    petA = crop('art/_tmp-vis10-0.png', info['pet']['pt'])
    petB = crop('art/_tmp-vis10-1.png', info['pet']['pt'])
    meA = crop('art/_tmp-vis10-0.png', info['me'])
    meB = crop('art/_tmp-vis10-1.png', info['me'])

    Z = 5
    S = 48 * Z
    W = S * 4 + 50
    out = Image.new('RGB', (W, S + 46), (11, 16, 32))
    d = ImageDraw.Draw(out)
    try:
        font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 15)
    except Exception:
        font = ImageFont.load_default()
    for i, (lbl, im) in enumerate([
            ('野生宠 t0', petA), ('野生宠 t1 (+130ms)', petB),
            ('玩家 t0', meA), ('玩家 t1 (+130ms)', meB)]):
        out.paste(im.resize((S, S), Image.NEAREST), (i * (S + 12) + 6, 36))
        d.text((i * (S + 12) + 10, 10), lbl, fill=(255, 243, 196), font=font)
    out.save('art/vis10-me-same-state.png')

    # 机器断言：玩家 / 野生宠都在动、animationName·时长一致
    chk = p.evaluate('''async () => {
      const P = window.__mapPoc; const sleep = ms => new Promise(r => setTimeout(r, ms));
      const cs = sel => { const el = document.querySelector(sel); const c = getComputedStyle(el);
                          return { name: c.animationName, dur: c.animationDuration }; };
      const pet = () => document.querySelector('.marker-pet').src;
      const me = () => document.querySelector('.marker-me').src;
      const a = [], b = [];
      for (let i = 0; i < 10; i++) { await sleep(110); a.push(pet()); b.push(me()); }
      return { petStyle: cs('.marker-pet'), meStyle: cs('.marker-me'),
               petDistinct: new Set(a).size, meDistinct: new Set(b).size };
    }''')
    ctx.close()
    b.close()

summary = {'nearest_pet': info['pet'], 'dist_px': info['dist'], 'check': chk, 'pageerrors': errs}
json.dump(summary, open('art/vis10-me-same-state.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(summary, ensure_ascii=False))
